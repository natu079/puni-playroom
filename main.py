"""PUNI PLAYROOM - a gentle mini-game collection for little kids, made with Pyxel.

Twelve no-fail activities starring the PUNI PUNI friends, on two pages
of big picture cards:
  * POKE     - squish the six friends, collect flowers, bows and crowns
  * BALLOONS - pop floating balloons
  * SCRIBBLE - scribble rainbow crayon lines and magic stamps
  * BUBBLES  - wipe the mud off a big bunny with soap bubbles
  * BLOCKS   - stack a wobbling tower of blocks and watch it tumble
  * MUSIC    - bang five friendly taiko drums
  * PEEKABOO - three friends hide in the bushes and pop out to say hello
  * COLORING - paint a big smiling flower with rainbow colours
  * MOLE     - bonk friendly moles as they pop up from five holes
  * TARGET   - throw soft balls at a bobbing, smiling bullseye
  * AQUARIUM - sprinkle food and feed five happy fish
  * DRIVE    - hop along the road in a little car and catch stars

Every activity works with a finger / mouse, and also with any key or pad
button, so a 2-year-old cannot really get it wrong. Nothing to read, no
timers, no losing, and a big house button (or Esc) always goes back to the
picture menu.

The menu is a touch-first deck of big picture cards: swipe or flick left and
right to flip through the twelve games (or tap the big round arrows), tap the
centred card to play.  A friendly iris wipe carries the card's colour into
the activity and back home again, so the change of screen is easy to follow
for very young children.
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

HOME_X, HOME_Y, HOME_R = 20, 20, 14
HOME_HIT = 20.0
# The eraser sits a little further in from the corner so the browser's
# fullscreen button (HTML, top-right) never sits on top of it.
CLEAR_X, CLEAR_Y = WIDTH - 34, 20
CLEAR_HIT = 20.0
# Full-screen transitions: an iris grows over the old scene, then shrinks
# away from the new one.  RMAX covers the farthest corner from any origin.
WIPE_GROW = 0.12
WIPE_SHRINK = 0.17
WIPE_RMAX = 300.0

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
SND_PEEK = 26
SND_BOING = 27
SND_TOOT = 28
SND_MUNCH = 29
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


def sparkle(cx, cy, col, r=2, g=None):
    g = pyxel if g is None else g
    cx, cy = int(round(cx)), int(round(cy))
    g.pset(cx, cy, col)
    for d in range(1, r + 1):
        g.pset(cx - d, cy, col)
        g.pset(cx + d, cy, col)
        g.pset(cx, cy - d, col)
        g.pset(cx, cy + d, col)


def draw_heart(x, y, col, hi_col=None, g=None):
    g = pyxel if g is None else g
    x, y = int(round(x)), int(round(y))
    g.pset(x + 1, y, col)
    g.pset(x + 3, y, col)
    g.rect(x, y + 1, 5, 2, col)
    g.rect(x + 1, y + 3, 3, 1, col)
    g.pset(x + 2, y + 4, col)
    if hi_col is not None:
        g.pset(x + 1, y + 1, hi_col)


def draw_note(cx, cy, col, g=None):
    g = pyxel if g is None else g
    cx, cy = int(round(cx)), int(round(cy))
    g.rect(cx, cy - 5, 1, 5, col)
    g.rect(cx - 2, cy - 1, 3, 2, col)
    g.rect(cx - 3, cy, 2, 1, col)
    g.pset(cx + 1, cy - 6, col)
    g.pset(cx + 2, cy - 5, col)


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


def draw_bubble(x, y, r, col=WHITE, hi=SLATE, g=None):
    """Small decorative soap bubble."""
    g = pyxel if g is None else g
    x, y, r = int(round(x)), int(round(y)), int(r)
    if r <= 1:
        g.pset(x, y, col)
        return
    g.circb(x, y, r, col)
    g.pset(x - r + 1, y - r + 1, hi)
    g.pset(x - r + 2, y - r, hi)
    if r >= 3:
        g.pset(x + r - 1, y + r - 1, hi)


def draw_home_icon(cx, cy):
    """Big round house button, drawn on top of every activity."""
    pyxel.circ(cx, cy, HOME_R, CREAM)
    pyxel.circb(cx, cy, HOME_R, BROWN)
    pyxel.circb(cx, cy, HOME_R - 1, BROWN)
    # roof + walls + door, scaled up for small fingers and eyes
    pyxel.tri(cx - 9, cy + 1, cx, cy - 9, cx + 9, cy + 1, CRIMSON)
    pyxel.rect(cx - 7, cy + 1, 14, 9, WHITE)
    pyxel.rect(cx - 7, cy + 1, 14, 2, MAROON)
    pyxel.rect(cx - 2, cy + 3, 4, 7, BROWN)
    pyxel.pset(cx + 1, cy + 6, YELLOW)
    pyxel.pset(cx, cy - 4, YELLOW)


def draw_clear_icon(cx, cy):
    """Big round 'magic eraser' button for the scribble activity."""
    pyxel.circ(cx, cy, HOME_R, CREAM)
    pyxel.circb(cx, cy, HOME_R, BROWN)
    pyxel.circb(cx, cy, HOME_R - 1, BROWN)
    # a chunky pink eraser with sparkles
    pyxel.rect(cx - 8, cy - 3, 15, 8, PINK)
    pyxel.rectb(cx - 8, cy - 3, 15, 8, CRIMSON)
    pyxel.rect(cx - 6, cy + 1, 9, 3, WHITE)
    sparkle(cx + 6, cy - 8, YELLOW, 1)
    sparkle(cx - 7, cy - 8, WHITE, 1)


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
        if inp.pressed and (px - CLEAR_X) ** 2 + (py - CLEAR_Y) ** 2 <= CLEAR_HIT ** 2:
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
        for x, y in ((62, 12), (128, 10), (170, 14)):
            pyxel.elli(x, y, 6, 3, WHITE)
            pyxel.elli(x + 2, y - 2, 5, 3, WHITE)
        sparkle(188, 12, WHITE, 1)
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
# Small picture helpers shared by the newer activities
# ---------------------------------------------------------------------------


def draw_star(cx, cy, r, col, hi=WHITE, g=None):
    """A chunky twinkling star."""
    g = pyxel if g is None else g
    cx, cy = int(round(cx)), int(round(cy))
    sparkle(cx, cy, col, r, g=g)
    d1 = max(1, r // 2)
    d2 = max(1, r - 2)
    for sx in (-1, 1):
        for sy in (-1, 1):
            g.pset(cx + sx * d1, cy + sy * d2, col)
            g.pset(cx + sx * d2, cy + sy * d1, col)
    if hi is not None:
        g.pset(cx, cy, hi)


def draw_star_row(cx, cy, n, filled, empty_col=NAVY, gap=12):
    """A little row of progress stars (no numbers, no words)."""
    x0 = cx - (n - 1) * gap / 2.0
    for i in range(n):
        x = int(round(x0 + i * gap))
        if i < filled:
            draw_star(x, cy, 4, YELLOW, WHITE)
        else:
            pyxel.circb(x, cy, 3, empty_col)
            pyxel.pset(x, cy, empty_col)


def draw_butterfly(x, y, wing, dot, flap):
    """A tiny two-wing butterfly; flap is 0..1."""
    x, y = int(round(x)), int(round(y))
    w = max(2, int(round(2 + 4 * clamp(flap, 0.0, 1.0))))
    pyxel.elli(x - w - 1, y - 5, w, 5, wing)
    pyxel.elli(x + 1, y - 5, w, 5, wing)
    pyxel.elli(x - w, y, w, 4, wing)
    pyxel.elli(x, y, w, 4, wing)
    pyxel.pset(x - w // 2 - 1, y - 3, dot)
    pyxel.pset(x + w // 2 + 1, y - 3, dot)
    pyxel.rect(x, y - 4, 1, 8, NAVY)
    pyxel.line(x, y - 4, x - 2, y - 7, NAVY)
    pyxel.line(x, y - 4, x + 2, y - 7, NAVY)


# ---------------------------------------------------------------------------
# Activity 7: PEEKABOO - three friends hide in the bushes and pop up
# ---------------------------------------------------------------------------


class PeekabooActivity(Activity):
    XS = (50.0, 120.0, 190.0)
    BUSH_Y = 116.0
    SIT_Y = 72.0
    HIT_X = 36.0
    HIT_BOTTOM = 144.0
    RISE_TIME = 0.32

    def setup(self):
        self.clouds = DEFAULT_CLOUDS
        self.party_t = 0.0
        self.note_i = 0
        self.revealed_count = 0
        self.spots = []
        self.creatures = []
        self._new_round()
        self.butterflies = (
            (CRIMSON, YELLOW, 0.0, 44.0, 10.0),
            (SLATE, WHITE, 2.1, 52.0, 12.0),
        )

    def _new_round(self):
        kinds = self.rng.sample(SPECIES, len(self.XS))
        flower_cols = (PINK, YELLOW, WHITE, CRIMSON)
        self.spots = []
        self.creatures = []
        for i, (x, kind) in enumerate(zip(self.XS, kinds)):
            c = Creature(self, kind, x, self.SIT_Y, 15, i * 1.7 + 0.4)
            c.move_t = 1e9
            c.note_t = 1e9
            c.blink_t = self.rng.uniform(1.2, 3.6)
            flowers = []
            for _ in range(3):
                flowers.append((self.rng.uniform(-20.0, 20.0),
                                self.rng.uniform(0.0, 10.0),
                                self.rng.choice(flower_cols)))
            spot = {
                "i": i, "x": float(x), "kind": kind, "revealed": False,
                "t": 0.0, "c": c, "phase": self.rng.uniform(0.0, math.tau),
                "flowers": flowers,
            }
            self.spots.append(spot)
            self.creatures.append(c)

    def enter(self):
        pass

    def _spot_at(self, px, py):
        if py > self.HIT_BOTTOM:
            return None
        for s in self.spots:
            top = 50.0 if s["revealed"] else 76.0
            if py >= top and abs(px - s["x"]) <= self.HIT_X:
                return s
        return None

    def _reveal(self, spot):
        c = spot["c"]
        if spot["revealed"]:
            # already out: a happy little hop and a giggle
            c.happy = max(c.happy, 0.9)
            c.sq = min(1.2, c.sq + 0.45)
            if c.z <= 0.3:
                c.vz = 58.0
            self.play(3, VOICE[spot["kind"]])
            self._hearts(spot["x"], self.SIT_Y - 24.0, n=1)
            return
        spot["revealed"] = True
        spot["t"] = 0.0
        c.happy = 1.0
        c.sq = 0.55
        if c.z <= 0.3:
            c.vz = 66.0
        self.revealed_count += 1
        self.play(2, SND_NOTE_BASE + (self.note_i % 8))
        self.note_i += 1
        self.queue(0.0, 3, SND_PEEK)
        self.queue(0.13, 3, VOICE[spot["kind"]])
        self._ring(spot["x"], self.BUSH_Y - 14.0, 8, 46, WHITE, 0.35)
        self._burst_all(spot["x"], self.BUSH_Y - 28.0, n=8, speed=54.0,
                        colors=(YELLOW, WHITE, PINK, MINT))
        self.emit_note(spot["x"] + 12.0, self.SIT_Y - 24.0, ACCENTS[spot["kind"]])
        if self.revealed_count >= len(self.spots):
            self._start_party()

    def _start_party(self):
        self.party_t = 1.9
        self._confetti(34)
        for s in self.spots:
            c = s["c"]
            c.happy = 1.9
            if c.z <= 0.4:
                c.vz = 88.0
            self._burst_all(s["x"], self.SIT_Y - 14.0, n=8, speed=58.0,
                            colors=(YELLOW, WHITE, PINK, SLATE))
        self._hearts(120.0, 42.0, n=3)
        self.queue(0.06, 3, SND_FANFARE)
        self.queue(0.36, 3, SND_PEEK)

    def _end_party(self):
        self.play(3, SND_POP)
        for s in self.spots:
            self._bubbles(s["x"], self.BUSH_Y - 10.0, n=2, colors=(WHITE, MINT, YELLOW, PINK))
            self._burst_stars(s["x"], self.BUSH_Y - 20.0, n=4, speed=40.0,
                              colors=(MINT, YELLOW, WHITE, PINK))
        self.revealed_count = 0
        self.note_i = 0
        self._new_round()

    def update(self, dt, inp):
        if self.party_t > 0.0:
            self.party_t = max(0.0, self.party_t - dt)
            if self.party_t == 0.0:
                self._end_party()
        for s in self.spots:
            if s["revealed"]:
                s["t"] += dt
            c = s["c"]
            c.update(dt)
            c.x = s["x"]
            c.y = self.SIT_Y
            c.tx, c.ty = s["x"], self.SIT_Y

        if inp.pressed:
            s = self._spot_at(inp.px, inp.py)
            if s is not None:
                self._reveal(s)
            else:
                self._ring(inp.px, inp.py, 2, 12, WHITE, 0.25)
                self._burst_stars(inp.px, inp.py, n=3, speed=28.0,
                                  colors=(WHITE, YELLOW, PINK, MINT))
                self.play(3, SND_POP)
        elif inp.any_pressed:
            hidden = [s for s in self.spots if not s["revealed"]]
            if hidden:
                self._reveal(self.rng.choice(hidden))
            else:
                for s in self.spots:
                    c = s["c"]
                    c.happy = max(c.happy, 0.7)
                    c.sq = min(1.2, c.sq + 0.3)
                    if c.z <= 0.3:
                        c.vz = 52.0
                self.play(3, SND_PEEK)
                self._burst_stars(120.0, 62.0, n=5, speed=44.0,
                                  colors=(YELLOW, WHITE, PINK, MINT))
        self._update_particles(dt)

    # ---- drawing ---------------------------------------------------------
    def _ease_back(self, u):
        u = clamp(u, 0.0, 1.0)
        c1 = 1.70158
        c3 = c1 + 1.0
        v = u - 1.0
        return 1.0 + c3 * v * v * v + c1 * v * v

    def _draw_bush(self, s, t):
        sx = s["x"]
        if not s["revealed"]:
            sx += math.sin(t * 3.1 + s["phase"]) * 1.6
        x, y = int(round(sx)), int(self.BUSH_Y)
        pyxel.elli(x - 27, y + 12, 54, 10, TEAL)
        blobs = ((-19, -4, 13), (18, -5, 14), (-4, -17, 15), (8, -11, 13),
                 (-10, 5, 12), (9, 6, 12), (0, 1, 15))
        for ox, oy, r in blobs:
            pyxel.circ(x + ox, y + oy, r + 2, TEAL)
        for ox, oy, r in blobs:
            pyxel.circ(x + ox, y + oy, r, MINT)
        for ox, oy in ((-12, -20), (12, -16), (-18, 2), (14, 3), (2, -5)):
            pyxel.circ(x + ox, y + oy, 2, TEAL)
        for fx, fy, col in s["flowers"]:
            px, py = x + int(round(fx)), y + 2 + int(round(fy))
            pyxel.circ(px, py, 2, col)
            pyxel.pset(px, py, YELLOW)

    def _draw_peek(self, s, t):
        if (t + s["phase"]) % 3.3 < 0.16:
            return
        x = int(round(s["x"]))
        y = int(round(self.BUSH_Y - 15 + math.sin(t * 2.4 + s["phase"]) * 1.0))
        look = int(round(math.sin(t * 1.3 + s["phase"] * 2.0) * 1.6))
        for d in (-5, 5):
            ex = x + d + look
            pyxel.elli(ex - 2, y - 3, 5, 6, WHITE)
            pyxel.circ(ex + (1 if look > 0 else -1 if look < 0 else 0), y, 2, NAVY)
            pyxel.pset(ex - 1, y - 1, WHITE)

    def draw(self):
        t = self.app.time
        draw_day_bg(t, self.clouds, FLOWERS, TUFTS)
        for wing, dot, phase, by, amp in self.butterflies:
            bx = 120.0 + math.sin(t * 0.45 + phase) * 74.0
            yy = by + math.sin(t * 1.8 + phase * 1.7) * amp * 0.7
            draw_butterfly(bx, yy, wing, dot, abs(math.sin(t * 13.0 + phase)))
        for s in self.spots:
            if s["revealed"]:
                c = s["c"]
                rise = self._ease_back(s["t"] / self.RISE_TIME)
                keep_y = c.y
                c.x = s["x"]
                c.y = self.SIT_Y + (1.0 - rise) * 34.0
                c.draw(TEAL)
                c.y = keep_y
        for s in self.spots:
            self._draw_bush(s, t)
        for s in self.spots:
            if not s["revealed"]:
                self._draw_peek(s, t)
        self._draw_particles()


# ---------------------------------------------------------------------------
# Activity 8: COLORING - paint a smiling flower picture
# ---------------------------------------------------------------------------


class ColoringActivity(Activity):
    CX, CY = 120.0, 96.0
    PETAL_R = 17
    PETAL_D = 34.0
    CENTER_R = 19
    ORDER = (PINK, CRIMSON, YELLOW, MINT, SLATE, GRAY)
    PAINT_TIME = 0.25
    PARTY_LEN = 2.2

    def setup(self):
        self.petals = []
        for k in range(6):
            ang = -math.pi / 2.0 + k * math.tau / 6.0
            self.petals.append((self.CX + math.cos(ang) * self.PETAL_D,
                                self.CY + math.sin(ang) * self.PETAL_D))
        self.leaves = ((102.0, 142.0), (138.0, 142.0))
        self.regions = []
        for i, (x, y) in enumerate(self.leaves):
            self.regions.append({"id": "leaf%d" % i, "kind": "leaf",
                                 "x": x, "y": y, "ci": None, "base": 3})
        for i, (x, y) in enumerate(self.petals):
            self.regions.append({"id": "petal%d" % i, "kind": "petal",
                                 "x": x, "y": y, "ci": None, "base": i})
        self.regions.append({"id": "center", "kind": "center",
                             "x": self.CX, "y": self.CY, "ci": None, "base": 2})
        self.leaf_regions = self.regions[:2]
        self.petal_regions = self.regions[2:8]
        self.center_region = self.regions[8]
        self.colored = 0
        self.party_t = 0.0
        self.dance = 0.0
        self.paint_t = 0.0
        self.note_i = 0
        self.splashes = (
            (6, 8, 4, 3, CRIMSON), (26, 15, 3, 2, YELLOW), (58, 7, 5, 3, MINT),
            (90, 13, 3, 3, SLATE), (124, 8, 4, 2, PINK), (154, 14, 3, 3, YELLOW),
            (184, 8, 5, 3, MINT), (212, 14, 4, 3, CRIMSON), (232, 8, 3, 2, SLATE),
            (6, 96, 3, 4, YELLOW), (232, 108, 3, 4, PINK), (6, 148, 3, 3, MINT),
            (232, 154, 4, 3, YELLOW), (16, 172, 3, 2, SLATE), (76, 174, 3, 2, PINK),
            (164, 174, 3, 2, MINT), (214, 173, 3, 2, CRIMSON),
        )

    def enter(self):
        pass

    def _region_at(self, px, py):
        # the margins are generous, but small enough that the leaves peeking
        # out below the bottom petal can be tapped on their own
        r = self.center_region
        if (px - r["x"]) ** 2 + (py - r["y"]) ** 2 <= (self.CENTER_R + 5.0) ** 2:
            return r
        for r in self.petal_regions:
            if (px - r["x"]) ** 2 + (py - r["y"]) ** 2 <= (self.PETAL_R + 4.0) ** 2:
                return r
        for r in self.leaf_regions:
            dx = (px - r["x"]) / 20.0
            dy = (py - r["y"]) / 15.0
            if dx * dx + dy * dy <= 1.0:
                return r
        return None

    def _color(self, r):
        first = r["ci"] is None
        r["ci"] = r["base"] if first else (r["ci"] + 1) % len(self.ORDER)
        col = self.ORDER[r["ci"]]
        cx, cy = r["x"], r["y"]
        self._ring(cx, cy, 5, 28, col, 0.3)
        self._burst_all(cx, cy, n=5 if first else 3, speed=40.0,
                        colors=(col, WHITE, YELLOW, PINK))
        self.play(2, SND_NOTE_BASE + (self.note_i % 8))
        self.note_i += 1
        if first:
            self.colored += 1
            self.play(3, SND_SPARKLE)
            self.paint_t = self.PAINT_TIME
            if self.colored >= len(self.regions):
                self._start_party()

    def _start_party(self):
        self.party_t = self.PARTY_LEN
        self.dance = 0.0
        self._confetti(36)
        self._ring(self.CX, self.CY, 12, 86, YELLOW, 0.5)
        self._ring(self.CX, self.CY, 8, 70, WHITE, 0.45)
        self._burst_all(self.CX, self.CY, n=16, speed=70.0,
                        colors=(PINK, YELLOW, MINT, SLATE, GRAY, CRIMSON))
        self._hearts(self.CX, 58.0, n=3)
        self.queue(0.05, 3, SND_CLEAN)
        self.queue(0.3, 3, SND_FANFARE)

    def _reset_colors(self):
        for r in self.regions:
            r["ci"] = None
            self._burst_stars(r["x"], r["y"], n=3, speed=36.0,
                              colors=(WHITE, YELLOW, PINK, MINT, SLATE))
            self._ring(r["x"], r["y"], 4, 24, WHITE, 0.3)
        self.colored = 0
        self.note_i = 0
        self.dance = 0.0
        self.paint_t = 0.0
        self.play(3, SND_POP)

    def update(self, dt, inp):
        if self.paint_t > 0.0:
            self.paint_t = max(0.0, self.paint_t - dt)

        if self.party_t > 0.0:
            self.dance += dt
            self.party_t = max(0.0, self.party_t - dt)
            if inp.pressed:
                x = clamp(inp.px, 16.0, WIDTH - 16.0)
                y = clamp(inp.py, 28.0, HEIGHT - 14.0)
                self._ring(x, y, 3, 16, YELLOW, 0.28)
                self._burst_all(x, y, n=6, speed=46.0)
                self.play(3, SND_POP)
            elif inp.any_pressed:
                self._burst_all(self.CX + self.rng.uniform(-40.0, 40.0),
                                70.0 + self.rng.uniform(-16.0, 28.0),
                                n=6, speed=44.0)
                self.play(2, SND_NOTE_BASE + (self.note_i % 8))
                self.note_i += 1
            if self.app.frame % 4 == 0:
                self.emit_note(self.CX + self.rng.uniform(-58.0, 58.0),
                               66.0 + self.rng.uniform(-8.0, 28.0),
                               self.rng.choice((PINK, YELLOW, MINT, SLATE, CRIMSON)))
            if self.party_t == 0.0:
                self._reset_colors()
            self._update_particles(dt)
            return

        if inp.pressed:
            r = self._region_at(inp.px, inp.py)
            if r is not None:
                self._color(r)
            else:
                self._ring(inp.px, inp.py, 2, 14, SLATE, 0.3)
                self._burst_stars(inp.px, inp.py, n=4, speed=34.0,
                                  colors=(YELLOW, PINK, SLATE, MINT))
                self.play(3, SND_POP)
        elif inp.any_pressed:
            todo = [r for r in self.regions if r["ci"] is None]
            r = self.rng.choice(todo) if todo else self.rng.choice(self.regions)
            self._color(r)
        self._update_particles(dt)

    # ---- drawing ---------------------------------------------------------
    def _draw_desk(self, t):
        pyxel.rect(0, 0, WIDTH, HEIGHT, PURPLE)
        for gy in range(3, HEIGHT, 8):
            for gx in range(3, WIDTH, 8):
                if (gx // 8 + gy // 8) % 2 == 0:
                    pyxel.pset(gx + ((gy // 8) % 2) * 4, gy, NAVY)
        for x, y, rx, ry, col in self.splashes:
            pyxel.elli(x - rx, y - ry, rx * 2, ry * 2, col)
        # paper sheet with a soft shadow
        pyxel.rect(18, 28, 212, 142, NAVY)
        pyxel.rect(14, 24, 212, 142, WHITE)
        pyxel.rectb(14, 24, 212, 142, GRAY)
        # clipboard clip
        pyxel.rect(104, 18, 32, 12, NAVY)
        pyxel.rect(106, 20, 28, 8, GRAY)
        pyxel.rect(110, 22, 20, 4, LGRAY)
        pyxel.circ(120, 19, 3, NAVY)
        pyxel.circ(120, 19, 2, LGRAY)
        # paint dabs along the table edge
        for i, col in enumerate(self.ORDER):
            px = int(round(120 + (i - 2.5) * 15))
            pyxel.circ(px, 174, 5, NAVY)
            pyxel.circ(px, 173, 4, col)
            pyxel.pset(px - 2, 171, WHITE)

    def _draw_paper_decor(self, t):
        # smiling sun, top-left of the sheet
        sx, sy = 42, 48
        for k in range(8):
            ang = k * math.tau / 8.0 + t * 0.4
            pyxel.line(sx + int(round(math.cos(ang) * 12)), sy + int(round(math.sin(ang) * 12)),
                       sx + int(round(math.cos(ang) * 15)), sy + int(round(math.sin(ang) * 15)),
                       BROWN)
        pyxel.circ(sx, sy, 10, BROWN)
        pyxel.circ(sx, sy, 9, YELLOW)
        pyxel.pset(sx - 3, sy - 2, NAVY)
        pyxel.pset(sx + 3, sy - 2, NAVY)
        pyxel.line(sx - 3, sy + 3, sx, sy + 5, NAVY)
        pyxel.line(sx, sy + 5, sx + 3, sy + 3, NAVY)
        pyxel.pset(sx - 6, sy + 2, PINK)
        pyxel.pset(sx + 6, sy + 2, PINK)
        # outlined cloud, top-right of the sheet
        for cxx, cyy, rr in ((188, 49, 8), (196, 45, 10), (204, 49, 8)):
            pyxel.circ(cxx, cyy, rr, SLATE)
        pyxel.rect(188, 49, 17, 8, SLATE)
        for cxx, cyy, rr in ((188, 49, 6), (196, 45, 8), (204, 49, 6)):
            pyxel.circ(cxx, cyy, rr, WHITE)
        pyxel.rect(188, 49, 17, 6, WHITE)
        # tiny pre-coloured flowers in the corners
        for fx, fy, col in ((32, 134, CRIMSON), (208, 150, PINK), (206, 100, YELLOW)):
            pyxel.line(fx, fy, fx, fy + 9, TEAL)
            for k in range(5):
                ang = k * math.tau / 5.0 - math.pi / 2.0
                pyxel.circ(fx + int(round(math.cos(ang) * 4)),
                           fy + int(round(math.sin(ang) * 4)), 2, col)
            pyxel.circ(fx, fy, 2, YELLOW)
        # grass tufts along the bottom of the picture
        for gx, gy in ((96, 162), (110, 164), (130, 164), (146, 162),
                       (70, 164), (172, 164), (44, 162), (196, 164)):
            pyxel.line(gx, gy, gx - 3, gy - 6, TEAL)
            pyxel.line(gx, gy, gx, gy - 7, MINT)
            pyxel.line(gx, gy, gx + 3, gy - 5, TEAL)
        # butterfly fluttering at the right edge of the paper
        bx = 198.0 + math.sin(t * 1.3) * 5.0
        by = 122.0 + math.sin(t * 3.1) * 5.0
        draw_butterfly(bx, by, PINK, YELLOW, abs(math.sin(t * 14.0)))

    def _draw_flower(self, t):
        party = self.party_t > 0.0
        cx, cy = self.CX, self.CY
        ixc, iyc = int(cx), int(cy)

        # stem
        sway = math.sin(t * 2.0) * 2.0
        if party:
            sway = math.sin(self.dance * 12.0) * 4.0
        top_x = cx + sway * 0.3
        for ox in (-2, -1, 0, 1, 2):
            col = MINT if ox in (-1, 0) else TEAL
            pyxel.line(int(round(top_x + ox)), 108, int(round(cx + ox)), 159, col)

        # leaves
        for k, r in enumerate(self.leaf_regions):
            sgn = -1 if k == 0 else 1
            if party:
                lx = r["x"] + sgn * abs(math.sin(self.dance * 9.0)) * 3.0
                ly = r["y"] + math.sin(self.dance * 12.0 + k) * 1.2
            else:
                lx = r["x"] + sgn * math.sin(t * 2.1 + k) * 0.8
                ly = r["y"]
            x, y = int(round(lx)), int(round(ly))
            pyxel.elli(x - 15, y - 10, 30, 20, TEAL)
            if r["ci"] is None:
                pyxel.elli(x - 13, y - 8, 26, 16, WHITE)
                pyxel.line(x + sgn * 9, y, x - sgn * 8, y, TEAL)
            else:
                pyxel.elli(x - 13, y - 8, 26, 16, self.ORDER[r["ci"]])
                pyxel.line(x + sgn * 8, y, x - sgn * 6, y, WHITE)

        # petals wobble / bloom during the party, and boing on every paint tap
        petal_xy = []
        for k in range(len(self.petal_regions)):
            bx, by = self.petals[k]
            dx, dy = bx - cx, by - cy
            scale = 1.0
            if party:
                scale = 1.0 + 0.09 * math.sin(self.dance * 12.0 + k * 1.05)
            elif self.paint_t > 0.0:
                phase = 1.0 - self.paint_t / self.PAINT_TIME
                scale = 1.0 + 0.04 * math.sin(phase * math.pi)
            petal_xy.append((cx + dx * scale, cy + dy * scale))
        for px, py in petal_xy:
            pyxel.circ(int(round(px)), int(round(py)), self.PETAL_R + 2, BLUE)
        for k, r in enumerate(self.petal_regions):
            px, py = petal_xy[k]
            x, y = int(round(px)), int(round(py))
            col = WHITE if r["ci"] is None else self.ORDER[r["ci"]]
            pyxel.circ(x, y, self.PETAL_R, col)
            if r["ci"] is not None:
                pyxel.circ(x - 6, y - 7, 2, WHITE)
                pyxel.pset(x - 9, y - 3, WHITE)

        # centre disk + face
        ccol = WHITE if self.center_region["ci"] is None else self.ORDER[self.center_region["ci"]]
        pyxel.circ(ixc, iyc, self.CENTER_R + 2, BLUE)
        pyxel.circ(ixc, iyc, self.CENTER_R, ccol)
        for sx in (-1, 1):
            ex = ixc + sx * 7
            ey = iyc - 3
            if party:
                pyxel.line(ex - 3, ey + 2, ex, ey - 1, NAVY)
                pyxel.line(ex, ey - 1, ex + 3, ey + 2, NAVY)
            else:
                pyxel.circ(ex, ey, 2, NAVY)
                pyxel.pset(ex - 1, ey - 1, WHITE)
        if party:
            pyxel.elli(ixc - 5, iyc + 3, 10, 8, NAVY)
            pyxel.elli(ixc - 2, iyc + 7, 4, 3, PINK)
        else:
            pyxel.line(ixc - 5, iyc + 6, ixc - 2, iyc + 9, NAVY)
            pyxel.line(ixc - 2, iyc + 9, ixc + 2, iyc + 9, NAVY)
            pyxel.line(ixc + 2, iyc + 9, ixc + 5, iyc + 6, NAVY)
        cheek = CRIMSON if ccol == PINK else PINK
        pyxel.circ(ixc - 12, iyc + 5, 2, cheek)
        pyxel.circ(ixc + 12, iyc + 5, 2, cheek)

    def draw(self):
        t = self.app.time
        self._draw_desk(t)
        self._draw_paper_decor(t)
        self._draw_flower(t)
        self._draw_particles()


# ---------------------------------------------------------------------------
# Activity 9: MOLE - friendly moles pop up from five holes
# ---------------------------------------------------------------------------


class MoleActivity(Activity):
    XS = (36.0, 78.0, 120.0, 162.0, 204.0)
    HOLE_Y = 140.0
    STARS_NEEDED = 5
    PARTY_LEN = 1.7

    def setup(self):
        self.clouds = DEFAULT_CLOUDS
        self.moles = []
        for i, x in enumerate(self.XS):
            self.moles.append({
                "i": i, "x": float(x), "y": float(self.HOLE_Y),
                "rise": 0.0, "target": 0, "timer": 0.0,
                "sq": 0.0, "sqv": 0.0, "bonk_t": 0.0, "hat": i % 3,
                "phase": self.rng.uniform(0.0, math.tau),
            })
        self.grass = []
        for _ in range(30):
            self.grass.append((self.rng.uniform(4.0, WIDTH - 4.0),
                               self.rng.uniform(116.0, 178.0),
                               self.rng.choice((MINT, MINT, TEAL))))
        self.daisies = []
        for _ in range(10):
            self.daisies.append((self.rng.uniform(8.0, WIDTH - 8.0),
                                 self.rng.uniform(118.0, 176.0),
                                 self.rng.choice((WHITE, YELLOW, PINK))))
        self.held_mole = None
        self.stars = 0
        self.note_i = 0
        self.party_t = 0.0
        self._start_round()

    def _start_round(self):
        for i, m in enumerate(self.moles):
            if i < 2:
                m["rise"] = 1.0
                m["target"] = 1
                m["timer"] = self.rng.uniform(1.9, 2.7)
            else:
                m["rise"] = 0.0
                m["target"] = 0
                m["timer"] = self.rng.uniform(0.35, 1.1)
            m["bonk_t"] = 0.0
        self.held_mole = None

    def enter(self):
        self.held_mole = None

    def _mole_at(self, px, py):
        best = None
        best_d = 1e9
        for m in self.moles:
            if m["rise"] < 0.3:
                continue
            cy = m["y"] + 8.0 - 32.0 * m["rise"] - 4.0
            d = (px - m["x"]) ** 2 + (py - cy) ** 2
            if d <= 24.0 ** 2 and d < best_d:
                best_d = d
                best = m
        return best

    def _empty_tap(self, px, py):
        near = min(self.moles, key=lambda m: (px - m["x"]) ** 2 + (py - (m["y"] - 4.0)) ** 2)
        d = math.hypot(px - near["x"], py - (near["y"] - 4.0))
        if d <= 30.0:
            self._ring(near["x"], near["y"] - 2.0, 6, 22, CREAM, 0.25)
            self._burst_stars(px, py, n=4, speed=34.0, colors=(BROWN, CREAM, YELLOW))
        else:
            self._ring(px, py, 2, 12, WHITE, 0.25)
            self._burst_stars(px, py, n=3, speed=28.0, colors=(YELLOW, WHITE, MINT, PINK))
        self.play(3, SND_POP)

    def _bonk(self, m):
        party = self.party_t > 0.0
        m["sq"] = 1.0
        m["sqv"] = 0.0
        m["bonk_t"] = 0.3
        if not party:
            m["target"] = 0
            m["timer"] = self.rng.uniform(0.8, 1.5)
        cx = m["x"]
        cy = m["y"] + 8.0 - 32.0 * m["rise"] - 10.0
        self._ring(cx, cy, 6, 34, WHITE, 0.28)
        self._burst_all(cx, cy - 4.0, n=8, speed=56.0,
                        colors=(YELLOW, WHITE, PINK, CREAM))
        self._burst_stars(cx, cy - 8.0, n=4, speed=42.0, colors=(YELLOW, CREAM))
        self.play(2, SND_NOTE_BASE + (self.note_i % 8))
        self.note_i += 1
        self.play(3, SND_BOING)
        if party:
            return
        self.stars += 1
        if self.stars >= self.STARS_NEEDED:
            self._start_party()

    def _key_bonk(self):
        if self.party_t > 0.0:
            self._bonk(self.rng.choice(self.moles))
            return
        up = [m for m in self.moles if m["target"] == 1 and m["rise"] > 0.3]
        if up:
            self._bonk(self.rng.choice(up))
            return
        cands = [m for m in self.moles if m["target"] == 0 and m["rise"] < 0.2]
        if not cands:
            return
        m = self.rng.choice(cands)
        m["target"] = 1
        m["timer"] = self.rng.uniform(2.0, 2.9)
        m["rise"] = max(m["rise"], 0.5)
        self.play(3, SND_POP)
        self._ring(m["x"], m["y"] - 4.0, 6, 24, CREAM, 0.25)
        self._burst_stars(m["x"], m["y"] - 12.0, n=4, speed=34.0,
                          colors=(CREAM, YELLOW, WHITE))

    def _start_party(self):
        self.party_t = self.PARTY_LEN
        self.stars = self.STARS_NEEDED
        self._confetti(34)
        self._ring(120.0, 34.0, 8, 78, YELLOW, 0.5)
        self._ring(120.0, 34.0, 12, 66, WHITE, 0.42)
        self._burst_all(120.0, 34.0, n=14, speed=68.0,
                        colors=(YELLOW, WHITE, PINK, MINT, SLATE))
        self._hearts(120.0, 54.0, n=3)
        self.queue(0.05, 3, SND_FANFARE)
        for m in self.moles:
            m["target"] = 1
            m["timer"] = 9.0
            if m["rise"] < 0.35:
                m["rise"] = 0.35
            m["bonk_t"] = 0.0

    def update(self, dt, inp):
        for m in self.moles:
            m["sqv"] += (-220.0 * m["sq"] - 12.0 * m["sqv"]) * dt
            m["sq"] += m["sqv"] * dt
            m["sq"] = clamp(m["sq"], -0.45, 1.0)
            if m["bonk_t"] > 0.0:
                m["bonk_t"] = max(0.0, m["bonk_t"] - dt)

        if self.party_t > 0.0:
            self.party_t = max(0.0, self.party_t - dt)
            if self.party_t == 0.0:
                self.stars = 0
                self.note_i = 0
                self._start_round()
                self.play(3, SND_POP)
        else:
            up = sum(1 for m in self.moles if m["target"] == 1)
            for m in self.moles:
                m["timer"] -= dt
                if m["target"] == 1:
                    if m["timer"] <= 0.0:
                        if up > 1:
                            m["target"] = 0
                            m["timer"] = self.rng.uniform(0.7, 1.5)
                            up -= 1
                        else:
                            m["timer"] = self.rng.uniform(1.4, 2.2)
                elif m["timer"] <= 0.0:
                    if up == 0 or (up < 3 and self.rng.random() < 0.65):
                        m["target"] = 1
                        m["timer"] = self.rng.uniform(2.1, 3.0)
                        up += 1
                    else:
                        m["timer"] = self.rng.uniform(0.35, 0.8)

        for m in self.moles:
            if m["rise"] < m["target"]:
                m["rise"] = min(float(m["target"]), m["rise"] + dt * 4.6)
            elif m["rise"] > m["target"]:
                m["rise"] = max(float(m["target"]), m["rise"] - dt * 5.4)

        # ---- input -------------------------------------------------------
        if inp.pressed:
            m = self._mole_at(inp.px, inp.py)
            self.held_mole = m
            if m is not None:
                self._bonk(m)
            else:
                self._empty_tap(inp.px, inp.py)
        elif inp.held:
            m = self._mole_at(inp.px, inp.py)
            if m is not None:
                if m is not self.held_mole:
                    self.held_mole = m
                    self._bonk(m)
            else:
                self.held_mole = None
        else:
            self.held_mole = None

        if inp.any_pressed:
            self._key_bonk()
        self._update_particles(dt)

    # ---- drawing ---------------------------------------------------------
    def _draw_bg(self, t):
        pyxel.rect(0, 0, WIDTH, 116, SLATE)
        # sun
        pyxel.circ(208, 32, 15, YELLOW)
        pyxel.circ(203, 27, 4, CREAM)
        # clouds
        for cx0, cy0, sc, sp in self.clouds:
            cx = (cx0 + t * sp * 3.0) % (WIDTH + 70.0) - 35.0
            _cloud(cx, cy0, sc, WHITE)
        # far hills
        pyxel.elli(-46, 86, 190, 52, TEAL)
        pyxel.elli(110, 88, 180, 50, TEAL)
        pyxel.elli(-20, 96, 150, 36, MINT)
        pyxel.elli(130, 98, 140, 32, MINT)
        # grassy field
        pyxel.rect(0, 112, WIDTH, 68, TEAL)
        pyxel.elli(-30, 104, 170, 24, MINT)
        pyxel.elli(110, 102, 160, 24, MINT)
        for gx, gy, col in self.grass:
            x, y = int(gx), int(gy)
            pyxel.line(x, y, x - 2, y - 5, col)
            pyxel.line(x, y, x + 2, y - 4, col)
        for fx, fy, col in self.daisies:
            x, y = int(fx), int(fy)
            pyxel.line(x, y, x, y + 3, TEAL)
            pyxel.circ(x, y, 2, col)
            pyxel.pset(x, y, YELLOW)

    def _draw_hole_back(self, x, y):
        pyxel.elli(x - 23, y - 9, 46, 18, MAROON)
        pyxel.elli(x - 19, y - 7, 38, 14, NAVY)

    def _draw_hole_front(self, x, y):
        pyxel.elli(x - 19, y - 7, 38, 14, NAVY)
        for ox in (-14, -8, 8, 14):
            pyxel.pset(x + ox, y + 6, CREAM)

    def _draw_mole(self, m, t):
        rise = m["rise"]
        if rise <= 0.02:
            return
        x = int(round(m["x"]))
        s = m["sq"]
        rx = max(8, int(round(13.0 * (1.0 + 0.22 * s))))
        ry = max(8, int(round(16.0 * (1.0 - 0.18 * s))))
        cy = int(round(m["y"] + 8.0 - 32.0 * rise + math.sin(t * 2.4 + m["phase"]) * 0.8))
        # body
        pyxel.elli(x - rx - 2, cy - ry - 2, rx * 2 + 4, ry * 2 + 4, NAVY)
        pyxel.elli(x - rx, cy - ry, rx * 2, ry * 2, MAROON)
        pyxel.elli(x - rx + 4, cy + 3, rx * 2 - 8, ry - 4, CREAM)
        # muzzle
        pyxel.elli(x - 8, cy - 3, 16, 11, CREAM)
        # eyes
        if m["bonk_t"] > 0.0:
            for sx in (-5, 5):
                pyxel.line(x + sx - 2, cy - 11, x + sx + 2, cy - 7, NAVY)
                pyxel.line(x + sx - 2, cy - 7, x + sx + 2, cy - 11, NAVY)
        elif (t + m["phase"]) % 3.6 < 0.14:
            for sx in (-5, 5):
                pyxel.line(x + sx - 2, cy - 9, x + sx + 2, cy - 9, NAVY)
        else:
            for sx in (-5, 5):
                pyxel.circ(x + sx, cy - 9, 2, NAVY)
                pyxel.pset(x + sx - 1, cy - 10, WHITE)
        # nose + smile + whiskers
        pyxel.circ(x, cy - 2, 2, CRIMSON)
        pyxel.pset(x - 1, cy - 3, WHITE)
        pyxel.line(x - 3, cy + 3, x, cy + 5, NAVY)
        pyxel.line(x, cy + 5, x + 3, cy + 3, NAVY)
        for sx in (-1, 1):
            pyxel.line(x + sx * 8, cy, x + sx * 12, cy - 2, CREAM)
            pyxel.line(x + sx * 8, cy + 2, x + sx * 12, cy + 4, CREAM)
        # a sprout or a tiny flower on the head (a little variety per hole)
        if rise > 0.5:
            top = cy - ry - 2
            if m["hat"] == 1:
                pyxel.line(x, top, x, top - 3, TEAL)
                for k in range(5):
                    ang = k * math.tau / 5.0 - math.pi / 2.0
                    pyxel.circ(x + int(round(math.cos(ang) * 3)), top - 5 + int(round(math.sin(ang) * 3)),
                               2, WHITE)
                pyxel.circ(x, top - 5, 2, YELLOW)
            else:
                pyxel.line(x, top, x, top - 4, TEAL)
                pyxel.elli(x + 1, top - 6, 5, 3, MINT)
                pyxel.elli(x - 5, top - 6, 5, 3, MINT)
                if m["hat"] == 2:
                    pyxel.pset(x + 4, top - 8, PINK)
                    pyxel.pset(x - 5, top - 8, PINK)

    def draw(self):
        t = self.app.time
        self._draw_bg(t)
        for m in self.moles:
            x = int(round(m["x"]))
            y = int(round(m["y"]))
            self._draw_hole_back(x, y)
            self._draw_mole(m, t)
            self._draw_hole_front(x, y)
            if m["rise"] > 0.35:
                for sx in (-11, 11):
                    pyxel.circ(x + sx, y - 2, 3, MAROON)
                    pyxel.circ(x + sx, y - 2, 2, CREAM)
        draw_star_row(120.0, 14.0, self.STARS_NEEDED, self.stars, empty_col=NAVY, gap=12)
        self._draw_particles()


# ---------------------------------------------------------------------------
# Activity 10: TARGET - toss soft balls at a bobbing bullseye
# ---------------------------------------------------------------------------


class TargetActivity(Activity):
    TX, TY = 172.0, 92.0
    SWING = 13.0
    START_X, START_Y = 60.0, 118.0
    GRAV = 200.0
    GROUND = 156.0
    HIT_R = 36.0
    STARS_NEEDED = 5
    PARTY_LEN = 2.0
    BALL_COLS = (SLATE, YELLOW, PINK, MINT, PURPLE)

    def setup(self):
        self.clouds = DEFAULT_CLOUDS
        self.puni = Creature(self, "puni", 42.0, 138.0, 15, 0.4)
        self.puni.move_t = 1e9
        self.puni.note_t = 1e9
        self.balls = []
        self.hit_t = 0.0
        self.hit_sq = 0.0
        self.hit_sqv = 0.0
        self.target_happy = 0.0
        self.blink_t = self.rng.uniform(1.2, 3.2)
        self.blink = 0.0
        self.stars = 0
        self.note_i = 0
        self.color_i = 0
        self.party_t = 0.0

    def enter(self):
        self.balls = []

    def _target_y(self, t):
        return self.TY + math.sin(t * 1.55) * self.SWING

    def _flight_time(self, tx, ty):
        return clamp(0.5 + math.hypot(tx - self.START_X, ty - self.START_Y) / 420.0, 0.55, 0.85)

    def _throw(self, px, py, auto=False):
        t = self.app.time
        auto = auto or (
            (px - self.TX) ** 2 + (py - self._target_y(t)) ** 2 <= 48.0 ** 2
        )
        if auto:
            tx = self.TX
            T = self._flight_time(tx, self._target_y(t + 0.62))
            ty = self._target_y(t + T)
        else:
            tx = clamp(px, 4.0, WIDTH - 4.0)
            ty = clamp(py, 10.0, self.GROUND - 8.0)
            T = self._flight_time(tx, ty)
        vx = (tx - self.START_X) / T
        vy = (ty - self.START_Y - 0.5 * self.GRAV * T * T) / T
        col = self.BALL_COLS[self.color_i % len(self.BALL_COLS)]
        self.color_i += 1
        b = {"x": self.START_X, "y": self.START_Y, "vx": vx, "vy": vy,
             "col": col, "life": 3.4, "hit": False, "bounce": 0, "trail": []}
        self.balls.append(b)
        if len(self.balls) > 8:
            self.balls.pop(0)
        p = self.puni
        p.happy = max(p.happy, 0.75)
        p.sq = min(1.25, p.sq + 0.55)
        p.sq_v = 0.0
        if p.z <= 0.2:
            p.vz = 34.0
        self.play(3, SND_TOK)
        self._ring(self.START_X, self.START_Y, 3, 13, WHITE, 0.22)
        return b

    def _hit_target(self, b):
        ty = self._target_y(self.app.time)
        self.hit_t = 0.38
        self.hit_sq = 1.0
        self.hit_sqv = 0.0
        self.target_happy = 0.9
        self._ring(self.TX, ty, 16, 58, WHITE, 0.32)
        self._ring(self.TX, ty, 10, 44, YELLOW, 0.28)
        self._burst_all(self.TX, ty, n=10, speed=62.0,
                        colors=(YELLOW, WHITE, PINK, MINT, b["col"]))
        self._hearts(self.TX, ty - 30.0, n=2)
        self.play(2, SND_NOTE_BASE + (self.note_i % 8))
        self.note_i += 1
        self.play(3, SND_SPARKLE)
        if self.party_t > 0.0:
            return
        self.stars += 1
        if self.stars >= self.STARS_NEEDED:
            self._start_party()

    def _start_party(self):
        self.party_t = self.PARTY_LEN
        self.stars = self.STARS_NEEDED
        self._confetti(36)
        ty = self._target_y(self.app.time)
        self._ring(self.TX, ty, 20, 96, YELLOW, 0.5)
        self._ring(self.TX, ty, 12, 76, WHITE, 0.45)
        self._burst_all(120.0, 40.0, n=14, speed=70.0,
                        colors=(YELLOW, WHITE, PINK, MINT, SLATE))
        self._hearts(120.0, 54.0, n=3)
        self.queue(0.05, 3, SND_FANFARE)
        p = self.puni
        p.happy = 1.8
        if p.z <= 0.3:
            p.vz = 88.0
        self.target_happy = 2.0

    def _puff(self, x, y, col):
        self._burst_stars(x, min(y, self.GROUND - 4.0), n=3, speed=26.0,
                          colors=(col, WHITE, YELLOW))

    def update(self, dt, inp):
        t = self.app.time
        self.hit_sqv += (-150.0 * self.hit_sq - 9.0 * self.hit_sqv) * dt
        self.hit_sq = clamp(self.hit_sq + self.hit_sqv * dt, -0.5, 1.0)
        if self.hit_t > 0.0:
            self.hit_t = max(0.0, self.hit_t - dt)
        if self.target_happy > 0.0:
            self.target_happy -= dt
        if self.blink > 0.0:
            self.blink -= dt
        self.blink_t -= dt
        if self.blink_t <= 0.0:
            self.blink_t = self.rng.uniform(1.6, 4.2)
            self.blink = 0.14
        if self.party_t > 0.0:
            self.party_t = max(0.0, self.party_t - dt)
            if self.party_t == 0.0:
                self.stars = 0
                self.note_i = 0
                self.play(3, SND_POP)

        # ---- input: throw a soft ball -------------------------------------
        if inp.pressed:
            self._throw(inp.px, inp.py)
        elif inp.any_pressed:
            self._throw(0.0, 0.0, auto=True)

        # ---- balls ---------------------------------------------------------
        ty = self._target_y(t)
        alive = []
        for b in self.balls:
            b["life"] -= dt
            b["trail"].append((b["x"], b["y"]))
            if len(b["trail"]) > 5:
                b["trail"].pop(0)
            b["vy"] += self.GRAV * dt
            b["x"] += b["vx"] * dt
            b["y"] += b["vy"] * dt
            if not b["hit"]:
                dx = b["x"] - self.TX
                dy = b["y"] - ty
                if dx * dx + dy * dy <= self.HIT_R ** 2:
                    b["hit"] = True
                    self._hit_target(b)
                    b["vx"] = -abs(b["vx"]) * 0.35
                    b["vy"] = -abs(b["vy"]) * 0.35 - 36.0
            if b["y"] >= self.GROUND and b["vy"] > 0.0:
                b["y"] = self.GROUND
                b["vy"] = -b["vy"] * 0.42
                b["vx"] *= 0.7
                b["bounce"] += 1
                if b["bounce"] >= 2:
                    self._puff(b["x"], self.GROUND, b["col"])
                    b["life"] = 0.0
            if b["life"] > 0.0 and -20.0 <= b["x"] <= WIDTH + 20.0 and b["y"] <= HEIGHT + 20.0:
                alive.append(b)
        self.balls = alive

        if self.party_t > 0.0 and self.app.frame % 3 == 0:
            self._burst_stars(self.TX + self.rng.uniform(-34.0, 34.0),
                              ty + self.rng.uniform(-30.0, 30.0), n=2, speed=40.0)
        self.puni.update(dt)
        self._update_particles(dt)

    # ---- drawing ---------------------------------------------------------
    def _draw_frame(self):
        pyxel.rect(126, 45, 7, 112, MAROON)
        pyxel.rect(126, 45, 2, 112, BROWN)
        pyxel.rect(210, 45, 7, 112, MAROON)
        pyxel.rect(210, 45, 2, 112, BROWN)
        pyxel.rect(120, 42, 104, 7, MAROON)
        pyxel.rect(120, 42, 104, 2, BROWN)
        pyxel.rect(116, 155, 34, 4, MAROON)
        pyxel.rect(190, 155, 34, 4, MAROON)
        pyxel.rect(116, 155, 34, 1, BROWN)
        pyxel.rect(190, 155, 34, 1, BROWN)

    def _draw_target(self, t):
        ty = self._target_y(t)
        wob = math.sin(t * 42.0) * 6.0 * (self.hit_t / 0.38) if self.hit_t > 0.0 else 0.0
        x = int(round(self.TX + wob))
        y = int(round(ty - wob * 0.35))
        s = self.hit_sq
        rx = max(18, int(round(31.0 * (1.0 + 0.10 * s))))
        ry = max(18, int(round(31.0 * (1.0 - 0.09 * s))))
        # rope
        pyxel.line(172, 49, x, y - ry, MAROON)
        pyxel.line(173, 49, x + 1, y - ry, BROWN)
        # rings
        pyxel.elli(x - rx - 2, y - ry - 2, rx * 2 + 4, ry * 2 + 4, NAVY)
        pyxel.elli(x - rx, y - ry, rx * 2, ry * 2, WHITE)
        r2x, r2y = max(10, int(rx * 0.70)), max(10, int(ry * 0.70))
        pyxel.elli(x - r2x, y - r2y, r2x * 2, r2y * 2, CRIMSON)
        r3x, r3y = max(6, int(rx * 0.46)), max(6, int(ry * 0.46))
        pyxel.elli(x - r3x, y - r3y, r3x * 2, r3y * 2, WHITE)
        r4x, r4y = max(3, int(rx * 0.20)), max(3, int(ry * 0.20))
        pyxel.elli(x - r4x, y - r4y, r4x * 2, r4y * 2, YELLOW)
        # happy eyes on the crimson ring
        happy = self.target_happy > 0.0
        blink = self.blink > 0.0 and not happy
        for sx in (-1, 1):
            ex = x + sx * 10
            ey = y - 7
            if happy:
                pyxel.line(ex - 4, ey + 1, ex, ey - 3, NAVY)
                pyxel.line(ex, ey - 3, ex + 4, ey + 1, NAVY)
            elif blink:
                pyxel.line(ex - 4, ey, ex + 4, ey, NAVY)
            else:
                pyxel.circ(ex, ey, 4, WHITE)
                pyxel.circ(ex - 2, ey + 1, 2, NAVY)
                pyxel.pset(ex - 2, ey, WHITE)

    def draw(self):
        t = self.app.time
        draw_day_bg(t, self.clouds, FLOWERS, TUFTS, sun_x=226, sun_y=20)
        self._draw_frame()
        self._draw_target(t)
        # ball crate
        pyxel.rect(14, 148, 22, 12, NAVY)
        pyxel.rect(15, 149, 20, 10, MAROON)
        pyxel.rect(15, 151, 20, 2, BROWN)
        for bx, col in ((19, SLATE), (25, YELLOW), (31, PINK)):
            pyxel.circ(bx, 149, 4, NAVY)
            pyxel.circ(bx, 149, 3, col)
            pyxel.pset(bx - 1, 148, WHITE)
        self.puni.draw(MAROON)
        # balls
        for b in self.balls:
            for k, (tx, ty) in enumerate(b["trail"]):
                if k % 2 == 0:
                    pyxel.pset(int(round(tx)), int(round(ty)), WHITE)
            x, y = int(round(b["x"])), int(round(b["y"]))
            pyxel.circ(x, y, 6, NAVY)
            pyxel.circ(x, y, 5, b["col"])
            pyxel.circ(x - 2, y - 2, 2, WHITE)
        draw_star_row(120.0, 14.0, self.STARS_NEEDED, self.stars, empty_col=NAVY, gap=12)
        self._draw_particles()


# ---------------------------------------------------------------------------
# Activity 11: AQUARIUM - sprinkle food and feed five happy fish
# ---------------------------------------------------------------------------


class AquariumActivity(Activity):
    KINDS = (
        ("crimson", CRIMSON, YELLOW, WHITE),
        ("yellow", YELLOW, BROWN, WHITE),
        ("mint", MINT, TEAL, YELLOW),
        ("pink", PINK, CRIMSON, WHITE),
        ("gray", GRAY, PURPLE, CREAM),
    )
    SAND_Y = 150.0
    EAT_PARTY = 8

    def setup(self):
        self.fish = []
        for i, (name, fill, fin, stripe) in enumerate(self.KINDS):
            x = 46.0 + i * 36.0 + self.rng.uniform(-6.0, 6.0)
            y = 62.0 + (i % 3) * 24.0 + self.rng.uniform(-4.0, 4.0)
            base_vx = self.rng.uniform(16.0, 26.0) * self.rng.choice((-1.0, 1.0))
            self.fish.append({
                "i": i, "name": name, "fill": fill, "fin": fin, "stripe": stripe,
                "x": x, "y": y, "vx": base_vx, "vy": 0.0, "base_vx": base_vx,
                "size": 10.0 + (i % 2) * 1.5,
                "dir": 1 if base_vx >= 0.0 else -1,
                "phase": self.rng.uniform(0.0, math.tau),
                "mouth_t": 0.0, "happy": 0.0,
                "tail": self.rng.uniform(0.0, math.tau),
            })
        self.food = []
        self.drop_cd = 0.0
        self.eaten = 0
        self.note_i = 0
        self.party_t = 0.0
        self.bubble_t = 0.0
        self.pebbles = []
        for _ in range(8):
            self.pebbles.append((self.rng.uniform(12.0, WIDTH - 12.0),
                                 self.rng.uniform(160.0, 178.0),
                                 self.rng.choice((GRAY, BROWN, PINK, LGRAY))))

    def enter(self):
        self.drop_cd = 0.0

    def _drop(self, x, y):
        if len(self.food) >= 6:
            self.food.pop(0)
        fx = clamp(float(x), 18.0, WIDTH - 18.0)
        fy = clamp(float(y), 34.0, self.SAND_Y - 8.0)
        self.food.append({"x": fx, "y": fy, "vy": 16.0, "life": 7.5,
                          "phase": self.rng.uniform(0.0, math.tau), "landed": False})
        self.play(3, SND_POP)
        self._ring(fx, fy, 2, 12, WHITE, 0.25)

    def _eat(self, fish, f):
        if f in self.food:
            self.food.remove(f)
        fish["mouth_t"] = 0.55
        fish["happy"] = 1.0
        fish["vx"] *= 0.5
        self._burst_all(f["x"], f["y"], n=6, speed=38.0,
                        colors=(WHITE, YELLOW, fish["fill"], fish["fin"]))
        self._bubbles(f["x"], f["y"] - 4.0, n=4)
        self._hearts(fish["x"], fish["y"] - fish["size"] - 8.0, n=1)
        self.play(2, SND_NOTE_BASE + (self.note_i % 8))
        self.note_i += 1
        self.play(3, SND_MUNCH)
        if self.party_t > 0.0:
            return
        self.eaten += 1
        if self.eaten >= self.EAT_PARTY:
            self._start_party()

    def _start_party(self):
        self.party_t = 2.0
        for fish in self.fish:
            fish["happy"] = 2.0
            self._hearts(fish["x"], fish["y"] - fish["size"] - 8.0, n=2)
            self._burst_all(fish["x"], fish["y"], n=6, speed=50.0,
                            colors=(YELLOW, WHITE, PINK, fish["fill"]))
        for _ in range(10):
            self._emit("bubble", self.rng.uniform(16.0, WIDTH - 16.0),
                       self.rng.uniform(90.0, 158.0),
                       vy=self.rng.uniform(-42.0, -18.0), life=self.rng.uniform(1.0, 1.8),
                       color=self.rng.choice((WHITE, WHITE, PINK, YELLOW, MINT)),
                       size=self.rng.choice((2, 3, 4)),
                       phase=self.rng.uniform(0.0, math.tau), sway=self.rng.uniform(6.0, 16.0))
        self.queue(0.05, 3, SND_CLEAN)
        self.queue(0.32, 3, SND_FANFARE)

    def update(self, dt, inp):
        t = self.app.time
        if self.party_t > 0.0:
            self.party_t = max(0.0, self.party_t - dt)
            if self.party_t == 0.0:
                self.eaten = 0
            if self.app.frame % 5 == 0:
                for _ in range(4):
                    self._emit("bubble", self.rng.uniform(16.0, WIDTH - 16.0),
                               self.rng.uniform(120.0, 162.0),
                               vy=self.rng.uniform(-38.0, -20.0), life=self.rng.uniform(1.0, 1.8),
                               color=self.rng.choice((WHITE, WHITE, PINK, YELLOW, LGRAY)),
                               size=self.rng.choice((2, 3, 4)),
                               phase=self.rng.uniform(0.0, math.tau), sway=self.rng.uniform(6.0, 16.0))

        # ---- input: sprinkle food -----------------------------------------
        if inp.pressed:
            self._drop(inp.px, inp.py)
            self.drop_cd = 0.28
        elif inp.held:
            self.drop_cd -= dt
            if self.drop_cd <= 0.0:
                self.drop_cd = 0.28
                self._drop(inp.px, inp.py)
        else:
            self.drop_cd = 0.0
        if inp.any_pressed:
            self._drop(self.rng.uniform(36.0, WIDTH - 36.0), self.rng.uniform(50.0, 116.0))

        # ---- food slowly sinks --------------------------------------------
        for f in self.food:
            f["life"] -= dt
            if not f["landed"]:
                f["y"] += f["vy"] * dt
                if f["y"] >= self.SAND_Y - 8.0:
                    f["y"] = self.SAND_Y - 8.0
                    f["landed"] = True
        gone = [f for f in self.food if f["life"] <= 0.0]
        for f in gone:
            self.food.remove(f)
            self._burst_stars(f["x"], f["y"], n=3, speed=28.0, colors=(YELLOW, WHITE, CREAM))
            self.play(3, SND_POP)

        # ---- fish swim and look for a snack --------------------------------
        for fish in self.fish:
            target_f = None
            best = 1e18
            for f in self.food:
                d = (f["x"] - fish["x"]) ** 2 + (f["y"] - fish["y"]) ** 2
                if d < best:
                    best = d
                    target_f = f
            if target_f is not None:
                dx = target_f["x"] - fish["x"]
                dy = target_f["y"] - fish["y"]
                dist = math.hypot(dx, dy) or 1.0
                k = min(1.0, dt * 3.4)
                fish["vx"] += (dx / dist * 84.0 - fish["vx"]) * k
                fish["vy"] += (dy / dist * 84.0 - fish["vy"]) * k
            else:
                k = min(1.0, dt * 2.0)
                fish["vx"] += (fish["base_vx"] - fish["vx"]) * k
                fish["vy"] += (0.0 - fish["vy"]) * k
            fish["x"] += fish["vx"] * dt
            fish["y"] += fish["vy"] * dt
            if fish["x"] < 26.0:
                fish["x"] = 26.0
                if fish["vx"] < 0.0:
                    fish["vx"] = -fish["vx"] * 0.4
                fish["base_vx"] = abs(fish["base_vx"])
            elif fish["x"] > WIDTH - 26.0:
                fish["x"] = WIDTH - 26.0
                if fish["vx"] > 0.0:
                    fish["vx"] = -fish["vx"] * 0.4
                fish["base_vx"] = -abs(fish["base_vx"])
            if fish["y"] < 46.0:
                fish["y"] = 46.0
                fish["vy"] = max(0.0, fish["vy"])
            elif fish["y"] > self.SAND_Y - 24.0:
                fish["y"] = self.SAND_Y - 24.0
                fish["vy"] = min(0.0, fish["vy"])
            if abs(fish["vx"]) > 5.0:
                fish["dir"] = 1 if fish["vx"] > 0.0 else -1
            elif fish["base_vx"] != 0.0:
                fish["dir"] = 1 if fish["base_vx"] > 0.0 else -1
            if fish["mouth_t"] > 0.0:
                fish["mouth_t"] = max(0.0, fish["mouth_t"] - dt)
            if fish["happy"] > 0.0:
                fish["happy"] -= dt
            if target_f is not None:
                reach = fish["size"] + 8.0
                if (target_f["x"] - fish["x"]) ** 2 + (target_f["y"] - fish["y"]) ** 2 <= reach ** 2:
                    self._eat(fish, target_f)
            if self.rng.random() < dt * 0.45:
                self._emit("bubble", fish["x"] + fish["dir"] * fish["size"], fish["y"] - 2.0,
                           vy=self.rng.uniform(-22.0, -12.0), life=self.rng.uniform(0.7, 1.2),
                           color=WHITE, size=self.rng.choice((1, 2)),
                           phase=self.rng.uniform(0.0, math.tau), sway=4.0)

        # ambient bubbles from the sand
        self.bubble_t -= dt
        if self.bubble_t <= 0.0:
            self.bubble_t = self.rng.uniform(0.3, 0.55)
            self._emit("bubble", self.rng.uniform(14.0, WIDTH - 14.0),
                       self.rng.uniform(140.0, 166.0),
                       vy=self.rng.uniform(-24.0, -12.0), life=self.rng.uniform(0.9, 1.5),
                       color=self.rng.choice((WHITE, WHITE, LGRAY)),
                       size=self.rng.choice((2, 2, 3, 4)),
                       phase=self.rng.uniform(0.0, math.tau), sway=self.rng.uniform(6.0, 14.0))
        self._update_particles(dt)

    # ---- drawing ---------------------------------------------------------
    def _draw_fish(self, f, t):
        cx = int(round(f["x"]))
        cy = int(round(f["y"] + math.sin(t * 2.3 + f["phase"]) * 1.5))
        d = f["dir"]
        size = f["size"]
        happy = f["happy"] > 0.0
        rx = int(round(size * (1.0 + (0.06 if happy else 0.02) * math.sin(t * 10.0 + f["phase"]))))
        ry = int(round(size * 0.64))
        # tail
        back = cx - d * (rx - 2)
        wag = math.sin(t * (12.0 if happy else 6.5) + f["tail"]) * (5.0 if happy else 3.5)
        tipx = back - d * 9
        tipy = cy + int(round(wag))
        pyxel.tri(back, cy - ry, back, cy + ry, tipx, tipy, NAVY)
        pyxel.tri(back, cy - ry + 3, back, cy + ry - 3, tipx + d * 2, cy + int(round(wag * 0.7)),
                  f["fin"])
        # dorsal fin
        pyxel.tri(cx - d * int(rx * 0.45), cy - ry + 1, cx + d * int(rx * 0.28), cy - ry + 1,
                  cx - d * int(rx * 0.1) - 2, cy - ry - 6, NAVY)
        pyxel.tri(cx - d * int(rx * 0.3), cy - ry + 2, cx + d * int(rx * 0.15), cy - ry + 2,
                  cx - d * 2, cy - ry - 3, f["fin"])
        # body
        pyxel.elli(cx - rx - 2, cy - ry - 2, rx * 2 + 4, ry * 2 + 4, NAVY)
        pyxel.elli(cx - rx, cy - ry, rx * 2, ry * 2, f["fill"])
        # stripes
        hh = max(2, int(ry * 0.76))
        pyxel.rect(cx - 2, cy - hh, 3, hh * 2, f["stripe"])
        bx = cx - d * int(rx * 0.5)
        hh2 = max(2, int(ry * 0.52))
        pyxel.rect(bx - 1, cy - hh2, 2, hh2 * 2, f["stripe"])
        # eye
        ex = cx + d * max(4, int(rx * 0.45))
        ey = cy - max(1, int(ry * 0.3))
        if happy:
            pyxel.line(ex - 3, ey + 1, ex, ey - 2, NAVY)
            pyxel.line(ex, ey - 2, ex + 3, ey + 1, NAVY)
        else:
            pyxel.circ(ex, ey, 3, WHITE)
            pyxel.circ(ex + d, ey, 2, NAVY)
            pyxel.pset(ex + d - 1, ey - 1, WHITE)
        # mouth
        mx = cx + d * (rx - 1)
        my = cy + 2
        if f["mouth_t"] > 0.0 or happy:
            pyxel.circ(mx, my, 3, NAVY)
            pyxel.circ(mx, my, 2, PINK)
        else:
            pyxel.line(mx - d * 3, my, mx, my + 2, NAVY)
        # cheek
        cheek = CRIMSON if f["fill"] == PINK else PINK
        pyxel.circ(cx + d * int(rx * 0.15), cy + int(ry * 0.42), 2, cheek)

    def draw(self):
        t = self.app.time
        # water
        pyxel.rect(0, 0, WIDTH, HEIGHT, SLATE)
        # gentle surface shimmer near the top
        for x in range(0, WIDTH, 4):
            y1 = 7.0 + math.sin(x * 0.09 + t * 2.0) * 2.0
            y2 = 7.0 + math.sin((x + 4) * 0.09 + t * 2.0) * 2.0
            pyxel.line(x, int(round(y1)), x + 4, int(round(y2)), LGRAY)
        # swaying seaweed
        for base, h, ph in ((20, 60, 0.0), (222, 52, 1.7), (32, 34, 3.1), (210, 30, 4.4)):
            for k in range(h // 8):
                yy = 152 - k * 8
                sway = math.sin(t * 1.5 + k * 0.65 + ph) * (2.0 + k * 0.5)
                xx = int(round(base + sway))
                pyxel.elli(xx - 4, yy - 9, 8, 11, TEAL)
                pyxel.elli(xx - 2, yy - 7, 4, 7, MINT)
        # sand
        pyxel.elli(-40, 142, 180, 46, CREAM)
        pyxel.elli(100, 146, 190, 44, CREAM)
        pyxel.rect(0, 164, WIDTH, 16, CREAM)
        for ry, x0, x1 in ((156, 20, 70), (162, 96, 150), (172, 40, 100),
                           (174, 160, 214), (160, 188, 212)):
            pyxel.line(x0, ry, x1, ry, BROWN)
        # coral
        for bx, by, tx, ty in ((60, 152, 52, 136), (60, 150, 60, 130), (61, 152, 70, 138)):
            pyxel.line(bx, by, tx, ty, CRIMSON)
            pyxel.line(bx + 1, by, tx + 1, ty, CRIMSON)
            pyxel.circ(tx, ty, 4, CRIMSON)
            pyxel.circ(tx - 1, ty - 1, 2, PINK)
        # rock
        pyxel.elli(176, 142, 34, 20, NAVY)
        pyxel.elli(178, 143, 30, 17, GRAY)
        pyxel.elli(184, 144, 12, 6, LGRAY)
        # starfish + pebbles
        draw_star(124, 168, 4, CRIMSON, CREAM)
        for px, py, col in self.pebbles:
            pyxel.circ(int(px), int(py), 2, col)
        # fish food
        for f in self.food:
            fx = int(round(f["x"] + math.sin(t * 3.0 + f["phase"]) * 1.0))
            fy = int(round(f["y"]))
            pyxel.circ(fx, fy, 3, BROWN)
            pyxel.circ(fx, fy, 2, YELLOW)
            pyxel.pset(fx - 1, fy - 1, WHITE)
        # fish
        for f in self.fish:
            self._draw_fish(f, t)
        self._draw_particles()


# ---------------------------------------------------------------------------
# Activity 12: DRIVE - hop along the road in a little car and catch stars
# ---------------------------------------------------------------------------


class DriveActivity(Activity):
    CAR_X = 60.0
    WHEEL_Y = 164.0
    SPEED = 96.0
    GRAV = 390.0
    JUMP_V = 132.0
    STARS_NEEDED = 5
    STAR_GAP = 118.0
    FRIEND_WRAP = 1440.0
    COLLECT_R = 27.0
    PARTY_LEN = 2.0

    def setup(self):
        self.scroll = 0.0
        self.wheel_rot = 0.0
        self.z = 0.0
        self.vz = 0.0
        self.land_t = 0.0
        self.puff_t = 0.0
        self.stars_collected = 0
        self.note_i = 0
        self.party_t = 0.0
        self.puni = Creature(self, "puni", self.CAR_X, 128.0, 12, 0.5)
        self.puni.move_t = 1e9
        self.puni.note_t = 1e9
        self.clouds = ((40.0, 28.0, 1.0, 0.07), (132.0, 46.0, 0.8, 0.05),
                       (212.0, 22.0, 0.6, 0.09))
        self.stars = []
        for i in range(6):
            self.stars.append({
                "wx": 190.0 + i * self.STAR_GAP,
                "y": 98.0 if i % 2 == 0 else 90.0,
                "taken": False, "phase": i * 1.3,
            })
        self.friends = []
        for i, kind in enumerate(("kero", "usa", "piyo")):
            c = Creature(self, kind, 0.0, 130.0, 11, i * 1.4 + 0.3)
            c.move_t = 1e9
            c.note_t = 1e9
            c.blink_t = self.rng.uniform(1.2, 3.0)
            self.friends.append({
                "wx": 300.0 + i * 480.0, "kind": kind, "greeted": False,
                "phase": self.rng.uniform(0.0, math.tau), "c": c,
            })
        self.decor = []
        for i in range(5):
            self.decor.append({
                "wx": 80.0 + i * 176.0 + self.rng.uniform(-18.0, 18.0),
                "kind": i % 2, "phase": self.rng.uniform(0.0, math.tau),
            })
        self.tufts = []
        for i in range(9):
            self.tufts.append((i * 29.0 + self.rng.uniform(0.0, 10.0),
                               139.0 if i % 3 else 143.0, i % 3))

    def enter(self):
        pass

    def _exhaust(self, n=1):
        for _ in range(n):
            self._emit("bubble", self.CAR_X - 30.0 + self.rng.uniform(-2.0, 2.0),
                       self.WHEEL_Y - self.z - 9.0 + self.rng.uniform(-2.0, 2.0),
                       vy=self.rng.uniform(4.0, 14.0), life=self.rng.uniform(0.3, 0.5),
                       color=self.rng.choice((LGRAY, LGRAY, WHITE)),
                       size=self.rng.choice((2, 2, 3)),
                       phase=self.rng.uniform(0.0, math.tau), sway=self.rng.uniform(3.0, 8.0))

    def _collect_star(self, sx, sy):
        self._ring(sx, sy, 5, 30, YELLOW, 0.3)
        self._burst_all(sx, sy, n=8, speed=52.0, colors=(YELLOW, WHITE, PINK, MINT))
        self._hearts(sx, sy - 10.0, n=1)
        self.play(2, SND_NOTE_BASE + (self.note_i % 8))
        self.note_i += 1
        self.play(3, SND_SPARKLE)
        self.puni.happy = max(self.puni.happy, 0.85)
        if self.party_t > 0.0:
            return
        self.stars_collected += 1
        if self.stars_collected >= self.STARS_NEEDED:
            self._start_party()

    def _start_party(self):
        self.party_t = self.PARTY_LEN
        self.stars_collected = self.STARS_NEEDED
        self._confetti(36)
        self._ring(self.CAR_X, 128.0 - self.z, 10, 80, YELLOW, 0.5)
        self._ring(self.CAR_X, 128.0 - self.z, 6, 64, WHITE, 0.42)
        self._burst_all(self.CAR_X, 110.0 - self.z, n=14, speed=66.0,
                        colors=(YELLOW, WHITE, PINK, MINT, SLATE))
        self._hearts(self.CAR_X, 102.0 - self.z, n=3)
        self.queue(0.05, 3, SND_FANFARE)
        self.puni.happy = 2.0

    def update(self, dt, inp):
        self.scroll += self.SPEED * dt
        self.wheel_rot += self.SPEED * dt * 0.23
        if self.party_t > 0.0:
            self.party_t = max(0.0, self.party_t - dt)
            if self.party_t == 0.0:
                self.stars_collected = 0
                self.note_i = 0
                self.play(3, SND_POP)
        if self.land_t > 0.0:
            self.land_t = max(0.0, self.land_t - dt)

        # ---- hop! ----------------------------------------------------------
        if inp.pressed or inp.any_pressed:
            if self.z <= 0.0:
                self.z = 0.01
                self.vz = self.JUMP_V
            elif self.vz < 60.0:
                self.vz = min(self.JUMP_V, self.vz + 78.0)
            self.puni.happy = max(self.puni.happy, 0.85)
            self.puni.sq = min(1.25, self.puni.sq + 0.4)
            self.play(3, SND_TOOT)
            self._exhaust(2)
            self._burst_stars(self.CAR_X - 26.0, self.WHEEL_Y - self.z - 8.0, n=2, speed=30.0,
                              colors=(WHITE, YELLOW, LGRAY))
        if self.z > 0.0 or self.vz > 0.0:
            self.vz -= self.GRAV * dt
            self.z += self.vz * dt
            if self.z <= 0.0:
                self.z = 0.0
                self.vz = 0.0
                self.land_t = 0.18
                self.puni.sq = min(1.25, self.puni.sq + 0.5)
                self._burst_stars(self.CAR_X, self.WHEEL_Y - 6.0, n=3, speed=28.0,
                                  colors=(WHITE, YELLOW, LGRAY))
                self._exhaust(3)

        # little exhaust puffs trailing behind the car
        self.puff_t -= dt
        if self.puff_t <= 0.0:
            self.puff_t = 0.14
            self._exhaust(1)

        self.puni.update(dt)
        self.puni.x = self.CAR_X
        self.puni.y = 128.0 - self.z
        self.puni.tx, self.puni.ty = self.puni.x, self.puni.y
        self.puni.z = 0.0
        self.puni.vz = 0.0

        # ---- stars along the road -------------------------------------------
        hx, hy = self.CAR_X, 128.0 - self.z
        for i, st in enumerate(self.stars):
            sx = st["wx"] - self.scroll
            if not st["taken"] and (sx - hx) ** 2 + (st["y"] - hy) ** 2 <= self.COLLECT_R ** 2:
                st["taken"] = True
                self._collect_star(sx, st["y"])
            if sx < -30.0:
                st["wx"] += len(self.stars) * self.STAR_GAP
                st["taken"] = False
                st["y"] = 98.0 if i % 2 == 0 else 90.0
                st["phase"] += 1.3

        # ---- friends waving from the roadside --------------------------------
        for fr in self.friends:
            sx = fr["wx"] - self.scroll
            c = fr["c"]
            if -30.0 <= sx <= WIDTH + 30.0:
                c.x = sx
                c.y = 130.0
                c.tx, c.ty = sx, 130.0
                c.update(dt)
                if not fr["greeted"] and abs(sx - self.CAR_X) <= 26.0:
                    fr["greeted"] = True
                    c.happy = 1.0
                    c.sq = 0.7
                    c.sq_v = 0.0
                    if c.z <= 0.3:
                        c.vz = 72.0
                    self._hearts(sx, 112.0, n=2)
                    self._burst_all(sx, 118.0, n=6, speed=44.0,
                                    colors=(YELLOW, WHITE, PINK, MINT, ACCENTS[fr["kind"]]))
                    self.play(2, SND_NOTE_BASE + (self.note_i % 8))
                    self.note_i += 1
                    self.play(3, VOICE[fr["kind"]])
            elif sx < -30.0:
                fr["wx"] += self.FRIEND_WRAP
                fr["greeted"] = False

        self._update_particles(dt)

    # ---- drawing ---------------------------------------------------------
    def _draw_decor(self, sx, d, t):
        x = int(round(sx))
        sway = int(round(math.sin(t * 2.0 + d["phase"]) * 1.2))
        if d["kind"] == 0:
            pyxel.rect(x - 2, 118, 5, 22, MAROON)
            pyxel.rect(x - 2, 118, 2, 22, BROWN)
            for ox, oy, r in ((-8, -8, 10), (8, -8, 10), (0, -16, 12)):
                pyxel.circ(x + ox + sway, 118 + oy, r + 2, TEAL)
            for ox, oy, r in ((-8, -8, 10), (8, -8, 10), (0, -16, 12)):
                pyxel.circ(x + ox + sway, 118 + oy, r, MINT)
            pyxel.circ(x - 7 + sway, 101, 2, CRIMSON)
            pyxel.circ(x + 6 + sway, 111, 2, CRIMSON)
            pyxel.pset(x - 8 + sway, 100, WHITE)
        else:
            for ox, r, lift in ((-9, 8, 0), (0, 10, 2), (9, 8, 0)):
                pyxel.circ(x + ox, 140 - lift, r + 2, TEAL)
            for ox, r, lift in ((-9, 8, 0), (0, 10, 2), (9, 8, 0)):
                pyxel.circ(x + ox, 140 - lift, r, MINT)
            pyxel.circ(x - 6, 138, 2, YELLOW)
            pyxel.circ(x + 5, 135, 2, WHITE)
            pyxel.circ(x + 2, 143, 2, PINK)

    def _draw_world(self, t):
        # sky, sun and clouds
        pyxel.rect(0, 0, WIDTH, 148, SLATE)
        pyxel.circ(212, 30, 14, YELLOW)
        pyxel.circ(207, 25, 4, CREAM)
        for cx0, cy0, sc, sp in self.clouds:
            cx = (cx0 - self.scroll * sp) % (WIDTH + 70.0) - 35.0
            _cloud(cx, cy0, sc, WHITE)
        # far rolling hills
        off = (self.scroll * 0.22) % 150.0
        for k in (-1, 0, 1, 2):
            hx = k * 150.0 - off
            pyxel.elli(int(round(hx)), 94, 180, 48, TEAL)
        # bright meadow verge
        off2 = (self.scroll * 0.45) % 120.0
        for k in (-1, 0, 1, 2, 3):
            gx = k * 120.0 - off2
            pyxel.elli(int(round(gx)), 124, 140, 26, MINT)
        pyxel.rect(0, 134, WIDTH, 14, MINT)
        # tufts and daisies on the meadow
        for wx, wy, kind in self.tufts:
            x = int(round((wx - self.scroll * 0.8) % (WIDTH + 24.0) - 12.0))
            yi = int(wy)
            if kind == 0:
                pyxel.line(x, yi, x, yi - 5, TEAL)
                pyxel.line(x, yi, x - 2, yi - 4, TEAL)
                pyxel.line(x, yi, x + 2, yi - 4, TEAL)
            elif kind == 1:
                pyxel.line(x, yi + 2, x, yi + 6, TEAL)
                pyxel.circ(x, yi, 2, WHITE)
                pyxel.pset(x, yi, YELLOW)
            else:
                pyxel.line(x, yi + 2, x, yi + 6, TEAL)
                pyxel.circ(x, yi, 2, YELLOW)
                pyxel.pset(x, yi, BROWN)
        # trees and bushes by the road
        for d in self.decor:
            sx = d["wx"] - self.scroll
            if -34.0 <= sx <= WIDTH + 34.0:
                self._draw_decor(sx, d, t)
        # the road
        pyxel.rect(0, 148, WIDTH, 32, BLUE)
        pyxel.rect(0, 148, WIDTH, 2, CREAM)
        off3 = self.scroll % 56.0
        for k in range(-1, 6):
            dx = k * 56.0 - off3 + 10.0
            if -24.0 <= dx <= WIDTH:
                pyxel.rect(int(round(dx)), 173, 22, 3, YELLOW)

    def _draw_car(self, t):
        cx = self.CAR_X
        z = self.z
        wy = self.WHEEL_Y - z          # wheel bottom
        wcy = wy - 8.0                 # wheel centre
        by = wy - 10.0                 # body bottom
        # soft shadow on the road
        sw = max(22, int(46 - z * 0.5))
        pyxel.elli(int(cx - sw / 2.0), 160, sw, 7, NAVY)
        # Puni at the wheel (the car body hides the lower half)
        p = self.puni
        p.x = cx
        p.y = 128.0 - z
        p.z = 0.0
        p.vz = 0.0
        p.draw(BLUE)
        # windshield
        pyxel.rect(int(cx) + 13, int(by) - 24, 9, 13, NAVY)
        pyxel.rect(int(cx) + 14, int(by) - 23, 7, 11, SLATE)
        pyxel.line(int(cx) + 15, int(by) - 22, int(cx) + 15, int(by) - 17, WHITE)
        # car body
        pyxel.elli(int(cx - 31), int(by) - 18, 62, 20, NAVY)
        pyxel.elli(int(cx - 29), int(by) - 16, 58, 16, CRIMSON)
        pyxel.elli(int(cx - 23), int(by) - 15, 28, 4, PINK)
        pyxel.circ(int(cx) + 25, int(by) - 6, 3, YELLOW)
        pyxel.pset(int(cx) + 24, int(by) - 7, WHITE)
        draw_star(int(cx) - 8, int(by) - 7, 3, YELLOW, WHITE)
        pyxel.rect(int(cx) - 28, int(by) - 8, 3, 4, CREAM)
        # wheels
        for wx in (cx - 16.0, cx + 16.0):
            pyxel.circ(int(wx), int(wcy), 8, NAVY)
            pyxel.circ(int(wx), int(wcy), 5, LGRAY)
            pyxel.circ(int(wx), int(wcy), 2, NAVY)
            for k in range(4):
                a = self.wheel_rot + k * math.pi / 2.0
                pyxel.line(int(wx + math.cos(a) * 2.5), int(wcy + math.sin(a) * 2.5),
                           int(wx + math.cos(a) * 4.6), int(wcy + math.sin(a) * 4.6), NAVY)

    def draw(self):
        t = self.app.time
        self._draw_world(t)
        # friends on the verge
        for fr in self.friends:
            sx = fr["wx"] - self.scroll
            if -24.0 <= sx <= WIDTH + 24.0:
                c = fr["c"]
                c.x = sx
                c.draw(TEAL)
        # stars
        for i, st in enumerate(self.stars):
            if st["taken"]:
                continue
            sx = st["wx"] - self.scroll
            if sx < -16.0 or sx > WIDTH + 16.0:
                continue
            y = st["y"] + math.sin(t * 3.2 + st["phase"]) * 2.0
            if (int(t * 6.0) + i) % 3 == 0:
                sparkle(sx, y, WHITE, 7)
            draw_star(sx, y, 5, YELLOW, WHITE)
        self._draw_car(t)
        draw_star_row(120.0, 14.0, self.STARS_NEEDED, self.stars_collected,
                      empty_col=NAVY, gap=12)
        self._draw_particles()


# ---------------------------------------------------------------------------
# Menu: a swipeable deck of twelve big picture cards
# ---------------------------------------------------------------------------


class ZoomPen:
    """Draw through a scaled, translated window (for the big picture cards)."""

    __slots__ = ("dst", "ox", "oy", "scale")

    def __init__(self, dst, ox, oy, scale=2):
        self.dst = dst
        self.ox, self.oy = ox, oy
        self.scale = scale

    def pset(self, x, y, col):
        s = self.scale
        self.dst.pset(self.ox + int(round(x * s)), self.oy + int(round(y * s)), col)

    def line(self, x1, y1, x2, y2, col):
        s = self.scale
        self.dst.line(self.ox + int(round(x1 * s)), self.oy + int(round(y1 * s)),
                      self.ox + int(round(x2 * s)), self.oy + int(round(y2 * s)), col)

    def rect(self, x, y, w, h, col):
        s = self.scale
        self.dst.rect(self.ox + int(round(x * s)), self.oy + int(round(y * s)),
                      int(round(w * s)), int(round(h * s)), col)

    def rectb(self, x, y, w, h, col):
        s = self.scale
        self.dst.rectb(self.ox + int(round(x * s)), self.oy + int(round(y * s)),
                       int(round(w * s)), int(round(h * s)), col)

    def circ(self, x, y, r, col):
        s = self.scale
        self.dst.circ(self.ox + int(round(x * s)), self.oy + int(round(y * s)),
                      int(round(r * s)), col)

    def circb(self, x, y, r, col):
        s = self.scale
        self.dst.circb(self.ox + int(round(x * s)), self.oy + int(round(y * s)),
                       int(round(r * s)), col)

    def elli(self, x, y, w, h, col):
        s = self.scale
        self.dst.elli(self.ox + int(round(x * s)), self.oy + int(round(y * s)),
                      int(round(w * s)), int(round(h * s)), col)

    def tri(self, x1, y1, x2, y2, x3, y3, col):
        s = self.scale
        self.dst.tri(self.ox + int(round(x1 * s)), self.oy + int(round(y1 * s)),
                     self.ox + int(round(x2 * s)), self.oy + int(round(y2 * s)),
                     self.ox + int(round(x3 * s)), self.oy + int(round(y3 * s)), col)


class MenuActivity(Activity):
    """One big picture card at a time.

    Swipe the deck left and right like a picture-book page (or tap the big
    round arrows, or use the arrow keys) and tap the big card in the middle
    to start.  Neighbouring cards peek in from the screen edges so it is
    obvious there are more games to either side.
    """

    CARD_W, CARD_H = 124, 100
    CARD_Y = 32
    SPACING = 150.0
    ICON_Y = 43
    LABEL_Y = 85
    ARROW_L = (22, 155)
    ARROW_R = (218, 155)
    ARROW_VIS = 14
    ARROW_HIT = 22.0
    DOT_Y = 155
    DOT_GAP = 7.0
    TAP_SLOP = 10.0
    FLICK_MIN = 26.0
    SNAP_K = 13.0
    HINT_DELAY = 1.6
    # (label, scene index, card / wipe colour, border & label colour)
    TILES = (
        ("POKE", 1, PINK, CRIMSON),
        ("BALLOONS", 2, YELLOW, BROWN),
        ("SCRIBBLE", 3, MINT, TEAL),
        ("BUBBLES", 4, SLATE, NAVY),
        ("BLOCKS", 5, YELLOW, MAROON),
        ("MUSIC", 6, PURPLE, NAVY),
        ("PEEKABOO", 7, MINT, NAVY),
        ("COLORING", 8, PINK, PURPLE),
        ("MOLE", 9, BROWN, MAROON),
        ("TARGET", 10, CRIMSON, NAVY),
        ("AQUARIUM", 11, SLATE, NAVY),
        ("DRIVE", 12, YELLOW, MAROON),
    )

    def setup(self):
        self.sel = 0
        self.pos = 0.0
        self.target = 0.0
        self.drag = None
        self.idle_t = 0.0
        self.clouds = DEFAULT_CLOUDS

    def enter(self):
        self.drag = None
        self.idle_t = 0.0
        # come back to the card that was just played, neatly centred
        self.pos = float(self.target)
        self.sel = int(round(self.pos)) % len(self.TILES)

    def _set_sel(self, new_sel, tick=True):
        new_sel %= len(self.TILES)
        if new_sel != self.sel:
            self.sel = new_sel
            if tick:
                self.play(2, SND_NOTE_BASE + (self.sel % 8))

    def _go(self, delta):
        if self.drag is not None or delta == 0:
            return
        base = int(round(self.target))
        self.target = float(base + delta)
        self._set_sel(int(self.target))

    def _finish_swipe(self, d, x, y):
        dx = x - d["x0"]
        base = int(round(d["pos0"]))
        nearest = int(round(self.pos))
        if abs(dx) >= self.FLICK_MIN and nearest == base:
            # dragging left brings the card on the right into the middle
            nearest = base + (1 if dx < 0.0 else -1)
        self.target = float(nearest)
        self._set_sel(nearest)

    def _finish_tap(self, x, y):
        top = self.CARD_Y - 8.0
        bottom = self.CARD_Y + self.CARD_H + 8.0
        if not (top <= y <= bottom):
            return
        half = self.CARD_W / 2.0
        if x < 120.0 - half - 4.0:
            self._go(-1)
        elif x > 120.0 + half + 4.0:
            self._go(1)
        else:
            self._open(self.sel)

    def _open(self, i):
        i %= len(self.TILES)
        self.sel = i
        self.pos = float(i)
        self.target = float(i)
        self.drag = None
        self.idle_t = 0.0
        self.play(3, SND_SPARKLE)
        self.play(2, SND_NOTE_BASE + (i % 8))
        fill = self.TILES[i][2]
        self.app.start_wipe(self.TILES[i][1], 120.0, self.CARD_Y + self.CARD_H / 2.0, fill)

    def update(self, dt, inp):
        L = len(self.TILES)
        down = bool(inp.held or inp.pressed)
        active = bool(inp.pressed or inp.held or inp.left_p or inp.right_p or inp.confirm_p)

        # ---- press: big arrows, or grab the deck ---------------------------
        if inp.pressed and self.drag is None:
            lx, ly = self.ARROW_L
            rx, ry = self.ARROW_R
            if (inp.px - lx) ** 2 + (inp.py - ly) ** 2 <= self.ARROW_HIT ** 2:
                self._ring(lx, ly, 6, 24, WHITE, 0.25)
                self._go(-1)
            elif (inp.px - rx) ** 2 + (inp.py - ry) ** 2 <= self.ARROW_HIT ** 2:
                self._ring(rx, ry, 6, 24, WHITE, 0.25)
                self._go(1)
            elif self.CARD_Y - 8 <= inp.py <= self.CARD_Y + self.CARD_H + 8:
                snap = float(round(self.pos))
                if abs(snap - self.pos) > 0.001:
                    self.pos = snap
                    self.target = snap
                    self._set_sel(int(snap))
                self.drag = {"x0": inp.px, "y0": inp.py, "x": inp.px, "y": inp.py,
                             "pos0": self.pos, "moved": False}
                self.target = self.pos
            else:
                self._ring(inp.px, inp.py, 2, 10, WHITE, 0.22)

        # ---- drag the deck with the finger ----------------------------------
        if self.drag is not None:
            d = self.drag
            if inp.held:
                d["x"], d["y"] = inp.px, inp.py
                dx = inp.px - d["x0"]
                dy = inp.py - d["y0"]
                if not d["moved"] and (abs(dx) > self.TAP_SLOP or abs(dy) > self.TAP_SLOP):
                    d["moved"] = True
                if d["moved"]:
                    self.pos = d["pos0"] - dx / self.SPACING
                    self.target = self.pos
                    self._set_sel(int(round(self.pos)))
                    if self.frame % 2 == 0:
                        self._emit("star", inp.px, inp.py,
                                   vx=self.rng.uniform(-8.0, 8.0),
                                   vy=self.rng.uniform(-10.0, 6.0), life=0.3,
                                   color=self.rng.choice((WHITE, YELLOW, PINK, MINT)),
                                   size=1)
            if not down:
                # finger lifted (or a synthetic click with no held frame)
                self.drag = None
                if d["moved"]:
                    self._finish_swipe(d, inp.px, inp.py)
                else:
                    self._finish_tap(d["x0"], d["y0"])

        # ---- keyboard / gamepad ---------------------------------------------
        if self.drag is None and not inp.held and not inp.pressed:
            if inp.left_p:
                self._go(-1)
            elif inp.right_p:
                self._go(1)
            if inp.confirm_p:
                self._open(self.sel)
                self._update_particles(dt)
                return

        # ---- ease the deck toward its resting card --------------------------
        if self.drag is None:
            k = min(1.0, dt * self.SNAP_K)
            self.pos += (self.target - self.pos) * k
            if abs(self.target - self.pos) < 0.002:
                self.pos = self.target

        if active:
            self.idle_t = 0.0
        else:
            self.idle_t += dt
        self._update_particles(dt)

    # ---- drawing ---------------------------------------------------------
    def _draw_card(self, idx, cx, selected, t):
        label, scene_idx, fill, edge = self.TILES[idx]
        x = int(round(cx)) - self.CARD_W // 2
        top = self.CARD_Y
        if selected:
            bob = int(round(math.sin(t * 3.2) * 1.2)) - 2
        else:
            bob = 0
        y = top + bob
        pyxel.rect(x + 4, top + 6, self.CARD_W, self.CARD_H, BROWN)
        if selected:
            pulse = 1 if (self.frame // 8) % 2 == 0 else 0
            pyxel.rectb(x - 4 - pulse, y - 4 - pulse, self.CARD_W + 8 + pulse * 2,
                        self.CARD_H + 8 + pulse * 2, YELLOW)
            pyxel.rectb(x - 5 - pulse, y - 5 - pulse, self.CARD_W + 10 + pulse * 2,
                        self.CARD_H + 10 + pulse * 2, WHITE)
        pyxel.rect(x, y, self.CARD_W, self.CARD_H, edge)
        pyxel.rect(x + 2, y + 2, self.CARD_W - 4, self.CARD_H - 4, CREAM)
        pyxel.rect(x + 2, y + 2, self.CARD_W - 4, 4, fill)
        pen = ZoomPen(pyxel, x + self.CARD_W // 2, y + self.ICON_Y, 2)
        getattr(self, self.ICONS[idx])(pen, 0, 0, t)
        lx = x + self.CARD_W // 2 - len(label) * 2
        pyxel.text(lx, y + self.LABEL_Y, label, edge)

    def _draw_bars(self, t):
        for (ax, ay), dirn in ((self.ARROW_L, -1), (self.ARROW_R, 1)):
            bob = int(round(math.sin(t * 4.0 + (0.0 if dirn < 0 else math.pi)) * 1.6))
            cxx = ax + dirn * bob
            pyxel.circ(cxx, ay + 2, self.ARROW_VIS, MAROON)
            pyxel.circ(cxx, ay, self.ARROW_VIS, CREAM)
            pyxel.circb(cxx, ay, self.ARROW_VIS, MAROON)
            pyxel.circb(cxx, ay, self.ARROW_VIS - 1, MAROON)
            if dirn < 0:
                pyxel.tri(cxx - 5, ay, cxx + 5, ay - 8, cxx + 5, ay + 8, CRIMSON)
            else:
                pyxel.tri(cxx + 5, ay, cxx - 5, ay - 8, cxx - 5, ay + 8, CRIMSON)
        # twelve little position dots (one per game, no numbers)
        L = len(self.TILES)
        x0 = 120.0 - (L - 1) * self.DOT_GAP / 2.0
        for i in range(L):
            dx = int(round(x0 + i * self.DOT_GAP))
            if i == self.sel:
                pyxel.circ(dx, self.DOT_Y, 4, WHITE)
                pyxel.circ(dx, self.DOT_Y, 3, CRIMSON)
                pyxel.pset(dx - 1, self.DOT_Y - 1, WHITE)
            else:
                pyxel.circ(dx, self.DOT_Y, 2, MAROON)

    def draw(self):
        t = self.app.time
        draw_day_bg(t, self.clouds, FLOWERS, TUFTS)
        self.app.big_text("PUNI PLAYROOM", 120, 11, YELLOW, scale=2, shadow=BROWN)
        sparkle(56, 10, YELLOW if (self.frame // 6) % 2 == 0 else WHITE, 2)
        sparkle(184, 10, YELLOW if (self.frame // 6 + 1) % 2 == 0 else WHITE, 2)

        L = len(self.TILES)
        center_k = int(round(self.pos if self.drag is not None else self.target))
        k0 = int(math.floor(self.pos)) - 1
        for k in range(k0, k0 + 4):
            if k == center_k:
                continue
            cx = 120.0 + (k - self.pos) * self.SPACING
            if cx + self.CARD_W * 0.5 < -6.0 or cx - self.CARD_W * 0.5 > WIDTH + 6.0:
                continue
            self._draw_card(k % L, cx, False, t)
        cx = 120.0 + (center_k - self.pos) * self.SPACING
        if cx + self.CARD_W * 0.5 > -6.0 and cx - self.CARD_W * 0.5 < WIDTH + 6.0:
            self._draw_card(self.sel, cx, True, t)

        self._draw_bars(t)

        # gentle pointing-hand hint when the deck is resting and nobody is touching
        if (self.idle_t > self.HINT_DELAY and self.drag is None
                and abs(self.target - self.pos) < 0.05):
            bob = int(round(math.sin(t * 6.0) * 2.5))
            hx, hy = 120 + 34, self.CARD_Y + 60 + bob
            pyxel.circ(hx + 6, hy + 7, 11, YELLOW)
            pyxel.circb(hx + 6, hy + 7, 11, WHITE)
            self.blit("hand", hx, hy)
        self._draw_particles()

    # ---- picture-card icons (drawn at 2x through a ZoomPen) --------------

    def _icon_poke(self, g, cx, cy, t):
        g.circ(cx, cy + 1, 14, CRIMSON)
        g.circ(cx, cy + 1, 12, PINK)
        g.elli(cx - 5, cy + 4, 11, 7, CREAM)
        g.line(cx, cy - 11, cx - 3, cy - 15, CRIMSON)
        g.circ(cx - 4, cy - 15, 2, CRIMSON)
        for sx in (-1, 1):
            g.circ(cx + sx * 5, cy - 1, 2, NAVY)
            g.pset(cx + sx * 5 - 1, cy - 2, WHITE)
        g.line(cx - 4, cy + 4, cx - 2, cy + 6, NAVY)
        g.line(cx - 2, cy + 6, cx, cy + 4, NAVY)
        g.line(cx, cy + 4, cx + 2, cy + 6, NAVY)
        g.line(cx + 2, cy + 6, cx + 4, cy + 4, NAVY)
        fx, fy = cx - 8, cy - 9
        for ox, oy in ((0, -3), (3, -1), (2, 2), (-2, 2), (-3, -1)):
            g.circ(fx + ox, fy + oy, 2, WHITE)
        g.circ(fx, fy, 2, YELLOW)
        sparkle(cx + 13, cy - 8, YELLOW, 2, g=g)

    def _icon_balloon(self, g, cx, cy, bx, by, r, fill, edge):
        g.elli(bx - r, by - int(r * 1.15), r * 2, int(r * 2.3), edge)
        g.elli(bx - r + 1, by - int(r * 1.15) + 1, r * 2 - 2, int(r * 2.3) - 2, fill)
        g.circ(bx - r // 3, by - r // 2, max(1, r // 4), WHITE)
        g.tri(bx - 2, by + int(r * 1.15), bx + 2, by + int(r * 1.15),
                  bx, by + int(r * 1.15) + 3, edge)
        g.line(bx, by + int(r * 1.15) + 3, bx + 1, by + int(r * 1.5) + 2, SLATE)

    def _icon_balloons(self, g, cx, cy, t):
        sw = int(round(math.sin(t * 2.0) * 1.5))
        self._icon_balloon(g, cx, cy, cx - 8 + sw, cy - 2, 6, MINT, TEAL)
        self._icon_balloon(g, cx, cy, cx + 8 - sw, cy - 4, 6, YELLOW, BROWN)
        self._icon_balloon(g, cx, cy, cx + 0 + sw, cy + 2, 6, PINK, CRIMSON)

    def _icon_scribble(self, g, cx, cy, t):
        g.rect(cx - 15, cy - 10, 30, 21, SLATE)
        g.rect(cx - 13, cy - 9, 26, 19, WHITE)
        cols = (CRIMSON, YELLOW, TEAL, BLUE, PURPLE)
        for k, col in enumerate(cols):
            pts = []
            for i in range(9):
                xx = cx - 11 + i * 2.6
                yy = cy + 5 - k * 2.6 + math.sin(i * 1.3 + k + t * 1.5) * 1.6
                pts.append((int(round(xx)), int(round(yy))))
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                g.line(x0, y0, x1, y1, col)
        g.rect(cx + 8, cy + 2, 12, 5, BLUE)
        g.rect(cx + 18, cy + 2, 3, 5, CRIMSON)
        g.pset(cx + 10, cy + 3, WHITE)
        g.line(cx + 8, cy + 2, cx + 5, cy + 4, BLUE)

    def _icon_bubbles(self, g, cx, cy, t):
        for sx in (-1, 1):
            ex = cx + sx * 6
            g.elli(ex - 4, cy - 18, 8, 15, SLATE)
            g.elli(ex - 3, cy - 17, 6, 13, WHITE)
            g.elli(ex - 1, cy - 14, 3, 8, PINK)
        g.elli(cx - 14, cy - 4, 28, 22, SLATE)
        g.elli(cx - 12, cy - 2, 24, 18, WHITE)
        for sx in (-1, 1):
            g.circ(cx + sx * 5, cy + 3, 2, NAVY)
            g.pset(cx + sx * 5 - 1, cy + 2, WHITE)
        g.circ(cx - 8, cy + 8, 2, PINK)
        g.circ(cx + 8, cy + 8, 2, PINK)
        g.elli(cx - 2, cy + 6, 4, 3, PINK)
        g.line(cx, cy + 9, cx - 2, cy + 11, NAVY)
        g.line(cx, cy + 9, cx + 2, cy + 11, NAVY)
        bump = int(round(math.sin(t * 3.0) * 1.5))
        draw_bubble(cx - 14, cy - 9 + bump, 4, WHITE, SLATE, g=g)
        draw_bubble(cx + 14, cy - 10 - bump, 5, WHITE, SLATE, g=g)
        draw_bubble(cx + 15, cy + 5 + bump, 3, WHITE, SLATE, g=g)
        draw_bubble(cx - 15, cy + 4 - bump, 2, WHITE, SLATE, g=g)

    def _block_icon(self, g, cx, cy, fill, edge, sym):
        g.rect(cx - 11, cy - 4, 24, 10, edge)
        g.rect(cx - 10, cy - 3, 22, 8, fill)
        if sym == 0:
            sparkle(cx + 1, cy + 1, WHITE, 2, g=g)
        elif sym == 1:
            draw_heart(cx - 1, cy - 1, WHITE, g=g)
        else:
            g.circ(cx - 5, cy + 1, 2, WHITE)
            g.circ(cx + 5, cy + 1, 2, WHITE)

    def _icon_blocks(self, g, cx, cy, t):
        wob = int(round(math.sin(t * 3.0) * 1.5))
        self._block_icon(g, cx + wob, cy + 8, PINK, CRIMSON, 1)
        self._block_icon(g, cx - wob // 2, cy - 3, YELLOW, BROWN, 2)
        self._block_icon(g, cx + wob, cy - 14, MINT, TEAL, 0)
        sparkle(cx + 18, cy - 16, YELLOW, 2, g=g)
        sparkle(cx - 17, cy - 5, WHITE, 1, g=g)

    def _icon_music(self, g, cx, cy, t):
        bx, by = cx - 3, cy + 3 + int(round(math.sin(t * 4.0) * 1.0))
        g.circ(bx, by, 13, NAVY)
        g.circ(bx, by, 11, CRIMSON)
        for k in range(6):
            ang = k * math.tau / 6.0 + 0.4
            g.pset(bx + int(math.cos(ang) * 12), by + int(math.sin(ang) * 12), YELLOW)
        g.circ(bx, by - 1, 8, BROWN)
        g.circ(bx, by - 2, 7, CREAM)
        g.circ(bx - 3, by - 3, 1, NAVY)
        g.circ(bx + 3, by - 3, 1, NAVY)
        g.line(bx - 2, by, bx, by + 2, NAVY)
        g.line(bx, by + 2, bx + 2, by, NAVY)
        g.circ(bx - 5, by, 1, PINK)
        g.circ(bx + 5, by, 1, PINK)
        draw_note(cx + 10, cy - 6, WHITE, g=g)
        draw_note(cx + 15, cy + 2, YELLOW, g=g)
        sparkle(cx - 13, cy - 9, WHITE, 1, g=g)

    def _icon_peekaboo(self, g, cx, cy, t):
        x = cx + int(round(math.sin(t * 2.4) * 1.2))
        # Kero peeking over a leafy bush
        for sx in (-1, 1):
            ex = x + sx * 5
            g.circ(ex, cy - 9, 5, TEAL)
            g.circ(ex, cy - 9, 4, MINT)
            g.circ(ex - sx, cy - 9, 2, WHITE)
            g.circ(ex - sx, cy - 8, 1, NAVY)
        g.elli(x - 11, cy - 10, 22, 19, TEAL)
        g.elli(x - 9, cy - 9, 18, 17, MINT)
        g.line(x - 5, cy - 1, x - 2, cy + 2, NAVY)
        g.line(x - 2, cy + 2, x, cy + 3, NAVY)
        g.line(x, cy + 3, x + 2, cy + 2, NAVY)
        g.line(x + 2, cy + 2, x + 5, cy - 1, NAVY)
        g.circ(x - 8, cy - 3, 2, PINK)
        g.circ(x + 8, cy - 3, 2, PINK)
        blobs = ((-9, 8, 6), (0, 6, 7), (9, 8, 6))
        for ox, oy, r in blobs:
            g.circ(cx + ox, cy + oy, r + 2, TEAL)
        for ox, oy, r in blobs:
            g.circ(cx + ox, cy + oy, r, MINT)
        g.circ(cx - 10, cy + 7, 2, WHITE)
        g.pset(cx - 10, cy + 7, YELLOW)
        g.circ(cx + 10, cy + 9, 2, PINK)
        g.pset(cx + 10, cy + 9, YELLOW)
        sparkle(cx + 16, cy - 13, YELLOW, 1, g=g)

    def _icon_coloring(self, g, cx, cy, t):
        # painter's palette
        g.elli(cx - 17, cy - 11, 34, 24, MAROON)
        g.elli(cx - 15, cy - 9, 30, 20, WHITE)
        g.circ(cx + 8, cy + 4, 4, NAVY)
        g.circ(cx + 8, cy + 4, 3, CREAM)
        for ox, oy, col in ((-9, -3, CRIMSON), (-2, -6, YELLOW), (5, -4, MINT),
                            (-8, 4, SLATE), (-1, 5, PINK)):
            g.circ(cx + ox, cy + oy, 3, col)
            g.pset(cx + ox - 1, cy + oy - 1, WHITE)
        # paintbrush
        g.line(cx + 5, cy + 13, cx + 13, cy + 3, MAROON)
        g.line(cx + 6, cy + 13, cx + 14, cy + 3, BROWN)
        g.circ(cx + 14, cy + 2, 3, NAVY)
        g.circ(cx + 14, cy + 2, 2, SLATE)
        sparkle(cx - 16, cy - 13, YELLOW, 1, g=g)

    def _icon_mole(self, g, cx, cy, t):
        my = cy + int(round(math.sin(t * 3.0) * 1.0))
        g.elli(cx - 17, cy + 8, 34, 10, MAROON)
        g.elli(cx - 13, cy + 8, 26, 6, NAVY)
        g.elli(cx - 11, my - 12, 22, 25, NAVY)
        g.elli(cx - 9, my - 10, 18, 21, MAROON)
        g.elli(cx - 6, my - 3, 12, 10, CREAM)
        g.circ(cx - 4, my - 5, 1, NAVY)
        g.circ(cx + 4, my - 5, 1, NAVY)
        g.circ(cx, my - 1, 2, CRIMSON)
        g.pset(cx - 1, my - 2, WHITE)
        g.line(cx - 2, my + 3, cx, my + 5, NAVY)
        g.line(cx, my + 5, cx + 2, my + 3, NAVY)
        g.elli(cx - 13, cy + 8, 26, 6, NAVY)
        for sx in (-11, 11):
            g.circ(cx + sx, cy + 8, 3, MAROON)
            g.circ(cx + sx, cy + 8, 2, CREAM)
        top = my - 12
        g.line(cx, top, cx, top - 3, TEAL)
        g.elli(cx + 1, top - 5, 5, 3, MINT)
        g.elli(cx - 5, top - 5, 5, 3, MINT)
        sparkle(cx + 16, cy - 12, YELLOW, 1, g=g)

    def _icon_target(self, g, cx, cy, t):
        sw = int(round(math.sin(t * 2.4) * 1.2))
        x, y = cx + sw, cy + 2
        g.rect(cx - 12, cy - 18, 24, 3, MAROON)
        g.rect(cx - 12, cy - 18, 24, 1, BROWN)
        g.line(cx, cy - 15, x, y - 14, MAROON)
        g.circ(x, y, 15, NAVY)
        g.circ(x, y, 14, WHITE)
        g.circ(x, y, 10, CRIMSON)
        g.circ(x, y, 6, WHITE)
        g.circ(x, y, 3, YELLOW)
        for sx in (-1, 1):
            g.pset(x + sx * 8, y - 3, WHITE)
            g.pset(x + sx * 7, y - 4, WHITE)
        bx = cx - 17 + int(round(abs(math.sin(t * 3.0)) * 2.0))
        g.circ(bx, cy + 14, 3, NAVY)
        g.circ(bx, cy + 14, 2, SLATE)
        g.pset(bx - 1, cy + 13, WHITE)
        sparkle(cx + 17, cy - 11, YELLOW, 1, g=g)

    def _icon_aquarium(self, g, cx, cy, t):
        bob = int(round(math.sin(t * 2.6) * 1.0))
        g.rect(cx - 7, cy - 15, 14, 4, NAVY)
        g.rect(cx - 6, cy - 14, 12, 2, WHITE)
        g.circ(cx, cy + 3, 15, NAVY)
        g.circ(cx, cy + 3, 14, WHITE)
        g.circ(cx, cy + 3, 12, SLATE)
        g.elli(cx - 9, cy - 7, 18, 5, LGRAY)
        fx = cx - 1 + int(round(math.sin(t * 2.0) * 1.0))
        fy = cy + 4 + bob
        g.tri(fx - 4, fy - 1, fx - 4, fy + 4, fx - 10, fy + 1, MAROON)
        g.elli(fx - 7, fy - 4, 14, 9, NAVY)
        g.elli(fx - 6, fy - 3, 12, 7, YELLOW)
        g.circ(fx + 3, fy - 1, 1, NAVY)
        g.pset(fx + 4, fy + 1, BROWN)
        by = cy - 3 - (int(t * 9.0) % 5)
        g.circb(cx + 7, by, 2, WHITE)
        g.pset(cx + 6, by - 1, WHITE)
        g.circb(cx + 9, by - 4 - (int(t * 6.0) % 3), 1, WHITE)
        sparkle(cx + 16, cy - 12, YELLOW, 1, g=g)

    def _icon_drive(self, g, cx, cy, t):
        hop = abs(math.sin(t * 3.2)) * 2.0
        y = int(round(cy - 2 - hop))
        x = cx + int(round(math.sin(t * 2.2) * 1.0))
        # road
        g.rect(cx - 18, cy + 11, 36, 3, BLUE)
        for dx in (-15, -3, 9):
            g.rect(cx + dx, cy + 12, 6, 1, YELLOW)
        # ground shadow
        g.elli(x - 11, cy + 8, 22, 4, GRAY)
        # Puni peeking out (the car body hides the lower half)
        g.circ(x - 4, y - 5, 6, CRIMSON)
        g.circ(x - 4, y - 5, 5, PINK)
        g.pset(x - 6, y - 6, NAVY)
        g.pset(x - 2, y - 6, NAVY)
        # windshield
        g.rect(x + 3, y - 9, 8, 9, NAVY)
        g.rect(x + 4, y - 8, 6, 7, SLATE)
        g.line(x + 5, y - 7, x + 5, y - 4, WHITE)
        # car body
        g.elli(x - 15, y - 3, 30, 12, NAVY)
        g.elli(x - 13, y - 2, 26, 10, CRIMSON)
        g.elli(x - 10, y - 1, 13, 3, PINK)
        draw_star(x - 2, y + 2, 2, YELLOW, WHITE, g=g)
        # wheels
        for wx in (x - 8, x + 8):
            g.circ(wx, y + 8, 4, NAVY)
            g.circ(wx, y + 8, 2, LGRAY)
            g.pset(wx, y + 8, NAVY)
        sparkle(cx + 16, cy - 12, YELLOW, 1, g=g)

    ICONS = ("_icon_poke", "_icon_balloons", "_icon_scribble", "_icon_bubbles",
             "_icon_blocks", "_icon_music", "_icon_peekaboo", "_icon_coloring",
             "_icon_mole", "_icon_target", "_icon_aquarium", "_icon_drive")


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
        # Active iris transition (None when no screen change is in progress).
        self.wipe = None

        self.menu = MenuActivity(self)
        # scene indices: 0 menu, 1..6 first page, 7..12 second page
        self.scenes = [
            self.menu,
            PokeActivity(self),
            BalloonActivity(self),
            ScribbleActivity(self),
            WashActivity(self),
            BlocksActivity(self),
            MusicActivity(self),
            PeekabooActivity(self),
            ColoringActivity(self),
            MoleActivity(self),
            TargetActivity(self),
            AquariumActivity(self),
            DriveActivity(self),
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
            SND_PEEK: "T360 Q88 @2 V96 O5 E16 G16 >C8< E16 G16 >C8<",
            SND_BOING: "T300 Q88 @1 V104 O3 @GLI1{540,9} G16 C16 G8",
            SND_TOOT: "T280 Q80 @0 V98 O4 @ENV1{127,3,112,8,70,12,0} C16 R8 C16 R8 C8",
            SND_MUNCH: "T420 Q86 @1 V96 O5 @GLI1{420,7} E16 R16 E16 R16 C8",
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
        """Switch scenes immediately (used by tests and by the wipe itself)."""
        if index == self.scene_index:
            return
        self.scene_index = index
        self.scene = self.scenes[index]
        self.sfx_q = []
        self.scene.enter()

    def start_wipe(self, index, x, y, col):
        """Switch scenes behind a friendly expanding / shrinking iris."""
        if self.wipe is not None or index == self.scene_index:
            return
        self.wipe = {
            "t": 0.0, "phase": 0, "index": index,
            "x": float(x), "y": float(y), "col": col,
        }

    def _update_wipe(self, dt):
        w = self.wipe
        w["t"] += dt
        if w["phase"] == 0 and w["t"] >= WIPE_GROW:
            w["phase"] = 1
            w["t"] = 0.0
            self.open_scene(w["index"])
        elif w["phase"] == 1 and w["t"] >= WIPE_SHRINK:
            self.wipe = None

    def _wipe_radius(self):
        w = self.wipe
        if w is None:
            return 0.0
        if w["phase"] == 0:
            u = clamp(w["t"] / WIPE_GROW, 0.0, 1.0)
            return WIPE_RMAX * (u * u * (3.0 - 2.0 * u))
        u = clamp(w["t"] / WIPE_SHRINK, 0.0, 1.0)
        return WIPE_RMAX * (1.0 - u * u * (3.0 - 2.0 * u))

    def _draw_wipe(self):
        w = self.wipe
        if w is None:
            return
        r = int(round(self._wipe_radius()))
        if r <= 0:
            return
        x, y = int(round(w["x"])), int(round(w["y"]))
        pyxel.circ(x, y, r, w["col"])
        if r >= 3:
            pyxel.circb(x, y, r, WHITE)
            pyxel.circb(x, y, r - 2, WHITE)

    # -------------------------------------------------------------- update

    def update(self):
        self.frame += 1
        self.time += DT
        self._update_sfx_q()
        inp = self._read_input()

        if self.wipe is not None:
            # keep the visible scene alive, but ignore all input mid-transition
            self._update_wipe(DT)
            if self.wipe is None or self.wipe["phase"] == 1:
                self.scene.update(DT, Inp())
            return

        if self.lock_t > 0.0:
            self.lock_t = max(0.0, self.lock_t - DT)
            self.scene.update(DT, Inp())
            return

        if inp.esc_p:
            if self.scene_index == 0:
                pyxel.quit()
            else:
                self.start_wipe(0, HOME_X, HOME_Y, CREAM)
            return

        if self.scene_index != 0 and inp.pressed:
            if (inp.px - HOME_X) ** 2 + (inp.py - HOME_Y) ** 2 <= HOME_HIT ** 2:
                self._play(3, SND_POP)
                self.start_wipe(0, HOME_X, HOME_Y, CREAM)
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
        self._draw_wipe()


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
