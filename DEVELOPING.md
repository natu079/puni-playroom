# 改造ガイド（あそびの追加・廃止）

このゲームは **`main.py` 1ファイル**に、メニュー・全あそび・音・画面切り替えがまとまっています。
あそびの追加・廃止は、基本的に **`main.py` の中ほどの `GAME_SPECS`（ゲームのカタログ）に1行足す／1行消す** だけでできます。

## 全体の地図（`main.py`）

上から順に、次のような並びです。

1. **色・効果音の番号・画面サイズなどの定数**（`WIDTH`, `HEIGHT`, `PINK`, `SND_*` など）
2. **共通の部品**（`Particle`, `Creature`, `Activity`, 星や音符の描画関数）
3. **あそびのクラス**（`PokeActivity`, `BalloonActivity`, … `RingActivity`）
   - どのクラスも `Activity` を継承し、`setup()` / `update(dt, inp)` / `draw()` を持ちます。
   - 必要なら `enter()`（画面に入り直したときの処理）も書けます。
4. **`GAME_SPECS`（ゲームのカタログ）** … **追加・廃止はここだけ**。あそびの並び順＝シーン番号（1始まり）になります。
5. **`MenuActivity`** … メニューの絵カード。`_icon_poke` のような **カードの絵を描くメソッド**が並びます。
6. **`App`** … 画面の切り替え（`open_scene` / 丸いワイプ）、BGM、音のON/OFF、シャッフル。

```
GAME_SPECS の1行
   ├─ シーン番号（1..N）        … 行の位置から自動で決まる
   ├─ メニューのカード（TILES）  … 行の色と CARD_ORDER から自動で作る
   ├─ カードの絵（ICONS）        … キー名から _icon_<小文字> を自動で探す
   └─ シャッフルの行き先         … 全シーンから自動で選ぶ
```

そのため、以前のように `App.scenes`・`MenuActivity.TILES`・`ICONS` を手でそろえる必要はありません。

---

## あそびを追加する

例として「HELLO（にこにこ あいさつ）」というあそびを足す手順です。

### 1. あそびのクラスを書く

`RingActivity` の後、`GAME_SPECS` の前に追加します。いちばん短いあそびは `CannonActivity` や `DominoActivity` なので、コピーして中身を変えるのが早いです。

```python
class HelloActivity(Activity):
    """Wave back at a friendly star (5 taps make a party)."""

    STARS_NEEDED = 5

    def setup(self):
        self.stars = 0
        self.idle_t = 0.0

    def enter(self):
        self.idle_t = 0.0

    def update(self, dt, inp):
        if inp.pressed or inp.any_pressed:       # 指・マウス・どのキー・どのパッドでも
            self.stars = min(self.STARS_NEEDED, self.stars + 1)
            self.play(2, SND_NOTE_BASE + ((self.stars - 1) % 8))
            self._burst_all(120.0, 90.0, n=6, speed=48.0)
            self.idle_t = 0.0
        elif inp.held:
            self.idle_t = 0.0
        else:
            self.idle_t += dt
        self._update_particles(dt)

    def draw(self):
        pyxel.rect(0, 0, WIDTH, HEIGHT, SLATE)   # 毎フレーム全体を描き直す
        self._draw_particles()
        if self.idle_t > 2.0:                    # 何もしないと指さしの手で案内
            self.draw_hand_hint(120.0, 96.0, self.app.time)
        draw_star_row(120.0, 14.0, self.STARS_NEEDED, self.stars,
                      empty_col=NAVY, gap=12)
```

お約束ごと:

- **失敗・時間制限・文章はなし**。押せば必ず何か起きるようにします。
- **`inp.any_pressed` を必ず受ける**（どのキー・ゲームパッドでも反応）。`inp.pressed` は画面のタップ／クリックです。
- `draw()` の最初で画面全体（`240×180`）を塗ります。塗り忘れると、前にいた画面の絵が残ります。
- 5回成功で「パーティー」（`party_t` を 2秒ほど、紙吹雪 `_confetti(36)`、`SND_FANFARE`）にすると、ほかのあそびと気分がそろいます。書き方は `CannonActivity._start_party` などを見てください。
- 音は `self.play(チャンネル, 効果音番号)`、`self.queue(遅らせる秒数, チャンネル, 効果音番号)` で鳴らします。音番号はファイル冒頭の `SND_*` です。

### 2. カードの絵を書く

`MenuActivity` に `_icon_<キー名の小文字>` というメソッドを追加します。キー名が `HELLO` なら `_icon_hello` です。

```python
    def _icon_hello(self, g, cx, cy, t):
        g.circ(cx, cy, 12, NAVY)
        g.circ(cx, cy, 10, YELLOW)
        g.circ(cx - 4, cy - 2, 2, NAVY)
        g.circ(cx + 4, cy - 2, 2, NAVY)
        g.line(cx - 4, cy + 4, cx + 4, cy + 4, CRIMSON)
        sparkle(cx + 14, cy - 12, WHITE, 2, g=g)
```

- 絵はカードの中央 `(cx, cy)` を中心に、だいたい **横 ±18・縦 ±16px** に収めます（1.5倍されて表示されます）。
- `g` は拡大・移動用のペンで、使えるのは `pset / line / rect / rectb / circ / circb / elli / tri` だけです。
- `sparkle(...)` には `g=g` を渡すと拡大にも対応します。
- 既存の `_icon_*` をコピーして少し変えるのが一番簡単です。

### 3. カタログに1行足す

`GAME_SPECS` に次の1行を追加します。

```python
    GameSpec("HELLO", HelloActivity, MINT, NAVY, bgm=4),
```

