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
#     portrait, and home-screen (standalone) meta tags,
#   * adds a friendly loading screen (with a parent-friendly retry message),
#   * writes dist/sw.js: a service worker that keeps the game and the Pyxel /
#     Pyodide runtime in the browser cache so it starts offline after one visit,
#   * generates Puni home-screen icons (apple-touch-icon / 192 / 512 / maskable),
#     favicons and manifest.json with scripts/make_icons.py (stdlib only).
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
  <meta name="description" content="2〜3歳から楽しめる、さわって遊ぶやさしいゲーム集。ぷにぷに・ふうせん・おえかき・あわあわ・つみき・がっき・いないいないばあ・ぬりえ・もぐら・まとあて・さかな・ドライブ・かたち・おはな・ころころ・ぷちぷち・おどろう・すべりだい・どこだ？・はなび・ブランコ・でんしゃ・ごはん・ゆきだるま・かず・すうじ・いろ・もじ・ピンボール・うけとめ・アイス・ピザ・ボーリング・ドミノ・ぴょん・たまご・はみがき・つり・おほしさま・にじ・ロケット・ロボット・ぴあの・まほう・いるか・とらんぽりん・ほっとけーき・とけい・カーリング・バスケ・たいほう・わなげの52のあそび。シャッフルボタンでつぎのあそびへ。失敗も時間制限もありません。">
  <meta name="theme-color" content="#202224">
  <meta name="mobile-web-app-capable" content="yes">
  <meta name="apple-mobile-web-app-capable" content="yes">
  <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
  <meta name="apple-mobile-web-app-title" content="ぷにぷに">
  <link rel="icon" type="image/png" sizes="32x32" href="./favicon-32.png">
  <link rel="icon" type="image/png" sizes="16x16" href="./favicon-16.png">
  <link rel="apple-touch-icon" sizes="180x180" href="./apple-touch-icon.png">
  <link rel="manifest" href="./manifest.json">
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

    /* Friendly loading screen, shown until the game canvas is ready. */
    #pp-loading {
      position: fixed;
      z-index: 30;
      inset: 0;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      gap: 14px;
      padding: 24px;
      background: #1d2b53;
      color: #fff1e8;
      text-align: center;
      font: 700 17px/1.5 system-ui, -apple-system, "Hiragino Sans", "Hiragino Kaku Gothic ProN", "Noto Sans JP", sans-serif;
      transition: opacity .35s;
    }
    #pp-loading.pp-hide { opacity: 0; pointer-events: none; }
    #pp-loading .pp-dots { display: flex; gap: 12px; align-items: flex-end; height: 34px; }
    #pp-loading .pp-dots i {
      display: block;
      width: 20px;
      height: 20px;
      border-radius: 50%;
      border: 3px solid #1d2b53;
      box-shadow: 0 0 0 3px #ab5236;
      animation: pp-bounce 1.1s ease-in-out infinite;
    }
    #pp-loading .pp-dots i:nth-child(1) { background: #ff77a8; }
    #pp-loading .pp-dots i:nth-child(2) { background: #ffec27; animation-delay: .16s; }
    #pp-loading .pp-dots i:nth-child(3) { background: #00e436; animation-delay: .32s; }
    @keyframes pp-bounce {
      0%, 100% { transform: translateY(0); }
      45% { transform: translateY(-14px); }
    }
    #pp-loading .pp-sub { font-weight: 600; font-size: 14px; opacity: .85; white-space: pre-line; }
    #pp-retry {
      display: none;
      margin-top: 6px;
      padding: 13px 26px;
      border-radius: 999px;
      border: 3px solid #ab5236;
      background: #ffccaa;
      color: #1d2b53;
      font: 800 16px/1.2 system-ui, -apple-system, "Hiragino Sans", "Hiragino Kaku Gothic ProN", "Noto Sans JP", sans-serif;
      cursor: pointer;
      touch-action: manipulation;
      -webkit-appearance: none;
      appearance: none;
      box-shadow: 0 3px 0 rgba(0, 0, 0, .28);
    }
    #pp-retry:active { transform: translateY(2px); box-shadow: 0 1px 0 rgba(0, 0, 0, .28); }
    #pp-loading.pp-err .pp-dots { animation: none; opacity: .45; }
    #pp-loading.pp-err .pp-dots i { animation: none; }
    #pp-loading.pp-err #pp-retry { display: inline-block; }
    @media (prefers-reduced-motion: reduce) {
      #pp-loading .pp-dots i { animation: none; }
    }
  </style>
