#!/usr/bin/env bash
# Build the browser version of PUNI PLAYROOM with Pyxel's official HTML exporter.
#
# Requirements:
#   python3 (3.11+) with pyxel==3.0.8 installed
# Output:
#   dist/index.html  (loads the Pyxel web runtime from kitao.dev / Pyodide CDN)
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

if [ ! -f "$STAGE/puni-playroom/puni-playroom.html" ]; then
  echo "error: pyxel app2html did not produce puni-playroom.html" >&2
  exit 1
fi

DIST="$ROOT/dist"
rm -rf "$DIST"
mkdir -p "$DIST"

# Wrap the exporter's snippet in a proper HTML document.
cat > "$DIST/index.html" <<'HTML'
<!doctype html>
<html lang="ja">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
  <title>PUNI PLAYROOM | ぷにぷに あそびば</title>
  <meta name="description" content="2〜3歳から楽しめる、さわって遊ぶやさしいゲーム集。ぷにぷに・ふうせん・おえかき・あわあわ・つみき・がっき・いないいないばあ・ぬりえ・もぐら・まとあて・さかな・ドライブの12のあそび。失敗も時間制限もありません。">
</head>
<body>
  <noscript>PUNI PLAYROOM を遊ぶには JavaScript を有効にしてください。</noscript>
HTML
# The exporter starts with a bare `<!doctype html>` line; keep the script tags.
tail -n +2 "$STAGE/puni-playroom/puni-playroom.html" >> "$DIST/index.html"
cat >> "$DIST/index.html" <<'HTML'
</body>
</html>
HTML
touch "$DIST/.nojekyll"

echo "Built $DIST/index.html ($(wc -c < "$DIST/index.html" | tr -d ' ') bytes)"
echo "Play locally:  cd \"$ROOT\" && python3 -m http.server 8000 --directory dist"
echo "Then open:    http://localhost:8000/"
