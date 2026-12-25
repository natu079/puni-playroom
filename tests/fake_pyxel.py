"""A tiny stand-in for the `pyxel` module so PUNI PLAYROOM can be tested headless."""

import sys
import types


class _NoOp:
    def __init__(self, *a, **k):
        pass

    def __call__(self, *a, **k):
        return None


class FakeImage:
    def __init__(self):
        self.pixels = {}
        self.ops = []
        self.name = ""

    def _rec(self, op):
        if len(self.ops) < 5000:
            self.ops.append(op)

    def cls(self, col=0):
        self.pixels.clear()
        self.ops.clear()

    def pset(self, x, y, col):
        self.pixels[(x, y)] = col
        self._rec(("pset", x, y, col))

    def __getattr__(self, name):
        if name.startswith("__"):
            raise AttributeError(name)

        def rec(*a, **k):
            self._rec((name,) + a)
            return None

        return rec


class FakeSound:
    def __init__(self):
        self.text = ""

    def mml(self, text):
        self.text = text

    def total_sec(self):
        return 0.2


class FakeMusic:
    def set(self, *channels):
        self.channels = channels


def install():
    mod = types.ModuleType("pyxel")
    mod._next_key = 1000

    def key(name):
        mod._next_key += 1
        setattr(mod, name, mod._next_key)

    for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
        key("KEY_" + ch)
    for ch in "0123456789":
        key("KEY_" + ch)
    for name in (
        "KEY_SPACE", "KEY_RETURN", "KEY_ESCAPE", "KEY_NONE", "KEY_UP", "KEY_DOWN",
        "KEY_LEFT", "KEY_RIGHT",
        "MOUSE_BUTTON_LEFT", "MOUSE_BUTTON_RIGHT", "MOUSE_BUTTON_MIDDLE",
        "MOUSE_POS_X", "MOUSE_POS_Y", "MOUSE_WHEEL_X", "MOUSE_WHEEL_Y",
        "GAMEPAD1_BUTTON_A", "GAMEPAD1_BUTTON_B", "GAMEPAD1_BUTTON_X",
        "GAMEPAD1_BUTTON_Y", "GAMEPAD1_BUTTON_BACK", "GAMEPAD1_BUTTON_START",
        "GAMEPAD1_BUTTON_DPAD_UP", "GAMEPAD1_BUTTON_DPAD_DOWN",
        "GAMEPAD1_BUTTON_DPAD_LEFT", "GAMEPAD1_BUTTON_DPAD_RIGHT",
    ):
        key(name)

    mod.images = [FakeImage() for _ in range(3)]
    for i, img in enumerate(mod.images):
        img.name = "bank%d" % i
    mod.sounds = [FakeSound() for _ in range(64)]
    mod.musics = [FakeMusic() for _ in range(8)]

    state = {"held": set(), "pressed": set(), "log": [], "mx": 0.0, "my": 0.0,
             "quit": False}
    mod.btn = lambda k: k in state["held"]
    mod.btnp = lambda k: k in state["pressed"]
    mod.btnv = lambda k: (
        state["mx"] if k == mod.MOUSE_POS_X
        else (state["my"] if k == mod.MOUSE_POS_Y else 0)
    )
    mod.play = lambda ch, snd, *a, **k: state["log"].append(("play", ch, snd))
    mod.stop = lambda *a, **k: state["log"].append(("stop",) + a)
    mod.playm = lambda *a, **k: state["log"].append(("playm",) + a)
    mod.quit = lambda: state.__setitem__("quit", True)
    mod._state = state

    def _getattr(name):
        if name.startswith("__"):
            raise AttributeError(name)
        return _NoOp()

    mod.__getattr__ = _getattr
    sys.modules["pyxel"] = mod
    return mod
