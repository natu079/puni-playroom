# 公開・広報用ファイル

PUNI PLAYROOM の公開ページ・記事の下書きと素材です。

| 内容 | 場所 |
| --- | --- |
| itch.io ページ文面・設定 | `store/itch/page.md` |
| itch.io 公開手順・Devlog下書き | `store/itch/SUBMISSION.md` |
| note 記事の下書き | `store/note/article.md` |
| Zenn 記事の下書き（frontmatter付き） | `store/zenn/article.md` |
| カバー・スクリーンショット | `store/screenshots/` |
| 公開状況の記録 | `store/submission-tracker.md` |

## アップロード用ZIP

`release/puni-playroom-itch.zip` は `dist/` の中身（`index.html` ほか9ファイル）をZIP直下にまとめたものです。`release/` は `.gitignore` 済みなので、必要に応じて次の手順で作り直します。

```sh
bash scripts/build_web.sh
mkdir -p release
(cd dist && zip -q -FS -r ../release/puni-playroom-itch.zip \
  index.html sw.js manifest.json apple-touch-icon.png icon-192.png \
  icon-512.png icon-maskable-512.png favicon-32.png favicon-16.png)
```

## スクリーンショット一覧

- `itch-cover-630x500.png` … itch.io カバー（630×500）
- `note-eyecatch-1280x670.png` … note 見出し画像（1280×670）
- `01-menu-960x720.png` … メニュー画面
- `02-classic-games-960x720.png` … かず・すうじ・ピンボール・うけとめ の2×2
- `03-new-games-960x720.png` … カーリング・バスケ・たいほう・わなげ の2×2
- `04-gallery-1920x720.png` … 8あそびのギャラリー