</head>
<body>
  <noscript>PUNI PLAYROOM を遊ぶには JavaScript を有効にしてください。</noscript>
  <div id="pp-loading" role="status" aria-live="polite">
    <div class="pp-dots" aria-hidden="true"><i></i><i></i><i></i></div>
    <div id="pp-loading-title">ぷにぷに よみこみ中…</div>
    <div class="pp-sub" id="pp-loading-sub">ちょっとだけ まってね</div>
    <button id="pp-retry" type="button">もういちど よみこむ</button>
  </div>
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
  <script>
    // ---- loading screen watchdog + offline cache (service worker) ----------
    (function () {
      var doc = document;
      var loading = doc.getElementById("pp-loading");
      var title = doc.getElementById("pp-loading-title");
      var sub = doc.getElementById("pp-loading-sub");
      var retry = doc.getElementById("pp-retry");
      var bootT0 = Date.now();
      var booted = false;
      var failed = false;
      var receiverReady = (typeof window.launchPyxel === "function");
      var sawContext = false;

      // The runtime script is loaded before this script runs: if launchPyxel is
      // missing, the CDN could not be reached (for example, first visit offline).
      function showError() {
        if (failed || booted) return;
        failed = true;
        title.textContent = "よみこめませんでした";
        sub.textContent = "ネットに つながっているか たしかめて、\nもういちど よみこんでね";
        loading.classList.remove("pp-hide");
        loading.style.display = "";
        loading.classList.add("pp-err");
      }
      retry.addEventListener("click", function (e) {
        e.preventDefault();
        e.stopPropagation();
        location.reload();
      });

      // ---- offline cache: warm the service worker with what the game loaded --
      var warmStarted = false;
      function warmCache() {
        if (warmStarted) return;
        try {
          if (!("serviceWorker" in navigator) || !navigator.serviceWorker.controller) return;
          var base = location.origin + location.pathname.replace(/[^/]*$/, "");
          var seen = {};
          var urls = [];
          function add(u) {
            if (!u || seen[u]) return;
            if (!/^https?:/.test(u)) return;
            seen[u] = 1;
            urls.push(u);
          }
          add(base + "index.html");
          var entries = performance.getEntriesByType ? performance.getEntriesByType("resource") : [];
          entries.forEach(function (e) { add(e.name); });
          if (urls.length < 3) return;       // the runtime has not loaded yet
          // also keep the page URL itself and the runtime shell images
          add(location.origin + location.pathname);
          warmStarted = true;
          navigator.serviceWorker.controller.postMessage({ type: "pp-warm", urls: urls });
        } catch (e) {}
      }

      function checkBoot() {
        var ctx = window.pyxelContext;
        if (ctx) sawContext = true;
        if (ctx && typeof ctx.hasFatalError === "function") {
          try {
            if (ctx.hasFatalError()) { showError(); return; }
          } catch (e) {}
        }
        if (!receiverReady && !sawContext) {
          // wait a moment in case the browser is still executing the loader
          if (Date.now() - bootT0 > 1800) { showError(); return; }
          return;
        }
        // The canvas is created early; the game prompt is ready once Python has
        // loaded and resolveInput exists (that is also when every runtime file
        // has been fetched, so the offline cache can be warmed reliably).
        var canvas = doc.getElementById("canvas");
        var ready = !!(ctx && typeof ctx.resolveInput === "function");
        if (canvas && ready && !booted) {
          booted = true;
          if (!receiverReady) receiverReady = true;
          loading.classList.add("pp-hide");
          setTimeout(function () { loading.style.display = "none"; }, 400);
        }
        if (booted) warmCache();
        if (!booted && Date.now() - bootT0 > 30000) showError();
      }

      var bootTimer = setInterval(function () {
        checkBoot();
        if (booted || failed) clearInterval(bootTimer);
      }, 300);

      // Register the offline service worker (works on https and localhost).
      if ("serviceWorker" in navigator) {
        window.addEventListener("load", function () {
          try {
            navigator.serviceWorker.register("./sw.js").then(function () {
              return navigator.serviceWorker.ready;
            }).then(function () {
              warmCache();
              navigator.serviceWorker.addEventListener("controllerchange", function () {
                warmStarted = false;
                warmCache();
              });
            }).catch(function () {});
          } catch (e) {}
        });
      }
    })();
  </script>