| 項目 | 意味 |
| --- | --- |
| `"HELLO"` | カードのキー。英大文字。絵のメソッド名は `_icon_hello` になる |
| `HelloActivity` | 手順1で作ったクラス |
| `MINT` | カード上部の色。画面が丸く切り替わるときの色にもなる |
| `NAVY` | カードのふちの色 |
| `bgm=4` | ながれるBGM（`0`〜`5`）。下の「BGM」参照 |

これだけで、シーン番号・メニューのカード・カードの絵・シャッフルの候補に自動で入ります。
**末尾に足した場合は、デッキの最後のページに自動で並びます。**

### 4. 並び順を決めたいとき（任意）

メニューのカードの並びは `MenuActivity.CARD_ORDER` で決まります。
最初のページに出したい、お気に入りのあそびの近くに置きたいときだけ、`"HELLO"` を好きな位置に書き足します。

- `CARD_ORDER` に書かなかったあそびは、**カタログ順で末尾に自動追加**されます。
- 4枚で1ページ。ページ数と下の点の数は自動で増減します。

### 5. テストを足す

`tests/test_sim.py` の末尾近くに、既存のあそびのテスト（例: `CurlingTests`）をまねて追加します。

```python
class HelloTests(Base):
    def setUp(self):
        super().setUp()
        self.scene("HELLO")                      # キー名で開ける
        self.s = self.app.scene_by_key["HELLO"]
        px._state["log"].clear()

    def test_tap_scores_and_draws(self):
        self.s.update(DT, m.Inp(px=120.0, py=90.0, pressed=True))
        self.assertEqual(self.s.stars, 1)
        self.s.draw()
```

`Base.setUp()` の `self.poke = ...` の並びに `self.hello = by_key["HELLO"]` を足すと、`Base` のほかのテストからも `self.hello` で使えます。

### 6. 動かして確かめる

```sh
python3 tests/test_sim.py          # ロジックテスト
bash scripts/build_web.sh          # Web 版を dist/ にビルド
python3 -m http.server 8000 --directory dist
# http://localhost:8000/ を開く
```

---

## あそびを廃止する

1. `GAME_SPECS` からそのあそびの行を消します。
   - `MenuActivity.CARD_ORDER` に残っていても無視されます（消してもOK）。
   - `HelloActivity` クラスや `_icon_hello` は残っていても使われません。すっきりさせたいときだけ消します。
2. `tests/test_sim.py` から、そのあそび専用のテストクラスを消します。
3. 件数やページの並びを見ているテストを合わせます（下の「件数が変わるとき」）。
4. README のあそび一覧・スクリーンショットを必要に応じて更新します。

シーン番号はカタログの位置から自動で振り直されます。テストの多くは番号ではなくキー名（`"BOWLING"` など）で開いているので、**後ろのあそびのテストがずれる心配はありません**。

---

## 件数が変わるときに直すテスト

次のテストは「52あそび・13ページ」という現在の数をあえて確認しているので、追加・廃止したら新しい数に合わせてください。

- `CatalogueTests.test_game_specs_is_the_single_source_of_truth` … `len(specs) == 52`
- `MenuAndAppTests.test_initial_menu_and_draw` … シーン数 `53`、カード `52`、ページ数 `13`、最後のカード
- `MenuAndAppTests.test_menu_mixes_new_favourites_into_the_first_pages` … カード総数、最終ページの中身、ページ数ぶんの描画ループ
- `MenuGridTests.test_big_arrows_and_page_dots_turn_pages` … 点の数 `13` と両端の x 座標
- `MenuGridTests` の「最後のページへ折り返す」テスト … 最後のカード番号（今は `48` と `49` など）

---

## よく使う変更

### 色やBGMを変える

`GAME_SPECS` の行の `fill` / `edge`（色）と `bgm`（曲）を書き換えるだけです。

| `bgm` | 曲 | 主なあそび |
| --- | --- | --- |
| `0` | やさしい毎日の曲 | メニュー、ぷにぷに、おえかき、がっき、ぬりえ など |
| `1` | はずむ曲 | ふうせん、つみき、もぐら、まとあて、かず、すうじ など |
| `2` | 夜のオルゴール | はなび、はみがき、つり、おほしさま、にじ、とけい など |
| `3` | 行進曲 | おどろう、ブランコ、でんしゃ、ゆきだるま、ロボット など |
| `4` | おひさまスキップ | あわあわ、おはな、うけとめ、バスケ、わなげ |
| `5` | おまつり | どこだ？、ボーリング、カーリング、たいほう |

曲そのものを増やすときは、`App._setup_audio()` の MML と `pyxel.musics[n]`、ファイル冒頭の `BGM*` 番号、テストの音枠チェックを追加します（`pyxel.musics` は全8枠、効果音は全64枠で今は 52 まで使用）。

### 新しい効果音を足す

ファイル冒頭の `SND_*` に空いている番号（今は 53〜63）を足し、`App._setup_audio()` の効果音定義に MML を書きます。テストの「音の定義」チェックにも追加してください。

---

## 気をつけること

- **`main.py` は1ファイルのまま**にしています（`scripts/build_web.sh` が `main.py` だけを Pyxel に渡すため）。分割せず、この1ファイルの中でカタログ管理しています。
- `draw()` は毎フレーム画面全体を描き直す（前の画面が残らないように）。
- 画像・音声ファイルは使いません。絵は `pyxel` の図形、音は MML でコードから作ります。
- 文字はゲーム内に出しません（読めない子でも遊べるように、絵と音と星だけ）。
- カードの絵は `ZoomPen` の対応メソッドだけを使います（`g.text` などはありません）。
- シーンの `bgm` は起動時にカタログから各インスタンスへ渡されます。クラスに `bgm = ...` を書く必要はありません。
