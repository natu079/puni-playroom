"""PUNI PLAYROOM - a gentle mini-game collection for little kids, made with Pyxel.

Six no-fail activities starring the PUNI PUNI friends:
  * POKE   - squish the six friends, collect flowers, bows and crowns
  * BALLOON- pop floating balloons
  * DRAW   - scribble rainbow crayon lines and magic stamps
  * BUBBLE - wipe the mud off a big bunny with soap bubbles
  * BLOCKS - stack a wobbling tower of blocks and watch it tumble
  * MUSIC  - bang five friendly taiko drums

Every activity works with a finger / mouse, and also with any key or pad
button, so a 2-year-old cannot really get it wrong. Nothing to read, no
timers, no losing, and a big house button (or Esc) always goes back to the
picture menu.
"""

import math
import random

import pyxel

# ---------------------------------------------------------------------------
# Tunables
# ---------------------------------------------------------------------------
WIDTH, HEIGHT = 240, 180
FPS = 30
DT = 1.0 / FPS

PHRASE_LEN = 8
IDLE_HINT_DELAY = 5.0
POKE_RADIUS_BONUS = 8.0
SQUISH_K = 170.0
SQUISH_DAMP = 10.0
HOP_G = 380.0

HOME_X, HOME_Y, HOME_R = 20, 20, 12
HOME_HIT = 16.0
CLEAR_X, CLEAR_Y = WIDTH - 20, 20

# Colours (Pyxel default palette)
BLACK, NAVY, PURPLE, TEAL, MAROON, BLUE = 0, 1, 2, 3, 4, 5
LGRAY, WHITE, CRIMSON, BROWN, YELLOW, MINT = 6, 7, 8, 9, 10, 11
SLATE, GRAY, PINK, CREAM = 12, 13, 14, 15

# ---------------------------------------------------------------------------
# Sound slots (ch0-1: BGM, ch2: melody notes, ch3: voices & percussion)
# ---------------------------------------------------------------------------
SND_NOTE_BASE = 0          # 0..7: C D E G A C' D' E'
SND_VOICE_BASE = 8         # 8..13: the six friends' voices
SND_POP = 14
SND_LEVEL = 15
SND_FANFARE = 16
SND_BALLOON = 17
SND_CLEAN = 18
SND_SPARKLE = 19
SND_DRUM_BASE = 20         # 20..24: five drums
SND_TOK = 25
BGM_LEAD, BGM_BASS = 30, 31

SPECIES = ("puni", "kero", "piyo", "usa", "kuma", "pen")
ANCHORS = (
    ("puni", 46, 92, 16),
    ("kero", 120, 84, 16),
    ("piyo", 194, 92, 15),
    ("usa", 70, 136, 15),
    ("kuma", 126, 140, 17),
    ("pen", 190, 136, 16),
)
ACCENTS = {
    "puni": PINK, "kero": MINT, "piyo": YELLOW,
    "usa": WHITE, "kuma": BROWN, "pen": SLATE,
}
VOICE = {
    "puni": SND_VOICE_BASE + 0,
    "kero": SND_VOICE_BASE + 1,
    "piyo": SND_VOICE_BASE + 2,
    "usa": SND_VOICE_BASE + 3,
    "kuma": SND_VOICE_BASE + 4,
    "pen": SND_VOICE_BASE + 5,
}

# The pointing hand sprite (hex digits are palette indexes, '.' is transparent)
HAND_SPRITE = (
    "....999......",
    "...9fff9.....",
    "...9fff9.....",
    "...9fff9.....",
    "...9fff9.....",
    "...9fff99....",
    ".99fffffff9..",
    "9fffffffff9..",
    "9fffffffff9..",
    ".9ffffffff9..",
    ".9ffffffff9..",
    "..9fffffff9..",
    "..9ffffff9...",
    "...999999....",
    "....8888.....",
)

SPR = {}  # name -> (u, v, w, h), filled at startup


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------


def clamp(v, lo, hi):
    return lo if v < lo else hi if v > hi else v


def lerp(a, b, t):
    return a + (b - a) * t


def sparkle(cx, cy, col, r=2):
    cx, cy = int(round(cx)), int(round(cy))
    pyxel.pset(cx, cy, col)
    for d in range(1, r + 1):
        pyxel.pset(cx - d, cy, col)
        pyxel.pset(cx + d, cy, col)
        pyxel.pset(cx, cy - d, col)
        pyxel.pset(cx, cy + d, col)


def draw_heart(x, y, col, hi_col=None):
    x, y = int(round(x)), int(round(y))
    pyxel.pset(x + 1, y, col)
    pyxel.pset(x + 3, y, col)
    pyxel.rect(x, y + 1, 5, 2, col)
    pyxel.rect(x + 1, y + 3, 3, 1, col)
    pyxel.pset(x + 2, y + 4, col)
    if hi_col is not None:
        pyxel.pset(x + 1, y + 1, hi_col)


def draw_note(cx, cy, col):
    cx, cy = int(round(cx)), int(round(cy))
    pyxel.rect(cx, cy - 5, 1, 5, col)
    pyxel.rect(cx - 2, cy - 1, 3, 2, col)
    pyxel.rect(cx - 3, cy, 2, 1, col)
    pyxel.pset(cx + 1, cy - 6, col)
    pyxel.pset(cx + 2, cy - 5, col)


# ---------------------------------------------------------------------------
# Floating sparkles, confetti, notes and hearts
# ---------------------------------------------------------------------------


class Particle:
    __slots__ = ("kind", "x", "y", "vx", "vy", "life", "max_life", "color",
                 "size", "r0", "r1", "phase", "sway")

    def __init__(self, kind, x, y, vx=0.0, vy=0.0, life=1.0, color=WHITE,
                 size=2, r0=0.0, r1=0.0, phase=0.0, sway=0.0):
        self.kind = kind
        self.x, self.y = float(x), float(y)
        self.vx, self.vy = vx, vy
        self.life = self.max_life = life
        self.color = color
        self.size = size
        self.r0, self.r1 = r0, r1
        self.phase = phase
        self.sway = sway

    def update(self, dt, t):
        self.life -= dt
        if self.kind == "ring":
            return
        if self.kind == "confetti":
            self.x += (self.vx + math.sin(t * 5.0 + self.phase) * self.sway) * dt
            self.y += self.vy * dt
            self.vy += 10.0 * dt
        elif self.kind == "star":
            self.x += self.vx * dt
            self.y += self.vy * dt
            self.vy += 26.0 * dt
            self.vx *= max(0.0, 1.0 - 1.6 * dt)
        elif self.kind == "note":
            self.x += math.sin(t * 2.6 + self.phase) * self.sway * dt
            self.y += self.vy * dt
        elif self.kind == "heart":
            self.x += math.sin(t * 3.0 + self.phase) * 9.0 * dt
            self.y += self.vy * dt
        elif self.kind == "bubble":
            self.x += math.sin(t * 3.0 + self.phase) * self.sway * dt
            self.y += self.vy * dt

    def draw(self):
        x, y = int(round(self.x)), int(round(self.y))
        ratio = self.life / self.max_life
        if self.kind == "ring":
            p = 1.0 - ratio
            rad = int(round(lerp(self.r0, self.r1, 1.0 - (1.0 - p) ** 2)))
            if rad > 0:
                pyxel.circb(x, y, rad, self.color)
                pyxel.circb(x, y, rad - 1, self.color)
        elif self.kind == "star":
            if ratio < 0.3 and (self.life * 30.0) % 2.0 < 1.0:
                return
            col = self.color if ratio > 0.4 else WHITE
            sparkle(x, y, col, self.size)
            pyxel.pset(x, y, WHITE)
        elif self.kind == "confetti":
            if int(self.life * 14.0 + self.phase) % 2 == 0:
                pyxel.rect(x, y, 3, 2, self.color)
            else:
                pyxel.rect(x, y, 2, 3, self.color)
        elif self.kind == "note":
            if ratio < 0.25 and int(self.life * 20.0) % 2 == 0:
                return
            draw_note(x, y, self.color)
        elif self.kind == "heart":
            if ratio < 0.25 and int(self.life * 16.0) % 2 == 0:
                return
            draw_heart(x - 2, y - 2, self.color, WHITE)
        elif self.kind == "bubble":
            if ratio < 0.22 and int(self.life * 18.0) % 2 == 0:
                return
            pyxel.circb(x, y, self.size, self.color)
            pyxel.pset(x - self.size, y - self.size + 1, WHITE)
            pyxel.pset(x - self.size + 1, y - self.size, WHITE)


# ---------------------------------------------------------------------------
# One of the six squishy friends
# ---------------------------------------------------------------------------


