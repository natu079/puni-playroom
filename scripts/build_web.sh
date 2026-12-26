#!/usr/bin/env bash
# Build the browser version of PUNI PLAYROOM with Pyxel's official HTML exporter.
#
# Requirements:
#   python3 (3.11+) with pyxel==3.0.8 installed
# Output:
#   dist/index.html  (loads the Pyxel web runtime from kitao.dev / Pyodide CDN)
#
# On top of the exported player this script:
#   * turns Pyxel's virtual gamepad OFF (real canvas touch is used directly),
#   * adds a fullscreen button, a "rotate to landscape" hint for phones in
#     portrait, and home-screen (standalone) meta tags.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON="${PYTHON:-python3}"
PYXEL_VERSION="3.0.8"

if ! "$PYTHON" -c "import pyxel" >/dev/null 2>&1; then
  echo "error: pyxel is not installed for $PYTHON" >&2
  echo "       install it with: $PYTHON -m pip install 'pyxel==${PYXEL_VERSION}'" >&2
  exit 1
fi

STAGE="$(mktemp -d)"
trap 'rm -rf "$STAGE"' EXIT
mkdir -p "$STAGE/puni-playroom"
cp "$ROOT/main.py" "$STAGE/puni-playroom/main.py"

(
  # `pyxel package` resolves the startup script relative to the current dir and
  # names the archive after the app directory (puni-playroom.pyxapp).
  cd "$STAGE/puni-playroom"
  "$PYTHON" -m pyxel package . main.py >/dev/null
  "$PYTHON" -m pyxel app2html puni-playroom.pyxapp >/dev/null
)

EXPORTED="$STAGE/puni-playroom/puni-playroom.html"
if [ ! -f "$EXPORTED" ]; then
  echo "error: pyxel app2html did not produce puni-playroom.html" >&2
  exit 1
fi

# The exporter writes `gamepad: "enabled"` into the launch call.  Children play
# by touching the game picture itself, so switch the virtual gamepad off.
PATCHED="$STAGE/puni-playroom/puni-playroom.patched.html"
"$PYTHON" - "$EXPORTED" "$PATCHED" <<'PY'
import sys

src, dst = sys.argv[1], sys.argv[2]
text = open(src, encoding="utf-8").read()
old = 'gamepad: "enabled"'
new = 'gamepad: "disabled"'
if old not in text:
    sys.exit("error: could not find the virtual gamepad switch in Pyxel's HTML export")
open(dst, "w", encoding="utf-8").write(text.replace(old, new))
PY

DIST="$ROOT/dist"
rm -rf "$DIST"
mkdir -p "$DIST"

