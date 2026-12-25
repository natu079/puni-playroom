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
TILE_CENTERS = (
    (45, 60), (120, 60), (195, 60),
    (45, 124), (120, 124), (195, 124),
)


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

    def menu_wait(self, n=6):
        """Let a menu page slide finish (drives the menu directly)."""
        for _ in range(n):
            self.menu.update(m.DT, m.Inp())
        self.assertEqual(self.menu.slide_t, 0.0)

    def goto_page(self, page):
        if self.menu.page != page:
            self.menu._flip(page, 1 if page > self.menu.page else -1)
            self.menu_wait()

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
        self.assertEqual(len(app.scenes), 13)
        self.assertEqual(self.menu.sel, 0)
        self.assertEqual(self.menu.page, 0)
        self.assertEqual(len(self.menu.TILES), 12)
        app.draw()
        for _ in range(20):
            app.update()
            app.draw()

    def test_click_every_tile_opens_its_scene(self):
        for page in (0, 1):
            for j, (cx, cy) in enumerate(TILE_CENTERS):
                self.app.open_scene(0)
                self.goto_page(page)
                i = page * 6 + j
                self.press_at(cx, cy)
                self.assertEqual(self.app.scene_index, i + 1)
                self.assertIs(self.app.scene, self.app.scenes[i + 1])
                self.assertEqual(self.menu.page, page)
                self.release()
        # click on empty background stays on the menu
        self.app.open_scene(0)
        self.goto_page(0)
        self.press_at(2, 2)
        self.assertEqual(self.app.scene_index, 0)
        self.press_at(232, 40)
        self.assertEqual(self.app.scene_index, 0)
        self.press_at(120, 91)  # gap between rows
        self.assertEqual(self.app.scene_index, 0)

    def test_keyboard_menu_navigation_and_confirm(self):
        menu = self.menu
        self.assertEqual(menu.sel, 0)
        self.key(px.KEY_RIGHT)
        self.assertEqual(menu.sel, 1)
        self.key(px.KEY_RIGHT)
        self.assertEqual(menu.sel, 2)
        # right from the right-most card flips to page 2
        self.key(px.KEY_RIGHT)
        self.assertEqual((menu.page, menu.sel), (1, 6))
        self.assertGreater(menu.slide_t, 0.0)
        self.menu_wait()
        self.key(px.KEY_DOWN)
        self.assertEqual(menu.sel, 9)
        self.key(px.KEY_RIGHT)
        self.assertEqual(menu.sel, 10)
        self.key(px.KEY_RIGHT)
        self.assertEqual(menu.sel, 11)
        self.key(px.KEY_UP)            # up wraps within the page
        self.assertEqual(menu.sel, 8)
        self.key(px.KEY_LEFT)
        self.assertEqual(menu.sel, 7)
        self.key(px.KEY_LEFT)
        self.assertEqual(menu.sel, 6)
        # left from the left-most card flips back to page 1 (right column)
        self.key(px.KEY_LEFT)
        self.assertEqual((menu.page, menu.sel), (0, 2))
        self.menu_wait()
        self.key(px.KEY_DOWN)
        self.assertEqual(menu.sel, 5)
        self.key(px.KEY_SPACE)
        self.assertEqual(self.app.scene_index, 6)

    def test_each_confirm_key_opens_selected_tile(self):
        for key in (px.KEY_SPACE, px.KEY_RETURN, px.KEY_Z, px.KEY_A,
                    px.GAMEPAD1_BUTTON_A, px.GAMEPAD1_BUTTON_START):
            self.app.open_scene(0)
            self.menu.sel = 2
            self.key(key)
            self.assertEqual(self.app.scene_index, 3, key)

    def test_gamepad_dpad_moves_selection(self):
        self.key(px.GAMEPAD1_BUTTON_DPAD_RIGHT)
        self.assertEqual(self.menu.sel, 1)
        self.key(px.GAMEPAD1_BUTTON_DPAD_DOWN)
        self.assertEqual(self.menu.sel, 4)
        self.key(px.GAMEPAD1_BUTTON_DPAD_LEFT)
        self.assertEqual(self.menu.sel, 3)
        self.key(px.GAMEPAD1_BUTTON_DPAD_UP)
        self.assertEqual(self.menu.sel, 0)

    def test_home_button_returns_to_menu_from_every_scene(self):
        for idx in range(1, len(self.app.scenes)):
            self.scene(idx)
            self.app.draw()
            self.set_ptr(m.HOME_X, m.HOME_Y, pressed=True, held=True)
            self.app.update()
            px._state["pressed"].discard(M)
            self.assertEqual(self.app.scene_index, 0, idx)
            self.release()
            px._state["log"].clear()

    def test_home_press_does_not_leak_into_activity(self):
        self.scene(1)
        kero = next(c for c in self.poke.creatures if c.kind == "kero")
        # put Kero right behind the home button to prove the press is consumed
        kero.x, kero.y = float(m.HOME_X), float(m.HOME_Y)
        kero.ax, kero.ay = kero.x, kero.y
        kero.tx, kero.ty = kero.x, kero.y
        self.press_at(m.HOME_X, m.HOME_Y)
        self.assertEqual(self.app.scene_index, 0)
        self.assertEqual(self.poke.total_pokes, 0)
        self.assertEqual(kero.pokes, 0)
        self.release()

    def test_escape_goes_home_then_quits_from_menu(self):
        self.scene(2)
        self.key(px.KEY_ESCAPE)
        self.assertEqual(self.app.scene_index, 0)
        self.assertFalse(px._state["quit"])
        # Escape is not treated as an "any key" poke
        self.assertEqual(self.balloon.step_note, 0)
        self.key(px.KEY_ESCAPE)
        self.assertTrue(px._state["quit"])

    def test_scene_state_persists_when_coming_back(self):
        self.scene(1)
        self.freeze(self.poke)
        self.press_at(120, 84)  # Kero
        self.release()
        kero = next(c for c in self.poke.creatures if c.kind == "kero")
        self.assertEqual(kero.pokes, 1)
        self.press_at(m.HOME_X, m.HOME_Y)
        self.release()
        self.assertEqual(self.app.scene_index, 0)
        self.press_at(*TILE_CENTERS[0])
        self.release()
        self.assertEqual(self.app.scene_index, 1)
        self.assertEqual(self.poke.total_pokes, 1)
        self.assertEqual(kero.pokes, 1)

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
                     m.SND_CLEAN, m.SND_SPARKLE, m.SND_TOK, m.BGM_LEAD, m.BGM_BASS):
            self.assertTrue(px.sounds[slot].text)
        for slot in m.VOICE.values():
            self.assertTrue(px.sounds[slot].text)
        self.assertEqual(len(px.musics[0].channels), 2)

    def test_random_tour_through_every_scene_without_crashing(self):
        app = self.app
        rng = random.Random(2026)
        app.rng.seed(99)
        for step in range(900):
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
# MENU PAGING (twelve picture cards on two pages)
# ===========================================================================


