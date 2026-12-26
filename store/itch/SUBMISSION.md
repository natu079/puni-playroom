# itch.io 公開手順・チェックリスト

itch.io は審査なし・無料で HTML5 ゲームを公開できます。PUNI PLAYROOM はすでにブラウザ版が完成しているので、ZIP をアップロードするだけで公開できます。

## 公開結果（2026-12-27）

- **公開済み（Public）**
- 公開URL：https://natunoastudio.itch.io/puni-playroom
- 管理画面：https://itch.io/game/edit/5768264 （Game ID: `5768264`、Upload ID: `21971592`）
- Devlog：https://natunoastudio.itch.io/puni-playroom/devlog/1915007/puni-playroom-is-out-52-gentle-mini-games-for-little-ones
- アカウント：`natunoastudio`
- 設定：Kind=HTML / "This file will be played in the browser" / Embed=Click to launch in fullscreen / Mobile friendly ON / No payments / Genre=Educational / Tags 9個 / Comments有効 / Visibility=Public
- AI Disclosure：**Yes — Graphics, Sounds, Code**（Text & Dialog は未選択）。補足文：「Developed with AI (LLM) assistance for the source code, pixel-art drawing code, and MML music. No image-generation or audio-generation services were used. All content was reviewed and tested by the developer before release.」
- アップロード済み：`release/puni-playroom-itch.zip`（155,702 bytes・9ファイル）、カバー `itch-cover-630x500.png`、スクリーンショット4枚（01-menu → 02-classic → 03-new → 04-gallery の順）
- ページ文面：`store/itch/page.md` の英語ロング説明＋日本語紹介を掲載。ショート説明は120字制限に合わせ115字版を使用
- 公開確認：未ログインでページ HTTP 200・タイトル「Puni Playroom by natunoastudio」を確認。「Run game」から itch の iframe（`html-classic.itch.zone`）でゲームが起動し、メニュー表示・クリック開始・Service Worker 制御・コンソールエラー0件を確認済み

## ZIP の作り直し

```sh
bash scripts/build_web.sh
mkdir -p release
(cd dist && zip -q -FS -r ../release/puni-playroom-itch.zip \
  index.html sw.js manifest.json apple-touch-icon.png icon-192.png \
  icon-512.png icon-maskable-512.png favicon-32.png favicon-16.png)
```

`dist/` と `release/` は `.gitignore` 済みです。

## 公開手順

1. **itch.io にログイン**
   - https://itch.io/login から `natunoastudio` でログイン
2. **新規ゲームページを作る**
   - https://itch.io/game/new を開く
   - すでに `Puni Playroom` の下書きがないか Dashboard で確認する
   - Title：`Puni Playroom`
3. **プロジェクト種別とアップロード**
   - Kind of project：**HTML**
   - `release/puni-playroom-itch.zip` をアップロード
   - **"This file will be played in the browser"** を ON
4. **表示設定**
   - Embed options：**Click to launch in fullscreen** を推奨
     - ページ内埋め込みにする場合は 960×720 など
   - **Mobile friendly** を ON
   - Pricing：**No payments**（無料）
   - Genre：**Educational**（迷ったら Other）
   - Tags：`kids, family, toddler, preschool, minigames, cute, pixel-art, relaxing, touch-friendly`
5. **ページ内容を入力**
   - `store/itch/page.md` の Title / Short description / Long description を貼り付け
   - Cover：`store/screenshots/itch-cover-630x500.png`
   - Screenshots：`01-menu-960x720.png`, `02-classic-games-960x720.png`, `03-new-games-960x720.png`, `04-gallery-1920x720.png` の順でアップロード
   - AI 生成に関する質問（AI Disclosure）：**Yes** を選び、**Code / Graphics / Sound** を選択
     - 補足欄：「Developed with AI (LLM) assistance for the source code, pixel-art drawing code, and MML music. No image-generation or audio-generation services were used. All content was reviewed and tested by the developer before release.」
     - 画像生成AI・音声生成AIは未使用だが、コード・描画コード・MMLはAI支援で作成
   - Visibility：最初は Draft / Restricted のまま保存
6. **公開前の確認（シークレットウィンドウで）**
   - [ ] 起動ボタンからゲームがロードされる（黒画面・404・無限ローディングがない）
   - [ ] メニューが13ページ・52枚のカードで表示される
   - [ ] 最終ページのカーリング／バスケ／たいほう／わなげ が起動する
   - [ ] タップ・ドラッグ・キーボードのどれでも反応する
   - [ ] 音が出る。メニュー右上のスピーカーで消音・再開できる
   - [ ] 家ボタン・シャッフルボタン・全画面ボタンが動く
   - [ ] 横向き案内（縦向き時）が表示される
   - [ ] スマホ幅・タブレット幅・PC幅で表示が崩れない
   - [ ] コンソールにエラーが出ていない
7. **公開**
   - Visibility を **Public** に変更して保存
   - 公開URL https://natunoastudio.itch.io/puni-playroom に未ログインでアクセスでき、DRAFT 表記がないことを確認
   - `store/submission-tracker.md` に公開日・URL・確認結果を記録

## 公開後の Devlog 下書き（英語）

Title：`Puni Playroom is out: 52 gentle mini games for little ones`

```text
Puni Playroom (ぷにぷに あそびば) is now available to play for free in your browser!

It's a collection of 52 tiny, no-fail mini-games made for little ones around ages 2–5. No reading, no timers, no scores, no losing — just swipe through 13 pages of picture cards and tap one to play. Every game reacts to touch, mouse, any keyboard key, and any gamepad button.

There are no ads, no purchases, and no analytics. You can add it to your home screen on a tablet or phone, and after the first load it works offline too.

Play here: https://natunoastudio.itch.io/puni-playroom
Full collection & source: https://natu079.github.io/puni-playroom/ · https://github.com/natu079/puni-playroom

Have fun, and please let me know which game your little one likes best!
```

## 任意：butler / API で自動アップロード

itch.io は公式 CLI `butler` と API キーで CI からアップロードできます。初回は itch.io の Settings → API keys でキーを作成し、`butler login` または `BUTLER_API_KEY` を設定します。

```sh
butler push release/puni-playroom-itch.zip natunoastudio/puni-playroom:html5 --userversion 1.0.0
```

初回のみ、itch.io の Edit game ページで Kind=HTML / "played in the browser" の設定が必要です。API キーは GitHub Secrets などに置き、ログやリポジトリには出さないでください。
