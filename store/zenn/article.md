---
title: "Pyxelで2〜3歳向けミニゲーム集を52本作った：子ども優先の設計と、1行で追加・廃止できるカタログ"
emoji: "🧸"
type: "tech"
topics: ["pyxel", "python", "ゲーム制作", "個人開発", "設計"]
published: false
---

![PUNI PLAYROOM のゲーム画面](https://raw.githubusercontent.com/natu079/puni-playroom/main/docs/gallery.webp)

2〜3歳くらいの小さな子ども向けに、Pyxel（Python）でミニゲーム集を作りました。名前は「ぷにぷに あそびば / PUNI PLAYROOM」、全13ページ・52あそびです。

- あそぶ：<https://natu079.github.io/puni-playroom/>
- ソース：<https://github.com/natu079/puni-playroom>
- 改造ガイド：<https://github.com/natu079/puni-playroom/blob/main/DEVELOPING.md>

無料・広告なし・課金なし・アクセス解析なしで公開しています。この記事では、子ども向けにどう設計したかと、52本を無理なく管理するために `GAME_SPECS` という1つのカタログへ集約した話を書きます。

※この記事は、AIの支援を受けて下書き・構成し、内容を確認・加筆して公開しています。

## 子ども優先の設計

小さい子向けのゲームでありがちな「読めないと進めない」「失敗して終わる」「広告が入る」「いきなり音が大きい」を避けました。

- **文字を読まなくてOK**：メニューは絵だけのカード。ゲーム内に説明文は出しません。
- **失敗・時間制限・スコアなし**：何を押しても、どこを触っても必ず反応します。
- **どの入力でも反応**：タップ・ドラッグに加えて、キーボードのどのキーでも、ゲームパッドのどのボタンでも反応します（`Esc` を除く）。
- **大きな当たり判定**：家ボタンは半径20px、シャッフルボタンは半径18px。カードは104×64pxで、1ページに2×2の4枚です。
- **タップとスワイプを見分ける**：10px以内の動きならタップ、それ以上ならページめくり。カードを押したまま少し動かしても、誤ってゲームが始まりません。
- **指さしヒント**：メニューで1.6秒何もしないと、指さしの手が「ここをタップしてね」と教えます。
- **シャッフル**：家ボタンの右の緑のボタンで、直近3回に遊んだあそびを避け、なるべくBGMが変わる先へ直接ジャンプします。
- **音のON/OFF**：メニュー右上のスピーカーボタンで消音でき、設定は `localStorage` に保存します。ゲーム中は `M` キーも普通のキーとして反応させます。
- **オフライン対応**：一度読み込めば、サービスワーカーがページ・アイコン・Pyxel/Pyodide をキャッシュします。

画面は 240×180・16色パレット・30fps です。画像ファイルと音声ファイルは使わず、絵はすべて `rect` / `circ` / `elli` / `tri` などの図形、音はすべて MML から合成しています。BGMは6曲で、各あそびに `bgm` を割り当てています。

## 全体構成

本体は `main.py` の1ファイルです。ビルドでは `pyxel package` と `pyxel app2html` に `main.py` を渡すので、分割せず1ファイルのままにしています。

構成は上から順に、定数 → 共通部品（`Particle` / `Creature` / `Activity`）→ あそびのクラス（`PokeActivity` … `RingActivity`）→ **`GAME_SPECS`** → `MenuActivity` → `App` です。

各あそびは `Activity` を継承して `setup()` / `update(dt, inp)` / `draw()` を実装します。成功回数は `stars`、お祝いは `party_t`、何もしない時間は `idle_t` で持つのが定番です。

## 52本を支える `GAME_SPECS` カタログ

最初はあそびを増やすたびに、`App.scenes`、メニューの `TILES`、`ICONS` の3か所を手でそろえていました。52本になると間違えやすく、追加・廃止のたびに番号がずれるのが大変でした。

そこで、あそびの登録を `GameSpec` のタプル1か所に集約しました。

```python
class GameSpec:
    __slots__ = ("key", "cls", "fill", "edge", "bgm", "icon")

    def __init__(self, key, cls, fill, edge, bgm=0):
        self.key = key
        self.cls = cls
        self.fill = fill      # カード上部・ワイプの色
        self.edge = edge      # カードのふち色
        self.bgm = bgm        # 0..5
        self.icon = "_icon_" + key.lower()


GAME_SPECS = (
    GameSpec("BOWLING", BowlingActivity, CREAM, NAVY, bgm=5),
    GameSpec("DOMINO", DominoActivity, PURPLE, NAVY, bgm=1),
    # ...
    GameSpec("CURLING", CurlingActivity, SLATE, TEAL, bgm=5),
    GameSpec("BASKET", BasketActivity, BROWN, NAVY, bgm=4),
    GameSpec("CANNON", CannonActivity, GRAY, MAROON, bgm=5),
    GameSpec("RING", RingActivity, MINT, PURPLE, bgm=4),
)
```

`App` はこの並び順からシーンを作ります。シーン番号は「メニューが0、あそびが1..N」で、位置から自動で決まります。

```python
self.scenes = [self.menu]
self.scene_by_key = {}
self.key_to_scene_index = {}
for i, spec in enumerate(GAME_SPECS, 1):
    scene = spec.cls(self)
    scene.bgm = spec.bgm
    self.scenes.append(scene)
    self.scene_by_key[spec.key] = scene
    self.key_to_scene_index[spec.key] = i
```

テストからは `app.scene_by_key["BOWLING"]` や `app.index_of("BOWLING")` で引けます。以前は `scenes[33]` のような番号でテストしていたので、途中にゲームを足すとテストがずれていました。いまはキー名で書けるので、末尾に追加するかぎり既存テストはそのまま通ります。

### カードの並びとアイコンもカタログから

メニューのカード順は `MenuActivity.CARD_ORDER` にキーを並べます。書かなかったあそびは末尾に自動で追加され、消したあそびのキーが残っていても無視されます。

```python
CARD_ORDER = (
    "POKE", "BALLOONS", "SCRIBBLE", "BUBBLES",
    "BLOCKS", "MUSIC", "PEEKABOO", "PINBALL",
    # ...
    "CURLING", "BASKET", "CANNON", "RING",
)
TILES, ICONS = _cards_from_catalogue(CARD_ORDER)
```

`_cards_from_catalogue()` は、カタログの順番からシーン番号を引き、`CARD_ORDER` にないものを末尾に足して、`TILES` と `ICONS` を作ります。アイコン名はキーから `_icon_<小文字>` と決めているので、`MenuActivity` に `_icon_curling` のようなメソッドを書くだけでカードの絵が表示されます。

これで、あそびの追加は「クラスを書く」「`_icon_名前` を書く」「`GAME_SPECS` に1行足す」の3ステップ、廃止は「`GAME_SPECS` から1行消す」だけになりました。ページ数と下の点の数も `PER_PAGE = 4` から自動計算されます。詳しい手順は [DEVELOPING.md](https://github.com/natu079/puni-playroom/blob/main/DEVELOPING.md) にまとめています。

## Web版まわりの工夫

Pyxel 公式の HTML エクスポート（`pyxel app2html`）をベースに、`scripts/build_web.sh` で次の後処理をしています。

- **仮想ゲームパッドを無効化**：エクスポートに埋まっている `gamepad: "enabled"` を `"disabled"` に書き換えます。画面を直接触ると、その場所がそのままゲームに届きます。
- **全画面ボタンと横向き案内**：右上に丸い全画面ボタンを追加。全画面中は `Esc` を横取りして、ゲームに届かず全画面解除だけにします。縦向きのときは「よこむきに すると おおきく あそべます」と出します。
- **読み込み画面**：真っ白を避けるため「ぷにぷに よみこみ中…」と3つのまるが動く画面を表示します。読み込めなかったときは保護者向けの案内と「もういちど よみこむ」ボタンを出します。
- **サービスワーカーでオフライン化**：`dist/sw.js` を書き出し、ページ・マニフェスト・アイコンを先読みします。Pyxel と Pyodide の読み込み中に `performance` へ記録された URL を、起動後に `postMessage` でワーカーへ渡してキャッシュします。2回目以降はオフラインでも起動します。
- **ホーム画面アイコンとマニフェスト**：以前はホーム画面に追加すると真っ黒な「P」のアイコンになっていました。`apple-touch-icon` と `manifest.json` を用意し、`scripts/make_icons.py` が標準ライブラリ（`zlib` / `struct`）だけで PNG を生成するようにしました。絵はゲーム内の ぷに と同じタッチで描いたコード描画です。

## ハマったところと回帰テスト

### ボーリングのピンの残像

ボーリングのピンが倒れてレーンの外に飛んだあと、カーペットの上に跡が残るバグがありました。原因は `BowlingActivity.draw()` が壁とレーンしか描き直しておらず、画面の隅をクリアしていなかったことです。

```python
def draw(self):
    t = self.app.time
    # 毎フレーム先に画面全体をクリアする
    pyxel.rect(0, 0, WIDTH, HEIGHT, CREAM)
    pyxel.rect(0, 0, WIDTH, 84, NAVY)
    # ...
```

再発を防ぐため、`pyxel.rect` を差し替えて最初の呼び出しを確認するテストを追加しました。

```python
def test_draw_clears_the_whole_screen_every_frame(self):
    s = self.s
    calls = []
    orig = px.rect

    def rec(x, y, w, h, *a, **k):
        calls.append((x, y, w, h))
        return orig(x, y, w, h, *a, **k)

    px.rect = rec
    try:
        s.draw()
    finally:
        px.rect = orig
    self.assertEqual(calls[0], (0, 0, m.WIDTH, m.HEIGHT))
```

### BGMのMMLは先に検証する

BGMは `pyxel.musics[0..5]` にリードとベースの2チャンネルずつ登録しています。新しい曲を足すときは、実際の Pyxel を起動して `pyxel.sounds[i].mml("...")` に通し、エラーなくパースできるかと長さを先に確認しました。ブラウザで鳴らないことに気づくより、手元で検証したほうが早いです。効果音は 52 番まで使い、空き枠は 53〜63 番です。

### テストは偽 Pyxel で動かす

Pyxel を起動しないとテストできないと面倒なので、`tests/fake_pyxel.py` に描画・音・入力を記録するだけの偽モジュールを用意しました。ロジックテストは **303件** あり、`python3 tests/test_sim.py` で数秒で終わります。

- メニューのスワイプ・フリック・点・矢印・キーボード/パッド操作
- シャッフル（直近3回を避ける、BGMが変わる先を優先）
- 音のON/OFF、6曲の切り替え
- 52あそびそれぞれの成功パターンとパーティー、リセット
- カタログとメニューの自動生成
- ボーリングの全画面クリアなど回帰テスト

## まとめ

小さな子ども向けのゲームは、派手な演出よりも「読まなくても遊べる」「失敗しない」「どこを触っても反応する」の積み重ねが大事だと感じました。開発面では、登録場所を `GAME_SPECS` の1か所に集めたことで、52本でも追加・廃止が怖くなくなりました。

無料で公開しているので、よかったらお子さんと遊んでみてください。フィードバックをもらえるとうれしいです。

- あそぶ：<https://natu079.github.io/puni-playroom/>
- ソース：<https://github.com/natu079/puni-playroom>
- 改造ガイド：<https://github.com/natu079/puni-playroom/blob/main/DEVELOPING.md>