class MenuPagingTests(Base):
    def test_arrow_buttons_and_dots_flip_pages(self):
        menu = self.menu
        # right arrow -> page 2 (selection keeps its cell) and slides in
        self.press_at(*menu.ARROW_R)
        self.release()
        self.assertEqual((menu.page, menu.sel), (1, 6))
        self.assertEqual(menu.slide_dir, 1)
        self.assertGreater(menu.slide_t, 0.0)
        self.assertIn(("play", 3, m.SND_SPARKLE), px._state["log"])
        # while sliding, tile taps are ignored
        self.press_at(*TILE_CENTERS[0])
        self.assertEqual(self.app.scene_index, 0)
        self.release()
        self.menu_wait()
        # left arrow -> back to page 1
        self.press_at(*menu.ARROW_L)
        self.release()
        self.assertEqual((menu.page, menu.sel), (0, 0))
        self.assertEqual(menu.slide_dir, -1)
        self.menu_wait()
        # the dot for the other page flips there too
        self.press_at(menu.DOT_XS[1], menu.DOT_Y)
        self.release()
        self.assertEqual(menu.page, 1)
        self.menu_wait()
        # tapping the already-active dot does nothing
        self.press_at(menu.DOT_XS[1], menu.DOT_Y)
        self.release()
        self.assertEqual(menu.page, 1)
        self.assertEqual(menu.slide_t, 0.0)
        self.assertEqual(self.app.scene_index, 0)

    def test_page_two_tiles_and_keyboard_confirm(self):
        menu = self.menu
        self.press_at(*menu.ARROW_R)
        self.release()
        self.menu_wait()
        self.press_at(*TILE_CENTERS[0])  # PEEKABOO
        self.release()
        self.assertEqual(self.app.scene_index, 7)
        self.assertEqual(self.app.scene, self.app.scenes[7])
        self.key(px.KEY_ESCAPE)
        self.assertEqual(self.app.scene_index, 0)
        self.assertEqual((menu.page, menu.sel), (1, 6))  # page remembered
        self.key(px.KEY_RIGHT)
        self.key(px.KEY_RIGHT)
        self.key(px.KEY_DOWN)
        self.assertEqual(menu.sel, 11)                   # DRIVE
        self.key(px.KEY_RETURN)
        self.assertEqual(self.app.scene_index, 12)
        self.assertEqual(self.app.scene, self.app.scenes[12])

    def test_new_cards_have_big_hit_areas(self):
        menu = self.menu
        for j in range(6):
            self.app.open_scene(0)
            self.goto_page(1)
            x, y = menu._tile_xy(6 + j)
            self.press_at(x - 1, y - 1)   # just outside the top-left corner
            self.release()
            self.assertEqual(self.app.scene_index, 7 + j)
            self.app.open_scene(0)
            self.goto_page(1)
            self.press_at(x + menu.TILE_W + 1, y + menu.TILE_H + 1)
            self.release()
            self.assertEqual(self.app.scene_index, 7 + j)

    def test_draw_smoke_on_both_pages_and_mid_slide(self):
        menu = self.menu
        self.app.draw()
        self.press_at(*menu.ARROW_R)
        self.release()
        self.assertGreater(menu.slide_t, 0.0)
        for _ in range(2):
            self.app.draw()
            menu.update(DT, m.Inp())
        self.assertGreater(menu.slide_t, 0.0)
        self.app.draw()
        self.menu_wait()
        for _ in range(10):
            self.app.draw()
            self.app.time += DT
            self.app.frame += 1
        # thumbnails animate through a full cycle of the day
        for i in range(40):
            self.app.time += 0.05
            self.app.frame += 1
            self.app.draw()
        self.app.open_scene(0)
        self.goto_page(0)
        self.app.draw()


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

if __name__ == "__main__":
    unittest.main(verbosity=2)