class Creature:
    def __init__(self, app, kind, ax, ay, radius, phase):
        self.app = app
        self.kind = kind
        self.r = float(radius)
        self.ax, self.ay = float(ax), float(ay)
        self.x, self.y = self.ax, self.ay
        self.tx, self.ty = self.x, self.y
        self.move_t = app.rng.uniform(0.4, 2.5)
        self.phase = phase
        self.sq = 0.0
        self.sq_v = 0.0
        self.z = 0.0
        self.vz = 0.0
        self.happy = 0.0
        self.blink_t = app.rng.uniform(1.0, 4.0)
        self.blink = 0.0
        self.pokes = 0
        self.level = 0
        self.note_t = app.rng.uniform(1.8, 5.0)
        self.bob = 0.0
        self.accent = ACCENTS[kind]

    # ---- update ---------------------------------------------------------
    def update(self, dt):
        rng = self.app.rng
        self.move_t -= dt
        if self.move_t <= 0.0:
            self.move_t = rng.uniform(2.4, 5.0)
            if rng.random() < 0.7:
                self.tx = self.ax + rng.uniform(-13.0, 13.0)
                self.ty = self.ay + rng.uniform(-7.0, 7.0)
            else:
                self.tx, self.ty = self.ax, self.ay
        dx, dy = self.tx - self.x, self.ty - self.y
        dist = math.hypot(dx, dy)
        if dist > 1.0:
            step = min(dist, 16.0 * dt)
            self.x += dx / dist * step
            self.y += dy / dist * step

        # jelly spring
        self.sq_v += (-SQUISH_K * self.sq - SQUISH_DAMP * self.sq_v) * dt
        self.sq += self.sq_v * dt
        self.sq = clamp(self.sq, -0.6, 1.3)

        # happy hop
        if self.z > 0.0 or self.vz > 0.0:
            self.z += self.vz * dt
            self.vz -= HOP_G * dt
            if self.z <= 0.0:
                self.z = 0.0
                self.vz = 0.0

        if self.happy > 0.0:
            self.happy -= dt
        if self.blink > 0.0:
            self.blink -= dt
        self.blink_t -= dt
        if self.blink_t <= 0.0:
            self.blink_t = rng.uniform(1.8, 4.5)
            self.blink = 0.12

        self.note_t -= dt
        if self.note_t <= 0.0:
            self.note_t = rng.uniform(2.8, 6.5)
            if self.app.total_pokes > 0:
                self.app.emit_note(self.x + rng.uniform(-6.0, 6.0),
                                   self.y - self.r - 9.0, self.accent)

        self.bob = math.sin(self.app.time * 2.2 + self.phase) * 1.4

    def center_y(self):
        return self.y - self.z + self.bob

    def hit(self, px, py):
        cy = self.center_y()
        return (px - self.x) ** 2 + (py - cy) ** 2 <= (self.r + POKE_RADIUS_BONUS) ** 2

    # ---- poke -----------------------------------------------------------
    def poke(self):
        self.pokes += 1
        self.sq = min(1.25, self.sq + 0.85)
        self.sq_v = 0.0
        self.happy = 0.95
        if self.z <= 0.6:
            self.vz = 62.0
        leveled = False
        if self.pokes % 3 == 0 and self.level < 3:
            self.level += 1
            leveled = True
            self.vz = 108.0
            self.happy = 1.5
        return leveled

    # ---- drawing helpers --------------------------------------------------
    def _eyes(self, cx, ey, dx, r=2):
        happy = self.happy > 0.0
        blink = (self.blink > 0.0) and not happy
        for sx in (-1, 1):
            ex = cx + sx * dx
            if happy:
                pyxel.line(ex - 3, ey + 1, ex, ey - 2, NAVY)
                pyxel.line(ex, ey - 2, ex + 3, ey + 1, NAVY)
            elif blink:
                pyxel.line(ex - 2, ey, ex + 2, ey, NAVY)
            else:
                pyxel.circ(ex, ey, r, NAVY)
                pyxel.pset(ex - 1, ey - 1, WHITE)

    def _mouth_open(self, cx, my, w=10, h=7):
        pyxel.elli(cx - w // 2, my, w, h, NAVY)
        pyxel.elli(cx - w // 4, my + h // 2, max(2, w // 2), max(2, h // 2), PINK)

    def _outline_body(self, cx, cy, rx, ry, outline, fill):
        pyxel.elli(cx - rx - 2, cy - ry - 2, rx * 2 + 4, ry * 2 + 4, outline)
        pyxel.elli(cx - rx, cy - ry, rx * 2, ry * 2, fill)

    def _accessories(self, cx, cy, rx, ry):
        if self.kind == "kero":
            # keep the frog's big eyes clear: clip the flower and bow to its cheeks
            fx, fy = cx - int(rx * 0.98), cy - int(ry * 0.52)
            bx, by = cx + int(rx * 0.98), cy - int(ry * 0.52)
        else:
            fx, fy = cx - int(rx * 0.64), cy - int(ry * 0.72)
            bx, by = cx + int(rx * 0.64), cy - int(ry * 0.72)
        if self.level >= 1:
            for ox, oy in ((0, -3), (3, -1), (2, 2), (-2, 2), (-3, -1)):
                pyxel.circ(fx + ox, fy + oy, 2, WHITE)
            pyxel.circ(fx, fy, 2, YELLOW)
        if self.level >= 2:
            pyxel.tri(bx - 1, by, bx - 7, by - 4, bx - 7, by + 4, CRIMSON)
            pyxel.tri(bx + 1, by, bx + 7, by - 4, bx + 7, by + 4, CRIMSON)
            pyxel.circ(bx, by, 2, YELLOW)
        if self.level >= 3:
            if self.kind == "kero":
                top = cy - int(ry * 0.84) - max(5, int(rx * 0.4)) - 5
            else:
                top = cy - ry - 3
            pyxel.rect(cx - 8, top - 1, 16, 5, BROWN)
            pyxel.rect(cx - 7, top, 14, 3, YELLOW)
            for ox in (-7, 0, 7):
                tip = top - 5 if ox == 0 else top - 4
                pyxel.tri(cx + ox - 3, top, cx + ox + 3, top, cx + ox, tip, YELLOW)
                pyxel.pset(cx + ox, tip, WHITE)
            pyxel.pset(cx, top + 1, CRIMSON)

    # ---- species drawing ---------------------------------------------------
    def draw(self, shadow_col):
        cx = int(round(self.x))
        cy = int(round(self.center_y()))
        s = clamp(self.sq, -0.6, 1.2)
        rx = max(7, int(round(self.r * (1.0 + 0.30 * s))))
        ry = max(7, int(round(self.r * (1.0 - 0.26 * s))))
        happy = self.happy > 0.0
        blink = (self.blink > 0.0) and not happy

        # ground shadow stays below while the friend hops
        base_y = int(round(self.y + self.r)) - 2
        sh_w = max(10, rx * 2 - int(self.z * 0.7))
        pyxel.elli(cx - sh_w // 2, base_y, sh_w, 5, shadow_col)

        kind = self.kind
        if kind == "puni":
            self._draw_puni(cx, cy, rx, ry, happy, blink)
        elif kind == "kero":
            self._draw_kero(cx, cy, rx, ry, happy, blink)
        elif kind == "piyo":
            self._draw_piyo(cx, cy, rx, ry, happy, blink)
        elif kind == "usa":
            self._draw_usa(cx, cy, rx, ry, happy, blink)
        elif kind == "kuma":
            self._draw_kuma(cx, cy, rx, ry, happy, blink)
        else:
            self._draw_pen(cx, cy, rx, ry, happy, blink)
        self._accessories(cx, cy, rx, ry)

    def _draw_puni(self, cx, cy, rx, ry, happy, blink):
        self._outline_body(cx, cy, rx, ry, CRIMSON, PINK)
        # creamy tummy
        pyxel.elli(cx - int(rx * 0.5), cy + int(ry * 0.12), int(rx * 1.0), int(ry * 0.62), CREAM)
        # curly tuft
        pyxel.line(cx, cy - ry + 1, cx - 3, cy - ry - 5, CRIMSON)
        pyxel.line(cx - 3, cy - ry - 5, cx - 6, cy - ry - 3, CRIMSON)
        pyxel.circ(cx - 7, cy - ry - 2, 2, CRIMSON)
        pyxel.pset(cx - 7, cy - ry - 2, PINK)
        # blush
        pyxel.circ(cx - int(rx * 0.6), cy + int(ry * 0.18), 2, CRIMSON)
        pyxel.circ(cx + int(rx * 0.6), cy + int(ry * 0.18), 2, CRIMSON)
        # face
        self._eyes(cx, cy - int(ry * 0.06), int(rx * 0.4), r=2)
        if happy:
            self._mouth_open(cx, cy + int(ry * 0.12), 12, 9)
        else:
            my = cy + int(ry * 0.18)
            pyxel.line(cx - 4, my, cx - 2, my + 2, NAVY)
            pyxel.line(cx - 2, my + 2, cx, my, NAVY)
            pyxel.line(cx, my, cx + 2, my + 2, NAVY)
            pyxel.line(cx + 2, my + 2, cx + 4, my, NAVY)

    def _draw_kero(self, cx, cy, rx, ry, happy, blink):
        outline, fill = TEAL, MINT
        self._outline_body(cx, cy, rx, ry, outline, fill)
        # belly
        pyxel.elli(cx - int(rx * 0.55), cy + int(ry * 0.04), int(rx * 1.1), int(ry * 0.78), CREAM)
        # blush
        pyxel.circ(cx - int(rx * 0.68), cy + int(ry * 0.22), 2, PINK)
        pyxel.circ(cx + int(rx * 0.68), cy + int(ry * 0.22), 2, PINK)
        # big frog eyes popping out of the top of the head
        bump_r = max(5, int(rx * 0.4))
        for sx in (-1, 1):
            bx = cx + sx * int(rx * 0.48)
            by = cy - int(ry * 0.84)
            pyxel.circ(bx, by, bump_r + 2, outline)
            pyxel.circ(bx, by, bump_r, fill)
            if happy:
                pyxel.line(bx - 3, by + 2, bx, by - 1, NAVY)
                pyxel.line(bx, by - 1, bx + 3, by + 2, NAVY)
            elif blink:
                pyxel.line(bx - 3, by + 1, bx + 3, by + 1, NAVY)
            else:
                pyxel.circ(bx, by, max(2, bump_r - 2), WHITE)
                pyxel.circ(bx - sx, by + 1, max(2, bump_r - 4), NAVY)
                pyxel.pset(bx - sx - 1, by - 1, WHITE)
        # mouth
        if happy:
            self._mouth_open(cx, cy + int(ry * 0.1), 14, 8)
        else:
            my = cy + int(ry * 0.12)
            x0 = int(rx * 0.52)
            pyxel.line(cx - x0, my, cx - x0 // 2, my + 3, NAVY)
            pyxel.line(cx - x0 // 2, my + 3, cx, my + 4, NAVY)
            pyxel.line(cx, my + 4, cx + x0 // 2, my + 3, NAVY)
            pyxel.line(cx + x0 // 2, my + 3, cx + x0, my, NAVY)

    def _draw_piyo(self, cx, cy, rx, ry, happy, blink):
        outline, fill = BROWN, YELLOW
        # feet peek out under the body
        for sx in (-1, 1):
            fx = cx + sx * int(rx * 0.38)
            pyxel.line(fx, cy + ry - 1, fx - 1, cy + ry + 4, BROWN)
            pyxel.line(fx - 2, cy + ry + 4, fx + 2, cy + ry + 4, BROWN)
        self._outline_body(cx, cy, rx, ry, outline, fill)
        # head tuft
        top = cy - ry
        pyxel.line(cx - 3, top + 2, cx - 5, top - 5, outline)
        pyxel.line(cx, top + 2, cx, top - 6, outline)
        pyxel.line(cx + 3, top + 2, cx + 5, top - 5, outline)
        # wing hint
        pyxel.line(cx - int(rx * 0.8), cy + 2, cx - int(rx * 0.55), cy + 6, outline)
        pyxel.line(cx + int(rx * 0.8), cy + 2, cx + int(rx * 0.55), cy + 6, outline)
        # blush
        pyxel.circ(cx - int(rx * 0.62), cy + int(ry * 0.16), 2, PINK)
        pyxel.circ(cx + int(rx * 0.62), cy + int(ry * 0.16), 2, PINK)
        self._eyes(cx, cy - int(ry * 0.12), int(rx * 0.4), r=2)
        # beak
        by = cy + int(ry * 0.12)
        if happy:
            pyxel.tri(cx - 5, by - 3, cx + 5, by - 3, cx, by, BROWN)
            pyxel.tri(cx - 4, by + 2, cx + 4, by + 2, cx, by + 8, BROWN)
            pyxel.tri(cx - 2, by + 3, cx + 2, by + 3, cx, by + 6, YELLOW)
        else:
            pyxel.tri(cx - 5, by, cx, by - 3, cx + 5, by, BROWN)
            pyxel.tri(cx - 5, by, cx, by + 4, cx + 5, by, BROWN)
            pyxel.pset(cx, by, YELLOW)

    def _draw_usa(self, cx, cy, rx, ry, happy, blink):
        outline, fill = SLATE, WHITE
        # long ears behind the body
        for sx in (-1, 1):
            ex = cx + sx * int(rx * 0.4)
            ew = max(7, int(rx * 0.42))
            eh = max(10, int(ry * 1.25))
            etop = cy - int(ry * 1.72)
            pyxel.elli(ex - ew // 2 - 2, etop - 2, ew + 4, eh + 4, outline)
            pyxel.elli(ex - ew // 2, etop, ew, eh, fill)
            pyxel.elli(ex - ew // 5, etop + 3, max(2, ew // 2 - 1), max(4, eh - 8), PINK)
        self._outline_body(cx, cy, rx, ry, outline, fill)
        # blush
        pyxel.circ(cx - int(rx * 0.62), cy + int(ry * 0.2), 2, PINK)
        pyxel.circ(cx + int(rx * 0.62), cy + int(ry * 0.2), 2, PINK)
        self._eyes(cx, cy - int(ry * 0.08), int(rx * 0.38), r=2)
        # nose + mouth
        ny = cy + int(ry * 0.12)
        pyxel.circ(cx, ny, 2, PINK)
        if happy:
            self._mouth_open(cx, ny + 2, 10, 7)
        else:
            pyxel.line(cx, ny + 2, cx, ny + 4, outline)
            pyxel.line(cx, ny + 4, cx - 3, ny + 6, outline)
            pyxel.line(cx, ny + 4, cx + 3, ny + 6, outline)

    def _draw_kuma(self, cx, cy, rx, ry, happy, blink):
        outline, fill = MAROON, BROWN
        # round ears
        er = max(4, int(rx * 0.32))
        for sx in (-1, 1):
            ex = cx + sx * int(rx * 0.7)
            ey = cy - int(ry * 0.72)
            pyxel.circ(ex, ey, er + 2, outline)
            pyxel.circ(ex, ey, er, fill)
            pyxel.circ(ex, ey, max(2, er - 3), CREAM)
        self._outline_body(cx, cy, rx, ry, outline, fill)
        # tummy
        pyxel.elli(cx - int(rx * 0.45), cy + int(ry * 0.42), int(rx * 0.9), int(ry * 0.44), CREAM)
        # muzzle
        my = cy + int(ry * 0.1)
        pyxel.elli(cx - int(rx * 0.45), my, int(rx * 0.9), int(ry * 0.62), CREAM)
        # nose
        pyxel.elli(cx - 3, my + 2, 7, 4, NAVY)
        if happy:
            self._mouth_open(cx, my + int(ry * 0.32), 10, 7)
        else:
            pyxel.line(cx, my + 6, cx, my + 8, NAVY)
            pyxel.line(cx, my + 8, cx - 3, my + 10, NAVY)
            pyxel.line(cx, my + 8, cx + 3, my + 10, NAVY)
        # eyes
        self._eyes(cx, cy - int(ry * 0.24), int(rx * 0.36), r=2)
        # blush
        pyxel.circ(cx - int(rx * 0.7), cy + int(ry * 0.16), 2, PINK)
        pyxel.circ(cx + int(rx * 0.7), cy + int(ry * 0.16), 2, PINK)

    def _draw_pen(self, cx, cy, rx, ry, happy, blink):
        outline, fill = NAVY, SLATE
        # feet
        for sx in (-1, 1):
            fx = cx + sx * int(rx * 0.42)
            pyxel.elli(fx - 5, cy + ry - 2, 10, 5, BROWN)
            pyxel.elli(fx - 4, cy + ry - 2, 8, 4, YELLOW)
        # flippers / wings
        for sx in (-1, 1):
            wx = cx + sx * int(rx * 0.92)
            pyxel.elli(wx - 4, cy - int(ry * 0.3), 8, int(ry * 0.95), NAVY)
            pyxel.elli(wx - 3, cy - int(ry * 0.3), 6, int(ry * 0.9), SLATE)
        self._outline_body(cx, cy, rx, ry, outline, fill)
        # white belly
        pyxel.elli(cx - int(rx * 0.6), cy - int(ry * 0.02), int(rx * 1.2), int(ry * 0.96), WHITE)
        # eyes
        self._eyes(cx, cy - int(ry * 0.3), int(rx * 0.34), r=2)
        # beak
        by = cy + int(ry * 0.02)
        if happy:
            pyxel.tri(cx - 5, by - 3, cx + 5, by - 3, cx, by, BROWN)
            pyxel.tri(cx - 5, by - 2, cx + 5, by - 2, cx, by - 1, YELLOW)
            pyxel.tri(cx - 4, by + 3, cx + 4, by + 3, cx, by + 9, BROWN)
            pyxel.tri(cx - 3, by + 3, cx + 3, by + 3, cx, by + 7, YELLOW)
        else:
            pyxel.tri(cx - 5, by, cx + 5, by, cx, by + 5, BROWN)
            pyxel.tri(cx - 4, by, cx + 4, by, cx, by + 4, YELLOW)
        # blush
        pyxel.circ(cx - int(rx * 0.56), cy + int(ry * 0.1), 2, PINK)
        pyxel.circ(cx + int(rx * 0.56), cy + int(ry * 0.1), 2, PINK)


# ---------------------------------------------------------------------------
# Activity base: shared particles, bubbles, sound and drawing helpers
# ---------------------------------------------------------------------------


class Activity:
    def __init__(self, app):
        self.app = app
        self.rng = app.rng
        self.particles = []
        self.total_pokes = 0
        self.setup()

    def setup(self):
        pass

    def enter(self):
        pass

    def update(self, dt, inp):
        pass

    def draw(self):
        pass

    @property
    def time(self):
        return self.app.time

    @property
    def frame(self):
        return self.app.frame

    # ---- sound -----------------------------------------------------------
    def play(self, ch, idx):
        self.app._play(ch, idx)

    def queue(self, delay, ch, idx):
        self.app.queue_sfx(delay, ch, idx)

    # ---- particles -------------------------------------------------------
    def _emit(self, kind, x, y, **kw):
        if len(self.particles) < 360:
            self.particles.append(Particle(kind, x, y, **kw))

    def _ring(self, x, y, r0, r1, color, life):
        self._emit("ring", x, y, life=life, color=color, r0=r0, r1=r1)

    def _burst_stars(self, x, y, n=5, speed=42.0, colors=(YELLOW, WHITE, PINK, MINT)):
        for _ in range(n):
            ang = self.rng.uniform(-math.pi, 0.0)
            sp = self.rng.uniform(0.4, 1.0) * speed
            self._emit("star", x + self.rng.uniform(-5, 5), y + self.rng.uniform(-4, 4),
                       vx=math.cos(ang) * sp, vy=math.sin(ang) * sp,
                       life=self.rng.uniform(0.45, 0.8),
                       color=self.rng.choice(colors),
                       size=self.rng.choice((1, 2, 2)))

    def _burst_all(self, x, y, n=8, speed=48.0, colors=(YELLOW, WHITE, PINK, MINT)):
        for _ in range(n):
            ang = self.rng.uniform(0.0, math.tau)
            sp = self.rng.uniform(0.35, 1.0) * speed
            self._emit("star", x + self.rng.uniform(-4, 4), y + self.rng.uniform(-4, 4),
                       vx=math.cos(ang) * sp, vy=math.sin(ang) * sp,
                       life=self.rng.uniform(0.4, 0.75),
                       color=self.rng.choice(colors),
                       size=self.rng.choice((1, 2, 2)))

    def _hearts(self, x, y, n=1):
        for _ in range(n):
            self._emit("heart", x + self.rng.uniform(-8, 8), y,
                       vy=self.rng.uniform(-22, -13), life=self.rng.uniform(0.8, 1.2),
                       color=self.rng.choice((CRIMSON, PINK, WHITE)),
                       phase=self.rng.uniform(0, math.tau))

    def _bubbles(self, x, y, n=3, colors=(WHITE, WHITE, LGRAY, PINK)):
        for _ in range(n):
            self._emit("bubble", x + self.rng.uniform(-10, 10), y + self.rng.uniform(-8, 8),
                       vy=self.rng.uniform(-26, -10), life=self.rng.uniform(0.5, 1.1),
                       color=self.rng.choice(colors), size=self.rng.choice((2, 3, 4)),
                       phase=self.rng.uniform(0, math.tau), sway=self.rng.uniform(6, 16))

    def _confetti(self, n=26, colors=(YELLOW, PINK, MINT, SLATE, WHITE, CRIMSON)):
        for _ in range(n):
            self._emit("confetti", self.rng.uniform(6, WIDTH - 6),
                       self.rng.uniform(-34, -4),
                       vx=self.rng.uniform(-6, 6), vy=self.rng.uniform(28, 54),
                       life=self.rng.uniform(1.4, 2.2), color=self.rng.choice(colors),
                       phase=self.rng.uniform(0, math.tau), sway=self.rng.uniform(10, 24))

    def emit_note(self, x, y, color):
        self._emit("note", x, y, vy=-11.0, life=1.7, color=color,
                   phase=self.rng.uniform(0, math.tau), sway=16.0)

    def _sparkle_trail(self, px, py, colors=(YELLOW, WHITE, PINK, MINT, SLATE)):
        self._emit("star", px + self.rng.uniform(-3, 3), py + self.rng.uniform(-3, 3),
                   vx=self.rng.uniform(-9, 9), vy=self.rng.uniform(-22, -4),
                   life=self.rng.uniform(0.3, 0.5), color=self.rng.choice(colors),
                   size=self.rng.choice((1, 1, 2)))

    def _update_particles(self, dt):
        if not self.particles:
            return
        alive = []
        for p in self.particles:
            p.update(dt, self.app.time)
            if p.life > 0.0:
                alive.append(p)
        self.particles = alive

    def _draw_particles(self):
        for p in self.particles:
            p.draw()

    def blit(self, name, x, y):
        u, v, w, h = SPR[name]
        pyxel.blt(int(x), int(y), pyxel.images[0], u, v, w, h, 0)


def draw_bubble(x, y, r, col=WHITE, hi=SLATE):
    """Small decorative soap bubble."""
    x, y, r = int(round(x)), int(round(y)), int(r)
    if r <= 1:
        pyxel.pset(x, y, col)
        return
    pyxel.circb(x, y, r, col)
    pyxel.pset(x - r + 1, y - r + 1, hi)
    pyxel.pset(x - r + 2, y - r, hi)
    if r >= 3:
        pyxel.pset(x + r - 1, y + r - 1, hi)


def draw_home_icon(cx, cy):
    """Round house button, drawn on top of every activity."""
    pyxel.circ(cx, cy, HOME_R, CREAM)
    pyxel.circb(cx, cy, HOME_R, BROWN)
    pyxel.circb(cx, cy, HOME_R - 1, BROWN)
    # roof + walls + door
    pyxel.tri(cx - 7, cy, cx, cy - 7, cx + 7, cy, CRIMSON)
    pyxel.rect(cx - 5, cy, 10, 7, WHITE)
    pyxel.rect(cx - 5, cy, 10, 2, MAROON)
    pyxel.rect(cx - 1, cy + 2, 3, 5, BROWN)
    pyxel.pset(cx, cy - 3, YELLOW)


def draw_clear_icon(cx, cy):
    """Round 'magic eraser' button for the scribble activity."""
    pyxel.circ(cx, cy, HOME_R, CREAM)
    pyxel.circb(cx, cy, HOME_R, BROWN)
    pyxel.circb(cx, cy, HOME_R - 1, BROWN)
    # a chunky pink eraser with sparkles
    pyxel.rect(cx - 6, cy - 2, 11, 6, PINK)
    pyxel.rectb(cx - 6, cy - 2, 11, 6, CRIMSON)
    pyxel.rect(cx - 4, cy + 1, 7, 2, WHITE)
    sparkle(cx + 4, cy - 6, YELLOW, 1)
    sparkle(cx - 6, cy - 6, WHITE, 1)


def draw_day_bg(t, clouds, flowers, tufts, sun_x=208, sun_y=34):
    """Sunny meadow backdrop shared by several activities."""
    pyxel.rect(0, 0, WIDTH, HEIGHT, LGRAY)
    pyxel.circ(sun_x, sun_y, 16, YELLOW)
    pyxel.circ(sun_x - 5, sun_y - 5, 5, CREAM)
    for bx, by, s, sp in clouds:
        cx = (bx + t * sp) % (WIDTH + 70) - 35
        _cloud(cx, by, s, WHITE)
    pyxel.elli(-44, 62, 160, 44, MINT)
    pyxel.elli(112, 64, 176, 42, MINT)
    pyxel.elli(-20, 70, 90, 22, TEAL)
    pyxel.elli(180, 70, 96, 24, TEAL)
    pyxel.rect(0, 80, WIDTH, 100, CREAM)
    pyxel.rect(0, 79, WIDTH, 1, WHITE)
    for x, y in tufts:
        pyxel.line(x, y, x, y - 5, TEAL)
        pyxel.line(x, y, x - 2, y - 4, TEAL)
        pyxel.line(x, y, x + 2, y - 4, TEAL)
    for x, y, col in flowers:
        pyxel.line(x, y + 2, x, y + 7, TEAL)
        pyxel.circ(x, y, 2, col)
        pyxel.pset(x, y, YELLOW)


def _cloud(cx, cy, s, col):
    pyxel.elli(int(cx - 16 * s), int(cy), int(32 * s), int(10 * s), col)
    pyxel.elli(int(cx - 7 * s), int(cy - 6 * s), int(24 * s), int(12 * s), col)
    pyxel.elli(int(cx + 2 * s), int(cy + s), int(18 * s), int(8 * s), col)


FLOWERS = (
    (14, 118, PINK), (226, 104, YELLOW), (20, 164, WHITE), (52, 170, PINK),
    (94, 172, YELLOW), (142, 170, PINK), (176, 172, WHITE), (214, 164, YELLOW),
    (232, 136, PINK), (8, 140, YELLOW), (10, 92, WHITE), (228, 84, WHITE),
)
TUFTS = (
    (30, 108), (90, 102), (152, 104), (210, 112), (36, 126), (98, 160),
    (162, 160), (220, 150), (60, 152), (184, 122), (116, 152), (224, 168),
    (72, 96), (170, 96),
)
DEFAULT_CLOUDS = (
    (30.0, 36.0, 1.0, 3.0),
    (140.0, 50.0, 0.8, 2.2),
    (92.0, 28.0, 0.6, 1.8),
    (176.0, 66.0, 0.6, 2.5),
)


# ---------------------------------------------------------------------------
# Activity 1: POKE - squish the six friends
# ---------------------------------------------------------------------------


class PokeActivity(Activity):
    def setup(self):
        self.theme = 0
        self.phrase = 0
        self.total_pokes = 0
        self.party_t = 0.0
        self.idle_t = 0.0
        self.held_creature = None
        self.trail_t = 0.0
        self.creatures = []
        for i, (kind, ax, ay, r) in enumerate(ANCHORS):
            self.creatures.append(Creature(self, kind, ax, ay, r, i * 1.1))
        brng = random.Random(20261225)
        self.twinkles = [
            (brng.randrange(4, WIDTH - 4), brng.randrange(20, 74),
             brng.uniform(0.0, math.tau), brng.uniform(0.06, 0.16),
             brng.choice((WHITE, WHITE, LGRAY, YELLOW)))
            for _ in range(46)
        ]
        self.clouds = [
            (brng.uniform(0, WIDTH), brng.uniform(24, 62), brng.uniform(0.55, 1.0),
             brng.uniform(1.5, 4.0))
            for _ in range(4)
        ]
        self.fireflies = [
            (brng.uniform(14, WIDTH - 14), brng.uniform(88, 164),
             brng.uniform(0.0, math.tau), brng.uniform(0.7, 1.6))
            for _ in range(8)
        ]

    def enter(self):
        self.idle_t = 0.0

    # ---- input helpers ----------------------------------------------------
    def _creature_at(self, px, py):
        best = None
        best_d = 1e9
        for c in self.creatures:
            if c.hit(px, py):
                cy = c.center_y()
                d = (px - c.x) ** 2 + (py - cy) ** 2
                if d < best_d:
                    best_d = d
                    best = c
        return best

    def poke(self, c):
        leveled = c.poke()
        self.idle_t = 0.0
        self.total_pokes += 1
        cx = c.x
        cy = c.center_y()
        accent = c.accent
        if leveled:
            self._ring(cx, cy, c.r + 6, c.r + 32, WHITE, 0.45)
            self._ring(cx, cy, c.r + 2, c.r + 22, YELLOW, 0.4)
            self._burst_stars(cx, cy - 4, n=12, speed=64.0,
                              colors=(YELLOW, WHITE, PINK, MINT, accent))
            self._hearts(cx, cy - c.r - 6, n=2)
        else:
            self._ring(cx, cy, c.r, c.r + 13, WHITE, 0.3)
            self._burst_stars(cx, cy - c.r * 0.4, n=5, speed=44.0,
                              colors=(YELLOW, WHITE, accent))
        step = self.phrase
        self.phrase += 1
        self.play(2, SND_NOTE_BASE + step)
        if leveled:
            self.queue(0.10, 3, SND_LEVEL)
        else:
            self.play(3, VOICE[c.kind])
        if self.phrase >= PHRASE_LEN:
            self.celebrate()

    def poke_random(self):
        self.poke(self.rng.choice(self.creatures))

    def tap_empty(self, px, py):
        self.idle_t = 0.0
        x = clamp(px, 4.0, WIDTH - 5.0)
        y = clamp(py, 4.0, HEIGHT - 5.0)
        self.play(3, SND_POP)
        self._ring(x, y, 2, 15, WHITE, 0.3)
        self._burst_stars(x, y, n=4, speed=34.0)

    def celebrate(self):
        self.phrase = 0
        self.theme = (self.theme + 1) % 3
        self.party_t = 2.1
        self.queue(0.14, 3, SND_FANFARE)
        self._confetti(34)
        for c in self.creatures:
            c.vz = max(c.vz, 92.0)
            c.happy = max(c.happy, 1.8)
            c.sq = min(1.25, c.sq + 0.45)
        self._ring(120, 92, 12, 110, YELLOW, 0.6)
        self._ring(120, 92, 6, 90, WHITE, 0.5)

    # ---- update -----------------------------------------------------------
    def update(self, dt, inp):
        if inp.pressed:
            c = self._creature_at(inp.px, inp.py)
            if c is not None:
                self.held_creature = c
                self.poke(c)
            else:
                self.held_creature = None
                self.tap_empty(inp.px, inp.py)
                self.trail_t = 0.03
        elif inp.held:
            c = self._creature_at(inp.px, inp.py)
            if c is not None:
                if c is not self.held_creature:
                    self.held_creature = c
                    self.poke(c)
            else:
                self.held_creature = None
                self.trail_t -= dt
                if self.trail_t <= 0.0:
                    self.trail_t = 0.04
                    self._sparkle_trail(inp.px, inp.py)
        else:
            self.held_creature = None

        if inp.any_pressed:
            self.poke_random()

        for c in self.creatures:
            c.update(dt)
        self._update_particles(dt)
        if self.party_t > 0.0:
            self.party_t = max(0.0, self.party_t - dt)
        self.idle_t += dt

    # ---- drawing ----------------------------------------------------------
    def _bg_day(self, t):
        draw_day_bg(t, self.clouds[:4], FLOWERS, TUFTS)

    def _bg_sunset(self, t):
        pyxel.rect(0, 0, WIDTH, HEIGHT, PINK)
        pyxel.rect(0, 0, WIDTH, 24, PURPLE)
        pyxel.rect(0, 24, WIDTH, 3, MAROON)
        pyxel.rect(0, 66, WIDTH, 16, YELLOW)
        pyxel.circ(182, 66, 24, YELLOW)
        pyxel.circ(177, 60, 8, CREAM)
        for bx, by, s, sp in self.clouds[:3]:
            cx = (bx + t * sp) % (WIDTH + 70) - 35
            _cloud(cx, 30 + by * 0.35, s * 0.9, CREAM)
        pyxel.elli(-44, 64, 160, 44, PURPLE)
        pyxel.elli(112, 66, 176, 42, PURPLE)
        pyxel.rect(0, 80, WIDTH, 100, MAROON)
        pyxel.rect(0, 79, WIDTH, 1, BROWN)
        for x, y in TUFTS:
            pyxel.line(x, y, x, y - 5, BROWN)
            pyxel.line(x, y, x - 2, y - 4, BROWN)
            pyxel.line(x, y, x + 2, y - 4, BROWN)
        for x, y, col in FLOWERS:
            pyxel.line(x, y + 2, x, y + 7, BROWN)
            pyxel.circ(x, y, 2, col)
            pyxel.pset(x, y, YELLOW)

    def _bg_night(self, t):
        pyxel.rect(0, 0, WIDTH, HEIGHT, NAVY)
        for sx, sy, ph, sp, col in self.twinkles:
            b = math.sin(t * sp * 6.0 + ph)
            if b > 0.35:
                pyxel.pset(sx, sy, col)
                if b > 0.92:
                    pyxel.pset(sx - 1, sy, SLATE)
                    pyxel.pset(sx + 1, sy, SLATE)
                    pyxel.pset(sx, sy - 1, SLATE)
                    pyxel.pset(sx, sy + 1, SLATE)
            elif b > -0.2:
                pyxel.pset(sx, sy, BLUE)
        pyxel.circb(206, 34, 20, BLUE)
        pyxel.circ(206, 34, 17, YELLOW)
        pyxel.circ(213, 29, 15, NAVY)
        for bx, by, s, sp in self.clouds[:3]:
            cx = (bx + t * sp * 0.7) % (WIDTH + 70) - 35
            _cloud(cx, 40 + by * 0.35, s * 0.9, BLUE)
        pyxel.elli(-44, 62, 160, 44, PURPLE)
        pyxel.elli(112, 64, 176, 42, PURPLE)
        pyxel.rect(0, 80, WIDTH, 100, BLUE)
        pyxel.rect(0, 79, WIDTH, 1, SLATE)
        for x, y in TUFTS:
            pyxel.line(x, y, x, y - 5, NAVY)
            pyxel.line(x, y, x - 2, y - 4, NAVY)
            pyxel.line(x, y, x + 2, y - 4, NAVY)
        for x, y, col in FLOWERS:
            pyxel.line(x, y + 2, x, y + 7, TEAL)
            pyxel.circ(x, y, 2, MINT if col != YELLOW else YELLOW)
            pyxel.pset(x, y, YELLOW)
        for fx, fy, ph, sp in self.fireflies:
            xx = fx + math.sin(t * sp + ph) * 11.0
            yy = fy + math.cos(t * sp * 0.7 + ph) * 6.0
            if math.sin(t * 3.2 + ph) > -0.35:
                pyxel.circ(int(xx), int(yy), 2, TEAL)
                pyxel.circ(int(xx), int(yy), 1, YELLOW)
                pyxel.pset(int(xx), int(yy), WHITE)

    def _draw_party_rainbow(self):
        bands = (CRIMSON, YELLOW, MINT, SLATE, PINK)
        for bi, col in enumerate(bands):
            r = 156 - bi * 4
            pyxel.circb(120, 212, r, col)
            pyxel.circb(120, 212, r - 1, col)

    def _draw_phrase_stars(self):
        for i in range(self.phrase):
            x = 120 + int(round((i - 3.5) * 13))
            y = 10
            sparkle(x + 1, y + 1, BROWN if self.theme == 0 else NAVY, 2)
            sparkle(x, y, YELLOW if i % 2 == 0 else WHITE, 2)
            pyxel.pset(x, y, WHITE)

    def _draw_hint(self):
        if self.party_t > 0.0:
            return
        if self.total_pokes > 0 and self.idle_t < IDLE_HINT_DELAY:
            return
        target = min(self.creatures, key=lambda c: (c.x - 120.0) ** 2 + (c.y - 100.0) ** 2)
        cx = int(round(target.x))
        cy = int(round(target.center_y()))
        pulse = (self.app.frame // 6) % 2
        rr = int(target.r) + 8 + pulse * 3
        pyxel.circb(cx, cy, rr + 1, YELLOW)
        pyxel.circb(cx, cy, rr, WHITE)
        bob = int(round(3.0 * math.sin(self.app.time * 7.0)))
        hx = cx + int(target.r * 0.62)
        hy = cy + int(target.r * 0.3) + bob
        self.blit("hand", hx, hy)

    def draw(self):
        t = self.app.time
        if self.theme == 0:
            self._bg_day(t)
        elif self.theme == 1:
            self._bg_sunset(t)
        else:
            self._bg_night(t)
        if self.party_t > 0.0:
            self._draw_party_rainbow()
        shadow_col = (BROWN, PURPLE, NAVY)[self.theme]
        for c in sorted(self.creatures, key=lambda c: c.y):
            c.draw(shadow_col)
        self._draw_particles()
        self._draw_phrase_stars()
        self._draw_hint()


# ---------------------------------------------------------------------------
# Activity 2: BALLOONS - pop floating balloons
# ---------------------------------------------------------------------------


class BalloonActivity(Activity):
    B_COLORS = (
        (PINK, CRIMSON), (YELLOW, BROWN), (MINT, TEAL), (SLATE, NAVY),
        (CRIMSON, MAROON), (PURPLE, NAVY),
    )

    def setup(self):
        self.clouds = DEFAULT_CLOUDS
        self.balloons = []
        self.step_note = 0
        self.held_target = None
        for _ in range(6):
            b = {
                "bx": self.rng.uniform(26.0, WIDTH - 26.0),
                "x": 0.0, "y": self.rng.uniform(26.0, 148.0),
                "vy": self.rng.uniform(20.0, 34.0),
                "phase": self.rng.uniform(0.0, math.tau),
                "r": self.rng.uniform(11.0, 13.0),
                "alive": True, "respawn": 0.0,
                "ci": self.rng.randrange(len(self.B_COLORS)),
            }
            b["x"] = b["bx"]
            self.balloons.append(b)
        # two little friends watch from the grass and cheer every pop
        self.kero = Creature(self, "kero", 28, 164, 12, 0.3)
        self.usa = Creature(self, "usa", 212, 164, 12, 1.7)
        for c in (self.kero, self.usa):
            c.move_t = 1e9
            c.note_t = 1e9
            c.blink_t = self.rng.uniform(1.5, 4.0)

    def enter(self):
        self.held_target = None

    def _balloon_at(self, px, py):
        best = None
        best_d = 1e9
        for b in self.balloons:
            if not b["alive"]:
                continue
            dx = (px - b["x"]) / (b["r"] + 9.0)
            dy = (py - (b["y"] + b["r"] * 0.15)) / (b["r"] + 11.0)
            d = dx * dx + dy * dy
            if d <= 1.25 and d < best_d:
                best_d = d
                best = b
        return best

    def _empty_tap(self, px, py):
        self.play(3, SND_POP)
        self._ring(px, py, 2, 14, WHITE, 0.3)
        self._burst_stars(px, py, n=4, speed=32.0)

    def _pop(self, b):
        if not b["alive"]:
            return
        fill, edge = self.B_COLORS[b["ci"]]
        cx, cy = b["x"], b["y"]
        b["alive"] = False
        b["respawn"] = self.rng.uniform(0.55, 1.05)
        self._ring(cx, cy, b["r"] * 0.6, b["r"] + 16, WHITE, 0.3)
        self._burst_all(cx, cy, n=10, speed=56.0, colors=(fill, WHITE, YELLOW, edge))
        self._burst_stars(cx, cy, n=4, speed=38.0, colors=(YELLOW, WHITE))
        self.play(2, SND_NOTE_BASE + (self.step_note % 8))
        self.step_note += 1
        self.play(3, SND_BALLOON)
        for c in (self.kero, self.usa):
            c.happy = max(c.happy, 0.55)
            c.sq = min(1.2, c.sq + 0.3)
            if c.z <= 0.5:
                c.vz = 42.0

    def _respawn(self, b):
        b["alive"] = True
        b["bx"] = self.rng.uniform(26.0, WIDTH - 26.0)
        b["x"] = b["bx"]
        b["y"] = HEIGHT + self.rng.uniform(22.0, 40.0)
        b["vy"] = self.rng.uniform(20.0, 34.0)
        b["phase"] = self.rng.uniform(0.0, math.tau)
        b["r"] = self.rng.uniform(11.0, 13.0)
        b["ci"] = self.rng.randrange(len(self.B_COLORS))

    def update(self, dt, inp):
        if inp.pressed:
            b = self._balloon_at(inp.px, inp.py)
            if b is not None:
                self.held_target = b
                self._pop(b)
            else:
                self.held_target = None
                self._empty_tap(inp.px, inp.py)
        elif inp.held:
            b = self._balloon_at(inp.px, inp.py)
            if b is not None:
                if b is not self.held_target:
                    self.held_target = b
                    self._pop(b)
            else:
                self.held_target = None
        else:
            self.held_target = None

        if inp.any_pressed:
            live = [b for b in self.balloons if b["alive"]]
            if live:
                self._pop(self.rng.choice(live))
            else:
                self._empty_tap(120.0, 90.0)

        t = self.app.time
        for b in self.balloons:
            if b["alive"]:
                b["y"] -= b["vy"] * dt
                b["x"] = b["bx"] + math.sin(t * 1.4 + b["phase"]) * 8.0
                if b["y"] < -28.0:
                    self._respawn(b)
            else:
                b["respawn"] -= dt
                if b["respawn"] <= 0.0:
                    self._respawn(b)
        for c in (self.kero, self.usa):
            c.update(dt)
        self._update_particles(dt)

    def _draw_balloon(self, b, t):
        if b["y"] > HEIGHT + 34 or b["y"] < -34:
            return
        fill, edge = self.B_COLORS[b["ci"]]
        x = int(round(b["x"]))
        y = int(round(b["y"]))
        r = b["r"]
        # curly string
        kx = x
        ky = int(round(y + r * 1.22))
        px_, py_ = kx, ky
        for i in range(3):
            nx = kx + int(round(math.sin(t * 3.2 + b["phase"] + i * 0.9) * 3.0))
            ny = ky + (i + 1) * 5
            if py_ < HEIGHT:
                pyxel.line(px_, py_, nx, ny, SLATE)
            px_, py_ = nx, ny
        # knot + body
        pyxel.tri(x - 3, int(round(y + r * 1.04)), x + 3, int(round(y + r * 1.04)),
                  x, int(round(y + r * 1.26)), edge)
        pyxel.elli(x - int(r * 0.85) - 2, y - int(r * 1.05) - 2,
                   int(r * 1.7) + 4, int(r * 2.1) + 4, edge)
        pyxel.elli(x - int(r * 0.85), y - int(r * 1.05),
                   int(r * 1.7), int(r * 2.1), fill)
        # glossy highlight
        pyxel.elli(x - int(r * 0.48), y - int(r * 0.68),
                   max(3, int(r * 0.42)), max(4, int(r * 0.62)), WHITE)
        # little face
        ex = max(3, int(r * 0.36))
        ey = y - int(r * 0.08)
        pyxel.circ(x - ex, ey, 1, NAVY)
        pyxel.circ(x + ex, ey, 1, NAVY)
        pyxel.line(x - 2, ey + 4, x, ey + 6, NAVY)
        pyxel.line(x, ey + 6, x + 2, ey + 4, NAVY)
        pyxel.pset(x - 5, ey + 3, PINK)
        pyxel.pset(x + 5, ey + 3, PINK)

    def draw(self):
        t = self.app.time
        draw_day_bg(t, self.clouds, FLOWERS, TUFTS)
        for b in sorted(self.balloons, key=lambda b: b["y"]):
            if b["alive"]:
                self._draw_balloon(b, t)
        for c in (self.kero, self.usa):
            c.draw(BROWN)
        self._draw_particles()


# ---------------------------------------------------------------------------
# Activity 3: SCRIBBLE - rainbow crayon drawing with magic stamps
# ---------------------------------------------------------------------------


HEART_PATTERN = (
    ".XX.XX.",
    "XXXXXXX",
    "XXXXXXX",
    ".XXXXX.",
    "..XXX..",
    "...X...",
)


class ScribbleActivity(Activity):
    def setup(self):
        self.ink = pyxel.images[1]
        self.ink.cls(0)
        self.last = None
        self.note_t = 0.0
        self.note_i = 0
        self.cursor = None
        self.palette = (CRIMSON, BLUE, TEAL, PURPLE, BROWN, PINK)

    def enter(self):
        self.last = None

    def _in_paper(self, x, y):
        return 8.0 <= x <= WIDTH - 8.0 and 28.0 <= y <= HEIGHT - 8.0

    def _col_at(self, x, y):
        i = int(x * 0.075 + y * 0.12 + self.app.time * 4.0) % len(self.palette)
        return self.palette[i]

    def _stroke(self, x0, y0, x1, y1, col):
        for ox, oy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            self.ink.line(int(round(x0 + ox)), int(round(y0 + oy)),
                          int(round(x1 + ox)), int(round(y1 + oy)), col)

    def _stamp(self, x, y, kind, col):
        ink = self.ink
        x, y = int(round(x)), int(round(y))
        if kind == 0:  # star
            for d in range(-6, 7):
                ink.pset(x + d, y, col)
                ink.pset(x, y + d, col)
            for d in range(-4, 5):
                if abs(d) < 4:
                    ink.pset(x + d, y + d, col)
                    ink.pset(x + d, y - d, col)
            ink.circ(x, y, 2, YELLOW)
        elif kind == 1:  # heart
            for ry, row in enumerate(HEART_PATTERN):
                for rx_, ch in enumerate(row):
                    if ch == "X":
                        ink.rect(x - 7 + rx_ * 2, y - 6 + ry * 2, 2, 2, col)
        elif kind == 2:  # flower
            for ang_i in range(5):
                ang = ang_i * math.tau / 5.0 - math.pi / 2.0
                ink.circ(x + int(round(math.cos(ang) * 6.0)),
                         y + int(round(math.sin(ang) * 6.0)), 3, col)
            ink.circ(x, y, 3, YELLOW)
        else:  # smiley
            ink.circb(x, y, 7, col)
            ink.circb(x, y, 6, col)
            ink.circ(x - 3, y - 2, 1, col)
            ink.circ(x + 3, y - 2, 1, col)
            ink.line(x - 3, y + 2, x, y + 4, col)
            ink.line(x, y + 4, x + 3, y + 2, col)

    def _clear(self):
        self.ink.cls(0)
        self.last = None
        self.play(3, SND_SPARKLE)
        self._ring(CLEAR_X, CLEAR_Y, 4, 28, YELLOW, 0.35)
        self._burst_all(CLEAR_X, CLEAR_Y, n=10, speed=50.0,
                        colors=(YELLOW, WHITE, PINK, MINT))

    def update(self, dt, inp):
        px, py = inp.px, inp.py
        if inp.pressed and (px - CLEAR_X) ** 2 + (py - CLEAR_Y) ** 2 <= 17.0 ** 2:
            self._clear()
            self.cursor = None
            self._update_particles(dt)
            return

        self.note_t -= dt
        if inp.held and self._in_paper(px, py):
            x = clamp(px, 8.0, WIDTH - 8.0)
            y = clamp(py, 28.0, HEIGHT - 8.0)
            self.cursor = (x, y)
            if self.last is None:
                self._stroke(x, y, x + 0.6, y + 0.6, self._col_at(x, y))
                self.last = (x, y)
            else:
                x0, y0 = self.last
                dist = math.hypot(x - x0, y - y0)
                steps = max(1, int(dist / 3.0))
                prevx, prevy = x0, y0
                for k in range(1, steps + 1):
                    xx = x0 + (x - x0) * k / steps
                    yy = y0 + (y - y0) * k / steps
                    self._stroke(prevx, prevy, xx, yy, self._col_at(xx, yy))
                    prevx, prevy = xx, yy
                self.last = (x, y)
            if self.note_t <= 0.0:
                self.note_t = 0.22
                self.play(2, SND_NOTE_BASE + (self.note_i % 8))
                self.note_i += 1
            if self.app.frame % 2 == 0:
                self._emit("star", x + self.rng.uniform(-5, 5), y + self.rng.uniform(-5, 5),
                           vx=self.rng.uniform(-7, 7), vy=self.rng.uniform(-14, -3),
                           life=0.35, color=self.rng.choice((YELLOW, WHITE, PINK, MINT)),
                           size=1)
        else:
            self.last = None
            self.cursor = None
            if inp.pressed and not self._in_paper(px, py):
                self._ring(px, py, 2, 11, WHITE, 0.25)

        if inp.any_pressed:
            x = self.rng.uniform(28.0, WIDTH - 28.0)
            y = self.rng.uniform(48.0, HEIGHT - 30.0)
            col = self.rng.choice(self.palette)
            self._stamp(x, y, self.rng.randrange(4), col)
            self.play(2, SND_NOTE_BASE + (self.note_i % 8))
            self.note_i += 1
            self.play(3, SND_SPARKLE)
            self._burst_all(x, y, n=6, speed=36.0, colors=(col, YELLOW, WHITE))

        self._update_particles(dt)

    def draw(self):
        t = self.app.time
        # desk + top strip
        pyxel.rect(0, 0, WIDTH, HEIGHT, CREAM)
        pyxel.rect(0, 0, WIDTH, 23, LGRAY)
        pyxel.rect(0, 23, WIDTH, 3, SLATE)
        for x, y in ((70, 12), (156, 10), (206, 14)):
            pyxel.elli(x, y, 6, 3, WHITE)
            pyxel.elli(x + 2, y - 2, 5, 3, WHITE)
        for x, y, col in ((22, 176, PINK), (60, 175, YELLOW), (182, 176, WHITE),
                          (218, 175, MINT), (120, 176, PINK)):
            pyxel.circ(x, y, 2, col)

        # paper with soft shadow
        pyxel.rect(10, 30, 224, 144, BROWN)
        pyxel.rect(8, 28, 224, 144, WHITE)
        pyxel.rectb(8, 28, 224, 144, SLATE)
        # the baked crayon layer
        pyxel.blt(0, 0, self.ink, 0, 0, WIDTH, HEIGHT, 0)
        # a couple of tape corners
        pyxel.rect(7, 27, 14, 5, PINK)
        pyxel.rect(219, 27, 14, 5, PINK)

        draw_clear_icon(CLEAR_X, CLEAR_Y)
        self._draw_particles()

        # brush cursor
        if self.cursor is not None:
            px, py = self.cursor
            sparkle(px, py, WHITE, 3)
            sparkle(px, py, YELLOW, 1)


# ---------------------------------------------------------------------------
# Activity 4: BUBBLES - wipe the mud off a big bunny
# ---------------------------------------------------------------------------


class WashActivity(Activity):
    SPOT_STYLES = (
        (BROWN, MAROON), (MAROON, BROWN), (TEAL, NAVY),
        (PURPLE, MAROON), (BROWN, NAVY), (BLUE, NAVY),
    )

    def setup(self):
        self.bx, self.by = 120.0, 112.0
        self.brx, self.bry = 31.0, 36.0
        self.sq = 0.0
        self.sqv = 0.0
        self.z = 0.0
        self.vz = 0.0
        self.happy = 0.0
        self.blink_t = 1.5
        self.blink = 0.0
        self.clean_t = 0.0
        self.note_i = 0
        self.bubble_t = 0.0
        self.foam_t = 0.0
        self.spots = []
        self.deco_bubbles = [
            (self.rng.uniform(8, WIDTH - 8), self.rng.uniform(30, 140),
             self.rng.uniform(2.5, 5.5), self.rng.uniform(0.0, math.tau),
             self.rng.uniform(8, 18))
            for _ in range(9)
        ]
        self.new_spots()

    def enter(self):
        self.bubble_t = 0.0

    def new_spots(self):
        self.spots = []
        for _ in range(8):
            sx = sy = 0.0
            for _try in range(40):
                ang = self.rng.uniform(0.0, math.tau)
                rad = self.rng.uniform(0.12, 0.78)
                sx = self.bx + math.cos(ang) * self.brx * rad
                sy = self.by + math.sin(ang) * (self.bry - 10.0) * rad
                if sy > 128.0:
                    continue
                if all((sx - s["x"]) ** 2 + (sy - s["y"]) ** 2 > 15.0 ** 2 for s in self.spots):
                    break
            r = self.rng.uniform(6.0, 9.2)
            self.spots.append({
                "x": sx, "y": sy, "r": r,
                "style": self.rng.randrange(len(self.SPOT_STYLES)),
                "ph": self.rng.uniform(0.0, math.tau),
            })

    def _spot_at(self, px, py):
        best = None
        best_d = 1e9
        for s in self.spots:
            dx = px - s["x"]
            dy = py - (s["y"] + math.sin(self.app.time * 2.6 + s["ph"]) * 1.0)
            d = dx * dx + dy * dy
            if d <= (s["r"] + 12.0) ** 2 and d < best_d:
                best_d = d
                best = s
        return best

    def _bubble_tap(self, px, py):
        self._bubbles(px, py, n=4)
        self._ring(px, py, 2, 14, WHITE, 0.3)
        self._burst_stars(px, py, n=3, speed=30.0, colors=(WHITE, LGRAY, PINK))
        self.play(3, SND_POP)

    def _wipe(self, s):
        if s not in self.spots:
            return
        self.spots.remove(s)
        cx, cy = s["x"], s["y"]
        main, dark = self.SPOT_STYLES[s["style"]]
        self._ring(cx, cy, s["r"] * 0.5, s["r"] + 15, WHITE, 0.3)
        self._bubbles(cx, cy, n=5)
        self._burst_all(cx, cy, n=5, speed=40.0, colors=(WHITE, LGRAY, PINK, main))
        self.play(2, SND_NOTE_BASE + (self.note_i % 8))
        self.note_i += 1
        self.play(3, SND_POP)
        self.happy = max(self.happy, 0.7)
        self.sq = min(1.2, self.sq + 0.35)
        if self.z <= 0.4:
            self.vz = 34.0
        if not self.spots:
            self._start_clean_party()

    def _start_clean_party(self):
        self.clean_t = 1.9
        self.happy = 1.9
        self.sq = min(1.2, self.sq + 0.4)
        self.vz = 92.0
        self._confetti(28)
        self._ring(self.bx, self.by, 20, 104, WHITE, 0.5)
        self._ring(self.bx, self.by, 10, 82, YELLOW, 0.45)
        self._burst_all(self.bx, self.by - 8, n=16, speed=72.0,
                        colors=(YELLOW, WHITE, PINK, MINT))
        self._hearts(self.bx, self.by - 42, n=3)
        self._bubbles(self.bx, self.by - 8, n=8)
        self.queue(0.05, 3, SND_CLEAN)
        self.queue(0.27, 3, SND_FANFARE)

    def update(self, dt, inp):
        # ---- springy bunny ------------------------------------------------
        self.sqv += (-150.0 * self.sq - 10.0 * self.sqv) * dt
        self.sq += self.sqv * dt
        self.sq = clamp(self.sq, -0.5, 1.1)
        if self.z > 0.0 or self.vz > 0.0:
            self.z += self.vz * dt
            self.vz -= 380.0 * dt
            if self.z <= 0.0:
                self.z = 0.0
                self.vz = 0.0
        if self.happy > 0.0:
            self.happy -= dt
        if self.blink > 0.0:
            self.blink -= dt
        self.blink_t -= dt
        if self.blink_t <= 0.0:
            self.blink_t = self.rng.uniform(1.8, 4.5)
            self.blink = 0.12

        # little soap bubbles drifting up from the foam
        self.foam_t -= dt
        if self.foam_t <= 0.0:
            self.foam_t = self.rng.uniform(0.22, 0.4)
            self._emit("bubble", self.rng.uniform(16, WIDTH - 16), self.rng.uniform(140, 154),
                       vy=self.rng.uniform(-24, -12), life=self.rng.uniform(0.9, 1.6),
                       color=self.rng.choice((WHITE, WHITE, LGRAY, PINK)),
                       size=self.rng.choice((2, 3, 3, 4)),
                       phase=self.rng.uniform(0.0, math.tau), sway=self.rng.uniform(6, 14))

        # ---- input ---------------------------------------------------------
        if self.clean_t > 0.0:
            self.clean_t = max(0.0, self.clean_t - dt)
            if inp.pressed:
                self._bubbles(inp.px, inp.py, n=4)
                self.play(3, SND_POP)
            elif inp.any_pressed:
                self._burst_all(self.bx + self.rng.uniform(-30, 30),
                                self.by - 10 + self.rng.uniform(-20, 20),
                                n=6, speed=46.0, colors=(YELLOW, WHITE, PINK, MINT))
            if self.clean_t <= 0.0:
                self.note_i = 0
                self.new_spots()
                self.play(3, SND_POP)
                self._ring(self.bx, self.by, 8, 58, WHITE, 0.35)
                self._bubbles(self.bx, self.by, n=6)
        else:
            if inp.pressed:
                s = self._spot_at(inp.px, inp.py)
                if s is not None:
                    self._wipe(s)
                else:
                    self._bubble_tap(inp.px, inp.py)
            elif inp.held:
                s = self._spot_at(inp.px, inp.py)
                if s is not None:
                    self._wipe(s)
                else:
                    self.bubble_t -= dt
                    if self.bubble_t <= 0.0:
                        self.bubble_t = 0.10
                        self._bubbles(inp.px + self.rng.uniform(-5, 5),
                                      inp.py + self.rng.uniform(-5, 5), n=1)
            else:
                self.bubble_t = 0.0
            if inp.any_pressed:
                if self.spots:
                    self._wipe(self.rng.choice(self.spots))
                else:
                    self._burst_all(self.bx, self.by - 10, n=6, speed=44.0)

        self._update_particles(dt)

    def _draw_spots(self):
        t = self.app.time
        for s in self.spots:
            main, dark = self.SPOT_STYLES[s["style"]]
            x = int(round(s["x"]))
            y = int(round(s["y"] + math.sin(t * 2.6 + s["ph"]) * 1.0))
            r = s["r"]
            pyxel.elli(x - int(r), y - int(r * 0.8), int(r * 2), int(r * 1.6), main)
            pyxel.circ(x - int(r * 0.65), y - int(r * 0.5), max(2, int(r * 0.3)), main)
            pyxel.circ(x + int(r * 0.6), y + int(r * 0.2), max(2, int(r * 0.42)), main)
            pyxel.circ(x - int(r * 0.25), y - int(r * 0.15), max(1, int(r * 0.28)), dark)
            pyxel.pset(x + int(r * 0.35), y - int(r * 0.3), dark)

    def _draw_bunny(self):
        t = self.app.time
        s = self.sq
        rx = max(20, int(round(self.brx * (1.0 + 0.12 * s))))
        ry = max(24, int(round(self.bry * (1.0 - 0.10 * s))))
        cx = int(round(self.bx))
        cy = int(round(self.by - self.z + math.sin(t * 2.1) * 1.2))
        happy = self.happy > 0.0
        blink = (self.blink > 0.0) and not happy
        # long ears
        for sx in (-1, 1):
            ex = cx + sx * int(rx * 0.38)
            ew = max(12, int(rx * 0.48))
            eh = max(28, int(ry * 1.12))
            etop = cy - ry - eh + 14
            pyxel.elli(ex - ew // 2 - 2, etop - 2, ew + 4, eh + 4, SLATE)
            pyxel.elli(ex - ew // 2, etop, ew, eh, WHITE)
            pyxel.elli(ex - max(2, ew // 5), etop + 5, max(4, ew // 2 - 1), eh - 14, PINK)
        # round body
        pyxel.elli(cx - rx - 2, cy - ry - 2, rx * 2 + 4, ry * 2 + 4, SLATE)
        pyxel.elli(cx - rx, cy - ry, rx * 2, ry * 2, WHITE)
        # face
        ey = cy - int(ry * 0.18)
        for sx in (-1, 1):
            exx = cx + sx * int(rx * 0.36)
            if happy:
                pyxel.line(exx - 4, ey + 2, exx, ey - 2, NAVY)
                pyxel.line(exx, ey - 2, exx + 4, ey + 2, NAVY)
            elif blink:
                pyxel.line(exx - 3, ey, exx + 3, ey, NAVY)
            else:
                pyxel.circ(exx, ey, 3, NAVY)
                pyxel.pset(exx - 1, ey - 1, WHITE)
        pyxel.circ(cx - int(rx * 0.62), cy + int(ry * 0.04), 3, PINK)
        pyxel.circ(cx + int(rx * 0.62), cy + int(ry * 0.04), 3, PINK)
        ny = cy + int(ry * 0.06)
        pyxel.elli(cx - 3, ny - 2, 7, 4, PINK)
        pyxel.pset(cx, ny - 1, CRIMSON)
        if happy:
            pyxel.elli(cx - 6, ny + 5, 12, 8, NAVY)
            pyxel.elli(cx - 3, ny + 10, 6, 3, PINK)
        else:
            pyxel.line(cx, ny + 2, cx, ny + 5, NAVY)
            pyxel.line(cx, ny + 5, cx - 4, ny + 8, NAVY)
            pyxel.line(cx, ny + 5, cx + 4, ny + 8, NAVY)
            pyxel.line(cx - 4, ny + 8, cx - 6, ny + 7, NAVY)
            pyxel.line(cx + 4, ny + 8, cx + 6, ny + 7, NAVY)
        self._draw_spots()
        if self.clean_t > 0.0:
            for k in range(6):
                ang = t * 2.2 + k * math.tau / 6.0
                sparkle(cx + math.cos(ang) * 46, cy + math.sin(ang) * 32,
                        YELLOW if k % 2 == 0 else WHITE, 2)

    def _draw_foam(self):
        t = self.app.time
        # big soap cloud
        pyxel.elli(-24, 142, 116, 48, WHITE)
        pyxel.elli(56, 136, 128, 54, WHITE)
        pyxel.elli(148, 140, 116, 50, WHITE)
        pyxel.elli(4, 152, 70, 36, WHITE)
        for i, x in enumerate(range(6, WIDTH, 17)):
            r = 4 + (i * 5) % 4
            yy = 142 + (i * 3) % 4
            pyxel.circ(x, yy, r, WHITE)
            if i % 3 == 0:
                draw_bubble(x, yy - r, 2 + i % 2, WHITE, SLATE)
        for i in range(7):
            px_ = (i * 37 + 15) % WIDTH
            py_ = 158 + (i * 13) % 14
            pyxel.elli(px_, py_, 22, 10, LGRAY)
            pyxel.elli(px_ + 3, py_, 18, 8, WHITE)
        # rubber duck
        dx, dy = 46 + int(round(math.sin(t * 1.5) * 2.0)), 160
        pyxel.elli(dx - 14, dy, 28, 16, BROWN)
        pyxel.elli(dx - 12, dy + 1, 24, 13, YELLOW)
        pyxel.circ(dx + 9, dy - 3, 8, BROWN)
        pyxel.circ(dx + 9, dy - 3, 7, YELLOW)
        pyxel.tri(dx + 14, dy - 4, dx + 22, dy - 2, dx + 14, dy + 1, BROWN)
        pyxel.tri(dx + 15, dy - 3, dx + 20, dy - 2, dx + 15, dy, YELLOW)
        pyxel.pset(dx + 10, dy - 5, NAVY)
        pyxel.pset(dx - 4, dy + 5, BROWN)

    def draw(self):
        t = self.app.time
        # bubbly tiled bathroom wall
        pyxel.rect(0, 0, WIDTH, HEIGHT, LGRAY)
        for y in range(22, 152, 20):
            pyxel.line(0, y, WIDTH, y, SLATE)
        for row, y in enumerate(range(22, 152, 20)):
            off = 14 if row % 2 == 0 else 0
            for x in range(off, WIDTH, 28):
                pyxel.line(x, y, x, min(y + 20, 152), SLATE)
        # floating decorative bubbles
        for bx_, by_, r, ph, sp in self.deco_bubbles:
            yy = (by_ - t * sp) % (HEIGHT + 24) - 12
            xx = bx_ + math.sin(t * 1.3 + ph) * 7.0
            draw_bubble(xx, yy, r, WHITE, SLATE)
        self._draw_bunny()
        self._draw_foam()
        self._draw_particles()


# ---------------------------------------------------------------------------
# Activity 5: BLOCKS - stack a wobbly tower of toy blocks
# ---------------------------------------------------------------------------


class BlocksActivity(Activity):
    COLORS = ((PINK, CRIMSON), (YELLOW, BROWN), (MINT, TEAL), (SLATE, NAVY))
    MAX_BLOCKS = 8
    FLOOR_Y = 152.0
    BLOCK_W = 46
    BLOCK_H = 15

    def setup(self):
        self.clouds = DEFAULT_CLOUDS
        self.blocks = []
        self.landed = 0
        self.wobble = 0.0
        self.wobble_v = 0.0
        self.party_t = 0.0
        self.tumble_t = 0.0
        self.celebrated = False
        self.tumble = []
        self.stack_t = 0.0
        # two little helpers cheer from the floor
        self.puni = Creature(self, "puni", 30, 162, 12, 0.2)
        self.piyo = Creature(self, "piyo", 212, 162, 12, 1.4)
        for c in (self.puni, self.piyo):
            c.move_t = 1e9
            c.note_t = 1e9
            c.blink_t = self.rng.uniform(1.5, 4.0)

    def enter(self):
        pass

    def _cheer(self, hop=44.0):
        for c in (self.puni, self.piyo):
            c.happy = max(c.happy, 0.5)
            c.sq = min(1.2, c.sq + 0.3)
            if c.z <= 0.3:
                c.vz = hop

    def _add_block(self):
        if self.party_t > 0.0 or self.tumble_t > 0.0:
            self._burst_stars(120, 50, n=4, speed=36.0, colors=(YELLOW, WHITE, PINK, MINT))
            self.play(3, SND_SPARKLE)
            return
        if len(self.blocks) >= self.MAX_BLOCKS:
            self._burst_stars(120, 40, n=3, speed=30.0, colors=(YELLOW, WHITE, PINK, MINT))
            return
        i = len(self.blocks)
        fill, edge = self.COLORS[i % len(self.COLORS)]
        target = self.FLOOR_Y - self.BLOCK_H * i
        self.blocks.append({
            "i": i, "x": 120.0 + (i % 2) * 2.0 - 1.0,
            "y": target - 76.0, "vy": 0.0, "target": float(target),
            "fill": fill, "edge": edge, "sym": i % 5, "landed": False,
        })
        self.play(2, SND_NOTE_BASE + i)
        self._cheer(30.0)

    def _start_party(self):
        self.party_t = 1.35
        self._confetti(34)
        self._ring(120, 54, 8, 74, YELLOW, 0.5)
        self._ring(120, 54, 4, 56, WHITE, 0.45)
        self._burst_all(120, 30, n=14, speed=64.0, colors=(YELLOW, WHITE, PINK, MINT))
        self.queue(0.05, 3, SND_FANFARE)
        self._cheer(92.0)
        for c in (self.puni, self.piyo):
            c.happy = 1.6

    def _start_tumble(self):
        self.tumble_t = 0.95
        self.tumble = []
        for b in self.blocks:
            self.tumble.append({
                "x": b["x"], "y": b["y"],
                "vx": self.rng.uniform(-105.0, 105.0),
                "vy": self.rng.uniform(-170.0, -70.0),
                "fill": b["fill"], "edge": b["edge"], "sym": b["sym"],
            })
        self.blocks = []

    def update(self, dt, inp):
        if inp.pressed or inp.any_pressed:
            self._add_block()

        # falling blocks
        for b in self.blocks:
            if not b["landed"]:
                b["vy"] += 640.0 * dt
                b["y"] += b["vy"] * dt
                if b["y"] >= b["target"]:
                    b["y"] = b["target"]
                    if b["vy"] > 135.0:
                        b["vy"] = -b["vy"] * 0.26
                    else:
                        b["vy"] = 0.0
                        b["landed"] = True
                        self.landed += 1
                        self.play(3, SND_TOK)
                        self.wobble_v += 9.5
                        self._burst_stars(b["x"], b["y"], n=3, speed=26.0,
                                          colors=(YELLOW, WHITE, b["fill"]))
                        self._cheer(34.0)
                        if self.landed >= self.MAX_BLOCKS and not self.celebrated:
                            self.celebrated = True
                            self._start_party()

        # wobble spring
        self.wobble_v += (-150.0 * self.wobble - 7.0 * self.wobble_v) * dt
        self.wobble = clamp(self.wobble + self.wobble_v * dt, -1.6, 1.6)

        if self.party_t > 0.0:
            self.party_t -= dt
            if self.party_t <= 0.0:
                self._start_tumble()

        if self.tumble_t > 0.0:
            self.tumble_t -= dt
            for tb in self.tumble:
                tb["vy"] += 520.0 * dt
                tb["x"] += tb["vx"] * dt
                tb["y"] += tb["vy"] * dt
            if self.tumble_t <= 0.0:
                self.tumble = []
                self.blocks = []
                self.landed = 0
                self.celebrated = False
                self.wobble = 0.0
                self.wobble_v = 0.0

        for c in (self.puni, self.piyo):
            c.update(dt)
        self._update_particles(dt)

    def _draw_block(self, cx, bottom, fill, edge, sym):
        top = int(round(bottom)) - self.BLOCK_H
        left = int(round(cx)) - self.BLOCK_W // 2
        pyxel.rect(left - 1, top - 1, self.BLOCK_W + 2, self.BLOCK_H + 2, edge)
        pyxel.rect(left, top, self.BLOCK_W, self.BLOCK_H, fill)
        pyxel.rect(left + 3, top + 2, 5, 2, WHITE)
        pyxel.pset(left + 9, top + 2, WHITE)
        x = int(round(cx))
        y = top + 8
        if sym == 0:
            sparkle(x, y, WHITE, 3)
        elif sym == 1:
            draw_heart(x - 3, y - 2, WHITE)
        elif sym == 2:
            pyxel.circ(x - 6, y, 2, WHITE)
            pyxel.circ(x + 6, y, 2, WHITE)
            pyxel.circ(x, y + 1, 2, WHITE)
            pyxel.circ(x, y - 4, 2, WHITE)
        elif sym == 3:
            pyxel.line(x - 8, y + 3, x - 2, y - 3, WHITE)
            pyxel.line(x - 2, y - 3, x + 4, y + 3, WHITE)
            pyxel.line(x + 4, y + 3, x + 8, y, WHITE)
        else:
            pyxel.circ(x - 4, y, 2, WHITE)
            pyxel.circ(x + 4, y, 2, WHITE)
            pyxel.circ(x, y - 4, 2, WHITE)
            pyxel.circ(x, y + 4, 2, WHITE)
            pyxel.circ(x, y, 2, YELLOW)

    def draw(self):
        t = self.app.time
        draw_day_bg(t, self.clouds, FLOWERS, TUFTS)
        # wooden floor strip
        pyxel.rect(0, int(self.FLOOR_Y), WIDTH, HEIGHT - int(self.FLOOR_Y), BROWN)
        pyxel.rect(0, int(self.FLOOR_Y), WIDTH, 2, MAROON)
        for x in range(10, WIDTH, 38):
            pyxel.line(x, int(self.FLOOR_Y) + 2, x, HEIGHT, MAROON)
        pyxel.line(0, 165, WIDTH, 165, MAROON)

        # tower shadow
        if self.blocks:
            pyxel.elli(88, int(self.FLOOR_Y) - 4, 64, 8, MAROON)

        # blocks (bottom to top)
        for b in self.blocks:
            shear = int(round(self.wobble * (b["i"] + 1) * 0.55))
            bob = 0
            if self.party_t > 0.0 and b["landed"]:
                bob = int(round(math.sin(t * 13.0 + b["i"] * 0.9) * 2.0))
            self._draw_block(b["x"] + shear, b["y"] + bob, b["fill"], b["edge"], b["sym"])

        # star on top when the tower is complete
        if self.celebrated and self.party_t > 0.0 and self.blocks:
            top_y = int(round(self.blocks[-1]["target"])) - self.BLOCK_H - 7
            wob = int(round(math.sin(t * 12.0) * 2.0))
            sparkle(120 + int(round(self.wobble * 4.5)), top_y + wob, BROWN, 4)
            sparkle(120 + int(round(self.wobble * 4.5)), top_y - 1 + wob, YELLOW, 4)
            pyxel.pset(120 + int(round(self.wobble * 4.5)), top_y - 1 + wob, WHITE)

        # tumbling blocks
        for tb in self.tumble:
            self._draw_block(tb["x"], tb["y"], tb["fill"], tb["edge"], tb["sym"])

        for c in (self.puni, self.piyo):
            c.draw(BROWN)
        if self.party_t > 0.0:
            center = 120 + int(round(self.wobble * 4.5))
            for k in range(4):
                ang = t * 7.0 + k * 1.57
                sparkle(center + math.cos(ang) * 34, 36 + math.sin(ang) * 10,
                        YELLOW if k % 2 == 0 else WHITE, 2)
        self._draw_particles()


# ---------------------------------------------------------------------------
# Activity 6: MUSIC - five friendly taiko drums to bang on
# ---------------------------------------------------------------------------


class MusicActivity(Activity):
    DRUMS = ((PINK, CRIMSON), (YELLOW, BROWN), (MINT, TEAL), (SLATE, NAVY), (PURPLE, NAVY))
    XS = (36, 78, 120, 162, 204)
    DY = 128

    def setup(self):
        self.drums = []
        for i, (fill, edge) in enumerate(self.DRUMS):
            self.drums.append({
                "i": i, "x": float(self.XS[i]), "y": float(self.DY),
                "fill": fill, "edge": edge, "sq": 0.0, "sqv": 0.0,
                "happy": 0.0, "phase": self.rng.uniform(0.0, math.tau),
            })
        self.held_drum = None
        self.puni = Creature(self, "puni", 120, 58, 18, 0.5)
        self.puni.move_t = 1e9
        self.puni.note_t = 1e9
        brng = random.Random(773)
        self.wall_stars = [
            (brng.randrange(8, WIDTH - 8), brng.randrange(40, 100),
             brng.choice((1, 2, 3)), brng.uniform(0.0, math.tau))
            for _ in range(14)
        ]

    def enter(self):
        self.held_drum = None

    def _nearest_drum(self, px, py):
        best = 0
        bd = 1e18
        for d in self.drums:
            cy = d["y"] - max(0.0, d["sq"]) * 3.0
            dist = (px - d["x"]) ** 2 + (py - cy) ** 2
            if dist < bd:
                bd = dist
                best = d["i"]
        return best, math.sqrt(bd)

    def _hit(self, i):
        d = self.drums[i]
        d["sq"] = min(1.1, d["sq"] + 0.9)
        d["sqv"] = 0.0
        d["happy"] = 0.45
        x, y = d["x"], d["y"]
        self._ring(x, y, 16, 36, WHITE, 0.3)
        self._burst_all(x, y - 4, n=8, speed=52.0,
                        colors=(d["fill"], WHITE, YELLOW, MINT))
        self.play(2, SND_NOTE_BASE + i)
        self.play(3, SND_DRUM_BASE + i)
        p = self.puni
        p.sq = min(1.2, p.sq + 0.45)
        p.happy = max(p.happy, 0.55)
        if p.z <= 0.3:
            p.vz = 62.0
        self.emit_note(x + self.rng.uniform(-6, 6), y - 26,
                       self.rng.choice((WHITE, YELLOW, d["fill"])))

    def update(self, dt, inp):
        if inp.pressed:
            i, _dist = self._nearest_drum(inp.px, inp.py)
            self.held_drum = i
            self._hit(i)
        elif inp.held:
            i, dist = self._nearest_drum(inp.px, inp.py)
            if dist <= 34.0:
                if i != self.held_drum:
                    self.held_drum = i
                    self._hit(i)
            else:
                self.held_drum = None
        else:
            self.held_drum = None

        if inp.any_pressed:
            self._hit(self.rng.randrange(len(self.drums)))

        for d in self.drums:
            d["sqv"] += (-200.0 * d["sq"] - 11.0 * d["sqv"]) * dt
            d["sq"] += d["sqv"] * dt
            d["sq"] = clamp(d["sq"], -0.45, 1.1)
            if d["happy"] > 0.0:
                d["happy"] -= dt
        self.puni.update(dt)
        self._update_particles(dt)

    def _draw_bg(self):
        t = self.app.time
        pyxel.rect(0, 0, WIDTH, HEIGHT, PURPLE)
        for sx, sy, kind, ph in self.wall_stars:
            if kind == 1:
                pyxel.pset(sx, sy, BLUE)
            elif kind == 2 and math.sin(t * 2.0 + ph) > 0.2:
                sparkle(sx, sy, SLATE, 1)
            else:
                pyxel.pset(sx, sy, MAROON)
        # glowing arch behind the mascot
        for r in (54, 46, 38):
            pyxel.circb(120, 66, r, MAROON if r != 46 else PURPLE)
        # bunting strings and flags
        for x0, y0, x1, y1 in ((0, 24, 120, 34), (120, 34, 240, 24)):
            x = x0
            while x < x1:
                nx = min(x + 6, x1)
                yy0 = y0 + (y1 - y0) * (x - x0) / max(1, x1 - x0)
                yy1 = y0 + (y1 - y0) * (nx - x0) / max(1, x1 - x0)
                pyxel.line(x, int(yy0), nx, int(yy1), BROWN)
                x = nx
        flag_cols = (PINK, YELLOW, MINT, CREAM, SLATE)
        for i, x in enumerate(range(8, WIDTH - 6, 16)):
            yb = 24 + int(round((120 - abs(120 - x)) / 12.0))
            pyxel.tri(x - 5, yb + 1, x + 5, yb + 1, x, yb + 11,
                      flag_cols[i % len(flag_cols)])
        # stage floor
        pyxel.rect(0, 150, WIDTH, 30, MAROON)
        pyxel.rect(0, 150, WIDTH, 3, BROWN)
        pyxel.rect(0, 153, WIDTH, 2, NAVY)
        for i, x in enumerate(range(10, WIDTH, 18)):
            on = (i + self.app.frame // 8) % 2 == 0
            pyxel.circ(x, 151, 2, YELLOW if on else CREAM)
            pyxel.pset(x, 151, WHITE if on else CREAM)

    def _draw_drum(self, d, t):
        x = int(round(d["x"]))
        y = int(round(d["y"] - max(0.0, d["sq"]) * 4.0 + math.sin(t * 2.0 + d["phase"]) * 1.0))
        rx = int(round(19 * (1.0 + 0.13 * d["sq"])))
        ry = int(round(19 * (1.0 - 0.10 * d["sq"])))
        pyxel.elli(x - 20, 146, 40, 7, MAROON)
        # barrel / rim
        pyxel.elli(x - rx - 2, y - ry - 2, rx * 2 + 4, ry * 2 + 4, NAVY)
        pyxel.elli(x - rx, y - ry, rx * 2, ry * 2, d["edge"])
        pyxel.elli(x - rx + 2, y - ry + 2, rx * 2 - 4, ry * 2 - 4, d["fill"])
        # studs around the rim
        for k in range(8):
            ang = k * math.tau / 8.0 + 0.3
            pyxel.pset(x + int(math.cos(ang) * (rx - 4)),
                       y + int(math.sin(ang) * (ry - 4)), YELLOW)
        # drum head
        hx, hy = max(8, int(rx * 0.66)), max(8, int(ry * 0.66))
        pyxel.elli(x - hx, y - hy - 2, hx * 2, hy * 2, BROWN)
        pyxel.elli(x - hx + 1, y - hy - 1, hx * 2 - 2, hy * 2 - 2, CREAM)
        # face on the drum head
        happy = d["happy"] > 0.0
        for sx in (-1, 1):
            ex = x + sx * max(3, hx // 3)
            ey = y - 4
            if happy:
                pyxel.line(ex - 2, ey + 1, ex, ey - 1, NAVY)
                pyxel.line(ex, ey - 1, ex + 2, ey + 1, NAVY)
            else:
                pyxel.circ(ex, ey, 1, NAVY)
        pyxel.circ(x - hx + 2, y - 1, 2, PINK)
        pyxel.circ(x + hx - 3, y - 1, 2, PINK)
        if happy:
            pyxel.elli(x - 3, y - 1, 6, 4, NAVY)
        else:
            pyxel.line(x - 2, y, x, y + 2, NAVY)
            pyxel.line(x, y + 2, x + 2, y, NAVY)
        # sparkle on the rim when just hit
        if d["happy"] > 0.15:
            sparkle(x - rx + 2, y - ry + 1, WHITE, 1)

    def draw(self):
        t = self.app.time
        self._draw_bg()
        # mascot on a little cloud pedestal
        pyxel.elli(96, 78, 48, 8, MAROON)
        self.puni.draw(MAROON)
        for d in self.drums:
            self._draw_drum(d, t)
        self._draw_particles()


# ---------------------------------------------------------------------------
# Menu: six big picture cards
# ---------------------------------------------------------------------------


class MenuActivity(Activity):
    TILE_W, TILE_H = 66, 62
    XS = (12, 87, 162)
    YS = (36, 104)
    TILES = (
        ("POKE", 1, PINK, CRIMSON),
        ("BALLOONS", 2, YELLOW, BROWN),
        ("SCRIBBLE", 3, MINT, TEAL),
        ("BUBBLES", 4, SLATE, NAVY),
        ("BLOCKS", 5, YELLOW, MAROON),
        ("MUSIC", 6, PURPLE, NAVY),
    )

    def setup(self):
        self.sel = 0
        self.clouds = DEFAULT_CLOUDS
        self.enter_t = 0.0

    def enter(self):
        self.enter_t = 0.0

    def _tile_xy(self, i):
        return self.XS[i % 3], self.YS[i // 3]

    def _hit_tile(self, px, py):
        for i in range(len(self.TILES)):
            x, y = self._tile_xy(i)
            if x - 2 <= px <= x + self.TILE_W + 2 and y - 2 <= py <= y + self.TILE_H + 2:
                return i
        return None

    def _open(self, i):
        self.sel = i
        self.play(3, SND_SPARKLE)
        self.app.open_scene(self.TILES[i][1])

    def update(self, dt, inp):
        self.enter_t += dt
        if inp.pressed:
            i = self._hit_tile(inp.px, inp.py)
            if i is not None:
                self._open(i)
                return
            self._ring(inp.px, inp.py, 2, 10, WHITE, 0.25)

        moved = False
        col, row = self.sel % 3, self.sel // 3
        if inp.left_p:
            col = (col - 1) % 3
            moved = True
        elif inp.right_p:
            col = (col + 1) % 3
            moved = True
        elif inp.up_p:
            row = (row - 1) % 2
            moved = True
        elif inp.down_p:
            row = (row + 1) % 2
            moved = True
        if moved:
            new_i = row * 3 + col
            if new_i != self.sel:
                self.sel = new_i
                self.play(2, SND_NOTE_BASE + self.sel)
            return
        if inp.confirm_p:
            self._open(self.sel)
        self._update_particles(dt)

    # ---- picture cards ----------------------------------------------------
    def _icon_poke(self, cx, cy, t):
        pyxel.circ(cx, cy + 1, 14, CRIMSON)
        pyxel.circ(cx, cy + 1, 12, PINK)
        pyxel.elli(cx - 5, cy + 4, 11, 7, CREAM)
        pyxel.line(cx, cy - 11, cx - 3, cy - 15, CRIMSON)
        pyxel.circ(cx - 4, cy - 15, 2, CRIMSON)
        for sx in (-1, 1):
            pyxel.circ(cx + sx * 5, cy - 1, 2, NAVY)
            pyxel.pset(cx + sx * 5 - 1, cy - 2, WHITE)
        pyxel.line(cx - 4, cy + 4, cx - 2, cy + 6, NAVY)
        pyxel.line(cx - 2, cy + 6, cx, cy + 4, NAVY)
        pyxel.line(cx, cy + 4, cx + 2, cy + 6, NAVY)
        pyxel.line(cx + 2, cy + 6, cx + 4, cy + 4, NAVY)
        # a little flower tucked on top
        fx, fy = cx - 8, cy - 9
        for ox, oy in ((0, -3), (3, -1), (2, 2), (-2, 2), (-3, -1)):
            pyxel.circ(fx + ox, fy + oy, 2, WHITE)
        pyxel.circ(fx, fy, 2, YELLOW)
        sparkle(cx + 13, cy - 8, YELLOW, 2)

    def _icon_balloon(self, cx, cy, bx, by, r, fill, edge):
        pyxel.elli(bx - r, by - int(r * 1.15), r * 2, int(r * 2.3), edge)
        pyxel.elli(bx - r + 1, by - int(r * 1.15) + 1, r * 2 - 2, int(r * 2.3) - 2, fill)
        pyxel.circ(bx - r // 3, by - r // 2, max(1, r // 4), WHITE)
        pyxel.tri(bx - 2, by + int(r * 1.15), bx + 2, by + int(r * 1.15), bx, by + int(r * 1.15) + 3, edge)
        pyxel.line(bx, by + int(r * 1.15) + 3, bx + 1, by + int(r * 1.5) + 2, SLATE)

    def _icon_balloons(self, cx, cy, t):
        sw = int(round(math.sin(t * 2.0) * 1.5))
        self._icon_balloon(cx, cy, cx - 8 + sw, cy - 2, 6, MINT, TEAL)
        self._icon_balloon(cx, cy, cx + 8 - sw, cy - 4, 6, YELLOW, BROWN)
        self._icon_balloon(cx, cy, cx + 0 + sw, cy + 2, 6, PINK, CRIMSON)

    def _icon_scribble(self, cx, cy, t):
        pyxel.rect(cx - 15, cy - 10, 30, 21, SLATE)
        pyxel.rect(cx - 13, cy - 9, 26, 19, WHITE)
        cols = (CRIMSON, YELLOW, TEAL, BLUE, PURPLE)
        for k, col in enumerate(cols):
            pts = []
            for i in range(9):
                xx = cx - 11 + i * 2.6
                yy = cy + 5 - k * 2.6 + math.sin(i * 1.3 + k + t * 1.5) * 1.6
                pts.append((int(round(xx)), int(round(yy))))
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                pyxel.line(x0, y0, x1, y1, col)
        # a stubby crayon lying across the corner
        pyxel.rect(cx + 8, cy + 2, 12, 5, BLUE)
        pyxel.rect(cx + 18, cy + 2, 3, 5, CRIMSON)
        pyxel.pset(cx + 10, cy + 3, WHITE)
        pyxel.line(cx + 8, cy + 2, cx + 5, cy + 4, BLUE)

    def _icon_bubbles(self, cx, cy, t):
        # long bunny ears
        for sx in (-1, 1):
            ex = cx + sx * 6
            pyxel.elli(ex - 4, cy - 18, 8, 15, SLATE)
            pyxel.elli(ex - 3, cy - 17, 6, 13, WHITE)
            pyxel.elli(ex - 1, cy - 14, 3, 8, PINK)
        pyxel.elli(cx - 14, cy - 4, 28, 22, SLATE)
        pyxel.elli(cx - 12, cy - 2, 24, 18, WHITE)
        for sx in (-1, 1):
            pyxel.circ(cx + sx * 5, cy + 3, 2, NAVY)
            pyxel.pset(cx + sx * 5 - 1, cy + 2, WHITE)
        pyxel.circ(cx - 8, cy + 8, 2, PINK)
        pyxel.circ(cx + 8, cy + 8, 2, PINK)
        pyxel.elli(cx - 2, cy + 6, 4, 3, PINK)
        pyxel.line(cx, cy + 9, cx - 2, cy + 11, NAVY)
        pyxel.line(cx, cy + 9, cx + 2, cy + 11, NAVY)
        bump = int(round(math.sin(t * 3.0) * 1.5))
        draw_bubble(cx - 14, cy - 9 + bump, 4, WHITE, SLATE)
        draw_bubble(cx + 14, cy - 10 - bump, 5, WHITE, SLATE)
        draw_bubble(cx + 15, cy + 5 + bump, 3, WHITE, SLATE)
        draw_bubble(cx - 15, cy + 4 - bump, 2, WHITE, SLATE)

    def _block_icon(self, cx, cy, fill, edge, sym):
        pyxel.rect(cx - 11, cy - 4, 24, 10, edge)
        pyxel.rect(cx - 10, cy - 3, 22, 8, fill)
        if sym == 0:
            sparkle(cx + 1, cy + 1, WHITE, 2)
        elif sym == 1:
            draw_heart(cx - 1, cy - 1, WHITE)
        else:
            pyxel.circ(cx - 5, cy + 1, 2, WHITE)
            pyxel.circ(cx + 5, cy + 1, 2, WHITE)

    def _icon_blocks(self, cx, cy, t):
        wob = int(round(math.sin(t * 3.0) * 1.5))
        self._block_icon(cx + wob, cy + 8, PINK, CRIMSON, 1)
        self._block_icon(cx - wob // 2, cy - 3, YELLOW, BROWN, 2)
        self._block_icon(cx + wob, cy - 14, MINT, TEAL, 0)
        sparkle(cx + 18, cy - 16, YELLOW, 2)
        sparkle(cx - 17, cy - 5, WHITE, 1)

    def _icon_music(self, cx, cy, t):
        # a jolly pink drum
        bx, by = cx - 3, cy + 3 + int(round(math.sin(t * 4.0) * 1.0))
        pyxel.circ(bx, by, 13, NAVY)
        pyxel.circ(bx, by, 11, CRIMSON)
        for k in range(6):
            ang = k * math.tau / 6.0 + 0.4
            pyxel.pset(bx + int(math.cos(ang) * 12), by + int(math.sin(ang) * 12), YELLOW)
        pyxel.circ(bx, by - 1, 8, BROWN)
        pyxel.circ(bx, by - 2, 7, CREAM)
        pyxel.circ(bx - 3, by - 3, 1, NAVY)
        pyxel.circ(bx + 3, by - 3, 1, NAVY)
        pyxel.line(bx - 2, by, bx, by + 2, NAVY)
        pyxel.line(bx, by + 2, bx + 2, by, NAVY)
        pyxel.circ(bx - 5, by, 1, PINK)
        pyxel.circ(bx + 5, by, 1, PINK)
        # floating notes
        draw_note(cx + 10, cy - 6, WHITE)
        draw_note(cx + 15, cy + 2, YELLOW)
        sparkle(cx - 13, cy - 9, WHITE, 1)

    def _draw_tile(self, i, t):
        label, scene_idx, fill, edge = self.TILES[i]
        x, y = self._tile_xy(i)
        bob = int(round(math.sin(t * 2.2 + i * 0.9) * 1.2))
        if i == self.sel:
            bob -= 3
            pulse = (self.app.frame // 6) % 2
            pyxel.rectb(x - 4 - pulse, y - 4 - pulse + bob, self.TILE_W + 8 + pulse * 2,
                        self.TILE_H + 8 + pulse * 2, YELLOW)
            pyxel.rectb(x - 5 - pulse, y - 5 - pulse + bob, self.TILE_W + 10 + pulse * 2,
                        self.TILE_H + 10 + pulse * 2, WHITE)
        pyxel.rect(x + 3, y + 4 + bob, self.TILE_W, self.TILE_H, BROWN)
        pyxel.rect(x, y + bob, self.TILE_W, self.TILE_H, edge)
        pyxel.rect(x + 2, y + 2 + bob, self.TILE_W - 4, self.TILE_H - 4, CREAM)
        pyxel.rect(x + 2, y + 2 + bob, self.TILE_W - 4, 4, fill)
        cx, cy = x + self.TILE_W // 2, y + 29 + bob
        if i == 0:
            self._icon_poke(cx, cy, t)
        elif i == 1:
            self._icon_balloons(cx, cy, t)
        elif i == 2:
            self._icon_scribble(cx, cy, t)
        elif i == 3:
            self._icon_bubbles(cx, cy, t)
        elif i == 4:
            self._icon_blocks(cx, cy, t)
        else:
            self._icon_music(cx, cy, t)
        # label
        lx = x + self.TILE_W // 2 - len(label) * 2
        pyxel.text(lx, y + 48 + bob, label, edge)

    def draw(self):
        t = self.app.time
        draw_day_bg(t, self.clouds, FLOWERS, TUFTS)
        # logo
        self.app.big_text("PUNI PLAYROOM", 120, 16, YELLOW, scale=2, shadow=BROWN)
        sparkle(60, 15, YELLOW if (self.app.frame // 6) % 2 == 0 else WHITE, 2)
        sparkle(180, 15, YELLOW if (self.app.frame // 6 + 1) % 2 == 0 else WHITE, 2)
        for i in range(len(self.TILES)):
            self._draw_tile(i, t)
        msg = "TAP A PICTURE!   ARROWS + ENTER"
        pyxel.text(WIDTH // 2 - len(msg) * 2 + 1, 172, msg, CREAM)
        pyxel.text(WIDTH // 2 - len(msg) * 2, 171, msg, BROWN)
        self._draw_particles()


# ---------------------------------------------------------------------------
# Input, main application and entry point
# ---------------------------------------------------------------------------


class Inp:
    __slots__ = ("px", "py", "pressed", "held", "any_pressed", "esc_p",
                 "left_p", "right_p", "up_p", "down_p", "confirm_p")

    def __init__(self, px=0.0, py=0.0, pressed=False, held=False,
                 any_pressed=False, esc_p=False, left_p=False, right_p=False,
                 up_p=False, down_p=False, confirm_p=False):
        self.px, self.py = px, py
        self.pressed, self.held = pressed, held
        self.any_pressed = any_pressed
        self.esc_p = esc_p
        self.left_p, self.right_p, self.up_p, self.down_p = left_p, right_p, up_p, down_p
        self.confirm_p = confirm_p


class App:
    def __init__(self):
        self._setup_sprites()
        self._setup_audio()
        self.rng = random.Random()
        self.time = 0.0
        self.frame = 0
        self.sfx_q = []
        # Swallow the stray click that dismisses the web runtime's start prompt
        # (on touch screens that same tap can arrive on the canvas).
        self.lock_t = 0.45

        self.menu = MenuActivity(self)
        self.scenes = [
            self.menu,
            PokeActivity(self),
            BalloonActivity(self),
            ScribbleActivity(self),
            WashActivity(self),
            BlocksActivity(self),
            MusicActivity(self),
        ]
        self.scene_index = 0
        self.scene = self.menu

        try:
            pyxel.playm(0, loop=True)
        except Exception:  # pragma: no cover
            pass

    # ------------------------------------------------------------- setup ----

    def _setup_sprites(self):
        img = pyxel.images[0]
        img.cls(0)
        SPR.clear()
        for name, rows in (("hand", HAND_SPRITE),):
            w, h = len(rows[0]), len(rows)
            for dy, row in enumerate(rows):
                for dx, ch in enumerate(row):
                    if ch != ".":
                        img.pset(dx, dy, int(ch, 16))
            SPR[name] = (0, 0, w, h)

    def _setup_audio(self):
        # -- gentle background loop: soft toy-piano tune + bouncy bass ------
        lead = (
            "T110 Q62 @2 V50 O4 "
            "E8 G8 >C8 <G8 E8 G8 >C8 R8 < "
            "C8 E8 A8 E8 C8 E8 A8 R8 "
            "F8 A8 >C8 <A8 F8 A8 >C8 R8 < "
            "D8 G8 B8 G8 D8 G8 B8 R8 "
            "E8 G8 >C8 <G8 E8 G8 >C8 R8 < "
            "C8 E8 A8 E8 C8 E8 A8 R8 "
            "D8 F8 A8 F8 D8 F8 A8 R8 "
            "D8 G8 B8 G8 D8 G8 B8 D8"
        )
        bass = (
            "T110 Q68 @0 V80 O3 "
            "C8 R8 G8 R8 C8 R8 G8 R8 "
            "A8 R8 E8 R8 A8 R8 E8 R8 "
            "F8 R8 C8 R8 F8 R8 C8 R8 "
            "G8 R8 D8 R8 G8 R8 D8 R8 "
            "C8 R8 G8 R8 C8 R8 G8 R8 "
            "A8 R8 E8 R8 A8 R8 E8 R8 "
            "D8 R8 A8 R8 D8 R8 A8 R8 "
            "G8 R8 D8 R8 G8 R8 D8 R8"
        )
        pyxel.sounds[BGM_LEAD].mml(lead)
        pyxel.sounds[BGM_BASS].mml(bass)
        pyxel.musics[0].set([BGM_LEAD], [BGM_BASS])

        # -- eight ascending notes in C major pentatonic --------------------
        notes = ("C", "D", "E", "G", "A", "C", "D", "E")
        for i, (note, octv) in enumerate(zip(notes, (4, 4, 4, 4, 4, 5, 5, 5))):
            mml = "T220 Q78 @2 V80 O%d @ENV1{127,3,110,10,60,16,0} %s4" % (octv, note)
            pyxel.sounds[SND_NOTE_BASE + i].mml(mml)

        # -- cute little voices and jingles ---------------------------------
        sfx = {
            SND_VOICE_BASE + 0: "T300 Q85 @2 V95 O4 @GLI1{300,8} C16 E8",          # puni
            SND_VOICE_BASE + 1: "T240 Q80 @1 V92 O3 @ENV1{127,3,100,7,70,10,0} C16 G16 C8",  # kero
            SND_VOICE_BASE + 2: "T420 Q80 @2 V92 O5 E16 >C16< E16 >C16<",         # piyo
            SND_VOICE_BASE + 3: "T320 Q80 @0 V105 O5 G16 >C8<",                    # usa
            SND_VOICE_BASE + 4: "T220 Q80 @0 V105 O2 @ENV1{127,3,105,8,60,12,0} F8 C16 F8",  # kuma
            SND_VOICE_BASE + 5: "T300 Q82 @1 V95 O5 @GLI1{450,9} E16 G8",          # pen
            SND_POP: "T300 Q85 @3 V90 O2 @ENV1{127,2,75,6,0} C8",
            SND_LEVEL: "T330 Q85 @2 V98 O5 E16 G16 >C8<",
            SND_FANFARE: "T250 Q88 @1 V100 O4 @ENV1{127,2,112,6,85,10,0} C8 E8 G8 >C8 <G8 >C8 E16 G16 >C4<",
            SND_BALLOON: "T330 Q90 @1 V100 O5 @GLI1{500,6} A16 R16 @3 V95 O2 C16",
            SND_CLEAN: "T360 Q85 @2 V95 O5 E16 G16 >C16< E16 G8",
            SND_SPARKLE: "T520 Q80 @2 V90 O6 C16 E16 G16 >C8<",
            SND_DRUM_BASE + 0: "T320 Q80 @0 V115 O2 @ENV1{127,3,120,10,45,12,0} G8 @3 V75 O1 C16",
            SND_DRUM_BASE + 1: "T320 Q80 @0 V115 O2 @ENV1{127,3,120,10,45,12,0} A8 @3 V75 O1 C16",
            SND_DRUM_BASE + 2: "T320 Q80 @0 V115 O2 @ENV1{127,3,120,10,45,12,0} B8 @3 V75 O1 C16",
            SND_DRUM_BASE + 3: "T320 Q80 @0 V115 O3 @ENV1{127,3,120,10,45,12,0} C8 @3 V75 O1 C16",
            SND_DRUM_BASE + 4: "T320 Q80 @0 V115 O3 @ENV1{127,3,120,10,45,12,0} D8 @3 V75 O1 C16",
            SND_TOK: "T320 Q80 @0 V105 O3 @ENV1{127,2,100,5,45,6,0} G8 @3 V70 O2 C16",
        }
        for idx, mml in sfx.items():
            pyxel.sounds[idx].mml(mml)

    # ----------------------------------------------------------------- audio

    def _play(self, ch, idx):
        try:
            pyxel.play(ch, idx)
        except Exception:  # pragma: no cover
            pass

    def queue_sfx(self, delay, ch, idx):
        self.sfx_q.append([delay, ch, idx])

    def _update_sfx_q(self):
        if not self.sfx_q:
            return
        for item in self.sfx_q:
            item[0] -= DT
        ready = [item for item in self.sfx_q if item[0] <= 0.0]
        self.sfx_q = [item for item in self.sfx_q if item[0] > 0.0]
        for _, ch, idx in ready:
            self._play(ch, idx)

    # ----------------------------------------------------------------- input

    def _read_input(self):
        try:
            px = float(pyxel.btnv(pyxel.MOUSE_POS_X))
            py = float(pyxel.btnv(pyxel.MOUSE_POS_Y))
        except Exception:  # pragma: no cover
            px, py = 0.0, 0.0
        pressed = bool(pyxel.btnp(pyxel.MOUSE_BUTTON_LEFT))
        held = bool(pyxel.btn(pyxel.MOUSE_BUTTON_LEFT))

        any_pressed = False
        for key in ANY_KEYS:
            if pyxel.btnp(key):
                any_pressed = True
                break

        esc_p = bool(pyxel.btnp(pyxel.KEY_ESCAPE))
        left_p = bool(pyxel.btnp(pyxel.KEY_LEFT) or pyxel.btnp(pyxel.GAMEPAD1_BUTTON_DPAD_LEFT))
        right_p = bool(pyxel.btnp(pyxel.KEY_RIGHT) or pyxel.btnp(pyxel.GAMEPAD1_BUTTON_DPAD_RIGHT))
        up_p = bool(pyxel.btnp(pyxel.KEY_UP) or pyxel.btnp(pyxel.GAMEPAD1_BUTTON_DPAD_UP))
        down_p = bool(pyxel.btnp(pyxel.KEY_DOWN) or pyxel.btnp(pyxel.GAMEPAD1_BUTTON_DPAD_DOWN))
        confirm_p = bool(
            pyxel.btnp(pyxel.KEY_SPACE) or pyxel.btnp(pyxel.KEY_RETURN)
            or pyxel.btnp(pyxel.KEY_Z) or pyxel.btnp(pyxel.KEY_A)
            or pyxel.btnp(pyxel.GAMEPAD1_BUTTON_A) or pyxel.btnp(pyxel.GAMEPAD1_BUTTON_START)
        )
        return Inp(px, py, pressed, held, any_pressed, esc_p,
                   left_p, right_p, up_p, down_p, confirm_p)

    # -------------------------------------------------------------- scenes

    def open_scene(self, index):
        if index == self.scene_index:
            return
        self.scene_index = index
        self.scene = self.scenes[index]
        self.sfx_q = []
        self.scene.enter()

    # -------------------------------------------------------------- update

    def update(self):
        self.frame += 1
        self.time += DT
        self._update_sfx_q()
        inp = self._read_input()

        if self.lock_t > 0.0:
            self.lock_t = max(0.0, self.lock_t - DT)
            self.scene.update(DT, Inp())
            return

        if inp.esc_p:
            if self.scene_index == 0:
                pyxel.quit()
            else:
                self.open_scene(0)
            return

        if self.scene_index != 0 and inp.pressed:
            if (inp.px - HOME_X) ** 2 + (inp.py - HOME_Y) ** 2 <= HOME_HIT ** 2:
                self._play(3, SND_POP)
                self.open_scene(0)
                return

        self.scene.update(DT, inp)

    # --------------------------------------------------------------- drawing

    def big_text(self, text, cx, cy, color, scale=3, shadow=None):
        w = len(text) * 4
        h = 6
        x = int(round(cx - w / 2.0))
        y = int(round(cy - h / 2.0))
        img = pyxel.images[2]
        if shadow is not None:
            img.cls(0)
            img.text(0, 0, text, shadow)
            pyxel.blt(x + 1, y + 2, img, 0, 0, w, h, 0, scale=scale)
        img.cls(0)
        img.text(0, 0, text, color)
        pyxel.blt(x, y, img, 0, 0, w, h, 0, scale=scale)

    def draw(self):
        self.scene.draw()
        if self.scene_index != 0:
            draw_home_icon(HOME_X, HOME_Y)


# Every key / pad button that counts as "any button" in the activities.
# Escape is deliberately not included: it is the parent's way back / out.
ANY_KEYS = (
    tuple(getattr(pyxel, "KEY_" + ch) for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ")
    + tuple(getattr(pyxel, "KEY_" + ch) for ch in "0123456789")
    + (
        pyxel.KEY_SPACE, pyxel.KEY_RETURN, pyxel.KEY_UP, pyxel.KEY_DOWN,
        pyxel.KEY_LEFT, pyxel.KEY_RIGHT,
        pyxel.GAMEPAD1_BUTTON_A, pyxel.GAMEPAD1_BUTTON_B,
        pyxel.GAMEPAD1_BUTTON_X, pyxel.GAMEPAD1_BUTTON_Y,
        pyxel.GAMEPAD1_BUTTON_BACK, pyxel.GAMEPAD1_BUTTON_START,
        pyxel.GAMEPAD1_BUTTON_DPAD_UP, pyxel.GAMEPAD1_BUTTON_DPAD_DOWN,
        pyxel.GAMEPAD1_BUTTON_DPAD_LEFT, pyxel.GAMEPAD1_BUTTON_DPAD_RIGHT,
    )
)


def main():
    pyxel.init(WIDTH, HEIGHT, title="PUNI PLAYROOM", fps=FPS, quit_key=pyxel.KEY_NONE)
    app = App()
    pyxel.run(app.update, app.draw)


if __name__ == "__main__":
    main()
