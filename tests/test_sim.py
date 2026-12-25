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
    (45, 67), (120, 67), (195, 67),
    (45, 135), (120, 135), (195, 135),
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
        self.assertEqual(len(app.scenes), 7)
        self.assertEqual(self.menu.sel, 0)
        app.draw()
        for _ in range(20):
            app.update()
            app.draw()

    def test_click_every_tile_opens_its_scene(self):
        for i, (cx, cy) in enumerate(TILE_CENTERS):
            self.app.open_scene(0)
            self.press_at(cx, cy)
            self.assertEqual(self.app.scene_index, i + 1)
            self.assertIs(self.app.scene, self.app.scenes[i + 1])
            self.release()
        # click on empty background stays on the menu
        self.app.open_scene(0)
        self.press_at(2, 2)
        self.assertEqual(self.app.scene_index, 0)
        self.press_at(235, 40)
        self.assertEqual(self.app.scene_index, 0)

    def test_keyboard_menu_navigation_and_confirm(self):
        app = self.app
        # right from POKE -> BALLOONS, etc.
        self.assertEqual(self.menu.sel, 0)
        self.key(px.KEY_RIGHT)
        self.assertEqual(self.menu.sel, 1)
        self.key(px.KEY_RIGHT)
        self.assertEqual(self.menu.sel, 2)
        self.key(px.KEY_RIGHT)
        self.assertEqual(self.menu.sel, 0)
        self.key(px.KEY_DOWN)
        self.assertEqual(self.menu.sel, 3)
        self.key(px.KEY_LEFT)
        self.assertEqual(self.menu.sel, 5)
        self.key(px.KEY_UP)
        self.assertEqual(self.menu.sel, 2)
        self.key(px.KEY_DOWN)
        self.assertEqual(self.menu.sel, 5)
        self.key(px.KEY_SPACE)
        self.assertEqual(app.scene_index, 6)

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
        for idx in range(1, 7):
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


if __name__ == "__main__":
    unittest.main(verbosity=2)