</body>
</html>
HTML
touch "$DIST/.nojekyll"

# ---- home-screen icons, favicons and manifest.json (stdlib-only generator) ----
"$PYTHON" "$ROOT/scripts/make_icons.py" "$DIST" >/dev/null

# ---- 5. offline service worker (cache name changes with every build) ----------
VER="$( (cat "$DIST/index.html"; cat "$ROOT/main.py") | sha256sum | cut -c1-12 )"
sed "s/__PP_VER__/${VER}/" > "$DIST/sw.js" <<'SW'
// PUNI PLAYROOM offline helper: keeps the page and the Pyxel / Pyodide
// runtime (all served from kitao.dev) in the browser cache after one visit.
const VER = "__PP_VER__";
const CACHE = "puni-playroom-" + VER;
const SHELL = new URL("./index.html", self.registration.scope).href;
const EXTRA = ["./manifest.json", "./apple-touch-icon.png", "./icon-192.png",
               "./icon-512.png", "./icon-maskable-512.png",
               "./favicon-32.png", "./favicon-16.png"];

self.addEventListener("install", function (event) {
  event.waitUntil(
    caches.open(CACHE).then(function (cache) {
      var extra = EXTRA.map(function (p) {
        return new URL(p, self.registration.scope).href;
      });
      return cache.addAll([SHELL].concat(extra)).catch(function () { return null; });
    }).then(function () { return self.skipWaiting(); })
  );
});

self.addEventListener("activate", function (event) {
  event.waitUntil(
    caches.keys().then(function (keys) {
      return Promise.all(keys.filter(function (k) {
        return k.indexOf("puni-playroom-") === 0 && k !== CACHE;
      }).map(function (k) { return caches.delete(k); }));
    }).then(function () { return self.clients.claim(); })
  );
});

function store(request, response) {
  if (!response) return;
  if (response.ok || response.type === "opaque") {
    var copy = response.clone();
    caches.open(CACHE).then(function (cache) {
      cache.put(request, copy).catch(function () {});
    });
  }
}

self.addEventListener("fetch", function (event) {
  var req = event.request;
  if (req.method !== "GET") return;
  var url;
  try { url = new URL(req.url); } catch (e) { return; }

  if (req.mode === "navigate") {
    // Online: always pick up the newest page (and refresh the offline copy).
    // Offline: serve the cached page instead.
    event.respondWith(
      fetch(req).then(function (res) {
        store(SHELL, res);
        return res;
      }).catch(function () {
        return caches.match(SHELL, { ignoreSearch: true }).then(function (hit) {
          return hit || Response.error();
        });
      })
    );
    return;
  }

  var sameOrigin = url.origin === self.location.origin;
  var runtime = url.hostname === "kitao.dev";
  if (!sameOrigin && !runtime) return;

  event.respondWith(
    caches.match(req).then(function (hit) {
      if (hit) return hit;
      return fetch(req).then(function (res) {
        store(req, res);
        return res;
      });
    })
  );
});

self.addEventListener("message", function (event) {
  var data = event.data || {};
  if (data.type !== "pp-warm" || !Array.isArray(data.urls)) return;
  var urls = data.urls.filter(function (u) {
    try {
      var url = new URL(u, self.registration.scope);
      return url.origin === self.location.origin || url.hostname === "kitao.dev";
    } catch (e) { return false; }
  });
  event.waitUntil(
    caches.open(CACHE).then(function (cache) {
      return Promise.all(urls.map(function (u) {
        return cache.match(u).then(function (hit) {
          if (hit) return null;
          return fetch(u, { mode: "cors", credentials: "omit" }).then(function (res) {
            if (res && (res.ok || res.type === "opaque")) return cache.put(u, res);
          }).catch(function () {});
        });
      }));
    })
  );
});
SW

echo "Built $DIST/index.html ($(wc -c < "$DIST/index.html" | tr -d ' ') bytes) + sw.js ($(wc -c < "$DIST/sw.js" | tr -d ' ') bytes) + icons & manifest.json"
echo "Play locally:  cd \"$ROOT\" && python3 -m http.server 8000 --directory dist"
echo "Then open:    http://localhost:8000/"