# Wrap the patched exporter snippet in a proper HTML document with touch cues.
cat > "$DIST/index.html" <<'HTML'
<!doctype html>
<html lang="ja">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no, viewport-fit=cover">
  <title>PUNI PLAYROOM | ぷにぷに あそびば</title>
  <meta name="description" content="2〜3歳から楽しめる、さわって遊ぶやさしいゲーム集。ぷにぷに・ふうせん・おえかき・あわあわ・つみき・がっき・いないいないばあ・ぬりえ・もぐら・まとあて・さかな・ドライブ・かたち・おはな・ころころ・ぷちぷち・おどろう・すべりだい・どこだ？・はなび・ブランコ・でんしゃ・ごはん・ゆきだるま・かず・すうじ・いろ・もじ・ピンボール・うけとめ・アイス・ピザ・ボーリング・ドミノ・ぴょん・たまご・はみがき・つり・おほしさま・にじ・ロケット・ロボット・ぴあの・まほう・いるか・とらんぽりん・ほっとけーき・とけいの48のあそび。シャッフルボタンでつぎのあそびへ。失敗も時間制限もありません。">
  <meta name="theme-color" content="#202224">
  <meta name="mobile-web-app-capable" content="yes">
  <meta name="apple-mobile-web-app-capable" content="yes">
  <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
  <meta name="apple-mobile-web-app-title" content="PUNI PLAYROOM">
  <style>
    html, body {
      margin: 0;
      padding: 0;
      width: 100%;
      height: 100%;
      overflow: hidden;
      background: #202224;
      overscroll-behavior: none;
    }
    body {
      -webkit-user-select: none;
      user-select: none;
      -webkit-touch-callout: none;
      -webkit-tap-highlight-color: transparent;
      touch-action: none;
    }
    html:fullscreen, html:-webkit-full-screen, html:-moz-full-screen, html:-ms-fullscreen {
      background: #202224;
    }
    /* Matches the runtime's own letterbox colour so there is never a flash. */
    #pyxel-screen { background-color: #202224 !important; }
    canvas#canvas { touch-action: none; }
    /* No virtual gamepad: touches go straight to the game picture. */
    #pyxel-gamepad-cross, #pyxel-gamepad-button, #pyxel-gamepad-menu { display: none !important; }

    #pp-fs {
      position: fixed;
      z-index: 20;
      top: calc(env(safe-area-inset-top, 0px) + 8px);
      right: calc(env(safe-area-inset-right, 0px) + 8px);
      width: 46px;
      height: 46px;
      padding: 0;
      border-radius: 50%;
      border: 3px solid #ab5236;
      background: #ffccaa;
      color: #7e2553;
      box-shadow: 0 3px 0 rgba(0, 0, 0, .28);
      display: flex;
      align-items: center;
      justify-content: center;
      cursor: pointer;
      touch-action: manipulation;
      -webkit-appearance: none;
      appearance: none;
      opacity: .92;
      transition: width .15s, height .15s, opacity .25s, background-color .15s, transform .08s;
    }
    #pp-fs:active { transform: translateY(2px); box-shadow: 0 1px 0 rgba(0, 0, 0, .28); }
    #pp-fs svg { width: 26px; height: 26px; display: block; pointer-events: none; }
    #pp-fs .pp-off { display: none; }
    #pp-fs.on .pp-on { display: none; }
    #pp-fs.on .pp-off { display: block; }
    /* In fullscreen the exit button hides in the very corner, small and calm,
       so it never sits on top of a game button. */
    #pp-fs.on {
      width: 34px;
      height: 34px;
      border-width: 2px;
      top: calc(env(safe-area-inset-top, 0px) + 2px);
      right: calc(env(safe-area-inset-right, 0px) + 2px);
      opacity: .55;
      background: rgba(255, 204, 170, .86);
    }
    #pp-fs.on svg { width: 18px; height: 18px; }
    #pp-fs.on:hover, #pp-fs.on:focus-visible { opacity: 1; }
    /* When launched from the home screen the page is already fullscreen.
       (Do not match display-mode: fullscreen here: Chrome reports that while
       the Fullscreen API is active, and we still need the exit button.) */
    @media (display-mode: standalone) {
      #pp-fs { display: none !important; }
    }

    #pp-rotate {
      position: fixed;
      z-index: 19;
      left: 50%;
      bottom: calc(env(safe-area-inset-bottom, 0px) + 14px);
      transform: translateX(-50%);
      padding: 7px 14px;
      border-radius: 999px;
      background: rgba(255, 204, 170, .94);
      border: 2px solid #ab5236;
      color: #1d2b53;
      font: 700 13px/1.3 system-ui, -apple-system, "Hiragino Sans", "Hiragino Kaku Gothic ProN", "Noto Sans JP", sans-serif;
      letter-spacing: .01em;
      white-space: nowrap;
      pointer-events: none;
      display: none;
    }
    @media (orientation: portrait) and (pointer: coarse) {
      #pp-rotate { display: block; }
    }

    #pp-toast {
      position: fixed;
      z-index: 21;
      left: 50%;
      bottom: calc(env(safe-area-inset-bottom, 0px) + 58px);
      transform: translateX(-50%) translateY(8px);
      max-width: min(86vw, 440px);
      padding: 10px 16px;
      border-radius: 14px;
      background: rgba(29, 43, 83, .95);
      color: #fff1e8;
      font: 600 13px/1.5 system-ui, -apple-system, "Hiragino Sans", "Hiragino Kaku Gothic ProN", "Noto Sans JP", sans-serif;
      text-align: center;
      white-space: pre-line;
      opacity: 0;
      pointer-events: none;
      transition: opacity .2s, transform .2s;
    }
    #pp-toast.show { opacity: 1; transform: translateX(-50%) translateY(0); }
  </style>
</head>
<body>
  <noscript>PUNI PLAYROOM を遊ぶには JavaScript を有効にしてください。</noscript>
