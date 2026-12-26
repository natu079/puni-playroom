"""Headless logic tests for PUNI PLAYROOM using a stand-in `pyxel` module.

Run with:  python3 tests/test_sim.py      (no Pyxel install needed)
"""

import importlib.util
import math
import os
import random
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import fake_pyxel  # noqa: E402

px = fake_pyxel.install()

_spec = importlib.util.spec_from_file_location("puni_playroom_main", os.path.join(ROOT, "main.py"))
m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m)

DT = m.DT
M = px.MOUSE_BUTTON_LEFT
# centres of the four cards in the 2x2 grid on every menu page
CARD_CENTERS = ((64.0, 55.0), (176.0, 55.0), (64.0, 123.0), (176.0, 123.0))


class Base(unittest.TestCase):
    def setUp(self):
        st = px._state
        st["held"].clear()
        st["pressed"].clear()
        st["log"].clear()
        st["mx"] = 0.0
        st["my"] = 0.0
        st["quit"] = False
        self.app = m.App()
        # re-seed and rebuild every activity so the random layouts are repeatable
        self.app.rng.seed(20261225)
        for sc in self.app.scenes:
            sc.rng = self.app.rng
            sc.setup()
            sc.enter()
        # let the short start-up input lock elapse
        for _ in range(15):
            self.app.update()
        st["log"].clear()
        self.menu = self.app.scenes[0]
        self.poke = self.app.scenes[1]
        self.balloon = self.app.scenes[2]
        self.scribble = self.app.scenes[3]
        self.wash = self.app.scenes[4]
        self.blocks = self.app.scenes[5]
        self.music = self.app.scenes[6]
        self.peekaboo = self.app.scenes[7]
        self.coloring = self.app.scenes[8]
        self.mole = self.app.scenes[9]
        self.target = self.app.scenes[10]
        self.aquarium = self.app.scenes[11]
        self.drive = self.app.scenes[12]
        self.shapes = self.app.scenes[13]
        self.garden = self.app.scenes[14]
        self.roll = self.app.scenes[15]
        self.puchi = self.app.scenes[16]
        self.dance = self.app.scenes[17]
        self.slide = self.app.scenes[18]
        self.doko = self.app.scenes[19]
        self.fireworks = self.app.scenes[20]
        self.swing = self.app.scenes[21]
        self.train = self.app.scenes[22]
        self.picnic = self.app.scenes[23]
        self.snowman = self.app.scenes[24]
        st["log"].clear()

    # ---- pointer helpers --------------------------------------------------
    def set_ptr(self, x, y, pressed=False, held=False):
        st = px._state
        st["mx"], st["my"] = float(x), float(y)
        if pressed:
            st["pressed"].add(M)
        if held:
            st["held"].add(M)
        else:
            st["held"].discard(M)

    def release(self):
        px._state["held"].discard(M)
        px._state["pressed"].discard(M)

    def press_at(self, x, y):
        self.set_ptr(x, y, pressed=True, held=True)
        self.app.update()
        px._state["pressed"].discard(M)

    def hold_at(self, x, y):
        self.set_ptr(x, y, held=True)
        self.app.update()

    def release_at(self, x, y):
        self.set_ptr(x, y, held=False)
        self.app.update()

    def key(self, key):
        px._state["pressed"].add(key)
        self.app.update()
        px._state["pressed"].discard(key)

    def scene(self, idx):
        self.app.open_scene(idx)
        px._state["log"].clear()

    def tap_at(self, x, y):
        """A quick finger tap: press, then lift in the same place."""
        self.set_ptr(x, y, pressed=True, held=True)
        self.app.update()
        px._state["pressed"].discard(M)
        self.set_ptr(x, y, held=False)
        self.app.update()

    def drag(self, x0, y0, x1, y1, steps=8, release=True):
        """Drag the pointer from one point to another (in game coords)."""
        self.set_ptr(x0, y0, pressed=True, held=True)
        self.app.update()
        px._state["pressed"].discard(M)
        for i in range(1, steps + 1):
            u = i / float(steps)
            self.set_ptr(x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, held=True)
            self.app.update()
        if release:
            self.set_ptr(x1, y1, held=False)
            self.app.update()

    def settle_wipe(self, n=40):
        """Advance frames until the iris transition has finished."""
        for _ in range(n):
            if self.app.wipe is None:
                return
            self.app.update()
        self.assertIsNone(self.app.wipe)

    def menu_snap(self, n=40):
        """Let the page slide finish without any pointer input."""
        for _ in range(n):
            if abs(self.menu.page_pos - self.menu.page) < 1e-9:
                return
            self.menu.update(m.DT, m.Inp())
        self.assertAlmostEqual(self.menu.page_pos, self.menu.page, places=6)

    def pick_card(self, i):
        """Jump straight to card i (0..23) on its 2x2 menu page."""
        menu = self.menu
        if self.app.scene_index != 0:
            self.app.open_scene(0)
        i %= len(menu.TILES)
        menu.sel = i
        menu.page = float(i // menu.PER_PAGE)
        menu.page_pos = menu.page
        menu.drag = None
        menu.kbd = False
        px._state["log"].clear()

    def open_from_menu(self, i):
        """Pick card i, tap it, and let the wipe finish."""
        self.pick_card(i)
        self.tap_at(*CARD_CENTERS[i % self.menu.PER_PAGE])
        self.settle_wipe()
        px._state["log"].clear()

    def flush_q(self, n=14):
        for _ in range(n):
            self.app._update_sfx_q()

    def plays(self):
        return [e for e in px._state["log"] if e[0] == "play"]

    def freeze(self, scene):
        """Stop wandering / blinking / ambient notes for deterministic tests."""
        for c in getattr(scene, "creatures", []):
            c.move_t = 1e9
            c.tx, c.ty = c.x, c.y
            c.note_t = 1e9
            c.blink_t = 1e9
            c.blink = 0.0
        for c in (getattr(scene, "kero", None), getattr(scene, "usa", None),
                  getattr(scene, "puni", None), getattr(scene, "piyo", None)):
            if c is not None:
                c.move_t = 1e9
                c.tx, c.ty = c.x, c.y
                c.note_t = 1e9
                c.blink_t = 1e9
                c.blink = 0.0


# ===========================================================================
# Menu & app-level flow
# ===========================================================================


class MenuAndAppTests(Base):
    def test_initial_menu_and_draw(self):
        app = self.app
        self.assertEqual(app.scene_index, 0)
        self.assertIs(app.scene, self.menu)
        self.assertEqual(len(app.scenes), 25)
        self.assertEqual(self.menu.sel, 0)
        self.assertEqual((self.menu.page, self.menu.page_pos), (0.0, 0.0))
        self.assertEqual(len(self.menu.TILES), 24)
        self.assertEqual([t[1] for t in self.menu.TILES], list(range(1, 25)))
        self.assertEqual(len(app.scenes) - 1, len(self.menu.TILES))
        self.assertEqual(len(self.menu.ICONS), 24)
        self.assertEqual(self.menu.PER_PAGE, 4)
        self.assertEqual(self.menu.n_pages, 6)
        self.assertEqual(self.menu.TILES[0][1:3], (1, m.PINK))
        self.assertEqual(self.menu.TILES[-1][1:3], (24, m.SLATE))
        self.assertIsNone(app.wipe)
        app.draw()
        for _ in range(20):
            app.update()
            app.draw()
        # after a quiet pause the gentle pointing-hand hint appears
        for _ in range(80):
            app.update()
        self.assertGreater(self.menu.idle_t, self.menu.HINT_DELAY)
        app.draw()

    def test_tap_centre_card_opens_each_scene_after_wipe(self):
        app = self.app
        for i in range(len(self.menu.TILES)):
            self.pick_card(i)
            px._state["log"].clear()
            self.tap_at(*CARD_CENTERS[i % self.menu.PER_PAGE])
            # the iris wipe has started, but the scene changes half-way through
            self.assertIsNotNone(app.wipe)
            self.assertEqual(app.wipe["index"], i + 1)
            self.assertEqual(app.wipe["col"], self.menu.TILES[i][2])
            self.assertEqual((app.wipe["x"], app.wipe["y"]),
                             CARD_CENTERS[i % self.menu.PER_PAGE])
            self.assertEqual(app.wipe["phase"], 0)
            self.assertEqual(app.scene_index, 0)
            self.assertEqual(app._wipe_radius(), 0.0)
            # input is swallowed during the grow phase
            self.key(px.KEY_ESCAPE)
            self.assertEqual(app.scene_index, 0)
            for _ in range(40):
                app.update()
                if app.scene_index != 0:
                    break
            self.assertEqual(app.scene_index, i + 1)
            self.assertIs(app.scene, app.scenes[i + 1])
            self.assertIsNotNone(app.wipe)
            self.assertEqual(app.wipe["phase"], 1)
            self.settle_wipe()
            self.assertIsNone(app.wipe)
            app.draw()
            # home button: iris wipe back to the card that was just played
            self.tap_at(m.HOME_X, m.HOME_Y)
            self.assertIsNotNone(app.wipe)
            self.assertEqual(app.wipe["index"], 0)
            self.assertEqual(app.wipe["col"], m.CREAM)
            self.settle_wipe()
            self.assertEqual(app.scene_index, 0)
            self.assertIs(app.scene, self.menu)
            page = float(i // self.menu.PER_PAGE)
            self.assertEqual((self.menu.sel, self.menu.page, self.menu.page_pos),
                             (i, page, page))
            app.draw()

    def test_tap_outside_the_cards_does_not_open_anything(self):
        app = self.app
        self.pick_card(0)
        for x, y in ((120, 8), (50, 176), (120, 80), (4, 40), (236, 100)):
            self.tap_at(x, y)
            self.assertIsNone(app.wipe)
            self.assertEqual(app.scene_index, 0)
            self.assertEqual(self.menu.sel, 0)
            self.assertEqual(self.menu.page, 0.0)
            self.assertIsNone(self.menu.drag)
            self.app.draw()

    def test_keyboard_moves_around_the_grid_and_confirm_opens(self):
        menu = self.menu
        self.assertEqual((menu.sel, menu.page), (0, 0.0))
        self.assertFalse(menu.kbd)
        self.key(px.KEY_RIGHT)
        self.assertEqual(menu.sel, 1)
        self.assertTrue(menu.kbd)
        # right from the right-hand column flips to the next page's left column
        self.key(px.KEY_RIGHT)
        self.assertEqual((menu.sel, menu.page), (4, 1.0))
        self.menu_snap()
        self.assertEqual(menu.page_pos, 1.0)
        self.key(px.KEY_DOWN)
        self.assertEqual(menu.sel, 6)
        # left from the left-hand column flips to the previous page's right column
        self.key(px.KEY_LEFT)
        self.assertEqual((menu.sel, menu.page), (3, 0.0))
        self.menu_snap()
        self.assertEqual(menu.page_pos, 0.0)
        self.key(px.KEY_LEFT)
        self.assertEqual(menu.sel, 2)
        self.menu_snap()
        # up / down simply toggle rows
        self.key(px.KEY_UP)
        self.assertEqual(menu.sel, 0)
        self.menu_snap()
        self.key(px.KEY_UP)
        self.assertEqual(menu.sel, 2)
        self.key(px.KEY_DOWN)
        self.assertEqual(menu.sel, 0)
        self.app.draw()
        # left from the top-left card slides back round to the last page
        self.key(px.KEY_LEFT)
        self.assertEqual((menu.sel, menu.page), (21, -1.0))
        menu.update(DT, m.Inp())                     # the page slides over to it
        self.assertLess(menu.page_pos, 0.0)          # ...easing towards -1.0
        self.assertGreater(menu.page_pos, -1.0)
        self.menu_snap()
        self.assertEqual(menu.page_pos, -1.0)
        self.app.draw()
        # and right from there wraps forward to the first page again
        self.key(px.KEY_RIGHT)
        self.assertEqual((menu.sel, menu.page), (0, 0.0))
        self.menu_snap()
        self.assertEqual(menu.page_pos, 0.0)
        self.key(px.KEY_DOWN)
        self.assertEqual(menu.sel, 2)
        # Space confirms and starts a wipe to SCRIBBLE (card 2)
        self.key(px.KEY_SPACE)
        self.assertIsNotNone(self.app.wipe)
        self.assertEqual(self.app.wipe["index"], 3)
        self.assertFalse(self.menu.kbd)
        self.settle_wipe()
        self.assertEqual(self.app.scene_index, 3)

    def test_each_confirm_key_opens_the_selected_card(self):
        for key in (px.KEY_SPACE, px.KEY_RETURN, px.KEY_Z, px.KEY_A,
                    px.GAMEPAD1_BUTTON_A, px.GAMEPAD1_BUTTON_START):
            self.pick_card(14)                 # ROLL: page 3, bottom-left
            self.key(key)
            self.assertIsNotNone(self.app.wipe, key)
            self.assertEqual(self.app.wipe["index"], 15, key)
            self.assertEqual(self.app.wipe["col"], m.SLATE, key)
            self.assertEqual((self.app.wipe["x"], self.app.wipe["y"]),
                             CARD_CENTERS[2], key)
            self.settle_wipe()
            self.assertEqual(self.app.scene_index, 15, key)
            self.app.open_scene(0)

    def test_gamepad_dpad_moves_selection_and_wraps(self):
        self.key(px.GAMEPAD1_BUTTON_DPAD_RIGHT)
        self.assertEqual(self.menu.sel, 1)
        self.key(px.GAMEPAD1_BUTTON_DPAD_RIGHT)
        self.assertEqual((self.menu.sel, self.menu.page), (4, 1.0))
        self.menu_snap()
        self.key(px.GAMEPAD1_BUTTON_DPAD_LEFT)
        self.assertEqual((self.menu.sel, self.menu.page), (1, 0.0))
        self.menu_snap()
        self.key(px.GAMEPAD1_BUTTON_DPAD_LEFT)
        self.assertEqual(self.menu.sel, 0)
        self.key(px.GAMEPAD1_BUTTON_DPAD_LEFT)
        self.assertEqual((self.menu.sel, self.menu.page), (21, -1.0))
        self.menu_snap()
        self.key(px.GAMEPAD1_BUTTON_DPAD_RIGHT)
        self.assertEqual((self.menu.sel, self.menu.page), (0, 0.0))
        self.menu_snap()
        self.key(px.GAMEPAD1_BUTTON_DPAD_DOWN)
        self.assertEqual(self.menu.sel, 2)
        self.key(px.GAMEPAD1_BUTTON_DPAD_UP)
        self.assertEqual(self.menu.sel, 0)

    def test_home_button_returns_to_menu_from_every_scene(self):
        for idx in range(1, len(self.app.scenes)):
            self.scene(idx)
            self.app.draw()
            self.set_ptr(m.HOME_X, m.HOME_Y, pressed=True, held=True)
            self.app.update()
            px._state["pressed"].discard(M)
            self.assertIsNotNone(self.app.wipe, idx)
            self.assertEqual(self.app.wipe["index"], 0, idx)
            self.assertEqual(self.app.wipe["col"], m.CREAM, idx)
            self.assertEqual(self.app.scene_index, idx)   # not switched yet
            self.release()
            self.settle_wipe()
            self.assertEqual(self.app.scene_index, 0, idx)
            self.assertIs(self.app.scene, self.menu, idx)
            self.app.draw()
            px._state["log"].clear()

    def test_home_button_is_big_and_never_leaks_into_an_activity(self):
        self.assertEqual((m.HOME_R, m.HOME_HIT), (14, 20.0))
        self.scene(1)
        kero = next(c for c in self.poke.creatures if c.kind == "kero")
        # put Kero right behind the home button to prove the press is consumed
        kero.x, kero.y = float(m.HOME_X), float(m.HOME_Y)
        kero.ax, kero.ay = kero.x, kero.y
        kero.tx, kero.ty = kero.x, kero.y
        self.press_at(m.HOME_X, m.HOME_Y)
        self.assertIsNotNone(self.app.wipe)
        self.release()
        self.settle_wipe()
        self.assertEqual(self.app.scene_index, 0)
        self.assertEqual(self.poke.total_pokes, 0)
        self.assertEqual(kero.pokes, 0)
        # even 19px off-centre counts as a press on the big round button
        self.scene(2)
        self.press_at(m.HOME_X + 19.0, m.HOME_Y)
        self.assertIsNotNone(self.app.wipe)
        self.assertEqual(self.app.wipe["index"], 0)
        self.release()
        self.settle_wipe()
        self.assertEqual(self.app.scene_index, 0)
        self.assertEqual(self.balloon.step_note, 0)

    def test_escape_goes_home_with_wipe_then_quits_from_menu(self):
        self.scene(2)
        self.key(px.KEY_ESCAPE)
        self.assertIsNotNone(self.app.wipe)
        self.assertEqual(self.app.wipe["index"], 0)
        self.assertEqual(self.app.scene_index, 2)      # still mid-transition
        self.assertEqual(self.balloon.step_note, 0)    # Escape is not an "any key"
        self.settle_wipe()
        self.assertEqual(self.app.scene_index, 0)
        self.assertEqual(self.balloon.step_note, 0)
        self.assertFalse(px._state["quit"])
        self.key(px.KEY_ESCAPE)
        self.assertTrue(px._state["quit"])

    def test_scene_state_persists_when_coming_back(self):
        self.freeze(self.poke)
        self.open_from_menu(0)              # POKE
        self.assertEqual(self.app.scene_index, 1)
        self.press_at(120, 84)              # Kero
        self.release()
        kero = next(c for c in self.poke.creatures if c.kind == "kero")
        self.assertEqual(kero.pokes, 1)
        self.press_at(m.HOME_X, m.HOME_Y)
        self.release()
        self.settle_wipe()
        self.assertEqual(self.app.scene_index, 0)
        self.assertEqual((self.menu.sel, self.menu.page, self.menu.page_pos),
                         (0, 0.0, 0.0))
        # tapping the same card again re-opens the same scene
        self.tap_at(*CARD_CENTERS[0])
        self.settle_wipe()
        self.assertEqual(self.app.scene_index, 1)
        self.assertEqual(self.poke.total_pokes, 1)
        self.assertEqual(kero.pokes, 1)

    def test_menu_remembers_a_card_on_a_later_page(self):
        self.open_from_menu(17)             # SLIDE: page 4, top-right
        self.assertEqual(self.app.scene_index, 18)
        self.tap_at(m.HOME_X, m.HOME_Y)
        self.settle_wipe()
        self.assertEqual(self.app.scene_index, 0)
        self.assertEqual((self.menu.sel, self.menu.page, self.menu.page_pos),
                         (17, 4.0, 4.0))
        self.app.draw()
        # a different card on the same page opens straight from there
        self.tap_at(*CARD_CENTERS[0])       # bottom-left cell: DANCE (16)
        self.settle_wipe()
        self.assertEqual(self.app.scene_index, 17)
        self.assertEqual(self.menu.sel, 16)
        self.assertEqual(self.menu.page, 4.0)

    def test_open_scene_clears_queued_sfx_and_same_scene_is_noop(self):
        self.scene(1)
        self.app.queue_sfx(0.05, 3, m.SND_POP)
        self.app.open_scene(2)
        self.assertEqual(self.app.sfx_q, [])
        self.scene(3)
        self.app.open_scene(3)
        self.assertEqual(self.app.scene_index, 3)
        # queued sfx fires when its delay elapses
        self.app.queue_sfx(0.05, 3, m.SND_FANFARE)
        for _ in range(3):
            self.app.update()
        self.assertIn(("play", 3, m.SND_FANFARE), px._state["log"])

    def test_every_key_and_pad_button_is_any_pressed_but_escape_is_not(self):
        self.scene(1)
        self.freeze(self.poke)
        for key in m.ANY_KEYS:
            before = self.poke.total_pokes
            self.key(key)
            self.assertEqual(self.poke.total_pokes, before + 1, key)
        # escape is deliberately not in ANY_KEYS
        self.assertNotIn(px.KEY_ESCAPE, m.ANY_KEYS)
        self.assertEqual(len(set(m.ANY_KEYS)), len(m.ANY_KEYS))

    def test_holding_a_key_does_not_repeat(self):
        self.scene(1)
        self.freeze(self.poke)
        px._state["held"] = {px.KEY_SPACE}
        for _ in range(20):
            self.app.update()
        px._state["held"].clear()
        self.assertEqual(self.poke.total_pokes, 0)

    def test_pointer_mapping_and_audio_definitions(self):
        self.scene(1)
        # mouse press at an empty spot makes sparkles, not a creature poke
        self.press_at(4, 176)
        self.release()
        self.assertEqual(self.poke.total_pokes, 0)
        self.assertTrue(self.poke.particles)
        self.assertIn(("play", 3, m.SND_POP), px._state["log"])
        # audio definitions
        for i in range(m.SND_NOTE_BASE, m.SND_NOTE_BASE + 8):
            self.assertTrue(px.sounds[i].text.startswith("T220"))
        for i in range(m.SND_DRUM_BASE, m.SND_DRUM_BASE + 5):
            self.assertTrue(px.sounds[i].text.startswith("T320"))
        for slot in (m.SND_POP, m.SND_LEVEL, m.SND_FANFARE, m.SND_BALLOON,
                     m.SND_CLEAN, m.SND_SPARKLE, m.SND_TOK, m.SND_PEEK,
                     m.SND_BOING, m.SND_TOOT, m.SND_MUNCH, m.SND_WATER,
                     m.SND_BELL, m.SND_WHEE, m.SND_BOOM, m.SND_WHISTLE,
                     m.SND_SWOOSH, m.BGM_LEAD, m.BGM_BASS):
            self.assertTrue(px.sounds[slot].text, slot)
        for slot in m.VOICE.values():
            self.assertTrue(px.sounds[slot].text)
        self.assertEqual(len(px.musics[0].channels), 2)

    def test_random_tour_through_every_scene_without_crashing(self):
        app = self.app
        rng = random.Random(2026)
        app.rng.seed(99)
        for step in range(1200):
            if step % 90 == 0:
                app.open_scene(rng.randrange(len(app.scenes)))
            r = rng.random()
            if r < 0.35:
                px._state["pressed"].add(rng.choice(m.ANY_KEYS))
            elif r < 0.8:
                px._state["mx"] = rng.uniform(0, m.WIDTH)
                px._state["my"] = rng.uniform(0, m.HEIGHT)
                if rng.random() < 0.35:
                    px._state["pressed"].add(M)
                if rng.random() < 0.8:
                    px._state["held"].add(M)
                else:
                    px._state["held"].discard(M)
            elif r < 0.9:
                px._state["held"].discard(M)
            app.update()
            px._state["pressed"].clear()
            if step % 3 == 0:
                app.draw()
        self.assertFalse(px._state["quit"])


# ===========================================================================
# Menu 2x2 page grid: swipes, arrows, dots, tapping cards
# ===========================================================================


class MenuGridTests(Base):
    def test_swipe_left_and_right_flicks_turn_the_page(self):
        menu = self.menu
        # a short 30px flick left anywhere on the grid brings in the next page
        self.drag(120, 82, 90, 82, steps=4)
        self.assertEqual((menu.page, menu.sel), (1.0, 4))
        self.assertIn(("play", 3, m.SND_SPARKLE), px._state["log"])
        self.assertIn(("play", 2, m.SND_NOTE_BASE + 1), px._state["log"])
        self.assertIsNone(self.app.wipe)
        self.assertEqual(self.app.scene_index, 0)
        self.assertGreater(menu.page_pos, 0.0)       # still easing in
        self.assertLess(menu.page_pos, 1.0)
        self.menu_snap()
        self.assertEqual(menu.page_pos, 1.0)
        # flick right goes back to the first page
        px._state["log"].clear()
        self.drag(120, 82, 152, 82, steps=4)
        self.assertEqual((menu.page, menu.sel), (0.0, 0))
        self.assertIn(("play", 2, m.SND_NOTE_BASE + 0), px._state["log"])
        self.menu_snap()
        self.assertEqual(menu.page_pos, 0.0)
        # flick right again wraps gently round to the very last page
        self.drag(120, 82, 152, 82, steps=4)
        self.assertEqual((menu.page, menu.sel), (-1.0, 20))
        self.assertIn(("play", 2, m.SND_NOTE_BASE + 5), px._state["log"])
        self.assertLess(menu.page_pos, 0.0)
        self.menu_snap()
        self.assertEqual(menu.page_pos, -1.0)
        self.app.draw()                              # wrapped page draws fine
        # and swiping left from there comes back to POKE
        self.drag(120, 82, 80, 84, steps=5)
        self.assertEqual((menu.page, menu.sel), (0.0, 0))
        self.menu_snap()
        self.assertEqual(menu.page_pos, 0.0)
        self.assertIsNone(self.app.wipe)
        self.assertEqual(self.app.scene_index, 0)
        # dragging anywhere in the grid band turns pages, even off the cards
        self.drag(4, 60, 4 - 40, 60, steps=4)
        self.assertEqual((menu.page, menu.sel), (1.0, 4))
        self.menu_snap()
        self.assertEqual(menu.page_pos, 1.0)
        # ...but dragging across the title strip does nothing
        self.drag(120, 10, 60, 10, steps=4)
        self.assertEqual((menu.page, menu.sel), (1.0, 4))
        self.menu_snap()
        self.assertEqual(menu.page_pos, 1.0)
        self.assertIsNone(self.menu.drag)
        self.assertIsNone(self.app.wipe)

    def test_pages_follow_the_finger_and_snap_to_the_nearest_page(self):
        menu = self.menu
        step = menu.PAGE_STEP
        self.set_ptr(180, 60, pressed=True, held=True)   # on the BALLOONS card
        self.app.update()
        px._state["pressed"].discard(M)
        self.set_ptr(140, 60, held=True)
        self.app.update()
        self.assertEqual(menu.sel, 1)
        self.assertAlmostEqual(menu.page_pos, 40.0 / step, places=5)
        self.assertIsNone(self.app.wipe)                 # dragging never opens
        self.set_ptr(44, 60, held=True)
        self.app.update()
        self.assertAlmostEqual(menu.page_pos, 136.0 / step, places=5)
        self.assertEqual(menu.sel, 5)                    # crossed half: MUSIC
        self.assertIn(("play", 2, m.SND_NOTE_BASE + 1), px._state["log"])
        self.assertTrue(any(p.kind == "star" for p in menu.particles))
        self.set_ptr(10, 60, held=True)
        self.app.update()
        self.assertAlmostEqual(menu.page_pos, 170.0 / step, places=5)
        self.app.draw()                                  # draws fine mid-drag
        self.assertIsNone(self.app.wipe)
        self.assertEqual(self.app.scene_index, 0)
        self.set_ptr(10, 60, held=False)
        self.app.update()
        self.assertEqual((menu.page, menu.sel), (1.0, 5))
        self.menu_snap()
        self.assertEqual(menu.page_pos, 1.0)
        self.assertEqual(self.app.scene_index, 0)
        # a slow short drag under half a page snaps straight back
        self.drag(160, 60, 140, 60, steps=4)
        self.assertEqual((menu.page, menu.sel), (1.0, 5))
        self.menu_snap()
        self.assertEqual(menu.page_pos, 1.0)
        # dragging past half a page settles on the next page even when slow
        self.drag(160, 60, 160 - 150, 60, steps=6)
        self.assertEqual((menu.page, menu.sel), (2.0, 9))
        self.menu_snap()
        self.assertEqual(menu.page_pos, 2.0)
        self.assertEqual(self.app.scene_index, 0)

    def test_tiny_wobble_on_a_card_opens_it_but_a_short_drag_does_not(self):
        menu = self.menu
        # press, wobble 5px, release on BALLOONS: counts as a tap -> opens it
        self.set_ptr(176, 55, pressed=True, held=True)
        self.app.update()
        px._state["pressed"].discard(M)
        self.set_ptr(181, 57, held=True)
        self.app.update()
        self.set_ptr(181, 57, held=False)
        self.app.update()
        self.assertIsNotNone(self.app.wipe)
        self.assertEqual((self.app.wipe["index"], self.app.wipe["col"]), (2, m.YELLOW))
        self.assertEqual((self.app.wipe["x"], self.app.wipe["y"]), (176.0, 55.0))
        self.settle_wipe()
        self.assertEqual(self.app.scene_index, 2)
        # home again; the menu is still on page 0 and remembers BALLOONS
        self.tap_at(m.HOME_X, m.HOME_Y)
        self.settle_wipe()
        self.assertEqual((menu.sel, menu.page, menu.page_pos), (1, 0.0, 0.0))
        # a 30px drag that starts on a card turns the page instead of opening
        self.drag(176, 55, 146, 55, steps=5)
        self.assertEqual((menu.page, menu.sel), (1.0, 5))
        self.menu_snap()
        self.assertIsNone(self.app.wipe)
        self.assertEqual(self.app.scene_index, 0)
        # a 14px sideways drag snaps straight back and never opens either
        self.drag(176, 55, 162, 55, steps=4)
        self.assertEqual((menu.page, menu.sel), (1.0, 5))
        self.menu_snap()
        self.assertEqual(menu.page_pos, 1.0)
        self.assertEqual(self.app.scene_index, 0)
        self.assertIsNone(self.app.wipe)
        # a small vertical wobble on a later-page card still counts as a tap
        self.drag(176, 55, 178, 63, steps=4)
        self.assertIsNotNone(self.app.wipe)
        self.assertEqual(self.app.wipe["index"], 6)       # MUSIC
        self.assertEqual((self.app.wipe["x"], self.app.wipe["y"]), (176.0, 55.0))
        self.settle_wipe()
        self.assertEqual(self.app.scene_index, 6)

    def test_big_arrows_and_page_dots_turn_pages(self):
        menu = self.menu
        # big round arrow buttons flip exactly one page
        self.tap_at(*menu.ARROW_R)
        self.assertEqual((menu.page, menu.sel), (1.0, 4))
        self.assertIn(("play", 2, m.SND_NOTE_BASE + 1), px._state["log"])
        self.assertIsNone(self.app.wipe)
        self.menu_snap()
        self.assertEqual(menu.page_pos, 1.0)
        # even 14px off-centre still hits the big arrow
        self.press_at(menu.ARROW_R[0] - 14, menu.ARROW_R[1])
        self.release()
        self.assertEqual((menu.page, menu.sel), (2.0, 8))
        self.menu_snap()
        self.press_at(menu.ARROW_L[0] + 14, menu.ARROW_L[1] + 4)
        self.release()
        self.assertEqual((menu.page, menu.sel), (1.0, 4))
        self.menu_snap()
        self.assertEqual(menu.page_pos, 1.0)
        # holding an arrow does not spin the pages endlessly
        self.set_ptr(menu.ARROW_R[0], menu.ARROW_R[1], pressed=True, held=True)
        self.app.update()
        px._state["pressed"].discard(M)
        for _ in range(10):
            self.app.update()
        self.release()
        self.assertEqual((menu.page, menu.sel), (2.0, 8))
        self.menu_snap()
        # 6 little dots sit in the middle of the bottom strip
        n = menu.n_pages
        self.assertEqual(n, 6)

        def dot_x(i):
            return 92.5 + i * menu.DOT_GAP

        self.assertAlmostEqual(dot_x(0) + dot_x(n - 1), 240.0, places=5)
        self.assertEqual(menu.DOT_Y, 171)
        # tap the far-right dot to jump straight to the last page
        px._state["log"].clear()
        self.tap_at(dot_x(5), menu.DOT_Y + 4)
        self.assertEqual((menu.page, menu.sel), (5.0, 20))
        self.assertIn(("play", 2, m.SND_NOTE_BASE + 5), px._state["log"])
        self.assertIsNone(self.app.wipe)
        self.assertEqual(self.app.scene_index, 0)
        self.menu_snap()
        self.assertEqual(menu.page_pos, 5.0)
        self.app.draw()
        # from the last page the shortest way back to dot 0 is forwards (a wrap)
        self.tap_at(dot_x(0), menu.DOT_Y - 5)
        self.assertEqual((menu.page, menu.sel), (6.0, 0))
        self.menu_snap()
        self.assertEqual(menu.page_pos, 6.0)
        self.assertEqual(menu.page % n, 0)
        self.app.draw()
        # dot 3 from wrapped page 6 goes to page 9 (shows page 3: SHAPES..PUCHI)
        self.tap_at(dot_x(3), menu.DOT_Y)
        self.assertEqual((menu.page, menu.sel), (9.0, 12))
        self.menu_snap()
        self.assertEqual(menu.page_pos, 9.0)
        self.assertEqual(menu.sel, 12)                    # SHAPES
        # a dot band tap that lands on the active dot or far from the dots does nothing
        before = (menu.page, menu.sel)
        self.tap_at(dot_x(3) + 5.0, menu.DOT_Y + 9)       # still nearest dot 3
        self.tap_at(60, menu.DOT_Y)                       # outside the dot strip
        self.tap_at(menu.ARROW_L[0] + 40, menu.DOT_Y)     # gap, no control
        self.assertEqual((menu.page, menu.sel), before)
        self.menu_snap()
        self.assertEqual(menu.page_pos, 9.0)
        self.assertIsNone(self.app.wipe)

    def test_arrow_buttons_and_dots_do_not_start_a_page_drag(self):
        menu = self.menu
        # press the right arrow and drag sideways: the page flips once, no drag
        self.set_ptr(menu.ARROW_R[0], menu.ARROW_R[1], pressed=True, held=True)
        self.app.update()
        px._state["pressed"].discard(M)
        for x in (220, 200, 170):
            self.set_ptr(x, menu.ARROW_R[1], held=True)
            self.app.update()
        self.assertIsNone(menu.drag)
        self.release()
        self.app.update()
        self.assertIsNone(menu.drag)
        self.assertIsNone(self.app.wipe)
        self.assertEqual((menu.page, menu.sel), (1.0, 4))
        self.menu_snap()
        self.assertEqual(menu.page_pos, 1.0)
        # pressing the far-right dot and wiggling only jumps once
        dotx = 92.5 + 5 * menu.DOT_GAP
        self.set_ptr(dotx, menu.DOT_Y, pressed=True, held=True)
        self.app.update()
        px._state["pressed"].discard(M)
        for dx in (-20, -40, -70):
            self.set_ptr(dotx + dx, menu.DOT_Y, held=True)
            self.app.update()
        self.assertIsNone(menu.drag)
        self.assertIsNone(self.app.wipe)
        self.assertEqual(self.app.scene_index, 0)
        self.release()
        self.app.update()
        # dot 5 from page 1 is two steps the short way round (backwards, wrapping)
        self.assertEqual((menu.page, menu.sel), (-1.0, 20))
        self.menu_snap()
        self.assertEqual(menu.page_pos, -1.0)
        self.assertEqual(self.menu.page % menu.n_pages, 5)

    def test_idle_hand_hint_appears_then_any_touch_resets_it(self):
        menu = self.menu
        for _ in range(int((menu.HINT_DELAY + 0.3) / DT)):
            self.app.update()
        self.assertGreater(menu.idle_t, menu.HINT_DELAY)
        self.app.draw()
        # touching the grid gap resets the timer but does not open a game
        self.tap_at(120, 82)
        self.assertLess(menu.idle_t, 0.1)
        self.assertIsNone(self.app.wipe)
        self.assertEqual(menu.page, 0.0)
        self.app.draw()
        for _ in range(int((menu.HINT_DELAY + 0.3) / DT)):
            self.app.update()
        self.assertGreater(menu.idle_t, menu.HINT_DELAY)
        # turning a page resets the timer as well
        self.tap_at(*menu.ARROW_R)
        self.assertLess(menu.idle_t, 0.1)
        self.menu_snap()
        self.assertIsNone(self.app.wipe)
        for _ in range(int((menu.HINT_DELAY + 0.3) / DT)):
            self.app.update()
        self.assertGreater(menu.idle_t, menu.HINT_DELAY)
        # opening a game works while the hint is showing (page 1: PEEKABOO)
        self.tap_at(*CARD_CENTERS[2])
        self.assertIsNotNone(self.app.wipe)
        self.assertEqual(self.app.wipe["index"], 7)
        self.settle_wipe()
        self.assertEqual(self.app.scene_index, 7)
        # and the hint timer starts from scratch back on the menu
        self.tap_at(m.HOME_X, m.HOME_Y)
        self.settle_wipe()
        self.assertEqual((menu.sel, menu.page, menu.page_pos), (6, 1.0, 1.0))
        self.assertLess(menu.idle_t, 0.35)
        self.app.draw()

    def test_draw_all_cards_and_halfway_positions(self):
        menu = self.menu
        for i in range(len(menu.TILES)):
            self.pick_card(i)
            self.app.time += 0.06
            self.app.frame += 1
            self.app.draw()
            menu.update(DT, m.Inp())
            self.assertIsNone(self.app.wipe)
        # keyboard ring drawing works on every page
        for i in (0, 5, 10, 15, 20, 23):
            self.pick_card(i)
            menu.kbd = True
            self.app.draw()
        # a page caught half-way while being dragged still draws nicely
        self.pick_card(0)
        self.set_ptr(200, 60, pressed=True, held=True)
        self.app.update()
        px._state["pressed"].discard(M)
        self.set_ptr(130, 60, held=True)
        self.app.update()
        self.app.draw()
        self.assertGreater(menu.page_pos, 0.2)
        self.release()
        self.app.update()
        self.menu_snap()
        self.app.draw()
        # ...and so does a frame resting exactly between two pages
        self.pick_card(3)
        menu.page_pos = 2.5
        self.app.draw()
        self.assertIsNone(self.app.wipe)

    def test_wipe_locks_input_and_draws_both_sides(self):
        app = self.app
        self.pick_card(6)                      # PEEKABOO: page 1, bottom-left
        self.tap_at(*CARD_CENTERS[2])
        self.assertIsNotNone(app.wipe)
        self.assertEqual(app.wipe["index"], 7)
        self.assertEqual((app.wipe["x"], app.wipe["y"]), (64.0, 123.0))
        self.assertEqual(app.wipe["col"], m.MINT)
        self.assertEqual(app.wipe["phase"], 0)
        self.assertEqual(app._wipe_radius(), 0.0)   # starts from a dot
        app.draw()
        app.update()                                # one frame: now growing
        self.assertGreater(app._wipe_radius(), 0.0)
        app.draw()                                  # growing iris over the menu
        # input is ignored mid-transition
        self.key(px.KEY_RIGHT)
        self.press_at(*CARD_CENTERS[0])
        self.assertEqual(app.wipe["index"], 7)
        self.assertEqual(app.scene_index, 0)
        self.assertEqual((self.menu.sel, self.menu.page), (6, 1.0))
        self.assertIsNone(self.menu.drag)
        self.release()
        for _ in range(10):
            app.update()
            if app.scene_index == 7:
                break
        self.assertEqual(app.scene_index, 7)
        self.assertEqual(app.wipe["phase"], 1)
        self.assertGreater(app._wipe_radius(), 0.0)
        app.draw()                             # shrinking iris over PEEKABOO
        # a press while the iris shrinks is not passed on to the activity
        self.press_at(120, 110)
        self.assertEqual(self.peekaboo.revealed_count, 0)
        self.release()
        self.settle_wipe()
        self.assertIsNone(app.wipe)
        self.assertEqual(app._wipe_radius(), 0.0)
        app.draw()
        # the new scene works normally once the wipe is over
        self.press_at(120, 110)
        self.release()
        self.assertEqual(self.peekaboo.revealed_count, 1)

    def test_start_wipe_ignores_same_scene_and_double_calls(self):
        app = self.app
        app.start_wipe(0, 120, 90, m.PINK)
        self.assertIsNone(app.wipe)
        app.start_wipe(1, 120, 90, m.PINK)
        self.assertIsNotNone(app.wipe)
        app.start_wipe(2, 120, 90, m.MINT)      # ignored while one is running
        self.assertEqual(app.wipe["index"], 1)
        self.assertEqual(app.wipe["col"], m.PINK)
        self.settle_wipe()
        self.assertEqual(app.scene_index, 1)

    def test_tap_card_plays_whoosh_and_wipe_from_its_own_corner(self):
        self.pick_card(19)                    # FIREWORKS: page 4, bottom-right
        px._state["log"].clear()
        self.tap_at(*CARD_CENTERS[3])
        self.assertIn(("play", 3, m.SND_SPARKLE), px._state["log"])
        self.assertIn(("play", 2, m.SND_NOTE_BASE + (19 % 8)), px._state["log"])
        self.assertEqual(self.app.wipe["index"], 20)
        self.assertEqual((self.app.wipe["x"], self.app.wipe["y"]), (176.0, 123.0))
        self.assertEqual(self.app.wipe["col"], m.NAVY)
        self.settle_wipe()
        self.assertEqual(self.app.scene_index, 20)


# ===========================================================================
# POKE
# ===========================================================================


class PokeTests(Base):
    def setUp(self):
        super().setUp()
        self.freeze(self.poke)
        self.s = self.poke

    def tap(self, c, pressed=True, held=True):
        self.s.update(DT, m.Inp(px=c.x, py=c.center_y(), pressed=pressed, held=held))

    def test_setup_and_pointer_poke(self):
        s = self.s
        self.assertEqual(len(s.creatures), 6)
        self.assertEqual([c.kind for c in s.creatures], list(m.SPECIES))
        self.assertEqual((s.theme, s.phrase, s.total_pokes), (0, 0, 0))
        kero = next(c for c in s.creatures if c.kind == "kero")
        s.update(DT, m.Inp(px=120, py=84, pressed=True, held=True))
        self.assertEqual(kero.pokes, 1)
        self.assertEqual((s.phrase, s.total_pokes), (1, 1))
        self.assertGreater(kero.happy, 0.0)
        self.assertGreater(kero.vz, 0.0)
        self.assertIn(("play", 2, m.SND_NOTE_BASE + 0), px._state["log"])
        self.assertIn(("play", 3, m.VOICE["kero"]), px._state["log"])
        # holding still does not poke again
        for _ in range(10):
            s.update(DT, m.Inp(px=120, py=84, held=True))
        self.assertEqual(kero.pokes, 1)

    def test_drag_and_empty_tap_and_trail(self):
        s = self.s
        puni, kero, piyo = s.creatures[0], s.creatures[1], s.creatures[2]
        s.update(DT, m.Inp(px=46, py=92, pressed=True, held=True))
        self.assertEqual((puni.pokes, kero.pokes), (1, 0))
        s.update(DT, m.Inp(px=120, py=84, held=True))
        self.assertEqual(kero.pokes, 1)
        s.update(DT, m.Inp(px=120, py=84, held=True))
        self.assertEqual(kero.pokes, 1)
        s.update(DT, m.Inp(px=194, py=92, held=True))
        self.assertEqual(piyo.pokes, 1)
        self.assertEqual(s.phrase, 3)
        # empty tap + sparkle trail while dragging in empty space
        n_before = len(s.particles)
        s.update(DT, m.Inp(px=10, py=170, pressed=True, held=True))
        self.assertEqual((s.phrase, s.total_pokes), (3, 3))
        self.assertGreater(len(s.particles), n_before)
        for _ in range(4):
            s.update(DT, m.Inp(px=12, py=170, held=True))
        self.assertTrue(any(p.kind == "star" for p in s.particles))

    def test_any_pressed_pokes_a_random_friend(self):
        s = self.s
        s.update(DT, m.Inp(any_pressed=True))
        self.assertEqual(s.total_pokes, 1)
        self.assertEqual(sum(c.pokes for c in s.creatures), 1)
        for _ in range(9):
            s.update(DT, m.Inp(any_pressed=True))
        self.assertEqual(s.total_pokes, 10)

    def test_levels_flower_bow_crown_and_cap(self):
        s = self.s
        puni = s.creatures[0]
        for _ in range(2):
            s.poke(puni)
        self.assertEqual(puni.level, 0)
        s.poke(puni)
        self.assertEqual((puni.level, puni.pokes), (1, 3))
        self.flush_q()
        self.assertIn(("play", 3, m.SND_LEVEL), px._state["log"])
        for _ in range(3):
            s.poke(puni)
        self.assertEqual(puni.level, 2)
        for _ in range(3):
            s.poke(puni)
        self.assertEqual(puni.level, 3)
        for _ in range(4):
            s.poke(puni)
        self.assertEqual((puni.level, puni.pokes), (3, 13))
        # independent per friend
        self.assertEqual(all(c.level == 0 for c in s.creatures[1:]), True)

    def test_phrase_melody_celebration_and_theme_cycle(self):
        s = self.s
        px._state["log"].clear()
        for i in range(m.PHRASE_LEN - 1):
            s.poke(s.creatures[i % 6])
            self.assertEqual(s.phrase, i + 1)
            self.assertIn(("play", 2, m.SND_NOTE_BASE + i), px._state["log"])
        self.assertEqual(s.theme, 0)
        s.poke(s.creatures[0])
        self.assertIn(("play", 2, m.SND_NOTE_BASE + 7), px._state["log"])
        self.assertEqual((s.phrase, s.theme), (0, 1))
        self.assertGreater(s.party_t, 1.5)
        self.assertGreaterEqual(sum(1 for p in s.particles if p.kind == "confetti"), 30)
        self.assertTrue(all(c.happy >= 1.0 and c.vz > 0 for c in s.creatures))
        self.flush_q()
        self.assertIn(("play", 3, m.SND_FANFARE), px._state["log"])
        themes = [s.theme]
        for _ in range(3):
            for _ in range(m.PHRASE_LEN):
                s.poke(s.creatures[0])
            themes.append(s.theme)
        self.assertEqual(themes, [1, 2, 0, 1])

    def test_timeout_free_party_and_draw_all_themes(self):
        s = self.s
        for theme in (0, 1, 2):
            s.theme = theme
            s.party_t = 0.0
            s.draw()
            s.party_t = 1.0
            s.draw()
        s.party_t = 0.0
        s.theme = 0
        for c in s.creatures:
            for lv in (0, 1, 2, 3):
                c.level = lv
                c.happy = 0.0
                c.draw(m.BROWN)
                c.happy = 0.5
                c.draw(m.BROWN)
        s.total_pokes = 0
        s.draw()
        s.total_pokes = 4
        s.idle_t = m.IDLE_HINT_DELAY + 1.0
        s.draw()
        s.idle_t = 0.0
        s.draw()


# ===========================================================================
# BALLOONS
# ===========================================================================


class BalloonTests(Base):
    def setUp(self):
        super().setUp()
        self.freeze(self.balloon)
        self.s = self.balloon

    def live(self):
        return [b for b in self.s.balloons if b["alive"]]

    def test_setup_and_drifting(self):
        s = self.s
        self.assertEqual(len(s.balloons), 6)
        self.assertEqual(len(self.live()), 6)
        self.assertEqual(any(c.kind == "kero" for c in (s.kero, s.usa)), True)
        b = s.balloons[0]
        y0 = b["y"]
        for _ in range(10):
            s.update(DT, m.Inp())
        self.assertLess(b["y"], y0)
        self.assertGreaterEqual(b["y"], -40)

    def test_balloon_rises_off_top_and_respawns_at_bottom(self):
        s = self.s
        b = s.balloons[0]
        b["y"] = -28.0
        b["vy"] = 30.0
        s.update(DT, m.Inp())
        self.assertTrue(b["alive"])
        self.assertGreater(b["y"], m.HEIGHT)

    def test_tap_pops_balloon_and_cheers_spectators(self):
        s = self.s
        b = s.balloons[2]
        b["bx"] = 100.0
        b["x"] = 100.0
        b["y"] = 90.0
        n_before = len(s.particles)
        s.update(DT, m.Inp(px=100.0, py=90.0, pressed=True, held=True))
        self.assertFalse(b["alive"])
        self.assertGreater(b["respawn"], 0.0)
        self.assertEqual(s.step_note, 1)
        self.assertIn(("play", 2, m.SND_NOTE_BASE + 0), px._state["log"])
        self.assertIn(("play", 3, m.SND_BALLOON), px._state["log"])
        self.assertGreater(len(s.particles), n_before)
        self.assertGreater(s.kero.happy, 0.0)
        self.assertGreater(s.kero.vz, 0.0)
        self.assertGreater(s.usa.vz, 0.0)
        # holding on the popped balloon does not pop anything else by itself
        for ob in s.balloons:
            if ob is not b:
                ob["bx"] = 220.0
                ob["x"] = 220.0
                ob["y"] = 150.0
        for _ in range(5):
            s.update(DT, m.Inp(px=100.0, py=90.0, held=True))
        self.assertEqual(s.step_note, 1)

    def test_generous_hit_area_and_empty_tap(self):
        s = self.s
        b = s.balloons[1]
        b["bx"] = 120.0
        b["x"] = 120.0
        b["y"] = 100.0
        b["r"] = 12.0
        s.update(DT, m.Inp(px=120.0 + 18.0, py=100.0, pressed=True, held=True))
        self.assertFalse(b["alive"])
        # empty tap somewhere else: sparkles, no extra note
        s.update(DT, m.Inp(px=4.0, py=176.0, pressed=True, held=True))
        self.assertEqual(s.step_note, 1)
        self.assertIn(("play", 3, m.SND_POP), px._state["log"])

    def test_drag_across_balloons_pops_each_new_one(self):
        s = self.s
        a, b, c = s.balloons[0], s.balloons[1], s.balloons[2]
        for bl, x in ((a, 40.0), (b, 100.0), (c, 160.0)):
            bl["bx"], bl["x"], bl["y"] = x, x, 80.0
        s.update(DT, m.Inp(px=40.0, py=80.0, pressed=True, held=True))
        self.assertEqual([bl["alive"] for bl in (a, b, c)], [False, True, True])
        s.update(DT, m.Inp(px=100.0, py=80.0, held=True))
        self.assertEqual([bl["alive"] for bl in (a, b, c)], [False, False, True])
        s.update(DT, m.Inp(px=100.0, py=80.0, held=True))
        self.assertEqual(s.step_note, 2)
        s.update(DT, m.Inp(px=160.0, py=80.0, held=True))
        self.assertEqual(s.step_note, 3)

    def test_any_key_pops_one_live_balloon_or_sparkles(self):
        s = self.s
        s.update(DT, m.Inp(any_pressed=True))
        self.assertEqual(len(self.live()), 5)
        self.assertEqual(s.step_note, 1)
        for _ in range(5):
            s.update(DT, m.Inp(any_pressed=True))
        self.assertEqual(len(self.live()), 0)
        # none left: key press still gives a sparkle + pop, no note increase
        s.update(DT, m.Inp(any_pressed=True))
        self.assertEqual(s.step_note, 6)

    def test_popped_balloon_respawns_and_notes_cycle(self):
        s = self.s
        b = s.balloons[0]
        b["alive"] = False
        b["respawn"] = 0.02
        s.update(DT, m.Inp())
        self.assertTrue(b["alive"])
        self.assertGreater(b["y"], m.HEIGHT)
        # pop many balloons: melody wraps after 8 notes
        for i in range(9):
            bl = s.balloons[i % 6]
            bl["alive"] = True
            bl["bx"] = bl["x"] = 120.0
            bl["y"] = 60.0
            s.update(DT, m.Inp(px=120.0, py=60.0, pressed=True, held=True))
        notes = [e[2] for e in self.plays() if e[1] == 2]
        self.assertEqual(notes[:9], [m.SND_NOTE_BASE + i for i in list(range(8)) + [0]])

    def test_draw_smoke(self):
        s = self.s
        s.draw()
        for _ in range(20):
            s.update(DT, m.Inp())
            s.draw()
        s.update(DT, m.Inp(any_pressed=True))
        s.draw()


# ===========================================================================
# SCRIBBLE
# ===========================================================================


class ScribbleTests(Base):
    def setUp(self):
        super().setUp()
        self.scene(3)
        self.s = self.scribble
        px._state["log"].clear()

    def test_drag_draws_on_the_ink_layer_with_notes(self):
        s = self.s
        ink = s.ink
        self.assertEqual(len(ink.ops), 0)
        s.update(DT, m.Inp(px=40.0, py=60.0, pressed=True, held=True))
        self.assertGreater(len(ink.ops), 0)
        n1 = len(ink.ops)
        s.update(DT, m.Inp(px=60.0, py=80.0, held=True))
        self.assertGreater(len(ink.ops), n1)
        self.assertIsNotNone(s.last)
        self.assertIsNotNone(s.cursor)
        self.assertIn(("play", 2, m.SND_NOTE_BASE + 0), px._state["log"])
        # dragging for a while plays more melody notes
        for i in range(20):
            s.update(DT, m.Inp(px=60.0 + i * 2.0, py=80.0 + (i % 3), held=True))
        notes = [e[2] for e in self.plays() if e[1] == 2]
        self.assertGreaterEqual(len(notes), 2)
        self.assertEqual(notes[:2], [m.SND_NOTE_BASE, m.SND_NOTE_BASE + 1])
        # releasing clears the stroke & cursor
        s.update(DT, m.Inp(held=False))
        self.assertIsNone(s.last)
        self.assertIsNone(s.cursor)
        # a click (no drag) leaves a dot
        n2 = len(ink.ops)
        s.update(DT, m.Inp(px=120.0, py=100.0, pressed=True, held=True))
        self.assertGreater(len(ink.ops), n2)

    def test_clear_button_erases_everything(self):
        s = self.s
        s.update(DT, m.Inp(px=40.0, py=60.0, pressed=True, held=True))
        s.update(DT, m.Inp(px=90.0, py=100.0, held=True))
        self.assertGreater(len(s.ink.ops), 0)
        s.update(DT, m.Inp(px=m.CLEAR_X, py=m.CLEAR_Y, pressed=True, held=True))
        self.assertEqual(len(s.ink.ops), 0)
        self.assertIsNone(s.last)
        self.assertIn(("play", 3, m.SND_SPARKLE), px._state["log"])
        self.assertTrue(s.particles)

    def test_clear_button_is_big_and_generous(self):
        s = self.s
        self.assertEqual((m.HOME_R, m.CLEAR_HIT), (14, 20.0))
        s.update(DT, m.Inp(px=40.0, py=60.0, pressed=True, held=True))
        self.assertGreater(len(s.ink.ops), 0)
        # 19px off-centre (5px outside the pink eraser drawing) still clears
        s.update(DT, m.Inp(px=m.CLEAR_X - 19.0, py=m.CLEAR_Y + 6.0,
                           pressed=True, held=True))
        self.assertEqual(len(s.ink.ops), 0)
        self.assertIn(("play", 3, m.SND_SPARKLE), px._state["log"])

    def test_outside_paper_does_not_draw(self):
        s = self.s
        # top strip (outside paper, not the buttons)
        s.update(DT, m.Inp(px=120.0, py=8.0, pressed=True, held=True))
        self.assertEqual(len(s.ink.ops), 0)
        # bottom desk margin
        s.update(DT, m.Inp(px=120.0, py=176.0, pressed=True, held=True))
        self.assertEqual(len(s.ink.ops), 0)
        self.assertTrue(s.particles)

    def test_any_key_stamps_magic_doodles(self):
        s = self.s
        s.app.rng.seed(5)
        for kind in range(4):
            s._stamp(120, 90, kind, m.BLUE)
            self.assertGreater(len(s.ink.ops), 0)
        s.ink.cls(0)
        s.update(DT, m.Inp(any_pressed=True))
        self.assertGreater(len(s.ink.ops), 0)
        self.assertIn(("play", 2, m.SND_NOTE_BASE + 0), px._state["log"])
        self.assertIn(("play", 3, m.SND_SPARKLE), px._state["log"])
        self.assertTrue(any(p.kind == "star" for p in s.particles))

    def test_drawing_stops_cleanly_at_the_paper_edge(self):
        s = self.s
        s.update(DT, m.Inp(px=-50.0, py=-50.0, pressed=True, held=True))
        self.assertEqual(len(s.ink.ops), 0)
        s.update(DT, m.Inp(px=12.0, py=35.0, held=True))
        self.assertGreater(len(s.ink.ops), 0)
        self.assertIsNotNone(s.last)
        self.assertGreaterEqual(s.last[0], 8.0)
        self.assertGreaterEqual(s.last[1], 28.0)
        n_ops = len(s.ink.ops)
        s.update(DT, m.Inp(px=400.0, py=400.0, held=True))
        self.assertIsNone(s.last)
        self.assertIsNone(s.cursor)
        self.assertEqual(len(s.ink.ops), n_ops)

    def test_draw_smoke(self):
        s = self.s
        s.draw()
        s.update(DT, m.Inp(px=40.0, py=60.0, pressed=True, held=True))
        s.update(DT, m.Inp(px=100.0, py=100.0, held=True))
        self.app.draw()
        s.update(DT, m.Inp(px=m.CLEAR_X, py=m.CLEAR_Y, pressed=True, held=True))
        self.app.draw()


# ===========================================================================
# BUBBLES (wash the bunny)
# ===========================================================================


class WashTests(Base):
    def setUp(self):
        super().setUp()
        self.freeze(self.wash)
        self.s = self.wash

    def test_setup_spots_are_on_the_bunny(self):
        s = self.s
        self.assertEqual(len(s.spots), 8)
        for sp in s.spots:
            self.assertLessEqual(sp["y"], 128.0)
            self.assertGreaterEqual(sp["x"], s.bx - s.brx)
            self.assertLessEqual(sp["x"], s.bx + s.brx)
        self.assertEqual(s.clean_t, 0.0)

    def test_tap_wipes_a_spot(self):
        s = self.s
        sp = s.spots[0]
        n = len(s.spots)
        s.update(DT, m.Inp(px=sp["x"], py=sp["y"], pressed=True, held=True))
        self.assertEqual(len(s.spots), n - 1)
        self.assertNotIn(sp, s.spots)
        self.assertIn(("play", 2, m.SND_NOTE_BASE + 0), px._state["log"])
        self.assertIn(("play", 3, m.SND_POP), px._state["log"])
        self.assertTrue(any(p.kind == "bubble" for p in s.particles))
        self.assertGreater(s.happy, 0.0)
        self.assertGreater(s.vz, 0.0)

    def test_generous_radius_and_empty_tap(self):
        s = self.s
        sp = s.spots[0]
        s.spots = [sp]  # isolate the spot so the nearest-hit rule is unambiguous
        s.update(DT, m.Inp(px=sp["x"] + sp["r"] + 9.0, py=sp["y"], pressed=True, held=True))
        self.assertEqual(s.spots, [])
        self.assertGreater(s.clean_t, 0.0)
        # a fresh bunny; empty tap on the wall just makes bubbles
        s.clean_t = 0.0
        s.new_spots()
        n = len(s.spots)
        s.update(DT, m.Inp(px=10.0, py=40.0, pressed=True, held=True))
        self.assertEqual(len(s.spots), n)
        self.assertIn(("play", 3, m.SND_POP), px._state["log"])

    def test_drag_wipes_spots_as_you_pass(self):
        s = self.s
        a, b = s.spots[0], s.spots[1]
        s.update(DT, m.Inp(px=a["x"], py=a["y"], pressed=True, held=True))
        self.assertNotIn(a, s.spots)
        self.assertIn(b, s.spots)
        s.update(DT, m.Inp(px=b["x"], py=b["y"], held=True))
        self.assertNotIn(b, s.spots)
        self.assertEqual(len(s.spots), 6)
        # dragging over bubbles on empty wall emits bubbles
        n = len(s.particles)
        for i in range(6):
            s.update(DT, m.Inp(px=10.0 + i, py=60.0, held=True))
        self.assertGreater(len(s.particles), n)

    def test_any_pressed_wipes_random_spot_each_press(self):
        s = self.s
        for i in range(7):
            s.update(DT, m.Inp(any_pressed=True))
            self.assertEqual(len(s.spots), 7 - i)

    def test_cleaning_everything_starts_party_and_respawns_spots(self):
        s = self.s
        for _ in range(7):
            s.update(DT, m.Inp(any_pressed=True))
        self.assertEqual(len(s.spots), 1)
        s.update(DT, m.Inp(any_pressed=True))
        self.assertEqual(len(s.spots), 0)
        self.assertGreater(s.clean_t, 1.5)
        self.assertGreater(s.happy, 1.0)
        self.assertTrue(any(p.kind == "confetti" for p in s.particles))
        self.assertTrue(any(p.kind == "heart" for p in s.particles))
        self.flush_q()
        self.assertIn(("play", 3, m.SND_CLEAN), px._state["log"])
        self.assertIn(("play", 3, m.SND_FANFARE), px._state["log"])
        # draws the celebration nicely
        s.draw()
        # during the party input still makes bubbles / sparkles, no spots
        n = len(s.particles)
        s.update(DT, m.Inp(px=100.0, py=60.0, pressed=True, held=True))
        self.assertGreater(len(s.particles), n)
        self.assertEqual(len(s.spots), 0)
        # party ends -> fresh spots appear
        for _ in range(70):
            s.update(DT, m.Inp())
        self.assertEqual(s.clean_t, 0.0)
        self.assertEqual(len(s.spots), 8)
        self.assertEqual(s.note_i, 0)
        # and they can be wiped again
        s.update(DT, m.Inp(any_pressed=True))
        self.assertEqual(len(s.spots), 7)

    def test_bunny_springs_back_and_blinks(self):
        s = self.s
        s.sq = 1.0
        s.z = 6.0
        s.vz = 30.0
        s.happy = 0.5
        for _ in range(60):
            s.update(DT, m.Inp())
        self.assertAlmostEqual(s.sq, 0.0, places=2)
        self.assertEqual(s.z, 0.0)
        self.assertLessEqual(s.happy, 0.0)
        self.assertGreater(s.blink_t, 0.0)
        self.assertLessEqual(s.blink_t, 4.5)

    def test_draw_smoke(self):
        s = self.s
        s.draw()
        s.update(DT, m.Inp(any_pressed=True))
        s.draw()
        for _ in range(8):
            s.update(DT, m.Inp(any_pressed=True))
        s.draw()
        for _ in range(30):
            s.update(DT, m.Inp())
        s.draw()


# ===========================================================================
# BLOCKS
# ===========================================================================


class BlocksTests(Base):
    def setUp(self):
        super().setUp()
        self.freeze(self.blocks)
        self.s = self.blocks

    def settle(self, n=90):
        for _ in range(n):
            self.s.update(DT, m.Inp())

    def test_tap_adds_a_falling_block_that_lands(self):
        s = self.s
        s.update(DT, m.Inp(pressed=True))
        self.assertEqual(len(s.blocks), 1)
        b = s.blocks[0]
        self.assertEqual((b["i"], b["target"], b["landed"]), (0, 152.0, False))
        self.assertLess(b["y"], b["target"])
        self.assertIn(("play", 2, m.SND_NOTE_BASE + 0), px._state["log"])
        self.assertGreater(s.puni.happy, 0.0)
        self.settle()
        self.assertTrue(b["landed"])
        self.assertEqual(b["y"], 152.0)
        self.assertEqual(s.landed, 1)
        self.assertIn(("play", 3, m.SND_TOK), px._state["log"])
        # wobble swings then calms down
        for _ in range(160):
            s.update(DT, m.Inp())
        self.assertLess(abs(s.wobble), 0.3)

    def test_any_pressed_and_pointer_both_add_blocks(self):
        s = self.s
        s.update(DT, m.Inp(any_pressed=True))
        s.update(DT, m.Inp(pressed=True))
        self.assertEqual(len(s.blocks), 2)
        self.assertEqual(s.blocks[1]["target"], 152.0 - 15.0)
        # holding does not repeat
        for _ in range(10):
            s.update(DT, m.Inp(held=True))
        self.assertEqual(len(s.blocks), 2)

    def test_eight_blocks_party_tumble_and_reset(self):
        s = self.s
        for i in range(8):
            s.update(DT, m.Inp(any_pressed=True))
            for _ in range(40):
                s.update(DT, m.Inp())
        self.assertEqual(len(s.blocks), 8)
        self.assertEqual(s.landed, 8)
        self.assertTrue(s.celebrated)
        self.assertGreater(s.party_t, 0.0)
        self.assertTrue(any(p.kind == "confetti" for p in s.particles))
        # notes climb the ladder C D E G A C' D' E'
        notes = [e[2] for e in self.plays() if e[1] == 2]
        self.assertEqual(notes[:8], [m.SND_NOTE_BASE + i for i in range(8)])
        self.flush_q()
        self.assertIn(("play", 3, m.SND_FANFARE), px._state["log"])
        # taps during the party only add sparkles
        n_particles = len(s.particles)
        s.update(DT, m.Inp(pressed=True))
        self.assertEqual(len(s.blocks), 8)
        self.assertGreater(len(s.particles), n_particles)
        # party ends -> blocks tumble
        for _ in range(45):
            s.update(DT, m.Inp())
        self.assertEqual(len(s.blocks), 0)
        self.assertGreater(len(s.tumble), 0)
        self.assertGreater(s.tumble_t, 0.0)
        s.update(DT, m.Inp(pressed=True))  # ignored while tumbling
        self.assertEqual(len(s.blocks), 0)
        for _ in range(40):
            s.update(DT, m.Inp())
        self.assertEqual(len(s.tumble), 0)
        self.assertEqual((s.blocks, s.landed, s.celebrated), ([], 0, False))
        # can build again
        s.update(DT, m.Inp(pressed=True))
        self.assertEqual(len(s.blocks), 1)

    def test_full_stack_targets_fit_on_screen(self):
        s = self.s
        for i in range(8):
            s._add_block()
        targets = [b["target"] for b in s.blocks]
        self.assertEqual(targets, [152.0 - 15.0 * i for i in range(8)])
        self.assertGreaterEqual(targets[-1] - 15.0, 30.0)
        # a ninth tap while eight exist (still falling) only makes sparkles
        s._add_block()
        self.assertEqual(len(s.blocks), 8)

    def test_draw_smoke(self):
        s = self.s
        s.draw()
        for i in range(8):
            s.update(DT, m.Inp(any_pressed=True))
            for _ in range(40):
                s.update(DT, m.Inp())
            if i in (3, 7):
                s.draw()
        s.draw()
        for _ in range(60):
            s.update(DT, m.Inp())
            if s.tumble:
                s.draw()
                break
        for _ in range(40):
            s.update(DT, m.Inp())
        s.draw()


# ===========================================================================
# MUSIC
# ===========================================================================


class MusicTests(Base):
    def setUp(self):
        super().setUp()
        self.freeze(self.music)
        self.s = self.music

    def test_tap_hits_drum_and_mascot(self):
        s = self.s
        d = s.drums[2]
        s.update(DT, m.Inp(px=120.0, py=126.0, pressed=True, held=True))
        self.assertGreater(d["sq"], 0.5)
        self.assertGreater(d["happy"], 0.0)
        self.assertIn(("play", 2, m.SND_NOTE_BASE + 2), px._state["log"])
        self.assertIn(("play", 3, m.SND_DRUM_BASE + 2), px._state["log"])
        self.assertGreater(s.puni.vz, 0.0)
        self.assertGreater(s.puni.happy, 0.0)
        self.assertTrue(any(p.kind == "note" for p in s.particles))
        self.assertTrue(any(p.kind == "star" for p in s.particles))

    def test_tapping_anywhere_hits_the_nearest_drum(self):
        s = self.s
        s.update(DT, m.Inp(px=10.0, py=60.0, pressed=True, held=True))
        self.assertGreater(s.drums[0]["sq"], 0.5)
        s.update(DT, m.Inp(px=238.0, py=40.0, pressed=True, held=True))
        self.assertGreater(s.drums[4]["sq"], 0.5)
        s.update(DT, m.Inp(px=80.0, py=170.0, pressed=True, held=True))
        self.assertGreater(s.drums[1]["sq"], 0.5)

    def test_drag_across_drums_hits_each_new_one(self):
        s = self.s
        s.update(DT, m.Inp(px=36.0, py=128.0, pressed=True, held=True))
        self.assertGreater(s.drums[0]["sq"], 0.5)
        s.update(DT, m.Inp(px=78.0, py=128.0, held=True))
        self.assertGreater(s.drums[1]["sq"], 0.5)
        # staying on drum 1 does not repeat it
        s.drums[1]["happy"] = 0.0
        s.update(DT, m.Inp(px=78.0, py=128.0, held=True))
        self.assertEqual(s.drums[1]["happy"], 0.0)
        # moving back to drum 0 hits it again
        s.drums[0]["sq"] = 0.0
        s.update(DT, m.Inp(px=36.0, py=128.0, held=True))
        self.assertGreater(s.drums[0]["sq"], 0.5)
        # far away in the sky: no drum while dragging
        s.drums[3]["sq"] = 0.0
        s.update(DT, m.Inp(px=162.0, py=40.0, held=True))
        self.assertEqual(s.drums[3]["sq"], 0.0)

    def test_any_key_plays_a_random_drum(self):
        s = self.s
        s.app.rng.seed(4)
        hits = []
        for _ in range(10):
            log_n = len(px._state["log"])
            s.update(DT, m.Inp(any_pressed=True))
            new = px._state["log"][log_n:]
            notes = [e[2] for e in new if e[0] == "play" and e[1] == 2]
            drums = [e[2] for e in new if e[0] == "play" and e[1] == 3]
            self.assertEqual(len(notes), 1)
            self.assertEqual(len(drums), 1)
            i = notes[0] - m.SND_NOTE_BASE
            self.assertEqual(drums[0], m.SND_DRUM_BASE + i)
            hits.append(i)
        self.assertGreater(len(set(hits)), 1)

    def test_drums_spring_back_and_draw_smoke(self):
        s = self.s
        s.update(DT, m.Inp(px=36.0, py=128.0, pressed=True, held=True))
        for _ in range(90):
            s.update(DT, m.Inp())
            s.draw()
        for d in s.drums:
            self.assertAlmostEqual(d["sq"], 0.0, places=2)
            self.assertLessEqual(d["happy"], 0.0)
        s.draw()



# ===========================================================================
# MENU CAROUSEL (swiping, tapping, big arrows, idle hand)
# ===========================================================================


# ===========================================================================
# PEEKABOO
# ===========================================================================


class PeekabooTests(Base):
    def setUp(self):
        super().setUp()
        self.scene(7)
        self.freeze(self.peekaboo)
        self.s = self.peekaboo
        px._state["log"].clear()

    def test_three_bushes_hide_three_distinct_friends(self):
        s = self.s
        self.assertEqual(len(s.spots), 3)
        self.assertEqual([sp["x"] for sp in s.spots], list(s.XS))
        kinds = [sp["kind"] for sp in s.spots]
        self.assertEqual(len(set(kinds)), 3)
        self.assertTrue(all(k in m.SPECIES for k in kinds))
        self.assertFalse(any(sp["revealed"] for sp in s.spots))
        self.assertEqual(s.revealed_count, 0)
        self.assertEqual(s.party_t, 0.0)
        self.assertEqual(len(s.creatures), 3)
        s.draw()

    def test_tap_bush_reveals_friend_with_sound_and_hop(self):
        s = self.s
        sp = s.spots[1]
        c = sp["c"]
        s.update(DT, m.Inp(px=sp["x"], py=110.0, pressed=True, held=True))
        self.assertTrue(sp["revealed"])
        self.assertEqual(s.revealed_count, 1)
        self.assertEqual(c.happy, 1.0)
        self.assertGreater(c.vz, 0.0)
        self.assertIn(("play", 2, m.SND_NOTE_BASE + 0), px._state["log"])
        self.assertGreater(len(s.particles), 0)
        self.flush_q()
        self.assertIn(("play", 3, m.SND_PEEK), px._state["log"])
        self.assertIn(("play", 3, m.VOICE[sp["kind"]]), px._state["log"])
        # tapping the revealed friend again just makes it giggle
        c.happy = 0.0
        c.z = 0.0
        c.vz = 0.0
        s.update(DT, m.Inp(px=sp["x"], py=90.0, pressed=True, held=True))
        self.assertEqual(s.revealed_count, 1)
        self.assertEqual(c.happy, 0.9)
        self.assertGreater(c.vz, 0.0)
        # any key reveals another hidden friend, one per press
        s.update(DT, m.Inp(any_pressed=True))
        self.assertEqual(s.revealed_count, 2)

    def test_any_key_reveals_one_hidden_friend_at_a_time(self):
        s = self.s
        s.update(DT, m.Inp(any_pressed=True))
        self.assertEqual(sum(1 for sp in s.spots if sp["revealed"]), 1)
        s.update(DT, m.Inp(any_pressed=True))
        self.assertEqual(s.revealed_count, 2)
        self.assertEqual(s.party_t, 0.0)
        s.update(DT, m.Inp(any_pressed=True))
        self.assertEqual(s.revealed_count, 3)
        self.assertGreater(s.party_t, 0.0)

    def test_all_three_revealed_starts_party_and_rehides_fresh_friends(self):
        s = self.s
        for sp in s.spots:
            s.update(DT, m.Inp(px=sp["x"], py=104.0, pressed=True, held=True))
        self.assertEqual(s.revealed_count, 3)
        self.assertGreater(s.party_t, 1.5)
        self.assertTrue(any(p.kind == "confetti" for p in s.particles))
        self.assertTrue(all(sp["c"].happy >= 1.5 for sp in s.spots))
        self.flush_q()
        self.assertIn(("play", 3, m.SND_FANFARE), px._state["log"])
        # during the party, keys still make everybody hop
        for sp in s.spots:
            sp["c"].z = 0.0
            sp["c"].vz = 0.0
        s.update(DT, m.Inp(any_pressed=True))
        self.assertTrue(all(sp["c"].vz > 0.0 for sp in s.spots))
        s.draw()
        # party ends: everybody hides again and a fresh trio of friends moves in
        for _ in range(200):
            s.update(DT, m.Inp())
            if s.party_t == 0.0:
                break
        self.assertEqual(s.party_t, 0.0)
        self.assertEqual(s.revealed_count, 0)
        self.assertFalse(any(sp["revealed"] for sp in s.spots))
        self.assertEqual([sp["x"] for sp in s.spots], list(s.XS))
        self.assertTrue(all(sp["kind"] in m.SPECIES for sp in s.spots))
        self.assertEqual(len(set(sp["kind"] for sp in s.spots)), 3)
        self.freeze(s)
        # and the new friends can be called out right away
        s.update(DT, m.Inp(any_pressed=True))
        self.assertEqual(s.revealed_count, 1)

    def test_empty_taps_and_holding_do_not_reveal(self):
        s = self.s
        n = len(s.particles)
        s.update(DT, m.Inp(px=8.0, py=160.0, pressed=True, held=True))
        self.assertEqual(s.revealed_count, 0)
        self.assertGreater(len(s.particles), n)
        self.assertIn(("play", 3, m.SND_POP), px._state["log"])
        # a held drag over a bush does nothing: only fresh presses count
        s.update(DT, m.Inp(px=s.spots[0]["x"], py=110.0, held=True))
        self.assertEqual(s.revealed_count, 0)
        # pressing above the bushes (sky) is an empty tap, not a catch
        s.update(DT, m.Inp(px=s.spots[0]["x"], py=60.0, pressed=True, held=True))
        self.assertEqual(s.revealed_count, 0)
        s.draw()

    def test_draw_smoke_hidden_revealed_and_party(self):
        s = self.s
        s.draw()
        for sp in s.spots:
            s.update(DT, m.Inp(px=sp["x"], py=104.0, pressed=True, held=True))
            s.update(DT, m.Inp())
            s.draw()
        s.update(DT, m.Inp(any_pressed=True))
        self.app.draw()
        for i in range(80):
            s.update(DT, m.Inp(any_pressed=(i % 7 == 0)))
            if i % 6 == 0:
                s.draw()
        s.draw()


# ===========================================================================
# COLORING
# ===========================================================================


class ColoringTests(Base):
    def setUp(self):
        super().setUp()
        self.scene(8)
        self.s = self.coloring
        px._state["log"].clear()

    def test_setup_has_nine_uncoloured_regions(self):
        s = self.s
        self.assertEqual(len(s.regions), 9)
        self.assertEqual(len(s.petal_regions), 6)
        self.assertEqual(len(s.leaf_regions), 2)
        self.assertIs(s.center_region, s.regions[-1])
        self.assertTrue(all(r["ci"] is None for r in s.regions))
        self.assertEqual((s.colored, s.party_t), (0, 0.0))
        ids = [r["id"] for r in s.regions]
        self.assertEqual(len(set(ids)), 9)

    def test_tap_paints_each_region_with_a_rainbow_first_colour(self):
        s = self.s
        # centre -> yellow first
        s.update(DT, m.Inp(px=s.CX, py=s.CY, pressed=True, held=True))
        self.assertEqual(s.center_region["ci"], 2)
        self.assertEqual(s.colored, 1)
        self.assertIn(("play", 2, m.SND_NOTE_BASE + 0), px._state["log"])
        self.assertIn(("play", 3, m.SND_SPARKLE), px._state["log"])
        # top petal -> pink first
        r0 = s.petal_regions[0]
        s.update(DT, m.Inp(px=r0["x"], py=r0["y"], pressed=True, held=True))
        self.assertEqual(r0["ci"], 0)
        # a leaf -> green first
        lf = s.leaf_regions[0]
        s.update(DT, m.Inp(px=lf["x"], py=lf["y"], pressed=True, held=True))
        self.assertEqual(lf["ci"], 3)
        self.assertEqual(s.colored, 3)
        # tapping a coloured region cycles its colour again
        s.update(DT, m.Inp(px=lf["x"], py=lf["y"], pressed=True, held=True))
        self.assertEqual(lf["ci"], 4)
        self.assertEqual(s.colored, 3)

    def test_generous_hit_area_and_empty_taps(self):
        s = self.s
        r = s.petal_regions[1]
        # 19px off the centre (2px outside the visible petal) still counts
        s.update(DT, m.Inp(px=r["x"] + 19.0, py=r["y"], pressed=True, held=True))
        self.assertEqual(r["ci"], 1)
        self.assertEqual(s.colored, 1)
        n = len(s.particles)
        s.update(DT, m.Inp(px=20.0, py=40.0, pressed=True, held=True))
        self.assertEqual(s.colored, 1)
        self.assertGreater(len(s.particles), n)
        self.assertIn(("play", 3, m.SND_POP), px._state["log"])

    def test_any_key_colours_a_random_uncoloured_region(self):
        s = self.s
        for i in range(8):
            s.update(DT, m.Inp(any_pressed=True))
            self.assertEqual(s.colored, i + 1)
        self.assertEqual(len([r for r in s.regions if r["ci"] is None]), 1)
        self.assertEqual(s.party_t, 0.0)
        s.update(DT, m.Inp(any_pressed=True))
        self.assertTrue(all(r["ci"] is not None for r in s.regions))
        self.assertEqual(s.colored, 9)
        self.assertGreater(s.party_t, 0.0)

    def test_colouring_everything_starts_party_and_resets(self):
        s = self.s
        for r in s.regions[:-1]:
            s._color(r)
        self.assertEqual(s.colored, 8)
        self.assertEqual(s.party_t, 0.0)
        s._color(s.regions[-1])
        self.assertEqual(s.colored, 9)
        self.assertGreater(s.party_t, 2.0)
        self.assertTrue(any(p.kind == "confetti" for p in s.particles))
        self.flush_q()
        self.assertIn(("play", 3, m.SND_CLEAN), px._state["log"])
        self.assertIn(("play", 3, m.SND_FANFARE), px._state["log"])
        # during the party: taps and keys only make sparkles and notes
        ci_before = [r["ci"] for r in s.regions]
        s.update(DT, m.Inp(px=s.CX, py=s.CY, pressed=True, held=True))
        s.update(DT, m.Inp(any_pressed=True))
        self.assertEqual(s.colored, 9)
        self.assertEqual([r["ci"] for r in s.regions], ci_before)
        s.draw()
        # party ends -> the sheet is white again and ready to be coloured
        for _ in range(200):
            s.update(DT, m.Inp())
            if s.party_t == 0.0:
                break
        self.assertEqual(s.party_t, 0.0)
        self.assertEqual(s.colored, 0)
        self.assertTrue(all(r["ci"] is None for r in s.regions))
        self.assertEqual(s.note_i, 0)
        s.update(DT, m.Inp(px=s.CX, py=s.CY, pressed=True, held=True))
        self.assertEqual(s.colored, 1)

    def test_draw_smoke_while_painting_and_partying(self):
        s = self.s
        s.draw()
        for i, r in enumerate(s.regions):
            s.update(DT, m.Inp(px=r["x"], py=r["y"], pressed=True, held=True))
            for _ in range(3):
                s.update(DT, m.Inp())
            s.draw()
        self.assertEqual(s.colored, 9)
        self.assertGreater(s.party_t, 0.0)
        # tap each colour a second time during the party is blocked, so do it after
        for _ in range(100):
            s.update(DT, m.Inp(any_pressed=True))
            if self.app.frame % 3 == 0:
                s.draw()
            if s.party_t == 0.0:
                break
        for r in s.regions:
            s._color(r)
            s.draw()
        for r in s.regions:
            s._color(r)
            s.draw()


# ===========================================================================
# MOLE
# ===========================================================================


class MoleTests(Base):
    def setUp(self):
        super().setUp()
        self.scene(9)
        self.s = self.mole
        px._state["log"].clear()

    def test_five_holes_with_two_moles_ready(self):
        s = self.s
        self.assertEqual(len(s.moles), 5)
        self.assertEqual([mm["x"] for mm in s.moles], list(s.XS))
        self.assertEqual([mm["rise"] for mm in s.moles], [1.0, 1.0, 0.0, 0.0, 0.0])
        self.assertEqual([mm["target"] for mm in s.moles], [1, 1, 0, 0, 0])
        self.assertEqual((s.stars, s.party_t), (0, 0.0))

    def test_tap_bonks_a_mole_and_scrolls_the_melody(self):
        s = self.s
        mm = s.moles[0]
        n = len(s.particles)
        s.update(DT, m.Inp(px=mm["x"], py=mm["y"] - 24.0, pressed=True, held=True))
        self.assertEqual(mm["target"], 0)
        self.assertEqual(s.stars, 1)
        self.assertGreater(mm["bonk_t"], 0.0)
        self.assertIn(("play", 3, m.SND_BOING), px._state["log"])
        self.assertIn(("play", 2, m.SND_NOTE_BASE + 0), px._state["log"])
        self.assertGreater(len(s.particles), n)
        # holding on the same spot does not bonk again
        for _ in range(6):
            s.update(DT, m.Inp(px=mm["x"], py=mm["y"] - 24.0, held=True))
        self.assertEqual(s.stars, 1)
        # the other mole is still up and can be bonked too
        mm2 = s.moles[1]
        s.update(DT, m.Inp(px=mm2["x"], py=mm2["y"] - 22.0, pressed=True, held=True))
        self.assertEqual(s.stars, 2)
        self.assertIn(("play", 2, m.SND_NOTE_BASE + 1), px._state["log"])

    def test_drag_across_moles_bonks_each_new_one(self):
        s = self.s
        s.update(DT, m.Inp(px=s.moles[0]["x"], py=112.0, pressed=True, held=True))
        self.assertEqual(s.stars, 1)
        s.update(DT, m.Inp(px=s.moles[1]["x"], py=112.0, held=True))
        self.assertEqual(s.stars, 2)
        # staying on the second mole does not repeat
        s.update(DT, m.Inp(px=s.moles[1]["x"], py=112.0, held=True))
        self.assertEqual(s.stars, 2)

    def test_generous_hit_area_and_empty_tap(self):
        s = self.s
        mm = s.moles[0]
        s.update(DT, m.Inp(px=mm["x"] + 18.0, py=mm["y"] - 24.0, pressed=True, held=True))
        self.assertEqual(s.stars, 1)
        # an empty tap right beside an empty hole makes a dirt puff, no star
        n = len(s.particles)
        s.update(DT, m.Inp(px=s.XS[4] + 26.0, py=140.0, pressed=True, held=True))
        self.assertEqual(s.stars, 1)
        self.assertGreater(len(s.particles), n)
        self.assertEqual(px._state["log"][-1], ("play", 3, m.SND_POP))
        # an empty tap in the sky only sparkles
        s.update(DT, m.Inp(px=60.0, py=30.0, pressed=True, held=True))
        self.assertEqual(s.stars, 1)
        self.assertEqual(px._state["log"][-1], ("play", 3, m.SND_POP))

    def test_any_key_bonks_an_up_mole_or_pops_one_up(self):
        s = self.s
        s.update(DT, m.Inp(any_pressed=True))
        self.assertEqual(s.stars, 1)
        # force every mole down, then a key makes one pop up (no star yet)
        for mm in s.moles:
            mm["target"] = 0
            mm["rise"] = 0.0
            mm["timer"] = 99.0
        s.update(DT, m.Inp(any_pressed=True))
        self.assertEqual(s.stars, 1)
        self.assertEqual(sum(1 for mm in s.moles if mm["target"] == 1), 1)
        self.assertIn(("play", 3, m.SND_POP), px._state["log"])
        # the next key bonks the mole that just popped up
        s.update(DT, m.Inp(any_pressed=True))
        self.assertEqual(s.stars, 2)

    def test_scheduler_keeps_at_least_one_mole_available(self):
        s = self.s
        for i in range(900):  # 30 seconds of play without any input
            s.update(DT, m.Inp())
            up = [mm for mm in s.moles if mm["target"] == 1]
            self.assertGreaterEqual(len(up), 1)
            self.assertLessEqual(len(up), 3)
        self.assertTrue(any(mm["rise"] > 0.3 for mm in s.moles))

    def test_five_bonks_party_and_new_round(self):
        s = self.s
        for _ in range(5):
            for _try in range(90):
                up = [mm for mm in s.moles if mm["target"] == 1 and mm["rise"] > 0.3]
                if up:
                    break
                s.update(DT, m.Inp())
            self.assertTrue(up)
            mm = up[0]
            s.update(DT, m.Inp(px=mm["x"], py=mm["y"] + 8.0 - 32.0 * mm["rise"] - 4.0,
                               pressed=True, held=True))
            for _ in range(4):
                s.update(DT, m.Inp())
        self.assertEqual(s.stars, 5)
        self.assertGreater(s.party_t, 0.0)
        self.assertTrue(any(p.kind == "confetti" for p in s.particles))
        self.flush_q()
        self.assertIn(("play", 3, m.SND_FANFARE), px._state["log"])
        # during the party every mole is up; keys still bonk for fun
        self.assertTrue(all(mm["target"] == 1 for mm in s.moles))
        s.draw()
        s.update(DT, m.Inp(any_pressed=True))
        self.assertEqual(s.stars, 5)
        # party ends -> stars reset and a fresh round starts
        for _ in range(200):
            s.update(DT, m.Inp())
            if s.party_t == 0.0:
                break
        self.assertEqual(s.party_t, 0.0)
        self.assertEqual(s.stars, 0)
        self.assertEqual(s.note_i, 0)
        self.assertEqual([mm["target"] for mm in s.moles], [1, 1, 0, 0, 0])
        s.draw()

    def test_draw_smoke_while_moles_pop_and_party(self):
        s = self.s
        s.draw()
        rng = random.Random(3)
        for i in range(260):
            inp = m.Inp()
            if i % 9 == 0:
                inp = m.Inp(any_pressed=True)
            elif i % 14 == 3:
                mm = rng.choice(s.moles)
                inp = m.Inp(px=mm["x"], py=110.0, pressed=True, held=True)
            s.update(DT, inp)
            if i % 5 == 0:
                s.draw()
        s.draw()


# ===========================================================================
# TARGET
# ===========================================================================


class TargetTests(Base):
    def setUp(self):
        super().setUp()
        self.scene(10)
        self.freeze(self.target)
        self.s = self.target
        px._state["log"].clear()

    def test_setup_target_bobs_and_ball_crate_is_idle(self):
        s = self.s
        self.assertEqual(len(s.balls), 0)
        self.assertEqual((s.stars, s.party_t), (0, 0.0))
        ys = [s._target_y(i * 0.1) for i in range(80)]
        self.assertGreater(max(ys) - min(ys), 25.0)
        self.assertTrue(all(s.TY - s.SWING <= y <= s.TY + s.SWING for y in ys))
        self.assertTrue(all(s.TY - s.SWING - 1e-9 <= y for y in ys))

    def test_tap_throws_a_ball_and_hits_the_target(self):
        s = self.s
        ty = s._target_y(self.app.time)
        s.update(DT, m.Inp(px=s.TX, py=ty, pressed=True, held=True))
        self.assertEqual(len(s.balls), 1)
        b = s.balls[0]
        self.assertIn(("play", 3, m.SND_TOK), px._state["log"])
        self.assertGreater(s.puni.happy, 0.0)
        self.assertFalse(b["hit"])
        for _ in range(40):
            s.update(DT, m.Inp())
            if b["hit"]:
                break
        self.assertTrue(b["hit"])
        self.assertEqual(s.stars, 1)
        self.assertGreater(s.hit_t, 0.0)
        self.assertGreater(s.hit_sq, 0.0)
        self.assertGreater(s.target_happy, 0.0)
        self.assertIn(("play", 2, m.SND_NOTE_BASE + 0), px._state["log"])
        self.assertIn(("play", 3, m.SND_SPARKLE), px._state["log"])
        self.assertTrue(any(p.kind == "star" for p in s.particles))
        self.assertTrue(any(p.kind == "heart" for p in s.particles))

    def test_any_key_always_hits_the_target(self):
        s = self.s
        for i in range(5):
            s.update(DT, m.Inp(any_pressed=True))
            self.assertGreaterEqual(len(s.balls), 1)
            self.assertIn(("play", 3, m.SND_TOK), px._state["log"])
            for _ in range(42):
                s.update(DT, m.Inp())
            self.assertEqual(s.stars, i + 1)
        self.assertGreater(s.party_t, 0.0)

    def test_missed_throw_bounces_harmlessly(self):
        s = self.s
        s.update(DT, m.Inp(px=120.0, py=140.0, pressed=True, held=True))
        self.assertEqual(len(s.balls), 1)
        saw_particles = False
        for _ in range(100):
            s.update(DT, m.Inp())
            saw_particles = saw_particles or len(s.particles) > 0
        self.assertEqual(s.stars, 0)
        self.assertEqual(len(s.balls), 0)
        self.assertTrue(saw_particles)

    def test_five_hits_party_and_reset(self):
        s = self.s
        for r in range(5):
            s._hit_target({"col": m.SLATE})
            self.assertEqual(s.stars, r + 1)
            self.assertGreater(s.hit_t, 0.0)
        self.assertEqual(s.stars, 5)
        self.assertGreater(s.party_t, 0.0)
        self.assertTrue(any(p.kind == "confetti" for p in s.particles))
        self.flush_q()
        self.assertIn(("play", 3, m.SND_FANFARE), px._state["log"])
        # extra hits during the party do not overflow the star row
        s._hit_target({"col": m.YELLOW})
        self.assertEqual(s.stars, 5)
        s.draw()
        for _ in range(200):
            s.update(DT, m.Inp())
            if s.party_t == 0.0:
                break
        self.assertEqual(s.party_t, 0.0)
        self.assertEqual((s.stars, s.note_i), (0, 0))
        s.draw()

    def test_draw_smoke_with_balls_hits_and_party(self):
        s = self.s
        s.draw()
        s.update(DT, m.Inp(px=172.0, py=92.0, pressed=True, held=True))
        for i in range(60):
            s.update(DT, m.Inp())
            if i % 4 == 0:
                s.draw()
        for _ in range(4):
            s.update(DT, m.Inp(any_pressed=True))
            for i in range(45):
                s.update(DT, m.Inp())
                if i % 6 == 0:
                    s.draw()
        s.draw()


# ===========================================================================
# AQUARIUM
# ===========================================================================


class AquariumTests(Base):
    def setUp(self):
        super().setUp()
        self.scene(11)
        self.s = self.aquarium
        px._state["log"].clear()

    def test_five_fish_stay_inside_the_tank(self):
        s = self.s
        self.assertEqual(len(s.fish), 5)
        self.assertEqual(len(set(f["fill"] for f in s.fish)), 5)
        self.assertTrue(all(26.0 <= f["x"] <= m.WIDTH - 26.0 for f in s.fish))
        self.assertTrue(all(46.0 <= f["y"] <= s.SAND_Y - 24.0 for f in s.fish))
        self.assertEqual((s.eaten, len(s.food), s.party_t), (0, 0, 0.0))
        saw_left = saw_right = False
        for _ in range(900):
            s.update(DT, m.Inp())
        for f in s.fish:
            self.assertTrue(26.0 <= f["x"] <= m.WIDTH - 26.0)
            self.assertTrue(46.0 <= f["y"] <= s.SAND_Y - 24.0)
            saw_left = saw_left or f["dir"] < 0
            saw_right = saw_right or f["dir"] > 0
        self.assertTrue(saw_left and saw_right)
        self.assertGreater(len(s.particles), 0)  # ambient bubbles

    def test_tap_sprinkles_food_and_fish_swim_over_to_eat(self):
        s = self.s
        s.update(DT, m.Inp(px=110.0, py=80.0, pressed=True, held=True))
        # (a fish hovering right there may gulp it in the very same frame)
        self.assertEqual(len(s.food) + s.eaten, 1)
        if s.food:
            f = s.food[0]
            self.assertAlmostEqual(f["x"], 110.0)
            self.assertTrue(80.0 <= f["y"] <= 80.0 + 16.0 * DT + 1e-6)
        self.assertIn(("play", 3, m.SND_POP), px._state["log"])
        for _ in range(150):
            s.update(DT, m.Inp())
            if s.eaten >= 1:
                break
        self.assertEqual(s.eaten, 1)
        self.assertEqual(len(s.food), 0)
        self.assertIn(("play", 2, m.SND_NOTE_BASE + 0), px._state["log"])
        self.assertIn(("play", 3, m.SND_MUNCH), px._state["log"])
        self.assertTrue(any(fish["happy"] > 0.0 for fish in s.fish))
        self.assertTrue(any(fish["mouth_t"] > 0.0 for fish in s.fish))
        self.assertTrue(any(p.kind == "bubble" for p in s.particles))
        self.assertTrue(any(p.kind == "heart" for p in s.particles))

    def test_holding_keeps_sprinkling_and_crumbs_sink_then_expire(self):
        s = self.s
        s.fish = []  # keep the test fish out of this one so the crumbs stay put
        s.update(DT, m.Inp(px=60.0, py=48.0, pressed=True, held=True))
        y0 = s.food[0]["y"]
        for _ in range(14):
            s.update(DT, m.Inp(px=60.0, py=48.0, held=True))
        self.assertGreater(s.food[0]["y"], y0)       # the first crumb is sinking
        self.assertEqual(len(s.food), 2)             # one more dropped while holding
        self.assertTrue(s.food[1]["landed"] is False)
        # without any input the crumbs expire after a while
        for _ in range(250):
            s.update(DT, m.Inp())
        self.assertEqual(len(s.food), 0)
        self.assertEqual(s.eaten, 0)

    def test_any_key_sprinkles_food(self):
        s = self.s
        s.update(DT, m.Inp(any_pressed=True))
        self.assertEqual(len(s.food) + s.eaten, 1)
        self.assertIn(("play", 3, m.SND_POP), px._state["log"])
        for f in s.food:
            self.assertTrue(18.0 <= f["x"] <= m.WIDTH - 18.0)
            self.assertTrue(34.0 <= f["y"] <= s.SAND_Y - 8.0)

    def test_eight_eats_start_a_bubbly_party_and_reset(self):
        s = self.s
        for i in range(7):
            s._eat(s.fish[i % 5], {"x": 100.0, "y": 90.0})
            self.assertEqual(s.eaten, i + 1)
            self.assertEqual(s.party_t, 0.0)
        self.flush_q()
        self.assertIn(("play", 3, m.SND_MUNCH), px._state["log"])
        s._eat(s.fish[0], {"x": 100.0, "y": 90.0})
        self.assertEqual(s.eaten, 8)
        self.assertGreater(s.party_t, 1.5)
        self.assertTrue(all(fish["happy"] >= 1.5 for fish in s.fish))
        self.assertTrue(any(p.kind == "bubble" for p in s.particles))
        self.assertTrue(any(p.kind == "heart" for p in s.particles))
        self.flush_q()
        self.assertIn(("play", 3, m.SND_CLEAN), px._state["log"])
        self.assertIn(("play", 3, m.SND_FANFARE), px._state["log"])
        # more eating during the party is fine but does not re-trigger
        s._eat(s.fish[1], {"x": 90.0, "y": 80.0})
        self.assertEqual(s.eaten, 8)
        s.draw()
        for _ in range(200):
            s.update(DT, m.Inp())
            if s.party_t == 0.0:
                break
        self.assertEqual(s.party_t, 0.0)
        self.assertEqual(s.eaten, 0)
        s.draw()

    def test_draw_smoke_with_feeding_and_party(self):
        s = self.s
        s.draw()
        for i in range(6):
            s.update(DT, m.Inp(px=40.0 + i * 30.0, py=60.0 + (i % 3) * 18.0,
                               pressed=True, held=True))
            for _ in range(8):
                s.update(DT, m.Inp())
            s.draw()
        for i in range(200):
            s.update(DT, m.Inp())
            if i % 12 == 0:
                s.draw()
        for i in range(8):
            s._eat(s.fish[i % 5], {"x": 100.0, "y": 80.0})
        for _ in range(30):
            s.update(DT, m.Inp())
            s.draw()


# ===========================================================================
# DRIVE
# ===========================================================================


class DriveTests(Base):
    def setUp(self):
        super().setUp()
        self.scene(12)
        self.freeze(self.drive)
        self.s = self.drive
        px._state["log"].clear()

    def test_car_rolls_and_star_route_is_laid_out(self):
        s = self.s
        self.assertEqual(len(s.stars), 6)
        self.assertEqual(len(s.friends), 3)
        self.assertEqual([st["wx"] for st in s.stars],
                         [190.0 + i * s.STAR_GAP for i in range(6)])
        self.assertEqual([st["y"] for st in s.stars], [98.0, 90.0, 98.0, 90.0, 98.0, 90.0])
        s.update(DT, m.Inp())
        self.assertAlmostEqual(s.scroll, s.SPEED * DT)
        self.assertGreater(s.wheel_rot, 0.0)
        self.assertEqual(s.z, 0.0)

    def test_tap_or_any_key_hops_then_lands(self):
        s = self.s
        s.update(DT, m.Inp(pressed=True, held=True))
        self.assertGreater(s.z, 0.0)
        self.assertGreater(s.vz, 0.0)
        self.assertIn(("play", 3, m.SND_TOOT), px._state["log"])
        self.assertGreater(s.puni.happy, 0.0)
        peak = s.z
        for _ in range(40):
            s.update(DT, m.Inp())
            peak = max(peak, s.z)
            if s.z == 0.0:
                break
        self.assertGreater(peak, 15.0)
        self.assertEqual(s.z, 0.0)
        self.assertEqual(s.vz, 0.0)
        self.assertGreater(s.land_t, 0.0)
        # any key hops too
        s.update(DT, m.Inp(any_pressed=True))
        self.assertGreater(s.z, 0.0)
        # a second tap near the top gives a friendly little air boost
        s.vz = 10.0
        s.update(DT, m.Inp(any_pressed=True))
        self.assertGreater(s.vz, 60.0)

    def test_jump_collects_a_star_and_plays_a_note(self):
        s = self.s
        st = s.stars[0]
        st["wx"] = s.scroll + s.CAR_X
        st["y"] = 90.0
        s.update(DT, m.Inp())
        self.assertFalse(st["taken"])           # standing: just out of reach
        self.assertEqual(s.stars_collected, 0)
        s.z = 22.0
        s.vz = 0.0
        s.update(DT, m.Inp())
        self.assertTrue(st["taken"])
        self.assertEqual(s.stars_collected, 1)
        self.assertIn(("play", 2, m.SND_NOTE_BASE + 0), px._state["log"])
        self.assertIn(("play", 3, m.SND_SPARKLE), px._state["log"])
        self.assertTrue(any(p.kind == "star" for p in s.particles))

    def test_five_stars_party_and_reset(self):
        s = self.s
        for i in range(5):
            st = s.stars[i]
            st["wx"] = s.scroll + s.CAR_X
            st["taken"] = False
            s.z = 22.0
            s.vz = 0.0
            s.update(DT, m.Inp())
            self.assertEqual(s.stars_collected, i + 1)
        self.assertGreater(s.party_t, 0.0)
        self.assertTrue(any(p.kind == "confetti" for p in s.particles))
        self.flush_q()
        self.assertIn(("play", 3, m.SND_FANFARE), px._state["log"])
        # extra stars during the party are gobbled up without overflowing
        st = s.stars[5]
        st["wx"] = s.scroll + s.CAR_X + s.SPEED * DT
        st["taken"] = False
        s.z = 22.0
        s.vz = 0.0
        s.update(DT, m.Inp())
        self.assertTrue(st["taken"])
        self.assertEqual(s.stars_collected, 5)
        s.draw()
        for _ in range(200):
            s.update(DT, m.Inp())
            if s.party_t == 0.0:
                break
        self.assertEqual(s.party_t, 0.0)
        self.assertEqual((s.stars_collected, s.note_i), (0, 0))
        s.draw()

    def test_roadside_friend_waves_when_passed(self):
        s = self.s
        fr = s.friends[0]
        fr["wx"] = s.scroll + s.CAR_X + 30.0
        c = fr["c"]
        for _ in range(30):
            s.update(DT, m.Inp())
            if fr["greeted"]:
                break
        self.assertTrue(fr["greeted"])
        self.assertGreater(c.happy, 0.0)
        self.assertGreater(c.vz, 0.0)
        self.assertIn(("play", 3, m.VOICE[fr["kind"]]), px._state["log"])
        self.assertIn(("play", 2, m.SND_NOTE_BASE + 0), px._state["log"])
        self.assertTrue(any(p.kind == "heart" for p in s.particles))
        # greeting only happens once per pass
        c.happy = 0.0
        s.update(DT, m.Inp())
        self.assertEqual(c.happy, 0.0)
        s.draw()

    def test_stars_and_friends_recycle_ahead_in_order(self):
        s = self.s
        st = s.stars[0]
        fr = s.friends[0]
        s0 = s.scroll
        st["wx"] = s0 - 31.0
        st["taken"] = True
        fr["wx"] = s0 - 31.0
        fr["greeted"] = True
        s.update(DT, m.Inp())
        self.assertFalse(st["taken"])
        self.assertAlmostEqual(st["wx"], s0 - 31.0 + 6 * s.STAR_GAP)
        self.assertGreater(st["wx"] - s.scroll, 600.0)
        self.assertEqual(st["y"], 98.0)
        self.assertFalse(fr["greeted"])
        self.assertAlmostEqual(fr["wx"], s0 - 31.0 + s.FRIEND_WRAP)
        self.assertGreater(fr["wx"] - s.scroll, 1300.0)

    def test_draw_smoke_while_driving_and_partying(self):
        s = self.s
        s.draw()
        for i in range(300):
            inp = m.Inp(any_pressed=(i % 17 == 0), pressed=(i % 41 == 5))
            s.update(DT, inp)
            if i % 7 == 0:
                s.draw()
        self.assertGreater(s.scroll, 500.0)
        s.draw()


# ===========================================================================
# SHAPES
# ===========================================================================


class ShapesTests(Base):
    def setUp(self):
        super().setUp()
        self.scene(13)
        self.s = self.shapes
        px._state["log"].clear()

    def wait_pop(self, n=8):
        for _ in range(n):
            self.s.update(DT, m.Inp())

    def test_setup_board_slots_and_draw(self):
        s = self.s
        self.assertEqual(sorted(s.order), [0, 1, 2, 3])
        self.assertEqual(s.round_i, 0)
        self.assertEqual(s.placed, [False, False, False, False])
        self.assertEqual((s.stars, s.party_t, s.pop_t), (0, 0.0, 0.0))
        self.assertEqual(len(s.SLOT_XS), 4)
        s.draw()
        for _ in range(10):
            s.update(DT, m.Inp())
            s.draw()

    def test_correct_slot_places_shape_and_advances(self):
        s = self.s
        kind = s._current()
        x, y = s.SLOT_XS[kind], s.SLOT_Y
        s.update(DT, m.Inp(px=x, py=y, pressed=True, held=True))
        self.assertTrue(s.placed[kind])
        self.assertEqual((s.stars, s.round_i), (1, 1))
        self.assertGreater(s.pop_t, 0.0)
        self.assertIn(("play", 3, m.SND_SPARKLE), px._state["log"])
        self.assertIn(("play", 2, m.SND_NOTE_BASE + 0), px._state["log"])
        self.assertTrue(any(p.kind == "star" for p in s.particles))
        next_kind = s._current()
        self.assertNotEqual(next_kind, kind)
        # while the next shape pops in, taps are ignored
        s.update(DT, m.Inp(px=s.SLOT_XS[next_kind], py=s.SLOT_Y, pressed=True, held=True))
        self.assertEqual(s.stars, 1)
        self.wait_pop()
        self.assertEqual(s.pop_t, 0.0)
        # now the next shape can be placed (generous hit: 20px off centre)
        s.update(DT, m.Inp(px=s.SLOT_XS[next_kind] + 20.0, py=s.SLOT_Y,
                           pressed=True, held=True))
        self.assertEqual(s.stars, 2)
        self.assertTrue(all(s.placed[k] for k in s.order[:2]))

    def test_wrong_slot_wiggles_harmlessly_and_hints_after_two_misses(self):
        s = self.s
        kind = s._current()
        wrong = (kind + 1) % 4
        s.update(DT, m.Inp(px=s.SLOT_XS[wrong], py=s.SLOT_Y, pressed=True, held=True))
        self.assertEqual((s.stars, s.round_i), (0, 0))
        self.assertGreater(s.shake[wrong], 0.0)
        self.assertLess(s.idle_t, s.HINT_DELAY)
        self.assertEqual(px._state["log"][-1], ("play", 3, m.SND_POP))
        wrong2 = (kind + 2) % 4
        s.update(DT, m.Inp(px=s.SLOT_XS[wrong2], py=s.SLOT_Y, pressed=True, held=True))
        self.assertEqual(s.stars, 0)
        self.assertGreaterEqual(s.wrong_i, 2)      # hint now shows the right slot
        s.draw()
        # a tap in the narrow gap between slots does nothing at all
        s.update(DT, m.Inp(px=70.0, py=s.SLOT_Y, pressed=True, held=True))
        self.assertEqual(s.stars, 0)
        self.assertEqual(s.round_i, 0)

    def test_tap_on_board_giggles_question_shape(self):
        s = self.s
        s.update(DT, m.Inp(px=s.SHAPE_CX, py=s.SHAPE_CY, pressed=True, held=True))
        self.assertEqual(s.stars, 0)
        self.assertGreater(s.question_t, 0.0)
        self.assertIn(("play", 3, m.SND_PEEK), px._state["log"])
        self.assertTrue(any(p.kind == "star" for p in s.particles))
        for _ in range(12):
            s.update(DT, m.Inp())
        self.assertEqual(s.question_t, 0.0)

    def test_any_key_places_shapes_and_four_finish_the_round(self):
        s = self.s
        for i in range(4):
            before = s.round_i
            s.update(DT, m.Inp(any_pressed=True))
            self.assertEqual(s.stars, i + 1)
            self.assertEqual(s.round_i, before + 1)
            self.wait_pop()
        self.assertEqual(s.stars, 4)
        self.assertTrue(all(s.placed))
        self.assertGreater(s.party_t, 0.0)
        self.assertTrue(any(p.kind == "confetti" for p in s.particles))
        self.flush_q()
        self.assertIn(("play", 3, m.SND_FANFARE), px._state["log"])
        s.draw()
        # during the party taps/keys only sparkle
        placed_before = list(s.placed)
        s.update(DT, m.Inp(px=s.SLOT_XS[0], py=s.SLOT_Y, pressed=True, held=True))
        s.update(DT, m.Inp(any_pressed=True))
        self.assertEqual(s.placed, placed_before)
        self.assertEqual(s.stars, 4)
        # party ends -> fresh shuffled question
        for _ in range(160):
            s.update(DT, m.Inp())
            if s.party_t == 0.0:
                break
        self.assertEqual(s.party_t, 0.0)
        self.assertEqual(s.stars, 0)
        self.assertEqual(s.round_i, 0)
        self.assertEqual(s.placed, [False, False, False, False])
        self.assertEqual(sorted(s.order), [0, 1, 2, 3])
        s.draw()
        s.update(DT, m.Inp(any_pressed=True))
        self.assertEqual(s.stars, 1)

    def test_draw_smoke_through_a_whole_round(self):
        s = self.s
        rng = random.Random(4)
        s.draw()
        for _ in range(5):
            s.update(DT, m.Inp(px=rng.uniform(0, 240), py=rng.uniform(0, 180),
                               pressed=True, held=True))
            s.update(DT, m.Inp())
            s.draw()
        for _ in range(4):
            if s.party_t > 0.0:
                break
            s.update(DT, m.Inp(any_pressed=True))
            for _ in range(8):
                s.update(DT, m.Inp())
                s.draw()
        s.draw()


# ===========================================================================
# GARDEN
# ===========================================================================


class GardenTests(Base):
    def setUp(self):
        super().setUp()
        self.scene(14)
        self.s = self.garden
        px._state["log"].clear()

    def test_setup_five_sprouts(self):
        s = self.s
        self.assertEqual(len(s.flowers), 5)
        self.assertEqual([f["x"] for f in s.flowers], list(s.XS))
        self.assertEqual([f["stage"] for f in s.flowers], [0, 0, 0, 0, 0])
        self.assertEqual(len(set(f["fill"] for f in s.flowers)), 5)
        self.assertEqual((s.stars, s.bloomed, s.party_t), (0, 0, 0.0))
        s.draw()

    def test_tap_pot_grows_flower_to_bloom(self):
        s = self.s
        f = s.flowers[2]
        s.update(DT, m.Inp(px=f["x"], py=120.0, pressed=True, held=True))
        self.assertEqual(f["stage"], 1)
        self.assertEqual((s.stars, s.bloomed), (0, 0))
        self.assertIn(("play", 3, m.SND_WATER), px._state["log"])
        self.assertIn(("play", 2, m.SND_NOTE_BASE + 0), px._state["log"])
        self.assertTrue(any(p.kind == "bubble" for p in s.particles))
        self.assertGreater(f["water_t"], 0.0)
        # generous hit: 19px right and higher up near the flower head still counts
        s.update(DT, m.Inp(px=f["x"] + 19.0, py=90.0, pressed=True, held=True))
        self.assertEqual(f["stage"], 2)
        self.assertEqual((s.stars, s.bloomed), (1, 1))
        self.assertIn(("play", 2, m.SND_NOTE_BASE + 1), px._state["log"])
        self.assertTrue(any(p.kind == "heart" for p in s.particles))
        self.flush_q()
        self.assertIn(("play", 3, m.SND_PEEK), px._state["log"])
        # watering a bloomed flower just makes it giggle
        n_hearts = sum(1 for p in s.particles if p.kind == "heart")
        px._state["log"].clear()
        s.update(DT, m.Inp(px=f["x"], py=120.0, pressed=True, held=True))
        self.assertEqual((s.stars, s.bloomed, f["stage"]), (1, 1, 2))
        self.assertGreaterEqual(sum(1 for p in s.particles if p.kind == "heart"), n_hearts)
        self.assertEqual(px._state["log"][-1], ("play", 3, m.SND_SPARKLE))

    def test_empty_tap_only_sparkles(self):
        s = self.s
        s.update(DT, m.Inp(px=4.0, py=60.0, pressed=True, held=True))
        self.assertEqual([f["stage"] for f in s.flowers], [0, 0, 0, 0, 0])
        self.assertIn(("play", 3, m.SND_POP), px._state["log"])
        self.assertTrue(s.particles)
        s.draw()

    def test_any_key_waters_until_five_blooms_party_and_reset(self):
        s = self.s
        for _ in range(10):
            before = sum(f["stage"] for f in s.flowers)
            s.update(DT, m.Inp(any_pressed=True))
            self.assertEqual(sum(f["stage"] for f in s.flowers), before + 1)
        self.assertEqual([f["stage"] for f in s.flowers], [2, 2, 2, 2, 2])
        self.assertEqual((s.bloomed, s.stars), (5, 5))
        self.assertGreater(s.party_t, 0.0)
        self.assertTrue(any(p.kind == "confetti" for p in s.particles))
        self.flush_q()
        self.assertIn(("play", 3, m.SND_CLEAN), px._state["log"])
        self.assertIn(("play", 3, m.SND_FANFARE), px._state["log"])
        s.draw()
        # during the party only sparkles happen
        s.update(DT, m.Inp(px=120.0, py=100.0, pressed=True, held=True))
        self.assertEqual([f["stage"] for f in s.flowers], [2, 2, 2, 2, 2])
        s.update(DT, m.Inp(any_pressed=True))
        self.assertEqual(s.stars, 5)
        for _ in range(120):
            s.update(DT, m.Inp())
            if s.party_t == 0.0:
                break
        self.assertEqual(s.party_t, 0.0)
        self.assertEqual([f["stage"] for f in s.flowers], [0, 0, 0, 0, 0])
        self.assertEqual((s.stars, s.bloomed, s.note_i), (0, 0, 0))
        s.draw()
        s.update(DT, m.Inp(any_pressed=True))
        self.assertEqual(sum(f["stage"] for f in s.flowers), 1)

    def test_hint_hand_appears_when_idle(self):
        s = self.s
        for _ in range(int((s.HINT_DELAY + 0.2) / DT)):
            s.update(DT, m.Inp())
        self.assertGreater(s.idle_t, s.HINT_DELAY)
        s.draw()
        # touching a pot resets the idle timer
        s.update(DT, m.Inp(px=s.flowers[0]["x"], py=120.0, pressed=True, held=True))
        self.assertEqual(s.idle_t, 0.0)

    def test_draw_smoke_all_growth_stages_and_party(self):
        s = self.s
        s.flowers[0]["stage"] = 0
        s.flowers[1]["stage"] = 1
        s.flowers[2]["stage"] = 2
        s.flowers[3]["stage"] = 1
        s.flowers[4]["stage"] = 2
        s.stars = 2
        s.bloomed = 2
        for i in range(30):
            s.update(DT, m.Inp(any_pressed=(i % 3 == 0), pressed=(i % 5 == 2),
                               px=40.0 + i * 5.0, py=110.0, held=True))
            s.draw()


# ===========================================================================
# ROLL
# ===========================================================================


class RollTests(Base):
    def setUp(self):
        super().setUp()
        self.scene(15)
        self.s = self.roll
        px._state["log"].clear()

    def test_setup_pegboard(self):
        s = self.s
        self.assertEqual(len(s.pegs), 15)
        self.assertEqual(len(s.pads), 4)
        self.assertEqual((len(s.balls), s.stars, s.party_t), (0, 0, 0.0))
        s.draw()
        for _ in range(40):
            s.update(DT, m.Inp())
            s.draw()

    def test_tap_drops_a_ball_that_falls_and_scores(self):
        s = self.s
        s.update(DT, m.Inp(px=120.0, py=80.0, pressed=True, held=True))
        self.assertEqual(len(s.balls), 1)
        b = s.balls[0]
        self.assertAlmostEqual(b["x"], 120.0, delta=1.0)
        self.assertAlmostEqual(b["y"], 52.0, delta=1.5)
        self.assertGreater(b["vy"], 26.0)
        self.assertIn(("play", 3, m.SND_POP), px._state["log"])
        for _ in range(6):
            s.update(DT, m.Inp())
        self.assertGreater(b["y"], 52.0)
        self.assertGreater(len(s.pegs) + len(s.pads), 0)
        # let it cascade down: it must score in the pads and then pop away
        for _ in range(260):
            s.update(DT, m.Inp())
            if s.stars >= 1 and not s.balls:
                break
        self.assertEqual(s.stars, 1)
        self.assertEqual(len(s.balls), 0)
        self.assertTrue(any(p.kind == "star" for p in s.particles))
        notes = [e for e in self.plays() if e[1] == 2]
        self.assertTrue(len(notes) >= 1)

    def test_ball_bounces_off_a_peg_with_a_bell(self):
        s = self.s
        s._drop(120.0)
        b = s.balls[0]
        peg = s.pegs[2]      # row 0, x = 124
        b["x"] = peg["x"]
        b["y"] = peg["y"] - 9.2
        b["vx"] = 0.0
        b["vy"] = 80.0
        s.update(DT, m.Inp())
        self.assertLess(b["vy"], 0.0)     # bounced back up
        self.assertGreater(peg["hit"], 0.0)
        self.assertIn(("play", 3, m.SND_BELL), px._state["log"])
        self.assertIn(("play", 2, m.SND_NOTE_BASE + ((peg["row"] * 2 + b["ci"]) % 8)),
                      px._state["log"])
        s.draw()

    def test_ball_lands_on_a_pad_scores_and_pad_rings(self):
        s = self.s
        s._drop(53.0)
        b = s.balls[0]
        pad = s.pads[0]
        b["x"] = pad["x"]
        b["y"] = s.PAD_TOUCH_Y - 6.5
        b["vx"] = 0.0
        b["vy"] = 90.0
        s.update(DT, m.Inp())
        self.assertTrue(b["scored"])
        self.assertEqual(s.stars, 1)
        self.assertLess(b["vy"], 0.0)
        self.assertGreater(pad["sq"], 0.0)
        self.assertLessEqual(b["life"], 0.95)
        self.assertIn(("play", 2, m.SND_NOTE_BASE + 0), px._state["log"])
        s.draw()

    def test_any_key_and_holding_sprinkle_balls_up_to_the_cap(self):
        s = self.s
        s.update(DT, m.Inp(any_pressed=True))
        self.assertEqual(len(s.balls), 1)
        self.set_ptr(80.0, 100.0, pressed=True, held=True)
        self.app.update()
        px._state["pressed"].discard(M)
        for _ in range(30):
            self.app.update()
        self.assertGreaterEqual(len(s.balls), 3)
        for _ in range(200):
            self.app.update()
        self.assertLessEqual(len(s.balls), s.MAX_BALLS)
        self.release()
        self.app.update()
        self.assertIsNone(self.app.wipe)

    def test_five_scores_party_and_reset(self):
        s = self.s
        for i in range(5):
            s._score_pad(s.pads[i % 4], i % 4)
        self.assertEqual(s.stars, 5)
        self.assertGreater(s.party_t, 0.0)
        self.assertTrue(any(p.kind == "confetti" for p in s.particles))
        self.flush_q()
        self.assertIn(("play", 3, m.SND_FANFARE), px._state["log"])
        s._score_pad(s.pads[0], 0)
        self.assertEqual(s.stars, 5)
        s.draw()
        for _ in range(120):
            s.update(DT, m.Inp())
            if s.party_t == 0.0:
                break
        self.assertEqual((s.party_t, s.stars, s.note_i), (0.0, 0, 0))
        s._score_pad(s.pads[0], 0)
        self.assertEqual(s.stars, 1)

    def test_draw_smoke_with_balls_and_party(self):
        s = self.s
        s.draw()
        for i in range(10):
            s.update(DT, m.Inp(px=40.0 + i * 18.0, py=90.0, pressed=True, held=True))
        for i in range(140):
            s.update(DT, m.Inp())
            if i % 5 == 0:
                s.draw()
        s.update(DT, m.Inp(any_pressed=True))
        for _ in range(30):
            s.update(DT, m.Inp())
            s.draw()


# ===========================================================================
# PUCHI (bubble wrap)
# ===========================================================================


class PuchiTests(Base):
    def setUp(self):
        super().setUp()
        self.scene(16)
        self.s = self.puchi
        px._state["log"].clear()

    def test_setup_25_glossy_bubbles(self):
        s = self.s
        self.assertEqual(len(s.bubbles), 25)
        self.assertFalse(any(b["popped"] for b in s.bubbles))
        self.assertEqual((s.pop_count, s.stars, s.party_t), (0, 0, 0.0))
        xs = sorted(set(round(b["x"], 1) for b in s.bubbles))
        ys = sorted(set(round(b["y"], 1) for b in s.bubbles))
        self.assertEqual((len(xs), len(ys)), (5, 5))
        s.draw()

    def test_tap_pops_nearest_bubble_with_pop_and_note(self):
        s = self.s
        b = s.bubbles[7]
        s.update(DT, m.Inp(px=b["x"], py=b["y"], pressed=True, held=True))
        self.assertTrue(b["popped"])
        self.assertEqual(s.pop_count, 1)
        self.assertIn(("play", 3, m.SND_POP), px._state["log"])
        self.assertIn(("play", 2, m.SND_NOTE_BASE + 0), px._state["log"])
        self.assertTrue(any(p.kind == "star" for p in s.particles))
        # tapping right beside the popped bubble pops its nearest neighbour
        s.update(DT, m.Inp(px=b["x"] + 6.0, py=b["y"], pressed=True, held=True))
        self.assertEqual(s.pop_count, 2)
        # a tap outside the sheet does not pop anything
        px._state["log"].clear()
        s.update(DT, m.Inp(px=4.0, py=4.0, pressed=True, held=True))
        self.assertEqual(s.pop_count, 2)
        self.assertEqual(px._state["log"][-1], ("play", 3, m.SND_POP))

    def test_drag_pops_bubbles_as_the_finger_passes(self):
        s = self.s
        row = s.bubbles[0:3]
        s.update(DT, m.Inp(px=row[0]["x"], py=row[0]["y"], pressed=True, held=True))
        self.assertTrue(row[0]["popped"])
        for k in range(1, 13):
            x = row[0]["x"] + (row[2]["x"] - row[0]["x"]) * k / 12.0
            s.update(DT, m.Inp(px=x, py=row[0]["y"], held=True))
        self.assertTrue(all(b["popped"] for b in row))
        self.assertEqual(s.pop_count, 3)
        self.assertFalse(any(b["popped"] for b in s.bubbles[5:]))
        s.draw()

    def test_five_pops_fill_one_star_and_all_25_start_party(self):
        s = self.s
        for _ in range(5):
            s.update(DT, m.Inp(any_pressed=True))
        self.assertEqual((s.pop_count, s.stars), (5, 1))
        for _ in range(20):
            s.update(DT, m.Inp(any_pressed=True))
        self.assertEqual(s.pop_count, 25)
        self.assertEqual(s.stars, 5)
        self.assertTrue(all(b["popped"] for b in s.bubbles))
        self.assertGreater(s.party_t, 0.0)
        self.assertTrue(any(p.kind == "confetti" for p in s.particles))
        self.flush_q()
        self.assertIn(("play", 3, m.SND_CLEAN), px._state["log"])
        self.assertIn(("play", 3, m.SND_FANFARE), px._state["log"])
        s.draw()
        s.update(DT, m.Inp(px=120.0, py=96.0, pressed=True, held=True))
        s.update(DT, m.Inp(any_pressed=True))
        self.assertEqual(s.pop_count, 25)
        for _ in range(120):
            s.update(DT, m.Inp())
            if s.party_t == 0.0:
                break
        self.assertEqual(s.party_t, 0.0)
        self.assertFalse(any(b["popped"] for b in s.bubbles))
        self.assertEqual((s.pop_count, s.stars), (0, 0))
        s.draw()
        s.update(DT, m.Inp(any_pressed=True))
        self.assertEqual(s.pop_count, 1)

    def test_draw_smoke_with_hint_partial_sheet_and_party(self):
        s = self.s
        s.draw()
        for _ in range(int((s.HINT_DELAY + 0.2) / DT)):
            s.update(DT, m.Inp())
        self.assertGreater(s.idle_t, s.HINT_DELAY)
        s.draw()
        for i in range(8):
            s.update(DT, m.Inp(px=40.0 + i * 20.0, py=60.0 + (i % 2) * 20.0,
                               pressed=True, held=True))
            s.draw()
        for _ in range(220):
            s.update(DT, m.Inp(any_pressed=True))
            if s.party_t > 0.0:
                break
        for _ in range(30):
            s.update(DT, m.Inp())
            s.draw()


# ===========================================================================
# DANCE
# ===========================================================================


class DanceTests(Base):
    def setUp(self):
        super().setUp()
        self.scene(17)
        self.freeze(self.dance)
        self.s = self.dance
        px._state["log"].clear()

    def test_setup_four_dancers_and_draw(self):
        s = self.s
        self.assertEqual([c.kind for c in s.dancers], ["puni", "kero", "piyo", "usa"])
        self.assertEqual(s.creatures, s.dancers)
        self.assertEqual((s.stars, s.party_t, s.move_t), (0, 0.0, 0.0))
        s.draw()
        for _ in range(20):
            s.update(DT, m.Inp())
            s.draw()

    def test_tap_triggers_dance_move_drums_and_notes(self):
        s = self.s
        s.update(DT, m.Inp(px=120.0, py=90.0, pressed=True, held=True))
        self.assertEqual(s.stars, 1)
        self.assertEqual((s.move_kind, s.move_i), (0, 1))
        self.assertGreater(s.move_t, 0.0)
        self.assertIn(("play", 3, m.SND_DRUM_BASE + 0), px._state["log"])
        self.assertIn(("play", 2, m.SND_NOTE_BASE + 0), px._state["log"])
        self.assertTrue(all(c.happy > 0.0 for c in s.dancers))
        self.assertTrue(any(c.vz > 0.0 for c in s.dancers))
        self.assertTrue(any(p.kind == "star" for p in s.particles))
        self.flush_q()
        self.assertIn(("play", 3, m.VOICE["puni"]), px._state["log"])
        # holding does not repeat the move
        for _ in range(10):
            s.update(DT, m.Inp(px=120.0, py=90.0, held=True))
        self.assertEqual(s.stars, 1)

    def test_wiggle_and_side_moves_shift_the_dancers(self):
        s = self.s
        s.update(DT, m.Inp(any_pressed=True))        # kind 0 (jump)
        s.update(DT, m.Inp(any_pressed=True))        # kind 1 (wiggle)
        self.assertEqual(s.move_kind, 1)
        s.update(DT, m.Inp())
        self.assertGreater(abs(s.dancers[0].x - s.XS[0]), 0.5)
        self.assertGreater(abs(s.dancers[1].x - s.XS[1]), 0.5)
        s.update(DT, m.Inp(any_pressed=True))        # kind 2 (side to side)
        self.assertEqual(s.move_kind, 2)
        s.update(DT, m.Inp())
        self.assertGreater(abs(s.dancers[0].x - s.XS[0]), 0.2)
        # dancers bounce to the beat even when nobody touches them
        for _ in range(30):
            s.update(DT, m.Inp())
        self.assertLess(s.dancers[0].y, s.BASE_Y)

    def test_four_moves_cycle_and_fifth_starts_party(self):
        s = self.s
        kinds = []
        for i in range(4):
            s.update(DT, m.Inp(any_pressed=True))
            kinds.append(s.move_kind)
            self.assertEqual(s.stars, i + 1)
            self.assertIn(("play", 3, m.SND_DRUM_BASE + i), px._state["log"])
        self.assertEqual(kinds, [0, 1, 2, 3])
        self.assertTrue(any(p.kind == "heart" for p in s.particles))
        s.update(DT, m.Inp(any_pressed=True))        # 5th tap -> party
        self.assertEqual(s.move_kind, 3)
        self.assertEqual(s.stars, 5)
        self.assertGreater(s.party_t, 0.0)
        self.assertTrue(any(p.kind == "confetti" for p in s.particles))
        self.flush_q()
        self.assertIn(("play", 3, m.SND_FANFARE), px._state["log"])
        s.draw()
        # during the party taps keep the party going without changing stars
        s.update(DT, m.Inp(any_pressed=True))
        self.assertEqual(s.stars, 5)
        s.draw()
        for _ in range(120):
            s.update(DT, m.Inp())
            if s.party_t == 0.0:
                break
        self.assertEqual((s.party_t, s.stars, s.note_i), (0.0, 0, 0))
        s.update(DT, m.Inp(any_pressed=True))
        self.assertEqual(s.stars, 1)

    def test_draw_smoke_with_moves_party_and_hint(self):
        s = self.s
        s.draw()
        for i in range(220):
            s.update(DT, m.Inp(any_pressed=(i % 11 == 0)))
            if i % 7 == 0:
                s.draw()
        s.draw()
        for _ in range(100):
            s.update(DT, m.Inp())
        s.draw()


# ===========================================================================
# SLIDE
# ===========================================================================


class SlideTests(Base):
    def setUp(self):
        super().setUp()
        self.scene(18)
        self.freeze(self.slide)
        self.s = self.slide
        px._state["log"].clear()

    def test_setup_ready_on_the_platform(self):
        s = self.s
        self.assertEqual(s.state, "ready")
        self.assertEqual((s.stars, s.slides, s.party_t), (0, 0, 0.0))
        self.assertEqual(len(s.pit_balls), 20)
        self.assertAlmostEqual(s.puni.x, s.READY[0], places=3)
        self.assertAlmostEqual(s.puni.y, s.READY[1], delta=1.5)
        s.draw()

    def test_tap_slides_down_splashes_scores_and_returns(self):
        s = self.s
        s.update(DT, m.Inp(px=120.0, py=80.0, pressed=True, held=True))
        self.assertEqual(s.state, "slide")
        self.assertIn(("play", 3, m.SND_WHEE), px._state["log"])
        self.assertIn(("play", 2, m.SND_NOTE_BASE + 0), px._state["log"])
        # part way down the chute Puni follows the curve
        for _ in range(12):
            s.update(DT, m.Inp())
        self.assertEqual(s.state, "slide")
        u = s.state_t / s.SLIDE_TIME
        ex, ey = s._bez(u ** 1.55)
        self.assertAlmostEqual(s.puni.x, ex, delta=0.01)
        self.assertAlmostEqual(s.puni.y, ey - 8.0, delta=0.01)
        s.draw()
        for _ in range(60):
            s.update(DT, m.Inp())
            if s.state == "splash":
                break
        self.assertEqual(s.state, "splash")
        self.assertEqual((s.slides, s.stars), (1, 1))
        self.assertGreater(s.splash_t, 0.0)
        self.assertGreater(s.kero.happy, 0.0)
        self.assertGreater(s.kero.vz, 0.0)
        self.assertGreater(s.piyo.happy, 0.0)
        self.assertTrue(any(p.kind == "heart" for p in s.particles))
        self.assertTrue(any(p.kind == "bubble" for p in s.particles))
        self.assertIn(("play", 2, m.SND_NOTE_BASE + 4), px._state["log"])
        self.flush_q()
        self.assertIn(("play", 3, m.VOICE["puni"]), px._state["log"])
        s.draw()
        for _ in range(60):
            s.update(DT, m.Inp())
            if s.state == "return":
                break
        self.assertEqual(s.state, "return")
        self.draw_smoke_steps(6)
        for _ in range(60):
            s.update(DT, m.Inp())
            if s.state == "ready":
                break
        self.assertEqual(s.state, "ready")
        self.assertAlmostEqual(s.puni.x, s.READY[0], places=3)
        self.assertAlmostEqual(s.puni.y, s.READY[1], delta=2.0)
        self.assertEqual((s.stars, s.slides), (1, 1))
        s.draw()

    def draw_smoke_steps(self, n):
        for _ in range(n):
            self.s.update(DT, m.Inp())
            self.s.draw()

    def test_tap_while_busy_queues_another_slide(self):
        s = self.s
        s.update(DT, m.Inp(pressed=True, held=True))
        for _ in range(6):
            s.update(DT, m.Inp())
        s.update(DT, m.Inp(pressed=True, held=True))   # impatient tap mid-slide
        self.assertTrue(s.queued)
        self.assertEqual(s.state, "slide")
        splashes = 0
        last = s.state
        for _ in range(240):
            s.update(DT, m.Inp())
            if s.state == "splash" and last != "splash":
                splashes += 1
            last = s.state
            if splashes >= 2 and s.state == "ready":
                break
        self.assertEqual(splashes, 2)
        self.assertEqual((s.slides, s.stars), (2, 2))
        self.assertFalse(s.queued)
        self.assertEqual(s.state, "ready")

    def test_five_slides_party_and_reset(self):
        s = self.s
        for _ in range(5):
            s._splash()
        self.assertEqual((s.slides, s.stars), (5, 5))
        self.assertGreater(s.party_t, 0.0)
        self.assertTrue(any(p.kind == "confetti" for p in s.particles))
        self.flush_q()
        self.assertIn(("play", 3, m.SND_CLEAN), px._state["log"])
        self.assertIn(("play", 3, m.SND_FANFARE), px._state["log"])
        s.draw()
        for _ in range(200):
            s.update(DT, m.Inp())
            if s.party_t == 0.0 and s.state == "ready":
                break
        self.assertEqual((s.party_t, s.stars, s.slides, s.note_i), (0.0, 0, 0, 0))
        s.draw()
        s.update(DT, m.Inp(any_pressed=True))
        self.assertEqual(s.state, "slide")

    def test_draw_smoke_full_slide_and_hint(self):
        s = self.s
        s.draw()
        for _ in range(int((s.HINT_DELAY + 0.3) / DT)):
            s.update(DT, m.Inp())
        self.assertGreater(s.idle_t, s.HINT_DELAY)
        s.draw()
        for i in range(180):
            self.s.update(DT, m.Inp(any_pressed=(i in (0, 57, 118))))
            if i % 4 == 0:
                s.draw()
        s.draw()


# ===========================================================================
# DOKO (where is ...?)
# ===========================================================================


class DokoTests(Base):
    def setUp(self):
        super().setUp()
        self.scene(19)
        self.freeze(self.doko)
        self.s = self.doko
        px._state["log"].clear()

    def target_friend(self):
        return self.s._target_friend()

    def tap_friend(self, f):
        wx, wy = self.s._slot_xy(f["slot"])
        self.s.update(DT, m.Inp(px=wx, py=wy, pressed=True, held=True))

    def run_until_phase(self, wanted, n=260):
        s = self.s
        for _ in range(n):
            s.update(DT, m.Inp())
            if s.phase in wanted:
                return s.phase
        return s.phase

    def test_setup_six_friends_in_six_windows(self):
        s = self.s
        self.assertEqual(len(s.friends), 6)
        self.assertEqual(sorted(f["kind"] for f in s.friends), sorted(m.SPECIES))
        self.assertEqual(sorted(f["slot"] for f in s.friends), [0, 1, 2, 3, 4, 5])
        self.assertEqual(s.phase, "play")
        self.assertEqual((s.stars, s.wrong_i), (0, 0))
        self.assertIn(s.target_kind, m.SPECIES)
        target = self.target_friend()
        self.assertEqual(target["kind"], s.target_kind)
        s.update(DT, m.Inp())
        for f in s.friends:
            wx, wy = s._slot_xy(f["slot"])
            self.assertAlmostEqual(f["c"].x, wx)
            self.assertAlmostEqual(f["c"].y, wy + 1.0)
        s.draw()

    def test_tap_the_right_friend_scores_and_starts_shuffle(self):
        s = self.s
        f = self.target_friend()
        old_slot = f["slot"]
        self.tap_friend(f)
        self.assertEqual(s.stars, 1)
        self.assertEqual(s.phase, "found")
        self.assertGreater(f["c"].happy, 0.0)
        self.assertGreater(f["c"].vz, 0.0)
        self.assertIn(("play", 3, m.SND_CLEAN), px._state["log"])
        self.assertIn(("play", 2, m.SND_NOTE_BASE + 0), px._state["log"])
        self.assertTrue(any(p.kind == "heart" for p in s.particles))
        self.flush_q()
        self.assertIn(("play", 3, m.VOICE[f["kind"]]), px._state["log"])
        s.draw()
        # while celebrating, taps are ignored
        self.tap_friend(f)
        self.assertEqual(s.stars, 1)
        self.assertEqual(self.run_until_phase(("shuffle",)), "shuffle")
        # while the shutters are closed the friend slots do not matter yet
        s.draw()
        self.assertEqual(self.run_until_phase(("play",)), "play")
        self.assertEqual(sorted(f2["slot"] for f2 in s.friends), [0, 1, 2, 3, 4, 5])
        self.assertNotEqual(s.target_kind, f["kind"])   # a new friend to find
        self.assertNotEqual(f["slot"], old_slot)        # nobody stayed in place
        self.assertEqual(sum(1 for f2 in s.friends if f2["slot"] == old_slot), 1)
        s.draw()

    def test_tap_a_wrong_friend_only_giggles(self):
        s = self.s
        f = self.target_friend()
        wrong = next(w for w in s.friends if w["kind"] != f["kind"])
        self.tap_friend(wrong)
        self.assertEqual(s.stars, 0)
        self.assertEqual(s.phase, "play")
        self.assertEqual(s.wrong_i, 1)
        self.assertGreater(wrong["c"].happy, 0.0)
        self.assertIn(("play", 3, m.VOICE[wrong["kind"]]), px._state["log"])
        self.assertNotIn(("play", 3, m.SND_CLEAN), px._state["log"])
        s.draw()
        # a third miss (or a quiet pause) shows the hint ring + hand
        for _ in range(2):
            self.tap_friend(wrong)
        self.assertGreaterEqual(s.wrong_i, 3)
        s.draw()
        self.assertEqual(s.stars, 0)

    def test_tap_outside_windows_sparkles_only(self):
        s = self.s
        for x, y in ((120, 60), (120, 30), (8, 170), (232, 60)):
            s.update(DT, m.Inp(px=x, py=y, pressed=True, held=True))
            self.assertEqual(s.stars, 0)
            self.assertEqual(s.wrong_i, 0)
            self.assertEqual(s.phase, "play")
        self.assertTrue(s.particles)
        s.draw()

    def test_any_key_finds_the_target_and_five_finds_party(self):
        s = self.s
        for i in range(4):
            kind_before = s.target_kind
            s.update(DT, m.Inp(any_pressed=True))
            self.assertEqual(s.stars, i + 1)
            self.assertEqual(s.phase, "found")
            self.assertEqual(s.found_kind, kind_before)
            self.assertEqual(self.run_until_phase(("shuffle",)), "shuffle")
            s.draw()
            self.assertEqual(self.run_until_phase(("play",)), "play")
            self.assertNotEqual(s.target_kind, kind_before)
            self.assertEqual(s.stars, i + 1)
        # the fifth find turns the celebration into a party
        kind_before = s.target_kind
        s.update(DT, m.Inp(any_pressed=True))
        self.assertEqual(s.stars, 5)
        self.assertEqual(self.run_until_phase(("party", "shuffle")), "party")
        self.assertEqual(s.phase, "party")
        self.assertGreater(s.phase_t, 0.0)
        self.assertTrue(any(p.kind == "confetti" for p in s.particles))
        self.flush_q()
        self.assertIn(("play", 3, m.SND_FANFARE), px._state["log"])
        s.draw()
        s.update(DT, m.Inp(any_pressed=True))
        s.draw()
        self.assertEqual(s.stars, 5)
        self.assertEqual(self.run_until_phase(("shuffle",)), "shuffle")
        self.assertEqual((s.stars, s.note_i), (0, 0))
        s.draw()
        self.assertEqual(self.run_until_phase(("play",)), "play")
        self.assertNotEqual(s.target_kind, kind_before)
        s.update(DT, m.Inp(any_pressed=True))
        self.assertEqual(s.stars, 1)

    def test_idle_hint_and_draw_smoke_through_a_cycle(self):
        s = self.s
        s.draw()
        for _ in range(int((s.HINT_DELAY + 0.2) / DT)):
            s.update(DT, m.Inp())
        self.assertGreater(s.idle_t, s.HINT_DELAY)
        s.draw()
        # tapping resets the idle timer; a wrong tap giggles, then the right one scores
        f = self.target_friend()
        wrong = next(w for w in s.friends if w["kind"] != f["kind"])
        self.tap_friend(wrong)
        self.assertLess(s.idle_t, 0.1)
        self.tap_friend(f)
        for i in range(130):
            s.update(DT, m.Inp())
            if i % 6 == 0:
                s.draw()
        s.draw()
        self.assertGreaterEqual(s.stars, 1)

# ===========================================================================
# FIREWORKS
# ===========================================================================


class FireworksTests(Base):
    def setUp(self):
        super().setUp()
        self.scene(20)
        self.s = self.fireworks
        px._state["log"].clear()

    def ticks(self, n):
        for _ in range(n):
            self.s.update(DT, m.Inp())

    def test_setup_launch_and_burst_score(self):
        s = self.s
        self.assertEqual((s.stars, s.note_i, s.party_t), (0, 0, 0.0))
        self.assertEqual(len(s.twinkles), 38)
        self.assertTrue(s.houses)
        s.draw()
        # tapping the sky sends a rocket up to that spot; nothing scores yet
        s.update(DT, m.Inp(px=80, py=70, pressed=True, held=True))
        self.assertEqual(len(s.rockets), 1)
        r = s.rockets[0]
        self.assertEqual((r["x1"], r["y1"]), (80.0, 70.0))
        self.assertEqual(r["y0"], 156.0)
        self.assertTrue(r["score"])
        self.assertEqual(s.stars, 0)
        self.assertFalse(any(p.kind == "star" for p in s.particles))
        s.draw()                                     # rocket climbing
        self.ticks(8)
        self.assertEqual(s.rockets, [])
        self.assertEqual(s.stars, 1)
        self.assertTrue(s.flashes)
        self.assertTrue(any(p.kind == "star" for p in s.particles))
        self.assertTrue(any(p.kind == "heart" for p in s.particles))
        self.assertIn(("play", 3, m.SND_BOOM), px._state["log"])
        self.assertIn(("play", 2, m.SND_NOTE_BASE + 0), px._state["log"])
        s.draw()                                     # burst + flash + stars

    def test_taps_are_clamped_and_any_key_fires_a_random_rocket(self):
        s = self.s
        # corners are clamped so rockets always burst on screen
        s.update(DT, m.Inp(px=2, py=176, pressed=True))
        self.assertEqual((s.rockets[0]["x1"], s.rockets[0]["y1"]), (16.0, 126.0))
        s.update(DT, m.Inp(px=238, py=4, pressed=True))
        self.assertEqual((s.rockets[-1]["x1"], s.rockets[-1]["y1"]), (224.0, 30.0))
        self.assertEqual(s.color_i, 2)
        s.rockets.clear()
        for i in range(5):
            s.update(DT, m.Inp(any_pressed=True))
            r = s.rockets[-1]
            self.assertTrue(45.0 <= r["x1"] <= 195.0)
            self.assertTrue(42.0 <= r["y1"] <= 104.0)
            self.ticks(10)
            self.assertEqual(s.stars, i + 1)
            s.draw()
        # each of the five bursts steps the melody along
        for i in range(5):
            self.assertIn(("play", 2, m.SND_NOTE_BASE + (i % 8)), px._state["log"])
        self.assertGreater(s.party_t, 0.0)           # the fifth burst is a party

    def test_holding_keeps_launching_rockets(self):
        s = self.s
        s.update(DT, m.Inp(px=120, py=80, pressed=True, held=True))
        self.assertEqual(s.stars, 0)
        for k in range(15):
            s.update(DT, m.Inp(px=120, py=80, held=True))
            if k == 4:
                s.draw()
        self.ticks(14)
        self.assertEqual(s.stars, 2)                 # press + one held repeat
        self.assertEqual(s.rockets, [])
        # with nobody touching the screen no more rockets appear by themselves
        self.ticks(20)
        self.assertEqual(s.stars, 2)
        self.assertEqual(s.rockets, [])

    def test_five_bursts_start_a_fireworks_party_and_reset(self):
        s = self.s
        for i in range(4):
            s.update(DT, m.Inp(px=60 + i * 24, py=70, pressed=True))
            self.ticks(10)
            self.assertEqual(s.stars, i + 1)
            self.assertEqual(s.party_t, 0.0)
            self.assertEqual(s.rockets, [])
        px._state["log"].clear()
        s.update(DT, m.Inp(px=180, py=64, pressed=True))
        self.ticks(10)
        self.assertEqual(s.stars, 5)
        self.assertGreater(s.party_t, 0.0)
        self.assertTrue(any(p.kind == "confetti" for p in s.particles))
        self.assertTrue(s.rockets)                   # the party fires its own rockets
        self.assertTrue(s.flashes)
        self.flush_q()
        self.assertIn(("play", 3, m.SND_FANFARE), px._state["log"])
        s.draw()
        # tapping during the party still launches pretty rockets, never extra stars
        s.update(DT, m.Inp(px=100, py=60, pressed=True))
        self.assertEqual(s.stars, 5)
        self.ticks(12)
        self.assertEqual(s.stars, 5)
        self.assertGreater(s.party_t, 0.0)
        s.draw()
        # let the party play out and finish
        for k in range(140):
            s.update(DT, m.Inp())
            if k % 12 == 0:
                s.draw()
            if s.party_t == 0.0:
                break
        self.assertEqual(s.party_t, 0.0)
        self.assertEqual((s.stars, s.note_i), (0, 0))
        self.assertIn(("play", 3, m.SND_POP), px._state["log"])
        # stray party rockets still in the air must not score for the new round
        self.ticks(16)
        self.assertEqual(s.rockets, [])
        self.assertEqual(s.stars, 0)
        self.assertEqual(s.party_t, 0.0)
        s.draw()
        # the next round starts counting from zero again
        s.update(DT, m.Inp(any_pressed=True))
        self.ticks(10)
        self.assertEqual(s.stars, 1)
        self.assertEqual(s.note_i, 1)

    def test_idle_hint_and_party_draw_smoke(self):
        s = self.s
        for k in range(int((s.HINT_DELAY + 0.3) / DT)):
            s.update(DT, m.Inp())
            if k % 25 == 0:
                s.draw()
        self.assertGreater(s.idle_t, s.HINT_DELAY)
        self.assertEqual(s.stars, 0)
        s.draw()
        s.update(DT, m.Inp(px=120, py=80, pressed=True))
        self.assertLess(s.idle_t, 0.1)
        s.draw()
        self.ticks(10)
        self.assertEqual(s.stars, 1)
        s.draw()
        for i in range(4):
            s.update(DT, m.Inp(px=50 + i * 30, py=60 + i * 6, pressed=True))
            s.draw()
            for k in range(10):
                s.update(DT, m.Inp())
                if k % 3 == 0:
                    s.draw()
        self.assertGreater(s.party_t, 0.0)
        self.assertEqual(s.stars, 5)
        for k in range(40):
            s.update(DT, m.Inp())
            if k % 5 == 0:
                s.draw()


# ===========================================================================
# SWING
# ===========================================================================


class SwingTests(Base):
    def setUp(self):
        super().setUp()
        self.scene(21)
        self.s = self.swing
        px._state["log"].clear()

    def push(self):
        self.s.update(DT, m.Inp(px=120, py=80, pressed=True))

    def ticks(self, n):
        for _ in range(n):
            self.s.update(DT, m.Inp())

    def test_setup_at_rest_and_draw(self):
        s = self.s
        self.assertEqual((s.theta, s.omega, s.stars, s.party_t), (0.0, 0.0, 0, 0.0))
        self.assertEqual(len(s.creatures), 3)
        self.assertEqual((s.puni.kind, s.kero.kind, s.piyo.kind), ("puni", "kero", "piyo"))
        s.update(DT, m.Inp())
        self.assertAlmostEqual(s.puni.x, 120.0, places=3)
        self.assertAlmostEqual(s.puni.y, 126.0, places=3)
        self.assertAlmostEqual(s.kero.x, s.kero.ax, places=3)
        self.assertAlmostEqual(s.piyo.y, s.piyo.ay, places=3)
        s.draw()

    def test_push_swings_in_the_current_direction_and_scores(self):
        s = self.s
        self.push()
        self.assertEqual(s.stars, 1)
        self.assertGreater(s.omega, 0.5)
        self.assertGreater(s.puni.sq, 0.2)            # squash & stretch on the kick
        self.assertGreater(s.puni.happy, 0.0)
        self.assertIn(("play", 3, m.SND_SWOOSH), px._state["log"])
        self.assertIn(("play", 2, m.SND_NOTE_BASE + 0), px._state["log"])
        self.assertTrue(any(p.kind == "star" for p in s.particles))
        s.draw()
        # the pendulum swings forward, slows down and comes back the other way
        self.ticks(8)
        self.assertGreater(s.theta, 0.1)
        thetas = []
        for _ in range(60):
            s.update(DT, m.Inp())
            thetas.append(s.theta)
        self.assertLessEqual(max(thetas), s.MAX_ANGLE + 1e-6)
        self.assertTrue(any(t < -0.05 for t in thetas[8:]))
        # once it is heading back, a tap kicks it further in that same direction
        s.theta, s.omega = -0.1, -0.6
        self.push()
        self.assertEqual(s.stars, 2)
        self.assertLess(s.omega, -1.0)
        self.assertIn(("play", 2, m.SND_NOTE_BASE + 1), px._state["log"])
        # speed is capped so Puni never swings right off the screen
        s.theta, s.omega = 0.5, 1.9
        self.push()
        self.assertEqual(s.stars, 3)
        self.assertLessEqual(s.omega, s.MAX_OMEGA)
        self.assertGreater(s.omega, 1.8)
        self.ticks(6)
        self.assertLessEqual(abs(s.theta), s.MAX_ANGLE + 1e-6)
        s.draw()

    def test_any_key_pushes_and_holding_only_pauses_the_hint(self):
        s = self.s
        s.update(DT, m.Inp(any_pressed=True))
        self.assertEqual(s.stars, 1)
        self.assertIn(("play", 3, m.SND_SWOOSH), px._state["log"])
        for _ in range(20):
            s.update(DT, m.Inp(held=True))
        self.assertEqual(s.stars, 1)                  # holding does not keep kicking
        self.assertEqual(s.idle_t, 0.0)
        s.update(DT, m.Inp(px=40, py=140, pressed=True))
        self.assertEqual(s.stars, 2)

    def test_spectators_cheer_at_the_top_of_the_swing(self):
        s = self.s
        s.theta, s.omega = 0.8, 0.0
        s.update(DT, m.Inp())
        self.assertTrue(s.cheered)
        self.assertGreater(s.kero.happy, 0.0)
        self.assertGreater(s.piyo.happy, 0.0)
        self.assertGreater(s.kero.vz, 0.0)
        self.assertIn(("play", 3, m.SND_SPARKLE), px._state["log"])
        self.assertTrue(any(p.kind == "heart" for p in s.particles))
        s.draw()
        # once the swing drops low again the cheer flag resets for the next pass
        s.theta, s.omega = 0.05, -0.05
        s.update(DT, m.Inp())
        self.assertFalse(s.cheered)
        # and it can cheer again on the other side
        s.theta, s.omega = -0.8, 0.0
        s.update(DT, m.Inp())
        self.assertTrue(s.cheered)

    def test_five_pushes_party_and_reset(self):
        s = self.s
        for i in range(4):
            self.push()
            self.ticks(10)
            self.assertEqual(s.stars, i + 1)
            self.assertEqual(s.party_t, 0.0)
            self.assertLessEqual(abs(s.theta), s.MAX_ANGLE + 1e-6)
            s.draw()
        px._state["log"].clear()
        self.push()
        self.assertEqual(s.stars, 5)
        self.assertAlmostEqual(s.party_t, s.PARTY_LEN - DT)   # party just began
        self.assertTrue(any(p.kind == "confetti" for p in s.particles))
        self.assertTrue(any(p.kind == "heart" for p in s.particles))
        self.assertGreater(s.kero.happy, 0.0)
        self.assertGreater(s.piyo.happy, 0.0)
        self.assertGreater(s.kero.vz, 0.0)
        self.assertLessEqual(abs(s.omega), s.MAX_OMEGA + 0.15)
        self.flush_q()
        self.assertIn(("play", 3, m.SND_FANFARE), px._state["log"])
        s.draw()
        # pushing during the party still swings, but does not score extra stars
        self.push()
        self.assertEqual(s.stars, 5)
        self.assertGreater(s.party_t, 0.0)
        s.draw()
        # party winds down; the swing keeps its momentum, stars and melody reset
        for k in range(int(s.PARTY_LEN / DT) + 4):
            s.update(DT, m.Inp())
            if k % 15 == 0:
                s.draw()
            if s.party_t == 0.0:
                break
        self.assertEqual(s.party_t, 0.0)
        self.assertEqual((s.stars, s.note_i), (0, 0))
        self.assertIn(("play", 3, m.SND_POP), px._state["log"])
        s.draw()
        self.push()
        self.assertEqual(s.stars, 1)
        self.assertIn(("play", 2, m.SND_NOTE_BASE + 0), px._state["log"])

    def test_idle_hint_and_draw_smoke(self):
        s = self.s
        for k in range(int((s.HINT_DELAY + 0.2) / DT)):
            s.update(DT, m.Inp())
            if k % 15 == 0:
                s.draw()
        self.assertGreater(s.idle_t, s.HINT_DELAY)
        self.assertLess(abs(s.omega), 0.05)
        s.draw()
        self.push()
        self.assertLess(s.idle_t, 0.1)
        self.assertEqual(s.stars, 1)
        for k in range(60):
            s.update(DT, m.Inp())
            if k % 6 == 0:
                s.draw()
        self.assertGreater(abs(s.puni.x - 120.0), 5.0)


# ===========================================================================
# TRAIN
# ===========================================================================


class TrainTests(Base):
    def setUp(self):
        super().setUp()
        self.scene(22)
        self.s = self.train
        px._state["log"].clear()

    def ticks(self, n):
        for _ in range(n):
            self.s.update(DT, m.Inp())

    def wait_seat(self, car, n=30):
        for _ in range(n):
            if self.s.seats[car] is not None:
                return
            self.s.update(DT, m.Inp())
        self.fail("friend never sat down")

    def test_setup_three_waiting_friends_and_draw(self):
        s = self.s
        self.assertEqual(len(s.friends), 3)
        kinds = [f["kind"] for f in s.friends]
        self.assertEqual(len(set(kinds)), 3)
        for k in kinds:
            self.assertIn(k, m.SPECIES)
        self.assertTrue(all(f["state"] == "wait" for f in s.friends))
        self.assertEqual(s.seats, [None, None, None])
        self.assertEqual((s.stars, s.state, s.train_x), (0, "board", 0.0))
        self.assertEqual([f["wi"] for f in s.friends], [0, 1, 2])
        s.update(DT, m.Inp())
        for f in s.friends:
            self.assertAlmostEqual(f["c"].x, s.WAIT_XS[f["wi"]])
            self.assertAlmostEqual(f["c"].y, s.WAIT_Y)
        self.assertAlmostEqual(s.puni.x, s.ENGINE_X + 12.0)
        s.draw()

    def test_tap_a_waiting_friend_boards_the_first_carriage(self):
        s = self.s
        f2 = s.friends[2]
        # generous 20px hit area: tap below-right of the third friend
        s.update(DT, m.Inp(px=s.WAIT_XS[2] + 10, py=s.WAIT_Y + 12, pressed=True))
        self.assertEqual(f2["state"], "fly")
        self.assertEqual(f2["car"], 0)
        self.assertGreater(f2["c"].happy, 0.0)
        self.assertIn(("play", 2, m.SND_NOTE_BASE + 0), px._state["log"])
        self.assertIn(("play", 3, m.SND_POP), px._state["log"])
        self.assertTrue(any(p.kind == "note" for p in s.particles))
        self.assertEqual(s.stars, 0)
        s.draw()                                     # flying through the air
        self.wait_seat(0)
        self.assertEqual(f2["state"], "seat")
        self.assertIs(s.seats[0], f2)
        self.assertEqual(s.stars, 1)
        self.assertIn(("play", 3, m.SND_SPARKLE), px._state["log"])
        self.flush_q()
        self.assertIn(("play", 3, m.VOICE[f2["kind"]]), px._state["log"])
        self.assertTrue(any(p.kind == "heart" for p in s.particles))
        self.assertAlmostEqual(f2["c"].x, s.CAR_XS[0] + s.train_x)
        self.assertAlmostEqual(f2["c"].y, 134.0)
        self.assertEqual(s.state, "board")
        s.draw()

    def test_tapping_anywhere_or_any_key_boards_next_friend_in_order(self):
        s = self.s
        # tapping empty sky waves the leftmost waiting friend aboard
        s.update(DT, m.Inp(px=60, py=50, pressed=True))
        self.assertEqual([f["state"] for f in s.friends], ["fly", "wait", "wait"])
        self.assertEqual(s.friends[0]["car"], 0)
        # any key waves the next one aboard while the first is still flying
        s.update(DT, m.Inp(any_pressed=True))
        self.assertEqual([f["state"] for f in s.friends], ["fly", "fly", "wait"])
        self.assertEqual(s.friends[1]["car"], 1)
        self.assertEqual(s.stars, 0)
        self.wait_seat(0)
        self.assertEqual(s.stars, 1)
        self.assertEqual(s.state, "board")
        s.draw()
        # a tap far from everyone boards the last waiting friend into car 3
        s.update(DT, m.Inp(px=120, py=40, pressed=True))
        self.assertEqual(s.friends[2]["state"], "fly")
        self.assertEqual(s.friends[2]["car"], 2)
        self.wait_seat(1)
        self.wait_seat(2)
        self.assertEqual(s.stars, 3)
        self.assertEqual(s.state, "leave")
        self.assertEqual(s.seats, s.friends)

    def test_third_friend_departs_trains_leave_and_new_round(self):
        s = self.s
        for i in range(3):
            s.update(DT, m.Inp(any_pressed=True))
            if i < 2:
                self.ticks(2)
        self.assertEqual([f["state"] for f in s.friends], ["fly", "fly", "fly"])
        self.assertEqual(s.stars, 0)
        self.assertEqual(s.state, "board")
        for _ in range(30):
            s.update(DT, m.Inp())
            if s.state == "leave":
                break
        self.assertEqual(s.state, "leave")
        self.assertEqual(s.stars, 3)
        self.assertTrue(all(f["state"] == "seat" for f in s.friends))
        self.assertEqual(s.seats, s.friends)
        self.assertGreater(s.leave_t, 0.0)
        self.assertIn(("play", 3, m.SND_WHISTLE), px._state["log"])
        self.assertTrue(any(p.kind == "confetti" for p in s.particles))
        self.flush_q(18)
        self.assertIn(("play", 3, m.SND_FANFARE), px._state["log"])
        self.assertIsNone(self.app.wipe)
        self.assertEqual(self.app.scene_index, 22)
        s.draw()
        # the train puffs to the right; taps during the send-off only sparkle
        x_before = s.train_x
        px._state["log"].clear()
        s.update(DT, m.Inp(px=60, py=60, pressed=True))
        self.assertGreater(s.train_x, x_before)
        self.assertGreater(s.puni.x, s.ENGINE_X + 12.0)
        self.assertEqual(s.stars, 3)
        self.assertTrue(any(p.kind == "star" for p in s.particles))
        self.assertNotIn(("play", 2, m.SND_NOTE_BASE + 3), px._state["log"])
        self.assertEqual(s.state, "leave")
        s.draw()
        for k in range(90):
            if s.state == "board":
                break
            s.update(DT, m.Inp())
            if k % 6 == 0:
                s.draw()
        self.assertEqual(s.state, "board")
        self.assertEqual((s.stars, s.train_x, s.seats), (0, 0.0, [None, None, None]))
        self.assertEqual(s.note_i, 0)
        self.assertAlmostEqual(s.puni.x, s.ENGINE_X + 12.0)
        self.assertTrue(all(f["state"] == "wait" for f in s.friends))
        self.assertEqual(len(set(f["kind"] for f in s.friends)), 3)
        self.assertEqual([f["wi"] for f in s.friends], [0, 1, 2])
        self.assertTrue(all(f["car"] is None for f in s.friends))
        self.assertIn(("play", 3, m.SND_SPARKLE), px._state["log"])
        s.draw()
        # the fresh round is ready to play again
        s.update(DT, m.Inp(any_pressed=True))
        self.assertEqual(s.friends[0]["state"], "fly")
        self.wait_seat(0)
        self.assertEqual(s.stars, 1)
        self.assertEqual(s.state, "board")
        s.draw()

    def test_extra_taps_while_everyone_is_flying_only_sparkle(self):
        s = self.s
        for _ in range(5):
            s.update(DT, m.Inp(px=120, py=40, pressed=True))
        self.assertEqual([f["state"] for f in s.friends], ["fly", "fly", "fly"])
        self.assertTrue(any(p.kind == "star" for p in s.particles))
        self.assertEqual(s.stars, 0)
        self.assertEqual(s.state, "board")
        for _ in range(20):
            s.update(DT, m.Inp())
            if s.state == "leave":
                break
        self.assertEqual(s.state, "leave")
        self.assertEqual(s.stars, 3)
        s.draw()

    def test_idle_hint_resets_on_touch_and_draw_smoke(self):
        s = self.s
        s.draw()
        for k in range(int((s.HINT_DELAY + 0.3) / DT)):
            s.update(DT, m.Inp())
            if k % 20 == 0:
                s.draw()
        self.assertGreater(s.idle_t, s.HINT_DELAY)
        s.draw()
        s.update(DT, m.Inp(any_pressed=True))        # boards friend 0
        self.assertLess(s.idle_t, 0.1)
        self.wait_seat(0)
        self.ticks(12)
        self.assertGreater(s.idle_t, 0.3)
        s.draw()
        # board the rest and draw through the departure and the fresh round
        for i in range(2):
            s.update(DT, m.Inp(any_pressed=True))
            s.draw()
            for k in range(8):
                s.update(DT, m.Inp())
                if k % 2 == 0:
                    s.draw()
        for k in range(90):
            s.update(DT, m.Inp())
            if k % 4 == 0:
                s.draw()
            if s.state == "board" and s.seats == [None, None, None]:
                break
        self.assertEqual(s.state, "board")
        self.assertEqual(s.stars, 0)


# ===========================================================================
# PICNIC
# ===========================================================================


class PicnicTests(Base):
    def setUp(self):
        super().setUp()
        self.scene(23)
        self.s = self.picnic
        px._state["log"].clear()

    def land(self, n=24):
        for _ in range(n):
            if not self.s.flyers:
                return
            self.s.update(DT, m.Inp())
        self.fail("snack never landed")

    def feed(self, x, y):
        self.s.update(DT, m.Inp(px=x, py=y, pressed=True))

    def test_setup_three_friends_and_draw(self):
        s = self.s
        self.assertEqual(len(s.friends), 3)
        kinds = [f["kind"] for f in s.friends]
        self.assertEqual(len(set(kinds)), 3)
        for k in kinds:
            self.assertIn(k, m.SPECIES)
        self.assertEqual([f["x"] for f in s.friends], list(s.XS))
        self.assertEqual([f["bites"] for f in s.friends], [0, 0, 0])
        self.assertFalse(any(f["full"] for f in s.friends))
        self.assertEqual((s.stars, s.party_t, s.flyers), (0, 0.0, []))
        s.update(DT, m.Inp())
        for f in s.friends:
            self.assertAlmostEqual(f["c"].x, f["x"])
            self.assertAlmostEqual(f["c"].y, f["y"])
        s.draw()

    def test_tap_a_friend_feeds_them_a_snack_from_the_basket(self):
        s = self.s
        f = s.friends[2]
        # generous 27px radius: tap below-right of the right-hand friend
        s.update(DT, m.Inp(px=f["x"] + 18, py=f["y"] + 8, pressed=True))
        self.assertEqual(len(s.flyers), 1)
        fl = s.flyers[0]
        self.assertIs(fl["friend"], f)
        self.assertEqual(fl["food"], s.FOODS[0])
        self.assertEqual((fl["x0"], fl["y0"]), (42.0, 146.0))
        self.assertIn(("play", 3, m.SND_POP), px._state["log"])
        self.assertEqual(s.stars, 0)
        s.draw()                                      # snack mid-air
        self.land()
        self.assertEqual(f["bites"], 1)
        self.assertEqual(s.stars, 1)
        self.assertGreater(f["munch_t"], 0.0)
        self.assertGreater(f["c"].happy, 0.0)
        self.assertIn(("play", 2, m.SND_NOTE_BASE + 0), px._state["log"])
        self.assertIn(("play", 3, m.SND_MUNCH), px._state["log"])
        self.assertTrue(any(p.kind == "heart" for p in s.particles))
        s.draw()
        # the same friend still looks hungry: a second snack fills them up
        self.feed(f["x"], f["y"] - 2)
        self.assertEqual(s.flyers[0]["food"], s.FOODS[1])
        self.land()
        self.assertEqual((f["bites"], s.stars), (2, 2))
        self.assertTrue(f["full"])
        self.flush_q()
        self.assertIn(("play", 3, m.VOICE[f["kind"]]), px._state["log"])
        self.assertIn(("play", 3, m.SND_SPARKLE), px._state["log"])
        self.assertEqual(s.party_t, 0.0)
        s.draw()

    def test_empty_taps_and_any_key_feed_the_next_hungry_friend(self):
        s = self.s
        s.draw()
        # tapping the sky feeds whoever is hungriest first (friend 0)
        self.feed(120, 40)
        self.assertIs(s.flyers[0]["friend"], s.friends[0])
        # any key does the same: friend 0 gets a second snack while flying
        s.update(DT, m.Inp(any_pressed=True))
        self.assertEqual(len(s.flyers), 2)
        self.assertIs(s.flyers[1]["friend"], s.friends[0])
        self.land()
        f0 = s.friends[0]
        self.assertEqual((f0["bites"], s.stars, f0["full"]), (2, 2, True))
        self.assertEqual(s.party_t, 0.0)
        s.draw()
        # the next key press feeds friend 1
        s.update(DT, m.Inp(any_pressed=True))
        self.assertIs(s.flyers[0]["friend"], s.friends[1])
        self.land()
        self.assertEqual((s.friends[1]["bites"], s.stars), (1, 3))
        # tapping a full friend only makes them giggle and coo (no snack thrown)
        px._state["log"].clear()
        self.feed(f0["x"], f0["y"])
        self.assertEqual(s.flyers, [])
        self.assertEqual(s.stars, 3)
        self.assertGreater(f0["c"].happy, 0.0)
        self.assertIn(("play", 3, m.VOICE[f0["kind"]]), px._state["log"])
        s.draw()

    def test_extra_fast_taps_queue_at_most_three_flyers_and_never_overfill(self):
        s = self.s
        for _ in range(5):
            self.feed(120, 40)
        self.assertEqual(len(s.flyers), 3)
        self.assertTrue(all(fl["friend"] is s.friends[0] for fl in s.flyers))
        self.land()
        f0 = s.friends[0]
        self.assertEqual(f0["bites"], 3)              # a harmless extra nibble
        self.assertTrue(f0["full"])
        self.assertEqual(s.stars, 2)                  # extra bites never score
        self.assertEqual(s.party_t, 0.0)
        s.draw()
        # the other two friends still finish the round as usual
        for i in (1, 2):
            for _ in range(2):
                self.feed(s.friends[i]["x"], s.friends[i]["y"])
                self.land()
        self.assertEqual(s.stars, 6)
        self.assertGreater(s.party_t, 0.0)

    def test_six_bites_start_a_party_then_a_fresh_round(self):
        s = self.s
        for i in range(3):
            f = s.friends[i]
            for j in range(2):
                self.feed(f["x"], f["y"])
                self.land()
                if i < 2 or j < 1:
                    self.assertEqual(s.party_t, 0.0)
        self.assertEqual(s.stars, 6)
        self.assertEqual(s.party_t, s.PARTY_LEN)
        self.assertTrue(all(fr["full"] for fr in s.friends))
        self.assertTrue(any(p.kind == "confetti" for p in s.particles))
        self.assertTrue(all(fr["c"].happy > 0.0 for fr in s.friends))
        self.assertEqual(s.flyers, [])
        self.flush_q()
        self.assertIn(("play", 3, m.SND_CLEAN), px._state["log"])
        self.assertIn(("play", 3, m.SND_FANFARE), px._state["log"])
        s.draw()
        # during the party taps only burst sparkles and play notes
        px._state["log"].clear()
        s.update(DT, m.Inp(px=100, py=100, pressed=True))
        self.assertIn(("play", 3, m.SND_POP), px._state["log"])
        s.update(DT, m.Inp(any_pressed=True))
        self.assertIn(("play", 2, m.SND_NOTE_BASE + 6), px._state["log"])
        self.assertEqual(s.stars, 6)
        self.assertLess(s.party_t, s.PARTY_LEN)
        self.assertEqual(s.flyers, [])
        s.draw()
        # let the party finish: fresh hungry friends arrive
        for k in range(int(s.PARTY_LEN / DT) + 6):
            s.update(DT, m.Inp())
            if k % 20 == 0:
                s.draw()
            if s.party_t == 0.0:
                break
        self.assertEqual(s.party_t, 0.0)
        self.assertEqual((s.stars, s.note_i, s.food_i), (0, 0, 0))
        self.assertTrue(all(fr["bites"] == 0 and not fr["full"] for fr in s.friends))
        self.assertEqual(len(set(fr["kind"] for fr in s.friends)), 3)
        self.assertIn(("play", 3, m.SND_POP), px._state["log"])
        s.draw()
        # and the next round can be fed straight away
        s.update(DT, m.Inp(any_pressed=True))
        self.assertEqual(len(s.flyers), 1)
        self.land()
        self.assertEqual(s.stars, 1)
        self.assertEqual(s.friends[0]["bites"], 1)
        self.assertEqual(s.party_t, 0.0)

    def test_idle_hint_and_draw_smoke(self):
        s = self.s
        s.draw()
        for k in range(int((s.HINT_DELAY + 0.3) / DT)):
            s.update(DT, m.Inp())
            if k % 20 == 0:
                s.draw()
        self.assertGreater(s.idle_t, s.HINT_DELAY)
        s.draw()
        self.feed(s.friends[0]["x"], s.friends[0]["y"])
        self.assertLess(s.idle_t, 0.1)
        s.draw()
        self.land()
        self.assertEqual(s.stars, 1)
        s.draw()
        for k in range(int((s.HINT_DELAY + 0.3) / DT)):
            s.update(DT, m.Inp())
            if k % 20 == 0:
                s.draw()
        self.assertGreater(s.idle_t, s.HINT_DELAY)
        s.draw()


# ===========================================================================
# SNOWMAN
# ===========================================================================


class SnowmanTests(Base):
    def setUp(self):
        super().setUp()
        self.scene(24)
        self.s = self.snowman
        px._state["log"].clear()

    def press(self):
        self.s.update(DT, m.Inp(px=120, py=90, pressed=True))

    def ticks(self, n):
        for _ in range(n):
            self.s.update(DT, m.Inp())

    def test_setup_starts_with_just_the_base_snowball(self):
        s = self.s
        self.assertEqual((s.stage, s.stars, s.party_t, s.note_i), (0, 0, 0.0, 0))
        self.assertEqual(s.BALLS, ((120.0, 131.0, 23.0), (120.0, 102.0, 17.5),
                                   (120.0, 74.0, 13.5)))
        self.assertEqual(len(s.flakes), 28)
        s.update(DT, m.Inp())
        s.draw()

    def test_taps_build_the_snowman_step_by_step_then_party(self):
        s = self.s
        self.press()
        self.assertEqual((s.stage, s.stars), (1, 1))
        self.assertEqual(s.new_t, s.DROP_TIME)
        self.assertLess(s._drop_offset(), 0.0)
        self.assertLess(s._drop_offset(), -5.0)
        self.assertIn(("play", 2, m.SND_NOTE_BASE + 0), px._state["log"])
        self.assertIn(("play", 3, m.SND_BOING), px._state["log"])
        self.assertTrue(any(p.kind == "star" for p in s.particles))
        s.draw()
        self.ticks(10)
        self.assertEqual(s.new_t, 0.0)
        self.assertEqual(s._drop_offset(), 0.0)
        s.draw()
        # any key adds the head and face
        s.update(DT, m.Inp(any_pressed=True))
        self.assertEqual((s.stage, s.stars), (2, 2))
        self.assertEqual(s.new_t, s.DROP_TIME)
        self.assertLess(s._drop_offset(), 0.0)
        self.assertIn(("play", 2, m.SND_NOTE_BASE + 1), px._state["log"])
        self.assertIn(("play", 3, m.SND_BOING), px._state["log"])
        s.draw()
        self.ticks(10)
        # holding a key does not add the hat; a fresh press does (party!)
        for _ in range(15):
            s.update(DT, m.Inp(held=True))
        self.assertEqual(s.stage, 2)
        self.assertEqual(s.party_t, 0.0)
        px._state["log"].clear()
        self.press()
        self.assertEqual((s.stage, s.stars), (3, 3))
        self.assertEqual(s.party_t, s.PARTY_LEN)
        self.assertEqual(s.new_t, s.DROP_TIME)
        self.assertTrue(any(p.kind == "confetti" for p in s.particles))
        self.assertTrue(any(p.kind == "heart" for p in s.particles))
        self.assertIn(("play", 3, m.SND_CLEAN), px._state["log"])
        self.assertIsNone(self.app.wipe)
        self.assertEqual(self.app.scene_index, 24)
        self.flush_q()
        self.assertIn(("play", 3, m.SND_FANFARE), px._state["log"])
        s.draw()
        self.ticks(10)
        s.draw()

    def test_party_taps_only_celebrate_then_reset_to_a_fresh_snowman(self):
        s = self.s
        for _ in range(3):
            self.press()
            self.ticks(10)
        self.assertEqual((s.stage, s.stars), (3, 3))
        self.assertGreater(s.party_t, 0.0)
        px._state["log"].clear()
        s.update(DT, m.Inp(px=80, py=70, pressed=True))
        self.assertEqual((s.stage, s.stars), (3, 3))
        self.assertIn(("play", 3, m.SND_POP), px._state["log"])
        self.assertTrue(any(p.kind == "star" for p in s.particles))
        s.update(DT, m.Inp(any_pressed=True))
        self.assertIn(("play", 2, m.SND_NOTE_BASE + 2), px._state["log"])
        self.assertEqual((s.stage, s.stars), (3, 3))
        s.draw()
        for k in range(int(s.PARTY_LEN / DT) + 6):
            s.update(DT, m.Inp())
            if k % 20 == 0:
                s.draw()
            if s.party_t == 0.0:
                break
        self.assertEqual(s.party_t, 0.0)
        self.assertEqual((s.stage, s.stars, s.note_i), (0, 0, 0))
        self.assertEqual(s.new_t, 0.3)
        self.assertIn(("play", 3, m.SND_POP), px._state["log"])
        self.assertTrue(s.particles)
        s.draw()
        # the fresh snowman can be built again from the very first note
        px._state["log"].clear()
        self.ticks(10)
        self.press()
        self.assertEqual((s.stage, s.stars), (1, 1))
        self.assertIn(("play", 2, m.SND_NOTE_BASE + 0), px._state["log"])
        self.assertIn(("play", 3, m.SND_BOING), px._state["log"])
        s.draw()

    def test_idle_hint_and_draw_smoke_at_every_stage(self):
        s = self.s
        for stage in (0, 1, 2):
            s.stage = stage
            s.idle_t = 0.0
            for k in range(int((s.HINT_DELAY + 0.2) / DT)):
                s.update(DT, m.Inp())
                if k % 25 == 0:
                    s.draw()
            self.assertGreater(s.idle_t, s.HINT_DELAY)
            s.draw()
        s.stage = 0
        s.idle_t = 0.0
        self.press()
        self.assertLess(s.idle_t, 0.1)
        self.assertEqual(s.stage, 1)
        for k in range(20):
            s.update(DT, m.Inp())
            s.draw()
        # snow keeps falling as time passes and the scene still draws fine
        self.app.time += 1.0
        s.draw()


if __name__ == "__main__":
    unittest.main(verbosity=2)