HTML
# The exporter starts with a bare `<!doctype html>` line; keep the script tags.
tail -n +2 "$PATCHED" >> "$DIST/index.html"
cat >> "$DIST/index.html" <<'HTML'
  <div id="pp-ui">
    <button id="pp-fs" type="button" aria-label="全画面表示" aria-pressed="false" title="全画面表示">
      <svg class="pp-ico pp-on" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
        <path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/>
      </svg>
      <svg class="pp-ico pp-off" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
        <path d="M9 4v5H4M15 4v5h5M9 20v-5H4M15 20v-5h5"/>
      </svg>
    </button>
    <div id="pp-rotate" aria-hidden="true">↻ よこむきに すると おおきく あそべます</div>
    <div id="pp-toast" role="status" aria-live="polite"></div>
  </div>
  <script>
    (function () {
      var doc = document;
      var root = doc.documentElement;
      var btn = doc.getElementById("pp-fs");
      var toast = doc.getElementById("pp-toast");
      var toastTimer = null;
      var NO_FS = "この ブラウザでは ぜんがめんに できません。\nホーム画面に追加すると ぜんがめんで あそべます。";

      function fsEl() {
        return doc.fullscreenElement || doc.webkitFullscreenElement || doc.msFullscreenElement || null;
      }
      function isOn() {
        return !!fsEl() || root.classList.contains("pp-faux-fs");
      }
      function sync() {
        var on = isOn();
        btn.classList.toggle("on", on);
        btn.setAttribute("aria-pressed", on ? "true" : "false");
        btn.setAttribute("aria-label", on ? "全画面を終了" : "全画面表示");
        btn.setAttribute("title", on ? "全画面を終了" : "全画面表示");
      }
      function showToast(msg) {
        toast.textContent = msg;
        toast.classList.add("show");
        clearTimeout(toastTimer);
        toastTimer = setTimeout(function () { toast.classList.remove("show"); }, 4200);
      }
      function lockLandscape() {
        try {
          if (screen.orientation && screen.orientation.lock) {
            var p = screen.orientation.lock("landscape");
            if (p && p.catch) p.catch(function () {});
          }
        } catch (e) {}
      }
      function exitFs() {
        if (root.classList.contains("pp-faux-fs")) {
          root.classList.remove("pp-faux-fs");
          sync();
          return;
        }
        var exit = doc.exitFullscreen || doc.webkitExitFullscreen || doc.msExitFullscreen;
        if (!exit) { sync(); return; }
        try {
          var p = exit.call(doc);
          if (p && p.catch) p.catch(function () {});
        } catch (e) {}
      }
      function enterFs() {
        var req = root.requestFullscreen || root.webkitRequestFullscreen || root.msRequestFullscreen;
        if (!req) { showToast(NO_FS); return; }
        var settled = false;
        function fail() {
          if (settled) return;
          settled = true;
          showToast(NO_FS);
          sync();
        }
        try {
          var p = req.call(root, { navigationUI: "hide" });
          if (p && p.then) {
            p.then(function () {
              settled = true;
              sync();
              lockLandscape();
            }).catch(fail);
          } else {
            // older WebKit returns undefined and fires fullscreenchange instead
            setTimeout(function () {
              if (!fsEl()) fail();
            }, 400);
            lockLandscape();
          }
        } catch (e) {
          fail();
        }
      }
      btn.addEventListener("click", function (e) {
        e.preventDefault();
        e.stopPropagation();
        if (isOn()) exitFs(); else enterFs();
      });
      ["fullscreenchange", "webkitfullscreenchange", "MSFullscreenChange"].forEach(function (name) {
        doc.addEventListener(name, sync);
      });
      // In fullscreen, Esc leaves fullscreen (standard behaviour) without also
      // reaching the game's menu / home handling.
      window.addEventListener("keydown", function (e) {
        if ((e.key === "Escape" || e.key === "Esc") && fsEl()) {
          e.preventDefault();
          e.stopImmediatePropagation();
          exitFs();
        }
      }, true);
      // Keep the safe-area viewport flag that the runtime strips at start-up.
      var metaTries = 0;
      var metaTimer = setInterval(function () {
        var m = doc.querySelector('meta[name="viewport"]');
        if (m && m.content.indexOf("viewport-fit") < 0) m.content += ", viewport-fit=cover";
        if (++metaTries > 20) clearInterval(metaTimer);
      }, 300);
      sync();
    })();
  </script>
</body>
</html>
HTML
touch "$DIST/.nojekyll"

echo "Built $DIST/index.html ($(wc -c < "$DIST/index.html" | tr -d ' ') bytes)"
echo "Play locally:  cd \"$ROOT\" && python3 -m http.server 8000 --directory dist"
echo "Then open:    http://localhost:8000/"
