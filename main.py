"""PUNI PLAYROOM - a gentle mini-game collection for little kids, made with Pyxel.

Fifty-two no-fail activities starring the PUNI PUNI friends, on a
swipeable 2x2 deck of big picture cards (thirteen pages of four).  A little
shuffle button next to the house button jumps straight to another random
game (never one of the last few, and changing the tune when it can), a
small speaker button on the menu turns the sound off and on, and every
scene has its own background tune (six looping tracks):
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
  * SHAPES   - match the big smiling shape to its hole in the board
  * GARDEN   - water the little sprouts and watch five flowers bloom
  * ROLL     - drop bouncy balls through a peg garden and play the pads
  * PUCHI    - pop a big sheet of bubble wrap, finger-swipe or tap
  * DANCE    - tap and the four friends dance under a starry disco ball
  * SLIDE    - Puni slides down into the ball pit again and again
  * DOKO     - find the friend shown in the bubble among six house windows
  * FIREWORKS- tap the night sky and watch colourful fireworks bloom
  * SWING    - push Puni higher and higher on the swing
  * TRAIN    - wave the waiting friends aboard the train, then "toot toot!"
  * PICNIC   - toss snacks to three hungry friends on a picnic blanket
  * SNOWMAN  - roll three snowballs and dress the snowman for a party
  * KAZU     - count to 5, then a big two-row count all the way to 10
  * COUNT    - find the plate with as many cookies (1-3, then 2-4, 3-5)
  * COLOR    - match the paint blob to its bucket (colour + heart/star/ring)
  * LETTER   - match the big letter to a block (A-C, then D-F, G-I)
  * PINBALL  - flip the ball off three cheerful bumpers
  * CATCH    - slide the basket and catch falling fruit
  * ICE      - drop wobbly ice-cream scoops onto the cone
  * PIZZA    - rain six tasty toppings onto a pizza, ding!
  * BOWLING  - roll the ball and knock all the pins down
  * DOMINO   - tip a chain of twelve colourful dominoes
  * FROG     - hop Kero across the lily pads to the lotus
  * EGG      - hatch three eggs and meet the babies inside
  * TEETH    - brush six yellow spots off a big smiling mouth
  * FISHING  - cast the bobber and reel fish into the bucket
  * STARS    - light a garland of five twinkling stars
  * RAINBOW  - paint a big rainbow one bright band at a time
  * ROCKET   - charge the countdown and blast off!
  * ROBOT    - build a friendly robot, then watch it dance
  * PIANO    - play all five bars of a rainbow xylophone
  * MAGIC    - pop friends out of the magician's hat
  * DOLPHIN  - leap through the floating ring with a splash
  * TRAMPOLINE - bounce Puni higher and higher
  * PANCAKE  - flip pancakes onto a growing stack
  * CUCKOO   - a cuckoo clock pops out its little bird
  * CURLING  - slide curling stones into the house rings
  * BASKET   - shoot soft basketballs through a swaying toy hoop
  * CANNON   - fire a cannonball at a block pyramid and scatter it
  * RING     - toss colourful rings onto three festival bottles

Every activity works with a finger / mouse, and also with any key or pad
button, so a 2-year-old cannot really get it wrong. Nothing to read, no
timers, no losing, and a big house button (or Esc) always goes back to the
picture menu.  A round shuffle button (next to the house) jumps to another
random game behind an iris wipe.

The menu is a touch-first grid of big picture cards (2x2 per page): swipe
or flick left and right to turn the thirteen pages (or tap the big round
arrows / the little dots), tap a card to play.  A friendly iris wipe carries
the card's colour into the activity and back home again, so the change of
screen is easy to follow for very young children.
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
# The "next game" shuffle button sits right beside the house button.
NEXT_X, NEXT_Y, NEXT_R = 58, 20, 13
NEXT_HIT = 18.0
# A small speaker button in the top-right corner of the menu turns sound off/on.
SOUND_X, SOUND_Y, SOUND_R = 213, 11, 10
SOUND_HIT = 13.0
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
SND_WATER = 32
SND_BELL = 33
SND_WHEE = 34
SND_BOOM = 35
SND_WHISTLE = 36
SND_SWOOSH = 37
SND_SPLASH = 44
SND_ROLL = 45
SND_CUCKOO = 46
SND_BEEP = 47
SND_SWISH = 52
BGM_LEAD, BGM_BASS = 30, 31
BGM2_LEAD, BGM2_BASS = 38, 39
BGM3_LEAD, BGM3_BASS = 40, 41
BGM4_LEAD, BGM4_BASS = 42, 43
BGM5_LEAD, BGM5_BASS = 48, 49
BGM6_LEAD, BGM6_BASS = 50, 51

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
    def draw(self, shadow_col, shadow=True):
        cx = int(round(self.x))
        cy = int(round(self.center_y()))
        s = clamp(self.sq, -0.6, 1.2)
        rx = max(7, int(round(self.r * (1.0 + 0.30 * s))))
        ry = max(7, int(round(self.r * (1.0 - 0.26 * s))))
        happy = self.happy > 0.0
        blink = (self.blink > 0.0) and not happy

        # ground shadow stays below while the friend hops
        if shadow:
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

    def draw_hand_hint(self, x, y, t=None):
        """Bouncing pointing hand on a soft yellow spot: 'tap here'."""
        tt = self.app.time if t is None else t
        bob = int(round(math.sin(tt * 6.0) * 2.5))
        hx, hy = int(round(x)) - 6, int(round(y)) - 7 + bob
        pyxel.circ(hx + 6, hy + 7, 11, YELLOW)
        pyxel.circb(hx + 6, hy + 7, 11, WHITE)
        self.blit("hand", hx, hy)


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


def _arc(cx, cy, r, a0, a1, col, n=7):
    """Polyline arc (angles in degrees, clockwise on screen)."""
    px0 = cx + math.cos(math.radians(a0)) * r
    py0 = cy + math.sin(math.radians(a0)) * r
    for k in range(1, n + 1):
        a = math.radians(a0 + (a1 - a0) * k / n)
        px1 = cx + math.cos(a) * r
        py1 = cy + math.sin(a) * r
        pyxel.line(int(round(px0)), int(round(py0)),
                   int(round(px1)), int(round(py1)), col)
        px0, py0 = px1, py1


def draw_next_icon(cx, cy, t=0.0):
    """Round mint 'another game' shuffle button: two slowly chasing arrows."""
    pyxel.circ(cx, cy, NEXT_R, TEAL)
    pyxel.circ(cx, cy, NEXT_R - 1, TEAL)
    pyxel.circ(cx, cy, NEXT_R - 2, MINT)
    spin = (t * 75.0) % 360.0
    r = 6.0
    _arc(cx, cy, r, spin + 205.0, spin + 335.0, NAVY)
    _arc(cx, cy, r, spin + 25.0, spin + 155.0, NAVY)
    for deg in (spin + 335.0, spin + 155.0):
        th = math.radians(deg)
        px_ = cx + math.cos(th) * r
        py_ = cy + math.sin(th) * r
        tx, ty = -math.sin(th), math.cos(th)
        nx, ny = math.cos(th), math.sin(th)
        pyxel.tri(int(round(px_ + tx * 4.6 + nx * 3.2)),
                  int(round(py_ + ty * 4.6 + ny * 3.2)),
                  int(round(px_ + tx * 4.6 - nx * 3.2)),
                  int(round(py_ + ty * 4.6 - ny * 3.2)),
                  int(round(px_ - tx * 0.6)), int(round(py_ - ty * 0.6)), CRIMSON)
    pyxel.circ(cx, cy, 1, WHITE)


def draw_sound_icon(cx, cy, on):
    """Small round speaker button on the menu (parent-facing sound on/off)."""
    pyxel.circ(cx, cy, SOUND_R, CREAM)
    pyxel.circb(cx, cy, SOUND_R, BROWN)
    pyxel.circb(cx, cy, SOUND_R - 1, BROWN)
    # speaker body: a little box with a cone opening to the right
    pyxel.rect(cx - 7, cy - 2, 5, 4, NAVY)
    pyxel.tri(cx - 3, cy, cx + 1, cy - 5, cx + 1, cy + 5, NAVY)
    if on:
        _arc(cx + 1, cy, 4.5, -52.0, 52.0, NAVY, n=5)
        _arc(cx + 1, cy, 7.5, -52.0, 52.0, NAVY, n=5)
    else:
        pyxel.line(cx + 3, cy - 3, cx + 7, cy + 3, CRIMSON)
        pyxel.line(cx + 4, cy - 3, cx + 8, cy + 3, CRIMSON)
        pyxel.line(cx + 3, cy + 3, cx + 7, cy - 3, CRIMSON)
        pyxel.line(cx + 4, cy + 3, cx + 8, cy - 3, CRIMSON)


def _load_sound_pref():
    """Remember the parent's sound choice in the browser (default: on)."""
    try:
        import js
        return js.window.localStorage.getItem("pp_sound") != "off"
    except Exception:
        return True


def _save_sound_pref(on):
    try:
        import js
        js.window.localStorage.setItem("pp_sound", "on" if on else "off")
    except Exception:
        pass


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


def draw_star_row(cx, cy, n, filled, empty_col=NAVY, gap=12, star_r=4):
    """A little row of progress stars (no numbers, no words)."""
    x0 = cx - (n - 1) * gap / 2.0
    for i in range(n):
        x = int(round(x0 + i * gap))
        if i < filled:
            draw_star(x, cy, star_r, YELLOW, WHITE)
        else:
            pyxel.circb(x, cy, max(2, star_r - 1), empty_col)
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
# Shared little drawing helper for the shape game (also used by the menu)
# ---------------------------------------------------------------------------


def draw_shape(g, kind, cx, cy, size, fill, edge=None, face=False):
    """Draw one of the four friendly shapes (0 circle, 1 triangle, 2 square, 3 heart)."""
    cx, cy, s = float(cx), float(cy), float(size)
    if kind == 0:                                    # circle
        if edge is not None:
            g.circ(cx, cy, s + 2.5, edge)
        g.circ(cx, cy, s, fill)
        face_dx, face_y, mouth_y = s * 0.36, -s * 0.12, s * 0.3
    elif kind == 1:                                  # triangle
        top, base, half = cy - s * 1.02, cy + s * 0.86, s * 1.06
        if edge is not None:
            g.tri(cx, top - 4.0, cx - half - 4.0, base + 3.0, cx + half + 4.0, base + 3.0, edge)
        g.tri(cx, top, cx - half, base, cx + half, base, fill)
        face_dx, face_y, mouth_y = s * 0.36, s * 0.26, s * 0.56
    elif kind == 2:                                  # square
        half = s * 0.86
        if edge is not None:
            g.rect(cx - half - 3.0, cy - half - 3.0, (half + 3.0) * 2.0, (half + 3.0) * 2.0, edge)
        g.rect(cx - half, cy - half, half * 2.0, half * 2.0, fill)
        face_dx, face_y, mouth_y = s * 0.36, -s * 0.12, s * 0.3
    else:                                            # heart
        r = s * 0.52
        dy = -s * 0.2
        if edge is not None:
            rr = r + 3.0
            g.circ(cx - s * 0.42, cy + dy, rr, edge)
            g.circ(cx + s * 0.42, cy + dy, rr, edge)
            g.tri(cx - s * 0.92 - 3.0, cy + dy + 2.0, cx + s * 0.92 + 3.0, cy + dy + 2.0,
                  cx, cy + s * 1.1 + 3.0, edge)
        g.circ(cx - s * 0.42, cy + dy, r, fill)
        g.circ(cx + s * 0.42, cy + dy, r, fill)
        g.tri(cx - s * 0.9, cy + dy + 2.0, cx + s * 0.9, cy + dy + 2.0, cx, cy + s * 1.08, fill)
        face_dx, face_y, mouth_y = s * 0.34, dy - s * 0.02, dy + s * 0.34
    if face:
        eye_r = max(1.0, s * 0.095)
        for sx in (-1.0, 1.0):
            g.circ(cx + sx * face_dx, face_y, eye_r, NAVY)
            g.pset(cx + sx * face_dx - 1.0, face_y - 1.0, WHITE)
            g.circ(cx + sx * (face_dx + s * 0.26), face_y + s * 0.3, max(1.0, s * 0.105), PINK)
        g.line(cx - s * 0.27, mouth_y - s * 0.08, cx - s * 0.1, mouth_y + s * 0.08, NAVY)
        g.line(cx - s * 0.1, mouth_y + s * 0.08, cx + s * 0.1, mouth_y + s * 0.08, NAVY)
        g.line(cx + s * 0.1, mouth_y + s * 0.08, cx + s * 0.27, mouth_y - s * 0.08, NAVY)


# ---------------------------------------------------------------------------
# Activity 13: SHAPES - find the hole that matches the big shape
# ---------------------------------------------------------------------------


class ShapesActivity(Activity):
    """A friendly shape-matching board: four slots, one big smiling shape."""

    FILLS = (YELLOW, MINT, PINK, CRIMSON)
    SLOT_XS = (45.0, 95.0, 145.0, 195.0)
    SLOT_Y = 138.0
    HOLE_R = 21.0
    BOARD_X, BOARD_Y, BOARD_W, BOARD_H = 76, 24, 88, 66
    SHAPE_CX, SHAPE_CY = 120.0, 57.0
    STARS_NEEDED = 4
    PARTY_LEN = 2.0
    POP_TIME = 0.18
    HINT_DELAY = 2.0

    def setup(self):
        self.pen1 = ZoomPen(pyxel, 0, 0, 1)
        self.order = (0, 1, 2, 3)
        self.round_i = 0
        self.placed = [False] * 4
        self.shake = [0.0] * 4
        self.pop = [0.0] * 4
        self.pop_t = 0.0
        self.stars = 0
        self.note_i = 0
        self.party_t = 0.0
        self.question_t = 0.0
        self.idle_t = 0.0
        self.wrong_i = 0
        self._new_round()

    def _new_round(self):
        kinds = list(range(4))
        self.rng.shuffle(kinds)
        self.order = tuple(kinds)
        self.round_i = 0
        self.placed = [False] * 4
        self.shake = [0.0] * 4
        self.pop = [0.0] * 4
        self.pop_t = 0.0
        self.stars = 0
        self.note_i = 0
        self.wrong_i = 0

    def enter(self):
        self.idle_t = 0.0

    def _current(self):
        if self.round_i < len(self.order):
            return self.order[self.round_i]
        return None

    def _place(self, kind):
        self.placed[kind] = True
        self.pop[kind] = self.POP_TIME
        self.pop_t = self.POP_TIME
        self.stars += 1
        self.round_i += 1
        self.question_t = 0.0
        self.wrong_i = 0
        x, y = self.SLOT_XS[kind], self.SLOT_Y
        self._ring(x, y, 6.0, 38.0, WHITE, 0.3)
        self._burst_all(x, y, n=8, speed=54.0,
                        colors=(self.FILLS[kind], WHITE, YELLOW, PINK, MINT))
        self._hearts(x, y - 28.0, n=1)
        self.play(3, SND_SPARKLE)
        self.play(2, SND_NOTE_BASE + (self.note_i % 8))
        self.note_i += 1
        if self.stars >= self.STARS_NEEDED:
            self._start_party()

    def _wrong(self, slot_k, px, py):
        self.shake[slot_k] = 0.28
        self.wrong_i += 1
        self._ring(px, py, 5.0, 26.0, LGRAY, 0.25)
        self.play(3, SND_POP)

    def _start_party(self):
        self.party_t = self.PARTY_LEN
        self.pop_t = 0.0
        self._confetti(36)
        self._ring(120.0, 138.0, 10.0, 112.0, YELLOW, 0.5)
        self._ring(120.0, 138.0, 6.0, 94.0, WHITE, 0.45)
        for k in range(4):
            self._burst_all(self.SLOT_XS[k], self.SLOT_Y - 8.0, n=6, speed=60.0,
                            colors=(self.FILLS[k], WHITE, YELLOW, PINK, MINT))
        self._hearts(120.0, 96.0, n=3)
        self.queue(0.05, 3, SND_CLEAN)
        self.queue(0.3, 3, SND_FANFARE)

    def update(self, dt, inp):
        for k in range(4):
            if self.shake[k] > 0.0:
                self.shake[k] = max(0.0, self.shake[k] - dt)
            if self.pop[k] > 0.0:
                self.pop[k] = max(0.0, self.pop[k] - dt)
        if self.question_t > 0.0:
            self.question_t = max(0.0, self.question_t - dt)

        if self.party_t > 0.0:
            self.party_t = max(0.0, self.party_t - dt)
            self.idle_t = 0.0
            if inp.pressed:
                self._ring(inp.px, inp.py, 4.0, 22.0, WHITE, 0.28)
                self._burst_all(inp.px, inp.py, n=6, speed=48.0)
                self.play(3, SND_POP)
            elif inp.any_pressed:
                self._burst_all(120.0 + self.rng.uniform(-50.0, 50.0),
                                118.0 + self.rng.uniform(-24.0, 22.0), n=6, speed=48.0)
                self.play(2, SND_NOTE_BASE + (self.note_i % 8))
                self.note_i += 1
            if self.party_t == 0.0:
                self.play(3, SND_POP)
                self._new_round()
                self.idle_t = 0.0
            self._update_particles(dt)
            return

        if self.pop_t > 0.0:
            self.pop_t = max(0.0, self.pop_t - dt)
            self._update_particles(dt)
            return

        kind = self._current()
        if inp.pressed:
            on_board = (self.BOARD_X - 8.0 <= inp.px <= self.BOARD_X + self.BOARD_W + 8.0
                        and self.BOARD_Y - 8.0 <= inp.py <= self.BOARD_Y + self.BOARD_H + 8.0)
            slot_k = None
            best_d = 1e9
            for k in range(4):
                d2 = (inp.px - self.SLOT_XS[k]) ** 2 + (inp.py - self.SLOT_Y) ** 2
                if d2 <= (self.HOLE_R + 3.0) ** 2 and d2 < best_d:
                    best_d = d2
                    slot_k = k
            if on_board:
                # the big shape giggles when tapped
                self.question_t = 0.3
                self.play(3, SND_PEEK)
                self._burst_stars(self.SHAPE_CX, self.SHAPE_CY, n=4, speed=30.0,
                                  colors=(YELLOW, WHITE, PINK))
            elif slot_k is None:
                self._ring(inp.px, inp.py, 2.0, 12.0, WHITE, 0.25)
            elif kind is not None and slot_k == kind:
                self._place(kind)
            elif not self.placed[slot_k]:
                self._wrong(slot_k, inp.px, inp.py)
        elif inp.any_pressed and kind is not None:
            # any key / pad button finds the right hole
            self._place(kind)

        if inp.pressed or inp.held or inp.any_pressed:
            self.idle_t = 0.0
        else:
            self.idle_t += dt
        self._update_particles(dt)

    # ---- drawing ---------------------------------------------------------
    def _draw_bg(self, t):
        # playroom wall with tiny dots, wooden floor and a blue rug
        pyxel.rect(0, 0, WIDTH, 104, LGRAY)
        for gy in range(10, 100, 18):
            for gx in range(10 + ((gy // 18) % 2) * 12, WIDTH, 24):
                pyxel.pset(gx, gy, WHITE)
        pyxel.rect(0, 100, WIDTH, 4, MAROON)
        pyxel.rect(0, 104, WIDTH, HEIGHT - 104, CREAM)
        for py in (122, 146, 168):
            pyxel.line(0, py, WIDTH, py, BROWN)
        # rug
        pyxel.elli(10, 110, 220, 62, NAVY)
        pyxel.elli(14, 113, 212, 55, SLATE)
        pyxel.elli(130, 118, 90, 40, LGRAY)
        # little toy blocks in the bottom corners
        pyxel.rect(8, 166, 12, 10, NAVY)
        pyxel.rect(10, 168, 8, 6, CRIMSON)
        pyxel.rect(220, 164, 12, 12, NAVY)
        pyxel.rect(222, 166, 8, 8, MINT)

    def _draw_board(self, t):
        bx, by, bw, bh = self.BOARD_X, self.BOARD_Y, self.BOARD_W, self.BOARD_H
        # soft shadow + wooden frame + white sheet
        pyxel.rect(bx + 4, by + 5, bw, bh, GRAY)
        pyxel.rect(bx, by, bw, bh, MAROON)
        pyxel.rect(bx, by, bw, 3, BROWN)
        pyxel.rect(bx + 4, by + 4, bw - 8, bh - 8, WHITE)
        # tape at the top corners
        pyxel.rect(bx + 10, by + 1, 14, 6, PINK)
        pyxel.rect(bx + bw - 24, by + 1, 14, 6, PINK)
        # easel ledge
        pyxel.rect(bx - 4, by + bh, bw + 8, 5, MAROON)
        pyxel.rect(bx - 4, by + bh, bw + 8, 2, BROWN)
        # the big question shape
        if self.party_t <= 0.0 and self.pop_t <= 0.0:
            kind = self._current()
            if kind is not None:
                bob = math.sin(t * 3.0) * 1.3
                scale = 1.0
                if self.question_t > 0.0:
                    u = 1.0 - self.question_t / 0.3
                    scale = 1.0 + 0.10 * math.sin(u * math.pi)
                draw_shape(self.pen1, kind, self.SHAPE_CX, self.SHAPE_CY + bob,
                           19.0 * scale, self.FILLS[kind], NAVY, face=True)

    def draw(self):
        t = self.app.time
        self._draw_bg(t)
        # board
        self._draw_board(t)
        # the four slots
        for k in range(4):
            x = self.SLOT_XS[k]
            y = self.SLOT_Y
            if self.shake[k] > 0.0:
                x += math.sin(t * 46.0) * 3.5 * (self.shake[k] / 0.28)
            if self.placed[k]:
                s = 20.0
                if self.pop[k] > 0.0:
                    s += 4.0 * math.sin((1.0 - self.pop[k] / self.POP_TIME) * math.pi)
                draw_shape(self.pen1, k, x, y, s, self.FILLS[k], NAVY, face=True)
            else:
                draw_shape(self.pen1, k, x, y, 22.0, BLUE, NAVY)
                # soft shine inside the empty hole
                pyxel.pset(int(x) - 8, int(y) - 10, SLATE)
        # gentle hint: ring + hand over the right-hand slot
        kind = self._current()
        # after a quiet pause, or after a couple of misses, quietly show the answer
        if (self.party_t <= 0.0 and self.pop_t <= 0.0 and kind is not None
                and (self.idle_t > self.HINT_DELAY or self.wrong_i >= 2)):
            hx, hy = self.SLOT_XS[kind], self.SLOT_Y
            rr = 27 + (1 if (self.frame // 7) % 2 == 0 else 0)
            pyxel.circb(int(hx), int(hy), rr, YELLOW)
            pyxel.circb(int(hx), int(hy), rr + 2, WHITE)
            self.draw_hand_hint(hx, hy - 28.0, t)
        draw_star_row(120.0, 14.0, self.STARS_NEEDED, self.stars, empty_col=NAVY, gap=12)
        self._draw_particles()


# ---------------------------------------------------------------------------
# Activity 14: GARDEN - water the little sprouts and watch them bloom
# ---------------------------------------------------------------------------


class GardenActivity(Activity):
    XS = (36.0, 78.0, 120.0, 162.0, 204.0)
    POT_Y = 134.0
    COLORS = ((PINK, CRIMSON), (YELLOW, BROWN), (WHITE, LGRAY), (MINT, TEAL), (PURPLE, PINK))
    STARS_NEEDED = 5
    PARTY_LEN = 2.3
    HINT_DELAY = 2.2


    def setup(self):
        self.clouds = DEFAULT_CLOUDS
        self.flowers = []
        for i, x in enumerate(self.XS):
            fill, edge = self.COLORS[i]
            self.flowers.append({
                "i": i, "x": float(x), "stage": 0, "fill": fill, "edge": edge,
                "phase": self.rng.uniform(0.0, math.tau),
                "pop": 0.0, "water_t": 0.0,
            })
        self.tufts = []
        for _ in range(16):
            self.tufts.append((self.rng.uniform(6.0, WIDTH - 6.0),
                               self.rng.uniform(150.0, 177.0),
                               self.rng.choice((TEAL, MINT, TEAL))))
        self.daisies = []
        for _ in range(8):
            self.daisies.append((self.rng.uniform(10.0, WIDTH - 10.0),
                                 self.rng.uniform(146.0, 174.0),
                                 self.rng.choice((WHITE, YELLOW, PINK))))
        self.butterflies = (
            (PINK, YELLOW, 0.0, 58.0, 70.0),
            (SLATE, WHITE, 2.0, 46.0, 78.0),
            (YELLOW, CRIMSON, 4.1, 52.0, 64.0),
        )
        self.stars = 0
        self.bloomed = 0
        self.note_i = 0
        self.party_t = 0.0
        self.idle_t = 0.0
        self.dance_t = 0.0

    def enter(self):
        self.idle_t = 0.0

    def _head_y(self, f):
        return (128.0, 116.0, 104.0)[f["stage"]]

    def _water(self, f):
        x = f["x"]
        if f["stage"] >= 2:
            f["pop"] = 0.3
            self.play(3, SND_SPARKLE)
            self._burst_all(x, 104.0, n=5, speed=38.0, colors=(f["fill"], WHITE, YELLOW))
            self._hearts(x, 92.0, n=1)
            return
        f["stage"] += 1
        f["water_t"] = 0.4
        f["pop"] = 0.35
        head_y = self._head_y(f)
        self._ring(x, head_y, 6.0, 30.0, SLATE, 0.3)
        self._burst_all(x, head_y, n=5, speed=42.0,
                        colors=(SLATE, WHITE, f["fill"], MINT))
        for _ in range(4):
            self._emit("bubble", x + self.rng.uniform(-10.0, 10.0),
                       head_y - 16.0 - self.rng.uniform(0.0, 8.0),
                       vy=self.rng.uniform(46.0, 72.0), life=self.rng.uniform(0.25, 0.38),
                       color=self.rng.choice((SLATE, WHITE, LGRAY)),
                       size=self.rng.choice((1, 2)),
                       phase=self.rng.uniform(0.0, math.tau), sway=2.0)
        self.play(3, SND_WATER)
        self.play(2, SND_NOTE_BASE + (self.note_i % 8))
        self.note_i += 1
        if f["stage"] >= 2:
            f["pop"] = 0.5
            self.bloomed += 1
            self.stars += 1
            self._ring(x, head_y, 8.0, 44.0, WHITE, 0.35)
            self._burst_all(x, head_y, n=9, speed=58.0,
                            colors=(f["fill"], YELLOW, WHITE, PINK, MINT))
            self._hearts(x, head_y - 14.0, n=2)
            self.queue(0.09, 3, SND_PEEK)
            if self.bloomed >= len(self.flowers):
                self._start_party()

    def _start_party(self):
        self.party_t = self.PARTY_LEN
        self.dance_t = 0.0
        self._confetti(38)
        self._hearts(120.0, 92.0, n=4)
        self._ring(120.0, 136.0, 12.0, 116.0, YELLOW, 0.5)
        self._ring(120.0, 136.0, 8.0, 98.0, WHITE, 0.45)
        for f in self.flowers:
            f["pop"] = 0.5
            self._burst_all(f["x"], 104.0, n=6, speed=58.0,
                            colors=(f["fill"], WHITE, YELLOW, PINK, MINT))
        self.queue(0.05, 3, SND_CLEAN)
        self.queue(0.32, 3, SND_FANFARE)

    def _reset_garden(self):
        for f in self.flowers:
            f["stage"] = 0
            f["pop"] = 0.0
            f["water_t"] = 0.0
        self.stars = 0
        self.bloomed = 0
        self.note_i = 0
        self.idle_t = 0.0
        self.dance_t = 0.0
        self.play(3, SND_POP)
        self._ring(120.0, 126.0, 8.0, 76.0, WHITE, 0.32)

    def _pot_at(self, px, py):
        if not (84.0 <= py <= 170.0):
            return None
        for f in self.flowers:
            if abs(px - f["x"]) <= 21.0:
                return f
        return None

    def update(self, dt, inp):
        for f in self.flowers:
            if f["pop"] > 0.0:
                f["pop"] = max(0.0, f["pop"] - dt)
            if f["water_t"] > 0.0:
                f["water_t"] = max(0.0, f["water_t"] - dt)
        if self.party_t > 0.0:
            self.party_t = max(0.0, self.party_t - dt)
            self.dance_t += dt
            self.idle_t = 0.0
            if inp.pressed:
                self._ring(inp.px, inp.py, 4.0, 22.0, WHITE, 0.28)
                self._burst_all(inp.px, inp.py, n=6, speed=48.0)
                self.play(3, SND_POP)
            elif inp.any_pressed:
                self._burst_all(120.0 + self.rng.uniform(-60.0, 60.0),
                                100.0 + self.rng.uniform(-20.0, 20.0), n=6, speed=48.0)
                self.play(2, SND_NOTE_BASE + (self.note_i % 8))
                self.note_i += 1
            if self.party_t == 0.0:
                self._reset_garden()
            self._update_particles(dt)
            return

        if inp.pressed:
            f = self._pot_at(inp.px, inp.py)
            if f is not None:
                self._water(f)
            else:
                self._ring(inp.px, inp.py, 2.0, 12.0, SLATE, 0.25)
                self._burst_all(inp.px, inp.py, n=3, speed=28.0,
                                colors=(SLATE, WHITE, MINT, PINK))
                self.play(3, SND_POP)
        elif inp.any_pressed:
            todo = [f for f in self.flowers if f["stage"] < 2]
            if todo:
                self._water(self.rng.choice(todo))
            else:
                self._burst_all(120.0, 100.0, n=6, speed=44.0)
                self.play(3, SND_SPARKLE)

        if inp.pressed or inp.held or inp.any_pressed:
            self.idle_t = 0.0
        else:
            self.idle_t += dt
        self._update_particles(dt)

    # ---- drawing ---------------------------------------------------------
    def _draw_bg(self, t):
        pyxel.rect(0, 0, WIDTH, HEIGHT, SLATE)
        pyxel.circ(210, 30, 14, YELLOW)
        pyxel.circ(205, 25, 4, CREAM)
        for cx0, cy0, sc, sp in self.clouds:
            cx = (cx0 + t * sp * 2.4) % (WIDTH + 70.0) - 35.0
            _cloud(cx, cy0 * 0.78 + 4.0, sc * 0.8, WHITE)
        # rolling hills and a bright lawn
        pyxel.elli(-40, 94, 180, 48, TEAL)
        pyxel.elli(110, 96, 180, 46, TEAL)
        pyxel.elli(-20, 102, 150, 34, MINT)
        pyxel.elli(130, 104, 140, 30, MINT)
        pyxel.rect(0, 118, WIDTH, 62, MINT)
        pyxel.rect(0, 118, WIDTH, 2, TEAL)
        # cream picket fence behind the pots
        for x in range(-3, WIDTH, 14):
            pyxel.rect(x, 108, 8, 25, CREAM)
            pyxel.tri(x, 108, x + 8, 108, x + 4, 103, CREAM)
        pyxel.rect(0, 114, WIDTH, 2, LGRAY)
        pyxel.rect(0, 124, WIDTH, 2, LGRAY)
        # grass tufts and daisies
        for gx, gy, col in self.tufts:
            x, y = int(gx), int(gy)
            pyxel.line(x, y, x - 2, y - 4, col)
            pyxel.line(x, y, x, y - 5, col)
            pyxel.line(x, y, x + 2, y - 4, col)
        for fx, fy, col in self.daisies:
            x, y = int(fx), int(fy)
            pyxel.line(x, y, x, y + 3, TEAL)
            pyxel.circ(x, y, 2, col)
            pyxel.pset(x, y, YELLOW)

    def _draw_pot(self, x):
        xi, py = int(round(x)), int(self.POT_Y)
        pyxel.elli(xi - 14, py + 18, 28, 7, TEAL)        # soft shadow on the lawn
        pyxel.rect(xi - 12, py + 4, 24, 19, MAROON)      # pot body outline
        pyxel.rect(xi - 10, py + 5, 20, 16, BROWN)
        pyxel.rect(xi + 5, py + 5, 5, 16, MAROON)        # shade on the right
        pyxel.rect(xi - 16, py, 32, 6, MAROON)           # rim
        pyxel.rect(xi - 14, py + 1, 28, 2, BROWN)
        pyxel.rect(xi - 14, py + 4, 28, 1, CREAM)        # rim highlight

    def _draw_flower(self, f, t):
        x = float(f["x"])
        stage = f["stage"]
        base_y = float(self.POT_Y)
        pop = f["pop"]
        party = self.party_t > 0.0
        sway = math.sin(t * 2.2 + f["phase"]) * (2.0 if not party else 3.0)
        if party:
            sway += math.sin(self.dance_t * 11.0 + f["phase"]) * 2.5
        ix = int(round(x))
        by = int(round(base_y))
        if stage == 0:
            # tiny two-leaf sprout
            pyxel.line(ix, by, ix, by - 8, TEAL)
            pyxel.elli(ix - 8, by - 11, 9, 5, TEAL)
            pyxel.elli(ix - 7, by - 10, 7, 3, MINT)
            pyxel.elli(ix, by - 13, 9, 5, TEAL)
            pyxel.elli(ix + 1, by - 12, 7, 3, MINT)
        elif stage == 1:
            # tall stem with leaves and a closed, coloured bud
            tx = x + sway * 0.5
            itx = int(round(tx))
            pyxel.line(ix, by, itx, by - 18, TEAL)
            pyxel.line(ix + 1, by, itx + 1, by - 18, MINT)
            pyxel.elli(ix - 10, by - 11, 10, 6, TEAL)
            pyxel.elli(ix - 9, by - 10, 8, 4, MINT)
            pyxel.elli(ix + 1, by - 15, 10, 6, TEAL)
            pyxel.elli(ix + 2, by - 14, 8, 4, MINT)
            bx, byy = itx, by - 24
            pyxel.elli(bx - 6, byy - 6, 13, 15, f["edge"])
            pyxel.elli(bx - 4, byy - 4, 9, 11, f["fill"])
            pyxel.tri(bx - 5, byy + 5, bx + 5, byy + 5, bx, byy + 10, TEAL)
            pyxel.pset(bx - 2, byy - 2, WHITE)
        else:
            # full bloom
            tx = x + sway
            for ox in (-1, 0, 1):
                col = MINT if ox == 0 else TEAL
                pyxel.line(ix + ox, by, int(round(tx + ox)), by - 26, col)
            for sgn, ly in ((-1, 15), (1, 21)):
                lx = int(round(x + sgn * 8))
                yy = by - ly
                pyxel.elli(lx - 6, yy - 4, 12, 8, TEAL)
                pyxel.elli(lx - 5, yy - 3, 10, 6, MINT)
                pyxel.line(lx - 3, yy, lx + 3, yy, TEAL)
            cx, cy = tx, base_y - 30.0
            flex = math.sin(self.dance_t * 13.0 + f["phase"] * 2.0) * 0.16 if party else 0.0
            pr = 7 + (1 if pop > 0.0 else 0) + (1 if party else 0)
            pts = []
            for k in range(6):
                ang = k * math.tau / 6.0 + f["phase"] * 0.3 + flex
                pts.append((cx + math.cos(ang) * 10.0, cy + math.sin(ang) * 10.0))
            for px_, py_ in pts:
                pyxel.circ(int(round(px_)), int(round(py_)), pr + 2, f["edge"])
            for px_, py_ in pts:
                pyxel.circ(int(round(px_)), int(round(py_)), pr, f["fill"])
            # shiny petals
            for k in range(0, 6, 2):
                px_, py_ = pts[k]
                pyxel.pset(int(round(px_)) - 3, int(round(py_)) - 4, WHITE)
            icx, icy = int(round(cx)), int(round(cy))
            pyxel.circ(icx, icy, 7, f["edge"])
            pyxel.circ(icx, icy, 6, YELLOW)
            if party or pop > 0.0:
                pyxel.line(icx - 3, icy - 2, icx - 1, icy - 4, NAVY)
                pyxel.line(icx - 1, icy - 4, icx + 1, icy - 2, NAVY)
                pyxel.line(icx + 1, icy - 2, icx + 3, icy - 4, NAVY)
                pyxel.elli(icx - 2, icy + 1, 4, 4, NAVY)
            else:
                pyxel.circ(icx - 2, icy - 1, 1, NAVY)
                pyxel.circ(icx + 2, icy - 1, 1, NAVY)
                pyxel.line(icx - 2, icy + 2, icx, icy + 3, CRIMSON)
                pyxel.line(icx, icy + 3, icx + 2, icy + 2, CRIMSON)
            pyxel.circ(icx - 6, icy - 5, 1, WHITE)

    def draw(self):
        t = self.app.time
        self._draw_bg(t)
        # a lazy butterfly always drifts by; friends join during the party
        for k, (wing, dot, ph, amp, by) in enumerate(self.butterflies):
            if k > 0 and self.party_t <= 0.0:
                continue
            bx = 120.0 + math.sin(t * 0.5 + ph) * amp
            yy = by + math.sin(t * 1.9 + ph * 1.4) * 9.0
            draw_butterfly(bx, yy, wing, dot, abs(math.sin(t * 13.0 + ph)))
        # pots, soil and flowers
        for f in self.flowers:
            self._draw_pot(f["x"])
            xi, py = int(round(f["x"])), int(self.POT_Y)
            pyxel.elli(xi - 10, py - 4, 20, 6, NAVY)
            self._draw_flower(f, t)
            if f["water_t"] > 0.0:
                pyxel.circ(int(f["x"]) + 12, int(self._head_y(f)) - 8, 1, WHITE)
        # hint hand over the next flower that still needs water
        if self.party_t <= 0.0 and self.idle_t > self.HINT_DELAY:
            todo = [f for f in self.flowers if f["stage"] < 2]
            if todo:
                f = todo[0]
                self.draw_hand_hint(f["x"], 106.0, t)
        draw_star_row(120.0, 14.0, self.STARS_NEEDED, self.stars, empty_col=NAVY, gap=12)
        self._draw_particles()


# ---------------------------------------------------------------------------
# Activity 15: ROLL - drop bouncy balls through a peg garden and play the pads
# ---------------------------------------------------------------------------


class RollActivity(Activity):
    PEG_ROWS = (
        (70.0, (58.0, 91.0, 124.0, 157.0, 190.0)),
        (92.0, (42.0, 75.0, 108.0, 141.0, 174.0)),
        (114.0, (58.0, 91.0, 124.0, 157.0, 190.0)),
    )
    PAD_XS = (53.0, 98.0, 143.0, 188.0)
    PAD_NOTES = (0, 2, 4, 6)
    PAD_FILLS = (PINK, YELLOW, MINT, SLATE)
    PAD_HALF = 22.5
    PAD_TOUCH_Y = 142.0
    WALL_L, WALL_R = 36.0, 204.0
    GRAV = 250.0
    BALL_COLS = (PINK, YELLOW, MINT, SLATE, CRIMSON, PURPLE)
    MAX_BALLS = 6
    STARS_NEEDED = 5
    PARTY_LEN = 2.0
    HINT_DELAY = 2.2


    def setup(self):
        self.pegs = []
        for r, (py, xs) in enumerate(self.PEG_ROWS):
            for x in xs:
                self.pegs.append({"x": x, "y": py, "hit": 0.0, "row": r})
        self.pads = [{"i": i, "x": self.PAD_XS[i], "fill": self.PAD_FILLS[i], "sq": 0.0}
                     for i in range(len(self.PAD_XS))]
        self.balls = []
        self.color_i = 0
        self.stars = 0
        self.note_i = 0
        self.party_t = 0.0
        self.idle_t = 0.0
        self.drop_cd = 0.0
        self.dots = [(self.rng.uniform(6.0, WIDTH - 6.0), self.rng.uniform(172.0, 178.0),
                      self.rng.choice((YELLOW, PINK, MINT, WHITE))) for _ in range(7)]

    def enter(self):
        self.drop_cd = 0.0
        self.idle_t = 0.0

    def _drop(self, px):
        if len(self.balls) >= self.MAX_BALLS:
            self.balls.pop(0)
        x = clamp(float(px), self.WALL_L + 4.0, self.WALL_R - 4.0)
        ci = self.color_i % len(self.BALL_COLS)
        self.color_i += 1
        self.balls.append({
            "x": x, "y": 52.0, "vx": self.rng.uniform(-20.0, 20.0), "vy": 26.0,
            "col": self.BALL_COLS[ci], "ci": ci, "life": 4.4, "scored": False,
            "bell_cd": 0.0,
        })
        self.play(3, SND_POP)
        self._ring(x, 52.0, 3.0, 13.0, WHITE, 0.22)

    def _score_pad(self, pad, idx):
        if self.party_t > 0.0:
            return
        self.stars += 1
        self.note_i += 1
        self._hearts(pad["x"], 128.0, n=1)
        if self.stars >= self.STARS_NEEDED:
            self._start_party()

    def _start_party(self):
        self.party_t = self.PARTY_LEN
        self.stars = self.STARS_NEEDED
        self._confetti(36)
        self._ring(120.0, 150.0, 12.0, 104.0, YELLOW, 0.5)
        self._ring(120.0, 150.0, 8.0, 88.0, WHITE, 0.45)
        self._burst_all(120.0, 130.0, n=12, speed=66.0,
                        colors=(PINK, YELLOW, MINT, SLATE, WHITE))
        for b in self.balls:
            b["vy"] = min(b["vy"], -140.0)
        self.queue(0.05, 3, SND_FANFARE)

    def _update_ball(self, b, dt):
        b["life"] -= dt
        if b["bell_cd"] > 0.0:
            b["bell_cd"] = max(0.0, b["bell_cd"] - dt)
        b["vy"] += self.GRAV * dt
        b["x"] += b["vx"] * dt
        b["y"] += b["vy"] * dt
        # side walls
        if b["x"] < self.WALL_L:
            b["x"] = self.WALL_L
            if b["vx"] < 0.0:
                b["vx"] = -b["vx"] * 0.72
        elif b["x"] > self.WALL_R:
            b["x"] = self.WALL_R
            if b["vx"] > 0.0:
                b["vx"] = -b["vx"] * 0.72
        # pegs
        rr = 9.8
        for peg in self.pegs:
            dx = b["x"] - peg["x"]
            dy = b["y"] - peg["y"]
            d2 = dx * dx + dy * dy
            if d2 < rr * rr and d2 > 0.0001:
                d = math.sqrt(d2)
                nx, ny = dx / d, dy / d
                b["x"] = peg["x"] + nx * rr
                b["y"] = peg["y"] + ny * rr
                vn = b["vx"] * nx + b["vy"] * ny
                if vn < 0.0:
                    b["vx"] -= 1.72 * vn * nx
                    b["vy"] -= 1.72 * vn * ny
                    if abs(nx) < 0.3:
                        b["vx"] += self.rng.choice((-1.0, 1.0)) * self.rng.uniform(14.0, 24.0)
                    b["vx"] += self.rng.uniform(-7.0, 7.0)
                    b["vx"] = clamp(b["vx"], -110.0, 110.0)
                    b["vy"] = clamp(b["vy"], -150.0, 230.0)
                    peg["hit"] = 0.22
                    if b["bell_cd"] <= 0.0:
                        b["bell_cd"] = 0.09
                        self.play(2, SND_NOTE_BASE + ((peg["row"] * 2 + b["ci"]) % 8))
                        self.play(3, SND_BELL)
                        self._burst_stars(peg["x"], peg["y"] - 3.0, n=2, speed=26.0,
                                          colors=(YELLOW, WHITE, b["col"]))
        # pads / bottom
        if b["y"] + 6.0 >= self.PAD_TOUCH_Y and b["vy"] > 0.0:
            b["y"] = self.PAD_TOUCH_Y - 6.0
            idx = None
            for i, px in enumerate(self.PAD_XS):
                if abs(b["x"] - px) <= self.PAD_HALF:
                    idx = i
                    break
            if idx is not None:
                pad = self.pads[idx]
                pad["sq"] = 0.3
                b["vy"] = -max(46.0, abs(b["vy"]) * 0.5)
                b["vx"] = clamp(b["vx"] * 0.85 + (b["x"] - pad["x"]) * 0.7, -90.0, 90.0)
                self.play(2, SND_NOTE_BASE + self.PAD_NOTES[idx])
                self._ring(pad["x"], 148.0, 8.0, 34.0, WHITE, 0.28)
                self._burst_all(pad["x"], 144.0, n=6, speed=48.0,
                                colors=(pad["fill"], WHITE, YELLOW))
                if not b["scored"]:
                    b["scored"] = True
                    b["life"] = min(b["life"], 0.95)
                    self.play(3, SND_SPARKLE)
                    self._score_pad(pad, idx)
            else:
                b["vy"] = -abs(b["vy"]) * 0.45

    def update(self, dt, inp):
        for peg in self.pegs:
            if peg["hit"] > 0.0:
                peg["hit"] = max(0.0, peg["hit"] - dt)
        for pad in self.pads:
            if pad["sq"] > 0.0:
                pad["sq"] = max(0.0, pad["sq"] - dt)
        if self.party_t > 0.0:
            self.party_t = max(0.0, self.party_t - dt)
            if self.party_t == 0.0:
                self.stars = 0
                self.note_i = 0
                self.play(3, SND_POP)

        active = bool(inp.pressed or inp.held or inp.any_pressed)
        if inp.pressed:
            self._drop(inp.px)
            self.drop_cd = 0.24
        elif inp.held:
            self.drop_cd -= dt
            if self.drop_cd <= 0.0:
                self.drop_cd = 0.24
                self._drop(inp.px)
        else:
            self.drop_cd = 0.0
        if inp.any_pressed:
            self._drop(self.rng.uniform(self.WALL_L + 10.0, self.WALL_R - 10.0))

        alive = []
        for b in self.balls:
            self._update_ball(b, dt)
            if b["life"] > 0.0:
                alive.append(b)
                if b["y"] > 44.0 and self.frame % 3 == 0:
                    self._emit("star", b["x"], b["y"] - 5.0,
                               vx=self.rng.uniform(-4.0, 4.0), vy=self.rng.uniform(-8.0, 0.0),
                               life=0.28, color=b["col"], size=1)
            else:
                self._burst_all(b["x"], clamp(b["y"], 60.0, 148.0), n=5, speed=38.0,
                                colors=(b["col"], WHITE, YELLOW))
                self._ring(b["x"], clamp(b["y"], 60.0, 148.0), 4.0, 22.0, b["col"], 0.25)
        self.balls = alive

        if active:
            self.idle_t = 0.0
        else:
            self.idle_t += dt
        self._update_particles(dt)

    # ---- drawing ---------------------------------------------------------
    def draw(self):
        t = self.app.time
        # soft polka-dot wall and a wooden desk
        pyxel.rect(0, 0, WIDTH, 168, LGRAY)
        for gy in range(10, 162, 18):
            for gx in range(10 + ((gy // 18) % 2) * 12, WIDTH, 24):
                pyxel.pset(gx, gy, WHITE)
        pyxel.rect(0, 168, WIDTH, 12, CREAM)
        pyxel.rect(0, 168, WIDTH, 2, MAROON)
        for dx, dy, col in self.dots:
            pyxel.circ(int(dx), int(dy), 1, col)

        # pegboard frame and white board
        pyxel.rect(29, 41, 192, 128, GRAY)
        pyxel.rect(24, 38, 192, 128, MAROON)
        pyxel.rect(24, 38, 192, 3, BROWN)
        pyxel.rect(24, 38, 3, 128, BROWN)
        pyxel.rect(30, 44, 180, 116, WHITE)
        pyxel.rect(30, 44, 180, 3, LGRAY)
        pyxel.pset(35, 49, YELLOW)
        pyxel.pset(205, 49, YELLOW)
        pyxel.pset(35, 155, YELLOW)
        pyxel.pset(205, 155, YELLOW)

        # pads (little xylophone keys along the bottom)
        for pad in self.pads:
            cx = int(round(pad["x"]))
            dy = 1 if pad["sq"] > 0.0 else 0
            pyxel.elli(cx - 22, 146 + dy, 44, 14, NAVY)
            pyxel.elli(cx - 20, 147 + dy, 40, 11, pad["fill"])
            pyxel.elli(cx - 14, 148 + dy, 16, 3, WHITE)
            if pad["sq"] > 0.0:
                pyxel.elli(cx - 16, 150 + dy, 32, 5, YELLOW)

        # pegs
        for peg in self.pegs:
            x, y = int(peg["x"]), int(peg["y"])
            hit = peg["hit"] > 0.0
            pyxel.circ(x, y + 1, 4, BLUE)
            pyxel.circ(x, y, 4, NAVY)
            pyxel.circ(x, y, 3, WHITE if hit else BROWN)
            pyxel.pset(x - 1, y - 1, WHITE)

        # balls
        for b in self.balls:
            x, y = int(round(b["x"])), int(round(b["y"]))
            pyxel.circ(x, y, 6, NAVY)
            pyxel.circ(x, y, 5, b["col"])
            pyxel.circ(x - 2, y - 2, 2, WHITE)
        self._draw_particles()

        # gentle hint when the board has been still for a while
        if self.idle_t > self.HINT_DELAY and self.party_t <= 0.0 and not self.balls:
            self.draw_hand_hint(120.0, 92.0, t)
        draw_star_row(120.0, 14.0, self.STARS_NEEDED, self.stars, empty_col=NAVY, gap=12)


# ---------------------------------------------------------------------------
# Activity 16: PUCHI - pop a big sheet of bubble wrap
# ---------------------------------------------------------------------------


class PuchiActivity(Activity):
    SHEET = (14, 28, 212, 136)
    COLS, ROWS = 5, 5
    STARS_NEEDED = 5
    PARTY_LEN = 2.1
    HINT_DELAY = 2.2
    DRAG_REACH = 15.0


    def setup(self):
        sx, sy, sw, sh = self.SHEET
        self.bubbles = []
        for j in range(self.ROWS):
            for i in range(self.COLS):
                self.bubbles.append({
                    "x": sx + (i + 0.5) * sw / self.COLS,
                    "y": sy + (j + 0.5) * sh / self.ROWS,
                    "popped": False, "pop": 0.0,
                    "ph": self.rng.uniform(0.0, math.tau),
                })
        self.pop_count = 0
        self.stars = 0
        self.party_t = 0.0
        self.idle_t = 0.0
        self.deco = []
        for _ in range(12):
            side = self.rng.random()
            if side < 0.4:
                x = self.rng.choice((self.rng.uniform(4.0, 11.0), self.rng.uniform(229.0, 236.0)))
                y = self.rng.uniform(38.0, 158.0)
            elif side < 0.7:
                x = self.rng.uniform(10.0, 228.0)
                y = self.rng.uniform(7.0, 22.0)
            else:
                x = self.rng.uniform(10.0, 228.0)
                y = self.rng.uniform(169.0, 176.0)
            if y < 26.0 and 84.0 <= x <= 156.0:
                x = self.rng.choice((self.rng.uniform(6.0, 70.0), self.rng.uniform(170.0, 234.0)))
            self.deco.append((x, y, self.rng.choice((WHITE, LGRAY, YELLOW, PINK, MINT)),
                              self.rng.choice((2, 2, 3))))

    def enter(self):
        self.idle_t = 0.0

    def _nearest(self, px, py, limit):
        best = None
        bd = limit * limit
        for b in self.bubbles:
            if b["popped"]:
                continue
            dx = (px - b["x"]) / 1.45
            dy = py - b["y"]
            d = dx * dx + dy * dy
            if d < bd:
                bd = d
                best = b
        return best

    def _inside(self, px, py):
        x0, y0, w, h = self.SHEET
        return x0 - 4 <= px <= x0 + w + 4 and y0 - 4 <= py <= y0 + h + 4

    def _pop(self, b):
        if b is None or b["popped"]:
            return
        b["popped"] = True
        b["pop"] = 0.28
        self.pop_count += 1
        x, y = b["x"], b["y"]
        self._ring(x, y, 4.0, 24.0, WHITE, 0.26)
        self._burst_all(x, y, n=5, speed=40.0,
                        colors=(WHITE, LGRAY, SLATE, PINK, YELLOW))
        self.play(3, SND_POP)
        self.play(2, SND_NOTE_BASE + ((self.pop_count - 1) % 8))
        if self.pop_count % 5 == 0:
            self.stars = self.pop_count // 5
            self._hearts(x, y - 14.0, n=1)
            self._ring(x, y, 10.0, 48.0, YELLOW, 0.3)
        if self.pop_count >= len(self.bubbles) and self.party_t <= 0.0:
            self._start_party()

    def _start_party(self):
        self.party_t = self.PARTY_LEN
        self.stars = self.STARS_NEEDED
        self._confetti(40)
        self._hearts(120.0, 92.0, n=4)
        self._ring(120.0, 96.0, 12.0, 114.0, YELLOW, 0.5)
        self._ring(120.0, 96.0, 8.0, 96.0, WHITE, 0.45)
        self.queue(0.05, 3, SND_CLEAN)
        self.queue(0.32, 3, SND_FANFARE)

    def _reset(self):
        for b in self.bubbles:
            b["popped"] = False
            b["pop"] = 0.0
        self.pop_count = 0
        self.stars = 0
        self.idle_t = 0.0
        self.play(3, SND_POP)
        self._ring(120.0, 96.0, 8.0, 92.0, WHITE, 0.32)

    def update(self, dt, inp):
        for b in self.bubbles:
            if b["pop"] > 0.0:
                b["pop"] = max(0.0, b["pop"] - dt)
        if self.party_t > 0.0:
            self.party_t = max(0.0, self.party_t - dt)
            self.idle_t = 0.0
            if inp.pressed:
                self._ring(inp.px, inp.py, 4.0, 24.0, WHITE, 0.28)
                self._burst_all(inp.px, inp.py, n=6, speed=48.0)
                self.play(3, SND_POP)
            elif inp.any_pressed:
                self._burst_all(120.0 + self.rng.uniform(-60.0, 60.0),
                                96.0 + self.rng.uniform(-40.0, 30.0), n=6, speed=48.0)
                self.play(2, SND_NOTE_BASE + (self.pop_count % 8))
            if self.party_t == 0.0:
                self._reset()
            self._update_particles(dt)
            return

        active = bool(inp.pressed or inp.held or inp.any_pressed)
        if inp.pressed:
            if self._inside(inp.px, inp.py):
                b = self._nearest(inp.px, inp.py, 1000.0)   # any tap pops the nearest one
                self._pop(b)
            else:
                self._ring(inp.px, inp.py, 2.0, 12.0, WHITE, 0.25)
                self._burst_stars(inp.px, inp.py, n=3, speed=28.0,
                                  colors=(WHITE, YELLOW, PINK, MINT))
                self.play(3, SND_POP)
        elif inp.held and self._inside(inp.px, inp.py):
            b = self._nearest(inp.px, inp.py, self.DRAG_REACH)
            self._pop(b)
        if inp.any_pressed:
            todo = [b for b in self.bubbles if not b["popped"]]
            if todo:
                self._pop(self.rng.choice(todo))
            else:
                self._burst_all(120.0, 96.0, n=6, speed=44.0)
                self.play(3, SND_SPARKLE)

        if active:
            self.idle_t = 0.0
        else:
            self.idle_t += dt
        self._update_particles(dt)

    # ---- drawing ---------------------------------------------------------
    def draw(self):
        t = self.app.time
        # sky-blue table with a few tiny bubbles around the sheet
        pyxel.rect(0, 0, WIDTH, HEIGHT, SLATE)
        for dx, dy, col, r in self.deco:
            draw_bubble(dx, dy, r, col, WHITE)
        sx, sy, sw, sh = self.SHEET
        # sheet shadow, dark rim and pale bubble-wrap
        pyxel.rect(sx + 4, sy + 5, sw, sh, NAVY)
        pyxel.rect(sx, sy, sw, sh, NAVY)
        pyxel.rect(sx + 3, sy + 3, sw - 6, sh - 6, LGRAY)
        # sticky tape at the top corners
        pyxel.rect(28, sy - 4, 26, 8, PINK)
        pyxel.rect(28, sy - 4, 26, 2, CREAM)
        pyxel.rect(186, sy - 4, 26, 8, PINK)
        pyxel.rect(186, sy - 4, 26, 2, CREAM)

        for b in self.bubbles:
            cx, cy = int(round(b["x"])), int(round(b["y"]))
            if b["popped"]:
                # flat, popped dimple
                pyxel.elli(cx - 13, cy - 8, 26, 16, SLATE)
                pyxel.elli(cx - 11, cy - 6, 22, 12, GRAY)
                pyxel.line(cx - 5, cy + 2, cx + 4, cy + 3, SLATE)
                pyxel.line(cx - 2, cy - 2, cx + 5, cy - 1, LGRAY)
            else:
                # glossy dome with a soft lower shade and a bright glint
                pyxel.elli(cx - 16, cy - 11, 32, 22, SLATE)
                pyxel.elli(cx - 14, cy - 9, 28, 18, WHITE)
                pyxel.elli(cx - 11, cy + 2, 22, 7, LGRAY)
                pyxel.line(cx - 11, cy - 7, cx - 6, cy - 9, WHITE)
                pyxel.line(cx - 9, cy - 9, cx - 5, cy - 10, WHITE)

        if self.party_t <= 0.0 and self.idle_t > self.HINT_DELAY:
            for b in self.bubbles:
                if not b["popped"]:
                    self.draw_hand_hint(b["x"], b["y"], t)
                    break
        draw_star_row(120.0, 14.0, self.STARS_NEEDED, self.stars, empty_col=NAVY, gap=12)
        self._draw_particles()


# ---------------------------------------------------------------------------
# Activity 17: DANCE - tap and the four friends dance on the starry stage
# ---------------------------------------------------------------------------


class DanceActivity(Activity):
    XS = (46.0, 95.0, 144.0, 193.0)
    BASE_Y = 128.0
    KINDS = ("puni", "kero", "piyo", "usa")
    STARS_NEEDED = 5
    PARTY_LEN = 2.3
    MOVE_TIME = 0.55
    HINT_DELAY = 2.0


    def setup(self):
        self.dancers = []
        for i, kind in enumerate(self.KINDS):
            c = Creature(self, kind, self.XS[i], self.BASE_Y, 15, i * 1.5 + 0.4)
            c.move_t = 1e9
            c.note_t = 1e9
            c.blink_t = self.rng.uniform(1.2, 3.5)
            self.dancers.append(c)
        self.creatures = self.dancers
        self.move_i = 0
        self.move_t = 0.0
        self.move_kind = 0
        self.stars = 0
        self.note_i = 0
        self.party_t = 0.0
        self.idle_t = 0.0
        self.sparkles = [
            (self.rng.uniform(6.0, WIDTH - 6.0), self.rng.uniform(8.0, 96.0),
             self.rng.choice((WHITE, YELLOW, SLATE, PINK, LGRAY)),
             self.rng.uniform(0.0, math.tau))
            for _ in range(20)
        ]

    def enter(self):
        self.idle_t = 0.0

    def _dance(self):
        if self.party_t > 0.0:
            self._burst_all(120.0 + self.rng.uniform(-40.0, 40.0),
                            96.0 + self.rng.uniform(-22.0, 10.0), n=6, speed=50.0)
            self.play(2, SND_NOTE_BASE + (self.note_i % 8))
            self.note_i += 1
            self.play(3, SND_DRUM_BASE + self.rng.randrange(5))
            return
        kind = self.move_i % 4
        self.move_i += 1
        self.move_kind = kind
        self.move_t = self.MOVE_TIME
        for i, c in enumerate(self.dancers):
            c.happy = max(c.happy, 0.8)
            c.sq = min(1.25, c.sq + 0.35)
            c.sq_v = 0.0
            if kind == 0:                       # big jump
                c.vz = 92.0 + i * 9.0
            elif kind == 1:                     # wiggle
                if c.z <= 0.3:
                    c.vz = 44.0
            elif kind == 2:                     # side-to-side clap
                if c.z <= 0.3:
                    c.vz = 62.0
            else:                               # super cheer
                c.vz = 124.0 - i * 8.0
        self.play(3, SND_DRUM_BASE + kind)
        self.play(2, SND_NOTE_BASE + (self.note_i % 8))
        self.note_i += 1
        if kind in (0, 3):
            self.queue(0.06, 3, VOICE[self.KINDS[kind]])
        self._ring(120.0, 110.0, 8.0, 54.0, YELLOW if kind == 3 else WHITE, 0.3)
        self._burst_all(120.0, 104.0, n=6 if kind < 3 else 10, speed=48.0,
                        colors=(PINK, YELLOW, MINT, SLATE, WHITE))
        if kind == 3:
            for i in range(len(self.dancers)):
                self._hearts(self.XS[i], 98.0, n=1)
        self.stars += 1
        if self.stars >= self.STARS_NEEDED:
            self._start_party()

    def _start_party(self):
        self.party_t = self.PARTY_LEN
        self.stars = self.STARS_NEEDED
        self.move_kind = 3
        self.move_t = 0.7
        self._confetti(38)
        self._hearts(120.0, 92.0, n=4)
        self._ring(120.0, 104.0, 12.0, 100.0, YELLOW, 0.5)
        self._ring(120.0, 104.0, 8.0, 84.0, WHITE, 0.45)
        self.queue(0.05, 3, SND_FANFARE)
        for i, c in enumerate(self.dancers):
            c.happy = 2.2
            c.vz = 118.0 - i * 6.0

    def update(self, dt, inp):
        if self.move_t > 0.0:
            self.move_t = max(0.0, self.move_t - dt)
        if self.party_t > 0.0:
            self.party_t = max(0.0, self.party_t - dt)
            if self.party_t == 0.0:
                self.stars = 0
                self.note_i = 0
                self.idle_t = 0.0
                self.play(3, SND_POP)
        if inp.pressed or inp.any_pressed:
            self._dance()
            self.idle_t = 0.0
        elif inp.held:
            self.idle_t = 0.0
        else:
            self.idle_t += dt

        t = self.app.time
        party = self.party_t > 0.0
        for i, c in enumerate(self.dancers):
            c.update(dt)
            ofs = 0.0
            if self.move_t > 0.0:
                u = 1.0 - self.move_t / (0.7 if party else self.MOVE_TIME)
                u = clamp(u, 0.0, 1.0)
                if self.move_kind == 1:
                    ofs = math.sin(u * math.pi * 4.0 + i * 0.5) * 8.0
                elif self.move_kind == 2:
                    sign = 1.0 if i % 2 == 0 else -1.0
                    ofs = sign * math.sin(u * math.pi) * 7.0
            beat = abs(math.sin(t * (6.8 if party else 5.2) + i * 0.55))
            c.x = self.XS[i] + ofs
            c.y = self.BASE_Y - beat * (4.0 if party else 3.0)
            c.tx, c.ty = c.x, c.y
        self._update_particles(dt)

    # ---- drawing ---------------------------------------------------------
    def draw(self):
        t = self.app.time
        party = self.party_t > 0.0
        # starry night sky
        pyxel.rect(0, 0, WIDTH, HEIGHT, NAVY)
        for sx, sy, col, ph in self.sparkles:
            if math.sin(t * 2.2 + ph) > -0.3:
                sparkle(sx, sy, col, 1)
            else:
                pyxel.pset(int(sx), int(sy), col)
        # crescent moon in the top-right corner
        pyxel.circ(214, 30, 12, YELLOW)
        pyxel.circ(208, 26, 10, NAVY)
        # disco ball hanging from the top edge
        pyxel.line(120, 0, 120, 26, SLATE)
        pyxel.circ(120, 34, 10, GRAY)
        pyxel.circ(120, 34, 8, LGRAY)
        for ox, oy, col in ((-4, -4, WHITE), (0, -4, SLATE), (4, -4, WHITE),
                            (-5, 0, SLATE), (-1, 0, WHITE), (3, 0, SLATE),
                            (-4, 4, WHITE), (0, 4, SLATE), (4, 4, WHITE)):
            pyxel.rect(120 + ox - 1, 34 + oy - 1, 3, 3, col)
        gx = 120 + int(round(math.cos(t * 2.4) * 15.0))
        gy = 34 + int(round(math.sin(t * 2.4) * 10.0))
        sparkle(gx, gy, WHITE, 2)
        # floating notes behind the dancers
        for k in range(5):
            nx = 14 + k * 53 + math.sin(t * 1.1 + k * 1.7) * 9.0
            ny = 104.0 - ((t * 15.0 + k * 29.0) % 56.0)
            if 30.0 <= ny <= 104.0 and not (88.0 <= nx <= 152.0 and ny < 78.0):
                draw_note(nx, ny, (PINK, YELLOW, SLATE, MINT, CREAM)[k])
        # stage floor with coloured light pools
        pyxel.rect(0, 142, WIDTH, 38, MAROON)
        pyxel.rect(0, 142, WIDTH, 3, PURPLE)
        pyxel.rect(0, 145, WIDTH, 2, BROWN)
        for x in range(14, WIDTH, 24):
            pyxel.line(x, 147, x, 180, PURPLE)
        pool_out = (CRIMSON, TEAL, BROWN, PURPLE)
        pool_in = (PINK, MINT, YELLOW, SLATE)
        for i, px in enumerate(self.XS):
            pyxel.elli(int(px) - 25, 148, 50, 12, pool_out[i])
            pyxel.elli(int(px) - 21, 149, 42, 8, pool_in[i])
        # footlights along the front of the stage
        for i, x in enumerate(range(10, WIDTH, 22)):
            on = (i + self.frame // 6) % 2 == 0
            pyxel.circ(x, 143, 2, YELLOW if on else CREAM)
            pyxel.pset(x - 1, 142, WHITE)
        # the four dancers
        for c in self.dancers:
            c.draw(NAVY)
        self._draw_particles()
        # gentle hint while standing still
        if self.idle_t > self.HINT_DELAY and not party:
            self.draw_hand_hint(120.0, 90.0, t)
        draw_star_row(120.0, 14.0, self.STARS_NEEDED, self.stars, empty_col=PURPLE, gap=12)


# ---------------------------------------------------------------------------
# Activity 18: SLIDE - Puni slides down into the ball pit again and again
# ---------------------------------------------------------------------------


class SlideActivity(Activity):
    READY = (84.0, 50.0)
    CURVE = ((84.0, 62.0), (164.0, 70.0), (194.0, 132.0))
    PIT_C = (198.0, 143.0)
    SLIDE_TIME = 0.80
    SPLASH_TIME = 0.55
    RETURN_TIME = 0.55
    STARS_NEEDED = 5
    PARTY_LEN = 2.0
    HINT_DELAY = 2.2

    def setup(self):
        self.clouds = DEFAULT_CLOUDS
        self.puni = Creature(self, "puni", self.READY[0], self.READY[1], 13, 0.3)
        self.kero = Creature(self, "kero", 36.0, 152.0, 12, 1.1)
        self.piyo = Creature(self, "piyo", 152.0, 152.0, 11, 2.2)
        self.creatures = [self.puni, self.kero, self.piyo]
        for c in self.creatures:
            c.move_t = 1e9
            c.note_t = 1e9
        self.state = "ready"
        self.state_t = 0.0
        self.queued = False
        self.slide_n2 = False
        self.slide_n3 = False
        self.slides = 0
        self.stars = 0
        self.note_i = 0
        self.party_t = 0.0
        self.idle_t = 0.0
        self.splash_t = 0.0
        cols = (PINK, YELLOW, MINT, SLATE, WHITE, PURPLE, CRIMSON)
        self.pit_balls = []
        for _ in range(20):
            front = self.rng.random() < 0.5
            self.pit_balls.append({
                "x": self.rng.uniform(172.0, 230.0),
                "y": self.rng.uniform(143.0, 158.0) if front else self.rng.uniform(137.0, 146.0),
                "col": self.rng.choice(cols), "ph": self.rng.uniform(0.0, math.tau),
                "r": self.rng.uniform(4.0, 6.0), "front": front,
            })
        self.tufts = []
        for _ in range(16):
            self.tufts.append((self.rng.uniform(6.0, WIDTH - 6.0),
                               self.rng.uniform(140.0, 176.0),
                               self.rng.choice((TEAL, MINT, TEAL))))
        self.daisies = []
        for _ in range(9):
            self.daisies.append((self.rng.uniform(8.0, WIDTH - 8.0),
                                 self.rng.uniform(138.0, 174.0),
                                 self.rng.choice((WHITE, YELLOW, PINK))))

    def enter(self):
        self.idle_t = 0.0

    def _bez(self, u):
        (x0, y0), (x1, y1), (x2, y2) = self.CURVE
        a = (1.0 - u) * (1.0 - u)
        b = 2.0 * (1.0 - u) * u
        c = u * u
        return a * x0 + b * x1 + c * x2, a * y0 + b * y1 + c * y2

    def _start_slide(self):
        self.state = "slide"
        self.state_t = 0.0
        self.slide_n2 = False
        self.slide_n3 = False
        self.puni.happy = 1.0
        self.puni.sq = min(1.2, self.puni.sq + 0.45)
        self.puni.sq_v = 0.0
        self.play(3, SND_WHEE)
        self.play(2, SND_NOTE_BASE + 0)
        self.emit_note(self.READY[0] + 10.0, self.READY[1] - 18.0, PINK)

    def _splash(self):
        self.state = "splash"
        self.state_t = 0.0
        self.splash_t = 0.6
        x, y = self.PIT_C
        self._ring(x, 144.0, 8.0, 48.0, WHITE, 0.32)
        self._burst_all(x, 138.0, n=10, speed=62.0,
                        colors=(PINK, YELLOW, MINT, SLATE, WHITE))
        self._bubbles(x, 140.0, n=5, colors=(WHITE, LGRAY, SLATE, PINK))
        self._hearts(x - 6.0, 124.0, n=2)
        self.play(2, SND_NOTE_BASE + 4)
        self.play(3, SND_POP)
        self.queue(0.14, 3, VOICE["puni"])
        self.puni.happy = 1.2
        self.puni.sq = 1.1
        self.puni.sq_v = 0.0
        for c in (self.kero, self.piyo):
            c.happy = max(c.happy, 1.0)
            c.sq = min(1.2, c.sq + 0.45)
            c.sq_v = 0.0
            if c.z <= 0.3:
                c.vz = 78.0
        if self.party_t <= 0.0:
            self.slides += 1
            self.stars = min(self.STARS_NEEDED, self.slides)
            self.note_i += 1
            if self.slides >= self.STARS_NEEDED:
                self._start_party()

    def _start_party(self):
        self.party_t = self.PARTY_LEN
        self.stars = self.STARS_NEEDED
        self._confetti(38)
        self._hearts(120.0, 86.0, n=4)
        self._ring(198.0, 140.0, 10.0, 92.0, YELLOW, 0.5)
        self._ring(120.0, 70.0, 12.0, 110.0, WHITE, 0.45)
        self.queue(0.05, 3, SND_CLEAN)
        self.queue(0.32, 3, SND_FANFARE)
        for c in self.creatures:
            c.happy = 2.2
            if c.z <= 0.3:
                c.vz = 108.0

    def update(self, dt, inp):
        active = bool(inp.pressed or inp.any_pressed)
        if active:
            self.idle_t = 0.0
            if self.state == "ready" and self.party_t <= 0.0:
                self._start_slide()
            else:
                self.queued = True
                if inp.pressed:
                    self._burst_stars(clamp(inp.px, 10.0, WIDTH - 10.0),
                                      clamp(inp.py, 30.0, HEIGHT - 10.0),
                                      n=3, speed=30.0, colors=(YELLOW, WHITE, PINK, MINT))
        elif inp.held:
            self.idle_t = 0.0
        else:
            self.idle_t += dt
        if self.splash_t > 0.0:
            self.splash_t = max(0.0, self.splash_t - dt)

        if self.state == "slide":
            self.state_t += dt
            u = min(1.0, self.state_t / self.SLIDE_TIME)
            if u >= 0.36 and not self.slide_n2:
                self.slide_n2 = True
                self.play(2, SND_NOTE_BASE + 1)
            if u >= 0.68 and not self.slide_n3:
                self.slide_n3 = True
                self.play(2, SND_NOTE_BASE + 2)
            if u >= 1.0:
                self._splash()
        elif self.state == "splash":
            self.state_t += dt
            if self.state_t >= self.SPLASH_TIME:
                self.state = "return"
                self.state_t = 0.0
        elif self.state == "return":
            self.state_t += dt
            if self.frame % 2 == 0:
                self._emit("star", self.puni.x + self.rng.uniform(-5.0, 5.0),
                           self.puni.y - 8.0 + self.rng.uniform(-4.0, 4.0),
                           vx=self.rng.uniform(-8.0, 8.0), vy=self.rng.uniform(-8.0, 4.0),
                           life=0.3, color=self.rng.choice((YELLOW, WHITE, PINK, MINT)), size=1)
            if self.state_t >= self.RETURN_TIME:
                self.state = "ready"
                self.state_t = 0.0

        if self.party_t > 0.0:
            self.party_t = max(0.0, self.party_t - dt)
            if self.party_t == 0.0:
                self.slides = 0
                self.stars = 0
                self.note_i = 0
                self.idle_t = 0.0
                self.play(3, SND_POP)
        if self.state == "ready" and self.queued and self.party_t <= 0.0:
            self.queued = False
            self._start_slide()

        for c in (self.kero, self.piyo):
            c.update(dt)
            c.x = c.ax
            c.y = c.ay
            c.tx, c.ty = c.ax, c.ay
        self.puni.update(dt)
        self.puni.z = 0.0
        self.puni.vz = 0.0
        self._place_puni()
        self._update_particles(dt)

    def _place_puni(self):
        p = self.puni
        if self.state == "ready":
            p.x = self.READY[0]
            p.y = self.READY[1] + math.sin(self.app.time * 3.0) * 1.2
        elif self.state == "slide":
            u = clamp(self.state_t / self.SLIDE_TIME, 0.0, 1.0)
            bx, by = self._bez(u ** 1.55)
            p.x, p.y = bx, by - 8.0
        elif self.state == "splash":
            prog = clamp(self.state_t / self.SPLASH_TIME, 0.0, 1.0)
            p.x = self.PIT_C[0] + math.sin(prog * 17.0) * 2.0
            p.y = self.PIT_C[1] + math.sin(prog * 13.0) * 1.5
        else:  # return arc
            u = clamp(self.state_t / self.RETURN_TIME, 0.0, 1.0)
            e = u * u * (3.0 - 2.0 * u)
            x0, y0 = self.PIT_C[0], self.PIT_C[1] - 6.0
            x1, y1 = 138.0, 18.0
            x2, y2 = self.READY[0], self.READY[1]
            p.x = (1 - e) ** 2 * x0 + 2 * (1 - e) * e * x1 + e * e * x2
            p.y = (1 - e) ** 2 * y0 + 2 * (1 - e) * e * y1 + e * e * y2
        p.tx, p.ty = p.x, p.y

    # ---- drawing ---------------------------------------------------------
    def _draw_bg(self, t):
        pyxel.rect(0, 0, WIDTH, 124, SLATE)
        pyxel.circ(210, 28, 14, YELLOW)
        pyxel.circ(205, 23, 4, CREAM)
        for cx0, cy0, sc, sp in self.clouds:
            cx = (cx0 + t * sp * 2.2) % (WIDTH + 70.0) - 35.0
            _cloud(cx, cy0 * 0.75 + 6.0, sc * 0.8, WHITE)
        pyxel.elli(-40, 96, 180, 46, TEAL)
        pyxel.elli(110, 98, 180, 44, TEAL)
        pyxel.elli(-20, 104, 150, 32, MINT)
        pyxel.elli(130, 106, 140, 28, MINT)
        pyxel.rect(0, 122, WIDTH, 58, MINT)
        pyxel.rect(0, 122, WIDTH, 2, TEAL)
        for gx, gy, col in self.tufts:
            x, y = int(gx), int(gy)
            pyxel.line(x, y, x - 2, y - 4, col)
            pyxel.line(x, y, x, y - 5, col)
            pyxel.line(x, y, x + 2, y - 4, col)
        for fx, fy, col in self.daisies:
            x, y = int(fx), int(fy)
            pyxel.line(x, y, x, y + 3, TEAL)
            pyxel.circ(x, y, 2, col)
            pyxel.pset(x, y, YELLOW)

    def _draw_playground(self):
        # soft shadows on the lawn
        pyxel.elli(44, 152, 76, 9, TEAL)
        # ladder
        for rx_ in (58, 72):
            pyxel.rect(rx_, 62, 5, 96, MAROON)
            pyxel.rect(rx_, 62, 2, 96, BROWN)
        for ry in range(75, 154, 11):
            pyxel.rect(63, ry, 9, 4, BROWN)
            pyxel.pset(64, ry, CREAM)
        # platform, support posts
        pyxel.rect(52, 60, 48, 7, MAROON)
        pyxel.rect(52, 60, 48, 2, BROWN)
        pyxel.rect(92, 67, 5, 92, MAROON)
        pyxel.rect(92, 67, 2, 92, BROWN)
        pyxel.rect(166, 104, 5, 52, MAROON)
        pyxel.rect(166, 104, 2, 52, BROWN)
        pyxel.rect(161, 156, 15, 4, BROWN)
        # chute (a curving tube)
        pts = [self._bez(i / 18.0) for i in range(19)]
        for px_, py_ in pts:
            pyxel.circ(int(round(px_)), int(round(py_)) + 1, 8, MAROON)
        for px_, py_ in pts:
            pyxel.circ(int(round(px_)), int(round(py_)), 7, BROWN)
        for px_, py_ in pts:
            pyxel.circ(int(round(px_)), int(round(py_)) - 1, 5, YELLOW)
        for px_, py_ in pts[2::3]:
            pyxel.pset(int(round(px_)) - 2, int(round(py_)) - 3, WHITE)

    def _splash_lift(self, b):
        if self.splash_t <= 0.0:
            return 0.0
        k = self.splash_t / 0.6
        return abs(math.sin((0.6 - self.splash_t) * 24.0 + b["ph"])) * 5.0 * k

    def _draw_pit_back(self, t, front):
        if not front:
            # tub back rim and interior
            pyxel.elli(160, 134, 82, 18, NAVY)
            pyxel.elli(163, 136, 76, 14, SLATE)
        for b in self.pit_balls:
            if b["front"] != front:
                continue
            x = int(round(b["x"]))
            y = int(round(b["y"] - self._splash_lift(b) + math.sin(t * 2.0 + b["ph"]) * 0.6))
            r = int(round(b["r"]))
            pyxel.circ(x, y, r + 1, NAVY)
            pyxel.circ(x, y, r, b["col"])
            pyxel.pset(x - max(1, r // 2), y - max(1, r // 2), WHITE)
        if front:
            # front wall of the tub
            pyxel.rect(170, 148, 68, 20, NAVY)
            pyxel.elli(166, 158, 76, 16, NAVY)
            pyxel.rect(173, 148, 62, 20, BLUE)
            pyxel.elli(169, 159, 70, 12, BLUE)
            pyxel.rect(173, 148, 62, 2, SLATE)
            pyxel.rect(173, 152, 3, 16, SLATE)

    def draw(self):
        t = self.app.time
        self._draw_bg(t)
        self._draw_playground()
        # spectators
        self.kero.draw(TEAL)
        self.piyo.draw(TEAL)
        # ball pit: back half, Puni, then front balls and tub wall
        self._draw_pit_back(t, front=False)
        shadow = TEAL if self.state in ("ready", "slide", "return") else MAROON
        self.puni.draw(shadow)
        self._draw_pit_back(t, front=True)
        self._draw_particles()
        if (self.state == "ready" and self.party_t <= 0.0
                and self.idle_t > self.HINT_DELAY):
            self.draw_hand_hint(self.READY[0], self.READY[1] - 22.0, t)
        draw_star_row(120.0, 14.0, self.STARS_NEEDED, self.stars, empty_col=NAVY, gap=12)


# ---------------------------------------------------------------------------
# Activity 19: DOKO - "where is ...?": find the friend shown in the bubble
# ---------------------------------------------------------------------------


class DokoActivity(Activity):
    """A cosy house with six windows; find the friend shown in the bubble."""

    WIN_XS = (58.0, 120.0, 182.0)
    WIN_YS = (102.0, 145.0)
    SHUTTERS = (PINK, MINT, YELLOW, SLATE, PURPLE, CRIMSON)
    STARS_NEEDED = 5
    FOUND_TIME = 0.85
    SHUFFLE_TIME = 0.5
    PARTY_LEN = 2.1
    HINT_DELAY = 2.6
    TARGET_C = (186.0, 24.0)


    def setup(self):
        self.clouds = DEFAULT_CLOUDS
        self.friends = []
        self.creatures = []
        slots = list(range(6))
        self.rng.shuffle(slots)
        for i, kind in enumerate(SPECIES):
            c = Creature(self, kind, 0.0, 0.0, 9.5, i * 1.3 + 0.4)
            c.move_t = 1e9
            c.note_t = 1e9
            c.blink_t = self.rng.uniform(1.2, 3.6)
            self.friends.append({"kind": kind, "c": c, "slot": slots[i]})
            self.creatures.append(c)
        self.tufts = []
        for _ in range(10):
            if self.rng.random() < 0.5:
                x = self.rng.choice((self.rng.uniform(4.0, 20.0), self.rng.uniform(220.0, 236.0)))
                y = self.rng.uniform(158.0, 172.0)
            else:
                x = self.rng.uniform(8.0, 232.0)
                y = self.rng.uniform(175.0, 177.0)
            self.tufts.append((x, y, self.rng.choice((TEAL, MINT, TEAL))))
        self.daisies = []
        for _ in range(7):
            if self.rng.random() < 0.5:
                x = self.rng.choice((self.rng.uniform(5.0, 20.0), self.rng.uniform(220.0, 236.0)))
                y = self.rng.uniform(155.0, 171.0)
            else:
                x = self.rng.uniform(10.0, 230.0)
                y = self.rng.uniform(174.0, 176.0)
            self.daisies.append((x, y, self.rng.choice((WHITE, YELLOW, PINK))))
        self.phase = "play"
        self.phase_t = 0.0
        self.stars = 0
        self.note_i = 0
        self.wrong_i = 0
        self.idle_t = 0.0
        self.target_t = 0.0
        self.target_kind = self.rng.choice(SPECIES)
        self.found_kind = None

    def enter(self):
        self.idle_t = 0.0

    # ---- helpers ---------------------------------------------------------
    def _slot_xy(self, slot):
        return self.WIN_XS[slot % 3], self.WIN_YS[slot // 3]

    def _friend_at_slot(self, slot):
        for f in self.friends:
            if f["slot"] == slot:
                return f
        return None

    def _target_friend(self):
        for f in self.friends:
            if f["kind"] == self.target_kind:
                return f
        return None

    def _slot_at(self, px, py):
        best = None
        best_d = 1e9
        for slot in range(6):
            wx, wy = self._slot_xy(slot)
            dx = abs(px - wx)
            dy = abs(py - wy)
            if dx <= 29.0 and dy <= 25.0:
                d = dx * dx + dy * dy
                if d < best_d:
                    best_d = d
                    best = slot
        return best

    def _found(self, f):
        if self.phase != "play":
            return
        c = f["c"]
        wx, wy = self._slot_xy(f["slot"])
        c.happy = 1.3
        c.sq = min(1.25, c.sq + 0.6)
        c.sq_v = 0.0
        if c.z <= 0.3:
            c.vz = 95.0
        self.stars += 1
        self.note_i += 1
        self.wrong_i = 0
        self.idle_t = 0.0
        self.target_t = 0.5
        self.found_kind = f["kind"]
        self._ring(wx, wy, 8.0, 52.0, YELLOW, 0.34)
        self._ring(wx, wy, 5.0, 40.0, WHITE, 0.3)
        self._burst_all(wx, wy - 4.0, n=9, speed=54.0,
                        colors=(YELLOW, WHITE, PINK, MINT, ACCENTS[f["kind"]]))
        self._hearts(wx, wy - 26.0, n=2)
        self.play(3, SND_CLEAN)
        self.play(2, SND_NOTE_BASE + ((self.note_i - 1) % 8))
        self.queue(0.1, 3, VOICE[f["kind"]])
        self.phase = "found"
        self.phase_t = self.FOUND_TIME

    def _miss(self, f):
        c = f["c"]
        wx, wy = self._slot_xy(f["slot"])
        c.happy = max(c.happy, 0.8)
        c.sq = min(1.2, c.sq + 0.5)
        c.sq_v = 0.0
        if c.z <= 0.3:
            c.vz = 42.0
        self.wrong_i += 1
        self.target_t = 0.35
        self._ring(wx, wy, 6.0, 30.0, WHITE, 0.26)
        self._burst_stars(wx, wy - 4.0, n=3, speed=30.0, colors=(WHITE, YELLOW, PINK))
        self.play(3, VOICE[f["kind"]])

    def _start_shuffle(self):
        self.phase = "shuffle"
        self.phase_t = self.SHUFFLE_TIME
        self.idle_t = 0.0
        self.wrong_i = 0
        self.play(3, SND_POP)
        self._ring(120.0, 120.0, 10.0, 100.0, WHITE, 0.3)

    def _finish_shuffle(self):
        n = len(self.friends)
        slots = list(range(n))
        for _ in range(30):
            self.rng.shuffle(slots)
            if all(slots[i] != self.friends[i]["slot"] for i in range(n)):
                break
        for f, sl in zip(self.friends, slots):
            f["slot"] = sl
            c = f["c"]
            c.z = 0.0
            c.vz = 0.0
            c.happy = 0.6
            c.sq = min(1.2, c.sq + 0.4)
            c.sq_v = 0.0
        choices = [k for k in SPECIES if k != self.found_kind] or list(SPECIES)
        self.target_kind = self.rng.choice(choices)
        self.found_kind = None
        self.phase = "play"
        self.phase_t = 0.0
        self.target_t = 0.45
        self.idle_t = 0.0
        self.play(3, SND_PEEK)
        self._burst_all(120.0, 100.0, n=8, speed=48.0, colors=(YELLOW, WHITE, PINK, MINT))

    def _start_party(self):
        self.phase = "party"
        self.phase_t = self.PARTY_LEN
        self.stars = self.STARS_NEEDED
        self._confetti(36)
        self._ring(self.TARGET_C[0], self.TARGET_C[1], 12.0, 92.0, YELLOW, 0.5)
        self._ring(120.0, 84.0, 16.0, 122.0, WHITE, 0.45)
        self._hearts(120.0, 72.0, n=4)
        for f in self.friends:
            c = f["c"]
            c.happy = 1.8
            if c.z <= 0.3:
                c.vz = 85.0
        self.queue(0.05, 3, SND_FANFARE)

    # ---- update ----------------------------------------------------------
    def update(self, dt, inp):
        if self.target_t > 0.0:
            self.target_t = max(0.0, self.target_t - dt)
        for f in self.friends:
            c = f["c"]
            c.update(dt)
            wx, wy = self._slot_xy(f["slot"])
            c.x = wx
            c.y = wy + 1.0
            c.tx, c.ty = c.x, c.y

        if self.phase in ("found", "shuffle", "party"):
            self.phase_t -= dt
            if self.phase == "party":
                if inp.pressed:
                    self._ring(inp.px, inp.py, 4.0, 24.0, WHITE, 0.28)
                    self._burst_all(inp.px, inp.py, n=6, speed=48.0)
                    self.play(3, SND_POP)
                elif inp.any_pressed:
                    self._burst_all(120.0 + self.rng.uniform(-60.0, 60.0),
                                    100.0 + self.rng.uniform(-30.0, 20.0), n=6, speed=48.0)
                    self.play(2, SND_NOTE_BASE + (self.note_i % 8))
                    self.note_i += 1
            elif inp.pressed:
                self._burst_stars(inp.px, inp.py, n=2, speed=24.0, colors=(WHITE, YELLOW))
            if self.phase_t <= 0.0:
                if self.phase == "found":
                    if self.stars >= self.STARS_NEEDED:
                        self._start_party()
                    else:
                        self._start_shuffle()
                elif self.phase == "shuffle":
                    self._finish_shuffle()
                elif self.phase == "party":
                    self.stars = 0
                    self.note_i = 0
                    self.wrong_i = 0
                    self._start_shuffle()
            self._update_particles(dt)
            return

        # ---- play: tap a window (or press any key) -------------------------
        if inp.pressed:
            slot = self._slot_at(inp.px, inp.py)
            if slot is None:
                self._ring(inp.px, inp.py, 2.0, 12.0, WHITE, 0.25)
                self._burst_stars(inp.px, inp.py, n=2, speed=24.0)
                self.play(3, SND_POP)
            else:
                f = self._friend_at_slot(slot)
                if f is not None:
                    if f["kind"] == self.target_kind:
                        self._found(f)
                    else:
                        self._miss(f)
        elif inp.any_pressed:
            f = self._target_friend()
            if f is not None:
                self._found(f)
        if inp.pressed or inp.held or inp.any_pressed:
            self.idle_t = 0.0
        else:
            self.idle_t += dt
        self._update_particles(dt)

    # ---- drawing ---------------------------------------------------------
    def _draw_bg(self, t):
        pyxel.rect(0, 0, WIDTH, HEIGHT, SLATE)
        # sun peeking up just left of the roof
        pyxel.circ(92, 31, 11, YELLOW)
        pyxel.circ(88, 27, 4, CREAM)
        for cx0, cy0, sc, sp in self.clouds:
            cx = (cx0 + t * sp * 2.2) % (WIDTH + 70.0) - 35.0
            _cloud(cx, cy0 * 0.55 + 16.0, sc * 0.62, WHITE)
        # lawn and garden
        pyxel.rect(0, 148, WIDTH, 32, MINT)
        pyxel.rect(0, 148, WIDTH, 2, TEAL)
        for gx, gy, col in self.tufts:
            x, y = int(gx), int(gy)
            pyxel.line(x, y, x - 2, y - 4, col)
            pyxel.line(x, y, x, y - 5, col)
            pyxel.line(x, y, x + 2, y - 4, col)
        for fx, fy, col in self.daisies:
            x, y = int(fx), int(fy)
            pyxel.line(x, y, x, y + 3, TEAL)
            pyxel.circ(x, y, 2, col)
            pyxel.pset(x, y, YELLOW)

    def _draw_house(self, t):
        # chimney and its puffs of smoke
        pyxel.rect(46, 44, 14, 28, MAROON)
        pyxel.rect(46, 44, 5, 28, BROWN)
        pyxel.rect(43, 41, 20, 5, CREAM)
        pyxel.rect(43, 45, 20, 1, MAROON)
        for k in range(3):
            sy = 38.0 - ((t * 9.0 + k * 9.0) % 24.0)
            sx = 52.0 + k * 3.0 + math.sin(t * 2.0 + k) * 2.0
            if sy > 6.0:
                pyxel.circ(int(round(sx)), int(round(sy)), 3 if k == 0 else 2,
                           WHITE if k == 0 else LGRAY)
        # wall
        pyxel.rect(28, 78, 184, 96, MAROON)
        pyxel.rect(31, 81, 178, 90, CREAM)
        # red tiled roof
        pyxel.tri(120, 34, 6, 82, 234, 82, MAROON)
        pyxel.tri(120, 40, 16, 80, 224, 80, CRIMSON)
        for k in range(1, 4):
            yy = 40 + k * 10
            half = (yy - 40) * 104.0 / 40.0
            pyxel.line(int(120 - half), yy, int(120 + half), yy, MAROON)
        pyxel.line(118, 40, 122, 40, CREAM)

    def _draw_window(self, i, t):
        col, row = i % 3, i // 3
        wx = int(self.WIN_XS[col])
        wy = int(self.WIN_YS[row])
        shutter = self.SHUTTERS[i]
        # opening into the dim, cosy room
        pyxel.rect(wx - 15, wy - 14, 30, 28, BLUE)
        pyxel.rect(wx - 15, wy - 14, 30, 3, NAVY)
        if self.phase == "shuffle":
            # closed shutters while everybody swaps windows
            pyxel.rect(wx - 15, wy - 14, 15, 28, shutter)
            pyxel.rect(wx, wy - 14, 15, 28, shutter)
            pyxel.line(wx, wy - 14, wx, wy + 13, NAVY)
            pyxel.line(wx + 1, wy - 14, wx + 1, wy + 13, MAROON)
            for k in range(1, 5):
                yy = wy - 14 + k * 5 + 1
                pyxel.line(wx - 13, yy, wx - 2, yy, NAVY)
                pyxel.line(wx + 2, yy, wx + 13, yy, NAVY)
        else:
            f = self._friend_at_slot(i)
            if f is not None:
                c = f["c"]
                c.x = float(wx)
                c.y = float(wy + 1)
                c.draw(BLUE)
        # white window frame
        pyxel.rect(wx - 19, wy - 18, 38, 4, CREAM)
        pyxel.rect(wx - 19, wy + 14, 38, 4, CREAM)
        pyxel.rect(wx - 19, wy - 14, 4, 28, CREAM)
        pyxel.rect(wx + 15, wy - 14, 4, 28, CREAM)
        pyxel.rectb(wx - 19, wy - 18, 38, 36, MAROON)
        pyxel.rectb(wx - 15, wy - 14, 30, 28, MAROON)
        # sill
        pyxel.rect(wx - 22, wy + 18, 44, 5, CREAM)
        pyxel.rect(wx - 22, wy + 22, 44, 1, MAROON)
        # open shutters on both sides
        for sx in (wx - 27, wx + 19):
            pyxel.rect(sx, wy - 18, 8, 36, shutter)
            pyxel.rectb(sx, wy - 18, 8, 36, MAROON)
            for k in range(1, 4):
                pyxel.line(sx + 1, wy - 18 + k * 9, sx + 6, wy - 18 + k * 9, NAVY)

    def _draw_target(self, t):
        tx, ty = int(self.TARGET_C[0]), int(self.TARGET_C[1])
        # little speech-bubble tail pointing down at the house
        pyxel.tri(tx - 8, ty + 16, tx - 2, ty + 31, tx + 7, ty + 17, MAROON)
        pyxel.tri(tx - 5, ty + 16, tx - 1, ty + 26, tx + 3, ty + 17, WHITE)
        pyxel.circ(tx + 2, ty + 3, 21, NAVY)
        pyxel.circ(tx, ty, 21, MAROON)
        pyxel.circ(tx, ty, 19, WHITE)
        if self.phase == "shuffle":
            self.app.big_text("?", tx, ty - 1, CRIMSON, scale=2)
        else:
            f = self._target_friend()
            if f is not None:
                c = f["c"]
                keep = (c.x, c.y, c.tx, c.ty, c.r)
                c.x = float(tx)
                c.y = float(ty + 1)
                if self.phase == "play":
                    c.y += math.sin(t * 4.0) * 1.5
                c.tx, c.ty = c.x, c.y
                c.r = 11.5
                c.draw(WHITE)
                c.x, c.y, c.tx, c.ty, c.r = keep
        if self.phase == "play":
            rr = 23 + (1 if (self.frame // 7) % 2 == 0 else 0)
            pyxel.circb(tx, ty, rr, YELLOW)
        elif self.phase in ("found", "party"):
            rr = 23 + (2 if self.target_t > 0.0 else 0)
            pyxel.circb(tx, ty, rr, YELLOW)

    def draw(self):
        t = self.app.time
        self._draw_bg(t)
        self._draw_house(t)
        for i in range(6):
            self._draw_window(i, t)
        self._draw_target(t)
        if self.phase == "play" and (self.idle_t > self.HINT_DELAY or self.wrong_i >= 3):
            f = self._target_friend()
            if f is not None:
                wx, wy = self._slot_xy(f["slot"])
                rr = 1 if (self.frame // 7) % 2 == 0 else 0
                pyxel.rectb(int(wx) - 30 - rr, int(wy) - 21 - rr, 60 + rr * 2, 42 + rr * 2, YELLOW)
                pyxel.rectb(int(wx) - 31 - rr, int(wy) - 22 - rr, 62 + rr * 2, 44 + rr * 2, WHITE)
                self.draw_hand_hint(wx + 24.0, wy + 10.0, t)
        draw_star_row(120.0, 14.0, self.STARS_NEEDED, self.stars, empty_col=NAVY, gap=12)
        self._draw_particles()


# ---------------------------------------------------------------------------
# Activity 20: FIREWORKS - tap the night sky and watch it bloom
# ---------------------------------------------------------------------------


class FireworksActivity(Activity):
    PALETTES = (
        (CRIMSON, PINK, YELLOW, WHITE),
        (SLATE, LGRAY, WHITE, MINT),
        (YELLOW, BROWN, CREAM, WHITE),
        (MINT, SLATE, YELLOW, WHITE),
        (PURPLE, PINK, SLATE, WHITE),
        (PINK, YELLOW, WHITE, CRIMSON),
    )
    STARS_NEEDED = 5
    PARTY_LEN = 2.2
    HINT_DELAY = 2.2
    ROCKET_TIME = 0.28
    HOLD_GAP = 0.30


    def setup(self):
        self.rockets = []
        self.flashes = []
        self.stars = 0
        self.note_i = 0
        self.color_i = 0
        self.party_t = 0.0
        self.auto_t = 0.0
        self.idle_t = 0.0
        self.drop_cd = 0.0
        self.twinkles = []
        for _ in range(38):
            self.twinkles.append((self.rng.uniform(4.0, WIDTH - 4.0),
                                  self.rng.uniform(6.0, 128.0),
                                  self.rng.choice((WHITE, YELLOW, SLATE, LGRAY, PINK)),
                                  self.rng.uniform(0.0, math.tau)))
        self.houses = []
        bx = 0.0
        while bx < WIDTH - 10.0:
            w = self.rng.uniform(16.0, 26.0)
            h = self.rng.uniform(10.0, 22.0)
            self.houses.append((int(bx), int(w), int(h),
                                self.rng.choice((PURPLE, MAROON, PURPLE)),
                                self.rng.randrange(3)))
            bx += w + self.rng.uniform(1.0, 5.0)

    def enter(self):
        self.idle_t = 0.0
        self.drop_cd = 0.0

    def _launch(self, x, y):
        x1 = clamp(float(x), 16.0, WIDTH - 16.0)
        y1 = clamp(float(y), 30.0, 126.0)
        x0 = clamp(x1 + self.rng.uniform(-14.0, 14.0), 8.0, WIDTH - 8.0)
        pal = self.PALETTES[self.color_i % len(self.PALETTES)]
        self.color_i += 1
        self.rockets.append({"x0": x0, "y0": 156.0, "x1": x1, "y1": y1,
                             "t": 0.0, "pal": pal,
                             "score": self.party_t <= 0.0})

    def _burst(self, x, y, pal, score=True):
        self.flashes.append({"x": x, "y": y, "age": 0.0, "col": pal[0]})
        self._ring(x, y, 6.0, 60.0, pal[0], 0.4)
        self._ring(x, y, 4.0, 46.0, WHITE, 0.3)
        for i in range(24):
            ang = i * math.tau / 24.0 + self.rng.uniform(-0.12, 0.12)
            sp = self.rng.uniform(28.0, 82.0)
            self._emit("star", x, y, vx=math.cos(ang) * sp, vy=math.sin(ang) * sp + 6.0,
                       life=self.rng.uniform(0.55, 0.95), color=self.rng.choice(pal),
                       size=self.rng.choice((1, 2, 2, 3)))
        for _ in range(5):
            self._emit("star", x, y, vx=self.rng.uniform(-20.0, 20.0),
                       vy=self.rng.uniform(-20.0, 10.0), life=0.9, color=WHITE, size=2)
        self.play(3, SND_BOOM)
        self.play(2, SND_NOTE_BASE + (self.note_i % 8))
        self.note_i += 1
        if score and self.party_t <= 0.0:
            self.stars += 1
            self._hearts(x, y - 10.0, n=1)
            if self.stars >= self.STARS_NEEDED:
                self._start_party()

    def _start_party(self):
        self.party_t = self.PARTY_LEN
        self.stars = self.STARS_NEEDED
        self.auto_t = 0.0
        self._confetti(32)
        self._ring(120.0, 70.0, 12.0, 122.0, YELLOW, 0.5)
        self.queue(0.08, 3, SND_FANFARE)
        for _ in range(3):
            self._launch(self.rng.uniform(45.0, 195.0), self.rng.uniform(42.0, 100.0))

    def update(self, dt, inp):
        active = bool(inp.pressed or inp.held or inp.any_pressed)
        if inp.pressed:
            self._launch(inp.px, inp.py)
            self.drop_cd = self.HOLD_GAP
            self._ring(inp.px, inp.py, 2.0, 10.0, WHITE, 0.2)
        elif inp.held:
            self.drop_cd -= dt
            if self.drop_cd <= 0.0:
                self.drop_cd = self.HOLD_GAP
                self._launch(inp.px, inp.py)
        else:
            self.drop_cd = 0.0
        if inp.any_pressed:
            self._launch(self.rng.uniform(45.0, 195.0), self.rng.uniform(42.0, 104.0))

        if self.party_t > 0.0:
            self.party_t = max(0.0, self.party_t - dt)
            self.auto_t -= dt
            if self.party_t > 0.25 and self.auto_t <= 0.0:
                self.auto_t = 0.24
                self._launch(self.rng.uniform(42.0, 198.0), self.rng.uniform(40.0, 104.0))
            if self.party_t == 0.0:
                self.stars = 0
                self.note_i = 0
                self.play(3, SND_POP)

        alive = []
        bursts = []
        for r in self.rockets:
            r["t"] += dt
            if r["t"] >= self.ROCKET_TIME:
                bursts.append((r["x1"], r["y1"], r["pal"], r.get("score", True)))
            else:
                alive.append(r)
        self.rockets = alive
        for bx, by, pal, score in bursts:
            self._burst(bx, by, pal, score=score)

        fl_alive = []
        for fl in self.flashes:
            fl["age"] += dt
            if fl["age"] < 0.15:
                fl_alive.append(fl)
        self.flashes = fl_alive

        if active:
            self.idle_t = 0.0
        else:
            self.idle_t += dt
        self._update_particles(dt)

    # ---- drawing ---------------------------------------------------------
    def _draw_bg(self, t):
        pyxel.rect(0, 0, WIDTH, HEIGHT, NAVY)
        for sx, sy, col, ph in self.twinkles:
            if math.sin(t * 2.1 + ph) > 0.1:
                sparkle(sx, sy, col, 1)
            else:
                pyxel.pset(int(sx), int(sy), col)
        # crescent moon
        pyxel.circ(208, 28, 11, YELLOW)
        pyxel.circ(203, 24, 9, NAVY)
        # purple hills behind the town
        pyxel.elli(-50, 118, 190, 46, PURPLE)
        pyxel.elli(110, 122, 190, 44, PURPLE)
        # little houses with warm windows
        for bx, bw, bh, col, pat in self.houses:
            base = 154
            pyxel.rect(bx, base - bh, bw, bh, col)
            pyxel.tri(bx - 2, base - bh, bx + bw + 2, base - bh,
                      bx + bw // 2, base - bh - 5, MAROON)
            for wy in range(base - bh + 4, base - 4, 6):
                for wx in (bx + 3, bx + bw - 5):
                    if (wx + wy + pat) % 3 != 0:
                        pyxel.rect(wx, wy, 2, 3,
                                   YELLOW if (wx + wy + pat) % 2 == 0 else CREAM)
        # dark green foreground
        pyxel.rect(0, 154, WIDTH, 26, TEAL)
        for x in range(8, WIDTH, 26):
            pyxel.line(x, 162, x, 157, NAVY)
            pyxel.line(x, 162, x + 2, 158, NAVY)
            pyxel.line(x, 162, x - 2, 158, NAVY)

    def draw(self):
        t = self.app.time
        self._draw_bg(t)
        # rockets
        for r in self.rockets:
            p = clamp(r["t"] / self.ROCKET_TIME, 0.0, 1.0)
            e = p ** 0.85
            x = r["x0"] + (r["x1"] - r["x0"]) * e
            y = r["y0"] + (r["y1"] - r["y0"]) * e
            for k in range(4):
                q = clamp(e - k * 0.07, 0.0, 1.0)
                tx_ = r["x0"] + (r["x1"] - r["x0"]) * q
                ty_ = r["y0"] + (r["y1"] - r["y0"]) * q
                pyxel.pset(int(tx_), int(ty_), (WHITE, YELLOW, r["pal"][0], r["pal"][2])[k])
            pyxel.circ(int(x), int(y), 2, r["pal"][1])
            pyxel.pset(int(x), int(y), WHITE)
        # bright flashes
        for fl in self.flashes:
            k = 1.0 - fl["age"] / 0.15
            rr = int(round(16.0 * k)) + 2
            pyxel.circ(int(fl["x"]), int(fl["y"]), rr, fl["col"])
            pyxel.circ(int(fl["x"]), int(fl["y"]), max(1, rr - 2), WHITE)
        self._draw_particles()
        if self.idle_t > self.HINT_DELAY and self.party_t <= 0.0 and not self.rockets:
            self.draw_hand_hint(120.0, 88.0, t)
        draw_star_row(120.0, 14.0, self.STARS_NEEDED, self.stars, empty_col=PURPLE, gap=12)


# ---------------------------------------------------------------------------
# Activity 21: SWING - push Puni higher and higher on the swing
# ---------------------------------------------------------------------------


class SwingActivity(Activity):
    PIVOT = (120.0, 40.0)
    LENGTH = 96.0
    GRAV = 360.0
    KICK = 0.78
    MAX_OMEGA = 2.0
    MAX_ANGLE = 1.05
    DAMP = 0.22
    STARS_NEEDED = 5
    PARTY_LEN = 2.1
    HINT_DELAY = 2.0


    def setup(self):
        self.clouds = DEFAULT_CLOUDS
        self.theta = 0.0
        self.omega = 0.0
        self.stars = 0
        self.note_i = 0
        self.party_t = 0.0
        self.idle_t = 0.0
        self.cheered = False
        self.puni = Creature(self, "puni", 120.0, 126.0, 13, 0.4)
        self.kero = Creature(self, "kero", 24.0, 154.0, 10, 1.1)
        self.piyo = Creature(self, "piyo", 216.0, 154.0, 10, 2.2)
        self.creatures = [self.puni, self.kero, self.piyo]
        for c in self.creatures:
            c.move_t = 1e9
            c.note_t = 1e9
        self.tufts = []
        for _ in range(14):
            self.tufts.append((self.rng.uniform(6.0, WIDTH - 6.0),
                               self.rng.uniform(126.0, 176.0),
                               self.rng.choice((TEAL, MINT, TEAL))))
        self.daisies = []
        for _ in range(9):
            self.daisies.append((self.rng.uniform(8.0, WIDTH - 8.0),
                                 self.rng.uniform(124.0, 172.0),
                                 self.rng.choice((WHITE, YELLOW, PINK))))

    def enter(self):
        self.idle_t = 0.0

    def _seat_points(self):
        st, ct = math.sin(self.theta), math.cos(self.theta)
        px, py = self.PIVOT
        sx = px + st * self.LENGTH
        sy = py + ct * self.LENGTH
        ex, ey = ct * 15.0, -st * 15.0
        return (sx, sy), (sx - ex, sy - ey), (sx + ex, sy + ey)

    def _push(self):
        if abs(self.omega) > 0.2:
            d = 1.0 if self.omega > 0.0 else -1.0
        elif abs(self.theta) > 0.12:
            d = 1.0 if self.theta > 0.0 else -1.0
        else:
            d = 1.0
        self.omega = clamp(self.omega + d * self.KICK, -self.MAX_OMEGA, self.MAX_OMEGA)
        c = self.puni
        c.happy = max(c.happy, 0.9)
        c.sq = min(1.25, c.sq + 0.45)
        c.sq_v = 0.0
        if c.z <= 0.3:
            c.vz = 46.0
        self.play(3, SND_SWOOSH)
        self.play(2, SND_NOTE_BASE + (self.note_i % 8))
        self.note_i += 1
        self._ring(c.x, c.y, 6.0, 38.0, WHITE, 0.28)
        self._burst_all(c.x, c.y - 6.0, n=5, speed=44.0,
                        colors=(YELLOW, WHITE, PINK, MINT))
        if self.party_t <= 0.0:
            self.stars += 1
            if self.stars >= self.STARS_NEEDED:
                self._start_party()

    def _start_party(self):
        self.party_t = self.PARTY_LEN
        self.stars = self.STARS_NEEDED
        self.omega = clamp(self.omega + 0.5 * (1.0 if self.omega >= 0.0 else -1.0),
                           -self.MAX_OMEGA, self.MAX_OMEGA)
        self._confetti(36)
        self._hearts(self.puni.x, self.puni.y - 26.0, n=3)
        self._ring(120.0, 96.0, 12.0, 110.0, YELLOW, 0.5)
        for c in (self.kero, self.piyo):
            c.happy = 1.8
            if c.z <= 0.3:
                c.vz = 80.0
        self.queue(0.05, 3, SND_FANFARE)

    def update(self, dt, inp):
        active = bool(inp.pressed or inp.any_pressed)
        if active:
            self.idle_t = 0.0
            self._push()
        elif inp.held:
            self.idle_t = 0.0
        else:
            self.idle_t += dt
        # swing pendulum (two small sub-steps keep it stable at 30fps)
        for _ in range(2):
            h = dt * 0.5
            self.omega += (-(self.GRAV / self.LENGTH) * math.sin(self.theta)
                           - self.DAMP * self.omega) * h
            self.theta += self.omega * h
            if abs(self.theta) > self.MAX_ANGLE:
                self.theta = self.MAX_ANGLE if self.theta > 0.0 else -self.MAX_ANGLE
                if self.theta * self.omega > 0.0:
                    self.omega = -self.omega * 0.15
        if self.party_t > 0.0:
            self.party_t = max(0.0, self.party_t - dt)
            if self.party_t == 0.0:
                self.stars = 0
                self.note_i = 0
                self.play(3, SND_POP)
        # spectators cheer whenever the swing reaches a high point
        if abs(self.theta) > 0.72 and not self.cheered:
            self.cheered = True
            for c in (self.kero, self.piyo):
                c.happy = max(c.happy, 0.9)
                c.sq = min(1.2, c.sq + 0.4)
                c.sq_v = 0.0
                if c.z <= 0.3:
                    c.vz = 62.0
            self.play(3, SND_SPARKLE)
            self._hearts(self.puni.x, self.puni.y - 22.0, n=1)
        elif abs(self.theta) < 0.3 and self.cheered:
            self.cheered = False
        for c in self.creatures:
            c.update(dt)
        self._place_all()
        self._update_particles(dt)

    def _place_all(self):
        (sx, sy), le, re = self._seat_points()
        st, ct = math.sin(self.theta), math.cos(self.theta)
        self.puni.x = sx - st * 10.0
        self.puni.y = sy - ct * 10.0
        self.puni.tx, self.puni.ty = self.puni.x, self.puni.y
        for c in (self.kero, self.piyo):
            c.x = c.ax
            c.y = c.ay
            c.tx, c.ty = c.ax, c.ay

    def draw(self):
        t = self.app.time
        pyxel.rect(0, 0, WIDTH, HEIGHT, SLATE)
        pyxel.circ(210, 28, 14, YELLOW)
        pyxel.circ(205, 23, 4, CREAM)
        for cx0, cy0, sc, sp in self.clouds:
            cx = (cx0 + t * sp * 2.2) % (WIDTH + 70.0) - 35.0
            _cloud(cx, cy0 * 0.75 + 6.0, sc * 0.8, WHITE)
        pyxel.elli(-40, 96, 180, 46, TEAL)
        pyxel.elli(110, 98, 180, 44, TEAL)
        pyxel.elli(-20, 102, 150, 34, MINT)
        pyxel.elli(130, 104, 140, 30, MINT)
        pyxel.rect(0, 118, WIDTH, 62, MINT)
        pyxel.rect(0, 118, WIDTH, 2, TEAL)
        for gx, gy, col in self.tufts:
            x, y = int(gx), int(gy)
            pyxel.line(x, y, x - 2, y - 4, col)
            pyxel.line(x, y, x, y - 5, col)
            pyxel.line(x, y, x + 2, y - 4, col)
        for fx, fy, col in self.daisies:
            x, y = int(fx), int(fy)
            pyxel.line(x, y, x, y + 3, TEAL)
            pyxel.circ(x, y, 2, col)
            pyxel.pset(x, y, YELLOW)
        self.kero.draw(TEAL)
        self.piyo.draw(TEAL)
        # A-frame swing set
        for fx_ in (66, 174):
            for ex in (fx_ - 22, fx_ + 22):
                pyxel.line(fx_, 40, ex, 158, MAROON)
                pyxel.line(fx_ + 1, 40, ex + 1, 158, BROWN)
        pyxel.line(54, 100, 78, 100, MAROON)
        pyxel.line(162, 100, 186, 100, MAROON)
        pyxel.rect(56, 37, 128, 5, MAROON)
        pyxel.rect(56, 37, 128, 2, BROWN)
        # ropes, plank seat and Puni
        (sx, sy), le, re = self._seat_points()
        pyxel.line(105, 42, int(round(le[0])), int(round(le[1])), CREAM)
        pyxel.line(135, 42, int(round(re[0])), int(round(re[1])), CREAM)
        for off in (-2, -1, 0, 1, 2):
            pyxel.line(int(round(le[0])), int(round(le[1])) + off,
                       int(round(re[0])), int(round(re[1])) + off, MAROON)
        pyxel.line(int(round(le[0])) + 1, int(round(le[1])) - 2,
                   int(round(re[0])) - 1, int(round(re[1])) - 2, BROWN)
        # soft shadow on the grass beneath the swing
        shx = int(round(self.puni.x))
        pyxel.elli(shx - 12, 156, 24, 5, TEAL)
        self.puni.draw(TEAL, shadow=False)
        self._draw_particles()
        if (self.idle_t > self.HINT_DELAY and abs(self.omega) < 0.35
                and abs(self.theta) < 0.25 and self.party_t <= 0.0):
            self.draw_hand_hint(self.puni.x + 26.0, self.puni.y - 8.0, t)
        draw_star_row(120.0, 14.0, self.STARS_NEEDED, self.stars, empty_col=NAVY, gap=12)


# ---------------------------------------------------------------------------
# Activity 22: TRAIN - wave the waiting friends aboard, then "toot toot!"
# ---------------------------------------------------------------------------


class TrainActivity(Activity):
    STARS_NEEDED = 3
    HINT_DELAY = 2.2
    FLY_TIME = 0.42
    LEAVE_TIME = 1.05
    WAIT_XS = (176.0, 197.0, 218.0)
    WAIT_Y = 124.0
    CAR_XS = (74.0, 107.0, 140.0)
    CAR_COLS = ((PINK, CRIMSON), (YELLOW, BROWN), (MINT, TEAL))
    ENGINE_X = 16.0


    def setup(self):
        self.clouds = DEFAULT_CLOUDS
        self.puni = Creature(self, "puni", 28.0, 132.0, 10, 0.4)
        self.puni.move_t = 1e9
        self.puni.note_t = 1e9
        self.tufts = []
        for _ in range(12):
            x = self.rng.uniform(6.0, 150.0)
            self.tufts.append((x, self.rng.uniform(126.0, 144.0),
                               self.rng.choice((TEAL, MINT, TEAL))))
        self.daisies = []
        for _ in range(8):
            self.daisies.append((self.rng.uniform(8.0, 150.0),
                                 self.rng.uniform(124.0, 144.0),
                                 self.rng.choice((WHITE, YELLOW, PINK))))
        self.friends = []
        self.creatures = []
        self._new_round()
        self.state = "board"
        self.leave_t = 0.0
        self.puff_t = 0.0

    def _new_round(self):
        self.train_x = 0.0
        self.seats = [None, None, None]
        self.stars = 0
        self.note_i = 0
        self.idle_t = 0.0
        self.friends = []
        kinds = self.rng.sample(SPECIES, 3)
        for i, kind in enumerate(kinds):
            c = Creature(self, kind, self.WAIT_XS[i], self.WAIT_Y, 10, i * 1.4 + 0.3)
            c.move_t = 1e9
            c.note_t = 1e9
            c.blink_t = self.rng.uniform(1.2, 3.0)
            self.friends.append({"kind": kind, "c": c, "state": "wait",
                                 "wi": i, "car": None, "t": 0.0, "x0": 0.0, "y0": 0.0})
        self.creatures = [self.puni] + [f["c"] for f in self.friends]

    def enter(self):
        self.idle_t = 0.0

    def _waiting(self):
        return sorted([f for f in self.friends if f["state"] == "wait"],
                      key=lambda f: f["wi"])

    def _waiting_at(self, px, py):
        best = None
        best_d = 1e9
        for f in self.friends:
            if f["state"] != "wait":
                continue
            wx, wy = self.WAIT_XS[f["wi"]], self.WAIT_Y
            d = (px - wx) ** 2 + (py - wy) ** 2
            if d <= 20.0 ** 2 and d < best_d:
                best_d = d
                best = f
        return best

    def _board(self, f):
        if f is None or f["state"] != "wait" or self.state != "board":
            return
        used = {x["car"] for x in self.friends if x["state"] == "fly"}
        used |= {i for i, s in enumerate(self.seats) if s is not None}
        car = None
        for i in range(3):
            if i not in used:
                car = i
                break
        if car is None:
            return
        f["state"] = "fly"
        f["car"] = car
        f["t"] = 0.0
        f["x0"] = self.WAIT_XS[f["wi"]]
        f["y0"] = self.WAIT_Y
        c = f["c"]
        c.happy = 0.8
        c.sq = min(1.2, c.sq + 0.4)
        c.sq_v = 0.0
        self.idle_t = 0.0
        self.play(2, SND_NOTE_BASE + (self.note_i % 8))
        self.note_i += 1
        self.play(3, SND_POP)
        self.emit_note(f["x0"] + 4.0, f["y0"] - 14.0, ACCENTS[f["kind"]])

    def _depart(self):
        self.state = "leave"
        self.leave_t = self.LEAVE_TIME
        self.puff_t = 0.0
        self.idle_t = 0.0
        self._confetti(36)
        ex = self.ENGINE_X + self.train_x + 12.0
        self._hearts(ex, 112.0, n=3)
        self._ring(ex, 130.0, 10.0, 70.0, YELLOW, 0.45)
        self.play(3, SND_WHISTLE)
        self.queue(0.48, 3, SND_FANFARE)

    def _smoke(self):
        x = self.ENGINE_X + self.train_x + 38.0
        self._emit("bubble", x + self.rng.uniform(-2.0, 2.0), 124.0 - self.rng.uniform(0.0, 4.0),
                   vy=self.rng.uniform(-34.0, -20.0), life=self.rng.uniform(0.4, 0.6),
                   color=self.rng.choice((WHITE, LGRAY)),
                   size=self.rng.choice((3, 4, 5)),
                   phase=self.rng.uniform(0.0, math.tau), sway=self.rng.uniform(4.0, 9.0))

    def update(self, dt, inp):
        active = bool(inp.pressed or inp.any_pressed)
        if active:
            self.idle_t = 0.0
        else:
            self.idle_t += dt
        if self.state == "leave":
            self.leave_t -= dt
            self.train_x += 150.0 * dt
            self.puff_t -= dt
            if self.puff_t <= 0.0:
                self.puff_t = 0.07
                self._smoke()
            if inp.pressed:
                self._ring(inp.px, inp.py, 4.0, 18.0, WHITE, 0.25)
                self._burst_stars(inp.px, inp.py, n=3, speed=30.0)
            if self.leave_t <= 0.0:
                self.state = "board"
                self._new_round()
                self.play(3, SND_SPARKLE)
                self._ring(176.0, 124.0, 8.0, 60.0, WHITE, 0.3)
        else:
            self.puff_t -= dt
            if self.puff_t <= 0.0:
                self.puff_t = 0.6
                self._smoke()
            if inp.pressed:
                f = self._waiting_at(inp.px, inp.py)
                if f is None:
                    waiting = self._waiting()
                    f = waiting[0] if waiting else None
                if f is not None:
                    self._board(f)
                else:
                    self._ring(inp.px, inp.py, 2.0, 12.0, WHITE, 0.25)
                    self._burst_stars(inp.px, inp.py, n=2, speed=26.0)
            elif inp.any_pressed:
                waiting = self._waiting()
                if waiting:
                    self._board(waiting[0])
                else:
                    self._burst_all(120.0, 100.0, n=6, speed=44.0)
                    self.play(3, SND_SPARKLE)

        p = self.puni
        p.update(dt)
        p.x = self.ENGINE_X + self.train_x + 12.0
        p.y = 132.0
        p.tx, p.ty = p.x, p.y
        for f in self.friends:
            c = f["c"]
            if f["state"] == "wait":
                c.x = self.WAIT_XS[f["wi"]]
                c.y = self.WAIT_Y
                c.tx, c.ty = c.x, c.y
                c.update(dt)
            elif f["state"] == "fly":
                c.update(dt)
                f["t"] += dt
                pr = min(1.0, f["t"] / self.FLY_TIME)
                tx_ = self.CAR_XS[f["car"]] + self.train_x
                x = f["x0"] + (tx_ - f["x0"]) * pr
                y = f["y0"] + (134.0 - f["y0"]) * pr - math.sin(pr * math.pi) * 30.0
                c.x, c.y = x, y
                c.tx, c.ty = x, y
                if pr >= 1.0:
                    f["state"] = "seat"
                    self.seats[f["car"]] = f
                    self.stars += 1
                    c.happy = 1.0
                    c.sq = min(1.2, c.sq + 0.5)
                    c.sq_v = 0.0
                    wx = self.CAR_XS[f["car"]] + self.train_x
                    self._ring(wx, 132.0, 6.0, 30.0, WHITE, 0.28)
                    self._hearts(wx, 118.0, n=1)
                    self._burst_all(wx, 130.0, n=6, speed=44.0,
                                    colors=(YELLOW, WHITE, PINK, MINT, ACCENTS[f["kind"]]))
                    self.play(3, SND_SPARKLE)
                    self.queue(0.03, 3, VOICE[f["kind"]])
                    if self.stars >= self.STARS_NEEDED and self.state == "board":
                        self._depart()
            else:
                c.x = self.CAR_XS[f["car"]] + self.train_x
                c.y = 134.0
                c.tx, c.ty = c.x, c.y
                c.update(dt)
        self._update_particles(dt)

    # ---- drawing ---------------------------------------------------------
    def _draw_bg(self, t):
        pyxel.rect(0, 0, WIDTH, HEIGHT, SLATE)
        pyxel.circ(208, 28, 12, YELLOW)
        pyxel.circ(203, 24, 4, CREAM)
        for cx0, cy0, sc, sp in self.clouds:
            cx = (cx0 + t * sp * 2.2) % (WIDTH + 70.0) - 35.0
            _cloud(cx, cy0 * 0.55 + 14.0, sc * 0.7, WHITE)
        pyxel.elli(-40, 96, 180, 46, TEAL)
        pyxel.elli(110, 98, 180, 44, TEAL)
        pyxel.elli(-20, 102, 150, 34, MINT)
        pyxel.elli(130, 104, 140, 30, MINT)
        pyxel.rect(0, 116, WIDTH, 40, MINT)
        pyxel.rect(0, 116, WIDTH, 2, TEAL)
        for gx, gy, col in self.tufts:
            x, y = int(gx), int(gy)
            pyxel.line(x, y, x - 2, y - 4, col)
            pyxel.line(x, y, x, y - 5, col)
            pyxel.line(x, y, x + 2, y - 4, col)
        for fx, fy, col in self.daisies:
            x, y = int(fx), int(fy)
            pyxel.line(x, y, x, y + 3, TEAL)
            pyxel.circ(x, y, 2, col)
            pyxel.pset(x, y, YELLOW)
        # gravel track bed, sleepers and rails
        pyxel.rect(0, 152, WIDTH, 28, BLUE)
        for sx in range(4, WIDTH, 14):
            pyxel.rect(sx, 162, 8, 3, MAROON)
        pyxel.rect(0, 166, WIDTH, 2, LGRAY)
        pyxel.rect(0, 166, WIDTH, 1, WHITE)

    def _draw_platform(self, t):
        # station platform with a striped awning
        pyxel.rect(156, 134, 84, 18, CREAM)
        pyxel.rect(156, 134, 84, 2, WHITE)
        pyxel.rect(156, 150, 84, 2, MAROON)
        pyxel.rect(156, 134, 2, 18, MAROON)
        for px_ in (160, 232):
            pyxel.rect(px_, 110, 4, 24, MAROON)
            pyxel.rect(px_, 110, 1, 24, BROWN)
        for k in range(7):
            x = 154 + k * 12
            pyxel.rect(x, 104, 12, 7, CRIMSON if k % 2 == 0 else WHITE)
        pyxel.rect(152, 101, 88, 3, MAROON)
        pyxel.rect(152, 111, 88, 2, MAROON)

    def _wheel(self, x, y):
        pyxel.circ(x, y, 6, NAVY)
        pyxel.circ(x, y, 4, LGRAY)
        pyxel.circ(x, y, 2, NAVY)
        pyxel.pset(x - 1, y - 1, WHITE)

    def _draw_train(self, t):
        ox = self.train_x
        ex0 = int(round(self.ENGINE_X + ox))
        # coupling bars
        pyxel.rect(ex0 + 42, 151, 4, 3, MAROON)
        pyxel.rect(int(round(self.CAR_XS[0] + ox)) + 14, 151, 5, 3, MAROON)
        pyxel.rect(int(round(self.CAR_XS[1] + ox)) + 14, 151, 5, 3, MAROON)
        # ---- carriages (friends peek over the rim) ----
        for k in range(3):
            cx = int(round(self.CAR_XS[k] + ox))
            fill, edge = self.CAR_COLS[k]
            pyxel.rect(cx - 12, 139, 24, 6, NAVY)
            f = self.seats[k]
            if f is not None:
                c = f["c"]
                c.x = float(cx)
                c.y = 134.0
                c.draw(NAVY)
            pyxel.rect(cx - 15, 141, 30, 18, NAVY)
            pyxel.rect(cx - 13, 143, 26, 14, fill)
            pyxel.rect(cx - 13, 143, 26, 3, edge)
            pyxel.rect(cx - 10, 150, 20, 2, edge)
            pyxel.pset(cx - 10, 147, WHITE)
            for wx in (cx - 8, cx + 8):
                self._wheel(wx, 160)
        # ---- engine ----
        # dark cab interior, Puni, then the engine body in front
        pyxel.rect(ex0 + 2, 122, 20, 24, NAVY)
        p = self.puni
        p.x = float(ex0 + 12)
        p.y = 132.0
        p.draw(NAVY)
        pyxel.rect(ex0 - 1, 138, 45, 21, NAVY)
        pyxel.rect(ex0 + 1, 140, 41, 17, CRIMSON)
        pyxel.rect(ex0 + 1, 140, 41, 3, PINK)
        pyxel.rect(ex0 + 20, 149, 18, 3, MAROON)
        pyxel.rect(ex0 + 34, 128, 8, 12, NAVY)
        pyxel.rect(ex0 + 32, 126, 12, 4, MAROON)
        pyxel.rect(ex0 + 34, 128, 8, 2, LGRAY)
        pyxel.circ(ex0 + 42, 146, 3, NAVY)
        pyxel.circ(ex0 + 42, 146, 2, YELLOW)
        for wx in (ex0 + 10, ex0 + 30):
            self._wheel(wx, 160)

    def draw(self):
        t = self.app.time
        self._draw_bg(t)
        self._draw_platform(t)
        # friends still waiting on the platform
        for f in self._waiting():
            wx = self.WAIT_XS[f["wi"]]
            c = f["c"]
            c.x = wx
            c.y = self.WAIT_Y
            c.draw(CREAM)
        self._draw_train(t)
        # friends flying into a carriage
        for f in self.friends:
            if f["state"] == "fly":
                f["c"].draw(SLATE)
        self._draw_particles()
        if self.state == "board" and self.idle_t > self.HINT_DELAY:
            waiting = self._waiting()
            if waiting:
                wx = self.WAIT_XS[waiting[0]["wi"]]
                self.draw_hand_hint(wx, self.WAIT_Y - 16.0, t)
        draw_star_row(120.0, 14.0, self.STARS_NEEDED, self.stars, empty_col=NAVY, gap=12)


# ---------------------------------------------------------------------------
# Activity 23: PICNIC - toss snacks to three hungry friends on a blanket
# ---------------------------------------------------------------------------


class PicnicActivity(Activity):
    XS = (62.0, 120.0, 178.0)
    SEAT_Y = 114.0
    BITES_PER_FRIEND = 2
    STARS_NEEDED = 6
    PARTY_LEN = 2.2
    FLY_TIME = 0.42
    HINT_DELAY = 2.4
    FOODS = ("onigiri", "apple", "carrot", "bun", "strawberry")

    def setup(self):
        self.clouds = DEFAULT_CLOUDS
        self.pen = ZoomPen(pyxel, 0, 0, 1)
        self.friends = []
        self.creatures = []
        self.flyers = []
        self.tufts = []
        for _ in range(14):
            if self.rng.random() < 0.6:
                x = self.rng.choice((self.rng.uniform(4.0, 14.0), self.rng.uniform(228.0, 236.0)))
                y = self.rng.uniform(122.0, 174.0)
            else:
                x = self.rng.uniform(8.0, 232.0)
                y = self.rng.uniform(176.0, 177.0)
            self.tufts.append((x, y, self.rng.choice((TEAL, MINT, TEAL))))
        self.daisies = []
        for _ in range(8):
            if self.rng.random() < 0.6:
                x = self.rng.choice((self.rng.uniform(4.0, 12.0), self.rng.uniform(228.0, 236.0)))
                y = self.rng.uniform(120.0, 170.0)
            else:
                x = self.rng.uniform(8.0, 232.0)
                y = self.rng.uniform(175.0, 177.0)
            self.daisies.append((x, y, self.rng.choice((WHITE, YELLOW, PINK))))
        self.butterflies = ((PINK, YELLOW, 0.0, 62.0, 68.0), (SLATE, WHITE, 2.4, 50.0, 74.0))
        self.stars = 0
        self.note_i = 0
        self.party_t = 0.0
        self.idle_t = 0.0
        self.food_i = 0
        self._new_round()

    def _new_round(self):
        self.friends = []
        self.creatures = []
        self.flyers = []
        self.stars = 0
        self.note_i = 0
        self.idle_t = 0.0
        self.food_i = 0
        kinds = self.rng.sample(SPECIES, 3)
        for i, (kind, x) in enumerate(zip(kinds, self.XS)):
            c = Creature(self, kind, x, self.SEAT_Y, 15, i * 1.6 + 0.4)
            c.move_t = 1e9
            c.note_t = 1e9
            c.blink_t = self.rng.uniform(1.2, 3.4)
            self.friends.append({"i": i, "kind": kind, "c": c, "x": float(x),
                                 "y": float(self.SEAT_Y), "bites": 0, "munch_t": 0.0,
                                 "full": False})
            self.creatures.append(c)

    def enter(self):
        self.idle_t = 0.0

    def _next_hungry(self):
        for f in self.friends:
            if not f["full"]:
                return f
        return None

    def _friend_at(self, px, py):
        best = None
        best_d = 1e9
        for f in self.friends:
            d = (px - f["x"]) ** 2 + (py - (f["y"] - 2.0)) ** 2
            if d <= 27.0 ** 2 and d < best_d:
                best_d = d
                best = f
        return best

    def _throw(self, f):
        if f is None or self.party_t > 0.0:
            return
        if f["full"]:
            c = f["c"]
            c.happy = max(c.happy, 0.8)
            c.sq = min(1.2, c.sq + 0.35)
            c.sq_v = 0.0
            self._hearts(f["x"], f["y"] - 24.0, n=1)
            self.play(3, VOICE[f["kind"]])
            return
        if len(self.flyers) >= 3:
            self._ring(42.0, 146.0, 3.0, 12.0, WHITE, 0.18)
            return
        self.flyers.append({"friend": f, "t": 0.0,
                            "food": self.FOODS[self.food_i % len(self.FOODS)],
                            "x0": 42.0, "y0": 146.0})
        self.food_i += 1
        self.idle_t = 0.0
        self.play(3, SND_POP)
        self._ring(42.0, 146.0, 3.0, 14.0, WHITE, 0.2)

    def _eat(self, f):
        if self.party_t > 0.0:
            return
        c = f["c"]
        was_full = f["full"]
        f["bites"] += 1
        f["munch_t"] = 0.55
        c.happy = 1.0
        c.sq = min(1.25, c.sq + 0.5)
        c.sq_v = 0.0
        if c.z <= 0.3:
            c.vz = 42.0
        if not was_full:
            self.stars = min(self.STARS_NEEDED, self.stars + 1)
        x, y = f["x"], f["y"] + 2.0
        self._ring(x, y, 5.0, 30.0, WHITE, 0.28)
        self._burst_all(x, y, n=6, speed=44.0, colors=(YELLOW, WHITE, PINK, MINT, CRIMSON))
        self._hearts(x, f["y"] - 22.0, n=1)
        self.play(2, SND_NOTE_BASE + ((self.note_i) % 8))
        self.note_i += 1
        self.play(3, SND_MUNCH)
        if f["bites"] >= self.BITES_PER_FRIEND and not was_full:
            f["full"] = True
            self._hearts(f["x"], f["y"] - 26.0, n=2)
            self.queue(0.08, 3, VOICE[f["kind"]])
            self.queue(0.2, 3, SND_SPARKLE)
            if all(fr["full"] for fr in self.friends) and self.party_t <= 0.0:
                self._start_party()

    def _start_party(self):
        self.party_t = self.PARTY_LEN
        self.stars = self.STARS_NEEDED
        self._confetti(38)
        self._hearts(120.0, 86.0, n=4)
        self._ring(120.0, 112.0, 12.0, 108.0, YELLOW, 0.5)
        self._ring(120.0, 112.0, 8.0, 90.0, WHITE, 0.45)
        for f in self.friends:
            c = f["c"]
            c.happy = 2.2
            if c.z <= 0.3:
                c.vz = 82.0
        self.queue(0.05, 3, SND_CLEAN)
        self.queue(0.32, 3, SND_FANFARE)

    def update(self, dt, inp):
        for f in self.friends:
            c = f["c"]
            if f["munch_t"] > 0.0:
                f["munch_t"] = max(0.0, f["munch_t"] - dt)
            c.update(dt)
            c.x = f["x"]
            c.y = f["y"]
            c.tx, c.ty = f["x"], f["y"]

        if self.party_t > 0.0:
            self.party_t = max(0.0, self.party_t - dt)
            self.idle_t = 0.0
            if inp.pressed:
                self._ring(inp.px, inp.py, 4.0, 24.0, WHITE, 0.28)
                self._burst_all(inp.px, inp.py, n=6, speed=48.0)
                self.play(3, SND_POP)
            elif inp.any_pressed:
                self._burst_all(120.0 + self.rng.uniform(-50.0, 50.0),
                                106.0 + self.rng.uniform(-24.0, 24.0), n=6, speed=48.0)
                self.play(2, SND_NOTE_BASE + (self.note_i % 8))
                self.note_i += 1
            if self.party_t == 0.0:
                self.play(3, SND_POP)
                self._new_round()
            self._update_particles(dt)
            return

        if inp.pressed:
            f = self._friend_at(inp.px, inp.py)
            if f is None:
                f = self._next_hungry()
            if f is not None:
                self._throw(f)
            else:
                self._ring(inp.px, inp.py, 2.0, 12.0, WHITE, 0.25)
        elif inp.any_pressed:
            f = self._next_hungry()
            if f is not None:
                self._throw(f)
            else:
                self._burst_all(120.0, 110.0, n=5, speed=40.0)
                self.play(3, SND_SPARKLE)

        alive = []
        for fl in self.flyers:
            fl["t"] += dt
            pr = fl["t"] / self.FLY_TIME
            if pr >= 1.0:
                self._eat(fl["friend"])
            else:
                alive.append(fl)
        self.flyers = [] if self.party_t > 0.0 else alive

        if inp.pressed or inp.held or inp.any_pressed:
            self.idle_t = 0.0
        else:
            self.idle_t += dt
        self._update_particles(dt)

    # ---- food doodles (shared by plate, basket and the flying snack) ------
    def _draw_food(self, g, kind, cx, cy, r=5.0):
        if kind == "onigiri":
            g.tri(cx, cy - r - 1.0, cx - r - 1.0, cy + r * 0.8, cx + r + 1.0, cy + r * 0.8, NAVY)
            g.tri(cx, cy - r + 0.8, cx - r + 1.2, cy + r * 0.8 - 1.2, cx + r - 1.2, cy + r * 0.8 - 1.2, WHITE)
            g.rect(cx - r * 0.45, cy + r * 0.05, r * 0.9, r * 0.75, NAVY)
        elif kind == "apple":
            g.circ(cx, cy + 1.0, r, CRIMSON)
            g.circ(cx - r * 0.35, cy - r * 0.15, max(1.0, r * 0.22), WHITE)
            g.line(cx, cy - r + 0.5, cx + 1.0, cy - r - 1.5, MAROON)
            g.elli(cx + 1.0, cy - r - 1.5, 3.2, 2.0, MINT)
        elif kind == "carrot":
            g.tri(cx - r * 0.6, cy - r * 0.75, cx + r * 0.6, cy - r * 0.75, cx, cy + r, BROWN)
            g.line(cx - r * 0.2, cy - r * 0.75, cx - r * 0.5, cy - r - 1.5, MINT)
            g.line(cx, cy - r * 0.75, cx, cy - r - 2.0, MINT)
            g.line(cx + r * 0.2, cy - r * 0.75, cx + r * 0.5, cy - r - 1.5, MINT)
            g.pset(cx - 1.0, cy, CREAM)
        elif kind == "bun":
            g.elli(cx - r - 0.8, cy - r * 0.75, (r + 0.8) * 2.0, r * 1.7, MAROON)
            g.elli(cx - r, cy - r * 0.6, r * 2.0, r * 1.35, BROWN)
            g.elli(cx - r * 0.4, cy - r * 0.5, r * 0.9, r * 0.45, CREAM)
        else:  # strawberry
            g.circ(cx, cy - r * 0.1, r * 0.95, CRIMSON)
            g.tri(cx - r * 0.8, cy + 0.2, cx + r * 0.8, cy + 0.2, cx, cy + r, CRIMSON)
            g.rect(cx - r * 0.5, cy - r - 0.5, r, r * 0.5, MINT)
            g.pset(cx - r * 0.3, cy, YELLOW)
            g.pset(cx + r * 0.35, cy + r * 0.2, YELLOW)
            g.pset(cx, cy + r * 0.55, YELLOW)

    def draw(self):
        t = self.app.time
        # meadow sky
        pyxel.rect(0, 0, WIDTH, HEIGHT, SLATE)
        pyxel.circ(210, 28, 14, YELLOW)
        pyxel.circ(205, 23, 4, CREAM)
        for cx0, cy0, sc, sp in self.clouds:
            cx = (cx0 + t * sp * 2.2) % (WIDTH + 70.0) - 35.0
            _cloud(cx, cy0 * 0.75 + 6.0, sc * 0.8, WHITE)
        for wing, dot, ph, amp, by in self.butterflies:
            bx = 120.0 + math.sin(t * 0.5 + ph) * amp
            self_ = by + math.sin(t * 1.9 + ph * 1.4) * 9.0
            draw_butterfly(bx, self_, wing, dot, abs(math.sin(t * 13.0 + ph)))
        pyxel.elli(-40, 92, 180, 48, TEAL)
        pyxel.elli(110, 94, 180, 46, TEAL)
        pyxel.elli(-20, 100, 150, 34, MINT)
        pyxel.elli(130, 102, 140, 30, MINT)
        pyxel.rect(0, 114, WIDTH, 66, MINT)
        pyxel.rect(0, 114, WIDTH, 2, TEAL)
        for gx, gy, col in self.tufts:
            x, y = int(gx), int(gy)
            pyxel.line(x, y, x - 2, y - 4, col)
            pyxel.line(x, y, x, y - 5, col)
            pyxel.line(x, y, x + 2, y - 4, col)
        for fx, fy, col in self.daisies:
            x, y = int(fx), int(fy)
            pyxel.line(x, y, x, y + 3, TEAL)
            pyxel.circ(x, y, 2, col)
            pyxel.pset(x, y, YELLOW)
        # pink & white picnic blanket
        for r in range(5):
            for c in range(21):
                col = WHITE if (r + c) % 2 == 0 else PINK
                pyxel.rect(14 + c * 10, 130 + r * 9, 10, 9, col)
        pyxel.rect(14, 130, 210, 2, MAROON)
        pyxel.rect(14, 174, 210, 2, MAROON)
        pyxel.rect(14, 130, 2, 46, MAROON)
        pyxel.rect(222, 130, 2, 46, MAROON)
        # hungry friends sitting on the blanket
        for f in self.friends:
            f["c"].draw(TEAL)
        # plates (with the food already eaten!)
        for f in self.friends:
            px_, py_ = int(f["x"]), 148
            pyxel.elli(px_ - 16, py_ - 5, 32, 12, MAROON)
            pyxel.elli(px_ - 14, py_ - 4, 28, 10, WHITE)
            pyxel.elli(px_ - 9, py_ - 2, 18, 5, LGRAY)
            for b in range(min(f["bites"], self.BITES_PER_FRIEND)):
                self._draw_food(self.pen, self.FOODS[(f["i"] + b) % len(self.FOODS)],
                                px_ - 5.0 + b * 9.0, py_ - 1.0, 3.6)
        # picnic basket full of snacks
        pyxel.rect(16, 150, 30, 17, MAROON)
        pyxel.rect(18, 152, 26, 13, BROWN)
        for wy in (155, 159, 163):
            pyxel.line(18, wy, 44, wy, MAROON)
        pyxel.rect(14, 147, 34, 4, MAROON)
        pyxel.rect(16, 147, 30, 2, CREAM)
        self._draw_food(self.pen, "onigiri", 24.0, 145.0, 4.6)
        self._draw_food(self.pen, "apple", 34.0, 145.0, 4.4)
        self._draw_food(self.pen, "carrot", 42.0, 146.0, 4.2)
        # flying snacks
        for fl in self.flyers:
            pr = clamp(fl["t"] / self.FLY_TIME, 0.0, 1.0)
            f = fl["friend"]
            x = fl["x0"] + (f["x"] - fl["x0"]) * pr
            y = fl["y0"] + (f["y"] + 3.0 - fl["y0"]) * pr - math.sin(pr * math.pi) * 30.0
            pyxel.circ(int(round(x)) - 2, int(round(y)) + 3, 3, WHITE)
            self._draw_food(self.pen, fl["food"], x, y, 5.2)
        self._draw_particles()
        if (self.party_t <= 0.0 and self.idle_t > self.HINT_DELAY
                and not self.flyers and self._next_hungry() is not None):
            self.draw_hand_hint(48.0, 142.0, t)
        draw_star_row(120.0, 14.0, self.STARS_NEEDED, self.stars, empty_col=NAVY, gap=10)


# ---------------------------------------------------------------------------
# Activity 24: SNOWMAN - roll three snowballs and dress the snowman
# ---------------------------------------------------------------------------


class SnowmanActivity(Activity):
    STARS_NEEDED = 3
    PARTY_LEN = 2.3
    HINT_DELAY = 2.0
    DROP_TIME = 0.28
    BALLS = ((120.0, 131.0, 23.0), (120.0, 102.0, 17.5), (120.0, 74.0, 13.5))


    def setup(self):
        self.stage = 0
        self.stars = 0
        self.note_i = 0
        self.party_t = 0.0
        self.idle_t = 0.0
        self.new_t = 0.0
        self.flakes = []
        for _ in range(28):
            self.flakes.append((self.rng.uniform(0.0, WIDTH), self.rng.uniform(0.0, HEIGHT),
                                self.rng.uniform(10.0, 22.0), self.rng.uniform(0.0, math.tau),
                                self.rng.choice((1, 1, 2))))

    def enter(self):
        self.idle_t = 0.0

    def _advance(self):
        if self.party_t > 0.0:
            return
        if self.stage < 3:
            self.stage += 1
            self.new_t = self.DROP_TIME
            self.stars = self.stage
            self.idle_t = 0.0
            if self.stage < 3:
                cx, cy, r = self.BALLS[self.stage]
                self._ring(cx, cy, max(8.0, r), r + 26.0, WHITE, 0.3)
                self._burst_all(cx, cy, n=8, speed=50.0, colors=(WHITE, LGRAY, SLATE, MINT))
                self.play(2, SND_NOTE_BASE + (self.note_i % 8))
                self.note_i += 1
                self.play(3, SND_BOING)
            else:
                self._start_party()
        else:
            self._burst_all(120.0, 90.0, n=5, speed=40.0, colors=(WHITE, LGRAY, SLATE))
            self.play(3, SND_BOING)

    def _start_party(self):
        self.party_t = self.PARTY_LEN
        self.stars = self.STARS_NEEDED
        self._confetti(38)
        self._hearts(120.0, 56.0, n=4)
        self._ring(120.0, 86.0, 12.0, 106.0, YELLOW, 0.5)
        self._ring(120.0, 86.0, 8.0, 88.0, WHITE, 0.45)
        self._burst_all(120.0, 72.0, n=12, speed=62.0, colors=(WHITE, LGRAY, SLATE, YELLOW, PINK))
        self.play(3, SND_CLEAN)
        self.queue(0.28, 3, SND_FANFARE)

    def _reset(self):
        self.stage = 0
        self.stars = 0
        self.note_i = 0
        self.idle_t = 0.0
        self.new_t = 0.3
        self.play(3, SND_POP)
        self._ring(120.0, 132.0, 8.0, 46.0, WHITE, 0.3)

    def update(self, dt, inp):
        if self.new_t > 0.0:
            self.new_t = max(0.0, self.new_t - dt)
        if self.party_t > 0.0:
            self.party_t = max(0.0, self.party_t - dt)
            self.idle_t = 0.0
            if inp.pressed:
                self._ring(inp.px, inp.py, 4.0, 22.0, WHITE, 0.28)
                self._burst_all(inp.px, inp.py, n=6, speed=48.0)
                self.play(3, SND_POP)
            elif inp.any_pressed:
                self._burst_all(120.0 + self.rng.uniform(-50.0, 50.0),
                                100.0 + self.rng.uniform(-24.0, 20.0), n=6, speed=48.0)
                self.play(2, SND_NOTE_BASE + (self.note_i % 8))
                self.note_i += 1
            if self.party_t == 0.0:
                self._reset()
            self._update_particles(dt)
            return
        if inp.pressed or inp.any_pressed:
            self._advance()
        if inp.pressed or inp.held or inp.any_pressed:
            self.idle_t = 0.0
        else:
            self.idle_t += dt
        self._update_particles(dt)

    # ---- drawing ---------------------------------------------------------
    def _drop_offset(self):
        if self.new_t <= 0.0:
            return 0.0
        u = 1.0 - self.new_t / self.DROP_TIME
        return -14.0 * (1.0 - (u * u * (3.0 - 2.0 * u)))

    def _ball(self, cx, cy, r, off=0.0):
        x = int(round(cx))
        y = int(round(cy + off))
        ri = int(round(r))
        pyxel.circ(x, y, ri + 2, SLATE)
        pyxel.circ(x, y, ri, WHITE)
        # soft cool shading near the bottom of the snowball
        pyxel.elli(x - int(ri * 0.55), y + int(ri * 0.28),
                   int(ri * 1.1), int(ri * 0.48), LGRAY)
        pyxel.circ(x - int(ri * 0.35), y - int(ri * 0.35), max(1, ri // 9), WHITE)

    def _draw_pine(self, x, base, s=1.0, snowy=True):
        pyxel.rect(x - int(3 * s), base - int(12 * s), int(6 * s), int(14 * s), MAROON)
        pyxel.rect(x - int(3 * s), base - int(12 * s), int(2 * s), int(14 * s), BROWN)
        for k in range(3):
            top = base - int((30 + k * 12) * s)
            half = int((15 + k * 5) * s)
            by_ = base - int((14 + (2 - k) * 10) * s)
            pyxel.tri(x, top, x - half, by_, x + half, by_, TEAL)
            pyxel.tri(x, top + int(3 * s), x - half + int(4 * s), by_ - int(1 * s),
                      x + half - int(4 * s), by_ - int(1 * s), MINT)
            if snowy:
                pyxel.elli(x - int(half * 0.55), top + int(2 * s), int(half * 0.9), int(3 * s), WHITE)
                pyxel.elli(x - int(half * 0.2), by_ - int(4 * s), int(half * 0.9), int(3 * s), WHITE)

    def _draw_snowman(self, t):
        off = self._drop_offset()
        # bottom snowball
        self._ball(*self.BALLS[0])
        if self.stage >= 3:
            # twig arms behind the middle snowball
            for sx, ex, ey in ((-1, 86.0, 86.0), (1, 154.0, 84.0)):
                x0, y0 = 120.0 + sx * 15.0, 100.0
                pyxel.line(int(x0), int(y0), int(ex), int(ey), MAROON)
                pyxel.line(int(x0), int(y0) + 1, int(ex), int(ey) + 1, BROWN)
                pyxel.line(int(ex), int(ey), int(ex + sx * 6.0), int(ey - 5.0), MAROON)
                pyxel.line(int(ex), int(ey), int(ex + sx * 7.0), int(ey + 3.0), MAROON)
        if self.stage >= 1:
            self._ball(*self.BALLS[1], off=off if self.stage == 1 else 0.0)
        if self.stage >= 2:
            # coal buttons
            for by_ in (97, 105, 113):
                pyxel.circ(120, by_, 2, NAVY)
                pyxel.pset(119, by_ - 1, WHITE)
        if self.stage >= 3:
            # scarf
            pyxel.elli(104, 84, 32, 9, CRIMSON)
            pyxel.elli(106, 85, 28, 4, PINK)
            pyxel.rect(131, 88, 7, 16, CRIMSON)
            pyxel.rect(131, 88, 2, 16, PINK)
            pyxel.rect(131, 102, 7, 3, PINK)
        if self.stage >= 2:
            self._ball(*self.BALLS[2], off=off if self.stage == 2 else 0.0)
            # face
            for sx in (-1, 1):
                ex = 120 + sx * 6
                pyxel.circ(ex, 71, 2, NAVY)
                pyxel.pset(ex - 1, 70, WHITE)
                pyxel.circ(120 + sx * 11, 78, 2, PINK)
            # carrot nose pointing right
            pyxel.tri(119, 73, 134, 75, 121, 79, BROWN)
            pyxel.tri(120, 74, 131, 75, 121, 77, YELLOW)
            # coal smile
            for dx, dy in ((-8, 78), (-5, 81), (0, 82), (5, 81), (8, 78)):
                pyxel.circ(120 + dx, dy, 1, NAVY)
        if self.stage >= 3:
            hoff = off if self.new_t > 0.0 else 0.0
            hy = int(round(hoff))
            # top hat with a band and a sprig of holly
            pyxel.rect(104, 59 + hy, 32, 4, NAVY)
            pyxel.rect(110, 45 + hy, 20, 15, NAVY)
            pyxel.rect(112, 47 + hy, 2, 8, LGRAY)
            pyxel.rect(110, 54 + hy, 20, 4, CRIMSON)
            pyxel.rect(118, 54 + hy, 4, 4, YELLOW)
            pyxel.pset(120, 56 + hy, NAVY)
            pyxel.elli(128, 55 + hy, 7, 3, MINT)
            pyxel.circ(132, 57 + hy, 2, CRIMSON)
            pyxel.circ(136, 59 + hy, 2, CRIMSON)

    def draw(self):
        t = self.app.time
        pyxel.rect(0, 0, WIDTH, HEIGHT, SLATE)
        pyxel.circ(208, 28, 13, YELLOW)
        pyxel.circ(203, 23, 4, CREAM)
        for cx0, cy0, sc, sp in ((40.0, 30.0, 0.9, 0.06), (130.0, 48.0, 0.7, 0.05), (210.0, 20.0, 0.6, 0.08)):
            cx = (cx0 + t * sp * 24.0) % (WIDTH + 70.0) - 35.0
            _cloud(cx, cy0, sc, WHITE)
        # distant snowy hills
        pyxel.elli(-50, 100, 190, 46, WHITE)
        pyxel.elli(110, 102, 190, 44, WHITE)
        pyxel.elli(-30, 106, 150, 30, LGRAY)
        pyxel.elli(130, 108, 150, 28, LGRAY)
        # pine trees
        self._draw_pine(34, 146, 1.0)
        self._draw_pine(212, 142, 0.85)
        # snow bank in the foreground
        pyxel.elli(-40, 136, 190, 44, WHITE)
        pyxel.elli(100, 138, 190, 44, WHITE)
        pyxel.rect(0, 156, WIDTH, 24, WHITE)
        pyxel.elli(-20, 168, 120, 14, LGRAY)
        pyxel.elli(150, 170, 120, 14, LGRAY)
        self._draw_snowman(t)
        # gently falling snowflakes
        for fx, fy, sp, ph, r in self.flakes:
            x = (fx + math.sin(t * 1.1 + ph) * 6.0) % WIDTH
            y = (fy + t * sp) % (HEIGHT + 8.0) - 4.0
            col = WHITE if y < 126.0 else SLATE
            if r <= 1:
                pyxel.pset(int(x), int(y), col)
            else:
                pyxel.circ(int(x), int(y), 1, col)
        self._draw_particles()
        if self.idle_t > self.HINT_DELAY and self.party_t <= 0.0 and self.stage < 3:
            hx, hy = ((148.0, 122.0), (146.0, 98.0), (146.0, 72.0))[self.stage]
            self.draw_hand_hint(hx, hy, t)
        draw_star_row(120.0, 14.0, self.STARS_NEEDED, self.stars, empty_col=NAVY, gap=12)


# ===========================================================================
# More activities (25..48): numbers, colours, pinball, falling treats,
# dominoes, pond friends and musical toys
# ===========================================================================


class KazuActivity(Activity):
    """Count along: 5 friends first, then a big count all the way to 10."""

    GOALS = (5, 10)
    PARTY_LEN = 2.0
    HINT_DELAY = 2.0
    SLOTS = (48.0, 84.0, 120.0, 156.0, 192.0)
    SEAT_Y = 128.0
    WIDE_XS = (44.0, 82.0, 120.0, 158.0, 196.0)
    WIDE_YS = (100.0, 132.0)

    def setup(self):
        self.clouds = DEFAULT_CLOUDS
        self.level = 0
        self.friends = []
        self.creatures = []
        self._new_round()

    def _goal(self):
        return self.GOALS[self.level % len(self.GOALS)]

    def _slot_xy(self, i):
        if self._goal() <= 5:
            return self.SLOTS[i], self.SEAT_Y
        return self.WIDE_XS[i % 5], self.WIDE_YS[i // 5]

    def _new_round(self, advance=False):
        if advance:
            self.level = (self.level + 1) % len(self.GOALS)
        goal = self._goal()
        if goal <= len(SPECIES):
            self.order = self.rng.sample(SPECIES, goal)
        else:
            # 10 friends: every one of the six friends shows up at least once
            self.order = (self.rng.sample(SPECIES, len(SPECIES))
                          + self.rng.sample(SPECIES, goal - len(SPECIES)))
        self.friends = []
        self.creatures = []
        self.stars = 0
        self.note_i = 0
        self.idle_t = 0.0
        self.num_t = 0.0
        self.party_t = 0.0

    def enter(self):
        self.idle_t = 0.0

    def _add(self):
        goal = self._goal()
        if self.party_t > 0.0 or len(self.friends) >= goal:
            return
        i = len(self.friends)
        x, y = self._slot_xy(i)
        radius = 14 if goal <= 5 else 13
        c = Creature(self, self.order[i], x, y, radius, i * 1.3 + 0.3)
        c.move_t = 1e9
        c.note_t = 1e9
        c.tx, c.ty = x, y
        c.happy = 1.0
        c.sq = 0.45
        c.vz = 66.0
        self.friends.append(c)
        self.creatures.append(c)
        self.stars = len(self.friends)
        self.note_i = self.stars
        self.num_t = 0.28
        self.idle_t = 0.0
        self.play(2, SND_NOTE_BASE + (i % 8))
        self.play(3, SND_POP)
        self._ring(x, y - 10.0, 6.0, 34.0, WHITE, 0.28)
        self._burst_all(x, y - 12.0, n=6, speed=46.0,
                        colors=(ACCENTS[self.order[i]], YELLOW, WHITE, PINK))
        self._hearts(x, y - 26.0, n=1)
        if self.stars >= goal:
            self._start_party()

    def _start_party(self):
        self.party_t = self.PARTY_LEN
        self.stars = self._goal()
        self._confetti(36)
        self._ring(120.0, 118.0, 12.0, 108.0, YELLOW, 0.5)
        self.queue(0.05, 3, SND_FANFARE)
        for c in self.friends:
            c.happy = 2.2
            if c.z <= 0.3:
                c.vz = 82.0
            self._hearts(c.x, c.y - 28.0, n=1)

    def update(self, dt, inp):
        for c in self.friends:
            c.update(dt)
            c.x, c.y = c.ax, c.ay
            c.tx, c.ty = c.ax, c.ay
        if self.num_t > 0.0:
            self.num_t = max(0.0, self.num_t - dt)
        if self.party_t > 0.0:
            self.party_t = max(0.0, self.party_t - dt)
            self.idle_t = 0.0
            if inp.pressed:
                self._ring(inp.px, inp.py, 4.0, 24.0, WHITE, 0.28)
                self._burst_all(inp.px, inp.py, n=6, speed=48.0)
                self.play(3, SND_POP)
            elif inp.any_pressed:
                self._burst_all(120.0 + self.rng.uniform(-50.0, 50.0),
                                110.0 + self.rng.uniform(-24.0, 20.0), n=6, speed=48.0)
                self.play(2, SND_NOTE_BASE + (self.note_i % 8))
                self.note_i += 1
            if self.party_t == 0.0:
                self._new_round(advance=True)
                self.play(3, SND_POP)
                self._ring(120.0, 120.0, 8.0, 46.0, WHITE, 0.3)
            self._update_particles(dt)
            return
        if inp.pressed or inp.any_pressed:
            self._add()
        if inp.pressed or inp.held or inp.any_pressed:
            self.idle_t = 0.0
        else:
            self.idle_t += dt
        self._update_particles(dt)

    def draw(self):
        t = self.app.time
        draw_day_bg(t, self.clouds, FLOWERS, TUFTS)
        pyxel.elli(86, 29, 68, 36, BROWN)
        pyxel.elli(88, 31, 64, 32, CREAM)
        n = len(self.friends)
        goal = self._goal()
        bob = -int(round(abs(math.sin(self.num_t * 14.0)) * 4.0)) if self.num_t > 0.0 else 0
        self.app.big_text(str(n), 120, 48 + bob, NAVY, scale=4, shadow=LGRAY)
        sparkle(90 + 5 * n, 44, YELLOW if (self.frame // 7) % 2 == 0 else WHITE, 1)
        for c in self.friends:
            c.draw(TEAL)
        self._draw_particles()
        if self.idle_t > self.HINT_DELAY and self.party_t <= 0.0 and n < goal:
            hx, hy = self._slot_xy(n)
            self.draw_hand_hint(hx, hy - 16.0, t)
        gap, star_r = (12, 4) if goal <= 5 else (6, 2)
        draw_star_row(120.0, 14.0, goal, self.stars, empty_col=NAVY,
                      gap=gap, star_r=star_r)


class CountActivity(Activity):
    """Count the cookies on each plate and tap the plate that matches.

    The first round uses 1-3; after each party the numbers grow gently
    (2-4, then 3-5) and then start over from 1-3.
    """

    STARS_NEEDED = 5
    PARTY_LEN = 2.0
    HINT_DELAY = 2.2
    POP_TIME = 0.35
    PLATE_XS = (52.0, 120.0, 188.0)
    PLATE_Y = 134.0
    LEVEL_SETS = ((1, 2, 3), (2, 3, 4), (3, 4, 5))
    COOKIE_OFFSETS = {
        1: (0.0,),
        2: (-9.0, 9.0),
        3: (-13.0, 0.0, 13.0),
        4: (-16.5, -5.5, 5.5, 16.5),
        5: (-20.0, -10.0, 0.0, 10.0, 20.0),
    }

    def setup(self):
        self.clouds = DEFAULT_CLOUDS
        self.level = 0
        self._new_round()

    def _new_round(self, advance=False):
        if advance:
            self.level = (self.level + 1) % len(self.LEVEL_SETS)
        self.stars = 0
        self.note_i = 0
        self.party_t = 0.0
        self.pop_t = 0.0
        self.wiggle = (-1, 0.0)
        self.bounce = [0.0, 0.0, 0.0]
        self.hint_t = 0.0
        self.idle_t = 0.0
        self._new_question()

    def _new_question(self):
        pool = list(self.LEVEL_SETS[self.level % len(self.LEVEL_SETS)])
        self.rng.shuffle(pool)
        self.counts = pool
        self.target = self.rng.choice(pool)
        self.num_t = 0.3

    def enter(self):
        self.idle_t = 0.0

    def _correct_index(self):
        return self.counts.index(self.target)

    def _plate_at(self, px, py):
        if not (86.0 <= py <= 176.0):
            return None
        best, best_d = None, 1e9
        for i, x in enumerate(self.PLATE_XS):
            d = abs(px - x)
            if d <= 36.0 and d < best_d:
                best, best_d = i, d
        return best

    def _judge(self, idx):
        if self.pop_t > 0.0 or self.party_t > 0.0:
            return
        px_ = self.PLATE_XS[idx]
        self.idle_t = 0.0
        if idx == self._correct_index():
            self.stars = min(self.STARS_NEEDED, self.stars + 1)
            self.pop_t = self.POP_TIME
            self.bounce[idx] = 0.4
            self.note_i = self.stars
            self.play(2, SND_NOTE_BASE + (self.stars - 1))
            self.play(3, SND_SPARKLE)
            self.play(3, VOICE[self.rng.choice(SPECIES)])
            self._ring(px_, self.PLATE_Y - 12.0, 6.0, 38.0, WHITE, 0.3)
            self._burst_all(px_, self.PLATE_Y - 14.0, n=7, speed=48.0,
                            colors=(BROWN, YELLOW, WHITE, PINK))
            self._hearts(px_, self.PLATE_Y - 34.0, n=1)
            if self.stars >= self.STARS_NEEDED:
                self._start_party()
        else:
            self.wiggle = (idx, 0.35)
            self.hint_t = 1.6
            self.play(3, SND_PEEK)
            self._ring(px_, self.PLATE_Y, 4.0, 16.0, WHITE, 0.22)

    def _start_party(self):
        self.party_t = self.PARTY_LEN
        self.stars = self.STARS_NEEDED
        self._confetti(38)
        self._hearts(120.0, 96.0, n=3)
        self._ring(120.0, 118.0, 12.0, 108.0, YELLOW, 0.5)
        self.queue(0.05, 3, SND_CLEAN)
        self.queue(0.32, 3, SND_FANFARE)

    def update(self, dt, inp):
        for i in range(3):
            if self.bounce[i] > 0.0:
                self.bounce[i] = max(0.0, self.bounce[i] - dt)
        if self.wiggle[1] > 0.0:
            self.wiggle = (self.wiggle[0], max(0.0, self.wiggle[1] - dt))
        if self.num_t > 0.0:
            self.num_t = max(0.0, self.num_t - dt)
        if self.hint_t > 0.0:
            self.hint_t = max(0.0, self.hint_t - dt)
        if self.party_t > 0.0:
            self.party_t = max(0.0, self.party_t - dt)
            self.idle_t = 0.0
            if inp.pressed:
                self._ring(inp.px, inp.py, 4.0, 24.0, WHITE, 0.28)
                self._burst_all(inp.px, inp.py, n=6, speed=48.0)
                self.play(3, SND_POP)
            elif inp.any_pressed:
                self._burst_all(120.0 + self.rng.uniform(-50.0, 50.0),
                                106.0 + self.rng.uniform(-24.0, 24.0), n=6, speed=48.0)
                self.play(2, SND_NOTE_BASE + (self.note_i % 8))
                self.note_i += 1
            if self.party_t == 0.0:
                self._new_round(advance=True)
                self.play(3, SND_POP)
                self._ring(120.0, 120.0, 8.0, 46.0, WHITE, 0.3)
            self._update_particles(dt)
            return
        if self.pop_t > 0.0:
            self.pop_t = max(0.0, self.pop_t - dt)
            if self.pop_t == 0.0:
                self._new_question()
        elif inp.pressed:
            idx = self._plate_at(inp.px, inp.py)
            if idx is None:
                self.num_t = 0.25
                self._ring(inp.px, inp.py, 3.0, 14.0, WHITE, 0.22)
                self.play(2, SND_NOTE_BASE + 2)
            else:
                self._judge(idx)
        elif inp.any_pressed:
            self._judge(self._correct_index())
        if inp.pressed or inp.held or inp.any_pressed:
            self.idle_t = 0.0
        else:
            self.idle_t += dt
        self._update_particles(dt)

    def _draw_cookie(self, cx, cy, r=7.0):
        x, y = int(round(cx)), int(round(cy))
        ri = max(3, int(round(r)))
        pyxel.circ(x, y + 1, ri + 1, TEAL)
        pyxel.circ(x, y, ri + 1, MAROON)
        pyxel.circ(x, y, ri, BROWN)
        k = r / 7.0
        for dx, dy in ((-3, -2), (2, -3), (0, 2), (-2, 3), (3, 2)):
            pyxel.pset(x + int(round(dx * k)), y + int(round(dy * k)), MAROON)
        pyxel.pset(x - max(1, int(round(3 * k))), y - max(1, int(round(3 * k))), CREAM)

    def draw(self):
        t = self.app.time
        draw_day_bg(t, self.clouds, FLOWERS, TUFTS)
        # big question bubble
        pyxel.elli(86, 29, 68, 36, BROWN)
        pyxel.elli(88, 31, 64, 32, CREAM)
        bob = -int(round(abs(math.sin(self.num_t * 14.0)) * 4.0)) if self.num_t > 0.0 else 0
        self.app.big_text(str(self.target), 120, 48 + bob, MAROON, scale=4, shadow=LGRAY)
        sparkle(86, 42 + bob, YELLOW if (self.frame // 7) % 2 == 0 else WHITE, 1)
        sparkle(154, 52 - bob, WHITE if (self.frame // 6) % 2 == 0 else YELLOW, 1)
        # plates with cookies
        for i, bx in enumerate(self.PLATE_XS):
            dx = 0.0
            if self.wiggle[0] == i and self.wiggle[1] > 0.0:
                dx = math.sin(self.wiggle[1] * 44.0) * 4.0
            dy = -int(round(abs(math.sin(self.bounce[i] * 16.0)) * 6.0)) if self.bounce[i] > 0.0 else 0
            x = bx + dx
            pyxel.elli(int(x - 28), 150, 56, 7, TEAL)
            pyxel.elli(int(x - 33), int(self.PLATE_Y - 8 + dy), 66, 24, MAROON)
            pyxel.elli(int(x - 29), int(self.PLATE_Y - 6 + dy), 58, 18, WHITE)
            pyxel.elli(int(x - 20), int(self.PLATE_Y - 3 + dy), 40, 10, LGRAY)
            count = self.counts[i]
            r = 7.0 if count <= 3 else 5.0
            for off in self.COOKIE_OFFSETS[count]:
                self._draw_cookie(x + off, self.PLATE_Y - 11 + dy, r)
        self._draw_particles()
        if self.party_t <= 0.0 and self.pop_t <= 0.0 and (self.idle_t > self.HINT_DELAY or self.hint_t > 0.0):
            ci = self._correct_index()
            self.draw_hand_hint(self.PLATE_XS[ci], self.PLATE_Y - 30.0, t)
        draw_star_row(120.0, 14.0, self.STARS_NEEDED, self.stars, empty_col=NAVY, gap=12)


class ColorActivity(Activity):
    """A paint blob appears; tap the matching bucket (colour + shape mark)."""

    STARS_NEEDED = 5
    PARTY_LEN = 2.0
    HINT_DELAY = 2.2
    POP_TIME = 0.32
    BUCKET_XS = (60.0, 120.0, 180.0)
    BUCKET_COLS = (CRIMSON, YELLOW, SLATE)
    # Each paint bucket also has its own shape badge so colour is not the
    # only clue (red = heart, yellow = star, blue = ring).
    MARKS = ("heart", "star", "circle")
    BUCKET_Y = 140.0

    def setup(self):
        self.clouds = DEFAULT_CLOUDS
        self._new_round()

    def _new_round(self):
        self.stars = 0
        self.note_i = 0
        self.party_t = 0.0
        self.idle_t = 0.0
        self.pop_t = 0.0
        self.blob_t = 0.0
        self.wiggle = (-1, 0.0)
        self.bounce = [0.0, 0.0, 0.0]
        self.splash = None
        self.hint_t = 0.0
        self._new_question()

    def _new_question(self):
        self.target_idx = self.rng.randrange(len(self.BUCKET_COLS))
        self.blob_t = 0.3

    def enter(self):
        self.idle_t = 0.0

    def _bucket_at(self, px, py):
        if not (100.0 <= py <= 176.0):
            return None
        best, best_d = None, 1e9
        for i, x in enumerate(self.BUCKET_XS):
            d = abs(px - x)
            if d <= 32.0 and d < best_d:
                best, best_d = i, d
        return best

    def _judge(self, idx):
        if self.pop_t > 0.0 or self.party_t > 0.0:
            return
        bx = self.BUCKET_XS[idx]
        col = self.BUCKET_COLS[idx]
        self.idle_t = 0.0
        if idx == self.target_idx:
            self.stars = min(self.STARS_NEEDED, self.stars + 1)
            self.pop_t = self.POP_TIME
            self.bounce[idx] = 0.4
            self.splash = {"t": 0.32, "x": bx, "y": self.BUCKET_Y, "col": col}
            self.note_i = self.stars
            self.play(2, SND_NOTE_BASE + (self.stars - 1))
            self.play(3, SND_SPLASH)
            self.play(3, SND_SPARKLE)
            self._ring(bx, self.BUCKET_Y - 4.0, 8.0, 42.0, WHITE, 0.32)
            self._burst_all(bx, self.BUCKET_Y - 14.0, n=8, speed=52.0,
                            colors=(col, WHITE, YELLOW, col))
            self._hearts(bx, self.BUCKET_Y - 34.0, n=1)
            if self.stars >= self.STARS_NEEDED:
                self._start_party()
        else:
            self.wiggle = (idx, 0.35)
            self.hint_t = 1.6
            self.play(3, SND_PEEK)
            self._ring(bx, self.BUCKET_Y, 4.0, 16.0, WHITE, 0.22)

    def _start_party(self):
        self.party_t = self.PARTY_LEN
        self.stars = self.STARS_NEEDED
        self._confetti(38)
        self._hearts(120.0, 86.0, n=3)
        self._ring(120.0, 118.0, 12.0, 108.0, YELLOW, 0.5)
        self.queue(0.05, 3, SND_CLEAN)
        self.queue(0.32, 3, SND_FANFARE)

    def update(self, dt, inp):
        for i in range(3):
            if self.bounce[i] > 0.0:
                self.bounce[i] = max(0.0, self.bounce[i] - dt)
        if self.wiggle[1] > 0.0:
            self.wiggle = (self.wiggle[0], max(0.0, self.wiggle[1] - dt))
        if self.blob_t > 0.0:
            self.blob_t = max(0.0, self.blob_t - dt)
        if self.hint_t > 0.0:
            self.hint_t = max(0.0, self.hint_t - dt)
        if self.splash is not None:
            self.splash["t"] -= dt
            if self.splash["t"] <= 0.0:
                self.splash = None
        if self.party_t > 0.0:
            self.party_t = max(0.0, self.party_t - dt)
            self.idle_t = 0.0
            if inp.pressed:
                self._ring(inp.px, inp.py, 4.0, 24.0, WHITE, 0.28)
                self._burst_all(inp.px, inp.py, n=6, speed=48.0)
                self.play(3, SND_POP)
            elif inp.any_pressed:
                self._burst_all(120.0 + self.rng.uniform(-50.0, 50.0),
                                104.0 + self.rng.uniform(-24.0, 24.0), n=6, speed=48.0)
                self.play(2, SND_NOTE_BASE + (self.note_i % 8))
                self.note_i += 1
            if self.party_t == 0.0:
                self._new_round()
                self.play(3, SND_POP)
                self._ring(120.0, 120.0, 8.0, 46.0, WHITE, 0.3)
            self._update_particles(dt)
            return
        if self.pop_t > 0.0:
            self.pop_t = max(0.0, self.pop_t - dt)
            if self.pop_t == 0.0:
                self._new_question()
        elif inp.pressed:
            idx = self._bucket_at(inp.px, inp.py)
            if idx is None:
                self.blob_t = 0.25
                self._ring(inp.px, inp.py, 3.0, 14.0, WHITE, 0.22)
                self.play(2, SND_NOTE_BASE + 2)
            else:
                self._judge(idx)
        elif inp.any_pressed:
            self._judge(self.target_idx)
        if inp.pressed or inp.held or inp.any_pressed:
            self.idle_t = 0.0
        else:
            self.idle_t += dt
        self._update_particles(dt)

    def _draw_mark(self, kind, cx, cy, r, col, bg):
        x, y = int(round(cx)), int(round(cy))
        if kind == "heart":
            h = max(1, r // 2)
            pyxel.circ(x - h, y - h, h, col)
            pyxel.circ(x + h, y - h, h, col)
            pyxel.tri(x - 2 * h, y, x + 2 * h, y, x, y + 2 * h, col)
        elif kind == "star":
            draw_star(x, y, max(2, r - 1), col, None)
        else:
            pyxel.circ(x, y, max(2, r - 1), col)
            pyxel.circ(x, y, max(1, r - 3), bg)

    def _draw_badge(self, kind, x, y):
        pyxel.circ(x, y, 10, BROWN)
        pyxel.circ(x, y, 9, CREAM)
        self._draw_mark(kind, x, y, 6, NAVY, CREAM)

    def _draw_bucket(self, i, bx, col, dy, dx):
        x = int(round(bx + dx))
        y = int(round(dy))
        pyxel.elli(x - 20, 152, 40, 7, TEAL)
        pyxel.rect(x - 17, 132 + y, 34, 26, NAVY)
        pyxel.rect(x - 15, 134 + y, 30, 22, col)
        pyxel.rect(x - 15, 134 + y, 30, 3, WHITE if col != YELLOW else CREAM)
        pyxel.elli(x - 19, 126 + y, 38, 11, NAVY)
        pyxel.elli(x - 17, 127 + y, 34, 8, col)
        pyxel.elli(x - 13, 128 + y, 14, 4, WHITE if col != YELLOW else CREAM)
        pyxel.rect(x - 13, 142 + y, 4, 10, col)
        self._draw_badge(self.MARKS[i], x, 147 + y)
        sparkle(x + 12, 130 + y, WHITE, 1)

    def draw(self):
        t = self.app.time
        draw_day_bg(t, self.clouds, FLOWERS, TUFTS)
        # the paint blob card with its shape mark
        bob = -int(round(abs(math.sin(self.blob_t * 14.0)) * 4.0)) if self.blob_t > 0.0 else 0
        cyb = 48 + bob
        pyxel.circ(120, cyb, 27, BROWN)
        pyxel.circ(120, cyb, 25, CREAM)
        col = self.BUCKET_COLS[self.target_idx]
        mark = self.MARKS[self.target_idx]
        pyxel.circ(116, cyb - 2, 12, col)
        pyxel.circ(127, cyb, 10, col)
        pyxel.circ(119, cyb + 4, 9, col)
        pyxel.elli(104, cyb - 12, 20, 8, col)
        pyxel.circ(107, cyb - 8, 2, WHITE)
        pyxel.circ(138, cyb + 10, 3, col)
        pyxel.pset(140, cyb + 14, col)
        self._draw_mark(mark, 121, cyb + 1, 11, NAVY, col)
        self._draw_mark(mark, 120, cyb, 10, WHITE, col)
        sparkle(143, cyb - 12, YELLOW if (self.frame // 6) % 2 == 0 else WHITE, 2)
        # buckets, each with the same little shape badge
        for i, bx in enumerate(self.BUCKET_XS):
            dx = 0.0
            if self.wiggle[0] == i and self.wiggle[1] > 0.0:
                dx = math.sin(self.wiggle[1] * 44.0) * 4.0
            dy = 0.0
            if self.bounce[i] > 0.0:
                dy = -abs(math.sin(self.bounce[i] * 16.0)) * 7.0
            self._draw_bucket(i, bx, self.BUCKET_COLS[i], dy, dx)
        # falling paint drops while splashing
        if self.splash is not None:
            sp = self.splash
            u = 1.0 - sp["t"] / 0.32
            sx = lerp(120.0, sp["x"], u)
            sy = lerp(74.0, self.BUCKET_Y - 6.0, u * u)
            for k, off in enumerate((-8.0, 0.0, 8.0)):
                pyxel.circ(int(round(sx + off * u)), int(round(sy - k * 3)), 3, sp["col"])
                pyxel.pset(int(round(sx + off * u)) - 1, int(round(sy - k * 3)) - 1, WHITE)
        self._draw_particles()
        if self.party_t <= 0.0 and self.pop_t <= 0.0 and (self.idle_t > self.HINT_DELAY or self.hint_t > 0.0):
            self.draw_hand_hint(self.BUCKET_XS[self.target_idx], self.BUCKET_Y - 30.0, t)
        draw_star_row(120.0, 14.0, self.STARS_NEEDED, self.stars, empty_col=NAVY, gap=12)


class LetterActivity(Activity):
    """Match the big letter in the bubble to the right alphabet block.

    Starts with A-B-C; after each party the letters gently move on to
    D-E-F and then G-H-I, then back to A-B-C again.
    """

    STARS_NEEDED = 5
    PARTY_LEN = 2.0
    HINT_DELAY = 2.2
    POP_TIME = 0.34
    LETTER_SETS = (("A", "B", "C"), ("D", "E", "F"), ("G", "H", "I"))
    BLOCK_XS = (60.0, 120.0, 180.0)
    BLOCK_COLS = (PINK, MINT, YELLOW)
    BLOCK_Y = 134.0

    def setup(self):
        self.clouds = DEFAULT_CLOUDS
        self.level = 0
        self._new_round()

    def _letters(self):
        return self.LETTER_SETS[self.level % len(self.LETTER_SETS)]

    def _new_round(self, advance=False):
        if advance:
            self.level = (self.level + 1) % len(self.LETTER_SETS)
        self.stars = 0
        self.note_i = 0
        self.party_t = 0.0
        self.pop_t = 0.0
        self.wiggle = (-1, 0.0)
        self.bounce = [0.0, 0.0, 0.0]
        self.hint_t = 0.0
        self.idle_t = 0.0
        self._new_question()

    def _new_question(self):
        order = [0, 1, 2]
        self.rng.shuffle(order)
        self.order = order
        self.target_idx = self.rng.randrange(3)
        self.bub_t = 0.3

    def enter(self):
        self.idle_t = 0.0

    def _correct_block(self):
        return self.order.index(self.target_idx)

    def _block_at(self, px, py):
        if not (96.0 <= py <= 176.0):
            return None
        best, best_d = None, 1e9
        for i, x in enumerate(self.BLOCK_XS):
            d = abs(px - x)
            if d <= 30.0 and d < best_d:
                best, best_d = i, d
        return best

    def _judge(self, idx):
        if self.pop_t > 0.0 or self.party_t > 0.0:
            return
        bx = self.BLOCK_XS[idx]
        self.idle_t = 0.0
        if idx == self._correct_block():
            self.stars = min(self.STARS_NEEDED, self.stars + 1)
            self.pop_t = self.POP_TIME
            self.bounce[idx] = 0.4
            self.note_i = self.stars
            self.play(2, SND_NOTE_BASE + (self.stars - 1))
            self.play(3, SND_SPARKLE)
            self.play(3, VOICE[self.rng.choice(SPECIES)])
            self._ring(bx, self.BLOCK_Y - 12.0, 6.0, 40.0, WHITE, 0.3)
            self._burst_all(bx, self.BLOCK_Y - 16.0, n=7, speed=48.0,
                            colors=(self.BLOCK_COLS[idx], WHITE, YELLOW, PINK))
            self._hearts(bx, self.BLOCK_Y - 36.0, n=1)
            if self.stars >= self.STARS_NEEDED:
                self._start_party()
        else:
            self.wiggle = (idx, 0.35)
            self.hint_t = 1.6
            self.play(3, SND_PEEK)
            self._ring(bx, self.BLOCK_Y, 4.0, 16.0, WHITE, 0.22)

    def _start_party(self):
        self.party_t = self.PARTY_LEN
        self.stars = self.STARS_NEEDED
        self._confetti(38)
        self._hearts(120.0, 86.0, n=3)
        self._ring(120.0, 118.0, 12.0, 108.0, YELLOW, 0.5)
        self.queue(0.05, 3, SND_CLEAN)
        self.queue(0.32, 3, SND_FANFARE)

    def update(self, dt, inp):
        for i in range(3):
            if self.bounce[i] > 0.0:
                self.bounce[i] = max(0.0, self.bounce[i] - dt)
        if self.wiggle[1] > 0.0:
            self.wiggle = (self.wiggle[0], max(0.0, self.wiggle[1] - dt))
        if self.bub_t > 0.0:
            self.bub_t = max(0.0, self.bub_t - dt)
        if self.hint_t > 0.0:
            self.hint_t = max(0.0, self.hint_t - dt)
        if self.party_t > 0.0:
            self.party_t = max(0.0, self.party_t - dt)
            self.idle_t = 0.0
            if inp.pressed:
                self._ring(inp.px, inp.py, 4.0, 24.0, WHITE, 0.28)
                self._burst_all(inp.px, inp.py, n=6, speed=48.0)
                self.play(3, SND_POP)
            elif inp.any_pressed:
                self._burst_all(120.0 + self.rng.uniform(-50.0, 50.0),
                                104.0 + self.rng.uniform(-24.0, 24.0), n=6, speed=48.0)
                self.play(2, SND_NOTE_BASE + (self.note_i % 8))
                self.note_i += 1
            if self.party_t == 0.0:
                self._new_round(advance=True)
                self.play(3, SND_POP)
                self._ring(120.0, 120.0, 8.0, 46.0, WHITE, 0.3)
            self._update_particles(dt)
            return
        if self.pop_t > 0.0:
            self.pop_t = max(0.0, self.pop_t - dt)
            if self.pop_t == 0.0:
                self._new_question()
        elif inp.pressed:
            idx = self._block_at(inp.px, inp.py)
            if idx is None:
                self.bub_t = 0.25
                self._ring(inp.px, inp.py, 3.0, 14.0, WHITE, 0.22)
                self.play(2, SND_NOTE_BASE + 2)
            else:
                self._judge(idx)
        elif inp.any_pressed:
            self._judge(self._correct_block())
        if inp.pressed or inp.held or inp.any_pressed:
            self.idle_t = 0.0
        else:
            self.idle_t += dt
        self._update_particles(dt)

    def _draw_block(self, bx, col, dy, dx):
        x = int(round(bx + dx))
        y = int(round(dy))
        pyxel.elli(x - 20, 152, 40, 7, TEAL)
        pyxel.rect(x - 20, self.BLOCK_Y - 20 + y, 40, 38, NAVY)
        pyxel.rect(x - 17, self.BLOCK_Y - 17 + y, 34, 32, col)
        pyxel.rect(x - 17, self.BLOCK_Y - 17 + y, 34, 4, WHITE)
        pyxel.rect(x - 17, self.BLOCK_Y - 17 + y, 4, 32, WHITE)
        pyxel.rect(x - 13, self.BLOCK_Y + 11 + y, 26, 3, MAROON)
        pyxel.pset(x - 14, self.BLOCK_Y - 10 + y, MAROON)
        pyxel.pset(x + 14, self.BLOCK_Y - 10 + y, MAROON)

    def draw(self):
        t = self.app.time
        draw_day_bg(t, self.clouds, FLOWERS, TUFTS)
        letters = self._letters()
        bob = -int(round(abs(math.sin(self.bub_t * 14.0)) * 4.0)) if self.bub_t > 0.0 else 0
        pyxel.circ(120, 48 + bob, 28, BROWN)
        pyxel.circ(120, 48 + bob, 26, CREAM)
        self.app.big_text(letters[self.target_idx], 120, 49 + bob, NAVY,
                          scale=4, shadow=LGRAY)
        sparkle(91, 40 + bob, YELLOW if (self.frame // 7) % 2 == 0 else WHITE, 2)
        sparkle(151, 54 - bob, WHITE if (self.frame // 6) % 2 == 0 else YELLOW, 2)
        for i, bx in enumerate(self.BLOCK_XS):
            dx = 0.0
            if self.wiggle[0] == i and self.wiggle[1] > 0.0:
                dx = math.sin(self.wiggle[1] * 44.0) * 4.0
            dy = 0.0
            if self.bounce[i] > 0.0:
                dy = -abs(math.sin(self.bounce[i] * 16.0)) * 7.0
            self._draw_block(bx, self.BLOCK_COLS[i], dy, dx)
            self.app.big_text(letters[self.order[i]], bx + dx, self.BLOCK_Y + 1 + dy,
                              NAVY, scale=3, shadow=WHITE)
        self._draw_particles()
        if self.party_t <= 0.0 and self.pop_t <= 0.0 and (self.idle_t > self.HINT_DELAY or self.hint_t > 0.0):
            self.draw_hand_hint(self.BLOCK_XS[self._correct_block()], self.BLOCK_Y - 34.0, t)
        draw_star_row(120.0, 14.0, self.STARS_NEEDED, self.stars, empty_col=NAVY, gap=12)


class PinballActivity(Activity):
    """A tiny friendly pinball table: boing off the three bumpers!"""

    STARS_NEEDED = 6
    PARTY_LEN = 2.2
    HINT_DELAY = 2.4
    BALL_R = 3.5
    LEFT_X, RIGHT_X = 27.0, 213.0
    TOP_Y = 40.0
    BOTTOM_Y = 170.0
    BUMPERS = (
        (78.0, 78.0, 11.0, PINK),
        (162.0, 78.0, 11.0, YELLOW),
        (120.0, 112.0, 12.0, MINT),
    )
    GRAV = 95.0
    FLIP_KICK = 142.0

    def setup(self):
        self.dots = []
        for _ in range(26):
            self.dots.append((self.rng.uniform(30.0, 210.0),
                              self.rng.uniform(40.0, 160.0),
                              self.rng.choice((PURPLE, MAROON, SLATE))))
        self._new_round()
        self.idle_t = 0.0

    def _new_round(self):
        self.stars = 0
        self.note_i = 0
        self.party_t = 0.0
        self.flip_t = 0.0
        self.bump_hit = [0.0, 0.0, 0.0]
        self.bump_cool = [0.0, 0.0, 0.0]
        self.ball = {"x": 120.0, "y": 54.0,
                     "vx": self.rng.uniform(-34.0, 34.0), "vy": 30.0}

    def _respawn(self):
        self.ball["x"] = 120.0 + self.rng.uniform(-24.0, 24.0)
        self.ball["y"] = 52.0
        self.ball["vx"] = self.rng.uniform(-36.0, 36.0)
        self.ball["vy"] = 28.0

    def enter(self):
        self.idle_t = 0.0

    def _bump(self, i, dx, dy, dist):
        bx, by, br, col = self.BUMPERS[i]
        b = self.ball
        if dist < 0.001:
            dx, dy, dist = 0.0, -1.0, 1.0
        nx, ny = dx / dist, dy / dist
        sp = max(math.hypot(b["vx"], b["vy"]) * 1.04, 92.0) + 26.0
        b["vx"], b["vy"] = nx * sp, ny * sp
        b["x"] = bx + nx * (br + self.BALL_R + 0.6)
        b["y"] = by + ny * (br + self.BALL_R + 0.6)
        self.bump_hit[i] = 0.25
        self.bump_cool[i] = 0.5
        self.play(3, SND_BOING)
        self._ring(bx, by, br, br + 20.0, WHITE, 0.26)
        self._burst_all(bx, by, n=5, speed=46.0, colors=(col, WHITE, YELLOW, PINK))
        if self.party_t <= 0.0:
            self.stars = min(self.STARS_NEEDED, self.stars + 1)
            self.note_i = self.stars
            self.play(2, SND_NOTE_BASE + ((self.stars - 1) % 8))
            if self.stars >= self.STARS_NEEDED:
                self._start_party()

    def _step(self, h):
        b = self.ball
        b["vy"] += self.GRAV * h
        b["x"] += b["vx"] * h
        b["y"] += b["vy"] * h
        if b["x"] < self.LEFT_X + self.BALL_R:
            b["x"] = self.LEFT_X + self.BALL_R
            b["vx"] = abs(b["vx"]) * 0.92
        elif b["x"] > self.RIGHT_X - self.BALL_R:
            b["x"] = self.RIGHT_X - self.BALL_R
            b["vx"] = -abs(b["vx"]) * 0.92
        if b["y"] < self.TOP_Y + self.BALL_R:
            b["y"] = self.TOP_Y + self.BALL_R
            b["vy"] = abs(b["vy"]) * 0.9
        for i, (bx, by, br, col) in enumerate(self.BUMPERS):
            dx, dy = b["x"] - bx, b["y"] - by
            dist = math.hypot(dx, dy)
            lim = br + self.BALL_R
            if dist < lim:
                if self.bump_cool[i] <= 0.0:
                    self._bump(i, dx, dy, dist)
                else:
                    if dist < 0.001:
                        dx, dy, dist = 0.0, -1.0, 1.0
                    nx, ny = dx / dist, dy / dist
                    b["x"] = bx + nx * (lim + 0.3)
                    b["y"] = by + ny * (lim + 0.3)
                    dot = b["vx"] * nx + b["vy"] * ny
                    if dot < 0.0:
                        b["vx"] -= 1.6 * dot * nx
                        b["vy"] -= 1.6 * dot * ny
        sp = math.hypot(b["vx"], b["vy"])
        if sp > 225.0:
            b["vx"] *= 225.0 / sp
            b["vy"] *= 225.0 / sp
        elif sp < 42.0 and sp > 0.01:
            k = 42.0 / sp
            b["vx"] *= k
            b["vy"] *= k
        if b["y"] > self.BOTTOM_Y:
            self._ring(b["x"], 166.0, 4.0, 16.0, WHITE, 0.2)
            self.play(3, SND_POP)
            self._respawn()

    def _start_party(self):
        self.party_t = self.PARTY_LEN
        self.stars = self.STARS_NEEDED
        self._confetti(38)
        self._hearts(120.0, 88.0, n=3)
        self._ring(120.0, 100.0, 12.0, 112.0, YELLOW, 0.5)
        self.queue(0.05, 3, SND_FANFARE)

    def update(self, dt, inp):
        for i in range(3):
            if self.bump_hit[i] > 0.0:
                self.bump_hit[i] = max(0.0, self.bump_hit[i] - dt)
            if self.bump_cool[i] > 0.0:
                self.bump_cool[i] = max(0.0, self.bump_cool[i] - dt)
        if self.flip_t > 0.0:
            self.flip_t = max(0.0, self.flip_t - dt)
        active = bool(inp.pressed or inp.any_pressed)
        if active:
            self.idle_t = 0.0
            self.flip_t = 0.18
            b = self.ball
            side_fx = 70.0 if inp.px < 120.0 else 170.0
            self._ring(side_fx, 152.0, 5.0, 22.0, WHITE, 0.2)
            if b["y"] > 126.0 and b["vy"] > -30.0:
                b["vy"] = -(self.FLIP_KICK + self.rng.uniform(0.0, 14.0))
                b["vx"] = clamp(b["vx"] * 0.45 + (62.0 if b["x"] < 120.0 else -62.0),
                                -140.0, 140.0)
                self.play(3, SND_BOING)
                self._burst_all(b["x"], b["y"] + 6.0, n=5, speed=48.0,
                                colors=(WHITE, YELLOW, PINK, MINT))
                self._ring(b["x"], b["y"], 5.0, 24.0, WHITE, 0.22)
            else:
                self.play(3, SND_TOK)
        elif inp.held:
            self.idle_t = 0.0
        else:
            self.idle_t += dt
        if self.party_t > 0.0:
            self.party_t = max(0.0, self.party_t - dt)
            if self.frame % 3 == 0:
                self._emit("confetti", self.rng.uniform(22.0, 218.0), 32.0,
                           vy=self.rng.uniform(18.0, 46.0), life=1.5,
                           color=self.rng.choice((YELLOW, PINK, MINT, SLATE, WHITE)),
                           size=2, phase=self.rng.uniform(0.0, 6.0), sway=10.0)
            if self.party_t == 0.0:
                self._new_round()
                self.play(3, SND_POP)
                self._ring(120.0, 92.0, 8.0, 46.0, WHITE, 0.3)
        for _ in range(2):
            self._step(dt * 0.5)
        self._update_particles(dt)

    def _draw_paddle(self, px, py, tx, ty):
        for off in (-2, -1, 0, 1, 2):
            pyxel.line(int(px), int(py + off), int(tx), int(ty + off), YELLOW)
        pyxel.line(int(px), int(py + 2), int(tx), int(ty + 2), BROWN)
        pyxel.circ(int(tx), int(ty), 3, CRIMSON)
        pyxel.circ(int(px), int(py), 3, LGRAY)

    def draw(self):
        t = self.app.time
        pyxel.rect(0, 0, WIDTH, HEIGHT, PURPLE)
        # cabinet
        pyxel.rect(16, 28, 208, 150, MAROON)
        pyxel.rect(16, 28, 208, 4, BROWN)
        pyxel.rect(18, 30, 204, 2, CRIMSON)
        pyxel.rect(24, 36, 192, 136, NAVY)
        for dx, dy, col in self.dots:
            pyxel.pset(int(dx), int(dy), col)
        pyxel.rect(24, 36, 192, 2, SLATE)
        for lx in (30, 210):
            pyxel.circ(lx, 174, 3, YELLOW)
            pyxel.circ(lx, 30, 2, PINK)
        # bumpers
        for i, (bx, by, br, col) in enumerate(self.BUMPERS):
            hit = self.bump_hit[i] > 0.0
            r = br + (3.0 if hit else 0.0) + math.sin(t * 3.0 + i * 1.7) * 0.7
            pyxel.circ(int(bx), int(by), int(r) + 2, MAROON)
            pyxel.circ(int(bx), int(by), int(r), col)
            pyxel.circb(int(bx), int(by), int(r), WHITE if hit else NAVY)
            pyxel.circ(int(bx), int(by), 4, WHITE if hit else col)
            pyxel.circb(int(bx), int(by), 4, NAVY)
            sparkle(bx, by, WHITE, 2)
            if hit:
                for k in range(6):
                    ang = k * math.tau / 6.0 + t * 2.0
                    pyxel.pset(int(bx + math.cos(ang) * (r + 5)),
                               int(by + math.sin(ang) * (r + 5)), WHITE)
        # drain lane marks
        for dx in (44, 60, 180, 196):
            pyxel.line(dx, 162, dx, 168, SLATE)
        # flippers
        up = self.flip_t > 0.0
        lt_x, lt_y = (98.0, 146.0) if up else (102.0, 160.0)
        rt_x, rt_y = (142.0, 146.0) if up else (138.0, 160.0)
        self._draw_paddle(70.0, 154.0, lt_x, lt_y)
        self._draw_paddle(170.0, 154.0, rt_x, rt_y)
        # ball with a short sparkle tail
        b = self.ball
        bx, by = int(round(b["x"])), int(round(b["y"]))
        pyxel.circ(bx - int(b["vx"] * 0.012), by - int(b["vy"] * 0.012), 2, SLATE)
        pyxel.circ(bx, by, 4, LGRAY)
        pyxel.circ(bx, by, 3, WHITE)
        pyxel.pset(bx - 1, by - 1, WHITE)
        self._draw_particles()
        if (self.idle_t > self.HINT_DELAY and self.party_t <= 0.0
                and b["y"] > 122.0):
            self.draw_hand_hint(120.0, 148.0, t)
        draw_star_row(120.0, 14.0, self.STARS_NEEDED, self.stars, empty_col=SLATE, gap=10)


class CatchActivity(Activity):
    """Catch the falling fruit in a wiggly basket."""

    STARS_NEEDED = 6
    PARTY_LEN = 2.2
    HINT_DELAY = 2.0
    BASKET_Y = 150.0
    CATCH_Y = 142.0
    REACH = 24.0
    FRUITS = ("apple", "orange", "pear", "star", "plum", "peach")
    FRUIT_COLS = {"apple": CRIMSON, "orange": BROWN, "pear": MINT,
                  "star": YELLOW, "plum": PURPLE, "peach": PINK}

    def setup(self):
        self.clouds = DEFAULT_CLOUDS
        self.stars = 0
        self.note_i = 0
        self.party_t = 0.0
        self.idle_t = 0.0
        self.spawn_t = 0.6
        self.fruit_i = 0
        self.basket_x = 120.0
        self.target_x = 120.0
        self.catch_flash = 0.0
        self.fruits = []

    def enter(self):
        self.idle_t = 0.0

    def _new_round(self):
        self.stars = 0
        self.note_i = 0
        self.spawn_t = 0.55
        self.fruit_i = 0
        self.catch_flash = 0.0
        self.fruits = []

    def _spawn(self):
        kind = self.FRUITS[self.fruit_i % len(self.FRUITS)]
        self.fruits.append({
            "x": self.rng.uniform(26.0, 214.0), "y": 24.0,
            "vy": self.rng.uniform(46.0, 58.0), "kind": kind,
            "ph": self.rng.uniform(0.0, 6.0),
        })
        self.fruit_i += 1

    def _catch(self, f):
        self.stars = min(self.STARS_NEEDED, self.stars + 1)
        self.note_i = self.stars
        self.catch_flash = 0.25
        col = self.FRUIT_COLS[f["kind"]]
        x = f["x"]
        self.play(2, SND_NOTE_BASE + ((self.stars - 1) % 8))
        self.play(3, SND_TOK)
        self._ring(x, self.CATCH_Y, 6.0, 32.0, WHITE, 0.26)
        self._burst_all(x, self.CATCH_Y - 6.0, n=6, speed=48.0,
                        colors=(col, YELLOW, WHITE, PINK))
        self._hearts(x, self.CATCH_Y - 26.0, n=1)
        if self.stars >= self.STARS_NEEDED:
            self._start_party()

    def _start_party(self):
        self.party_t = self.PARTY_LEN
        self.stars = self.STARS_NEEDED
        self.fruits = []
        self._confetti(38)
        self._hearts(120.0, 92.0, n=4)
        self._ring(120.0, 126.0, 12.0, 108.0, YELLOW, 0.5)
        self.queue(0.05, 3, SND_CLEAN)
        self.queue(0.32, 3, SND_FANFARE)

    def update(self, dt, inp):
        if self.catch_flash > 0.0:
            self.catch_flash = max(0.0, self.catch_flash - dt)
        if self.party_t > 0.0:
            self.party_t = max(0.0, self.party_t - dt)
            self.idle_t = 0.0
            if inp.pressed:
                self._ring(inp.px, inp.py, 4.0, 24.0, WHITE, 0.28)
                self._burst_all(inp.px, inp.py, n=6, speed=48.0)
                self.play(3, SND_POP)
            elif inp.any_pressed:
                self._burst_all(120.0 + self.rng.uniform(-50.0, 50.0),
                                100.0 + self.rng.uniform(-24.0, 20.0), n=6, speed=48.0)
                self.play(2, SND_NOTE_BASE + (self.note_i % 8))
                self.note_i += 1
            if self.party_t == 0.0:
                self._new_round()
                self.play(3, SND_POP)
                self._ring(self.basket_x, self.CATCH_Y, 8.0, 46.0, WHITE, 0.3)
            self._update_particles(dt)
            return
        touched = False
        if inp.pressed or inp.held:
            self.target_x = clamp(inp.px, 24.0, 216.0)
            touched = True
        if inp.any_pressed:
            if self.fruits:
                low = max(self.fruits, key=lambda f: f["y"])
                self.target_x = clamp(low["x"], 24.0, 216.0)
            else:
                self.target_x = 120.0
            touched = True
            self._ring(self.basket_x, self.CATCH_Y - 2.0, 5.0, 24.0, WHITE, 0.22)
            self.play(3, SND_POP)
        if touched:
            self.idle_t = 0.0
        else:
            self.idle_t += dt
        self.basket_x += (self.target_x - self.basket_x) * min(1.0, dt * 14.0)
        if abs(self.basket_x - self.target_x) < 0.4:
            self.basket_x = self.target_x
        self.spawn_t -= dt
        if self.spawn_t <= 0.0 and len(self.fruits) < 4:
            self._spawn()
            self.spawn_t = self.rng.uniform(0.72, 0.95)
        alive = []
        now = self.app.time
        for f in self.fruits:
            f["y"] += f["vy"] * dt
            f["x"] = clamp(f["x"] + math.sin((now + f["ph"]) * 1.7) * 5.0 * dt, 12.0, 228.0)
            if f["y"] + 6.0 >= self.CATCH_Y and abs(f["x"] - self.basket_x) <= self.REACH:
                self._catch(f)
                if self.party_t > 0.0:
                    break
                continue
            if f["y"] > 174.0:
                self._ring(f["x"], 170.0, 3.0, 12.0, LGRAY, 0.2)
                self.play(3, SND_POP)
                continue
            alive.append(f)
        if self.party_t <= 0.0:
            self.fruits = alive
        self._update_particles(dt)

    def _draw_fruit(self, kind, x, y):
        x, y = int(round(x)), int(round(y))
        if kind == "apple":
            pyxel.circ(x, y + 1, 8, MAROON)
            pyxel.circ(x, y, 7, CRIMSON)
            pyxel.circ(x - 2, y - 2, 2, PINK)
            pyxel.line(x, y - 7, x + 1, y - 10, BROWN)
            pyxel.elli(x + 1, y - 11, 5, 3, MINT)
        elif kind == "orange":
            pyxel.circ(x, y, 8, MAROON)
            pyxel.circ(x, y, 7, BROWN)
            pyxel.circ(x - 2, y - 2, 2, YELLOW)
            pyxel.pset(x + 3, y + 1, MAROON)
            pyxel.pset(x - 1, y + 3, MAROON)
            pyxel.line(x, y - 7, x + 1, y - 10, MAROON)
            pyxel.elli(x + 1, y - 11, 5, 3, MINT)
        elif kind == "pear":
            pyxel.circ(x, y + 3, 6, TEAL)
            pyxel.circ(x, y + 3, 5, MINT)
            pyxel.circ(x - 1, y - 2, 4, TEAL)
            pyxel.circ(x - 1, y - 2, 3, MINT)
            pyxel.pset(x - 3, y - 3, WHITE)
            pyxel.line(x, y - 6, x + 1, y - 9, BROWN)
        elif kind == "star":
            draw_star(x, y, 8, YELLOW, WHITE)
        elif kind == "plum":
            pyxel.circ(x, y, 8, NAVY)
            pyxel.circ(x, y, 7, PURPLE)
            pyxel.circ(x - 2, y - 2, 2, PINK)
            pyxel.line(x, y - 7, x + 1, y - 10, BROWN)
            pyxel.elli(x + 1, y - 11, 5, 3, MINT)
        else:  # peach
            pyxel.circ(x, y, 8, CRIMSON)
            pyxel.circ(x, y, 7, PINK)
            pyxel.circ(x - 2, y - 2, 2, CREAM)
            pyxel.line(x, y - 8, x, y - 5, CRIMSON)
            pyxel.elli(x + 1, y - 11, 5, 3, MINT)

    def draw(self):
        t = self.app.time
        draw_day_bg(t, self.clouds, FLOWERS, TUFTS)
        # falling fruit
        for f in self.fruits:
            self._draw_fruit(f["kind"], f["x"], f["y"])
        # basket
        bx = int(round(self.basket_x))
        dy = 0
        if self.catch_flash > 0.0:
            dy = -int(round(math.sin(self.catch_flash / 0.25 * math.pi) * 5.0))
        pyxel.elli(bx - 24, 152, 48, 7, TEAL)
        pyxel.tri(bx - 25, 140 + dy, bx + 25, 140 + dy, bx + 17, 160 + dy, MAROON)
        pyxel.tri(bx - 20, 142 + dy, bx + 20, 142 + dy, bx + 14, 157 + dy, BROWN)
        for wy in (147, 152, 157):
            w = 18 - (wy - 142) // 3
            pyxel.line(bx - w, wy + dy, bx + w, wy + dy, MAROON)
        pyxel.rect(bx - 28, 136 + dy, 56, 6, MAROON)
        pyxel.rect(bx - 26, 137 + dy, 52, 2, BROWN)
        pyxel.rect(bx - 10, 132 + dy, 20, 4, LGRAY)
        pyxel.rect(bx - 8, 133 + dy, 16, 2, WHITE)
        self._draw_particles()
        if self.idle_t > self.HINT_DELAY and self.party_t <= 0.0 and self.fruits:
            low = max(self.fruits, key=lambda f: f["y"])
            self.draw_hand_hint(low["x"] + 14.0, low["y"] + 2.0, t)
        draw_star_row(120.0, 14.0, self.STARS_NEEDED, self.stars, empty_col=NAVY, gap=10)


class IceActivity(Activity):
    """Tap to drop wobbly ice-cream scoops onto the cone."""

    STARS_NEEDED = 5
    PARTY_LEN = 2.0
    HINT_DELAY = 2.0
    DROP_TIME = 0.32
    CONE_X = 120.0
    SCOOP_Y0 = 132.0
    SCOOP_DY = 19.0
    COLS = (PINK, MINT, YELLOW, PURPLE, SLATE)

    def setup(self):
        self.clouds = DEFAULT_CLOUDS
        self._new_round()
        self.idle_t = 0.0

    def _new_round(self):
        self.stars = 0
        self.note_i = 0
        self.party_t = 0.0
        self.scoops = []
        self.falling = None

    def enter(self):
        self.idle_t = 0.0

    def _scoop_y(self, i):
        return self.SCOOP_Y0 - i * self.SCOOP_DY

    def _drop(self):
        if self.falling is not None or self.party_t > 0.0 or len(self.scoops) >= self.STARS_NEEDED:
            return
        i = len(self.scoops)
        self.falling = {"i": i, "col": self.COLS[i], "t": 0.0,
                        "y": 18.0, "ty": self._scoop_y(i)}
        self.idle_t = 0.0
        self.play(3, SND_SWOOSH)
        self._ring(120.0, 22.0, 4.0, 16.0, WHITE, 0.2)

    def _land(self):
        f = self.falling
        self.falling = None
        i = f["i"]
        self.scoops.append({"col": f["col"], "wob": 0.35})
        self.stars = len(self.scoops)
        self.note_i = self.stars
        self.play(2, SND_NOTE_BASE + i)
        self.play(3, SND_BOING)
        ty = self._scoop_y(i)
        self._ring(120.0, ty, 8.0, 34.0, WHITE, 0.28)
        self._burst_all(120.0, ty - 4.0, n=6, speed=46.0,
                        colors=(f["col"], WHITE, YELLOW, PINK))
        self._hearts(120.0, ty - 20.0, n=1)
        if self.stars >= self.STARS_NEEDED:
            self._start_party()

    def _start_party(self):
        self.party_t = self.PARTY_LEN
        self.stars = self.STARS_NEEDED
        self._confetti(36)
        self._hearts(120.0, 40.0, n=3)
        self._ring(120.0, 78.0, 12.0, 104.0, YELLOW, 0.5)
        self.queue(0.05, 3, SND_CLEAN)
        self.queue(0.32, 3, SND_FANFARE)

    def update(self, dt, inp):
        for sc in self.scoops:
            if sc["wob"] > 0.0:
                sc["wob"] = max(0.0, sc["wob"] - dt)
        if self.party_t > 0.0:
            self.party_t = max(0.0, self.party_t - dt)
            self.idle_t = 0.0
            if inp.pressed:
                self._ring(inp.px, inp.py, 4.0, 24.0, WHITE, 0.28)
                self._burst_all(inp.px, inp.py, n=6, speed=48.0)
                self.play(3, SND_POP)
            elif inp.any_pressed:
                self._burst_all(120.0 + self.rng.uniform(-50.0, 50.0),
                                100.0 + self.rng.uniform(-24.0, 24.0), n=6, speed=48.0)
                self.play(2, SND_NOTE_BASE + (self.note_i % 8))
                self.note_i += 1
            if self.party_t == 0.0:
                self._new_round()
                self.play(3, SND_POP)
                self._ring(120.0, 140.0, 8.0, 46.0, WHITE, 0.3)
            self._update_particles(dt)
            return
        if self.falling is not None:
            f = self.falling
            f["t"] += dt
            u = min(1.0, f["t"] / self.DROP_TIME)
            f["y"] = lerp(18.0, f["ty"], u * u)
            if u >= 1.0:
                self._land()
            elif inp.pressed or inp.any_pressed:
                self._ring(inp.px, inp.py, 3.0, 14.0, WHITE, 0.2)
                self.idle_t = 0.0
        elif inp.pressed or inp.any_pressed:
            self._drop()
        if inp.pressed or inp.held or inp.any_pressed:
            self.idle_t = 0.0
        else:
            self.idle_t += dt
        self._update_particles(dt)

    def _draw_scoop(self, x, y, col):
        x, y = int(round(x)), int(round(y))
        pyxel.circ(x, y, 14, MAROON)
        pyxel.circ(x, y, 13, col)
        pyxel.circ(x - 10, y + 3, 8, col)
        pyxel.circ(x + 10, y + 3, 8, col)
        pyxel.circ(x - 5, y - 6, 4, WHITE)
        pyxel.circ(x - 6, y - 7, 2, WHITE)
        pyxel.pset(x + 5, y + 4, MAROON)
        pyxel.pset(x - 1, y + 6, MAROON)
        pyxel.pset(x + 2, y - 3, MAROON)

    def draw(self):
        t = self.app.time
        draw_day_bg(t, self.clouds, FLOWERS, TUFTS)
        # soft shadow on the grass
        pyxel.elli(96, 164, 48, 8, TEAL)
        # cone
        pyxel.tri(99, 134, 141, 134, 120, 174, MAROON)
        pyxel.tri(103, 136, 137, 136, 120, 168, BROWN)
        for k in range(3):
            pyxel.line(108 + k * 12, 137, 119 + k * 3, 160, MAROON)
        pyxel.line(104, 144, 136, 144, MAROON)
        pyxel.line(109, 154, 131, 154, MAROON)
        pyxel.rect(96, 130, 48, 6, MAROON)
        pyxel.rect(98, 131, 44, 3, BROWN)
        # scoops (bottom to top)
        for i, sc in enumerate(self.scoops):
            wob = -abs(math.sin(sc["wob"] * 30.0)) * 2.0 if sc["wob"] > 0.0 else 0.0
            self._draw_scoop(120.0, self._scoop_y(i) + wob, sc["col"])
        if self.falling is not None:
            self._draw_scoop(120.0, self.falling["y"], self.falling["col"])
        if len(self.scoops) >= self.STARS_NEEDED:
            # cherry on top plus a wafer stick
            pyxel.line(126, 44, 140, 30, BROWN)
            pyxel.line(127, 44, 141, 30, YELLOW)
            pyxel.line(120, 42, 122, 38, TEAL)
            pyxel.circ(120, 40, 5, MAROON)
            pyxel.circ(120, 40, 4, CRIMSON)
            pyxel.pset(118, 38, PINK)
            pyxel.tri(140, 78, 148, 62, 153, 66, BROWN)
            pyxel.tri(141, 76, 146, 66, 149, 68, YELLOW)
        self._draw_particles()
        if (self.idle_t > self.HINT_DELAY and self.party_t <= 0.0
                and self.falling is None and len(self.scoops) < self.STARS_NEEDED):
            self.draw_hand_hint(150.0, 112.0, t)
        draw_star_row(120.0, 14.0, self.STARS_NEEDED, self.stars, empty_col=NAVY, gap=12)


class PizzaActivity(Activity):
    """Tap to rain tasty toppings onto the pizza, then ding!"""

    STARS_NEEDED = 6
    PARTY_LEN = 2.2
    HINT_DELAY = 2.0
    DROP_TIME = 0.30
    CX, CY, R = 120.0, 116.0, 33.0
    TOPPINGS = ("tomato", "basil", "mushroom", "olive", "corn", "pepperoni")

    def setup(self):
        self.clouds = DEFAULT_CLOUDS
        self.pen = ZoomPen(pyxel, 0, 0, 1)
        self._new_round()
        self.idle_t = 0.0

    def _new_round(self):
        self.stars = 0
        self.note_i = 0
        self.party_t = 0.0
        self.placed = []
        self.falling = None

    def enter(self):
        self.idle_t = 0.0

    def _drop(self):
        if self.falling is not None or self.party_t > 0.0 or len(self.placed) >= self.STARS_NEEDED:
            return
        i = len(self.placed)
        kind = self.TOPPINGS[i]
        ang = self.rng.uniform(0.0, math.tau)
        rad = self.rng.uniform(5.0, 21.0)
        tx = self.CX + math.cos(ang) * rad
        ty = self.CY + math.sin(ang) * rad
        self.falling = {"i": i, "kind": kind, "x": tx, "y": 24.0, "ty": ty, "t": 0.0}
        self.idle_t = 0.0
        self.play(3, SND_SWOOSH)
        self._ring(tx, 26.0, 4.0, 16.0, WHITE, 0.2)

    def _land(self):
        f = self.falling
        self.falling = None
        i = f["i"]
        self.placed.append({"kind": f["kind"], "x": f["x"], "y": f["ty"],
                            "ang": self.rng.uniform(0.0, math.tau)})
        self.stars = len(self.placed)
        self.note_i = self.stars
        self.play(2, SND_NOTE_BASE + i)
        self.play(3, SND_TOK)
        self._ring(f["x"], f["ty"], 6.0, 28.0, WHITE, 0.26)
        self._burst_all(f["x"], f["ty"], n=6, speed=44.0,
                        colors=(YELLOW, WHITE, PINK, MINT, CRIMSON))
        self._hearts(f["x"], f["ty"] - 16.0, n=1)
        if self.stars >= self.STARS_NEEDED:
            self._start_party()

    def _start_party(self):
        self.party_t = self.PARTY_LEN
        self.stars = self.STARS_NEEDED
        self._confetti(38)
        self._hearts(120.0, 76.0, n=4)
        self._ring(self.CX, self.CY, 12.0, 104.0, YELLOW, 0.5)
        self.play(3, SND_CLEAN)
        self.queue(0.10, 3, SND_BELL)
        self.queue(0.34, 3, SND_FANFARE)

    def update(self, dt, inp):
        if self.party_t > 0.0:
            self.party_t = max(0.0, self.party_t - dt)
            self.idle_t = 0.0
            if inp.pressed:
                self._ring(inp.px, inp.py, 4.0, 24.0, WHITE, 0.28)
                self._burst_all(inp.px, inp.py, n=6, speed=48.0)
                self.play(3, SND_POP)
            elif inp.any_pressed:
                self._burst_all(120.0 + self.rng.uniform(-50.0, 50.0),
                                100.0 + self.rng.uniform(-24.0, 24.0), n=6, speed=48.0)
                self.play(2, SND_NOTE_BASE + (self.note_i % 8))
                self.note_i += 1
            if self.party_t == 0.0:
                self._new_round()
                self.play(3, SND_POP)
                self._ring(120.0, 130.0, 8.0, 46.0, WHITE, 0.3)
            self._update_particles(dt)
            return
        if self.falling is not None:
            f = self.falling
            f["t"] += dt
            u = min(1.0, f["t"] / self.DROP_TIME)
            f["y"] = lerp(24.0, f["ty"], u * u)
            if u >= 1.0:
                self._land()
            elif inp.pressed or inp.any_pressed:
                self._ring(inp.px, inp.py, 3.0, 14.0, WHITE, 0.2)
                self.idle_t = 0.0
        elif inp.pressed or inp.any_pressed:
            self._drop()
        if inp.pressed or inp.held or inp.any_pressed:
            self.idle_t = 0.0
        else:
            self.idle_t += dt
        self._update_particles(dt)

    def _draw_topping(self, kind, x, y):
        g = self.pen
        if kind == "tomato":
            g.circ(x, y, 5.6, MAROON)
            g.circ(x, y, 4.8, CRIMSON)
            g.circ(x - 1.4, y - 1.4, 1.3, PINK)
            for dx, dy in ((-1.2, 1.2), (1.6, 0.6), (0.2, -1.8)):
                g.pset(x + dx, y + dy, YELLOW)
        elif kind == "basil":
            g.elli(x - 5.0, y - 3.2, 10.0, 6.4, TEAL)
            g.elli(x - 4.0, y - 2.6, 8.0, 5.2, MINT)
            g.line(x - 3.0, y + 0.8, x + 3.0, y - 1.4, TEAL)
            g.pset(x - 1.8, y - 1.2, WHITE)
        elif kind == "mushroom":
            g.elli(x - 6.0, y - 4.0, 12.0, 7.0, MAROON)
            g.elli(x - 5.0, y - 3.4, 10.0, 5.6, LGRAY)
            g.rect(x - 1.6, y - 0.6, 3.2, 5.6, CREAM)
            g.rect(x - 1.6, y - 0.6, 3.2, 1.0, BROWN)
            g.pset(x - 2.2, y - 2.2, BROWN)
            g.pset(x + 2.0, y - 2.4, BROWN)
        elif kind == "olive":
            g.circ(x, y, 4.2, NAVY)
            g.circ(x, y, 2.6, LGRAY)
            g.circ(x, y, 1.2, CRIMSON)
            g.circ(x + 0.8, y - 0.8, 0.5, WHITE)
        elif kind == "corn":
            g.circ(x - 2.4, y + 0.4, 2.8, YELLOW)
            g.circ(x + 2.2, y - 0.6, 2.8, YELLOW)
            g.circ(x + 0.2, y + 1.8, 2.8, YELLOW)
            g.pset(x - 2.6, y - 0.2, WHITE)
            g.pset(x + 1.4, y - 1.2, WHITE)
        else:  # pepperoni
            g.circ(x, y, 5.6, MAROON)
            g.circ(x, y, 4.6, CRIMSON)
            for dx, dy in ((-1.6, -1.2), (1.4, 0.8), (-0.4, 1.8)):
                g.pset(x + dx, y + dy, MAROON)
            g.pset(x - 1.8, y - 1.8, PINK)

    def draw(self):
        t = self.app.time
        draw_day_bg(t, self.clouds, FLOWERS, TUFTS)
        # wooden table
        pyxel.rect(0, 146, WIDTH, 34, MAROON)
        pyxel.rect(0, 146, WIDTH, 3, BROWN)
        for lx in range(0, WIDTH, 24):
            pyxel.line(lx, 150, lx + 6, 180, NAVY)
        # pizza board
        pyxel.elli(76, 150, 88, 10, NAVY)
        pyxel.elli(78, 152, 84, 6, BROWN)
        # pizza: crust, sauce, cheese
        pyxel.circ(int(self.CX), int(self.CY), int(self.R) + 6, BROWN)
        pyxel.circ(int(self.CX), int(self.CY), int(self.R) + 3, YELLOW)
        pyxel.circ(int(self.CX), int(self.CY), int(self.R), CRIMSON)
        pyxel.circ(int(self.CX), int(self.CY), int(self.R) - 4, CREAM)
        # cheese patches + crust freckles
        for dx, dy, rx, ry in ((-16, -10, 12, 7), (12, 6, 14, 8), (-6, 16, 10, 6)):
            pyxel.elli(int(self.CX + dx - rx / 2), int(self.CY + dy - ry / 2), rx, ry, YELLOW)
        pyxel.circ(int(self.CX - 22), int(self.CY - 22), 3, CREAM)
        pyxel.circ(int(self.CX + 24), int(self.CY - 16), 3, CREAM)
        pyxel.circ(int(self.CX + 16), int(self.CY + 24), 3, CREAM)
        # placed toppings
        for pt in self.placed:
            self._draw_topping(pt["kind"], pt["x"], pt["y"])
        if self.falling is not None:
            f = self.falling
            self._draw_topping(f["kind"], f["x"], f["y"])
        self._draw_particles()
        if (self.idle_t > self.HINT_DELAY and self.party_t <= 0.0
                and self.falling is None and self.stars < self.STARS_NEEDED):
            self.draw_hand_hint(166.0, 108.0, t)
        draw_star_row(120.0, 14.0, self.STARS_NEEDED, self.stars, empty_col=NAVY, gap=10)


class BowlingActivity(Activity):
    """Tap to roll the ball down the little lane and knock the pins over."""

    STARS_NEEDED = 5
    PARTY_LEN = 2.2
    HINT_DELAY = 2.2
    ROLL_TIME = 0.42
    HIT_TIME = 0.85
    LANE_TOP, LANE_BOT = 84.0, 176.0
    LANE_W_TOP, LANE_W_BOT = 34.0, 70.0
    PINS = (
        (102.0, 95.0, 0.78), (120.0, 92.0, 0.78), (138.0, 95.0, 0.78),
        (111.0, 103.0, 0.88), (129.0, 103.0, 0.88),
        (120.0, 112.0, 1.0),
    )

    def setup(self):
        self.idle_t = 0.0
        self._new_round()

    def _new_round(self):
        self.stars = 0
        self.note_i = 0
        self.party_t = 0.0
        self._reset_pins()
        self.idle_t = 0.0

    def _reset_pins(self):
        self.state = "ready"
        self.t = 0.0
        self.aim = 0.0
        self.ball_x = 120.0
        self.ball_y = 160.0
        self.pins = []
        for hx, hy, sc in self.PINS:
            self.pins.append({"hx": hx, "hy": hy, "sc": sc,
                              "x": hx, "y": hy, "vx": 0.0, "vy": 0.0,
                              "down": False, "dir": 1})

    def enter(self):
        self.idle_t = 0.0

    def _roll(self):
        if self.state != "ready" or self.party_t > 0.0:
            return
        self.state = "roll"
        self.t = 0.0
        self.aim = self.rng.uniform(-8.0, 8.0)
        self.idle_t = 0.0
        self.play(3, SND_ROLL)
        self._ring(120.0, 166.0, 6.0, 22.0, WHITE, 0.2)

    def _hit(self):
        self.state = "hit"
        self.t = 0.0
        self.stars = min(self.STARS_NEEDED, self.stars + 1)
        self.note_i = self.stars
        self.play(2, SND_NOTE_BASE + ((self.stars - 1) % 8))
        self.play(3, SND_TOK)
        self.queue(0.08, 3, SND_BELL)
        self._ring(120.0, 102.0, 10.0, 54.0, WHITE, 0.3)
        self._burst_all(120.0, 102.0, n=10, speed=62.0,
                        colors=(WHITE, YELLOW, PINK, SLATE))
        self._hearts(120.0, 84.0, n=1)
        for p in self.pins:
            p["down"] = True
            p["x"], p["y"] = p["hx"], p["hy"]
            side = 0.0 if abs(p["hx"] - 120.0) < 1.0 else (1.0 if p["hx"] > 120.0 else -1.0)
            p["vx"] = side * self.rng.uniform(34.0, 76.0) + self.rng.uniform(-16.0, 16.0)
            p["vy"] = -self.rng.uniform(46.0, 104.0)
            p["dir"] = 1 if p["vx"] >= 0.0 else -1
        if self.stars >= self.STARS_NEEDED:
            self._start_party()

    def _start_party(self):
        self.party_t = self.PARTY_LEN
        self.stars = self.STARS_NEEDED
        self._confetti(38)
        self._hearts(120.0, 88.0, n=4)
        self._ring(120.0, 104.0, 12.0, 104.0, YELLOW, 0.5)
        self.queue(0.05, 3, SND_CLEAN)
        self.queue(0.32, 3, SND_FANFARE)

    def _update_pins(self, dt):
        for p in self.pins:
            if not p["down"]:
                continue
            p["vy"] += 300.0 * dt
            p["x"] += p["vx"] * dt
            p["y"] += p["vy"] * dt
            if p["y"] > 152.0:
                p["y"] = 152.0
                p["vy"] = 0.0
                p["vx"] *= 0.55
            p["x"] = clamp(p["x"], 28.0, 212.0)

    def update(self, dt, inp):
        self._update_pins(dt)
        if self.party_t > 0.0:
            self.party_t = max(0.0, self.party_t - dt)
            self.idle_t = 0.0
            if inp.pressed:
                self._ring(inp.px, inp.py, 4.0, 24.0, WHITE, 0.28)
                self._burst_all(inp.px, inp.py, n=6, speed=48.0)
                self.play(3, SND_POP)
            elif inp.any_pressed:
                self._burst_all(120.0 + self.rng.uniform(-50.0, 50.0),
                                100.0 + self.rng.uniform(-20.0, 20.0), n=6, speed=48.0)
                self.play(2, SND_NOTE_BASE + (self.note_i % 8))
                self.note_i += 1
            if self.party_t == 0.0:
                self._new_round()
                self.play(3, SND_POP)
                self._ring(120.0, 104.0, 8.0, 46.0, WHITE, 0.3)
            self._update_particles(dt)
            return
        if self.state == "roll":
            self.t += dt
            u = min(1.0, self.t / self.ROLL_TIME)
            self.ball_y = lerp(160.0, 108.0, u)
            self.ball_x = 120.0 + self.aim * u
            if u >= 1.0:
                self._hit()
        elif self.state == "hit":
            self.t += dt
            if self.t >= self.HIT_TIME:
                self._reset_pins()
                self._ring(120.0, 100.0, 6.0, 30.0, WHITE, 0.25)
        else:
            if inp.pressed or inp.any_pressed:
                self._roll()
        if inp.pressed or inp.held or inp.any_pressed:
            self.idle_t = 0.0
        else:
            self.idle_t += dt
        self._update_particles(dt)

    def _draw_pin(self, x, y, sc, down, d=1):
        x, y = int(round(x)), int(round(y))
        if not down:
            pyxel.elli(x - int(6 * sc), y - 1, int(12 * sc), 4, TEAL)
            pyxel.circ(x, y - int(8 * sc), int(round(3.6 * sc)) + 1, NAVY)
            pyxel.elli(x - int(round(4.4 * sc)) - 1, y - int(round(8 * sc)) - 1,
                       int(round(8.8 * sc)) + 2, int(round(13 * sc)) + 2, NAVY)
            pyxel.circ(x, y - int(8 * sc), int(round(3.6 * sc)), WHITE)
            pyxel.elli(x - int(round(3.8 * sc)), y - int(round(7.6 * sc)),
                       int(round(7.6 * sc)), int(round(11 * sc)), WHITE)
            pyxel.rect(x - int(round(2.6 * sc)), y - int(round(8 * sc)),
                       int(round(5.2 * sc)), max(1, int(round(1.6 * sc))), CRIMSON)
            pyxel.pset(x - int(round(2 * sc)), y - int(round(11 * sc)), LGRAY)
        else:
            pyxel.elli(x - int(9 * sc), y - int(3 * sc), int(18 * sc), int(7 * sc), NAVY)
            pyxel.elli(x - int(8 * sc), y - int(2 * sc), int(16 * sc), int(5 * sc), WHITE)
            hx = x + d * int(8 * sc)
            pyxel.circ(hx, y, int(round(3.2 * sc)) + 1, NAVY)
            pyxel.circ(hx, y, int(round(3.2 * sc)), WHITE)
            pyxel.rect(x - int(2 * sc), y - int(2 * sc), max(1, int(3 * sc)), 2, CRIMSON)

    def draw(self):
        t = self.app.time
        # clear the whole frame first (knocked pins must not leave trails on
        # the carpet beside the lane)
        pyxel.rect(0, 0, WIDTH, HEIGHT, CREAM)
        # bowling hall wall with soft lights
        pyxel.rect(0, 0, WIDTH, 84, NAVY)
        for k in range(7):
            lx = 20 + k * 34
            pyxel.circ(lx, 66, 3, YELLOW if (self.frame // 10 + k) % 2 == 0 else BROWN)
            pyxel.circ(lx, 66, 1, WHITE)
        for k in range(9):
            pyxel.pset(14 + k * 26, 76, PURPLE)
        # lane: dark gutters then wood, widening toward the bottom
        for y in range(84, 180, 4):
            u = (y - self.LANE_TOP) / (self.LANE_BOT - self.LANE_TOP)
            half = lerp(self.LANE_W_TOP, self.LANE_W_BOT, u) * 0.5
            pyxel.rect(int(120 - half) - 8, y, int(half * 2) + 16, 4, NAVY)
            col = CREAM if (y // 4) % 2 == 0 else YELLOW
            pyxel.rect(int(120 - half), y, int(half * 2), 4, BROWN if col == CREAM else BROWN)
            pyxel.rect(int(120 - half) + 2, y, int(half * 2) - 4, 2, CREAM)
            pyxel.rect(int(120 - half) - 6, y, 3, 4, SLATE)
            pyxel.rect(int(120 + half) + 3, y, 3, 4, SLATE)
        # lane dots and foul line
        for dx in (-16, 0, 16):
            pyxel.circ(120 + dx, 134, 2, MINT)
        pyxel.line(84, 170, 156, 170, CRIMSON)
        # pins sorted back to front so closer pines overlap nicely
        for p in sorted(self.pins, key=lambda q: (q["y"] if q["down"] else 0.0)):
            if p["down"] and p["y"] > 146.0:
                continue
            self._draw_pin(p["x"], p["y"], p["sc"], p["down"], p["dir"])
        for p in self.pins:
            if p["down"] and p["y"] > 146.0:
                self._draw_pin(p["x"], p["y"], p["sc"], True, p["dir"])
        # ball
        bx, by = int(round(self.ball_x)), int(round(self.ball_y))
        if self.state == "roll":
            pyxel.elli(bx - 7, by + 6, 14, 4, MAROON)
            pyxel.circ(bx, by + 10, 5, SLATE)
        pyxel.circ(bx, by, 8, NAVY)
        pyxel.circ(bx, by, 7, PURPLE)
        pyxel.circ(bx - 3, by - 3, 2, PINK)
        pyxel.pset(bx + 1, by - 3, NAVY)
        pyxel.pset(bx + 4, by - 1, NAVY)
        pyxel.pset(bx + 2, by + 2, NAVY)
        self._draw_particles()
        if (self.idle_t > self.HINT_DELAY and self.party_t <= 0.0
                and self.state == "ready"):
            self.draw_hand_hint(146.0, 148.0, t)
        draw_star_row(120.0, 14.0, self.STARS_NEEDED, self.stars, empty_col=SLATE, gap=12)


class DominoActivity(Activity):
    """Tap once and watch twelve colourful dominoes topple in a wave."""

    STARS_NEEDED = 5
    PARTY_LEN = 2.2
    HINT_DELAY = 2.0
    N = 12
    STEP = 0.085
    FALL_T = 0.12
    REST_T = 0.5
    X0, DX = 29.0, 16.5
    COLS = (CRIMSON, YELLOW, MINT, SLATE, PURPLE, BROWN)

    def setup(self):
        self.clouds = DEFAULT_CLOUDS
        self.xs = [self.X0 + i * self.DX for i in range(self.N)]
        self.ys = [139.0 - math.sin(i / float(self.N - 1) * math.pi) * 8.0
                   for i in range(self.N)]
        self._new_round()
        self.idle_t = 0.0

    def _new_round(self):
        self.stars = 0
        self.note_i = 0
        self.party_t = 0.0
        self.wave = -1.0
        self.rest_t = 0.0
        self.awarded = False

    def enter(self):
        self.idle_t = 0.0

    def _tip(self):
        if self.party_t > 0.0 or self.wave >= 0.0 or self.rest_t > 0.0:
            return
        self.wave = 0.0
        self.awarded = False
        self.idle_t = 0.0
        self.play(3, SND_TOK)
        self._ring(self.xs[0], self.ys[0] - 14.0, 4.0, 18.0, WHITE, 0.2)

    def _start_party(self):
        self.party_t = self.PARTY_LEN
        self.stars = self.STARS_NEEDED
        self._confetti(38)
        self._hearts(120.0, 92.0, n=4)
        self._ring(120.0, 112.0, 12.0, 108.0, YELLOW, 0.5)
        self.queue(0.05, 3, SND_CLEAN)
        self.queue(0.32, 3, SND_FANFARE)

    def update(self, dt, inp):
        if self.party_t > 0.0:
            self.party_t = max(0.0, self.party_t - dt)
            self.idle_t = 0.0
            if inp.pressed:
                self._ring(inp.px, inp.py, 4.0, 24.0, WHITE, 0.28)
                self._burst_all(inp.px, inp.py, n=6, speed=48.0)
                self.play(3, SND_POP)
            elif inp.any_pressed:
                self._burst_all(120.0 + self.rng.uniform(-50.0, 50.0),
                                96.0 + self.rng.uniform(-24.0, 20.0), n=6, speed=48.0)
                self.play(2, SND_NOTE_BASE + (self.note_i % 8))
                self.note_i += 1
            if self.party_t == 0.0:
                self._new_round()
                self.play(3, SND_POP)
                self._ring(120.0, 120.0, 8.0, 50.0, WHITE, 0.3)
            self._update_particles(dt)
            return
        if self.rest_t > 0.0:
            self.rest_t = max(0.0, self.rest_t - dt)
            if self.rest_t == 0.0:
                self.wave = -1.0
                self.awarded = False
                self.play(3, SND_POP)
                for i in (0, self.N - 1):
                    self._ring(self.xs[i], self.ys[i] - 14.0, 4.0, 18.0, WHITE, 0.22)
            if inp.pressed:
                self._ring(inp.px, inp.py, 3.0, 12.0, WHITE, 0.2)
                self.play(3, SND_POP)
        elif self.wave >= 0.0:
            self.wave += dt
            if inp.pressed:
                self._ring(inp.px, inp.py, 3.0, 12.0, WHITE, 0.2)
            if (not self.awarded
                    and self.wave >= (self.N - 1) * self.STEP + self.FALL_T):
                self.awarded = True
                self.stars = min(self.STARS_NEEDED, self.stars + 1)
                self.note_i = self.stars
                ex, ey = self.xs[-1], self.ys[-1]
                self.play(2, SND_NOTE_BASE + ((self.stars - 1) % 8))
                self.play(3, SND_SPARKLE)
                self._ring(ex, ey - 8.0, 6.0, 36.0, WHITE, 0.3)
                self._burst_all(ex, ey - 10.0, n=8, speed=52.0,
                                colors=(YELLOW, WHITE, PINK, MINT))
                self._hearts(ex - 8.0, ey - 26.0, n=2)
                if self.stars >= self.STARS_NEEDED:
                    self._start_party()
                else:
                    self.rest_t = self.REST_T
        else:
            if inp.pressed or inp.any_pressed:
                self._tip()
        if inp.pressed or inp.held or inp.any_pressed:
            self.idle_t = 0.0
        else:
            self.idle_t += dt
        self._update_particles(dt)

    def _tilt(self, i):
        if self.wave < 0.0:
            return 0.0
        return clamp((self.wave - i * self.STEP) / self.FALL_T, 0.0, 1.0)

    def _draw_domino(self, i):
        x = int(round(self.xs[i]))
        yb = int(round(self.ys[i]))
        col = self.COLS[i % len(self.COLS)]
        tilt = self._tilt(i)
        pyxel.elli(x - 7, yb - 1, 14, 4, TEAL)
        if tilt <= 0.001:
            pyxel.rect(x - 5, yb - 28, 10, 28, NAVY)
            pyxel.rect(x - 4, yb - 27, 8, 12, col)
            pyxel.rect(x - 4, yb - 14, 8, 12, CREAM)
            pyxel.line(x - 4, yb - 15, x + 3, yb - 15, NAVY)
            pyxel.pset(x - 2, yb - 23, WHITE)
            pyxel.pset(x + 2, yb - 20, WHITE)
            pyxel.pset(x - 2, yb - 9, NAVY)
            pyxel.pset(x + 2, yb - 9, NAVY)
            pyxel.pset(x, yb - 6, NAVY)
            pyxel.rect(x - 4, yb - 27, 2, 24, WHITE)
        else:
            for k in range(5):
                yy = yb - (k + 1) * 5
                shift = int(round(tilt * 21.0 * ((k + 1) / 5.0)))
                pyxel.rect(x - 5 + shift, yy, 10, 5, NAVY)
                if k >= 2:
                    pyxel.rect(x - 4 + shift, yy + 1, 8, 3, col)
                    pyxel.pset(x - 2 + shift, yy + 2, WHITE)
                    pyxel.pset(x + 2 + shift, yy + 2, WHITE)
                else:
                    pyxel.rect(x - 4 + shift, yy + 1, 8, 3, CREAM)
                    pyxel.pset(x - 2 + shift, yy + 2, NAVY)
                    pyxel.pset(x + 2 + shift, yy + 2, NAVY)

    def draw(self):
        t = self.app.time
        draw_day_bg(t, self.clouds, (), ())
        # flowers at the edges keep the meadow friendly
        for fx, fy, fc in ((12.0, 160.0, PINK), (226.0, 158.0, YELLOW), (206.0, 168.0, PINK)):
            pyxel.line(int(fx), int(fy), int(fx), int(fy) + 4, TEAL)
            pyxel.circ(int(fx), int(fy), 2, fc)
            pyxel.pset(int(fx), int(fy), YELLOW)
        for i in range(self.N):
            self._draw_domino(i)
        self._draw_particles()
        if (self.idle_t > self.HINT_DELAY and self.party_t <= 0.0
                and self.wave < 0.0 and self.rest_t <= 0.0):
            self.draw_hand_hint(self.xs[0] + 14.0, self.ys[0] - 34.0, t)
        draw_star_row(120.0, 14.0, self.STARS_NEEDED, self.stars, empty_col=NAVY, gap=12)


class FrogActivity(Activity):
    """Tap to help Kero hop across the lily pads to the lotus flower."""

    STARS_NEEDED = 5
    PARTY_LEN = 2.0
    HINT_DELAY = 2.0
    HOP_TIME = 0.36
    PADS = (
        (34.0, 154.0), (70.0, 138.0), (108.0, 150.0),
        (146.0, 134.0), (182.0, 146.0), (206.0, 118.0),
    )

    def setup(self):
        self.clouds = DEFAULT_CLOUDS
        self.kero = Creature(self, "kero", 34.0, 146.0, 11, 0.4)
        self.kero.move_t = 1e9
        self.kero.note_t = 1e9
        self.creatures = [self.kero]
        self.ripples = []
        self._new_round()
        self.idle_t = 0.0

    def _new_round(self):
        self.stars = 0
        self.note_i = 0
        self.party_t = 0.0
        self.pad_i = 0
        self.hop = None
        self.kero.happy = 0.0
        self.kero.z = 0.0
        sx, sy = self._seat(0)
        self.kero.x, self.kero.y = sx, sy
        self.kero.tx, self.kero.ty = sx, sy

    def enter(self):
        self.idle_t = 0.0

    def _seat(self, i):
        x, y = self.PADS[i]
        return x, y - 8.0

    def _hop(self):
        if self.hop is not None or self.party_t > 0.0 or self.pad_i >= len(self.PADS) - 1:
            return
        self.hop = {"t": 0.0, "from": self.pad_i, "to": self.pad_i + 1}
        self.idle_t = 0.0
        self.play(3, SND_BOING)

    def _land(self, i):
        x, y = self.PADS[i]
        self.pad_i = i
        self.stars = min(self.STARS_NEEDED, i)
        self.note_i = self.stars
        self.kero.happy = 1.0
        self.kero.sq = min(1.25, self.kero.sq + 0.5)
        self.kero.sq_v = 0.0
        self.play(3, SND_SPLASH)
        self.play(2, SND_NOTE_BASE + ((self.stars - 1) % 8))
        self._ring(x, y, 4.0, 32.0, SLATE, 0.3)
        self._ring(x, y, 2.0, 22.0, WHITE, 0.26)
        self._burst_all(x, y - 6.0, n=7, speed=50.0,
                        colors=(MINT, WHITE, SLATE, YELLOW))
        self._hearts(x, y - 26.0, n=1)
        if i >= len(self.PADS) - 1:
            self._start_party()

    def _start_party(self):
        self.party_t = self.PARTY_LEN
        self.stars = self.STARS_NEEDED
        self._confetti(36)
        self._hearts(206.0, 94.0, n=4)
        self._ring(206.0, 118.0, 8.0, 76.0, YELLOW, 0.5)
        self.queue(0.05, 3, SND_CLEAN)
        self.queue(0.32, 3, SND_FANFARE)
        self.kero.happy = 2.2

    def update(self, dt, inp):
        self.kero.update(dt)
        if self.party_t > 0.0:
            self.party_t = max(0.0, self.party_t - dt)
            self.idle_t = 0.0
            if inp.pressed:
                self._ring(inp.px, inp.py, 4.0, 24.0, WHITE, 0.28)
                self._burst_all(inp.px, inp.py, n=6, speed=48.0)
                self.play(3, SND_POP)
            elif inp.any_pressed:
                self._burst_all(120.0 + self.rng.uniform(-50.0, 50.0),
                                110.0 + self.rng.uniform(-24.0, 24.0), n=6, speed=48.0)
                self.play(2, SND_NOTE_BASE + (self.note_i % 8))
                self.note_i += 1
            sx, sy = self._seat(self.pad_i)
            self.kero.x, self.kero.y = sx, sy
            self.kero.tx, self.kero.ty = sx, sy
            self.kero.z = abs(math.sin(self.app.time * 9.0)) * 18.0
            self.kero.vz = 0.0
            if self.party_t == 0.0:
                self._new_round()
                self.play(3, SND_POP)
                sx0, sy0 = self._seat(0)
                self._ring(sx0, sy0 + 8.0, 6.0, 34.0, WHITE, 0.3)
            self._update_particles(dt)
            return
        if self.hop is not None:
            h = self.hop
            h["t"] += dt
            u = min(1.0, h["t"] / self.HOP_TIME)
            x0, y0 = self._seat(h["from"])
            x1, y1 = self._seat(h["to"])
            x = lerp(x0, x1, u)
            y = lerp(y0, y1, u) - math.sin(math.pi * u) * 30.0
            self.kero.x, self.kero.y = x, y
            self.kero.tx, self.kero.ty = x, y
            self.kero.z = 0.0
            if inp.pressed or inp.any_pressed:
                self._ring(inp.px, inp.py, 3.0, 14.0, WHITE, 0.2)
                self.idle_t = 0.0
            if u >= 1.0:
                self.hop = None
                self._land(h["to"])
        else:
            if inp.pressed or inp.any_pressed:
                if self.pad_i >= len(self.PADS) - 1:
                    self._burst_all(206.0, 100.0, n=5, speed=40.0)
                    self.play(3, SND_SPARKLE)
                else:
                    self._hop()
            sx, sy = self._seat(self.pad_i)
            self.kero.x, self.kero.y = sx, sy
            self.kero.tx, self.kero.ty = sx, sy
            self.kero.z = 0.0
            self.kero.vz = 0.0
        if inp.pressed or inp.held or inp.any_pressed:
            self.idle_t = 0.0
        else:
            self.idle_t += dt
        self._update_particles(dt)

    def _draw_pad(self, i, t):
        x, y = self.PADS[i]
        xi, yi = int(x), int(y)
        bob = math.sin(t * 2.0 + i * 1.1) * 1.2
        yb = int(round(y + bob))
        pyxel.elli(xi - 16, yi + 2, 32, 8, NAVY)
        pyxel.elli(xi - 17, yb - 5, 34, 11, TEAL)
        pyxel.elli(xi - 15, yb - 4, 30, 8, MINT)
        pyxel.tri(xi + 5, yb, xi + 15, yb - 4, xi + 16, yb + 3, TEAL)
        pyxel.pset(xi - 7, yb - 3, WHITE)
        if i == len(self.PADS) - 1:
            pyxel.elli(xi - 14, yb - 12, 9, 6, CRIMSON)
            pyxel.elli(xi - 8, yb - 14, 8, 6, PINK)
            pyxel.elli(xi - 2, yb - 12, 9, 6, PINK)
            pyxel.circ(xi - 1, yb - 9, 3, YELLOW)
            pyxel.pset(xi - 2, yb - 10, WHITE)

    def draw(self):
        t = self.app.time
        pyxel.rect(0, 0, WIDTH, HEIGHT, SLATE)
        pyxel.circ(208, 28, 13, YELLOW)
        pyxel.circ(203, 23, 4, CREAM)
        for cx0, cy0, sc, sp in self.clouds[:3]:
            cx = (cx0 + t * sp * 2.0) % (WIDTH + 70.0) - 35.0
            _cloud(cx, cy0 * 0.6 + 10.0, sc * 0.75, WHITE)
        # far hills and the pond
        pyxel.elli(-40, 78, 180, 44, TEAL)
        pyxel.elli(110, 80, 180, 42, TEAL)
        pyxel.elli(-20, 86, 150, 32, MINT)
        pyxel.elli(130, 88, 140, 28, MINT)
        pyxel.rect(0, 100, WIDTH, 80, TEAL)
        pyxel.rect(0, 100, WIDTH, 2, NAVY)
        for k in range(6):
            wy = 110 + k * 12
            for j in range(3):
                wx = int((j * 90 + k * 31 + math.sin(t * 0.9 + k + j) * 12) % 220) + 6
                pyxel.line(wx, wy, wx + 16, wy, NAVY)
                pyxel.line(wx + 4, wy + 1, wx + 14, wy + 1, SLATE)
        # reeds on the banks
        for rx, rh in ((14, 26), (22, 20), (228, 24), (220, 18)):
            pyxel.line(rx, 172, rx + 2, 172 - rh, TEAL)
            pyxel.elli(rx, 162 - rh, 5, 10, MAROON)
        # pads
        for i in range(len(self.PADS)):
            self._draw_pad(i, t)
        # dragonfly
        dx = 104.0 + math.sin(t * 0.8) * 44.0
        dy = 58.0 + math.sin(t * 2.1) * 8.0
        pyxel.line(int(dx), int(dy), int(dx) + 5, int(dy) - 1, NAVY)
        pyxel.rect(int(dx) + 1, int(dy) - 3, 3, 2, WHITE)
        pyxel.rect(int(dx) + 1, int(dy) + 1, 3, 2, SLATE)
        # Kero on the current pad
        pyxel.elli(int(self.kero.x) - 10, int(self.kero.y) + 9, 20, 5, TEAL)
        self.kero.draw(TEAL, shadow=False)
        self._draw_particles()
        if (self.idle_t > self.HINT_DELAY and self.party_t <= 0.0
                and self.hop is None and self.pad_i < len(self.PADS) - 1):
            nx, ny = self.PADS[self.pad_i + 1]
            self.draw_hand_hint(nx, ny - 22.0, t)
        draw_star_row(120.0, 14.0, self.STARS_NEEDED, self.stars, empty_col=NAVY, gap=12)


class EggActivity(Activity):
    """Tap the three eggs in the nest and meet the baby friends inside."""

    STARS_NEEDED = 3
    PARTY_LEN = 2.0
    HINT_DELAY = 2.0
    CRACK_TIME = 0.32
    NEST_X, NEST_Y = 120.0, 138.0
    EGG_XS = (86.0, 120.0, 154.0)
    EGG_Y = 124.0
    EGG_COLS = (WHITE, MINT, YELLOW, PINK, SLATE, PURPLE)
    SPOT_COLS = (CRIMSON, BROWN, SLATE, MAROON)

    def setup(self):
        self.clouds = DEFAULT_CLOUDS
        self.pen = ZoomPen(pyxel, 0, 0, 1)
        self._new_round()
        self.idle_t = 0.0

    def _new_round(self):
        self.stars = 0
        self.note_i = 0
        self.party_t = 0.0
        self.cracked = 0
        kinds = self.rng.sample(SPECIES, 3)
        cols = self.rng.sample(self.EGG_COLS, 3)
        spots = self.rng.sample(self.SPOT_COLS, 3)
        self.eggs = []
        for i in range(3):
            self.eggs.append({
                "x": self.EGG_XS[i], "y": self.EGG_Y + (2.0 if i != 1 else 0.0),
                "col": cols[i], "spot": spots[i], "kind": kinds[i],
                "state": "whole", "t": 0.0, "baby": None,
                "ph": i * 1.7 + 0.3,
            })
        self.creatures = []
        self.idle_t = 0.0

    def enter(self):
        self.idle_t = 0.0

    def _next_whole(self):
        for egg in self.eggs:
            if egg["state"] == "whole":
                return egg
        return None

    def _egg_at(self, px, py):
        best, best_d = None, 1e9
        for egg in self.eggs:
            if egg["state"] != "whole":
                continue
            dx = abs(px - egg["x"])
            dy = abs(py - (egg["y"] - 1.0))
            if dx <= 20.0 and dy <= 24.0 and dx + dy < best_d:
                best, best_d = egg, dx + dy
        return best

    def _crack(self, egg):
        if egg is None or egg["state"] != "whole" or self.party_t > 0.0:
            return
        egg["state"] = "crack"
        egg["t"] = 0.0
        self.idle_t = 0.0
        self.play(3, SND_POP)
        self._ring(egg["x"], egg["y"], 6.0, 26.0, WHITE, 0.24)

    def _hatch(self, egg):
        egg["state"] = "hatched"
        egg["t"] = 0.0
        baby = Creature(self, egg["kind"], egg["x"], egg["y"] - 2.0, 11, egg["ph"])
        baby.move_t = 1e9
        baby.note_t = 1e9
        baby.tx, baby.ty = baby.x, baby.y
        baby.happy = 1.0
        baby.sq = 0.5
        baby.vz = 80.0
        egg["baby"] = baby
        self.creatures.append(baby)
        self.cracked = sum(1 for e in self.eggs if e["state"] == "hatched")
        self.stars = min(self.STARS_NEEDED, self.cracked)
        self.note_i = self.stars
        self.play(2, SND_NOTE_BASE + (self.stars - 1))
        self.play(3, SND_POP)
        self.queue(0.03, 3, VOICE[egg["kind"]])
        self._ring(egg["x"], egg["y"] - 4.0, 8.0, 40.0, WHITE, 0.3)
        self._burst_all(egg["x"], egg["y"] - 8.0, n=10, speed=58.0,
                        colors=(egg["col"], WHITE, YELLOW, PINK))
        self._hearts(egg["x"], egg["y"] - 30.0, n=2)
        if self.stars >= self.STARS_NEEDED:
            self._start_party()

    def _start_party(self):
        self.party_t = self.PARTY_LEN
        self.stars = self.STARS_NEEDED
        self._confetti(36)
        self._hearts(120.0, 88.0, n=4)
        self._ring(120.0, 122.0, 12.0, 104.0, YELLOW, 0.5)
        self.queue(0.05, 3, SND_CLEAN)
        self.queue(0.32, 3, SND_FANFARE)
        for egg in self.eggs:
            b = egg["baby"]
            if b is not None:
                b.happy = 2.2
                if b.z <= 0.3:
                    b.vz = 88.0

    def update(self, dt, inp):
        for i, egg in enumerate(self.eggs):
            b = egg["baby"]
            if b is not None:
                b.update(dt)
                b.x = egg["x"]
                b.y = egg["y"] - 2.0
                b.tx, b.ty = b.x, b.y
                if (self.party_t > 0.0 and b.z <= 0.05
                        and (self.frame + i * 5) % 16 == 0):
                    b.vz = 86.0
            if egg["state"] == "crack":
                egg["t"] += dt
                if egg["t"] >= self.CRACK_TIME:
                    self._hatch(egg)
        if self.party_t > 0.0:
            self.party_t = max(0.0, self.party_t - dt)
            self.idle_t = 0.0
            if inp.pressed:
                self._ring(inp.px, inp.py, 4.0, 24.0, WHITE, 0.28)
                self._burst_all(inp.px, inp.py, n=6, speed=48.0)
                self.play(3, SND_POP)
            elif inp.any_pressed:
                self._burst_all(120.0 + self.rng.uniform(-50.0, 50.0),
                                104.0 + self.rng.uniform(-20.0, 20.0), n=6, speed=48.0)
                self.play(2, SND_NOTE_BASE + (self.note_i % 8))
                self.note_i += 1
            if self.party_t == 0.0:
                self._new_round()
                self.play(3, SND_POP)
                self._ring(120.0, 132.0, 8.0, 46.0, WHITE, 0.3)
            self._update_particles(dt)
            return
        if inp.pressed:
            egg = self._egg_at(inp.px, inp.py) or self._next_whole()
            if egg is not None:
                self._crack(egg)
            else:
                self._ring(inp.px, inp.py, 3.0, 14.0, WHITE, 0.22)
                self.play(3, SND_POP)
        elif inp.any_pressed:
            egg = self._next_whole()
            if egg is not None:
                self._crack(egg)
            else:
                self._burst_all(120.0, 108.0, n=5, speed=40.0)
                self.play(2, SND_NOTE_BASE + (self.note_i % 8))
                self.play(3, SND_SPARKLE)
        if inp.pressed or inp.held or inp.any_pressed:
            self.idle_t = 0.0
        else:
            self.idle_t += dt
        self._update_particles(dt)

    def _draw_egg(self, egg, t):
        x = int(round(egg["x"]))
        y = int(round(egg["y"]))
        col = egg["col"]
        if egg["state"] == "crack":
            u = clamp(egg["t"] / self.CRACK_TIME, 0.0, 1.0)
            x += int(round(math.sin(egg["t"] * 52.0) * (2.0 + 2.0 * u)))
            pyxel.elli(x - 12, y - 16, 24, 32, NAVY)
            pyxel.elli(x - 10, y - 14, 20, 28, col)
            pyxel.elli(x - 7, y - 11, 6, 9, WHITE)
            for dx, dy in ((-4, 2), (4, -3), (1, 7)):
                pyxel.circ(x + dx, y + dy, 2, egg["spot"])
            pts = ((-7, -12), (-2, -7), (-6, -2), (0, 2), (-3, 6), (2, 10))
            n = max(2, int(round(2 + u * 4)))
            for k in range(n - 1):
                pyxel.line(x + pts[k][0], y + pts[k][1],
                           x + pts[k + 1][0], y + pts[k + 1][1], NAVY)
        else:
            pyxel.elli(x - 12, y - 16, 24, 32, NAVY)
            pyxel.elli(x - 10, y - 14, 20, 28, col)
            pyxel.elli(x - 7, y - 11, 6, 9, WHITE)
            for dx, dy in ((-4, 2), (4, -3), (1, 7)):
                pyxel.circ(x + dx, y + dy, 2, egg["spot"])
            pyxel.pset(x - 5, y - 8, WHITE)
        if egg["state"] == "hatched":
            b = egg["baby"]
            if b is not None:
                b.draw(BROWN, shadow=False)
            # front half of the cracked shell hides the baby's feet
            pyxel.elli(x - 12, y + 1, 24, 13, NAVY)
            pyxel.elli(x - 10, y + 2, 20, 10, col)
            for k in range(4):
                px_ = x - 8 + k * 5
                pyxel.tri(px_, y + 2, px_ + 5, y + 2, px_ + 2, y - 1, col)
            pyxel.pset(x - 4, y + 7, egg["spot"])

    def draw(self):
        t = self.app.time
        draw_day_bg(t, self.clouds, FLOWERS, TUFTS)
        nx, ny = int(self.NEST_X), int(self.NEST_Y)
        # back of the nest
        pyxel.elli(nx - 52, ny - 10, 104, 34, MAROON)
        pyxel.elli(nx - 47, ny - 7, 94, 26, BROWN)
        for k in range(5):
            pyxel.line(nx - 40 + k * 18, ny - 8 + (k % 2) * 3, nx - 28 + k * 18, ny - 6, MAROON)
        # eggs and babies
        for egg in self.eggs:
            if egg["state"] != "hatched":
                self._draw_egg(egg, t)
        for egg in self.eggs:
            if egg["state"] == "hatched":
                self._draw_egg(egg, t)
        # front lip of the nest
        pyxel.elli(nx - 48, ny + 2, 96, 16, MAROON)
        pyxel.elli(nx - 44, ny + 3, 88, 11, BROWN)
        for k in range(8):
            lx = nx - 38 + k * 11
            pyxel.line(lx, ny + 4, lx + 4, ny + 11, MAROON)
            pyxel.line(lx + 4, ny + 3, lx + 9, ny + 9, CREAM)
        self._draw_particles()
        if self.idle_t > self.HINT_DELAY and self.party_t <= 0.0:
            egg = self._next_whole()
            if egg is not None:
                self.draw_hand_hint(egg["x"] + 18.0, egg["y"] - 10.0, t)
        draw_star_row(120.0, 14.0, self.STARS_NEEDED, self.stars, empty_col=NAVY, gap=12)


def draw_fish(cx, cy, col, flip=1, g=None):
    """A small cheery fish doodle (about 20px wide)."""
    g = pyxel if g is None else g
    cx, cy = int(round(cx)), int(round(cy))
    f = 1 if flip >= 0 else -1
    g.tri(cx - f * 11, cy - 5, cx - f * 11, cy + 5, cx - f * 4, cy, col)
    g.circ(cx, cy, 6, col)
    g.circ(cx - f * 1, cy - 2, 4, col)
    g.circ(cx + f * 3, cy - 1, 1, NAVY)
    g.pset(cx + f * 2, cy - 2, WHITE)
    g.line(cx - f * 1, cy - 6, cx + f * 1, cy - 9, col)
    g.pset(cx - f * 3, cy + 1, WHITE)


class TeethActivity(Activity):
    """Scrub the six yellow spots off a big smiling mouth with a toothbrush."""

    STARS_NEEDED = 6
    PARTY_LEN = 2.0
    HINT_DELAY = 2.2
    REACH = 14.0
    TEETH_XS = (96.0, 112.0, 128.0, 144.0)
    UPPER_Y = 89.0
    LOWER_Y = 119.0

    def setup(self):
        self.bubbles = []
        for _ in range(14):
            self.bubbles.append((self.rng.uniform(8.0, 232.0), self.rng.uniform(0.0, 180.0),
                                 self.rng.uniform(6.0, 14.0), self.rng.uniform(1.5, 3.2),
                                 self.rng.uniform(0.0, math.tau), self.rng.choice((2, 3, 4))))
        self._new_round()
        self.idle_t = 0.0

    def _slot_xy(self, k):
        x = self.TEETH_XS[k % 4]
        if k < 4:
            return x, self.UPPER_Y + 8.0
        return x, self.LOWER_Y + 7.0

    def _new_round(self):
        self.stars = 0
        self.note_i = 0
        self.party_t = 0.0
        self.spots = []
        for k in self.rng.sample(range(8), self.STARS_NEEDED):
            x, y = self._slot_xy(k)
            self.spots.append({"slot": k, "x": x, "y": y, "ph": self.rng.uniform(0.0, 6.0)})
        self.brush = (120.0, 120.0)
        self.brush_t = 0.0
        self.flash = None
        self.idle_t = 0.0

    def enter(self):
        self.idle_t = 0.0

    def _clean_spot(self, i):
        if self.party_t > 0.0 or not (0 <= i < len(self.spots)):
            return
        sp = self.spots.pop(i)
        self.stars = min(self.STARS_NEEDED, self.stars + 1)
        self.note_i = self.stars
        self.brush_t = 0.22
        self.idle_t = 0.0
        self.play(2, SND_NOTE_BASE + ((self.stars - 1) % 8))
        self.play(3, SND_SPARKLE)
        self.play(3, SND_POP)
        self._ring(sp["x"], sp["y"], 4.0, 26.0, WHITE, 0.28)
        self._burst_all(sp["x"], sp["y"], n=6, speed=44.0,
                        colors=(WHITE, MINT, YELLOW, SLATE))
        self._hearts(sp["x"], sp["y"] - 16.0, n=1)
        if self.stars >= self.STARS_NEEDED:
            self._start_party()

    def _try_clean(self, px, py):
        best, best_d = None, 1e9
        for i, sp in enumerate(self.spots):
            d = (px - sp["x"]) ** 2 + (py - sp["y"]) ** 2
            if d <= self.REACH ** 2 and d < best_d:
                best, best_d = i, d
        if best is not None:
            self._clean_spot(best)
        return best is not None

    def _start_party(self):
        self.party_t = self.PARTY_LEN
        self.stars = self.STARS_NEEDED
        self.spots = []
        self._confetti(38)
        self._hearts(120.0, 76.0, n=4)
        self._ring(120.0, 112.0, 12.0, 104.0, YELLOW, 0.5)
        self.play(3, SND_CLEAN)
        self.queue(0.3, 3, SND_FANFARE)

    def update(self, dt, inp):
        if self.brush_t > 0.0:
            self.brush_t = max(0.0, self.brush_t - dt)
        if self.flash is not None:
            self.flash["t"] -= dt
            if self.flash["t"] <= 0.0:
                self.flash = None
        if self.party_t > 0.0:
            self.party_t = max(0.0, self.party_t - dt)
            self.idle_t = 0.0
            if inp.pressed:
                self._ring(inp.px, inp.py, 4.0, 24.0, WHITE, 0.28)
                self._burst_all(inp.px, inp.py, n=6, speed=48.0)
                self.play(3, SND_POP)
            elif inp.any_pressed:
                self._burst_all(120.0 + self.rng.uniform(-50.0, 50.0),
                                96.0 + self.rng.uniform(-24.0, 20.0), n=6, speed=48.0)
                self.play(2, SND_NOTE_BASE + (self.note_i % 8))
                self.note_i += 1
            if self.party_t == 0.0:
                self._new_round()
                self.play(3, SND_POP)
                self._ring(120.0, 118.0, 8.0, 46.0, WHITE, 0.3)
            self._update_particles(dt)
            return
        if inp.pressed or inp.held:
            self.brush = (clamp(inp.px, 6.0, WIDTH - 6.0), clamp(inp.py, 6.0, HEIGHT - 6.0))
            self.brush_t = 0.2
            self.flash = None
            if inp.pressed and not self._try_clean(inp.px, inp.py):
                self._ring(inp.px, inp.py, 3.0, 13.0, WHITE, 0.2)
                self.play(3, SND_POP)
            elif inp.held and self.spots:
                self._try_clean(inp.px, inp.py)
        elif inp.any_pressed:
            if self.spots:
                i = self.rng.randrange(len(self.spots))
                sp = self.spots[i]
                self.brush = (sp["x"], sp["y"])
                self.flash = {"x": sp["x"], "y": sp["y"], "t": 0.26}
                self._clean_spot(i)
            else:
                self._burst_all(120.0, 108.0, n=5, speed=40.0)
                self.play(3, SND_SPARKLE)
        if inp.pressed or inp.held or inp.any_pressed:
            self.idle_t = 0.0
        else:
            self.idle_t += dt
        self._update_particles(dt)

    def _draw_brush(self, bx, by):
        bx, by = int(round(bx)), int(round(by))
        pyxel.circ(bx, by, 6, WHITE)
        pyxel.circb(bx, by, 6, SLATE)
        for dx, dy in ((-3, -2), (0, -3), (2, -1), (-2, 2)):
            pyxel.pset(bx + dx, by + dy, NAVY)
        pyxel.line(bx + 5, by + 5, bx + 18, by + 18, TEAL)
        pyxel.line(bx + 5, by + 4, bx + 18, by + 17, MINT)
        pyxel.circ(bx + 20, by + 20, 2, MINT)

    def draw(self):
        t = self.app.time
        pyxel.rect(0, 0, WIDTH, HEIGHT, SLATE)
        # floating toothpaste bubbles
        for x0, y0, sp, r, ph, size in self.bubbles:
            y = (y0 - t * sp * 9.0) % (HEIGHT + 24.0) - 12.0
            x = x0 + math.sin(t * 1.3 + ph) * 6.0
            draw_bubble(x, y, size, WHITE, hi=WHITE if size > 2 else SLATE)
        pyxel.rect(0, 162, WIDTH, 18, TEAL)
        pyxel.rect(0, 162, WIDTH, 2, MINT)
        # big friendly face
        pyxel.circ(120, 104, 55, BROWN)
        pyxel.circ(120, 104, 52, CREAM)
        for sx in (-1, 1):
            pyxel.circ(120 + sx * 22, 64, 5, NAVY)
            pyxel.circ(120 + sx * 23, 62, 2, WHITE)
            pyxel.circ(120 + sx * 37, 80, 4, PINK)
        # mouth
        pyxel.elli(68, 80, 104, 58, CRIMSON)
        pyxel.elli(72, 84, 96, 50, NAVY)
        pyxel.elli(94, 120, 52, 16, PINK)
        # teeth
        for k in range(8):
            x = int(self.TEETH_XS[k % 4])
            if k < 4:
                y, h = 88, 17
            else:
                y, h = 119, 13
            pyxel.rect(x - 7, y + 1, 14, h - 2, WHITE)
            pyxel.rect(x - 6, y, 12, h, WHITE)
            pyxel.rect(x - 7, y + h - 3, 14, 2, LGRAY)
        # yellow spots to brush away
        for sp in self.spots:
            x = int(sp["x"] + math.sin(t * 3.0 + sp["ph"]) * 1.2)
            y = int(sp["y"] + math.cos(t * 2.4 + sp["ph"]) * 0.8)
            pyxel.circ(x, y, 4, YELLOW)
            pyxel.circ(x - 1, y - 1, 2, CREAM)
            pyxel.pset(x + 2, y + 2, BROWN)
            pyxel.pset(x - 2, y + 1, BROWN)
        if self.party_t > 0.0:
            for k in range(8):
                ang = k * math.tau / 8.0 + t * 1.5
                sparkle(120 + math.cos(ang) * 44, 100 + math.sin(ang) * 28,
                        WHITE if k % 2 == 0 else YELLOW, 2)
                sparkle(120 + math.cos(ang + 0.4) * 30, 100 + math.sin(ang + 0.4) * 18,
                        WHITE, 1)
        if self.flash is not None:
            self._draw_brush(self.flash["x"], self.flash["y"])
        elif self.brush_t > 0.0 and self.party_t <= 0.0:
            self._draw_brush(self.brush[0], self.brush[1])
        self._draw_particles()
        if self.idle_t > self.HINT_DELAY and self.party_t <= 0.0 and self.spots:
            sp = self.spots[0]
            self.draw_hand_hint(sp["x"] + 13.0, sp["y"] + 2.0, t)
        draw_star_row(120.0, 14.0, self.STARS_NEEDED, self.stars, empty_col=NAVY, gap=10)


class FishingActivity(Activity):
    """Dock, rod and bobber: tap and a fish comes flying to the bucket."""

    STARS_NEEDED = 5
    PARTY_LEN = 2.0
    HINT_DELAY = 2.2
    CAST_TIME = 0.30
    WAIT_TIME = 0.38
    HUNT_TIME = 0.44
    ROD_TIP = (86.0, 74.0)
    BUCKET = (16.0, 100.0)
    POOL = (126.0, 212.0, 136.0, 156.0)
    FISH_COLS = (CRIMSON, BROWN, MINT, PURPLE, SLATE, PINK)

    def setup(self):
        self.clouds = DEFAULT_CLOUDS
        self.puni = Creature(self, "puni", 32.0, 102.0, 12, 0.4)
        self.puni.move_t = 1e9
        self.puni.note_t = 1e9
        self.creatures = [self.puni]
        self._new_round()
        self.idle_t = 0.0

    def _new_round(self):
        self.stars = 0
        self.note_i = 0
        self.party_t = 0.0
        self.state = "ready"
        self.t = 0.0
        self.fish_i = 0
        self.target = (150.0, 144.0)
        self.bobber = (self.ROD_TIP[0], self.ROD_TIP[1])
        self.fish = None
        self.idle_t = 0.0

    def enter(self):
        self.idle_t = 0.0

    def _cast(self):
        if self.state != "ready" or self.party_t > 0.0:
            return
        self.state = "cast"
        self.t = 0.0
        self.target = (self.rng.uniform(self.POOL[0], self.POOL[1]),
                       self.rng.uniform(self.POOL[2], self.POOL[3]))
        self.idle_t = 0.0
        self.play(3, SND_SWOOSH)

    def _start_hunt(self):
        self.state = "hunt"
        self.t = 0.0
        self.stars = min(self.STARS_NEEDED, self.stars + 1)
        self.note_i = self.stars
        col = self.FISH_COLS[(self.stars - 1) % len(self.FISH_COLS)]
        self.fish = {"col": col}
        tx, ty = self.target
        self.play(3, SND_SPLASH)
        self.play(2, SND_NOTE_BASE + ((self.stars - 1) % 8))
        self._ring(tx, ty, 4.0, 32.0, WHITE, 0.3)
        self._ring(tx, ty, 2.0, 22.0, SLATE, 0.28)
        self._burst_all(tx, ty - 2.0, n=8, speed=52.0,
                        colors=(WHITE, SLATE, col, YELLOW))
        self._hearts(tx, ty - 20.0, n=1)

    def _finish_hunt(self):
        self.fish = None
        self.state = "ready"
        self.bobber = (self.target[0], self.target[1])
        if self.stars >= self.STARS_NEEDED:
            self._start_party()
        else:
            self.play(3, SND_TOK)
            self._ring(self.BUCKET[0], self.BUCKET[1], 4.0, 20.0, WHITE, 0.24)

    def _start_party(self):
        self.party_t = self.PARTY_LEN
        self.stars = self.STARS_NEEDED
        self._confetti(36)
        self._hearts(self.BUCKET[0] + 6.0, self.BUCKET[1] - 18.0, n=3)
        self._ring(60.0, 122.0, 12.0, 96.0, YELLOW, 0.5)
        self.queue(0.05, 3, SND_CLEAN)
        self.queue(0.32, 3, SND_FANFARE)
        self.puni.happy = 2.2
        if self.puni.z <= 0.3:
            self.puni.vz = 78.0

    def update(self, dt, inp):
        self.puni.update(dt)
        self.puni.x, self.puni.y = 32.0, 102.0
        self.puni.tx, self.puni.ty = 32.0, 102.0
        if self.party_t > 0.0:
            self.party_t = max(0.0, self.party_t - dt)
            self.idle_t = 0.0
            if inp.pressed:
                self._ring(inp.px, inp.py, 4.0, 24.0, WHITE, 0.28)
                self._burst_all(inp.px, inp.py, n=6, speed=48.0)
                self.play(3, SND_POP)
            elif inp.any_pressed:
                self._burst_all(120.0 + self.rng.uniform(-50.0, 50.0),
                                110.0 + self.rng.uniform(-24.0, 20.0), n=6, speed=48.0)
                self.play(2, SND_NOTE_BASE + (self.note_i % 8))
                self.note_i += 1
            if self.party_t == 0.0:
                self._new_round()
                self.play(3, SND_POP)
                self._ring(120.0, 130.0, 8.0, 46.0, WHITE, 0.3)
            self._update_particles(dt)
            return
        if self.state == "cast":
            self.t += dt
            u = min(1.0, self.t / self.CAST_TIME)
            bx = lerp(self.ROD_TIP[0], self.target[0], u)
            by = lerp(self.ROD_TIP[1], self.target[1], u) - math.sin(math.pi * u) * 26.0
            self.bobber = (bx, by)
            if u >= 1.0:
                self.state = "wait"
                self.t = 0.0
                self.bobber = (self.target[0], self.target[1])
                self._ring(self.target[0], self.target[1], 3.0, 20.0, SLATE, 0.3)
                self.play(3, SND_WATER)
            elif inp.pressed or inp.any_pressed:
                self._ring(inp.px, inp.py, 3.0, 14.0, WHITE, 0.2)
                self.idle_t = 0.0
        elif self.state == "wait":
            self.t += dt
            if self.t >= self.WAIT_TIME:
                self._start_hunt()
            elif inp.pressed or inp.any_pressed:
                self._ring(inp.px, inp.py, 3.0, 14.0, WHITE, 0.2)
                self.idle_t = 0.0
        elif self.state == "hunt":
            self.t += dt
            if self.t >= self.HUNT_TIME:
                self._finish_hunt()
            elif inp.pressed or inp.any_pressed:
                self._ring(inp.px, inp.py, 3.0, 14.0, WHITE, 0.2)
                self.idle_t = 0.0
        else:
            if inp.pressed or inp.any_pressed:
                self._cast()
        if inp.pressed or inp.held or inp.any_pressed:
            self.idle_t = 0.0
        else:
            self.idle_t += dt
        self._update_particles(dt)

    def draw(self):
        t = self.app.time
        pyxel.rect(0, 0, WIDTH, HEIGHT, SLATE)
        pyxel.circ(208, 30, 13, YELLOW)
        pyxel.circ(203, 25, 4, CREAM)
        for cx0, cy0, sc, sp in self.clouds[:3]:
            cx = (cx0 + t * sp * 2.0) % (WIDTH + 70.0) - 35.0
            _cloud(cx, cy0 * 0.55 + 12.0, sc * 0.75, WHITE)
        pyxel.elli(-40, 78, 180, 44, TEAL)
        pyxel.elli(110, 80, 180, 42, TEAL)
        pyxel.elli(-20, 86, 150, 32, MINT)
        pyxel.elli(130, 88, 140, 28, MINT)
        # pond
        pyxel.rect(0, 114, WIDTH, 66, TEAL)
        pyxel.rect(0, 114, WIDTH, 2, NAVY)
        for k in range(6):
            wy = 122 + k * 10
            for j in range(3):
                wx = int((j * 86 + k * 29 + math.sin(t * 0.8 + k + j) * 10) % 214) + 6
                pyxel.line(wx, wy, wx + 16, wy, NAVY)
                pyxel.line(wx + 4, wy + 1, wx + 13, wy + 1, SLATE)
        # lily pads
        for lx, ly in ((196, 164), (146, 172)):
            pyxel.elli(lx - 12, ly - 4, 24, 8, NAVY)
            pyxel.elli(lx - 11, ly - 4, 22, 7, MINT)
            pyxel.tri(lx + 4, ly, lx + 10, ly - 3, lx + 11, ly + 2, TEAL)
        # wooden dock
        pyxel.rect(0, 112, 76, 8, MAROON)
        pyxel.rect(0, 112, 76, 3, BROWN)
        for dx in range(6, 76, 12):
            pyxel.line(dx, 116, dx, 119, NAVY)
        pyxel.rect(8, 120, 5, 16, MAROON)
        pyxel.rect(62, 120, 5, 16, MAROON)
        # bucket with peeking fish tails
        for k in range(min(self.stars, self.STARS_NEEDED)):
            fx = 8 + k * 4
            col = self.FISH_COLS[k]
            pyxel.tri(fx, 102, fx + 5, 102, fx + 2, 94, NAVY)
            pyxel.tri(fx + 1, 102, fx + 4, 102, fx + 2, 96, col)
        pyxel.tri(4, 102, 28, 102, 24, 121, MAROON)
        pyxel.tri(7, 104, 25, 104, 22, 118, BROWN)
        pyxel.rect(3, 101, 26, 4, NAVY)
        pyxel.rect(4, 102, 24, 2, BROWN)
        pyxel.line(7, 108, 25, 108, MAROON)
        pyxel.line(9, 113, 23, 113, MAROON)
        # Puni fishing
        pyxel.elli(18, 108, 28, 6, MAROON)
        self.puni.draw(MAROON, shadow=False)
        pyxel.line(44, 98, 86, 74, BROWN)
        pyxel.line(44, 99, 86, 75, MAROON)
        pyxel.circ(54, 98, 3, LGRAY)
        pyxel.circ(54, 98, 1, NAVY)
        # line and bobber
        bx, by = self.bobber
        if self.fish is not None:
            bx, by = self.target[0], self.target[1]
            pyxel.line(int(self.ROD_TIP[0]), int(self.ROD_TIP[1]), int(bx), int(by), LGRAY)
        else:
            pyxel.line(int(self.ROD_TIP[0]), int(self.ROD_TIP[1]), int(bx), int(by), LGRAY)
        if self.state in ("wait", "hunt"):
            rr = 5 + int(round((math.sin(t * 6.0) + 1.0) * 3.0))
            pyxel.circb(int(bx), int(by), rr, SLATE)
            pyxel.circb(int(bx), int(by), rr + 3, TEAL)
        if self.state == "hunt":
            u = clamp(self.t / self.HUNT_TIME, 0.0, 1.0)
            fx = lerp(self.target[0], self.BUCKET[0] + 6.0, u)
            fy = lerp(self.target[1], self.BUCKET[1], u) - math.sin(math.pi * u) * 46.0
            draw_fish(fx, fy, self.fish["col"], flip=-1)
        else:
            pyxel.circ(int(bx), int(by), 4, CRIMSON)
            pyxel.circ(int(bx), int(by), 4, WHITE)
            pyxel.circ(int(bx), int(by), 4, CRIMSON)
            pyxel.rect(int(bx) - 4, int(by) + 1, 9, 4, TEAL)
            pyxel.pset(int(bx) - 1, int(by) - 1, WHITE)
        self._draw_particles()
        if (self.idle_t > self.HINT_DELAY and self.party_t <= 0.0
                and self.state == "ready"):
            self.draw_hand_hint(124.0, 132.0, t)
        draw_star_row(120.0, 14.0, self.STARS_NEEDED, self.stars, empty_col=NAVY, gap=12)


class StarsActivity(Activity):
    """Tap the night sky to light a garland of five twinkling stars."""

    STARS_NEEDED = 5
    PARTY_LEN = 2.3
    HINT_DELAY = 2.2
    POINTS = ((54.0, 96.0), (87.0, 74.0), (120.0, 66.0), (153.0, 74.0), (186.0, 96.0))

    def setup(self):
        self.twinkles = []
        for _ in range(28):
            self.twinkles.append((self.rng.uniform(5.0, WIDTH - 5.0),
                                  self.rng.uniform(6.0, 124.0),
                                  self.rng.choice((WHITE, YELLOW, SLATE, LGRAY, PINK)),
                                  self.rng.uniform(0.0, math.tau)))
        self.puni = Creature(self, "puni", 38.0, 148.0, 11, 0.6)
        self.puni.move_t = 1e9
        self.puni.note_t = 1e9
        self.creatures = [self.puni]
        self._new_round()
        self.idle_t = 0.0

    def _new_round(self):
        self.stars = 0
        self.note_i = 0
        self.party_t = 0.0
        self.lit = 0
        self.star_t = [0.0] * self.STARS_NEEDED
        self.idle_t = 0.0

    def enter(self):
        self.idle_t = 0.0

    def _light(self):
        if self.party_t > 0.0 or self.lit >= self.STARS_NEEDED:
            return
        i = self.lit
        self.lit += 1
        self.star_t[i] = 0.45
        self.stars = self.lit
        self.note_i = self.lit
        self.idle_t = 0.0
        x, y = self.POINTS[i]
        self.play(2, SND_NOTE_BASE + i)
        self.play(3, SND_SPARKLE)
        self._ring(x, y, 4.0, 28.0, WHITE, 0.3)
        self._burst_all(x, y, n=6, speed=40.0, colors=(YELLOW, WHITE, SLATE, PINK))
        if self.lit >= self.STARS_NEEDED:
            self._start_party()

    def _start_party(self):
        self.party_t = self.PARTY_LEN
        self.stars = self.STARS_NEEDED
        self._confetti(28)
        self._hearts(120.0, 82.0, n=4)
        self._ring(120.0, 82.0, 12.0, 94.0, YELLOW, 0.55)
        self.queue(0.05, 3, SND_CLEAN)
        self.queue(0.32, 3, SND_FANFARE)
        self.puni.happy = 2.2
        if self.puni.z <= 0.3:
            self.puni.vz = 72.0

    def update(self, dt, inp):
        self.puni.update(dt)
        self.puni.x, self.puni.y = 38.0, 148.0
        self.puni.tx, self.puni.ty = 38.0, 148.0
        for i in range(self.STARS_NEEDED):
            if self.star_t[i] > 0.0:
                self.star_t[i] = max(0.0, self.star_t[i] - dt)
        if self.party_t > 0.0:
            self.party_t = max(0.0, self.party_t - dt)
            self.idle_t = 0.0
            u = clamp(1.0 - self.party_t / self.PARTY_LEN, 0.0, 1.0)
            sx = lerp(208.0, 40.0, u)
            sy = lerp(26.0, 76.0, u)
            self._emit("star", sx, sy, vx=self.rng.uniform(-6.0, 6.0),
                       vy=self.rng.uniform(-4.0, 6.0), life=0.45,
                       color=self.rng.choice((WHITE, YELLOW, SLATE)), size=1)
            if inp.pressed:
                self._ring(inp.px, inp.py, 4.0, 24.0, WHITE, 0.28)
                self._burst_all(inp.px, inp.py, n=6, speed=48.0)
                self.play(3, SND_POP)
            elif inp.any_pressed:
                self._burst_all(120.0 + self.rng.uniform(-50.0, 50.0),
                                84.0 + self.rng.uniform(-24.0, 20.0), n=6, speed=48.0)
                self.play(2, SND_NOTE_BASE + (self.note_i % 8))
                self.note_i += 1
            if self.party_t == 0.0:
                self.puni.happy = 0.0
                self._new_round()
                self.play(3, SND_POP)
                self._ring(120.0, 82.0, 8.0, 46.0, WHITE, 0.3)
            self._update_particles(dt)
            return
        if inp.pressed or inp.any_pressed:
            self._light()
        if inp.pressed or inp.held or inp.any_pressed:
            self.idle_t = 0.0
        else:
            self.idle_t += dt
        self._update_particles(dt)

    def draw(self):
        t = self.app.time
        pyxel.rect(0, 0, WIDTH, HEIGHT, NAVY)
        for x, y, col, ph in self.twinkles:
            if math.sin(t * 2.1 + ph) > 0.25:
                sparkle(x, y, col, 1)
            else:
                pyxel.pset(int(x), int(y), col)
        pyxel.circ(206, 32, 11, YELLOW)
        pyxel.circ(201, 28, 9, NAVY)
        # stars of the garland
        for i in range(self.lit - 1):
            pyxel.line(int(self.POINTS[i][0]), int(self.POINTS[i][1]),
                       int(self.POINTS[i + 1][0]), int(self.POINTS[i + 1][1]), SLATE)
        for i in range(self.STARS_NEEDED):
            x, y = self.POINTS[i]
            if i < self.lit:
                pulse = 0
                if self.star_t[i] > 0.0:
                    pulse = int(round(math.sin(self.star_t[i] * 22.0) * 2.0))
                draw_star(x, y, 6 + max(0, pulse), YELLOW, WHITE)
            else:
                pyxel.circb(int(x), int(y), 4, SLATE)
                pyxel.pset(int(x), int(y), SLATE)
        if self.party_t > 0.0:
            u = clamp(1.0 - self.party_t / self.PARTY_LEN, 0.0, 1.0)
            sx = lerp(208.0, 40.0, u)
            sy = lerp(26.0, 76.0, u)
            for k in range(1, 7):
                tx = sx + k * 5.5
                ty = sy - k * 2.2
                sparkle(tx, ty, WHITE if k % 2 == 0 else YELLOW, 1 if k > 3 else 2)
            draw_star(sx, sy, 7, WHITE, YELLOW)
        # sleepy hills and little Puni watching the sky
        pyxel.elli(-30, 138, 204, 54, TEAL)
        pyxel.elli(96, 142, 190, 50, TEAL)
        pyxel.elli(-20, 144, 140, 34, MINT)
        pyxel.elli(120, 146, 140, 30, MINT)
        for gx in range(10, WIDTH, 28):
            pyxel.line(gx, 172, gx - 2, 167, TEAL)
            pyxel.line(gx, 172, gx + 2, 167, TEAL)
        self.puni.draw(NAVY, shadow=False)
        for k in range(3):
            px_ = 64 + k * 5
            pyxel.pset(px_, 140 + (k % 2), YELLOW if (self.frame // 8 + k) % 2 == 0 else SLATE)
        self._draw_particles()
        if (self.idle_t > self.HINT_DELAY and self.party_t <= 0.0
                and self.lit < self.STARS_NEEDED):
            nx, ny = self.POINTS[self.lit]
            self.draw_hand_hint(nx + 13.0, ny + 4.0, t)
        draw_star_row(120.0, 14.0, self.STARS_NEEDED, self.stars, empty_col=PURPLE, gap=12)


class RainbowActivity(Activity):
    """Tap to paint a big rainbow, one bright band at a time."""

    STARS_NEEDED = 6
    PARTY_LEN = 2.4
    HINT_DELAY = 2.0
    COLORS = (CRIMSON, BROWN, YELLOW, MINT, SLATE, PURPLE)
    CX, CY = 120.0, 152.0
    R0, DR = 92.0, 7.0

    def setup(self):
        self.clouds = DEFAULT_CLOUDS
        self.birds = []
        self._new_round()
        self.idle_t = 0.0

    def _new_round(self):
        self.stars = 0
        self.note_i = 0
        self.party_t = 0.0
        self.band_t = 0.0
        self.idle_t = 0.0

    def enter(self):
        self.idle_t = 0.0

    def _add(self):
        if self.party_t > 0.0 or self.stars >= self.STARS_NEEDED:
            return
        i = self.stars
        self.stars += 1
        self.note_i = self.stars
        self.band_t = 0.32
        self.idle_t = 0.0
        r = self.R0 - i * self.DR
        x, y = 120.0, self.CY - r
        self.play(2, SND_NOTE_BASE + i)
        self.play(3, SND_SPARKLE)
        self._ring(x, y, 5.0, 30.0, WHITE, 0.3)
        self._burst_all(x, y, n=6, speed=42.0,
                        colors=(self.COLORS[i], WHITE, YELLOW, PINK))
        self._hearts(x, y - 16.0, n=1)
        if self.stars >= self.STARS_NEEDED:
            self._start_party()

    def _start_party(self):
        self.party_t = self.PARTY_LEN
        self.stars = self.STARS_NEEDED
        self._confetti(32)
        self._hearts(120.0, 76.0, n=4)
        self._ring(120.0, 84.0, 12.0, 102.0, YELLOW, 0.55)
        self.play(3, SND_CLEAN)
        self.queue(0.32, 3, SND_FANFARE)
        self.birds = [{"ph": 0.0, "y": 44.0}, {"ph": 1.5, "y": 58.0}, {"ph": 2.8, "y": 50.0}]

    def update(self, dt, inp):
        if self.band_t > 0.0:
            self.band_t = max(0.0, self.band_t - dt)
        if self.party_t > 0.0:
            self.party_t = max(0.0, self.party_t - dt)
            self.idle_t = 0.0
            if inp.pressed:
                self._ring(inp.px, inp.py, 4.0, 24.0, WHITE, 0.28)
                self._burst_all(inp.px, inp.py, n=6, speed=48.0)
                self.play(3, SND_POP)
            elif inp.any_pressed:
                self._burst_all(120.0 + self.rng.uniform(-50.0, 50.0),
                                86.0 + self.rng.uniform(-24.0, 20.0), n=6, speed=48.0)
                self.play(2, SND_NOTE_BASE + (self.note_i % 8))
                self.note_i += 1
            if self.party_t == 0.0:
                self.birds = []
                self._new_round()
                self.play(3, SND_POP)
                self._ring(120.0, 82.0, 8.0, 46.0, WHITE, 0.3)
            self._update_particles(dt)
            return
        if inp.pressed or inp.any_pressed:
            self._add()
        if inp.pressed or inp.held or inp.any_pressed:
            self.idle_t = 0.0
        else:
            self.idle_t += dt
        self._update_particles(dt)

    def draw(self):
        t = self.app.time
        pyxel.rect(0, 0, WIDTH, HEIGHT, SLATE)
        # sun and drifting clouds
        pyxel.circ(208, 30, 14, YELLOW)
        pyxel.circ(203, 25, 4, CREAM)
        for k in range(8):
            ang = k * math.tau / 8.0 + t * 0.6
            pyxel.line(208 + int(round(math.cos(ang) * 17)), 30 + int(round(math.sin(ang) * 17)),
                       208 + int(round(math.cos(ang) * 21)), 30 + int(round(math.sin(ang) * 21)), YELLOW)
        for cx0, cy0, sc, sp in self.clouds[:3]:
            cx = (cx0 + t * sp * 2.0) % (WIDTH + 70.0) - 35.0
            _cloud(cx, cy0 * 0.6 + 8.0, sc * 0.7, WHITE)
        # faint guide rings show where the rainbow will grow
        for i in range(self.stars, self.STARS_NEEDED):
            rr = int(round(self.R0 - i * self.DR))
            if rr > 0:
                pyxel.circb(int(self.CX), int(self.CY), rr, LGRAY)
        # rainbow bands: full circles; the ground and clouds hide the feet
        for i in range(self.stars):
            r = self.R0 - i * self.DR
            col = self.COLORS[i]
            for rr in range(int(r) - 3, int(r) + 4):
                if rr > 0:
                    pyxel.circb(int(self.CX), int(self.CY), rr, col)
        # hills & meadow
        pyxel.rect(0, 152, WIDTH, 28, MINT)
        pyxel.rect(0, 152, WIDTH, 2, TEAL)
        pyxel.elli(-30, 146, 130, 22, TEAL)
        pyxel.elli(140, 148, 130, 20, TEAL)
        for fx, fy, fc in ((40.0, 166.0, PINK), (80.0, 172.0, YELLOW), (120.0, 165.0, WHITE),
                           (158.0, 171.0, PINK), (200.0, 166.0, YELLOW)):
            pyxel.line(int(fx), int(fy), int(fx), int(fy) + 3, TEAL)
            pyxel.circ(int(fx), int(fy), 2, fc)
            pyxel.pset(int(fx), int(fy), YELLOW)
        # fluffy cloud banks holding each end of the rainbow
        for cx0, cy0, sc, sp in self.clouds[:4]:
            cx = (cx0 + t * sp * 2.0) % (WIDTH + 70.0) - 35.0
            _cloud(cx, cy0 * 0.6 + 8.0, sc * 0.7, WHITE)
        _cloud(22.0, 140.0, 1.25, WHITE)
        _cloud(218.0, 140.0, 1.25, WHITE)
        # sparkles on the newest band
        if self.band_t > 0.0 and self.stars > 0:
            r = int(self.R0 - (self.stars - 1) * self.DR)
            for k in range(5):
                ang = -math.pi + (k + 0.5) * math.pi / 5.0
                sparkle(120.0 + math.cos(ang) * r, self.CY + math.sin(ang) * r, WHITE, 2)
        # happy birds fly across once the rainbow is complete
        for b in self.birds:
            bx = 30.0 + (t * 26.0 + b["ph"] * 58.0) % 172.0
            by = b["y"] + math.sin(t * 4.0 + b["ph"]) * 3.0
            w = 3.3 + math.sin(t * 11.0 + b["ph"]) * 2.2
            pyxel.line(int(bx - 4), int(round(by - w)), int(bx), int(round(by)), NAVY)
            pyxel.line(int(bx), int(round(by)), int(bx + 4), int(round(by - w)), NAVY)
        self._draw_particles()
        if (self.idle_t > self.HINT_DELAY and self.party_t <= 0.0
                and self.stars < self.STARS_NEEDED):
            r = self.R0 - self.stars * self.DR
            self.draw_hand_hint(120.0, self.CY - r - 12.0, t)
        draw_star_row(120.0, 14.0, self.STARS_NEEDED, self.stars, empty_col=NAVY, gap=10)


class RocketActivity(Activity):
    """Tap five times to charge the countdown, then whoosh - liftoff!"""

    STARS_NEEDED = 5
    PARTY_LEN = 2.0
    HINT_DELAY = 2.0
    LAUNCH_TIME = 1.15
    CX = 120.0
    PAD_Y = 152.0

    def setup(self):
        self.clouds = DEFAULT_CLOUDS
        self._new_round()
        self.idle_t = 0.0

    def _new_round(self):
        self.stars = 0
        self.note_i = 0
        self.party_t = 0.0
        self.state = "ready"
        self.charge = 0
        self.charge_t = 0.0
        self.launch_t = 0.0
        self.idle_t = 0.0

    def enter(self):
        self.idle_t = 0.0

    def _charge(self):
        if self.state != "ready" or self.party_t > 0.0:
            return
        self.charge = min(self.STARS_NEEDED, self.charge + 1)
        self.stars = self.charge
        self.note_i = self.charge
        self.charge_t = 0.28
        self.idle_t = 0.0
        self.play(2, SND_NOTE_BASE + (self.charge - 1))
        self.play(3, SND_ROLL)
        self._ring(120.0, 150.0, 6.0, 34.0, WHITE, 0.26)
        self._burst_all(120.0, 148.0, n=5, speed=44.0,
                        colors=(YELLOW, WHITE, BROWN, LGRAY))
        for _ in range(2):
            self._emit("bubble", 120.0 + self.rng.uniform(-14.0, 14.0),
                       148.0 + self.rng.uniform(-4.0, 4.0),
                       vy=-self.rng.uniform(10.0, 22.0), life=0.6,
                       color=self.rng.choice((WHITE, LGRAY)),
                       size=self.rng.choice((3, 4, 5)),
                       phase=self.rng.uniform(0.0, math.tau),
                       sway=self.rng.uniform(4.0, 8.0))
        if self.charge >= self.STARS_NEEDED:
            self._liftoff()

    def _liftoff(self):
        self.state = "launch"
        self.launch_t = 0.0
        self.party_t = self.PARTY_LEN
        self.stars = self.STARS_NEEDED
        self.charge_t = 0.0
        self.play(3, SND_SWOOSH)
        self.queue(0.10, 3, SND_WHISTLE)
        self.queue(0.50, 3, SND_FANFARE)
        self._confetti(34)
        self._ring(120.0, 146.0, 10.0, 84.0, YELLOW, 0.45)
        self._hearts(120.0, 66.0, n=3)

    def _offset(self):
        if self.state != "launch":
            return 0.0
        u = clamp(self.launch_t / self.LAUNCH_TIME, 0.0, 1.0)
        return 4.0 + 212.0 * (u ** 2.2)

    def _exhaust(self):
        off = self._offset()
        if off > 214.0:
            return
        by = self.PAD_Y - off + 6.0
        for _ in range(2):
            self._emit("bubble", 120.0 + self.rng.uniform(-8.0, 8.0),
                       by + self.rng.uniform(-2.0, 8.0),
                       vy=self.rng.uniform(8.0, 20.0), life=0.7,
                       color=self.rng.choice((WHITE, LGRAY)),
                       size=self.rng.choice((4, 5, 5)),
                       phase=self.rng.uniform(0.0, math.tau),
                       sway=self.rng.uniform(4.0, 9.0))
        self._emit("star", 120.0 + self.rng.uniform(-6.0, 6.0), by + 4.0,
                   vx=self.rng.uniform(-26.0, 26.0), vy=self.rng.uniform(20.0, 48.0),
                   life=0.35, color=self.rng.choice((YELLOW, BROWN, WHITE)), size=1)

    def update(self, dt, inp):
        if self.charge_t > 0.0:
            self.charge_t = max(0.0, self.charge_t - dt)
        if self.party_t > 0.0:
            self.party_t = max(0.0, self.party_t - dt)
            self.idle_t = 0.0
            if self.state == "launch":
                self.launch_t += dt
                self._exhaust()
            if inp.pressed:
                self._ring(inp.px, inp.py, 4.0, 24.0, WHITE, 0.28)
                self._burst_all(inp.px, inp.py, n=6, speed=48.0)
                self.play(3, SND_POP)
            elif inp.any_pressed:
                self._burst_all(120.0 + self.rng.uniform(-50.0, 50.0),
                                100.0 + self.rng.uniform(-24.0, 24.0), n=6, speed=48.0)
                self.play(2, SND_NOTE_BASE + (self.note_i % 8))
                self.note_i += 1
            if self.party_t == 0.0:
                self._new_round()
                self.play(3, SND_POP)
                self._ring(120.0, 146.0, 8.0, 52.0, WHITE, 0.32)
            self._update_particles(dt)
            return
        if inp.pressed or inp.any_pressed:
            self._charge()
        if inp.pressed or inp.held or inp.any_pressed:
            self.idle_t = 0.0
        else:
            self.idle_t += dt
        self._update_particles(dt)

    def _draw_rocket(self, cx, by, t, flaming):
        x = int(round(cx))
        y = int(round(by))
        # fins
        pyxel.tri(x - 9, y - 18, x - 24, y + 2, x - 9, y + 2, NAVY)
        pyxel.tri(x - 9, y - 16, x - 20, y, x - 9, y, CRIMSON)
        pyxel.tri(x + 9, y - 18, x + 24, y + 2, x + 9, y + 2, NAVY)
        pyxel.tri(x + 9, y - 16, x + 20, y, x + 9, y, CRIMSON)
        # nose cone and body
        pyxel.tri(x - 13, y - 48, x + 13, y - 48, x, y - 76, NAVY)
        pyxel.tri(x - 10, y - 50, x + 10, y - 50, x, y - 71, CRIMSON)
        pyxel.rect(x - 11, y - 52, 22, 52, NAVY)
        pyxel.rect(x - 9, y - 50, 18, 48, CREAM)
        pyxel.rect(x - 7, y - 48, 3, 26, WHITE)
        pyxel.rect(x - 9, y - 22, 18, 6, CRIMSON)
        pyxel.rect(x - 9, y - 22, 18, 2, PINK)
        pyxel.circ(x, y - 37, 7, NAVY)
        pyxel.circ(x, y - 37, 6, SLATE)
        pyxel.circ(x - 2, y - 39, 2, WHITE)
        pyxel.pset(x + 2, y - 35, NAVY)
        pyxel.pset(x - 6, y - 8, MAROON)
        pyxel.pset(x + 6, y - 8, MAROON)
        # nozzle
        pyxel.rect(x - 7, y, 14, 4, LGRAY)
        pyxel.rect(x - 5, y + 4, 10, 3, NAVY)
        # flame
        if flaming:
            fx = t * 31.0
            flick = math.sin(fx) * 2.0
            if self.state == "launch":
                L = 36 + flick
            else:
                L = self.charge * 4.0 + 2.0 + flick
            L = max(0.0, L)
            if L > 1.0:
                pyxel.tri(x - 7, y + 4, x + 7, y + 4, x, y + 4 + int(L + 6), BROWN)
                pyxel.tri(x - 5, y + 4, x + 5, y + 4, x, y + 4 + int(L + 2), YELLOW)
                pyxel.tri(x - 3, y + 4, x + 3, y + 4, x, y + 4 + int(L * 0.55), WHITE)

    def draw(self):
        t = self.app.time
        pyxel.rect(0, 0, WIDTH, HEIGHT, SLATE)
        pyxel.circ(208, 30, 13, YELLOW)
        pyxel.circ(203, 25, 4, CREAM)
        for cx0, cy0, sc, sp in self.clouds[:3]:
            cx = (cx0 + t * sp * 2.0) % (WIDTH + 70.0) - 35.0
            _cloud(cx, cy0 * 0.55 + 12.0, sc * 0.75, WHITE)
        pyxel.elli(-40, 84, 180, 48, TEAL)
        pyxel.elli(110, 86, 180, 46, TEAL)
        pyxel.elli(-20, 92, 150, 34, MINT)
        pyxel.elli(130, 94, 140, 30, MINT)
        pyxel.rect(0, 116, WIDTH, 64, MINT)
        pyxel.rect(0, 116, WIDTH, 2, TEAL)
        for gx, gy in ((26, 140), (54, 158), (188, 148), (214, 162), (86, 170)):
            pyxel.line(gx, gy, gx - 2, gy - 4, TEAL)
            pyxel.line(gx, gy, gx, gy - 5, TEAL)
            pyxel.line(gx, gy, gx + 2, gy - 4, TEAL)
        # launch pad
        pyxel.elli(94, 152, 52, 10, TEAL)
        pyxel.rect(92, 154, 56, 8, MAROON)
        pyxel.rect(92, 154, 56, 3, BROWN)
        pyxel.rect(98, 162, 7, 10, MAROON)
        pyxel.rect(135, 162, 7, 10, MAROON)
        pyxel.elli(104, 148, 32, 8, NAVY)
        # gantry tower
        pyxel.rect(150, 76, 7, 80, MAROON)
        pyxel.rect(150, 76, 2, 80, BROWN)
        for gy in (86, 102, 118, 134):
            pyxel.line(150, gy, 157, gy + 8, MAROON)
            pyxel.rect(156, gy, 3, 3, YELLOW if gy == 86 else BROWN)
        pyxel.rect(128, 88, 24, 4, MAROON)
        pyxel.rect(128, 88, 24, 1, BROWN)
        # rocket (trembles while charging, flies away on launch)
        off = self._offset()
        if off < 214.0:
            by = self.PAD_Y - off
            dx = 0.0
            if self.state == "ready" and self.charge > 0:
                dx = math.sin(t * 62.0) * min(2.2, self.charge * 0.45)
            if self.state == "launch":
                # smoky boost cloud left behind on the pad
                for k in range(4):
                    puff = clamp(self.launch_t * 1.6 - k * 0.15, 0.0, 1.0)
                    if puff > 0.0:
                        r = int(6 + puff * 10 + (k % 2) * 3)
                        pyxel.circ(96 + k * 15, 146 - int(puff * 3), r, LGRAY)
                        pyxel.circ(96 + k * 15 - 2, 144 - int(puff * 3), max(2, r - 3), WHITE)
            self._draw_rocket(self.CX + dx, by, t,
                              self.state == "launch" or self.charge > 0)
        self._draw_particles()
        if (self.idle_t > self.HINT_DELAY and self.party_t <= 0.0
                and self.state == "ready"):
            self.draw_hand_hint(144.0, 110.0, t)
        draw_star_row(120.0, 14.0, self.STARS_NEEDED, self.stars, empty_col=NAVY, gap=12)


class RobotActivity(Activity):
    """Tap four times to build a friendly robot, then watch it dance."""

    STARS_NEEDED = 4
    PARTY_LEN = 2.0
    HINT_DELAY = 2.0
    POP_T = 0.24

    def setup(self):
        self.gadgets = []
        for _ in range(10):
            self.gadgets.append((self.rng.uniform(12.0, 228.0), self.rng.uniform(30.0, 140.0),
                                 self.rng.choice((LGRAY, GRAY, BLUE))))
        self._new_round()
        self.idle_t = 0.0

    def _new_round(self):
        self.stars = 0
        self.note_i = 0
        self.party_t = 0.0
        self.stage = 0
        self.pop_t = 0.0
        self.idle_t = 0.0

    def enter(self):
        self.idle_t = 0.0

    def _add(self):
        if self.party_t > 0.0 or self.stage >= self.STARS_NEEDED:
            return
        self.stage += 1
        self.stars = self.stage
        self.note_i = self.stage
        self.pop_t = self.POP_T
        self.idle_t = 0.0
        cx, cy = ((120.0, 138.0), (120.0, 112.0), (120.0, 102.0), (120.0, 74.0))[self.stage - 1]
        self.play(2, SND_NOTE_BASE + (self.stage - 1))
        self.play(3, SND_TOK)
        self.play(3, SND_BEEP if self.stage >= self.STARS_NEEDED else SND_POP)
        self._ring(cx, cy, 8.0, 40.0, WHITE, 0.3)
        self._burst_all(cx, cy, n=8, speed=52.0,
                        colors=(SLATE, GRAY, YELLOW, MINT, WHITE))
        self._hearts(cx, cy - 20.0, n=1)
        if self.stage >= self.STARS_NEEDED:
            self._start_party()

    def _start_party(self):
        self.party_t = self.PARTY_LEN
        self.stars = self.STARS_NEEDED
        self._confetti(38)
        self._hearts(120.0, 60.0, n=4)
        self._ring(120.0, 104.0, 12.0, 104.0, YELLOW, 0.5)
        self.play(3, SND_CLEAN)
        self.queue(0.30, 3, SND_FANFARE)

    def update(self, dt, inp):
        if self.pop_t > 0.0:
            self.pop_t = max(0.0, self.pop_t - dt)
        if self.party_t > 0.0:
            self.party_t = max(0.0, self.party_t - dt)
            self.idle_t = 0.0
            if inp.pressed:
                self._ring(inp.px, inp.py, 4.0, 24.0, WHITE, 0.28)
                self._burst_all(inp.px, inp.py, n=6, speed=48.0)
                self.play(3, SND_POP)
            elif inp.any_pressed:
                self._burst_all(120.0 + self.rng.uniform(-50.0, 50.0),
                                100.0 + self.rng.uniform(-24.0, 20.0), n=6, speed=48.0)
                self.play(2, SND_NOTE_BASE + (self.note_i % 8))
                self.play(3, SND_BEEP)
                self.note_i += 1
            if self.party_t == 0.0:
                self._new_round()
                self.play(3, SND_POP)
                self._ring(120.0, 136.0, 8.0, 46.0, WHITE, 0.3)
            self._update_particles(dt)
            return
        if inp.pressed or inp.any_pressed:
            self._add()
        if inp.pressed or inp.held or inp.any_pressed:
            self.idle_t = 0.0
        else:
            self.idle_t += dt
        self._update_particles(dt)

    def _draw_robot(self, t):
        st = self.stage
        dy = -int(round(8.0 * (self.pop_t / self.POP_T))) if self.pop_t > 0.0 else 0
        if self.party_t > 0.0:
            dy += -int(round(abs(math.sin(t * 9.0)) * 4.0))
        wave = int(round(math.sin(t * 9.0 + 1.0) * 3.0))
        party = self.party_t > 0.0
        # legs and boots
        if st >= 1:
            y0 = dy
            pyxel.rect(104, 128 + y0, 10, 22, NAVY)
            pyxel.rect(105, 128 + y0, 8, 20, GRAY)
            pyxel.rect(126, 128 + y0, 10, 22, NAVY)
            pyxel.rect(127, 128 + y0, 8, 20, GRAY)
            pyxel.rect(100, 148 + y0, 16, 6, NAVY)
            pyxel.rect(101, 149 + y0, 14, 4, LGRAY)
            pyxel.rect(124, 148 + y0, 16, 6, NAVY)
            pyxel.rect(125, 149 + y0, 14, 4, LGRAY)
            pyxel.circ(109, 138 + y0, 2, YELLOW)
            pyxel.circ(131, 138 + y0, 2, YELLOW)
        # arms
        if st >= 3:
            ay = -wave if party else 0
            pyxel.rect(84, 100 + dy + ay, 15, 9, NAVY)
            pyxel.rect(85, 101 + dy + ay, 13, 7, GRAY)
            pyxel.circ(81, 104 + dy + ay, 6, NAVY)
            pyxel.circ(81, 104 + dy + ay, 5, MINT)
            pyxel.rect(79, 102 + dy + ay, 2, 5, NAVY)
            pyxel.rect(141, 100 + dy + ay, 15, 9, NAVY)
            pyxel.rect(142, 101 + dy + ay, 13, 7, GRAY)
            pyxel.circ(159, 104 + dy + ay, 6, NAVY)
            pyxel.circ(159, 104 + dy + ay, 5, MINT)
            pyxel.rect(159, 102 + dy + ay, 2, 5, NAVY)
        # body
        if st >= 2:
            pyxel.rect(98, 94 + dy, 44, 38, NAVY)
            pyxel.rect(100, 96 + dy, 40, 34, GRAY)
            pyxel.rect(102, 98 + dy, 4, 28, LGRAY)
            pyxel.rect(108, 102 + dy, 24, 16, CREAM)
            pyxel.circ(114, 107 + dy, 2, CRIMSON)
            pyxel.circ(120, 107 + dy, 2, YELLOW if (self.frame // 4) % 2 == 0 else MINT)
            pyxel.circ(126, 107 + dy, 2, MINT)
            pyxel.rect(111, 113 + dy, 18, 1, NAVY)
            pyxel.rect(111, 115 + dy, 12, 1, NAVY)
            pyxel.pset(103, 99 + dy, WHITE)
            pyxel.pset(137, 99 + dy, WHITE)
        # head
        if st >= 4:
            pyxel.rect(112, 88 + dy, 16, 6, NAVY)
            pyxel.rect(114, 89 + dy, 12, 4, GRAY)
            pyxel.rect(98, 73 + dy, 4, 10, NAVY)
            pyxel.rect(138, 73 + dy, 4, 10, NAVY)
            pyxel.rect(102, 66 + dy, 36, 24, NAVY)
            pyxel.rect(104, 68 + dy, 32, 20, GRAY)
            pyxel.rect(106, 70 + dy, 4, 16, LGRAY)
            for sx in (-1, 1):
                ex = 120 + sx * 8
                if party:
                    pyxel.line(ex - 3, 78 + dy, ex, 74 + dy, NAVY)
                    pyxel.line(ex, 74 + dy, ex + 3, 78 + dy, NAVY)
                else:
                    pyxel.circ(ex, 76 + dy, 4, CREAM)
                    pyxel.circ(ex, 76 + dy, 3, NAVY)
                    pyxel.pset(ex - 1, 75 + dy, WHITE)
            for mx in (111, 116, 121, 126):
                pyxel.rect(mx, 83 + dy, 3, 2, NAVY)
            pyxel.line(120, 66 + dy, 120, 57 + dy, NAVY)
            pyxel.circ(120, 54 + dy, 4, NAVY)
            pyxel.circ(120, 54 + dy, 3,
                       CRIMSON if party and (self.frame // 4) % 2 == 0 else YELLOW)
            sparkle(120, 54 + dy, WHITE, 1)

    def draw(self):
        t = self.app.time
        # workshop wall with soft gadgets
        pyxel.rect(0, 0, WIDTH, 148, SLATE)
        for gx, gy, gc in self.gadgets:
            pyxel.circ(int(gx), int(gy), 2, gc)
        # big wall gears
        for gx, gy, r in ((34, 50, 11), (208, 44, 9), (204, 116, 7)):
            pyxel.circ(gx, gy, r, LGRAY)
            pyxel.circ(gx, gy, r - 3, SLATE)
            pyxel.circ(gx, gy, 2, LGRAY)
            for k in range(8):
                ang = k * math.tau / 8.0 + t * (0.5 if r > 9 else -0.6)
                pyxel.pset(int(gx + math.cos(ang) * (r + 2)),
                           int(gy + math.sin(ang) * (r + 2)), LGRAY)
        # floor and work mat
        pyxel.rect(0, 148, WIDTH, 32, MAROON)
        pyxel.rect(0, 148, WIDTH, 3, BROWN)
        for lx in range(0, WIDTH, 26):
            pyxel.line(lx, 151, lx + 8, 180, NAVY)
        pyxel.elli(94, 150, 52, 11, NAVY)
        pyxel.elli(97, 151, 46, 8, BROWN)
        if self.stage == 0:
            # toolbox waiting on the floor
            pyxel.rect(166, 140, 26, 14, NAVY)
            pyxel.rect(168, 142, 22, 10, CRIMSON)
            pyxel.rect(176, 136, 8, 4, NAVY)
            pyxel.rect(178, 137, 4, 2, MAROON)
            pyxel.rect(170, 145, 18, 2, PINK)
            sparkle(180, 138, YELLOW, 1)
        self._draw_robot(t)
        self._draw_particles()
        if self.idle_t > self.HINT_DELAY and self.party_t <= 0.0 and self.stage < self.STARS_NEEDED:
            hx, hy = ((146.0, 132.0), (146.0, 114.0), (146.0, 98.0), (148.0, 72.0))[self.stage]
            self.draw_hand_hint(hx, hy, t)
        draw_star_row(120.0, 14.0, self.STARS_NEEDED, self.stars, empty_col=NAVY, gap=12)


class PianoActivity(Activity):
    """A rainbow xylophone: tap the bars to play five notes and light them all."""

    STARS_NEEDED = 5
    PARTY_LEN = 2.2
    HINT_DELAY = 2.0
    XS = (48.0, 84.0, 120.0, 156.0, 192.0)
    TOPS = (106.0, 99.0, 92.0, 86.0, 80.0)
    COLS = (CRIMSON, BROWN, YELLOW, MINT, SLATE)
    BASE_Y = 160.0
    PRESS_T = 0.25

    def setup(self):
        self.clouds = DEFAULT_CLOUDS
        self._new_round()
        self.idle_t = 0.0

    def _new_round(self):
        self.stars = 0
        self.note_i = 0
        self.party_t = 0.0
        self.played = [False] * self.STARS_NEEDED
        self.press = [0.0] * self.STARS_NEEDED
        self.idle_t = 0.0

    def enter(self):
        self.idle_t = 0.0

    def _bar_at(self, px, py):
        if not (8.0 <= px <= 232.0 and 64.0 <= py <= 176.0):
            return None
        idx = int(round((px - self.XS[0]) / (self.XS[1] - self.XS[0])))
        return max(0, min(self.STARS_NEEDED - 1, idx))

    def _first_unplayed(self):
        for i in range(self.STARS_NEEDED):
            if not self.played[i]:
                return i
        return None

    def _play_bar(self, i):
        if i is None or not (0 <= i < self.STARS_NEEDED):
            return
        self.press[i] = self.PRESS_T
        self.idle_t = 0.0
        self.play(2, SND_NOTE_BASE + i)
        self.play(3, SND_POP)
        col = self.COLS[i]
        self._ring(self.XS[i], self.TOPS[i] - 4.0, 4.0, 22.0, WHITE, 0.22)
        self._burst_all(self.XS[i], self.TOPS[i] - 6.0, n=4, speed=38.0,
                        colors=(col, WHITE, YELLOW, PINK))
        self.emit_note(self.XS[i] + 6.0, self.TOPS[i] - 12.0, col)
        if self.party_t > 0.0 or self.played[i]:
            return
        self.played[i] = True
        self.stars = sum(1 for p in self.played if p)
        self.note_i = self.stars
        if self.stars >= self.STARS_NEEDED:
            self._start_party()

    def _start_party(self):
        self.party_t = self.PARTY_LEN
        self.stars = self.STARS_NEEDED
        self._confetti(36)
        self._hearts(120.0, 64.0, n=4)
        self._ring(120.0, 104.0, 12.0, 100.0, YELLOW, 0.5)
        self.play(3, SND_CLEAN)
        for k in range(self.STARS_NEEDED):
            self.queue(0.06 + k * 0.085, 2, SND_NOTE_BASE + k)
        self.queue(0.56, 3, SND_FANFARE)

    def update(self, dt, inp):
        for i in range(self.STARS_NEEDED):
            if self.press[i] > 0.0:
                self.press[i] = max(0.0, self.press[i] - dt)
        if self.party_t > 0.0:
            self.party_t = max(0.0, self.party_t - dt)
            self.idle_t = 0.0
            if inp.pressed:
                idx = self._bar_at(inp.px, inp.py)
                if idx is not None:
                    self._play_bar(idx)
                else:
                    self._ring(inp.px, inp.py, 3.0, 14.0, WHITE, 0.2)
                    self.play(3, SND_POP)
            elif inp.any_pressed:
                self._play_bar(self.rng.randrange(self.STARS_NEEDED))
            if self.party_t == 0.0:
                self._new_round()
                self.play(3, SND_POP)
                self._ring(120.0, 120.0, 8.0, 50.0, WHITE, 0.3)
            self._update_particles(dt)
            return
        if inp.pressed:
            idx = self._bar_at(inp.px, inp.py)
            if idx is None:
                self._ring(inp.px, inp.py, 3.0, 14.0, WHITE, 0.22)
                self.play(2, SND_NOTE_BASE + 2)
            else:
                self._play_bar(idx)
        elif inp.any_pressed:
            nxt = self._first_unplayed()
            self._play_bar(nxt if nxt is not None else self.rng.randrange(self.STARS_NEEDED))
        if inp.pressed or inp.held or inp.any_pressed:
            self.idle_t = 0.0
        else:
            self.idle_t += dt
        self._update_particles(dt)

    def draw(self):
        t = self.app.time
        draw_day_bg(t, self.clouds, FLOWERS, TUFTS)
        # floating music notes in the sky
        for k in range(4):
            nx = 30.0 + k * 58.0 + math.sin(t * 0.7 + k * 1.3) * 10.0
            ny = 44.0 + (k % 2) * 16.0 + math.cos(t * 1.1 + k) * 4.0
            draw_note(nx, ny, (SLATE, PURPLE, PINK, BROWN)[k])
        # stand
        for lx in (36, 196):
            pyxel.rect(lx, 160, 7, 15, MAROON)
            pyxel.rect(lx, 160, 3, 15, BROWN)
        pyxel.rect(30, 160, 180, 6, MAROON)
        pyxel.rect(30, 160, 180, 2, BROWN)
        for lx in (34, 202):
            pyxel.circ(lx, 172, 2, NAVY)
        # rainbow bars, low notes long and high notes short
        for i in range(self.STARS_NEEDED):
            bx = int(self.XS[i])
            top = int(self.TOPS[i])
            dy = 0
            if self.press[i] > 0.0:
                dy = int(round(math.sin(self.press[i] / self.PRESS_T * math.pi) * 4.0))
            pyxel.rect(bx - 16, top - 1 + dy, 32, self.BASE_Y - top + 2, NAVY)
            pyxel.rect(bx - 14, top + 2 + dy, 28, self.BASE_Y - top - 4, self.COLS[i])
            pyxel.rect(bx - 14, top + 2 + dy, 28, 4,
                       WHITE if self.press[i] > 0.0 else CREAM)
            pyxel.rect(bx - 14, top + 2 + dy, 3, self.BASE_Y - top - 4, WHITE)
            pyxel.rect(bx - 3, top + 8 + dy, 6, 3, LGRAY)
            pyxel.circ(bx, top + 3 + dy, 1, NAVY)
            if self.played[i]:
                sparkle(bx + 10, top + 6 + dy,
                        WHITE if (self.frame // 6 + i) % 2 == 0 else YELLOW, 1)
                pyxel.line(bx - 14, self.BASE_Y - 4 + dy, bx + 13, self.BASE_Y - 4 + dy, YELLOW)
            pyxel.circ(bx, self.BASE_Y - 3, 2, NAVY)
        self._draw_particles()
        if self.idle_t > self.HINT_DELAY and self.party_t <= 0.0:
            nxt = self._first_unplayed()
            if nxt is not None:
                self.draw_hand_hint(self.XS[nxt], self.TOPS[nxt] - 14.0, t)
        draw_star_row(120.0, 14.0, self.STARS_NEEDED, self.stars, empty_col=NAVY, gap=12)


class MagicActivity(Activity):
    """Tap the magician's hat: friends pop out one by one with a sparkle."""

    STARS_NEEDED = 5
    PARTY_LEN = 2.0
    HINT_DELAY = 2.0
    POP_TIME = 0.36
    SEATS = ((58.0, 112.0), (182.0, 112.0), (86.0, 82.0), (154.0, 82.0), (120.0, 58.0))

    def setup(self):
        self.twinkles = []
        for _ in range(16):
            self.twinkles.append((self.rng.uniform(12.0, 228.0), self.rng.uniform(28.0, 138.0),
                                  self.rng.choice((SLATE, YELLOW, PINK, MAROON)),
                                  self.rng.uniform(0.0, math.tau)))
        self._new_round()
        self.idle_t = 0.0

    def _new_round(self):
        self.stars = 0
        self.note_i = 0
        self.party_t = 0.0
        self.order = self.rng.sample(SPECIES, self.STARS_NEEDED)
        self.friends = []
        self.popping = None
        self.creatures = []
        self.idle_t = 0.0

    def enter(self):
        self.idle_t = 0.0

    def _pop(self):
        if self.popping is not None or self.party_t > 0.0 or len(self.friends) >= self.STARS_NEEDED:
            return
        i = len(self.friends)
        kind = self.order[i]
        seat = self.SEATS[i]
        c = Creature(self, kind, 120.0, 132.0, 13, i * 1.3 + 0.3)
        c.move_t = 1e9
        c.note_t = 1e9
        c.tx, c.ty = 120.0, 132.0
        self.popping = {"t": 0.0, "i": i, "kind": kind, "c": c,
                        "x0": 120.0, "y0": 132.0, "x1": seat[0], "y1": seat[1]}
        self.idle_t = 0.0
        self.play(3, SND_SPARKLE)
        self._ring(120.0, 126.0, 6.0, 30.0, WHITE, 0.26)
        self._burst_all(120.0, 120.0, n=7, speed=50.0,
                        colors=(YELLOW, PINK, SLATE, WHITE, PURPLE))

    def _start_party(self):
        self.party_t = self.PARTY_LEN
        self.stars = self.STARS_NEEDED
        self._confetti(38)
        self._hearts(120.0, 46.0, n=4)
        self._ring(120.0, 100.0, 12.0, 104.0, YELLOW, 0.5)
        self.queue(0.05, 3, SND_CLEAN)
        self.queue(0.32, 3, SND_FANFARE)
        for f in self.friends:
            c = f["c"]
            c.happy = 2.2
            if c.z <= 0.3:
                c.vz = 86.0

    def update(self, dt, inp):
        for f in self.friends:
            c = f["c"]
            c.update(dt)
            c.x, c.y = f["x"], f["y"]
            c.tx, c.ty = c.x, c.y
        if self.party_t > 0.0:
            self.party_t = max(0.0, self.party_t - dt)
            self.idle_t = 0.0
            if inp.pressed:
                self._ring(inp.px, inp.py, 4.0, 24.0, WHITE, 0.28)
                self._burst_all(inp.px, inp.py, n=6, speed=48.0)
                self.play(3, SND_POP)
            elif inp.any_pressed:
                self._burst_all(120.0 + self.rng.uniform(-50.0, 50.0),
                                90.0 + self.rng.uniform(-24.0, 20.0), n=6, speed=48.0)
                self.play(2, SND_NOTE_BASE + (self.note_i % 8))
                self.note_i += 1
            for k, f in enumerate(self.friends):
                c = f["c"]
                if c.z <= 0.05 and (self.frame + k * 5) % 16 == 0:
                    c.vz = 82.0
            if self.party_t == 0.0:
                self._new_round()
                self.play(3, SND_POP)
                self._ring(120.0, 126.0, 8.0, 46.0, WHITE, 0.3)
            self.creatures = [f["c"] for f in self.friends]
            self._update_particles(dt)
            return
        if self.popping is not None:
            p = self.popping
            p["t"] += dt
            u = min(1.0, p["t"] / self.POP_TIME)
            c = p["c"]
            c.update(dt)
            x = lerp(p["x0"], p["x1"], u)
            y = lerp(p["y0"], p["y1"], u) - math.sin(math.pi * u) * 28.0
            c.x, c.y = x, y
            c.tx, c.ty = x, y
            c.z = 0.0
            if inp.pressed or inp.any_pressed:
                self._ring(inp.px, inp.py, 3.0, 14.0, WHITE, 0.2)
                self.idle_t = 0.0
            if u >= 1.0:
                self.friends.append({"i": p["i"], "kind": p["kind"], "c": c,
                                     "x": p["x1"], "y": p["y1"]})
                self.popping = None
                self.stars = len(self.friends)
                self.note_i = self.stars
                self.play(2, SND_NOTE_BASE + (self.stars - 1))
                self.play(3, SND_BOING)
                self.queue(0.03, 3, VOICE[p["kind"]])
                self._ring(p["x1"], p["y1"], 6.0, 32.0, WHITE, 0.28)
                self._burst_all(p["x1"], p["y1"] - 4.0, n=6, speed=48.0,
                                colors=(ACCENTS[p["kind"]], YELLOW, PINK, WHITE))
                self._hearts(p["x1"], p["y1"] - 22.0, n=2)
                if self.stars >= self.STARS_NEEDED:
                    self._start_party()
        elif inp.pressed or inp.any_pressed:
            self._pop()
        if inp.pressed or inp.held or inp.any_pressed:
            self.idle_t = 0.0
        else:
            self.idle_t += dt
        self.creatures = [f["c"] for f in self.friends]
        if self.popping is not None:
            self.creatures.append(self.popping["c"])
        self._update_particles(dt)

    def draw(self):
        t = self.app.time
        pyxel.rect(0, 0, WIDTH, HEIGHT, PURPLE)
        # twinkles on the backdrop
        for x, y, col, ph in self.twinkles:
            if math.sin(t * 2.0 + ph) > 0.2:
                sparkle(x, y, col, 1)
            else:
                pyxel.pset(int(x), int(y), col)
        # stage curtains
        for k in range(10):
            x = k * 24
            pyxel.rect(x, 0, 12, 32, MAROON)
            pyxel.rect(x + 12, 0, 12, 32, CRIMSON)
            pyxel.circ(x + 6, 32, 6, MAROON)
            pyxel.circ(x + 18, 32, 6, CRIMSON)
        pyxel.rect(0, 0, WIDTH, 4, YELLOW)
        for sx in (0, 226):
            pyxel.rect(sx, 0, 14, 146, MAROON)
            pyxel.rect(sx + 4, 0, 3, 146, CRIMSON)
            pyxel.rect(sx + 9, 0, 2, 146, CRIMSON)
        # stage floor and spotlight
        pyxel.rect(0, 146, WIDTH, 34, MAROON)
        pyxel.rect(0, 146, WIDTH, 3, BROWN)
        for lx in range(0, WIDTH, 30):
            pyxel.line(lx, 149, lx + 10, 180, NAVY)
        pyxel.elli(80, 138, 80, 18, CRIMSON)
        pyxel.elli(86, 140, 68, 13, PINK)
        # settled friends float around the hat
        for f in self.friends:
            f["c"].draw(MAROON, shadow=False)
        # the big magician hat
        hx, hy = 120, 132
        pyxel.elli(hx - 39, hy - 8, 78, 16, NAVY)
        pyxel.elli(hx - 34, hy - 6, 68, 10, PURPLE)
        pyxel.rect(hx - 19, hy - 42, 38, 40, NAVY)
        pyxel.rect(hx - 17, hy - 40, 34, 36, NAVY)
        pyxel.rect(hx - 15, hy - 38, 4, 30, PURPLE)
        pyxel.rect(hx - 17, hy - 18, 34, 8, CRIMSON)
        pyxel.rect(hx - 17, hy - 18, 34, 2, PINK)
        pyxel.rect(hx - 5, hy - 17, 10, 6, YELLOW)
        pyxel.rect(hx - 2, hy - 15, 4, 2, CRIMSON)
        pyxel.rect(hx - 21, hy - 42, 42, 5, PURPLE)
        draw_star(hx, hy - 29, 6, YELLOW, WHITE)
        sparkle(hx - 11, hy - 34, WHITE, 1)
        # the friend popping out right now
        if self.popping is not None:
            self.popping["c"].draw(MAROON, shadow=False)
        # magic wand and its twinkle
        pyxel.line(50, 104, 72, 72, NAVY)
        pyxel.line(51, 103, 73, 71, WHITE)
        wx = 76.0 + math.sin(t * 7.0) * 2.0
        wy = 68.0 + math.cos(t * 5.0) * 2.0
        sparkle(wx, wy, YELLOW if (self.frame // 5) % 2 == 0 else WHITE, 2)
        if self.popping is not None:
            pyxel.circb(int(wx), int(wy), 6 + int(self.popping["t"] * 30.0) % 12, WHITE)
        self._draw_particles()
        if (self.idle_t > self.HINT_DELAY and self.party_t <= 0.0
                and self.popping is None and len(self.friends) < self.STARS_NEEDED):
            self.draw_hand_hint(146.0, 94.0, t)
        draw_star_row(120.0, 14.0, self.STARS_NEEDED, self.stars, empty_col=SLATE, gap=12)


class DolphinActivity(Activity):
    """Tap and a dolphin leaps through the floating ring: splash, sparkle!"""

    STARS_NEEDED = 5
    PARTY_LEN = 2.0
    HINT_DELAY = 2.2
    JUMP_TIME = 0.8
    X0, X1 = 44.0, 196.0
    BASE_Y = 126.0
    HOOP = (120.0, 76.0)
    HOOP_R = 20.0

    def setup(self):
        self.clouds = DEFAULT_CLOUDS
        self._new_round()
        self.idle_t = 0.0

    def _new_round(self):
        self.stars = 0
        self.note_i = 0
        self.party_t = 0.0
        self.state = "ready"
        self.t = 0.0
        self.scored = False
        self.want_party = False
        self.idle_t = 0.0

    def enter(self):
        self.idle_t = 0.0

    def _jump_path(self, u):
        x = lerp(self.X0, self.X1, u)
        y = self.BASE_Y - math.sin(math.pi * u) * 58.0
        return x, y

    def _jump(self):
        if self.state != "ready" or self.party_t > 0.0:
            return
        self.state = "jump"
        self.t = 0.0
        self.scored = False
        self.idle_t = 0.0
        self.play(3, SND_SWOOSH)
        self._ring(self.X0, self.BASE_Y, 3.0, 22.0, SLATE, 0.3)
        self._burst_all(self.X0, self.BASE_Y, n=5, speed=46.0,
                        colors=(WHITE, SLATE, MINT, YELLOW))

    def _start_party(self):
        self.party_t = self.PARTY_LEN
        self.stars = self.STARS_NEEDED
        self._confetti(36)
        self._hearts(self.HOOP[0], self.HOOP[1] - 28.0, n=4)
        self._ring(120.0, 98.0, 12.0, 104.0, YELLOW, 0.5)
        self.queue(0.05, 3, SND_CLEAN)
        self.queue(0.32, 3, SND_FANFARE)

    def update(self, dt, inp):
        if self.party_t > 0.0:
            self.party_t = max(0.0, self.party_t - dt)
            self.idle_t = 0.0
            if inp.pressed:
                self._ring(inp.px, inp.py, 4.0, 24.0, WHITE, 0.28)
                self._burst_all(inp.px, inp.py, n=6, speed=48.0)
                self.play(3, SND_POP)
            elif inp.any_pressed:
                self._burst_all(120.0 + self.rng.uniform(-50.0, 50.0),
                                100.0 + self.rng.uniform(-24.0, 20.0), n=6, speed=48.0)
                self.play(2, SND_NOTE_BASE + (self.note_i % 8))
                self.note_i += 1
            if self.party_t == 0.0:
                self._new_round()
                self.play(3, SND_POP)
                self._ring(120.0, 100.0, 8.0, 46.0, WHITE, 0.3)
            self._update_particles(dt)
            return
        if self.state == "jump":
            self.t += dt
            u = min(1.0, self.t / self.JUMP_TIME)
            if not self.scored and u >= 0.5:
                self.scored = True
                self.stars = min(self.STARS_NEEDED, self.stars + 1)
                self.note_i = self.stars
                hx, hy = self.HOOP
                self.play(2, SND_NOTE_BASE + (self.stars - 1))
                self.play(3, SND_SPARKLE)
                self._ring(hx, hy, self.HOOP_R, self.HOOP_R + 20.0, WHITE, 0.3)
                self._ring(hx, hy, self.HOOP_R - 4.0, self.HOOP_R + 8.0, YELLOW, 0.26)
                self._burst_all(hx, hy, n=8, speed=52.0,
                                colors=(YELLOW, WHITE, SLATE, PINK))
                self._hearts(hx, hy - 26.0, n=1)
                if self.stars >= self.STARS_NEEDED:
                    self.want_party = True
            elif inp.pressed or inp.any_pressed:
                self._ring(inp.px, inp.py, 3.0, 14.0, WHITE, 0.2)
                self.idle_t = 0.0
            if u >= 1.0:
                self.state = "ready"
                self.t = 0.0
                self.play(3, SND_SPLASH)
                self._ring(self.X1, self.BASE_Y, 4.0, 30.0, WHITE, 0.3)
                self._burst_all(self.X1, self.BASE_Y, n=7, speed=54.0,
                                colors=(WHITE, SLATE, MINT, YELLOW))
                if self.want_party:
                    self.want_party = False
                    self._start_party()
        elif inp.pressed or inp.any_pressed:
            self._jump()
        if inp.pressed or inp.held or inp.any_pressed:
            self.idle_t = 0.0
        else:
            self.idle_t += dt
        self._update_particles(dt)

    def _draw_dolphin(self, x, y, t):
        x, y = int(round(x)), int(round(y))
        wag = int(round(math.sin(t * 26.0) * 2.0))
        pyxel.tri(x - 14, y + 1, x - 23, y - 5 + wag, x - 22, y + 6 + wag, NAVY)
        pyxel.tri(x - 14, y + 1, x - 21, y - 4 + wag, x - 20, y + 4 + wag, SLATE)
        pyxel.elli(x - 17, y - 9, 36, 18, NAVY)
        pyxel.elli(x - 16, y - 8, 34, 16, SLATE)
        pyxel.elli(x - 11, y + 1, 27, 7, WHITE)
        pyxel.tri(x - 5, y - 7, x + 6, y - 7, x - 1, y - 17, NAVY)
        pyxel.tri(x - 4, y - 7, x + 5, y - 7, x - 1, y - 14, SLATE)
        pyxel.tri(x - 2, y + 3, x + 8, y + 3, x + 1, y + 11, NAVY)
        pyxel.tri(x - 1, y + 3, x + 6, y + 3, x + 1, y + 9, SLATE)
        pyxel.tri(x + 15, y - 3, x + 15, y + 4, x + 25, y + 2, NAVY)
        pyxel.tri(x + 15, y - 1, x + 15, y + 3, x + 23, y + 2, SLATE)
        pyxel.line(x + 11, y + 5, x + 16, y + 4, NAVY)
        pyxel.circ(x + 7, y - 2, 2, NAVY)
        pyxel.pset(x + 6, y - 3, WHITE)
        pyxel.pset(x + 2, y - 4, WHITE)

    def draw(self):
        t = self.app.time
        pyxel.rect(0, 0, WIDTH, HEIGHT, SLATE)
        pyxel.circ(204, 28, 13, YELLOW)
        pyxel.circ(199, 23, 4, CREAM)
        for cx0, cy0, sc, sp in self.clouds[:3]:
            cx = (cx0 + t * sp * 2.0) % (WIDTH + 70.0) - 35.0
            _cloud(cx, cy0 * 0.55 + 12.0, sc * 0.75, WHITE)
        # little island with a palm on the horizon
        pyxel.elli(158, 104, 100, 22, TEAL)
        pyxel.elli(166, 102, 74, 14, MINT)
        pyxel.line(196, 110, 202, 92, MAROON)
        pyxel.line(197, 110, 203, 92, BROWN)
        for dx, dy in ((-8, -1), (6, -1), (-3, -5), (0, 2), (9, 3)):
            pyxel.elli(201 + dx, 90 + dy, 10, 5, TEAL)
            pyxel.elli(202 + dx, 89 + dy, 8, 3, MINT)
        # sea
        pyxel.rect(0, 112, WIDTH, 68, TEAL)
        pyxel.rect(0, 112, WIDTH, 2, NAVY)
        for k in range(5):
            wy = 120 + k * 12
            for j in range(3):
                wx = int((j * 84 + k * 31 + math.sin(t * 0.9 + k + j) * 12) % 222) + 4
                pyxel.line(wx, wy, wx + 18, wy, NAVY)
                pyxel.line(wx + 4, wy + 1, wx + 14, wy + 1, SLATE)
        # hoop arch
        for px_ in (76, 160):
            pyxel.rect(px_, 50, 6, 72, MAROON)
            pyxel.rect(px_, 50, 2, 72, BROWN)
        pyxel.rect(74, 48, 94, 6, MAROON)
        pyxel.rect(74, 48, 94, 2, BROWN)
        for px_ in (78, 164):
            pyxel.circ(px_, 118, 7, NAVY)
            pyxel.circ(px_, 118, 5, CRIMSON)
            pyxel.rect(px_ - 5, 116, 11, 3, WHITE)
        hx, hy = int(self.HOOP[0]), int(self.HOOP[1])
        for rr in range(int(self.HOOP_R) - 2, int(self.HOOP_R) + 3):
            pyxel.circb(hx, hy, rr, CRIMSON)
        pyxel.rect(hx - 4, hy - int(self.HOOP_R) - 2, 9, 5, WHITE)
        pyxel.rect(hx - 4, hy + int(self.HOOP_R) - 3, 9, 5, WHITE)
        pyxel.rect(hx - int(self.HOOP_R) - 2, hy - 4, 5, 9, WHITE)
        pyxel.rect(hx + int(self.HOOP_R) - 3, hy - 4, 5, 9, WHITE)
        pyxel.line(98, 54, hx - 14, hy - 14, LGRAY)
        pyxel.line(144, 54, hx + 14, hy - 14, LGRAY)
        # dolphin
        if self.state == "jump":
            u = clamp(self.t / self.JUMP_TIME, 0.0, 1.0)
            if u < 1.0:
                dx, dy = self._jump_path(u)
                self._draw_dolphin(dx, dy, t)
        else:
            bob = math.sin(t * 2.4) * 1.5
            pyxel.tri(40, 129 + int(bob), 54, 129 + int(bob), 47, 118 + int(bob), SLATE)
            pyxel.tri(42, 128 + int(bob), 52, 128 + int(bob), 47, 120 + int(bob), SLATE)
            pyxel.line(36, 129 + int(bob), 58, 129 + int(bob), NAVY)
            pyxel.line(62, 131 - int(bob), 78, 131 - int(bob), SLATE)
        self._draw_particles()
        if (self.idle_t > self.HINT_DELAY and self.party_t <= 0.0
                and self.state == "ready"):
            self.draw_hand_hint(120.0, 44.0, t)
        draw_star_row(120.0, 14.0, self.STARS_NEEDED, self.stars, empty_col=NAVY, gap=12)


class TrampolineActivity(Activity):
    """Puni bounces on a trampoline; tap to add a big boing-y boost!"""

    STARS_NEEDED = 5
    PARTY_LEN = 2.0
    HINT_DELAY = 2.0
    CX, MAT_Y = 120.0, 140.0
    PUNI_Y = 122.0
    BASE_AMP = 10.0
    BOOST_AMP = 46.0
    RATE = 8.2

    def setup(self):
        self.clouds = DEFAULT_CLOUDS
        self.puni = Creature(self, "puni", self.CX, self.PUNI_Y, 13, 0.4)
        self.puni.move_t = 1e9
        self.puni.note_t = 1e9
        self.creatures = [self.puni]
        self.phase = 0.0
        self.amp = self.BASE_AMP
        self._new_round()
        self.idle_t = 0.0

    def _new_round(self):
        self.stars = 0
        self.note_i = 0
        self.party_t = 0.0
        self.amp = self.BASE_AMP
        self.idle_t = 0.0

    def enter(self):
        self.idle_t = 0.0

    def _boost(self):
        if self.party_t > 0.0:
            return
        self.stars = min(self.STARS_NEEDED, self.stars + 1)
        self.note_i = self.stars
        self.amp = max(self.amp, self.BOOST_AMP)
        self.idle_t = 0.0
        self.puni.happy = 1.0
        self.puni.sq = min(1.25, self.puni.sq + 0.45)
        self.puni.sq_v = 0.0
        self.play(2, SND_NOTE_BASE + (self.stars - 1))
        self.play(3, SND_BOING)
        self._ring(self.CX, self.MAT_Y - 8.0, 8.0, 42.0, WHITE, 0.28)
        self._burst_all(self.CX, self.PUNI_Y - 4.0, n=6, speed=54.0,
                        colors=(PINK, YELLOW, WHITE, MINT))
        self._hearts(self.CX, self.PUNI_Y - 28.0, n=1)
        if self.stars >= self.STARS_NEEDED:
            self._start_party()

    def _start_party(self):
        self.party_t = self.PARTY_LEN
        self.stars = self.STARS_NEEDED
        self.amp = 52.0
        self._confetti(36)
        self._hearts(self.CX, 78.0, n=4)
        self._ring(self.CX, 106.0, 12.0, 100.0, YELLOW, 0.5)
        self.queue(0.05, 3, SND_CLEAN)
        self.queue(0.32, 3, SND_FANFARE)
        self.puni.happy = 2.2

    def update(self, dt, inp):
        self.puni.update(dt)
        prev_z = self.puni.z
        self.phase += dt * self.RATE
        if self.party_t > 0.0:
            self.party_t = max(0.0, self.party_t - dt)
            self.idle_t = 0.0
            if inp.pressed:
                self._ring(inp.px, inp.py, 4.0, 24.0, WHITE, 0.28)
                self._burst_all(inp.px, inp.py, n=6, speed=48.0)
                self.play(3, SND_POP)
            elif inp.any_pressed:
                self._burst_all(120.0 + self.rng.uniform(-50.0, 50.0),
                                100.0 + self.rng.uniform(-24.0, 20.0), n=6, speed=48.0)
                self.play(2, SND_NOTE_BASE + (self.note_i % 8))
                self.play(3, SND_BOING)
                self.note_i += 1
            self.amp = max(44.0, self.amp - dt * 4.0)
            if self.party_t == 0.0:
                self._new_round()
                self.play(3, SND_POP)
                self._ring(self.CX, self.MAT_Y - 4.0, 8.0, 46.0, WHITE, 0.3)
                self.puni.happy = 0.0
        else:
            self.amp += (self.BASE_AMP - self.amp) * min(1.0, dt * 1.6)
            if inp.pressed or inp.any_pressed:
                self._boost()
            if inp.pressed or inp.held or inp.any_pressed:
                self.idle_t = 0.0
            else:
                self.idle_t += dt
        wave = abs(math.sin(self.phase))
        z = self.amp * wave
        if prev_z > 2.0 and z < 2.5:
            self.puni.sq = min(1.25, self.puni.sq + 0.35)
            self.puni.sq_v = 0.0
        self.puni.x, self.puni.y = self.CX, self.PUNI_Y
        self.puni.tx, self.puni.ty = self.CX, self.PUNI_Y
        self.puni.z = z
        self.puni.vz = 0.0
        self._update_particles(dt)

    def draw(self):
        t = self.app.time
        draw_day_bg(t, self.clouds, FLOWERS, TUFTS)
        # party bunting above the trampoline
        pyxel.line(22, 42, 120, 52, BROWN)
        pyxel.line(120, 52, 218, 42, BROWN)
        for k in range(7):
            fx = 34 + k * 25
            fy = 44 + int(round(math.sin((k + 0.5) / 7.0 * math.pi) * 7.0))
            col = (PINK, YELLOW, MINT, SLATE, PINK, YELLOW, MINT)[k]
            pyxel.tri(fx - 6, fy, fx + 6, fy, fx, fy + 8, NAVY)
            pyxel.tri(fx - 4, fy + 1, fx + 4, fy + 1, fx, fy + 6, col)
        z = self.puni.z
        # shadow and legs
        pyxel.elli(88, 164, 64, 8, TEAL)
        for lx, bx in ((84, 76), (156, 164), (98, 94), (142, 146)):
            pyxel.line(lx, 148, bx, 166, MAROON)
        # trampoline mat (sags a little when Puni lands)
        sag = int(round(2.5 * max(0.0, 1.0 - z / max(self.amp, 1.0))))
        pyxel.elli(68, 130 + sag, 104, 22, MAROON)
        pyxel.elli(71, 131 + sag, 98, 18, TEAL)
        pyxel.elli(76, 132 + sag, 88, 13, SLATE)
        pyxel.elli(84, 134 + sag, 72, 7, NAVY)
        for sx in range(84, 160, 12):
            pyxel.pset(sx, 146, YELLOW)
        # Puni's little shadow on the mat
        shw = max(10, 30 - int(z * 0.4))
        pyxel.elli(120 - shw // 2, self.MAT_Y - 3, shw, 5, TEAL)
        self.puni.draw(TEAL, shadow=False)
        self._draw_particles()
        if (self.idle_t > self.HINT_DELAY and self.party_t <= 0.0):
            self.draw_hand_hint(152.0, 112.0, t)
        draw_star_row(120.0, 14.0, self.STARS_NEEDED, self.stars, empty_col=NAVY, gap=12)


class PancakeActivity(Activity):
    """Tap the pan to flip pancakes, one by one, onto a growing stack."""

    STARS_NEEDED = 5
    PARTY_LEN = 2.2
    HINT_DELAY = 2.0
    FLIP_TIME = 0.62
    PAN = (56.0, 132.0)
    PLATE = (156.0, 146.0)

    def setup(self):
        self.idle_t = 0.0
        self._new_round()

    def _new_round(self):
        self.stars = 0
        self.note_i = 0
        self.party_t = 0.0
        self.stack = 0
        self.state = "ready"
        self.flipping = None
        self.idle_t = 0.0

    def enter(self):
        self.idle_t = 0.0

    def _stack_y(self, i):
        return 140.0 - i * 5.0

    def _flip(self):
        if self.state != "ready" or self.party_t > 0.0 or self.stack >= self.STARS_NEEDED:
            return
        i = self.stack
        self.flipping = {"t": 0.0, "i": i, "x0": self.PAN[0], "y0": self.PAN[1] - 8.0,
                         "x1": self.PLATE[0],
                         "y1": self._stack_y(i) - 6.0}
        self.state = "flip"
        self.idle_t = 0.0
        self.play(3, SND_TOK)
        self.play(3, SND_SWOOSH)

    def _land(self):
        f = self.flipping
        self.flipping = None
        self.state = "ready"
        self.stack += 1
        self.stars = min(self.STARS_NEEDED, self.stack)
        self.note_i = self.stars
        self.play(2, SND_NOTE_BASE + (self.stars - 1))
        self.play(3, SND_BOING)
        self._ring(f["x1"], f["y1"], 6.0, 32.0, WHITE, 0.26)
        self._burst_all(f["x1"], f["y1"] - 4.0, n=6, speed=46.0,
                        colors=(YELLOW, BROWN, CREAM, WHITE, PINK))
        self._hearts(f["x1"], f["y1"] - 20.0, n=1)
        if self.stack >= self.STARS_NEEDED:
            self._start_party()

    def _start_party(self):
        self.party_t = self.PARTY_LEN
        self.stars = self.STARS_NEEDED
        self._confetti(38)
        self._hearts(156.0, 100.0, n=4)
        self._ring(156.0, 128.0, 12.0, 96.0, YELLOW, 0.5)
        self.play(3, SND_CLEAN)
        self.queue(0.06, 3, SND_BELL)
        self.queue(0.34, 3, SND_FANFARE)

    def update(self, dt, inp):
        if self.party_t > 0.0:
            self.party_t = max(0.0, self.party_t - dt)
            self.idle_t = 0.0
            if inp.pressed:
                self._ring(inp.px, inp.py, 4.0, 24.0, WHITE, 0.28)
                self._burst_all(inp.px, inp.py, n=6, speed=48.0)
                self.play(3, SND_POP)
            elif inp.any_pressed:
                self._burst_all(120.0 + self.rng.uniform(-50.0, 50.0),
                                104.0 + self.rng.uniform(-24.0, 20.0), n=6, speed=48.0)
                self.play(2, SND_NOTE_BASE + (self.note_i % 8))
                self.note_i += 1
            if self.party_t == 0.0:
                self._new_round()
                self.play(3, SND_POP)
                self._ring(156.0, 140.0, 8.0, 46.0, WHITE, 0.3)
            self._update_particles(dt)
            return
        if self.state == "flip":
            f = self.flipping
            f["t"] += dt
            if f["t"] >= self.FLIP_TIME:
                self._land()
            elif inp.pressed or inp.any_pressed:
                self._ring(inp.px, inp.py, 3.0, 14.0, WHITE, 0.2)
                self.idle_t = 0.0
        elif inp.pressed or inp.any_pressed:
            self._flip()
        if inp.pressed or inp.held or inp.any_pressed:
            self.idle_t = 0.0
        else:
            self.idle_t += dt
        self._update_particles(dt)

    def _draw_pancake(self, x, y, rw=22.0, top=True):
        xi, yi = int(round(x)), int(round(y))
        w = max(6, int(round(rw * 2)))
        pyxel.elli(xi - w // 2 - 1, yi - 7, w + 2, 13, MAROON)
        pyxel.elli(xi - w // 2, yi - 6, w, 11, BROWN)
        if top and w > 20:
            pyxel.elli(xi - w // 2 + 3, yi - 6, w - 6, 6, YELLOW)
            pyxel.elli(xi - w // 2 + 3, yi - 6, w - 6, 3, CREAM)

    def draw(self):
        t = self.app.time
        # cosy kitchen wall with polka dots
        pyxel.rect(0, 0, WIDTH, HEIGHT, CREAM)
        for gy in range(38, 126, 26):
            for gx in range(12 + (gy // 26 % 2) * 12, WIDTH, 24):
                pyxel.circ(gx, gy, 1, PINK)
        # little shelf with jars on the right
        pyxel.rect(154, 38, 76, 5, BROWN)
        pyxel.rect(154, 42, 76, 1, MAROON)
        for jx, lid, body in ((166, PINK, YELLOW), (190, MINT, WHITE), (212, CRIMSON, LGRAY)):
            pyxel.rect(jx, 28, 14, 11, NAVY)
            pyxel.rect(jx + 1, 29, 12, 9, body)
            pyxel.rect(jx, 26, 14, 3, lid)
            pyxel.pset(jx + 3, 31, WHITE)
        # counter
        pyxel.rect(0, 132, WIDTH, 48, BROWN)
        pyxel.rect(0, 132, WIDTH, 4, MAROON)
        for cxp in range(20, WIDTH, 44):
            pyxel.line(cxp, 138, cxp, 180, MAROON)
            pyxel.circ(cxp + 22, 146, 2, NAVY)
        # stove ring and frying pan
        pyxel.elli(32, 134, 50, 9, NAVY)
        pyxel.rect(4, 135, 28, 6, MAROON)
        pyxel.rect(4, 135, 28, 2, BROWN)
        pyxel.elli(28, 128, 58, 15, NAVY)
        pyxel.elli(30, 129, 54, 12, LGRAY)
        pyxel.elli(36, 131, 42, 8, NAVY)
        if self.state == "ready" and self.party_t <= 0.0 and self.stack < self.STARS_NEEDED:
            for k in range(3):
                sx = 44 + k * 11 + int(round(math.sin(t * 3.0 + k) * 2.0))
                sy = 124 - int((t * 14.0 + k * 9.0) % 10.0)
                pyxel.pset(sx, sy, WHITE if k % 2 == 0 else LGRAY)
        # plate
        pyxel.elli(124, 144, 64, 12, MAROON)
        pyxel.elli(127, 145, 58, 9, WHITE)
        pyxel.elli(134, 147, 44, 5, LGRAY)
        # pancake stack
        for i in range(self.stack):
            y = self._stack_y(i)
            self._draw_pancake(self.PLATE[0], y, 22.0, top=(i == self.stack - 1))
        if self.stack >= self.STARS_NEEDED:
            top_y = self._stack_y(self.STARS_NEEDED - 1) - 5.0
            pyxel.elli(142, int(top_y) - 1, 26, 6, CRIMSON)
            pyxel.pset(148, int(top_y) + 4, CRIMSON)
            pyxel.pset(160, int(top_y) + 4, CRIMSON)
            pyxel.rect(150, int(top_y) - 6, 10, 6, YELLOW)
            pyxel.rect(150, int(top_y) - 6, 10, 2, CREAM)
            if self.party_t > 0.0:
                for k in range(4):
                    sx = 138 + k * 10 + int(round(math.sin(t * 4.0 + k) * 3.0))
                    sy = 112 - int((t * 22.0 + k * 9.0) % 34.0)
                    draw_bubble(sx, sy, 3, WHITE, hi=WHITE)
        # pancake flipping through the air
        if self.state == "flip" and self.flipping is not None:
            f = self.flipping
            u = clamp(f["t"] / self.FLIP_TIME, 0.0, 1.0)
            x = lerp(f["x0"], f["x1"], u)
            y = lerp(f["y0"], f["y1"], u) - math.sin(math.pi * u) * 62.0
            rw = 17.0 * abs(math.cos(u * math.pi * 3.0)) + 5.0
            self._draw_pancake(x, y, rw, top=(math.cos(u * math.pi * 3.0) > 0.0))
        self._draw_particles()
        if (self.idle_t > self.HINT_DELAY and self.party_t <= 0.0
                and self.state == "ready" and self.stack < self.STARS_NEEDED):
            self.draw_hand_hint(92.0, 114.0, t)
        draw_star_row(120.0, 14.0, self.STARS_NEEDED, self.stars, empty_col=NAVY, gap=12)


class CuckooActivity(Activity):
    """A friendly cuckoo clock: every tap pops the little bird out with a song."""

    STARS_NEEDED = 5
    PARTY_LEN = 2.2
    HINT_DELAY = 2.2
    CUCKOO_TIME = 0.6
    CX, CY = 120.0, 94.0

    def setup(self):
        self.dots = []
        for gy in range(18, 160, 26):
            for gx in range(12 + (gy // 26 % 2) * 14, WIDTH, 28):
                self.dots.append((gx, gy, PINK if (gx // 28 + gy // 26) % 2 == 0 else WHITE))
        self._new_round()
        self.idle_t = 0.0

    def _new_round(self):
        self.stars = 0
        self.hour = 0
        self.note_i = 0
        self.party_t = 0.0
        self.cuckoo_t = 0.0
        self.idle_t = 0.0

    def enter(self):
        self.idle_t = 0.0

    def _cuckoo(self):
        if self.party_t > 0.0 or self.cuckoo_t > 0.0 or self.hour >= self.STARS_NEEDED:
            return
        self.hour = min(self.STARS_NEEDED, self.hour + 1)
        self.stars = self.hour
        self.note_i = self.hour
        self.cuckoo_t = self.CUCKOO_TIME
        self.idle_t = 0.0
        self.play(3, SND_CUCKOO)
        self.play(2, SND_NOTE_BASE + (self.hour - 1))
        self._ring(120.0, 36.0, 6.0, 30.0, WHITE, 0.3)
        self._burst_all(120.0, 34.0, n=6, speed=44.0,
                        colors=(WHITE, YELLOW, PINK, LGRAY))
        self._hearts(146.0, 34.0, n=1)
        if self.hour >= self.STARS_NEEDED:
            self._start_party()

    def _start_party(self):
        self.party_t = self.PARTY_LEN
        self.stars = self.STARS_NEEDED
        self.cuckoo_t = 0.0
        self._confetti(38)
        self._hearts(120.0, 62.0, n=4)
        self._ring(120.0, 84.0, 12.0, 106.0, YELLOW, 0.5)
        self.queue(0.05, 3, SND_CLEAN)
        self.queue(0.26, 3, SND_CUCKOO)
        self.queue(0.46, 3, SND_FANFARE)

    def update(self, dt, inp):
        if self.party_t > 0.0:
            self.party_t = max(0.0, self.party_t - dt)
            self.idle_t = 0.0
            if inp.pressed:
                self._ring(inp.px, inp.py, 4.0, 24.0, WHITE, 0.28)
                self._burst_all(inp.px, inp.py, n=6, speed=48.0)
                self.play(3, SND_POP)
            elif inp.any_pressed:
                self._burst_all(120.0 + self.rng.uniform(-50.0, 50.0),
                                90.0 + self.rng.uniform(-24.0, 20.0), n=6, speed=48.0)
                self.play(2, SND_NOTE_BASE + (self.note_i % 8))
                self.play(3, SND_CUCKOO)
                self.note_i += 1
            if self.party_t == 0.0:
                self._new_round()
                self.play(3, SND_POP)
                self._ring(120.0, 88.0, 8.0, 50.0, WHITE, 0.3)
            self._update_particles(dt)
            return
        if self.cuckoo_t > 0.0:
            self.cuckoo_t = max(0.0, self.cuckoo_t - dt)
            if inp.pressed or inp.any_pressed:
                self._ring(inp.px, inp.py, 3.0, 14.0, WHITE, 0.2)
                self.idle_t = 0.0
        elif inp.pressed or inp.any_pressed:
            self._cuckoo()
        if inp.pressed or inp.held or inp.any_pressed:
            self.idle_t = 0.0
        else:
            self.idle_t += dt
        self._update_particles(dt)

    def draw(self):
        t = self.app.time
        pyxel.rect(0, 0, WIDTH, HEIGHT, SLATE)
        for dx, dy, col in self.dots:
            pyxel.circ(dx, dy, 1, col)
        pyxel.rect(0, 166, WIDTH, 14, MAROON)
        pyxel.rect(0, 166, WIDTH, 3, BROWN)
        for lx in range(0, WIDTH, 26):
            pyxel.line(lx, 169, lx + 8, 180, NAVY)
        party = self.party_t > 0.0
        # pendulum and weights swing behind the clock
        spd = 8.0 if party else 3.4
        swing = math.sin(t * spd) * (0.5 if party else 0.38)
        px_ = 120.0 + swing * 18.0
        pyxel.line(120, 138, int(round(px_)), 158, BROWN)
        pyxel.circ(int(round(px_)), 160, 6, NAVY)
        pyxel.circ(int(round(px_)), 160, 5, YELLOW)
        pyxel.circ(int(round(px_)) - 1, 158, 2, CREAM)
        for wx, wy, wc in ((104, 142, MAROON), (136, 138, BROWN)):
            pyxel.line(wx, 138, wx, wy, LGRAY)
            pyxel.rect(wx - 5, wy, 10, 16, NAVY)
            pyxel.rect(wx - 4, wy + 1, 8, 14, wc)
            pyxel.rect(wx - 4, wy + 1, 2, 14, CREAM)
        # roof
        pyxel.tri(62, 66, 178, 66, 120, 28, NAVY)
        pyxel.tri(67, 66, 173, 66, 120, 33, MAROON)
        pyxel.line(86, 56, 154, 56, BROWN)
        pyxel.line(102, 46, 138, 46, BROWN)
        pyxel.rect(59, 64, 122, 6, NAVY)
        pyxel.rect(61, 65, 118, 3, MAROON)
        # house body with carved leaves
        pyxel.rect(80, 68, 80, 72, NAVY)
        pyxel.rect(83, 68, 74, 69, BROWN)
        pyxel.rect(85, 70, 4, 66, MAROON)
        pyxel.rect(151, 70, 4, 66, MAROON)
        for lx, ly in ((91, 132), (149, 132), (91, 76), (149, 76)):
            pyxel.circ(lx, ly, 4, MAROON)
            pyxel.circ(lx, ly, 2, MINT)
        # clock face
        pyxel.circ(120, 96, 26, NAVY)
        pyxel.circ(120, 96, 24, CREAM)
        pyxel.circb(120, 96, 22, BROWN)
        for k in range(12):
            if k % 3 == 0:
                continue
            ang = k * math.tau / 12.0 - math.pi / 2.0
            tx = 120.0 + math.cos(ang) * 18.0
            ty = 96.0 + math.sin(ang) * 18.0
            pyxel.pset(int(round(tx)), int(round(ty)), NAVY)
        self.app.big_text("12", 120, 81, NAVY, scale=1)
        self.app.big_text("3", 136, 96, NAVY, scale=1)
        self.app.big_text("6", 120, 111, NAVY, scale=1)
        self.app.big_text("9", 104, 96, NAVY, scale=1)
        if party:
            hvis = (t * 6.0) % 12.0
        else:
            hvis = float(self.hour)
        ang = hvis * math.tau / 12.0 - math.pi / 2.0
        hx = 120.0 + math.cos(ang) * 12.0
        hy = 96.0 + math.sin(ang) * 12.0
        pyxel.line(120, 96, int(round(hx)), int(round(hy)), CRIMSON)
        pyxel.line(120, 97, int(round(hx)), int(round(hy + 1)), CRIMSON)
        pyxel.circ(120, 96, 3, NAVY)
        pyxel.circ(120, 96, 2, YELLOW)
        # little cuckoo dormer + door + bird
        open_ = self.cuckoo_t > 0.0 or party
        pyxel.rect(102, 24, 36, 26, NAVY)
        pyxel.rect(104, 26, 32, 22, BROWN)
        pyxel.rect(104, 26, 32, 3, MAROON)
        pyxel.rect(109, 30, 22, 15, NAVY)
        pyxel.rect(107, 44, 26, 3, MAROON)
        pyxel.rect(107, 44, 26, 1, BROWN)
        if open_:
            pyxel.rect(105, 30, 4, 15, CRIMSON)
            pyxel.rect(131, 30, 4, 15, CRIMSON)
            if self.cuckoo_t > 0.0:
                u = 1.0 - abs(self.cuckoo_t / self.CUCKOO_TIME - 0.5) * 2.0
                by = int(round(lerp(43.0, 30.0, clamp(u * 1.4, 0.0, 1.0))))
            else:
                by = 30 + int(round(abs(math.sin(t * 7.0)) * 3.0))
            self._draw_bird(120, by)
        else:
            pyxel.rect(109, 30, 11, 15, MAROON)
            pyxel.rect(120, 30, 11, 15, CRIMSON)
            pyxel.rect(109, 30, 11, 2, BROWN)
            pyxel.rect(120, 30, 11, 2, PINK)
            pyxel.pset(118, 37, YELLOW)
            pyxel.pset(121, 37, YELLOW)
        self._draw_particles()
        if (self.idle_t > self.HINT_DELAY and not party
                and self.cuckoo_t <= 0.0 and self.hour < self.STARS_NEEDED):
            self.draw_hand_hint(154.0, 48.0, t)
        draw_star_row(120.0, 14.0, self.STARS_NEEDED, self.stars, empty_col=NAVY, gap=12)

    def _draw_bird(self, x, y):
        y = int(round(y))
        pyxel.tri(x - 4, y - 1, x - 12, y - 5, x - 12, y + 3, NAVY)
        pyxel.tri(x - 5, y - 1, x - 10, y - 3, x - 10, y + 2, YELLOW)
        pyxel.circ(x, y, 7, NAVY)
        pyxel.circ(x, y, 6, YELLOW)
        pyxel.elli(x - 5, y - 1, 7, 5, BROWN)
        pyxel.tri(x + 5, y - 2, x + 5, y + 2, x + 11, y, BROWN)
        pyxel.pset(x + 2, y - 2, NAVY)
        pyxel.pset(x + 2, y - 3, WHITE)
        pyxel.rect(x - 1, y - 8, 3, 2, CRIMSON)
        pyxel.pset(x, y - 9, YELLOW)


class CurlingActivity(Activity):
    """Slide curling stones across the ice and into the house rings."""

    STARS_NEEDED = 5
    PARTY_LEN = 2.0
    HINT_DELAY = 2.0
    SLIDE_TIME = 0.9
    HOUSE = (120.0, 76.0)
    HOUSE_R = 32.0
    START_Y = 150.0
    STONE_COLS = (CRIMSON, YELLOW, CRIMSON, YELLOW, CRIMSON)

    def setup(self):
        self.ice = []
        for _ in range(16):
            self.ice.append((self.rng.uniform(20.0, 220.0), self.rng.uniform(36.0, 170.0),
                             self.rng.uniform(0.0, math.tau)))
        self._new_round()

    def _new_round(self):
        self.stars = 0
        self.note_i = 0
        self.party_t = 0.0
        self.stones = []
        self.sliding = None
        self.idle_t = 0.0

    def enter(self):
        self.idle_t = 0.0

    def _release(self):
        if self.sliding is not None or self.party_t > 0.0 or len(self.stones) >= self.STARS_NEEDED:
            return
        ang = self.rng.uniform(0.0, math.tau)
        rad = self.rng.uniform(5.0, 24.0)
        tx = self.HOUSE[0] + math.cos(ang) * rad
        ty = self.HOUSE[1] + math.sin(ang) * rad
        sx = 120.0 + self.rng.uniform(-36.0, 36.0)
        self.sliding = {"t": 0.0, "sx": sx, "sy": self.START_Y, "x": sx, "y": self.START_Y,
                        "tx": tx, "ty": ty, "curl": self.rng.uniform(-13.0, 13.0),
                        "col": self.STONE_COLS[len(self.stones) % len(self.STONE_COLS)]}
        self.idle_t = 0.0
        self.play(3, SND_SWOOSH)
        self._ring(sx, self.START_Y, 5.0, 26.0, WHITE, 0.26)

    def _land(self, sl):
        stone = {"x": sl["tx"], "y": sl["ty"], "col": sl["col"], "spin": 0.35}
        # gently nudge any stones that are already in the house
        for other in self.stones:
            dx, dy = other["x"] - stone["x"], other["y"] - stone["y"]
            d = math.hypot(dx, dy)
            if d < 21.0:
                if d < 0.01:
                    dx, dy, d = 0.0, -1.0, 1.0
                push = 21.0 - d
                other["x"] = clamp(other["x"] + dx / d * push, 18.0, 222.0)
                other["y"] = clamp(other["y"] + dy / d * push, 34.0, 138.0)
        self.stones.append(stone)
        self.sliding = None
        self.stars = min(self.STARS_NEEDED, self.stars + 1)
        self.note_i = self.stars
        self.idle_t = 0.0
        self.play(2, SND_NOTE_BASE + ((self.stars - 1) % 8))
        self.play(3, SND_TOK)
        self._ring(stone["x"], stone["y"], 8.0, 34.0, WHITE, 0.3)
        self._burst_all(stone["x"], stone["y"], n=7, speed=46.0,
                        colors=(stone["col"], WHITE, SLATE, YELLOW))
        self._hearts(stone["x"], stone["y"] - 20.0, n=1)
        if self.stars >= self.STARS_NEEDED:
            self._start_party()

    def _start_party(self):
        self.party_t = self.PARTY_LEN
        self.stars = self.STARS_NEEDED
        self._confetti(36)
        self._hearts(self.HOUSE[0], self.HOUSE[1] - 30.0, n=4)
        self._ring(self.HOUSE[0], self.HOUSE[1], 12.0, 92.0, YELLOW, 0.5)
        self.queue(0.05, 3, SND_CLEAN)
        self.queue(0.32, 3, SND_FANFARE)

    def update(self, dt, inp):
        for st in self.stones:
            if st["spin"] > 0.0:
                st["spin"] = max(0.0, st["spin"] - dt)
        if self.party_t > 0.0:
            self.party_t = max(0.0, self.party_t - dt)
            self.idle_t = 0.0
            if inp.pressed:
                self._ring(inp.px, inp.py, 4.0, 24.0, WHITE, 0.28)
                self._burst_all(inp.px, inp.py, n=6, speed=48.0)
                self.play(3, SND_POP)
            elif inp.any_pressed:
                self._burst_all(120.0 + self.rng.uniform(-50.0, 50.0),
                                96.0 + self.rng.uniform(-30.0, 24.0), n=6, speed=48.0)
                self.play(2, SND_NOTE_BASE + (self.note_i % 8))
                self.note_i += 1
            if self.party_t == 0.0:
                self._new_round()
                self.play(3, SND_POP)
                self._ring(self.HOUSE[0], self.HOUSE[1], 8.0, 46.0, WHITE, 0.3)
            self._update_particles(dt)
            return
        if self.sliding is not None:
            sl = self.sliding
            sl["t"] += dt
            u = min(1.0, sl["t"] / self.SLIDE_TIME)
            e = 1.0 - (1.0 - u) ** 2
            sl["x"] = lerp(sl["sx"], sl["tx"], e) + math.sin(math.pi * e) * sl["curl"]
            sl["y"] = lerp(sl["sy"], sl["ty"], e)
            if inp.pressed or inp.any_pressed:
                # sweeping!  a tiny push forward and a puff of ice crystals
                sl["t"] = min(sl["t"] + 0.04, self.SLIDE_TIME)
                self.idle_t = 0.0
                for _ in range(3):
                    self._emit("star", sl["x"] + self.rng.uniform(-10.0, 10.0),
                               sl["y"] + self.rng.uniform(0.0, 8.0),
                               vx=self.rng.uniform(-18.0, 18.0), vy=self.rng.uniform(-22.0, -4.0),
                               life=0.28, color=self.rng.choice((WHITE, SLATE)), size=1)
                self._ring(sl["x"], sl["y"], 3.0, 16.0, WHITE, 0.2)
            if self.frame % 3 == 0:
                self._emit("star", sl["x"] + self.rng.uniform(-6.0, 6.0),
                           sl["y"] + 7.0, vx=0.0, vy=self.rng.uniform(4.0, 14.0),
                           life=0.3, color=self.rng.choice((WHITE, LGRAY)), size=1)
            if sl["t"] >= self.SLIDE_TIME:
                sl["t"] = self.SLIDE_TIME
                sl["x"], sl["y"] = sl["tx"], sl["ty"]
                self._land(sl)
        elif inp.pressed or inp.any_pressed:
            self._release()
        if inp.pressed or inp.held or inp.any_pressed:
            self.idle_t = 0.0
        else:
            self.idle_t += dt
        self._update_particles(dt)

    def _draw_stone(self, x, y, col, spin=0.0):
        xi, yi = int(round(x)), int(round(y))
        pyxel.elli(xi - 10, yi + 7, 20, 5, NAVY)
        pyxel.circ(xi, yi + 1, 10, NAVY)
        pyxel.circ(xi, yi + 1, 9, LGRAY)
        pyxel.circ(xi, yi + 1, 6, col)
        pyxel.circ(xi - 2, yi - 2, 2, WHITE)
        # handle on top
        pyxel.rect(xi - 3, yi - 12, 6, 8, NAVY)
        pyxel.rect(xi - 2, yi - 11, 4, 6, col)
        pyxel.circ(xi, yi - 13, 3, NAVY)
        pyxel.circ(xi, yi - 13, 2, col)
        if spin > 0.0:
            sparkle(xi + 8, yi - 6, WHITE, 1)

    def draw(self):
        t = self.app.time
        # the ice rink
        pyxel.rect(0, 0, WIDTH, HEIGHT, SLATE)
        for ix, iy, ph in self.ice:
            x = ix + math.sin(t * 0.7 + ph) * 4.0
            if math.sin(t * 1.6 + ph) > 0.2:
                pyxel.line(int(x), int(iy), int(x) + 4, int(iy), WHITE)
            else:
                pyxel.pset(int(x), int(iy), LGRAY)
        pyxel.rect(0, 0, WIDTH, 5, WHITE)
        pyxel.line(14, 30, 14, 172, WHITE)
        pyxel.line(225, 30, 225, 172, WHITE)
        pyxel.rect(16, 116, 208, 2, CRIMSON)
        pyxel.line(120, 32, 120, 42, WHITE)
        pyxel.line(120, 110, 120, 132, WHITE)
        pyxel.line(70, 76, 84, 76, WHITE)
        pyxel.line(156, 76, 170, 76, WHITE)
        # the house (target rings)
        hx, hy = int(self.HOUSE[0]), int(self.HOUSE[1])
        pyxel.circ(hx, hy, 33, WHITE)
        pyxel.circ(hx, hy, 32, NAVY)
        pyxel.circ(hx, hy, 31, SLATE)
        pyxel.circ(hx, hy, 25, WHITE)
        pyxel.circ(hx, hy, 18, CRIMSON)
        pyxel.circ(hx, hy, 11, WHITE)
        pyxel.circ(hx, hy, 5, SLATE)
        # snow banks in the corners
        pyxel.elli(-22, 164, 100, 26, WHITE)
        pyxel.elli(162, 166, 100, 24, WHITE)
        pyxel.elli(-10, 172, 70, 14, LGRAY)
        pyxel.elli(180, 172, 70, 12, LGRAY)
        for sx in (16, 30, 206, 222):
            sparkle(sx, 174, WHITE, 1)
        # stones resting in the house
        for st in sorted(self.stones, key=lambda q: q["y"]):
            self._draw_stone(st["x"], st["y"], st["col"], st["spin"])
        if self.sliding is not None:
            self._draw_stone(self.sliding["x"], self.sliding["y"], self.sliding["col"])
        self._draw_particles()
        if (self.idle_t > self.HINT_DELAY and self.party_t <= 0.0
                and self.sliding is None and self.stars < self.STARS_NEEDED):
            self.draw_hand_hint(154.0, 144.0, t)
        draw_star_row(120.0, 14.0, self.STARS_NEEDED, self.stars, empty_col=NAVY, gap=12)


class BasketActivity(Activity):
    """Shoot soft basketballs through a swaying toy hoop."""

    STARS_NEEDED = 5
    PARTY_LEN = 2.0
    HINT_DELAY = 2.0
    FLY_TIME = 0.66
    HOOP_Y = 96.0
    HOOP_BASE_X = 150.0
    HOOP_SWAY = 20.0
    SHOOT_X, SHOOT_Y = 62.0, 134.0

    def setup(self):
        self.clouds = DEFAULT_CLOUDS
        self.puni = Creature(self, "puni", 40.0, 150.0, 15, 0.4)
        self.puni.move_t = 1e9
        self.puni.note_t = 1e9
        self.creatures = [self.puni]
        self._new_round()

    def _new_round(self):
        self.stars = 0
        self.note_i = 0
        self.party_t = 0.0
        self.state = "ready"
        self.fly = None
        self.want_party = False
        self.net_t = 0.0
        self.idle_t = 0.0

    def enter(self):
        self.idle_t = 0.0

    def _hoop_x(self, at_time):
        return self.HOOP_BASE_X + math.sin(at_time * 1.15) * self.HOOP_SWAY

    def _shoot(self):
        if self.state != "ready" or self.party_t > 0.0:
            return
        self.state = "fly"
        tx = self._hoop_x(self.app.time + self.FLY_TIME)
        self.fly = {"t": 0.0, "tx": tx, "scored": False,
                    "x": self.SHOOT_X, "y": self.SHOOT_Y}
        self.idle_t = 0.0
        self.play(3, SND_SWOOSH)
        self._ring(self.SHOOT_X, self.SHOOT_Y, 4.0, 20.0, WHITE, 0.22)

    def _ball_xy(self, f):
        u = clamp(f["t"] / self.FLY_TIME, 0.0, 1.0)
        x = lerp(self.SHOOT_X, f["tx"], u)
        v = 1.0 - u
        y = v * v * self.SHOOT_Y + 2.0 * u * v * 14.0 + u * u * 130.0
        return x, y

    def _start_party(self):
        self.party_t = self.PARTY_LEN
        self.stars = self.STARS_NEEDED
        hx = self._hoop_x(self.app.time)
        self._confetti(36)
        self._hearts(hx, 78.0, n=4)
        self._ring(hx, self.HOOP_Y, 12.0, 88.0, YELLOW, 0.5)
        self.queue(0.05, 3, SND_CLEAN)
        self.queue(0.32, 3, SND_FANFARE)
        self.puni.happy = 2.2
        if self.puni.z <= 0.3:
            self.puni.vz = 80.0

    def update(self, dt, inp):
        self.puni.update(dt)
        self.puni.x, self.puni.y = 40.0, 150.0
        self.puni.tx, self.puni.ty = 40.0, 150.0
        if self.net_t > 0.0:
            self.net_t = max(0.0, self.net_t - dt)
        if self.party_t > 0.0:
            self.party_t = max(0.0, self.party_t - dt)
            self.idle_t = 0.0
            if inp.pressed:
                self._ring(inp.px, inp.py, 4.0, 24.0, WHITE, 0.28)
                self._burst_all(inp.px, inp.py, n=6, speed=48.0)
                self.play(3, SND_POP)
            elif inp.any_pressed:
                self._burst_all(120.0 + self.rng.uniform(-50.0, 50.0),
                                102.0 + self.rng.uniform(-26.0, 20.0), n=6, speed=48.0)
                self.play(2, SND_NOTE_BASE + (self.note_i % 8))
                self.note_i += 1
            if self.puni.z <= 0.05 and self.frame % 16 == 0:
                self.puni.vz = 80.0
            if self.party_t == 0.0:
                self._new_round()
                self.play(3, SND_POP)
                self._ring(self._hoop_x(self.app.time), self.HOOP_Y, 8.0, 46.0, WHITE, 0.3)
                self.puni.happy = 0.0
            self._update_particles(dt)
            return
        if self.state == "fly":
            f = self.fly
            f["t"] += dt
            f["x"], f["y"] = self._ball_xy(f)
            u = f["t"] / self.FLY_TIME
            if not f["scored"] and u >= 0.82:
                f["scored"] = True
                self.stars = min(self.STARS_NEEDED, self.stars + 1)
                self.note_i = self.stars
                self.net_t = 0.4
                tx = f["tx"]
                self.play(2, SND_NOTE_BASE + ((self.stars - 1) % 8))
                self.play(3, SND_SWISH)
                self._ring(tx, self.HOOP_Y + 2.0, 8.0, 30.0, WHITE, 0.28)
                self._burst_all(tx, self.HOOP_Y, n=7, speed=50.0,
                                colors=(CRIMSON, YELLOW, WHITE, MINT))
                self._hearts(tx, self.HOOP_Y - 18.0, n=1)
                if self.stars >= self.STARS_NEEDED:
                    self.want_party = True
            elif inp.pressed or inp.any_pressed:
                self._ring(inp.px, inp.py, 3.0, 14.0, WHITE, 0.2)
                self.idle_t = 0.0
            if u >= 1.0:
                self.state = "ready"
                self.fly = None
                if self.want_party:
                    self.want_party = False
                    self._start_party()
        elif inp.pressed or inp.any_pressed:
            self._shoot()
        if inp.pressed or inp.held or inp.any_pressed:
            self.idle_t = 0.0
        else:
            self.idle_t += dt
        self._update_particles(dt)

    def _draw_ball(self, x, y):
        xi, yi = int(round(x)), int(round(y))
        pyxel.circ(xi, yi, 8, NAVY)
        pyxel.circ(xi, yi, 7, BROWN)
        pyxel.line(xi - 6, yi, xi + 6, yi, MAROON)
        pyxel.line(xi, yi - 6, xi, yi + 6, MAROON)
        pyxel.line(xi - 4, yi - 4, xi - 2, yi - 6, MAROON)
        pyxel.pset(xi - 3, yi - 3, CREAM)
        pyxel.pset(xi + 3, yi + 3, CREAM)

    def draw(self):
        t = self.app.time
        draw_day_bg(t, self.clouds, FLOWERS, TUFTS)
        # wooden court floor
        pyxel.rect(0, 146, WIDTH, 34, BROWN)
        pyxel.rect(0, 146, WIDTH, 3, MAROON)
        for wx in range(0, WIDTH, 24):
            pyxel.line(wx, 150, wx + 7, 180, MAROON)
        pyxel.line(0, 162, WIDTH, 162, CREAM)
        pyxel.elli(16, 152, 48, 20, CREAM)
        pyxel.elli(20, 154, 40, 16, BROWN)
        # toy hoop on its little wheeled stand
        hx = int(round(self._hoop_x(t)))
        pyxel.elli(hx + 2, 160, 36, 7, TEAL)
        # Puni throwing
        pyxel.elli(24, 160, 32, 6, MAROON)
        self.puni.draw(MAROON, shadow=False)
        # stand, backboard and rim
        pyxel.rect(hx + 20, 94, 5, 58, NAVY)
        pyxel.rect(hx + 21, 94, 3, 58, LGRAY)
        pyxel.rect(hx + 8, 151, 30, 9, NAVY)
        pyxel.rect(hx + 10, 152, 26, 6, CRIMSON)
        pyxel.circ(hx + 13, 162, 5, NAVY)
        pyxel.circ(hx + 13, 162, 2, LGRAY)
        pyxel.circ(hx + 33, 162, 5, NAVY)
        pyxel.circ(hx + 33, 162, 2, LGRAY)
        pyxel.rect(hx + 10, 62, 9, 40, NAVY)
        pyxel.rect(hx + 11, 64, 6, 36, WHITE)
        pyxel.rect(hx + 12, 78, 4, 12, CRIMSON)
        # net
        wob = math.sin(t * 34.0) * 2.6 if self.net_t > 0.0 else 0.0
        for k in (-10, -5, 0, 5, 10):
            bx = hx + k * 0.62 + (wob if k > 0 else wob * 0.6 if k == 0 else -wob * 0.4)
            pyxel.line(hx + k, int(self.HOOP_Y) + 2, int(round(bx)), int(self.HOOP_Y) + 15, WHITE)
        pyxel.line(hx - 7, int(self.HOOP_Y) + 8, hx + 7, int(self.HOOP_Y) + 8, LGRAY)
        pyxel.line(hx - 5, int(self.HOOP_Y) + 12, hx + 5, int(self.HOOP_Y) + 12, LGRAY)
        pyxel.elli(hx - 15, int(self.HOOP_Y) - 3, 30, 7, NAVY)
        pyxel.elli(hx - 14, int(self.HOOP_Y) - 2, 28, 5, CRIMSON)
        pyxel.elli(hx - 11, int(self.HOOP_Y) - 2, 9, 2, PINK)
        # the ball
        if self.state == "fly" and self.fly is not None:
            self._draw_ball(self.fly["x"], self.fly["y"])
        else:
            bob = math.sin(t * 3.2) * 1.5
            self._draw_ball(self.SHOOT_X, self.SHOOT_Y + bob)
        self._draw_particles()
        if (self.idle_t > self.HINT_DELAY and self.party_t <= 0.0
                and self.state == "ready"):
            self.draw_hand_hint(98.0, 116.0, t)
        draw_star_row(120.0, 14.0, self.STARS_NEEDED, self.stars, empty_col=NAVY, gap=12)


class CannonActivity(Activity):
    """Fire a bouncy cannonball at a block pyramid and watch it scatter."""

    STARS_NEEDED = 5
    PARTY_LEN = 2.0
    HINT_DELAY = 2.0
    FLY_TIME = 0.42
    SMASH_TIME = 0.85
    MUZZLE = (68.0, 126.0)
    TARGET = (178.0, 128.0)
    TOWER = (
        (162.0, 144.0, CRIMSON), (180.0, 144.0, YELLOW), (198.0, 144.0, MINT),
        (171.0, 129.0, BROWN), (189.0, 129.0, SLATE),
        (180.0, 114.0, PURPLE),
    )

    def setup(self):
        self.clouds = DEFAULT_CLOUDS
        self.daisies = []
        for _ in range(7):
            left = self.rng.random() < 0.5
            x = self.rng.uniform(6.0, 22.0) if left else self.rng.uniform(218.0, 234.0)
            self.daisies.append((x, self.rng.uniform(124.0, 174.0),
                                 self.rng.choice((WHITE, YELLOW, PINK))))
        self._new_round()

    def _new_round(self):
        self.stars = 0
        self.note_i = 0
        self.party_t = 0.0
        self.state = "ready"
        self.ball = None
        self.smash_t = 0.0
        self.blocks = []
        self._build_blocks()
        self.idle_t = 0.0

    def _build_blocks(self):
        self.blocks = []
        for hx, hy, col in self.TOWER:
            self.blocks.append({"hx": hx, "hy": hy, "x": float(hx), "y": float(hy),
                                "vx": 0.0, "vy": 0.0, "col": col, "rest": True})

    def enter(self):
        self.idle_t = 0.0

    def _fire(self):
        if self.state != "ready" or self.party_t > 0.0:
            return
        self.state = "fire"
        self.ball = {"t": 0.0, "x": self.MUZZLE[0], "y": self.MUZZLE[1]}
        self.idle_t = 0.0
        self.play(3, SND_BOOM)
        self._ring(self.MUZZLE[0], self.MUZZLE[1], 6.0, 32.0, WHITE, 0.26)
        self._burst_all(self.MUZZLE[0], self.MUZZLE[1], n=8, speed=60.0,
                        colors=(WHITE, LGRAY, YELLOW, BROWN))
        for _ in range(5):
            self._emit("bubble", self.MUZZLE[0] + self.rng.uniform(-4.0, 8.0),
                       self.MUZZLE[1] - self.rng.uniform(-2.0, 6.0),
                       vy=-self.rng.uniform(10.0, 26.0), life=0.6,
                       color=self.rng.choice((WHITE, LGRAY)),
                       size=self.rng.choice((4, 5, 6)),
                       phase=self.rng.uniform(0.0, math.tau),
                       sway=self.rng.uniform(4.0, 8.0))

    def _smash(self):
        self.ball = None
        self.state = "smash"
        self.smash_t = self.SMASH_TIME
        self.stars = min(self.STARS_NEEDED, self.stars + 1)
        self.note_i = self.stars
        self.idle_t = 0.0
        tx, ty = self.TARGET
        self.play(2, SND_NOTE_BASE + ((self.stars - 1) % 8))
        self.play(3, SND_TOK)
        self._ring(tx, ty, 10.0, 58.0, WHITE, 0.3)
        self._burst_all(tx, ty, n=10, speed=72.0,
                        colors=(WHITE, YELLOW, PINK, SLATE, BROWN))
        self._hearts(tx, ty - 30.0, n=1)
        for b in self.blocks:
            if b["hx"] < 176.0:
                side = -1.0
            elif b["hx"] > 184.0:
                side = 1.0
            else:
                side = self.rng.choice((-1.0, 1.0))
            b["vx"] = side * self.rng.uniform(26.0, 76.0) + self.rng.uniform(-8.0, 8.0) + 6.0
            b["vy"] = -self.rng.uniform(70.0, 150.0)
            b["rest"] = False
        if self.stars >= self.STARS_NEEDED:
            self._start_party()

    def _start_party(self):
        self.party_t = self.PARTY_LEN
        self.stars = self.STARS_NEEDED
        self._confetti(38)
        self._hearts(180.0, 86.0, n=4)
        self._ring(180.0, 124.0, 12.0, 100.0, YELLOW, 0.5)
        self.queue(0.05, 3, SND_CLEAN)
        self.queue(0.32, 3, SND_FANFARE)

    def _update_blocks(self, dt):
        for b in self.blocks:
            if b["rest"]:
                continue
            b["vy"] += 420.0 * dt
            b["x"] += b["vx"] * dt
            b["y"] += b["vy"] * dt
            if b["y"] + 7.0 >= 152.0:
                b["y"] = 145.0
                if b["vy"] > 70.0:
                    b["vy"] = -b["vy"] * 0.35
                else:
                    b["vy"] = 0.0
                    b["vx"] *= 0.72
                if abs(b["vx"]) < 6.0:
                    b["vx"] = 0.0
                    b["rest"] = True
            if b["x"] < 12.0:
                b["x"] = 12.0
                b["vx"] = abs(b["vx"]) * 0.4
            elif b["x"] > 228.0:
                b["x"] = 228.0
                b["vx"] = -abs(b["vx"]) * 0.4

    def update(self, dt, inp):
        self._update_blocks(dt)
        if self.party_t > 0.0:
            self.party_t = max(0.0, self.party_t - dt)
            self.idle_t = 0.0
            if inp.pressed:
                self._ring(inp.px, inp.py, 4.0, 24.0, WHITE, 0.28)
                self._burst_all(inp.px, inp.py, n=6, speed=48.0)
                self.play(3, SND_POP)
            elif inp.any_pressed:
                self._burst_all(120.0 + self.rng.uniform(-50.0, 50.0),
                                100.0 + self.rng.uniform(-24.0, 20.0), n=6, speed=48.0)
                self.play(2, SND_NOTE_BASE + (self.note_i % 8))
                self.note_i += 1
            if self.party_t == 0.0:
                self._new_round()
                self.play(3, SND_POP)
                self._ring(180.0, 124.0, 8.0, 46.0, WHITE, 0.3)
            self._update_particles(dt)
            return
        if self.state == "fire":
            b = self.ball
            b["t"] += dt
            u = min(1.0, b["t"] / self.FLY_TIME)
            b["x"] = lerp(self.MUZZLE[0], self.TARGET[0], u)
            b["y"] = lerp(self.MUZZLE[1], self.TARGET[1], u) - math.sin(math.pi * u) * 26.0
            if inp.pressed or inp.any_pressed:
                self._ring(inp.px, inp.py, 3.0, 14.0, WHITE, 0.2)
                self.idle_t = 0.0
            if u >= 1.0:
                self._smash()
        elif self.state == "smash":
            self.smash_t = max(0.0, self.smash_t - dt)
            if inp.pressed or inp.any_pressed:
                self._ring(inp.px, inp.py, 3.0, 14.0, WHITE, 0.2)
                self.idle_t = 0.0
            if self.smash_t == 0.0:
                self._build_blocks()
                self.state = "ready"
                self.play(3, SND_POP)
                self._ring(180.0, 128.0, 8.0, 46.0, WHITE, 0.28)
        elif inp.pressed or inp.any_pressed:
            self._fire()
        if inp.pressed or inp.held or inp.any_pressed:
            self.idle_t = 0.0
        else:
            self.idle_t += dt
        self._update_particles(dt)

    def _draw_cannon(self):
        # shadow, carriage and wheel
        pyxel.elli(24, 152, 50, 10, TEAL)
        pyxel.tri(30, 148, 58, 148, 42, 130, NAVY)
        pyxel.tri(33, 146, 55, 146, 43, 133, MAROON)
        # barrel (a chunky diagonal tube pointing up-right)
        def tube(hw, col):
            dx, dy = 0.894, -0.447      # along the barrel toward the muzzle
            nx, ny = 0.447, 0.894       # across the barrel
            bx, by = 38.0, 141.0
            mx, my = self.MUZZLE
            b1 = (bx + nx * hw, by + ny * hw)
            b2 = (bx - nx * hw, by - ny * hw)
            m1 = (mx + nx * hw, my + ny * hw)
            m2 = (mx - nx * hw, my - ny * hw)
            pyxel.tri(int(b1[0]), int(b1[1]), int(b2[0]), int(b2[1]), int(m1[0]), int(m1[1]), col)
            pyxel.tri(int(b2[0]), int(b2[1]), int(m1[0]), int(m1[1]), int(m2[0]), int(m2[1]), col)
        tube(8.0, NAVY)
        tube(5.5, BLUE)
        pyxel.line(42, 139, 64, 128, LGRAY)
        pyxel.circ(68, 126, 7, NAVY)
        pyxel.circ(68, 126, 5, BROWN)
        pyxel.circ(68, 126, 3, NAVY)
        pyxel.circ(26, 127, 2, YELLOW)
        # wheel
        pyxel.circ(42, 150, 11, NAVY)
        pyxel.circ(42, 150, 8, MAROON)
        pyxel.circ(42, 150, 3, LGRAY)
        for k in range(4):
            ang = k * math.tau / 4.0 + 0.4
            pyxel.line(42, 150, int(42 + math.cos(ang) * 8), int(150 + math.sin(ang) * 8), MAROON)

    def _draw_block(self, b):
        x, y = int(round(b["x"])), int(round(b["y"]))
        pyxel.rect(x - 9, y - 8, 18, 16, NAVY)
        pyxel.rect(x - 8, y - 7, 16, 14, b["col"])
        pyxel.rect(x - 8, y - 7, 16, 3, WHITE if b["col"] != YELLOW else CREAM)
        pyxel.rect(x - 8, y - 7, 3, 14, WHITE if b["col"] != YELLOW else CREAM)
        pyxel.circ(x + 1, y + 1, 2, CREAM)
        pyxel.pset(x + 1, y + 1, MAROON)

    def draw(self):
        t = self.app.time
        draw_day_bg(t, self.clouds, (), ())
        # a few daisies at the edges of the meadow
        for fx, fy, fc in self.daisies:
            x, y = int(fx), int(fy)
            pyxel.line(x, y, x, y + 4, TEAL)
            pyxel.circ(x, y, 2, fc)
            pyxel.pset(x, y, YELLOW)
        # little flag behind the tower
        pyxel.line(212, 112, 212, 152, MAROON)
        pyxel.tri(213, 112, 213, 122, 226, 117, PINK)
        pyxel.tri(213, 112, 213, 122, 226, 117, CRIMSON)
        self._draw_cannon()
        for b in self.blocks:
            self._draw_block(b)
        if self.state == "fire" and self.ball is not None:
            bx, by = int(round(self.ball["x"])), int(round(self.ball["y"]))
            pyxel.circ(bx, by, 6, NAVY)
            pyxel.circ(bx, by, 5, LGRAY)
            pyxel.circ(bx - 1, by - 1, 2, WHITE)
        self._draw_particles()
        if (self.idle_t > self.HINT_DELAY and self.party_t <= 0.0
                and self.state == "ready"):
            self.draw_hand_hint(102.0, 136.0, t)
        draw_star_row(120.0, 14.0, self.STARS_NEEDED, self.stars, empty_col=NAVY, gap=12)


class RingActivity(Activity):
    """Toss colourful rings onto three festival bottles."""

    STARS_NEEDED = 5
    PARTY_LEN = 2.0
    HINT_DELAY = 2.0
    FLY_TIME = 0.55
    PEG_XS = (78.0, 120.0, 162.0)
    PEG_TOP_Y = 102.0
    BOTTLE_COLS = (MINT, YELLOW, PINK)
    RING_COLS = (CRIMSON, YELLOW, MINT, SLATE, PINK)

    def setup(self):
        self.clouds = DEFAULT_CLOUDS
        self._new_round()

    def _new_round(self):
        self.stars = 0
        self.note_i = 0
        self.party_t = 0.0
        self.rings = []
        self.fly = None
        self.idle_t = 0.0

    def enter(self):
        self.idle_t = 0.0

    def _peg_at(self, px):
        best, best_d = 0, 1e9
        for i, x in enumerate(self.PEG_XS):
            d = abs(px - x)
            if d < best_d:
                best, best_d = i, d
        return best

    def _ring_y(self, peg, count_before):
        return self.PEG_TOP_Y + 6.0 + count_before * 2.0

    def _toss(self, peg):
        if self.fly is not None or self.party_t > 0.0 or len(self.rings) >= self.STARS_NEEDED:
            return
        on_peg = sum(1 for r in self.rings if r["peg"] == peg)
        self.fly = {"t": 0.0, "peg": peg,
                    "x0": 120.0 + self.rng.uniform(-20.0, 20.0), "y0": 168.0,
                    "tx": self.PEG_XS[peg], "ty": self._ring_y(peg, on_peg),
                    "col": self.RING_COLS[len(self.rings) % len(self.RING_COLS)],
                    "x": 120.0, "y": 168.0}
        self.idle_t = 0.0
        self.play(3, SND_SWOOSH)

    def _land(self, f):
        ring = {"peg": f["peg"], "x": f["tx"], "y": f["ty"],
                "col": f["col"], "spin": 0.35}
        self.rings.append(ring)
        self.fly = None
        self.stars = min(self.STARS_NEEDED, self.stars + 1)
        self.note_i = self.stars
        self.idle_t = 0.0
        self.play(2, SND_NOTE_BASE + ((self.stars - 1) % 8))
        self.play(3, SND_TOK)
        self.play(3, SND_SPARKLE)
        self._ring(ring["x"], ring["y"], 6.0, 30.0, WHITE, 0.28)
        self._burst_all(ring["x"], ring["y"], n=7, speed=48.0,
                        colors=(ring["col"], WHITE, YELLOW, PINK))
        self._hearts(ring["x"], ring["y"] - 18.0, n=1)
        if self.stars >= self.STARS_NEEDED:
            self._start_party()

    def _start_party(self):
        self.party_t = self.PARTY_LEN
        self.stars = self.STARS_NEEDED
        self._confetti(36)
        self._hearts(120.0, 78.0, n=4)
        self._ring(120.0, 110.0, 12.0, 92.0, YELLOW, 0.5)
        self.queue(0.05, 3, SND_CLEAN)
        self.queue(0.32, 3, SND_FANFARE)

    def update(self, dt, inp):
        for r in self.rings:
            if r["spin"] > 0.0:
                r["spin"] = max(0.0, r["spin"] - dt)
        if self.party_t > 0.0:
            self.party_t = max(0.0, self.party_t - dt)
            self.idle_t = 0.0
            if inp.pressed:
                self._ring(inp.px, inp.py, 4.0, 24.0, WHITE, 0.28)
                self._burst_all(inp.px, inp.py, n=6, speed=48.0)
                self.play(3, SND_POP)
            elif inp.any_pressed:
                self._burst_all(120.0 + self.rng.uniform(-50.0, 50.0),
                                94.0 + self.rng.uniform(-24.0, 20.0), n=6, speed=48.0)
                self.play(2, SND_NOTE_BASE + (self.note_i % 8))
                self.note_i += 1
            if self.party_t == 0.0:
                self._new_round()
                self.play(3, SND_POP)
                self._ring(120.0, 112.0, 8.0, 46.0, WHITE, 0.3)
            self._update_particles(dt)
            return
        if self.fly is not None:
            f = self.fly
            f["t"] += dt
            u = min(1.0, f["t"] / self.FLY_TIME)
            f["x"] = lerp(f["x0"], f["tx"], u)
            f["y"] = lerp(f["y0"], f["ty"], u) - math.sin(math.pi * u) * 64.0
            if self.frame % 2 == 0:
                self._emit("star", f["x"] + self.rng.uniform(-6.0, 6.0),
                           f["y"] + self.rng.uniform(-5.0, 5.0),
                           vx=0.0, vy=self.rng.uniform(4.0, 14.0), life=0.25,
                           color=self.rng.choice((WHITE, YELLOW)), size=1)
            if inp.pressed or inp.any_pressed:
                self._ring(inp.px, inp.py, 3.0, 14.0, WHITE, 0.2)
                self.idle_t = 0.0
            if u >= 1.0:
                self._land(f)
        elif inp.pressed:
            self._toss(self._peg_at(inp.px))
        elif inp.any_pressed:
            self._toss(self.rng.randrange(len(self.PEG_XS)))
        if inp.pressed or inp.held or inp.any_pressed:
            self.idle_t = 0.0
        else:
            self.idle_t += dt
        self._update_particles(dt)

    def _draw_bottle(self, i):
        x = int(self.PEG_XS[i])
        col = self.BOTTLE_COLS[i]
        pyxel.elli(x - 12, 134, 24, 6, MAROON)
        pyxel.rect(x - 10, 113, 20, 26, NAVY)
        pyxel.rect(x - 8, 114, 16, 24, col)
        pyxel.rect(x - 6, 116, 3, 18, WHITE)
        pyxel.rect(x - 6, 122, 12, 9, CREAM)
        pyxel.circ(x, 126, 2, col)
        pyxel.rect(x - 4, 104, 8, 10, NAVY)
        pyxel.rect(x - 3, 105, 6, 9, col)
        pyxel.rect(x - 5, 101, 10, 4, NAVY)
        pyxel.rect(x - 4, 102, 8, 2, CRIMSON)
        sparkle(x + 8, 118, WHITE, 1)

    def _draw_ring(self, x, y, col, shine=False):
        xi, yi = int(round(x)), int(round(y))
        for r in (11, 10, 9):
            pyxel.circb(xi, yi, r, col)
        pyxel.circb(xi, yi, 11, NAVY)
        pyxel.pset(xi - 7, yi - 7, WHITE)
        if shine:
            sparkle(xi + 9, yi - 8, WHITE, 1)

    def draw(self):
        t = self.app.time
        pyxel.rect(0, 0, WIDTH, HEIGHT, SLATE)
        pyxel.circ(208, 30, 13, YELLOW)
        pyxel.circ(203, 25, 4, CREAM)
        for cx0, cy0, sc, sp in self.clouds[:2]:
            cx = (cx0 + t * sp * 2.0) % (WIDTH + 70.0) - 35.0
            _cloud(cx, cy0 * 0.55 + 16.0, sc * 0.7, WHITE)
        pyxel.elli(-40, 96, 180, 44, TEAL)
        pyxel.elli(110, 98, 180, 42, TEAL)
        pyxel.elli(-20, 102, 150, 32, MINT)
        pyxel.elli(130, 104, 140, 28, MINT)
        pyxel.rect(0, 126, WIDTH, 54, MINT)
        pyxel.rect(0, 126, WIDTH, 2, TEAL)
        for fx, fy, fc in ((18, 160, PINK), (224, 166, YELLOW), (36, 174, WHITE),
                           (204, 152, PINK), (10, 144, YELLOW)):
            pyxel.line(fx, fy, fx, fy + 4, TEAL)
            pyxel.circ(fx, fy, 2, fc)
            pyxel.pset(fx, fy, YELLOW)
        # festival bunting
        pyxel.line(16, 36, 120, 46, BROWN)
        pyxel.line(120, 46, 224, 36, BROWN)
        for k in range(9):
            fx = 30 + k * 22
            fy = 37 + int(round(math.sin((k + 0.5) / 9.0 * math.pi) * 8.0))
            col = (PINK, YELLOW, MINT, SLATE)[k % 4]
            pyxel.tri(fx - 6, fy, fx + 6, fy, fx, fy + 8, NAVY)
            pyxel.tri(fx - 4, fy + 1, fx + 4, fy + 1, fx, fy + 6, col)
        # little festival stall
        for lx in (56, 178):
            pyxel.rect(lx, 160, 6, 18, MAROON)
        pyxel.rect(48, 161, 144, 15, NAVY)
        pyxel.rect(50, 162, 140, 13, BROWN)
        pyxel.rect(50, 162, 140, 2, MAROON)
        for sx in range(58, 186, 18):
            pyxel.line(sx, 165, sx + 6, 175, MAROON)
        pyxel.rect(46, 138, 148, 23, CREAM)
        for k in range(0, 148, 16):
            pyxel.rect(46 + k, 138, 8, 21, PINK)
        pyxel.rect(46, 138, 148, 3, MAROON)
        for k in range(10):
            cx = 52 + k * 15
            pyxel.circ(cx, 160, 6, PINK if k % 2 == 0 else CREAM)
        # the three bottles and the rings already hanging on them
        for i in range(len(self.PEG_XS)):
            self._draw_bottle(i)
        for r in sorted(self.rings, key=lambda q: q["y"]):
            self._draw_ring(r["x"], r["y"], r["col"], shine=r["spin"] > 0.0)
        if self.fly is not None:
            self._draw_ring(self.fly["x"], self.fly["y"], self.fly["col"], shine=True)
        self._draw_particles()
        if (self.idle_t > self.HINT_DELAY and self.party_t <= 0.0
                and self.fly is None and self.stars < self.STARS_NEEDED):
            self.draw_hand_hint(152.0, 130.0, t)
        draw_star_row(120.0, 14.0, self.STARS_NEEDED, self.stars, empty_col=NAVY, gap=12)


# ---------------------------------------------------------------------------
# Game catalogue: the single place to add, remove or reorder a game
# ---------------------------------------------------------------------------
# To ADD a game: write its Activity class and its MenuActivity._icon_<key>
# picture, then add ONE GameSpec row to GAME_SPECS below.  The scene index
# (1..N, menu = 0), the card deck, the icons and the shuffle list are all
# derived from this table.  To REMOVE a game: delete its row (and, if you
# like, its CARD_ORDER entry / class / icon).  See DEVELOPING.md for details.


class GameSpec:
    """Catalogue entry for one activity.

    key  card label, and the lookup key for App.scene_by_key / App.index_of()
    cls  Activity subclass (one instance is created at start-up)
    fill card top stripe and iris-wipe colour
    edge card border colour
    bgm  looping music track (0..5), copied onto the scene as scene.bgm
    """

    __slots__ = ("key", "cls", "fill", "edge", "bgm", "icon")

    def __init__(self, key, cls, fill, edge, bgm=0):
        self.key = key
        self.cls = cls
        self.fill = fill
        self.edge = edge
        self.bgm = bgm
        self.icon = "_icon_" + key.lower()


GAME_SPECS = (
    GameSpec("POKE", PokeActivity, PINK, CRIMSON, bgm=0),
    GameSpec("BALLOONS", BalloonActivity, YELLOW, BROWN, bgm=1),
    GameSpec("SCRIBBLE", ScribbleActivity, MINT, TEAL, bgm=0),
    GameSpec("BUBBLES", WashActivity, SLATE, NAVY, bgm=4),
    GameSpec("BLOCKS", BlocksActivity, YELLOW, MAROON, bgm=1),
    GameSpec("MUSIC", MusicActivity, PURPLE, NAVY, bgm=0),
    GameSpec("PEEKABOO", PeekabooActivity, MINT, NAVY, bgm=0),
    GameSpec("COLORING", ColoringActivity, PINK, PURPLE, bgm=0),
    GameSpec("MOLE", MoleActivity, BROWN, MAROON, bgm=1),
    GameSpec("TARGET", TargetActivity, CRIMSON, NAVY, bgm=1),
    GameSpec("AQUARIUM", AquariumActivity, SLATE, NAVY, bgm=0),
    GameSpec("DRIVE", DriveActivity, YELLOW, MAROON, bgm=0),
    GameSpec("SHAPES", ShapesActivity, GRAY, PURPLE, bgm=0),
    GameSpec("GARDEN", GardenActivity, PINK, TEAL, bgm=4),
    GameSpec("ROLL", RollActivity, SLATE, MAROON, bgm=1),
    GameSpec("PUCHI", PuchiActivity, YELLOW, PURPLE, bgm=1),
    GameSpec("DANCE", DanceActivity, PURPLE, CRIMSON, bgm=3),
    GameSpec("SLIDE", SlideActivity, SLATE, TEAL, bgm=0),
    GameSpec("DOKO", DokoActivity, MINT, PURPLE, bgm=5),
    GameSpec("FIREWORKS", FireworksActivity, NAVY, MAROON, bgm=2),
    GameSpec("SWING", SwingActivity, MINT, MAROON, bgm=3),
    GameSpec("TRAIN", TrainActivity, PINK, NAVY, bgm=3),
    GameSpec("PICNIC", PicnicActivity, YELLOW, TEAL, bgm=0),
    GameSpec("SNOWMAN", SnowmanActivity, SLATE, PURPLE, bgm=3),
    GameSpec("KAZU", KazuActivity, CREAM, BROWN, bgm=1),
    GameSpec("COUNT", CountActivity, PINK, PURPLE, bgm=1),
    GameSpec("COLOR", ColorActivity, MINT, MAROON, bgm=1),
    GameSpec("LETTER", LetterActivity, YELLOW, TEAL, bgm=1),
    GameSpec("PINBALL", PinballActivity, SLATE, NAVY, bgm=1),
    GameSpec("CATCH", CatchActivity, MINT, BROWN, bgm=4),
    GameSpec("ICE", IceActivity, PINK, BROWN, bgm=1),
    GameSpec("PIZZA", PizzaActivity, YELLOW, CRIMSON, bgm=1),
    GameSpec("BOWLING", BowlingActivity, CREAM, NAVY, bgm=5),
    GameSpec("DOMINO", DominoActivity, PURPLE, NAVY, bgm=1),
    GameSpec("FROG", FrogActivity, MINT, TEAL, bgm=1),
    GameSpec("EGG", EggActivity, YELLOW, BROWN, bgm=1),
    GameSpec("TEETH", TeethActivity, PINK, NAVY, bgm=2),
    GameSpec("FISHING", FishingActivity, SLATE, TEAL, bgm=2),
    GameSpec("STARS", StarsActivity, NAVY, PURPLE, bgm=2),
    GameSpec("RAINBOW", RainbowActivity, CREAM, PURPLE, bgm=2),
    GameSpec("ROCKET", RocketActivity, SLATE, CRIMSON, bgm=2),
    GameSpec("ROBOT", RobotActivity, GRAY, NAVY, bgm=3),
    GameSpec("PIANO", PianoActivity, PURPLE, BROWN, bgm=1),
    GameSpec("MAGIC", MagicActivity, PURPLE, CRIMSON, bgm=1),
    GameSpec("DOLPHIN", DolphinActivity, SLATE, NAVY, bgm=2),
    GameSpec("TRAMPOLINE", TrampolineActivity, MINT, CRIMSON, bgm=1),
    GameSpec("PANCAKE", PancakeActivity, YELLOW, MAROON, bgm=1),
    GameSpec("CUCKOO", CuckooActivity, BROWN, MAROON, bgm=2),
    GameSpec("CURLING", CurlingActivity, SLATE, TEAL, bgm=5),
    GameSpec("BASKET", BasketActivity, BROWN, NAVY, bgm=4),
    GameSpec("CANNON", CannonActivity, GRAY, MAROON, bgm=5),
    GameSpec("RING", RingActivity, MINT, PURPLE, bgm=4),
)


def _cards_from_catalogue(card_order):
    """Build MenuActivity.TILES / ICONS from GAME_SPECS and a card order.

    Keys missing from card_order are appended in catalogue order; keys that
    are not in the catalogue are ignored.  This keeps the menu working when a
    game is added or removed without touching CARD_ORDER.
    """
    by_key = {spec.key: spec for spec in GAME_SPECS}
    scene_of = {spec.key: i + 1 for i, spec in enumerate(GAME_SPECS)}
    ordered = []
    seen = set()
    for key in card_order:
        spec = by_key.get(key)
        if spec is not None and key not in seen:
            ordered.append(spec)
            seen.add(key)
    for spec in GAME_SPECS:
        if spec.key not in seen:
            ordered.append(spec)
            seen.add(spec.key)
    tiles = tuple((s.key, scene_of[s.key], s.fill, s.edge) for s in ordered)
    icons = tuple(s.icon for s in ordered)
    return tiles, icons


# ---------------------------------------------------------------------------
# Menu: a swipeable deck of big picture cards, built from GAME_SPECS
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
    """Four big picture cards per page (2×2), with page swipes.

    Swipe left and right anywhere on the cards to turn the page (the pages
    follow the finger and snap to rest), or tap the big round arrows, or the
    little page dots.  Tap any card to play it.  The arrow keys move a
    selection ring around the 2×2 grid and flip pages at the edges; Space /
    Enter opens the selected card.
    """

    CARD_W, CARD_H = 104, 64
    XS = (12, 124)
    YS = (23, 91)
    PER_PAGE = 4
    ICON_SCALE = 1.5
    ICON_CY = 34
    PAGE_STEP = WIDTH + 26
    ARROW_L = (15, 171)
    ARROW_R = (225, 171)
    ARROW_VIS = 9
    ARROW_HIT = 16.0
    DOT_Y = 171
    DOT_GAP = 11.0
    DOT_BAND = 10.0
    TAP_SLOP = 10.0
    FLICK_MIN = 24.0
    SNAP_K = 13.0
    HINT_DELAY = 1.6
    # Card deck order (keys from GAME_SPECS).  Any game not listed here is
    # appended in catalogue order, so a new game still gets a card.
    CARD_ORDER = (
        "POKE", "BALLOONS", "SCRIBBLE", "BUBBLES", "BLOCKS", "MUSIC", "PEEKABOO", "PINBALL",
        "MOLE", "TARGET", "AQUARIUM", "ICE", "SHAPES", "GARDEN", "ROLL", "KAZU",
        "DANCE", "SLIDE", "DOKO", "FIREWORKS", "SWING", "TRAIN", "PICNIC", "SNOWMAN",
        "PUCHI", "COUNT", "COLOR", "LETTER", "COLORING", "CATCH", "DRIVE", "PIZZA",
        "BOWLING", "DOMINO", "FROG", "EGG", "TEETH", "FISHING", "STARS", "RAINBOW",
        "ROCKET", "ROBOT", "PIANO", "MAGIC", "DOLPHIN", "TRAMPOLINE", "PANCAKE", "CUCKOO",
        "CURLING", "BASKET", "CANNON", "RING",
    )
    TILES, ICONS = _cards_from_catalogue(CARD_ORDER)

    def setup(self):
        self.n_pages = (len(self.TILES) + self.PER_PAGE - 1) // self.PER_PAGE
        self.card_of_scene = {tile[1]: i for i, tile in enumerate(self.TILES)}
        self.sel = 0
        self.page = 0.0        # target page (unbounded float, always whole)
        self.page_pos = 0.0    # page shown on screen (eased / dragged)
        self.drag = None
        self.idle_t = 0.0
        self.kbd = False
        self.clouds = DEFAULT_CLOUDS

    def enter(self):
        self.drag = None
        self.idle_t = 0.0
        self.kbd = False
        # stay on the page of the card that was just played
        self.page = float(int(self.sel // self.PER_PAGE))
        self.page_pos = self.page

    # ---- geometry --------------------------------------------------------
    def _tile_xy(self, i):
        j = i % self.PER_PAGE
        return self.XS[j % 2], self.YS[j // 2]

    def _tile_at_page(self, pg, px, py):
        base = (pg % self.n_pages) * self.PER_PAGE
        for j in range(self.PER_PAGE):
            i = base + j
            if i >= len(self.TILES):
                break
            x, y = self._tile_xy(i)
            if (x - 2 <= px <= x + self.CARD_W + 2
                    and y - 2 <= py <= y + self.CARD_H + 2):
                return i
        return None

    # ---- selection / page helpers ---------------------------------------
    def _go_page(self, delta):
        if self.drag is not None or delta == 0:
            return
        base = int(round(self.page))
        target = base + delta
        self.page = float(target)
        pg = target % self.n_pages
        max_cell = min(self.PER_PAGE, len(self.TILES) - pg * self.PER_PAGE) - 1
        cell = min(self.sel % self.PER_PAGE, max_cell)
        self.sel = pg * self.PER_PAGE + cell
        self.play(2, SND_NOTE_BASE + (pg % 8))

    def _jump_page(self, target_page, cell):
        if self.drag is not None:
            return
        base = int(round(self.page))
        pg = target_page % self.n_pages
        max_cell = min(self.PER_PAGE, len(self.TILES) - pg * self.PER_PAGE) - 1
        cell = max(0, min(max_cell, cell))
        new_sel = pg * self.PER_PAGE + cell
        if target_page != base or new_sel != self.sel:
            self.page = float(target_page)
            self.sel = new_sel
            self.play(2, SND_NOTE_BASE + (pg % 8))

    def _open(self, i):
        i %= len(self.TILES)
        self.sel = i
        self.page = float(i // self.PER_PAGE)
        self.page_pos = self.page
        self.drag = None
        self.idle_t = 0.0
        self.kbd = False
        self.play(3, SND_SPARKLE)
        self.play(2, SND_NOTE_BASE + (i % 8))
        x, y = self._tile_xy(i)
        self.app.start_wipe(self.TILES[i][1], x + self.CARD_W * 0.5,
                            y + self.CARD_H * 0.5, self.TILES[i][2])

    # ---- update ----------------------------------------------------------
    def update(self, dt, inp):
        down = bool(inp.held or inp.pressed)
        keys = bool(inp.left_p or inp.right_p or inp.up_p or inp.down_p or inp.confirm_p)
        active = bool(inp.pressed or inp.held or inp.any_pressed or keys)

        # ---- press: grab a card / grid, or hit the page controls ----------
        if inp.pressed and self.drag is None:
            self.kbd = False
            on_grid = self.YS[0] - 6.0 <= inp.py <= self.YS[1] + self.CARD_H + 6.0
            if on_grid:
                # a fresh press stops a page slide right where it rests
                sn = float(round(self.page_pos))
                if self.page_pos != sn or self.page != sn:
                    self.page_pos = sn
                    self.page = sn
                    pg = int(sn) % self.n_pages
                    max_cell = min(self.PER_PAGE, len(self.TILES) - pg * self.PER_PAGE) - 1
                    self.sel = pg * self.PER_PAGE + min(self.sel % self.PER_PAGE, max_cell)
                pg = int(self.page) % self.n_pages
                tile = self._tile_at_page(pg, inp.px, inp.py)
                if tile is not None:
                    self.sel = tile
                self.drag = {"x0": inp.px, "y0": inp.py, "page0": self.page_pos,
                             "tile": tile, "cell": self.sel % self.PER_PAGE,
                             "moved": False}
            else:
                lx, ly = self.ARROW_L
                rx, ry = self.ARROW_R
                if (inp.px - lx) ** 2 + (inp.py - ly) ** 2 <= self.ARROW_HIT ** 2:
                    self._ring(lx, ly, 5.0, 20.0, WHITE, 0.25)
                    self._go_page(-1)
                elif (inp.px - rx) ** 2 + (inp.py - ry) ** 2 <= self.ARROW_HIT ** 2:
                    self._ring(rx, ry, 5.0, 20.0, WHITE, 0.25)
                    self._go_page(1)
                elif (abs(inp.py - self.DOT_Y) <= self.DOT_BAND
                      and abs(inp.px - 120.0) <= self.n_pages * self.DOT_GAP * 0.5 + 5.0):
                    idx = int(round((inp.px - 120.0) / self.DOT_GAP
                                    + (self.n_pages - 1) * 0.5))
                    idx = max(0, min(self.n_pages - 1, idx))
                    cur = int(round(self.page)) % self.n_pages
                    delta = (idx - cur) % self.n_pages
                    if delta > self.n_pages // 2:
                        delta -= self.n_pages
                    if delta != 0:
                        self._go_page(delta)
                else:
                    self._ring(inp.px, inp.py, 2.0, 10.0, WHITE, 0.22)

        # ---- drag the pages with the finger --------------------------------
        if self.drag is not None:
            d = self.drag
            if inp.held:
                dx = inp.px - d["x0"]
                dy = inp.py - d["y0"]
                if not d["moved"] and (abs(dx) > self.TAP_SLOP or abs(dy) > self.TAP_SLOP):
                    d["moved"] = True
                if d["moved"]:
                    self.page_pos = d["page0"] - dx / self.PAGE_STEP
                    self.page = self.page_pos
                    pg = int(round(self.page_pos)) % self.n_pages
                    max_cell = min(self.PER_PAGE, len(self.TILES) - pg * self.PER_PAGE) - 1
                    new_sel = pg * self.PER_PAGE + min(d["cell"], max_cell)
                    if new_sel != self.sel:
                        self.sel = new_sel
                        self.play(2, SND_NOTE_BASE + (pg % 8))
                    if self.frame % 2 == 0:
                        self._emit("star", inp.px, inp.py,
                                   vx=self.rng.uniform(-8.0, 8.0),
                                   vy=self.rng.uniform(-10.0, 6.0), life=0.3,
                                   color=self.rng.choice((WHITE, YELLOW, PINK, MINT)),
                                   size=1)
            if not down:
                # finger lifted (or a synthetic click without a held frame)
                self.drag = None
                if d["moved"]:
                    dx = inp.px - d["x0"]
                    base = int(round(d["page0"]))
                    nearest = int(round(self.page_pos))
                    if abs(dx) >= self.FLICK_MIN and nearest == base:
                        # dragging left brings the next page in
                        nearest = base + (1 if dx < 0.0 else -1)
                    old_sel = self.sel
                    self.page = float(nearest)
                    pg = nearest % self.n_pages
                    max_cell = min(self.PER_PAGE, len(self.TILES) - pg * self.PER_PAGE) - 1
                    self.sel = pg * self.PER_PAGE + min(d["cell"], max_cell)
                    if self.sel != old_sel:
                        # a short flick that settles on the next page still chimes
                        self.play(3, SND_SPARKLE)
                        self.play(2, SND_NOTE_BASE + (pg % 8))
                elif d["tile"] is not None:
                    self._open(d["tile"])

        # ---- keyboard / gamepad ---------------------------------------------
        if self.drag is None and not inp.held and not inp.pressed:
            if inp.left_p or inp.right_p or inp.up_p or inp.down_p:
                self.kbd = True
                cur_page = int(round(self.page))
                j = self.sel % self.PER_PAGE
                col, row = j % 2, j // 2
                if inp.left_p:
                    if col == 0:
                        self._jump_page(cur_page - 1, row * 2 + 1)
                    else:
                        self._jump_page(cur_page, row * 2)
                elif inp.right_p:
                    if col == 1:
                        self._jump_page(cur_page + 1, row * 2)
                    else:
                        self._jump_page(cur_page, row * 2 + 1)
                else:
                    self._jump_page(cur_page, ((row + 1) % 2) * 2 + col)
                if self.drag is None:
                    self._update_particles(dt)
                    return
            if inp.confirm_p:
                self._open(self.sel)
                self._update_particles(dt)
                return

        # ---- ease the pages toward their resting page ------------------------
        if self.drag is None:
            k = min(1.0, dt * self.SNAP_K)
            if abs(self.page_pos - self.page) < 0.002:
                self.page_pos = self.page
            else:
                self.page_pos += (self.page - self.page_pos) * k
                if abs(self.page_pos - self.page) < 0.002:
                    self.page_pos = self.page

        if active:
            self.idle_t = 0.0
        else:
            self.idle_t += dt
        self._update_particles(dt)

    # ---- drawing ---------------------------------------------------------
    def _draw_card(self, i, off, selected, t):
        label, scene_idx, fill, edge = self.TILES[i]
        x, y = self._tile_xy(i)
        x += off
        pyxel.rect(x + 3, y + 4, self.CARD_W, self.CARD_H, BROWN)
        if selected:
            pulse = 1 if (self.frame // 8) % 2 == 0 else 0
            pyxel.rectb(x - 3 - pulse, y - 3 - pulse, self.CARD_W + 6 + pulse * 2,
                        self.CARD_H + 6 + pulse * 2, YELLOW)
            pyxel.rectb(x - 4 - pulse, y - 4 - pulse, self.CARD_W + 8 + pulse * 2,
                        self.CARD_H + 8 + pulse * 2, WHITE)
        pyxel.rect(x, y, self.CARD_W, self.CARD_H, edge)
        pyxel.rect(x + 2, y + 2, self.CARD_W - 4, self.CARD_H - 4, CREAM)
        pyxel.rect(x + 2, y + 2, self.CARD_W - 4, 4, fill)
        pen = ZoomPen(pyxel, x + self.CARD_W // 2, y + self.ICON_CY, self.ICON_SCALE)
        getattr(self, self.ICONS[i])(pen, 0, 0, t)

    def _draw_bars(self, t):
        for (ax, ay), dirn in ((self.ARROW_L, -1), (self.ARROW_R, 1)):
            bob = int(round(math.sin(t * 4.0 + (0.0 if dirn < 0 else math.pi)) * 1.4))
            cxx = ax + dirn * bob
            pyxel.circ(cxx, ay + 1, self.ARROW_VIS, MAROON)
            pyxel.circ(cxx, ay, self.ARROW_VIS, CREAM)
            pyxel.circb(cxx, ay, self.ARROW_VIS, MAROON)
            pyxel.circb(cxx, ay, self.ARROW_VIS - 1, MAROON)
            if dirn < 0:
                pyxel.tri(cxx - 3, ay, cxx + 3, ay - 5, cxx + 3, ay + 5, CRIMSON)
            else:
                pyxel.tri(cxx + 3, ay, cxx - 3, ay - 5, cxx - 3, ay + 5, CRIMSON)
        n = self.n_pages
        x0 = 120.0 - (n - 1) * self.DOT_GAP / 2.0
        active = int(round(self.page_pos)) % n
        for i in range(n):
            dx = int(round(x0 + i * self.DOT_GAP))
            if i == active:
                pyxel.circ(dx, self.DOT_Y, 4, WHITE)
                pyxel.circ(dx, self.DOT_Y, 3, CRIMSON)
            else:
                pyxel.circ(dx, self.DOT_Y, 2, MAROON)

    def draw(self):
        t = self.app.time
        draw_day_bg(t, self.clouds, FLOWERS, TUFTS)
        self.app.big_text("PUNI PLAYROOM", 120, 8, YELLOW, scale=2, shadow=BROWN)
        sparkle(60, 7, YELLOW if (self.frame // 6) % 2 == 0 else WHITE, 2)
        sparkle(180, 7, YELLOW if (self.frame // 6 + 1) % 2 == 0 else WHITE, 2)

        n = self.n_pages
        fld = int(math.floor(self.page_pos))
        target_pg = int(round(self.page))
        for k in range(fld - 1, fld + 3):
            off = int(round((k - self.page_pos) * self.PAGE_STEP))
            if off <= -WIDTH - 8 or off >= WIDTH + 8:
                continue
            pg = k % n
            base = pg * self.PER_PAGE
            for j in range(self.PER_PAGE):
                i = base + j
                if i >= len(self.TILES):
                    break
                selected = self.kbd and k == target_pg and i == self.sel
                self._draw_card(i, off, selected, t)

        self._draw_bars(t)

        # gentle pointing-hand hint on the selected card while everything rests
        if (self.idle_t > self.HINT_DELAY and self.drag is None
                and abs(self.page - self.page_pos) < 0.05):
            x, y = self._tile_xy(self.sel)
            hx, hy = x + 74, y + 36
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


    def _icon_shapes(self, g, cx, cy, t):
        bob = int(round(math.sin(t * 2.6) * 1.0))
        draw_shape(g, 0, cx - 9, cy + 2 + bob, 7.5, YELLOW, NAVY, face=True)
        draw_shape(g, 1, cx + 10, cy - 6, 6.3, MINT, NAVY)
        draw_shape(g, 2, cx + 10, cy + 10, 5.4, PINK, NAVY)
        sparkle(cx - 17, cy - 12, YELLOW, 1, g=g)

    def _icon_garden(self, g, cx, cy, t):
        sway = int(round(math.sin(t * 2.4) * 1.2))
        # terracotta pot
        g.rect(cx - 8, cy + 6, 16, 10, MAROON)
        g.rect(cx - 6, cy + 7, 12, 8, BROWN)
        g.rect(cx - 11, cy + 2, 22, 4, MAROON)
        g.rect(cx - 9, cy + 3, 18, 1, BROWN)
        # stem and leaves
        tx = cx + sway
        g.line(cx, cy + 2, tx, cy - 7, TEAL)
        g.line(cx + 1, cy + 2, tx + 1, cy - 7, MINT)
        g.elli(cx - 11, cy - 2, 8, 4, TEAL)
        g.elli(cx - 10, cy - 1, 6, 2, MINT)
        g.elli(cx + 3, cy - 4, 8, 4, TEAL)
        g.elli(cx + 4, cy - 3, 6, 2, MINT)
        # pink flower
        for k in range(6):
            ang = k * math.tau / 6.0 + 0.3
            g.circ(tx + math.cos(ang) * 5.0, cy - 7.5 + math.sin(ang) * 5.0, 4.2, CRIMSON)
        for k in range(6):
            ang = k * math.tau / 6.0 + 0.3
            g.circ(tx + math.cos(ang) * 5.0, cy - 7.5 + math.sin(ang) * 5.0, 3.2, PINK)
        g.circ(tx, cy - 7.5, 4.2, CRIMSON)
        g.circ(tx, cy - 7.5, 3.2, YELLOW)
        g.pset(tx - 1, cy - 9, NAVY)
        g.pset(tx + 1, cy - 9, NAVY)
        sparkle(cx + 16, cy - 13, YELLOW, 1, g=g)
        sparkle(cx - 16, cy - 11, WHITE, 1, g=g)

    def _icon_roll(self, g, cx, cy, t):
        bob = abs(math.sin(t * 3.2)) * 1.5
        for px_, py_ in ((-9, -8), (8, -6), (-6, 2), (10, 4), (0, -1)):
            g.circ(cx + px_, cy + py_, 2.6, NAVY)
            g.circ(cx + px_, cy + py_, 1.8, BROWN)
        for k in range(4):
            g.pset(cx - 15 + k * 2, cy - 15 + k * 3, SLATE)
        bx = cx - 3 + int(round(math.sin(t * 2.5) * 3.0))
        by = cy + 6 - int(round(bob))
        g.circ(bx, by, 6.5, NAVY)
        g.circ(bx, by, 5.2, YELLOW)
        g.circ(bx - 2, by - 2, 1.8, WHITE)
        g.elli(cx - 16, cy + 12, 14, 6, NAVY)
        g.elli(cx - 14, cy + 13, 10, 4, PINK)
        g.elli(cx + 2, cy + 12, 14, 6, NAVY)
        g.elli(cx + 4, cy + 13, 10, 4, MINT)
        sparkle(cx + 15, cy - 13, YELLOW, 1, g=g)

    def _icon_puchi(self, g, cx, cy, t):
        g.rect(cx - 16, cy - 11, 32, 23, NAVY)
        g.rect(cx - 14, cy - 9, 28, 19, LGRAY)
        for j in range(2):
            for i in range(3):
                bx = cx - 9 + i * 9
                by = cy - 5 + j * 9
                if (i, j) == (1, 0):
                    g.elli(bx - 3, by - 2, 7, 5, SLATE)
                    g.elli(bx - 2, by - 1, 5, 3, GRAY)
                else:
                    g.elli(bx - 4, by - 3, 8, 6, SLATE)
                    g.elli(bx - 3, by - 2, 6, 4, WHITE)
                    g.pset(bx - 2, by + 1, LGRAY)
        sparkle(cx + 15, cy - 12, YELLOW, 1, g=g)
        sparkle(cx - 15, cy + 12, WHITE, 1, g=g)

    def _icon_dance(self, g, cx, cy, t):
        hop = int(round(abs(math.sin(t * 4.0)) * 2.0))
        x, y = cx - 2, cy + 3 - hop
        draw_note(cx + 12, cy - 11, YELLOW, g=g)
        draw_note(cx - 11, cy - 13, WHITE, g=g)
        # raised arms
        g.line(x - 8, y - 3, x - 13, y - 8, CRIMSON)
        g.line(x + 8, y - 3, x + 13, y - 8, CRIMSON)
        g.circ(x - 13, y - 9, 2.2, CRIMSON)
        g.circ(x + 13, y - 9, 2.2, CRIMSON)
        # round dancing Puni
        g.circ(x, y, 12.5, CRIMSON)
        g.circ(x, y, 10.8, PINK)
        g.elli(x - 5, y + 2, 11, 7, CREAM)
        g.line(x, y - 11, x - 3, y - 14, CRIMSON)
        g.circ(x - 4, y - 14, 2.0, CRIMSON)
        for sx in (-1, 1):
            g.line(x + sx * 4 - 2, y - 1, x + sx * 4, y - 3, NAVY)
            g.line(x + sx * 4, y - 3, x + sx * 4 + 2, y - 1, NAVY)
            g.circ(x + sx * 7, y + 2, 1.8, CRIMSON)
        g.circ(x, y + 3, 3.5, NAVY)
        g.circ(x, y + 4, 2.0, PINK)
        # kicking feet
        g.line(x - 4, y + 11, x - 8, y + 14, CRIMSON)
        g.line(x + 4, y + 11, x + 8, y + 14, CRIMSON)
        sparkle(cx + 16, cy - 6, YELLOW, 1, g=g)

    def _icon_slide(self, g, cx, cy, t):
        # ladder
        g.rect(cx - 16, cy - 10, 3, 27, MAROON)
        g.rect(cx - 10, cy - 10, 3, 27, MAROON)
        for k in range(4):
            g.rect(cx - 13, cy - 6 + k * 6, 4, 2, BROWN)
        # platform
        g.rect(cx - 17, cy - 13, 12, 4, MAROON)
        g.rect(cx - 17, cy - 13, 12, 1, BROWN)
        # curving yellow chute (sampled along a quadratic curve)
        pts = []
        for k in range(7):
            u = k / 6.0
            ox = (1 - u) ** 2 * -4.0 + 2 * (1 - u) * u * 6.0 + u * u * 15.0
            oy = (1 - u) ** 2 * -10.0 + 2 * (1 - u) * u * -9.0 + u * u * 10.0
            pts.append((ox, oy))
        for ox, oy in pts:
            g.circ(cx + ox, cy + oy, 4.2, MAROON)
        for ox, oy in pts:
            g.circ(cx + ox, cy + oy, 3.2, YELLOW)
        # Puni at the top of the chute
        hop = int(round(math.sin(t * 3.5) * 1.0))
        px_, py_ = cx - 4, cy - 12 + hop
        g.circ(px_, py_, 5.2, CRIMSON)
        g.circ(px_, py_, 4.2, PINK)
        g.pset(px_ - 2, py_ - 1, NAVY)
        g.pset(px_ + 1, py_ - 1, NAVY)
        g.line(px_, py_ - 5, px_ - 2, py_ - 6, CRIMSON)
        # ball pit
        for bx, by, col in ((cx + 6, cy + 13, SLATE), (cx + 12, cy + 14, YELLOW),
                            (cx + 16, cy + 9, MINT)):
            g.circ(bx, by, 3.4, NAVY)
            g.circ(bx, by, 2.5, col)
            g.pset(bx - 1, by - 1, WHITE)
        sparkle(cx + 16, cy - 12, YELLOW, 1, g=g)


    def _icon_doko(self, g, cx, cy, t):
        hx = cx - 3
        # little red-roofed house
        g.tri(hx, cy - 16, hx - 15, cy - 3, hx + 15, cy - 3, MAROON)
        g.tri(hx, cy - 12, hx - 11, cy - 4, hx + 11, cy - 4, CRIMSON)
        g.rect(hx - 12, cy - 3, 24, 18, MAROON)
        g.rect(hx - 10, cy - 1, 20, 14, CREAM)
        # window with Puni peeking out
        g.rect(hx - 7, cy + 1, 14, 10, NAVY)
        g.rect(hx - 6, cy + 2, 12, 8, BLUE)
        hop = int(round(math.sin(t * 3.0) * 0.8))
        g.circ(hx, cy + 6 + hop, 4.6, CRIMSON)
        g.circ(hx, cy + 6 + hop, 3.8, PINK)
        g.pset(hx - 2, cy + 5 + hop, NAVY)
        g.pset(hx + 1, cy + 5 + hop, NAVY)
        g.rect(hx - 9, cy + 1, 2, 12, YELLOW)
        g.rect(hx + 7, cy + 1, 2, 12, YELLOW)
        g.rectb(hx - 7, cy + 1, 14, 10, MAROON)
        # magnifying glass
        g.circ(cx + 13, cy - 11, 4.6, NAVY)
        g.circ(cx + 13, cy - 11, 3.6, SLATE)
        g.circ(cx + 13, cy - 11, 2.2, LGRAY)
        g.line(cx + 16, cy - 8, cx + 18, cy - 5, MAROON)
        sparkle(cx - 17, cy - 10, YELLOW, 1, g=g)


    def _icon_fireworks(self, g, cx, cy, t):
        tw = 0.25 * math.sin(t * 2.2)
        cols = (YELLOW, PINK, SLATE, WHITE, MINT, CRIMSON)
        for k in range(12):
            ang = k * math.tau / 12.0 + tw
            rad = 12.0 if k % 2 == 0 else 8.0
            px_ = cx + math.cos(ang) * rad
            py_ = cy - 3 + math.sin(ang) * rad
            g.circ(px_, py_, 2.2 if k % 2 == 0 else 1.6, NAVY)
            g.circ(px_, py_, 1.5 if k % 2 == 0 else 1.0, cols[k % len(cols)])
        g.circ(cx, cy - 3, 3.0, YELLOW)
        sparkle(cx, cy - 3, WHITE, 2, g=g)
        for k in range(5):
            g.pset(cx - 4 - k * 2.4, cy + 4 + k * 2.4, YELLOW if k % 2 == 0 else WHITE)
        g.rect(cx - 16, cy + 12, 32, 5, NAVY)
        g.tri(cx - 14, cy + 12, cx - 8, cy + 12, cx - 11, cy + 8, PURPLE)
        g.tri(cx - 2, cy + 12, cx + 5, cy + 12, cx + 1, cy + 7, PURPLE)
        g.tri(cx + 8, cy + 12, cx + 15, cy + 12, cx + 11, cy + 9, MAROON)
        g.pset(cx - 11, cy + 14, YELLOW)
        g.pset(cx + 2, cy + 14, YELLOW)
        g.pset(cx + 11, cy + 15, YELLOW)

    def _icon_swing(self, g, cx, cy, t):
        sw = math.sin(t * 2.2) * 0.36
        # A-frame and top bar
        g.rect(cx - 15, cy - 14, 30, 2.4, MAROON)
        g.line(cx - 12, cy - 12, cx - 17, cy + 15, MAROON)
        g.line(cx - 12, cy - 12, cx - 5, cy + 15, MAROON)
        g.line(cx + 12, cy - 12, cx + 5, cy + 15, MAROON)
        g.line(cx + 12, cy - 12, cx + 17, cy + 15, MAROON)
        # ropes, seat and Puni
        st, ct = math.sin(sw), math.cos(sw)
        sx_, sy_ = cx + st * 12.0, cy - 11 + ct * 12.0
        ex, ey = ct * 4.4, -st * 4.4
        g.line(cx - 3, cy - 11, sx_ - ex, sy_ - ey, GRAY)
        g.line(cx + 3, cy - 11, sx_ + ex, sy_ + ey, GRAY)
        g.line(sx_ - ex, sy_ - ey, sx_ + ex, sy_ + ey, MAROON)
        px_, py_ = sx_ - st * 3.6, sy_ - ct * 3.6
        g.circ(px_, py_, 5.2, CRIMSON)
        g.circ(px_, py_, 4.3, PINK)
        g.pset(px_ - 2, py_ - 1, NAVY)
        g.pset(px_ + 1, py_ - 1, NAVY)
        g.line(px_, py_ - 5, px_ - 2, py_ - 7, CRIMSON)
        g.line(cx - 19, cy + 16, cx + 19, cy + 16, MINT)
        sparkle(cx + 16, cy - 11, YELLOW, 1, g=g)

    def _icon_train(self, g, cx, cy, t):
        puf = int(round(math.sin(t * 3.0) * 1.0))
        # wheels
        for wx in (cx - 9, cx + 2, cx + 14):
            g.circ(wx, cy + 11, 4.4, NAVY)
            g.circ(wx, cy + 11, 2.2, LGRAY)
            g.circ(wx, cy + 11, 1.0, NAVY)
        # yellow carriage on the right
        g.rect(cx + 5, cy - 1, 14, 12, NAVY)
        g.rect(cx + 6.6, cy + 0.6, 10.8, 9, YELLOW)
        g.rect(cx + 6.6, cy + 0.6, 10.8, 2.2, BROWN)
        g.rect(cx + 2.5, cy + 5, 3, 2, MAROON)
        # Puni peeking from the engine cab, engine body in front
        g.circ(cx - 8, cy - 8, 6.0, CRIMSON)
        g.circ(cx - 8, cy - 8, 5.0, PINK)
        g.pset(cx - 10, cy - 9, NAVY)
        g.pset(cx - 6, cy - 9, NAVY)
        g.line(cx - 8, cy - 13, cx - 11, cy - 15, CRIMSON)
        g.rect(cx - 17, cy - 4, 23, 15, NAVY)
        g.rect(cx - 15.5, cy - 2.6, 20, 12, CRIMSON)
        g.rect(cx - 15.5, cy - 2.6, 20, 2.2, PINK)
        g.rect(cx - 8, cy + 3, 9, 2.4, MAROON)
        # chimney, smoke and headlight
        g.rect(cx + 1, cy - 12, 4.4, 9, NAVY)
        g.rect(cx - 0.4, cy - 13.2, 7.2, 2.2, MAROON)
        g.circ(cx + 5.2, cy - 14.5 - puf * 0.6, 2.4, SLATE)
        g.circ(cx + 9, cy - 16.5 - puf, 1.9, LGRAY)
        g.circ(cx + 4, cy + 5.5, 2.2, NAVY)
        g.circ(cx + 4, cy + 5.5, 1.4, YELLOW)

    def _icon_picnic(self, g, cx, cy, t):
        # checked blanket corner
        for r in range(2):
            for c in range(6):
                g.rect(cx - 18 + c * 6, cy + 9 + r * 4, 6, 4,
                       WHITE if (r + c) % 2 == 0 else PINK)
        # basket
        g.rect(cx - 12, cy, 24, 11, MAROON)
        g.rect(cx - 10, cy + 1.5, 20, 8, BROWN)
        g.line(cx - 10, cy + 4, cx + 10, cy + 4, MAROON)
        g.line(cx - 10, cy + 7, cx + 10, cy + 7, MAROON)
        g.rect(cx - 14, cy - 2.6, 28, 3.2, MAROON)
        g.rect(cx - 12, cy - 2.6, 24, 1.4, CREAM)
        # onigiri, apple and carrot peeking out
        g.tri(cx - 10, cy - 2, cx - 1, cy - 2, cx - 5.5, cy - 13.5, NAVY)
        g.tri(cx - 8.8, cy - 3.5, cx - 2.2, cy - 3.5, cx - 5.5, cy - 11.8, WHITE)
        g.rect(cx - 7, cy - 6.2, 3, 3, NAVY)
        g.circ(cx + 3, cy - 6, 4.8, NAVY)
        g.circ(cx + 3, cy - 6, 3.8, CRIMSON)
        g.pset(cx + 1, cy - 8, WHITE)
        g.line(cx + 3, cy - 10, cx + 4, cy - 12, MAROON)
        g.elli(cx + 4, cy - 13, 3.4, 2.2, MINT)
        g.tri(cx + 7, cy - 3, cx + 12.5, cy - 3, cx + 9.4, cy - 11.5, BROWN)
        g.line(cx + 9.6, cy - 11.5, cx + 10.6, cy - 14.5, MINT)
        sparkle(cx + 16, cy - 12, YELLOW, 1, g=g)

    def _icon_snowman(self, g, cx, cy, t):
        # snowy ground
        g.elli(cx - 17, cy + 13, 34, 5, WHITE)
        g.elli(cx - 11, cy + 14.5, 22, 3, LGRAY)
        # three snowballs
        for bx, by, rr in ((0.0, 9.0, 7.2), (0.0, 0.5, 5.4), (0.0, -7.5, 4.0)):
            g.circ(cx + bx, cy + by, rr + 1.5, SLATE)
            g.circ(cx + bx, cy + by, rr, WHITE)
        g.elli(cx - 4, cy + 10, 8, 3, LGRAY)
        # twig arms
        g.line(cx - 5, cy, cx - 13, cy - 4, MAROON)
        g.line(cx - 13, cy - 4, cx - 16, cy - 8, MAROON)
        g.line(cx - 13, cy - 4, cx - 16, cy - 1, MAROON)
        g.line(cx + 5, cy, cx + 13, cy - 4, MAROON)
        g.line(cx + 13, cy - 4, cx + 16, cy - 8, MAROON)
        g.line(cx + 13, cy - 4, cx + 16, cy - 1, MAROON)
        # scarf
        g.elli(cx - 5.6, cy - 4.8, 11.2, 3.8, CRIMSON)
        g.rect(cx + 3.6, cy - 4.2, 2.8, 6.4, CRIMSON)
        # eyes and carrot nose
        g.pset(cx - 1.6, cy - 8.6, NAVY)
        g.pset(cx + 1.6, cy - 8.6, NAVY)
        g.tri(cx, cy - 7.4, cx + 6.6, cy - 6.6, cx, cy - 5.6, BROWN)
        # buttons
        for by_ in (0.4, 2.8, 5.2):
            g.pset(cx, cy + by_, NAVY)
        # top hat
        g.rect(cx - 5.6, cy - 11.6, 11.2, 2.2, NAVY)
        g.rect(cx - 3.2, cy - 17.2, 6.4, 6.0, NAVY)
        g.rect(cx - 3.2, cy - 13.8, 6.4, 1.8, CRIMSON)
        g.pset(cx + 1.6, cy - 13.4, YELLOW)
        sparkle(cx + 15, cy - 13, YELLOW, 1, g=g)
        sparkle(cx - 15, cy - 11, WHITE, 1, g=g)

    def _icon_kazu(self, g, cx, cy, t):
        g.circ(cx, cy - 1, 16, BROWN)
        g.circ(cx, cy - 1, 14, CREAM)

        def seg(ox, on, col):
            x0, y0 = cx + ox, cy - 1
            if "a" in on:
                g.rect(x0 + 1, y0 - 10, 6, 2.2, col)
            if "b" in on:
                g.rect(x0 + 7, y0 - 9, 2.2, 6, col)
            if "c" in on:
                g.rect(x0 + 7, y0 - 1, 2.2, 6, col)
            if "d" in on:
                g.rect(x0 + 1, y0 + 6, 6, 2.2, col)
            if "e" in on:
                g.rect(x0 - 1, y0 - 1, 2.2, 6, col)
            if "f" in on:
                g.rect(x0 - 1, y0 - 9, 2.2, 6, col)
            if "g" in on:
                g.rect(x0 + 1, y0 - 1.4, 6, 2.2, col)

        seg(-10, "bc", NAVY)
        seg(1, "abged", CRIMSON)
        sparkle(cx + 12, cy - 12, YELLOW, 2, g=g)
        sparkle(cx - 13, cy + 9, WHITE, 1, g=g)

    def _icon_count(self, g, cx, cy, t):
        g.elli(cx - 16, cy + 7, 32, 8, TEAL)
        g.elli(cx - 17, cy + 3, 34, 10, NAVY)
        g.elli(cx - 15, cy + 2, 30, 8, WHITE)
        for ox, oy in ((-9, -4), (0, -8), (9, -4)):
            g.circ(cx + ox, cy + oy, 6, MAROON)
            g.circ(cx + ox, cy + oy - 0.6, 5, BROWN)
            g.pset(cx + ox - 2, cy + oy - 2, MAROON)
            g.pset(cx + ox + 2, cy + oy, MAROON)
            g.pset(cx + ox, cy + oy + 2, MAROON)
            g.pset(cx + ox - 3, cy + oy - 3, CREAM)
        sparkle(cx + 14, cy - 12, YELLOW, 2, g=g)
        sparkle(cx - 14, cy - 10, WHITE, 1, g=g)

    def _icon_color(self, g, cx, cy, t):
        # paint blob on top
        g.circ(cx - 4, cy - 8, 8, MAROON)
        g.circ(cx + 5, cy - 7, 7, MAROON)
        g.circ(cx, cy - 1, 7, MAROON)
        g.circ(cx - 4, cy - 8, 6.6, CRIMSON)
        g.circ(cx + 5, cy - 7, 5.6, CRIMSON)
        g.circ(cx, cy - 1, 5.6, CRIMSON)
        g.circ(cx - 6, cy - 10, 2.4, PINK)
        g.circ(cx + 1, cy + 5, 2.6, CRIMSON)
        # three little paint buckets
        for ox, col in ((-12, CRIMSON), (0, YELLOW), (12, SLATE)):
            g.rect(cx + ox - 5, cy + 10, 10, 8, NAVY)
            g.rect(cx + ox - 4, cy + 11, 8, 6, col)
            g.elli(cx + ox - 6, cy + 8, 12, 4, NAVY)
            g.elli(cx + ox - 5, cy + 8.6, 10, 3, col)
        sparkle(cx + 14, cy - 12, YELLOW, 2, g=g)
        sparkle(cx - 15, cy - 9, WHITE, 1, g=g)

    def _icon_letter(self, g, cx, cy, t):
        g.rect(cx - 14, cy - 13, 28, 28, NAVY)
        g.rect(cx - 12, cy - 11, 24, 24, MINT)
        g.rect(cx - 12, cy - 11, 24, 4, WHITE)
        g.rect(cx - 12, cy - 11, 4, 24, WHITE)
        g.rect(cx - 9, cy + 9, 20, 3, TEAL)
        # letter A drawn with strokes
        g.line(cx - 7, cy + 8, cx, cy - 8, NAVY)
        g.line(cx, cy - 8, cx + 7, cy + 8, NAVY)
        g.line(cx - 4, cy + 2, cx + 4, cy + 2, NAVY)
        g.line(cx - 7, cy + 9, cx, cy - 7, NAVY)
        sparkle(cx + 13, cy - 13, YELLOW, 2, g=g)
        sparkle(cx - 14, cy + 12, WHITE, 1, g=g)

    def _icon_pinball(self, g, cx, cy, t):
        # little pinball table
        g.rect(cx - 16, cy - 15, 32, 31, NAVY)
        g.rect(cx - 14, cy - 13, 28, 27, PURPLE)
        for ox, oy, col in ((-7, -7, PINK), (7, -7, YELLOW), (0, 2, MINT)):
            g.circ(cx + ox, cy + oy, 5, NAVY)
            g.circ(cx + ox, cy + oy, 4, col)
            g.circ(cx + ox, cy + oy, 1.4, WHITE)
        # ball
        g.circ(cx - 2, cy + 6, 3, NAVY)
        g.circ(cx - 2, cy + 6, 2.2, WHITE)
        # flippers
        g.line(cx - 11, cy + 12, cx - 3, cy + 9, YELLOW)
        g.line(cx - 11, cy + 13, cx - 3, cy + 10, BROWN)
        g.line(cx + 11, cy + 12, cx + 3, cy + 9, YELLOW)
        g.line(cx + 11, cy + 13, cx + 3, cy + 10, BROWN)
        g.circ(cx - 11, cy + 12, 2, CRIMSON)
        g.circ(cx + 11, cy + 12, 2, CRIMSON)
        sparkle(cx + 15, cy - 14, WHITE, 1, g=g)

    def _icon_catch(self, g, cx, cy, t):
        # basket
        g.tri(cx - 14, cy + 5, cx + 14, cy + 5, cx + 10, cy + 15, MAROON)
        g.tri(cx - 11, cy + 6, cx + 11, cy + 6, cx + 8, cy + 13, BROWN)
        g.line(cx - 10, cy + 9, cx + 10, cy + 9, MAROON)
        g.line(cx - 8, cy + 12, cx + 8, cy + 12, MAROON)
        g.rect(cx - 16, cy + 2, 32, 4, NAVY)
        g.rect(cx - 15, cy + 3, 30, 2, BROWN)
        # falling fruit
        g.circ(cx - 8, cy - 9, 6, MAROON)
        g.circ(cx - 8, cy - 10, 5, CRIMSON)
        g.circ(cx - 10, cy - 12, 1.6, PINK)
        g.line(cx - 8, cy - 15, cx - 7, cy - 17, BROWN)
        g.circ(cx + 6, cy - 6, 5, MAROON)
        g.circ(cx + 6, cy - 7, 4.2, BROWN)
        g.circ(cx + 5, cy - 9, 1.2, YELLOW)
        g.circ(cx + 12, cy - 14, 3, MAROON)
        g.circ(cx + 12, cy - 15, 2.3, MINT)
        g.line(cx + 2, cy - 17, cx + 2, cy - 12, LGRAY)
        g.line(cx - 15, cy - 4, cx - 15, cy + 1, LGRAY)

    def _icon_ice(self, g, cx, cy, t):
        # cone
        g.tri(cx - 10, cy + 1, cx + 10, cy + 1, cx, cy + 17, NAVY)
        g.tri(cx - 8, cy + 2, cx + 8, cy + 2, cx, cy + 14, BROWN)
        g.line(cx - 4, cy + 2, cx + 2, cy + 10, MAROON)
        g.line(cx + 2, cy + 2, cx - 2, cy + 8, MAROON)
        # scoops
        g.circ(cx, cy - 2, 9, MAROON)
        g.circ(cx, cy - 2, 8, PINK)
        g.circ(cx, cy - 11, 7, MAROON)
        g.circ(cx, cy - 11, 6, MINT)
        g.circ(cx - 3, cy - 14, 2, WHITE)
        g.circ(cx - 3, cy - 5, 2, WHITE)
        g.circ(cx - 2, cy - 19, 3, NAVY)
        g.circ(cx - 2, cy - 19, 2.3, CRIMSON)
        g.line(cx - 2, cy - 21, cx + 1, cy - 24, TEAL)
        sparkle(cx + 13, cy - 15, YELLOW, 2, g=g)

    def _icon_pizza(self, g, cx, cy, t):
        g.tri(cx - 15, cy - 6, cx + 15, cy - 6, cx, cy + 17, MAROON)
        g.tri(cx - 12, cy - 5, cx + 12, cy - 5, cx, cy + 13, YELLOW)
        g.tri(cx - 10, cy - 4, cx + 10, cy - 4, cx, cy + 10, CREAM)
        g.rect(cx - 16, cy - 11, 32, 7, BROWN)
        g.rect(cx - 14, cy - 10, 28, 2, CREAM)
        for ox, oy in ((-5, -1), (4, 0), (-1, 5), (2, -6)):
            g.circ(cx + ox, cy + oy, 2.6, MAROON)
            g.circ(cx + ox, cy + oy - 0.4, 1.9, CRIMSON)
        g.circ(cx - 8, cy - 3, 1.2, MINT)
        g.circ(cx + 8, cy - 3, 1.2, MINT)
        sparkle(cx + 14, cy - 14, YELLOW, 2, g=g)

    def _icon_bowling(self, g, cx, cy, t):
        # lane wood hint
        g.line(cx - 16, cy + 15, cx + 16, cy + 15, BROWN)
        # pins
        for ox, oy, sc in ((-9, -2, 1.0), (2, -5, 1.0), (12, -1, 0.9)):
            g.circ(cx + ox, cy + oy - 5 * sc, 3.4 * sc + 1, NAVY)
            g.elli(cx + ox - 4.4 * sc - 1, cy + oy - 5 * sc - 1, 8.8 * sc + 2, 12 * sc + 2, NAVY)
            g.circ(cx + ox, cy + oy - 5 * sc, 3.2 * sc, WHITE)
            g.elli(cx + ox - 4 * sc, cy + oy - 4.6 * sc, 8 * sc, 11 * sc, WHITE)
            g.rect(cx + ox - 2.6 * sc, cy + oy - 5 * sc, 5.2 * sc, 1.8 * sc, CRIMSON)
        # ball
        g.circ(cx - 8, cy + 10, 7, NAVY)
        g.circ(cx - 8, cy + 10, 6, PURPLE)
        g.circ(cx - 10, cy + 8, 1.8, PINK)
        g.pset(cx - 6, cy + 8, NAVY)
        g.pset(cx - 4, cy + 10, NAVY)
        g.pset(cx - 6, cy + 12, NAVY)
        sparkle(cx + 14, cy - 14, YELLOW, 2, g=g)

    def _icon_domino(self, g, cx, cy, t):
        # standing domino
        g.rect(cx - 15, cy - 13, 11, 28, NAVY)
        g.rect(cx - 13, cy - 11, 7, 12, CRIMSON)
        g.rect(cx - 13, cy + 2, 7, 12, CREAM)
        g.line(cx - 13, cy + 1, cx - 6, cy + 1, NAVY)
        g.pset(cx - 11, cy - 6, WHITE)
        g.pset(cx - 8, cy - 2, WHITE)
        g.pset(cx - 11, cy + 6, NAVY)
        g.pset(cx - 8, cy + 9, NAVY)
        # falling wave
        for k, col in enumerate((YELLOW, MINT, SLATE)):
            bx = cx - 1 + k * 7
            by = cy - 2 + k * 4
            for s in range(4):
                g.rect(bx + s * 2.2 - 4, by + s * 5 - 12, 9, 5, NAVY)
                g.rect(bx + s * 2.2 - 3, by + s * 5 - 11, 7, 3.6, col if s < 2 else CREAM)
        sparkle(cx + 13, cy - 13, YELLOW, 2, g=g)

    def _icon_frog(self, g, cx, cy, t):
        # lily pad and water
        g.line(cx - 16, cy + 13, cx - 6, cy + 13, SLATE)
        g.line(cx + 7, cy + 14, cx + 16, cy + 14, SLATE)
        g.elli(cx - 16, cy + 7, 32, 8, TEAL)
        g.elli(cx - 14, cy + 6, 28, 6, MINT)
        g.tri(cx + 5, cy + 9, cx + 14, cy + 7, cx + 14, cy + 11, TEAL)
        # frog face
        g.circ(cx - 6, cy - 6, 6, NAVY)
        g.circ(cx + 6, cy - 6, 6, NAVY)
        g.circ(cx - 6, cy - 6, 5, MINT)
        g.circ(cx + 6, cy - 6, 5, MINT)
        g.circ(cx - 6, cy - 6, 2.6, WHITE)
        g.circ(cx + 6, cy - 6, 2.6, WHITE)
        g.circ(cx - 6, cy - 5, 1.6, NAVY)
        g.circ(cx + 6, cy - 5, 1.6, NAVY)
        g.elli(cx - 12, cy - 3, 24, 16, NAVY)
        g.elli(cx - 10, cy - 2, 20, 13, MINT)
        g.circ(cx - 8, cy + 3, 2, PINK)
        g.circ(cx + 8, cy + 3, 2, PINK)
        g.line(cx - 3, cy + 2, cx, cy + 4, NAVY)
        g.line(cx, cy + 4, cx + 3, cy + 2, NAVY)
        sparkle(cx + 14, cy - 13, YELLOW, 2, g=g)

    def _icon_egg(self, g, cx, cy, t):
        # nest
        g.elli(cx - 17, cy + 7, 34, 11, MAROON)
        g.elli(cx - 14, cy + 8, 28, 7, BROWN)
        g.line(cx - 10, cy + 11, cx - 3, cy + 12, MAROON)
        g.line(cx + 3, cy + 11, cx + 10, cy + 12, MAROON)
        # whole egg on the left
        g.elli(cx - 15, cy - 9, 17, 22, NAVY)
        g.elli(cx - 13.6, cy - 7.6, 14, 19, WHITE)
        g.circ(cx - 8, cy - 2, 2, CRIMSON)
        g.circ(cx - 4, cy + 2, 1.8, CRIMSON)
        g.circ(cx - 10, cy + 4, 1.6, PINK)
        # hatched chick on the right
        g.elli(cx - 1, cy - 10, 17, 22, NAVY)
        g.elli(cx + 0.6, cy - 8.6, 14, 16, YELLOW)
        g.circ(cx + 7, cy + 12, 2.2, CRIMSON)
        g.pset(cx + 4, cy - 5, NAVY)
        g.pset(cx + 10, cy - 5, NAVY)
        g.tri(cx + 7, cy - 3, cx + 7, cy, cx + 11, cy - 1.5, BROWN)
        # bottom shell
        g.elli(cx - 2, cy + 4, 20, 11, NAVY)
        g.elli(cx - 0.6, cy + 5, 17, 8.6, MINT)
        g.tri(cx + 1, cy + 5, cx + 5, cy + 5, cx + 3, cy + 2, MINT)
        g.tri(cx + 6, cy + 5, cx + 10, cy + 5, cx + 8, cy + 2, MINT)
        sparkle(cx + 14, cy - 14, YELLOW, 2, g=g)

    def _icon_teeth(self, g, cx, cy, t):
        g.circ(cx, cy, 17, BROWN)
        g.circ(cx, cy, 15, CREAM)
        for sx in (-1, 1):
            g.circ(cx + sx * 6, cy - 6, 2.2, NAVY)
            g.circ(cx + sx * 6 - (0.8 if sx < 0 else -1.2), cy - 7, 0.8, WHITE)
            g.circ(cx + sx * 11, cy - 1, 2, PINK)
        # smiling open mouth with teeth
        g.elli(cx - 11, cy - 1, 22, 13, CRIMSON)
        g.elli(cx - 9, cy, 18, 10, NAVY)
        for ox in (-7, -2.4, 2.4, 7):
            g.rect(cx + ox - 2.2, cy + 0.6, 4.4, 4.4, WHITE)
            g.rect(cx + ox - 2.2, cy + 6.2, 4.4, 2.6, WHITE)
        g.circ(cx - 2.5, cy + 3, 1.8, YELLOW)
        g.rect(cx + 3.4, cy + 2.6, 1.8, 1.6, YELLOW)
        sparkle(cx + 13, cy - 12, YELLOW, 2, g=g)
        sparkle(cx - 14, cy + 9, WHITE, 2, g=g)

    def _icon_fishing(self, g, cx, cy, t):
        # wave lines
        for wy, wx in ((11, -13), (14, 2)):
            g.line(cx + wx, cy + wy, cx + wx + 10, cy + wy, SLATE)
            g.line(cx + wx + 2, cy + wy - 1.6, cx + wx + 8, cy + wy - 1.6, SLATE)
        # rod
        g.line(cx - 15, cy + 3, cx - 3, cy - 15, BROWN)
        g.line(cx - 14, cy + 3, cx - 2, cy - 15, MAROON)
        g.line(cx - 3, cy - 15, cx + 5, cy - 3, LGRAY)
        # bobber
        g.circ(cx + 6, cy - 1, 5, NAVY)
        g.circ(cx + 6, cy - 1, 4, WHITE)
        g.rect(cx + 2, cy - 5, 9, 4, CRIMSON)
        g.pset(cx + 4, cy - 3, WHITE)
        # fish
        g.tri(cx + 6, cy + 10, cx + 14, cy + 6, cx + 14, cy + 14, MINT)
        g.circ(cx + 1, cy + 10, 6, NAVY)
        g.circ(cx + 1, cy + 10, 5, MINT)
        g.circ(cx - 1, cy + 9, 3.4, MINT)
        g.pset(cx - 2, cy + 8, NAVY)
        g.pset(cx - 3, cy + 8, WHITE)
        g.pset(cx + 2, cy + 12, WHITE)
        sparkle(cx + 14, cy - 12, YELLOW, 2, g=g)

    def _icon_stars(self, g, cx, cy, t):
        g.line(cx - 13, cy - 10, cx, cy - 15, SLATE)
        g.line(cx, cy - 15, cx + 14, cy - 8, SLATE)
        g.line(cx - 13, cy - 10, cx - 11, cy + 8, SLATE)
        draw_star(cx - 12, cy - 9, 4, YELLOW, WHITE, g=g)
        draw_star(cx, cy - 14, 4, YELLOW, WHITE, g=g)
        draw_star(cx + 14, cy - 7, 4, YELLOW, WHITE, g=g)
        draw_star(cx - 10, cy + 10, 3, YELLOW, WHITE, g=g)
        draw_star(cx + 6, cy + 4, 9, YELLOW, WHITE, g=g)
        g.line(cx + 6, cy + 4, cx + 15, cy + 13, YELLOW)
        g.pset(cx + 16, cy + 14, WHITE)
        sparkle(cx - 15, cy - 1, WHITE, 1, g=g)

    def _icon_rainbow(self, g, cx, cy, t):
        for r, col in ((16, CRIMSON), (13, YELLOW), (10, MINT), (7, SLATE)):
            g.circb(cx, cy + 9, r, col)
            g.circb(cx, cy + 9, r - 1, col)
        g.circb(cx, cy + 9, 4, PURPLE)
        g.rect(cx - 18, cy + 9, 36, 9, CREAM)
        # cloud ends
        for ox in (-13, 13):
            g.circ(cx + ox, cy + 10, 5.4, SLATE)
            g.circ(cx + ox - 3, cy + 9, 4, SLATE)
            g.circ(cx + ox + 3, cy + 9, 4, SLATE)
            g.circ(cx + ox, cy + 10, 4.4, WHITE)
            g.circ(cx + ox - 3, cy + 9, 3, WHITE)
            g.circ(cx + ox + 3, cy + 9, 3, WHITE)
        sparkle(cx + 13, cy - 11, YELLOW, 2, g=g)
        sparkle(cx - 13, cy - 8, WHITE, 1, g=g)

    def _icon_rocket(self, g, cx, cy, t):
        # flame
        g.tri(cx - 6, cy + 9, cx + 6, cy + 9, cx, cy + 17, BROWN)
        g.tri(cx - 4, cy + 9, cx + 4, cy + 9, cx, cy + 15, YELLOW)
        g.tri(cx - 2, cy + 9, cx + 2, cy + 9, cx, cy + 12, WHITE)
        # fins
        g.tri(cx - 7, cy + 2, cx - 14, cy + 11, cx - 7, cy + 11, NAVY)
        g.tri(cx - 7, cy + 4, cx - 11, cy + 10, cx - 7, cy + 10, CRIMSON)
        g.tri(cx + 7, cy + 2, cx + 14, cy + 11, cx + 7, cy + 11, NAVY)
        g.tri(cx + 7, cy + 4, cx + 11, cy + 10, cx + 7, cy + 10, CRIMSON)
        # body
        g.tri(cx - 9, cy - 6, cx + 9, cy - 6, cx, cy - 17, NAVY)
        g.tri(cx - 7, cy - 7, cx + 7, cy - 7, cx, cy - 15, CRIMSON)
        g.rect(cx - 8, cy - 7, 16, 18, NAVY)
        g.rect(cx - 6, cy - 7, 12, 16, CREAM)
        g.rect(cx - 6, cy + 3, 12, 3, CRIMSON)
        g.circ(cx, cy - 2, 4.4, NAVY)
        g.circ(cx, cy - 2, 3.6, SLATE)
        g.circ(cx - 1, cy - 3, 1.2, WHITE)
        sparkle(cx + 14, cy - 13, YELLOW, 2, g=g)
        sparkle(cx - 14, cy - 8, WHITE, 1, g=g)

    def _icon_robot(self, g, cx, cy, t):
        # antenna
        g.line(cx, cy - 10, cx, cy - 16, NAVY)
        g.circ(cx, cy - 17, 3.4, NAVY)
        g.circ(cx, cy - 17, 2.6, CRIMSON)
        # ears
        g.rect(cx - 16, cy - 5, 4, 9, NAVY)
        g.rect(cx - 15, cy - 4, 2.4, 7, YELLOW)
        g.rect(cx + 12, cy - 5, 4, 9, NAVY)
        g.rect(cx + 12.6, cy - 4, 2.4, 7, YELLOW)
        # head
        g.rect(cx - 12, cy - 11, 24, 22, NAVY)
        g.rect(cx - 10, cy - 9, 20, 18, GRAY)
        g.rect(cx - 8, cy - 7, 3, 12, LGRAY)
        for sx in (-1, 1):
            g.circ(cx + sx * 5, cy - 2, 3.6, CREAM)
            g.circ(cx + sx * 5, cy - 2, 2.4, NAVY)
            g.pset(cx + sx * 5 - 1, cy - 3, WHITE)
        for ox in (-6, -2, 2, 6):
            g.rect(cx + ox - 1.4, cy + 5, 2.6, 2.2, NAVY)
        # little body block below
        g.rect(cx - 8, cy + 11, 16, 6, NAVY)
        g.rect(cx - 6.6, cy + 12.2, 13, 3.6, GRAY)
        g.circ(cx - 3, cy + 14, 1.2, CRIMSON)
        g.circ(cx, cy + 14, 1.2, YELLOW)
        g.circ(cx + 3, cy + 14, 1.2, MINT)
        sparkle(cx + 15, cy - 13, WHITE, 1, g=g)

    def _icon_piano(self, g, cx, cy, t):
        # stand
        g.line(cx - 17, cy + 12, cx + 17, cy + 12, MAROON)
        g.line(cx - 14, cy + 13, cx - 15, cy + 17, MAROON)
        g.line(cx + 14, cy + 13, cx + 15, cy + 17, MAROON)
        # five rainbow bars
        for ox, top, col in ((-13, -9, CRIMSON), (-6.5, -5, BROWN), (0, -11, YELLOW),
                             (6.5, -3, MINT), (13, -7, SLATE)):
            g.rect(cx + ox - 3.6, cy + top - 1, 7.2, 13 - top + 2, NAVY)
            g.rect(cx + ox - 2.6, cy + top + 1, 5.2, 11 - top, col)
            g.rect(cx + ox - 2.6, cy + top + 1, 5.2, 2, CREAM)
        # bouncing notes
        draw_note(cx - 9, cy - 12, NAVY, g=g)
        draw_note(cx + 10, cy - 10, CRIMSON, g=g)
        sparkle(cx + 15, cy - 15, YELLOW, 1, g=g)

    def _icon_magic(self, g, cx, cy, t):
        # hat
        g.elli(cx - 17, cy + 8, 34, 9, NAVY)
        g.elli(cx - 14, cy + 9, 28, 5, PURPLE)
        g.rect(cx - 10, cy - 11, 20, 21, NAVY)
        g.rect(cx - 8, cy - 9, 16, 17, NAVY)
        g.rect(cx - 7, cy - 8, 3, 14, PURPLE)
        g.rect(cx - 10, cy + 1, 20, 5, CRIMSON)
        g.rect(cx - 10, cy + 1, 20, 1.6, PINK)
        g.rect(cx - 2.4, cy + 2, 5, 3.4, YELLOW)
        g.pset(cx, cy + 3.6, CRIMSON)
        draw_star(cx, cy - 4, 4, YELLOW, WHITE, g=g)
        # stars popping out
        draw_star(cx - 8, cy - 17, 3, YELLOW, WHITE, g=g)
        draw_star(cx + 7, cy - 15, 2, PINK, WHITE, g=g)
        sparkle(cx + 13, cy - 10, WHITE, 1, g=g)
        sparkle(cx - 14, cy - 9, YELLOW, 1, g=g)

    def _icon_dolphin(self, g, cx, cy, t):
        # sun and waves
        g.circ(cx + 12, cy - 12, 4.4, YELLOW)
        for wy, wx in ((6, -14), (10, -2), (14, -12)):
            g.line(cx + wx, cy + wy, cx + wx + 12, cy + wy, SLATE)
            g.line(cx + wx + 3, cy + wy + 1.6, cx + wx + 10, cy + wy + 1.6, SLATE)
        # jumping dolphin
        g.tri(cx - 12, cy + 2, cx - 18, cy - 3, cx - 17, cy + 5, NAVY)
        g.tri(cx - 12, cy + 2, cx - 17, cy - 2, cx - 16, cy + 4, SLATE)
        g.elli(cx - 13, cy - 6, 25, 14, NAVY)
        g.elli(cx - 12, cy - 5, 23, 12, SLATE)
        g.elli(cx - 9, cy + 1, 19, 5, WHITE)
        g.tri(cx - 5, cy - 5, cx + 3, cy - 5, cx - 2, cy - 12, NAVY)
        g.tri(cx - 4, cy - 5, cx + 2, cy - 5, cx - 2, cy - 10, SLATE)
        g.tri(cx + 8, cy - 2, cx + 8, cy + 3, cx + 15, cy + 1, NAVY)
        g.tri(cx + 8, cy - 0.6, cx + 8, cy + 2.4, cx + 13, cy + 1, SLATE)
        g.circ(cx + 3, cy - 2, 1.8, NAVY)
        g.pset(cx + 2, cy - 3, WHITE)
        sparkle(cx + 14, cy - 4, YELLOW, 2, g=g)
        sparkle(cx - 14, cy - 11, WHITE, 1, g=g)

    def _icon_trampoline(self, g, cx, cy, t):
        # Puni bouncing high
        g.circ(cx, cy - 8, 9, CRIMSON)
        g.circ(cx, cy - 8, 8, PINK)
        g.circ(cx - 3, cy - 10, 2.2, WHITE)
        g.pset(cx - 3, cy - 8, NAVY)
        g.pset(cx + 3, cy - 8, NAVY)
        g.line(cx - 2, cy - 4, cx, cy - 3, NAVY)
        g.line(cx, cy - 3, cx + 2, cy - 4, NAVY)
        g.circ(cx - 2, cy - 12, 2.2, CRIMSON)
        # motion lines
        g.line(cx - 14, cy - 11, cx - 14, cy - 5, SLATE)
        g.line(cx + 14, cy - 11, cx + 14, cy - 5, SLATE)
        draw_star(cx + 13, cy - 15, 2, YELLOW, WHITE, g=g)
        # trampoline mat
        g.elli(cx - 15, cy + 5, 30, 10, MAROON)
        g.elli(cx - 13, cy + 6, 26, 7, TEAL)
        g.elli(cx - 11, cy + 7, 22, 4, SLATE)
        g.line(cx - 11, cy + 14, cx - 14, cy + 18, MAROON)
        g.line(cx + 11, cy + 14, cx + 14, cy + 18, MAROON)
        sparkle(cx - 14, cy + 1, YELLOW, 1, g=g)

    def _icon_pancake(self, g, cx, cy, t):
        # plate
        g.elli(cx - 17, cy + 10, 34, 8, NAVY)
        g.elli(cx - 16, cy + 10.4, 32, 6.4, WHITE)
        # stack
        for i, oy in enumerate((8, 4, 0)):
            g.elli(cx - 13, cy + oy - 3, 26, 9, NAVY)
            g.elli(cx - 12, cy + oy - 2.4, 24, 7.4, BROWN)
            g.elli(cx - 10, cy + oy - 2, 20, 4, YELLOW if i == 2 else CREAM)
        # syrup + butter
        g.elli(cx - 8, cy - 3, 16, 4, CRIMSON)
        g.rect(cx - 3, cy - 8, 7, 5, YELLOW)
        g.rect(cx - 3, cy - 8, 7, 2, CREAM)
        # flip arc + sparkle
        g.line(cx - 15, cy - 10, cx - 10, cy - 15, LGRAY)
        g.line(cx - 10, cy - 15, cx - 3, cy - 17, LGRAY)
        sparkle(cx + 13, cy - 12, YELLOW, 2, g=g)
        sparkle(cx + 15, cy - 3, WHITE, 1, g=g)

    def _icon_cuckoo(self, g, cx, cy, t):
        # pendulum
        g.line(cx, cy + 10, cx + 4, cy + 16, BROWN)
        g.circ(cx + 5, cy + 17, 3, NAVY)
        g.circ(cx + 5, cy + 17, 2.2, YELLOW)
        # roof
        g.tri(cx - 16, cy - 3, cx + 16, cy - 3, cx, cy - 17, NAVY)
        g.tri(cx - 12, cy - 4, cx + 12, cy - 4, cx, cy - 14, MAROON)
        # body
        g.rect(cx - 11, cy - 3, 22, 17, NAVY)
        g.rect(cx - 9, cy - 2, 18, 15, BROWN)
        g.rect(cx - 9, cy - 2, 2, 15, MAROON)
        # face
        g.circ(cx, cy + 5, 7, NAVY)
        g.circ(cx, cy + 5, 6, CREAM)
        g.pset(cx, cy + 1, NAVY)
        g.pset(cx + 4, cy + 5, NAVY)
        g.pset(cx, cy + 9, NAVY)
        g.pset(cx - 4, cy + 5, NAVY)
        g.line(cx, cy + 5, cx + 3, cy + 3, CRIMSON)
        g.circ(cx, cy + 5, 1.2, NAVY)
        # bird in the little top door
        g.rect(cx - 5, cy - 11, 10, 6, NAVY)
        g.circ(cx, cy - 10, 4, NAVY)
        g.circ(cx, cy - 10, 3.2, YELLOW)
        g.pset(cx + 1, cy - 11, NAVY)
        g.tri(cx + 3, cy - 10, cx + 3, cy - 8, cx + 6, cy - 9, BROWN)
        sparkle(cx + 14, cy - 10, YELLOW, 2, g=g)
        sparkle(cx - 14, cy - 7, WHITE, 1, g=g)

    def _icon_curling(self, g, cx, cy, t):
        g.circ(cx + 3, cy - 4, 14, NAVY)
        g.circ(cx + 3, cy - 4, 13, SLATE)
        g.circ(cx + 3, cy - 4, 9, WHITE)
        g.circ(cx + 3, cy - 4, 5, CRIMSON)
        g.circ(cx + 3, cy - 4, 2, WHITE)
        g.elli(cx - 12, cy + 12, 16, 4, NAVY)
        g.circ(cx - 6, cy + 8, 8, NAVY)
        g.circ(cx - 6, cy + 8, 6.6, LGRAY)
        g.circ(cx - 6, cy + 8, 4.2, CRIMSON)
        g.circ(cx - 8, cy + 6, 1.6, WHITE)
        g.rect(cx - 8.6, cy - 1, 5.2, 6, NAVY)
        g.rect(cx - 7.6, cy, 3.2, 5, CRIMSON)
        g.circ(cx - 6, cy - 1, 2.6, NAVY)
        g.circ(cx - 6, cy - 1, 1.6, CRIMSON)
        sparkle(cx + 14, cy - 14, YELLOW, 2, g=g)
        sparkle(cx - 15, cy - 8, WHITE, 1, g=g)

    def _icon_basket(self, g, cx, cy, t):
        g.rect(cx + 7, cy - 15, 8, 24, NAVY)
        g.rect(cx + 8.6, cy - 13.4, 4.8, 20, WHITE)
        g.rect(cx + 9.6, cy - 7, 2.6, 7, CRIMSON)
        g.line(cx + 6, cy - 6, cx - 3, cy - 4, NAVY)
        g.elli(cx - 12, cy - 8, 22, 8, NAVY)
        g.elli(cx - 10, cy - 7, 18, 6, CRIMSON)
        for k in (-6, -2, 2, 6):
            g.line(cx + k, cy - 2, cx + k * 0.6, cy + 8, WHITE)
        g.line(cx - 4, cy + 3, cx + 4, cy + 3, LGRAY)
        g.line(cx - 2, cy + 7, cx + 2, cy + 7, LGRAY)
        g.circ(cx - 3, cy + 7, 8.2, NAVY)
        g.circ(cx - 3, cy + 7, 7, BROWN)
        g.line(cx - 10, cy + 7, cx + 4, cy + 7, MAROON)
        g.line(cx - 3, cy, cx - 3, cy + 14, MAROON)
        g.line(cx - 8, cy + 2, cx + 2, cy + 12, MAROON)
        g.pset(cx - 5, cy + 4, CREAM)
        sparkle(cx - 14, cy - 12, YELLOW, 2, g=g)

    def _icon_cannon(self, g, cx, cy, t):
        bx, by, mx, my = cx - 10, cy + 4, cx + 5, cy - 8
        ln = math.hypot(mx - bx, my - by)
        nx, ny = -(my - by) / ln, (mx - bx) / ln

        def tube(hw, col):
            g.tri(bx + nx * hw, by + ny * hw, bx - nx * hw, by - ny * hw,
                  mx + nx * hw, my + ny * hw, col)
            g.tri(bx - nx * hw, by - ny * hw, mx + nx * hw, my + ny * hw,
                  mx - nx * hw, my - ny * hw, col)

        tube(7.4, NAVY)
        tube(5.2, BLUE)
        g.line(cx - 8, cy + 6, cx + 3, cy - 4, LGRAY)
        g.circ(mx, my, 5.4, NAVY)
        g.circ(mx, my, 3.8, BROWN)
        g.circ(mx, my, 2.0, NAVY)
        g.tri(cx - 15, cy + 12, cx - 1, cy + 12, cx - 9, cy + 1, NAVY)
        g.tri(cx - 12, cy + 11, cx - 4, cy + 11, cx - 9, cy + 4, MAROON)
        g.circ(cx - 7, cy + 11.6, 5.4, NAVY)
        g.circ(cx - 7, cy + 11.6, 3.8, MAROON)
        g.circ(cx - 7, cy + 11.6, 1.4, LGRAY)
        for ox, oy, col in ((12, 9.4, CRIMSON), (6, 9.4, YELLOW), (9, 2.8, MINT)):
            g.rect(cx + ox - 3.6, cy + oy - 3.2, 7.2, 6.4, NAVY)
            g.rect(cx + ox - 2.8, cy + oy - 2.4, 5.6, 4.8, col)
        sparkle(cx + 13, cy - 9, YELLOW, 2, g=g)
        sparkle(cx - 14, cy - 11, WHITE, 1, g=g)

    def _icon_ring(self, g, cx, cy, t):
        g.line(cx - 16, cy + 14, cx + 16, cy + 14, MAROON)
        g.rect(cx - 13, cy + 11, 26, 3, CREAM)
        for ox, col in ((-8, MINT), (8, YELLOW)):
            g.rect(cx + ox - 5, cy + 1, 10, 12, NAVY)
            g.rect(cx + ox - 4, cy + 2, 8, 10, col)
            g.rect(cx + ox - 2.4, cy - 5, 4.8, 6, NAVY)
            g.rect(cx + ox - 1.6, cy - 4.4, 3.2, 5.4, col)
            g.rect(cx + ox - 2.6, cy - 8, 5.2, 3.2, NAVY)
            g.rect(cx + ox - 1.8, cy - 7.4, 3.6, 2, CRIMSON)
        for r in (8, 7, 6):
            g.circb(cx - 8, cy - 3, r, CRIMSON)
        g.pset(cx - 13, cy - 8, WHITE)
        for r in (7, 6, 5):
            g.circb(cx + 9, cy - 9, r, SLATE)
        g.pset(cx + 5, cy - 13, WHITE)
        sparkle(cx + 14, cy + 3, YELLOW, 2, g=g)
        sparkle(cx - 15, cy + 4, WHITE, 1, g=g)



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
        self.bgm = -1
        self.sound_on = _load_sound_pref()
        # The last few activities we visited (so "shuffle" never repeats them).
        self.recent_scenes = []
        # Swallow the stray click that dismisses the web runtime's start prompt
        # (on touch screens that same tap can arrive on the canvas).
        self.lock_t = 0.45
        # Active iris transition (None when no screen change is in progress).
        self.wipe = None

        self.menu = MenuActivity(self)
        # scene indices: 0 menu, 1..52 (the menu card order is set by TILES)
        # scene indices: 0 menu, 1..N in GAME_SPECS order (one row per game)
        self.scenes = [self.menu]
        self.scene_by_key = {}
        self.key_to_scene_index = {}
        for i, spec in enumerate(GAME_SPECS, 1):
            scene = spec.cls(self)
            scene.bgm = spec.bgm
            self.scenes.append(scene)
            self.scene_by_key[spec.key] = scene
            self.key_to_scene_index[spec.key] = i
        self.scene_index = 0
        self.scene = self.menu

        self._playm(0)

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

        # -- track 1 "bounce": a bouncier, playful hop -----------------------
        lead2 = (
            "T150 Q60 @2 V52 O4 "
            "C8 E8 G8 E8 C8 E8 G8 R8 "
            "D8 F8 A8 F8 D8 F8 A8 R8 "
            "E8 G8 >C8 <G8 E8 G8 >C8 R8 < "
            "F8 A8 >C8 <A8 F8 A8 >C8 R8 "
            "C8 E8 G8 >C8 <G8 E8 G8 R8 "
            "D8 F8 A8 F8 D8 G8 B8 R8 "
            "E8 G8 >C8 <G8 F8 A8 >C8 R8 < "
            "G8 B8 D8 B8 G8 B8 D8 R8"
        )
        bass2 = (
            "T150 Q70 @0 V80 O2 "
            "C8 R8 G8 R8 C8 R8 G8 R8 "
            "D8 R8 A8 R8 D8 R8 A8 R8 "
            "C8 R8 G8 R8 C8 R8 G8 R8 "
            "F8 R8 >C8 R8 F8 R8 >C8 R8 < "
            "C8 R8 G8 R8 C8 R8 G8 R8 "
            "D8 R8 A8 R8 G8 R8 D8 R8 "
            "C8 R8 G8 R8 F8 R8 >C8 R8 < "
            "G8 R8 D8 R8 G8 R8 D8 R8"
        )
        pyxel.sounds[BGM2_LEAD].mml(lead2)
        pyxel.sounds[BGM2_BASS].mml(bass2)
        pyxel.musics[1].set([BGM2_LEAD], [BGM2_BASS])

        # -- track 2 "night": a slow, dreamy music-box waltz ----------------
        lead3 = (
            "T100 Q58 @2 V46 O4 "
            "C8 E8 G8 >C8 <G8 E8 A8 >C8 <E8 A8 E8 >C8 < F8 A8 >C8 <A8 F8 "
            "G8 B8 D8 G8 D8 B8 C8 E8 G8 >C8 <G8 E8 A8 >C8 <E8 A8 E8 >C8 < "
            "F8 A8 >C8 <A8 F8 G8 B8 D8 G8 D8 B8 >C8 <G8 E8 G8 E8 C8 "
            "G8 E8 C8 E8 C4"
        )
        bass3 = (
            "T100 Q62 @0 V68 O2 "
            "C8 R4 G8 R4 A8 R4 E8 R4 F8 R4 >C8 R4 < G8 R4 D8 R4 "
            "C8 R4 G8 R4 A8 R4 E8 R4 F8 R4 >C8 R4 < G8 R4 D8 R4"
        )
        pyxel.sounds[BGM3_LEAD].mml(lead3)
        pyxel.sounds[BGM3_BASS].mml(bass3)
        pyxel.musics[2].set([BGM3_LEAD], [BGM3_BASS])

        # -- track 3 "march": a cheerful little parade ----------------------
        lead4 = (
            "T132 Q68 @1 V50 O4 "
            "C8 C8 G8 G8 A8 A8 G4 "
            "F8 F8 E8 E8 D8 D8 C4 "
            "C8 C8 G8 G8 A8 A8 G4 "
            "F8 F8 E8 E8 D8 D8 C4 "
            "G8 G8 >C8 <G8 E8 G8 >C4< "
            "F8 F8 A8 F8 D8 F8 A4 "
            "G8 G8 B8 G8 D8 G8 B4 "
            "C8 C8 G8 G8 A8 A8 G4 "
            "F8 F8 E8 E8 D8 D8 C4"
        )
        bass4 = (
            "T132 Q72 @0 V82 O3 "
            "C8 R8 C8 R8 G8 R8 C8 R8 "
            "F8 R8 >C8 R8 <G8 R8 C8 R8 "
            "C8 R8 C8 R8 G8 R8 C8 R8 "
            "F8 R8 >C8 R8 <G8 R8 C8 R8 "
            "C8 R8 G8 R8 E8 R8 C8 R8 "
            "F8 R8 >C8 R8 <F8 R8 C4 "
            "G8 R8 G8 R8 D8 R8 G8 R8 "
            "C8 R8 C8 R8 G8 R8 C8 R8 "
            "F8 R8 >C8 R8 <G8 R8 C4"
        )
        pyxel.sounds[BGM4_LEAD].mml(lead4)
        pyxel.sounds[BGM4_BASS].mml(bass4)
        pyxel.musics[3].set([BGM4_LEAD], [BGM4_BASS])

        # -- track 4 "sunny skip": a bright skipping tune ---------------------
        lead5 = (
            "T138 Q64 @2 V52 O4 "
            "G8 E8 G8 >C8 <G8 E8 D8 R8 "
            "G8 E8 G8 >C8 <G8 E8 E8 R8 "
            "A8 F8 A8 >C8 <A8 F8 D8 R8 "
            "A8 F8 A8 >C8 <A8 F8 D8 R8 "
            "G8 E8 G8 >C8 <G8 B8 D8 R8 "
            ">C8 <G8 E8 G8 D8 G8 B8 R8 "
            "G8 E8 G8 >C8 <G8 B8 D8 R8 "
            ">C8 <G8 E8 G8 D8 G8 >C8 R8"
        )
        bass5 = (
            "T138 Q70 @0 V78 O2 "
            "G8 R8 D8 R8 G8 R8 D8 R8 G8 R8 D8 R8 G8 R8 D8 R8 "
            "C8 R8 G8 R8 C8 R8 G8 R8 D8 R8 A8 R8 D8 R8 A8 R8 "
            "G8 R8 D8 R8 G8 R8 D8 R8 C8 R8 G8 R8 D8 R8 G8 R8 "
            "G8 R8 D8 R8 G8 R8 D8 R8 G8 R8 D8 R8 G8 R8 D8 R8"
        )
        pyxel.sounds[BGM5_LEAD].mml(lead5)
        pyxel.sounds[BGM5_BASS].mml(bass5)
        pyxel.musics[4].set([BGM5_LEAD], [BGM5_BASS])

        # -- track 5 "matsuri": a little festival tune ------------------------
        lead6 = (
            "T124 Q70 @1 V52 O4 @ENV1{127,2,112,7,70,12,0} "
            "D8 D8 E8 G8 A8 A8 G8 R8 "
            "A8 G8 E8 D8 E8 G8 E8 R8 "
            "D8 D8 E8 G8 A8 >C8 <A8 G8 R8 "
            "A8 G8 E8 D8 G8 A8 D8 R8 "
            "D8 E8 G8 A8 >C8 D8 <A8 G8 R8 "
            "A8 G8 E8 G8 D8 E8 D8 R8 "
            "D8 D8 E8 G8 A8 A8 G8 R8 "
            "A8 G8 E8 D8 E8 G8 E8 R8"
        )
        bass6 = (
            "T124 Q74 @0 V82 O2 @ENV1{127,3,100,8,50,12,0} "
            "D8 R8 D8 R8 A8 R8 D8 R8 D8 R8 D8 R8 A8 R8 D8 R8 "
            "G8 R8 G8 R8 D8 R8 G8 R8 G8 R8 G8 R8 D8 R8 G8 R8 "
            "D8 R8 D8 R8 A8 R8 D8 R8 D8 R8 D8 R8 A8 R8 D8 R8 "
            "D8 R8 D8 R8 A8 R8 D8 R8 A8 R8 A8 R8 A8 R8 A8 R8"
        )
        pyxel.sounds[BGM6_LEAD].mml(lead6)
        pyxel.sounds[BGM6_BASS].mml(bass6)
        pyxel.musics[5].set([BGM6_LEAD], [BGM6_BASS])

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
            SND_WATER: "T400 Q85 @1 V92 O5 @GLI1{420,6} C16 E16 G8",
            SND_BELL: "T520 Q85 @2 V94 O6 E16 G8",
            SND_WHEE: "T420 Q88 @0 V96 O5 @GLI1{520,8} G8 E8 C8",
            SND_BOOM: "T240 Q88 @0 V112 O2 @ENV1{127,4,120,10,45,14,0} C8 @3 V70 O1 C8",
            SND_WHISTLE: "T360 Q86 @1 V94 O5 @ENV1{127,2,105,6,75,10,0} G8 C8 G8 C8 G4",
            SND_SWOOSH: "T300 Q80 @3 V70 O3 @ENV1{127,2,70,5,30,8,0} C16 R16 C8",
            SND_SPLASH: "T380 Q82 @3 V92 O4 @ENV1{127,2,100,6,45,10,0} C16 @1 V72 O5 G16 @3 V96 O2 C8",
            SND_ROLL: "T240 Q80 @0 V88 O2 @ENV1{127,2,92,6,45,8,0} C16 D16 E16 G8",
            SND_CUCKOO: "T260 Q84 @2 V96 O5 G8 E8 R8 G8 E4",
            SND_BEEP: "T480 Q80 @0 V88 O4 C16 E16 G8 E16 C16 G4",
            SND_SWISH: "T520 Q82 @3 V74 O3 @ENV1{127,2,72,5,30,8,0} C16 R16 @2 V80 O5 E16 G8",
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
        if not self.sound_on:
            return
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

    def _playm(self, idx, force=False):
        """Start one of the looping background tunes (0..3)."""
        changed = idx != self.bgm
        self.bgm = idx
        if not self.sound_on or (not changed and not force):
            return
        try:
            pyxel.playm(idx, loop=True)
        except Exception:  # pragma: no cover
            pass

    def toggle_sound(self):
        """Turn all sound off/on (the speaker button on the menu, or M)."""
        self.sound_on = not self.sound_on
        _save_sound_pref(self.sound_on)
        if self.sound_on:
            self._playm(self.bgm, force=True)
            self._play(3, SND_POP)
        else:
            self.sfx_q = []
            try:
                pyxel.stop()
            except Exception:  # pragma: no cover
                pass

    def index_of(self, key):
        """Scene index for a game's catalogue key (for example "BOWLING")."""
        return self.key_to_scene_index[key]

    def next_scene_index(self):
        """Pick another activity: not the recent ones, and a fresh tune if possible."""
        banned = set(self.recent_scenes[-3:])
        banned.add(self.scene_index)
        pool = [i for i in range(1, len(self.scenes)) if i not in banned]
        if not pool:
            pool = [i for i in range(1, len(self.scenes)) if i != self.scene_index]
        cur_bgm = getattr(self.scene, "bgm", 0)
        fresh = [i for i in pool if getattr(self.scenes[i], "bgm", 0) != cur_bgm]
        return self.rng.choice(fresh if fresh else pool)

    def scene_tint(self, index):
        """Card colour of the activity with this scene index."""
        for tile in self.menu.TILES:
            if tile[1] == index:
                return tile[2]
        return YELLOW

    def open_scene(self, index):
        """Switch scenes immediately (used by tests and by the wipe itself)."""
        if index == self.scene_index:
            return
        self.scene_index = index
        self.scene = self.scenes[index]
        self.sfx_q = []
        if index != 0:
            # remember which card we are playing, so Home returns to its page
            self.menu.sel = self.menu.card_of_scene.get(index, 0)
            if index in self.recent_scenes:
                self.recent_scenes.remove(index)
            self.recent_scenes.append(index)
            if len(self.recent_scenes) > 3:
                self.recent_scenes.pop(0)
        want = getattr(self.scene, "bgm", 0)
        if want != self.bgm:
            self._playm(want)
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

        if self.scene_index == 0:
            # speaker button in the menu corner (and the M key on a keyboard)
            if inp.pressed and (inp.px - SOUND_X) ** 2 + (inp.py - SOUND_Y) ** 2 <= SOUND_HIT ** 2:
                self.toggle_sound()
                return
            if pyxel.btnp(pyxel.KEY_M):
                self.toggle_sound()
                return

        if self.scene_index != 0 and inp.pressed:
            if (inp.px - HOME_X) ** 2 + (inp.py - HOME_Y) ** 2 <= HOME_HIT ** 2:
                self._play(3, SND_POP)
                self.start_wipe(0, HOME_X, HOME_Y, CREAM)
                return
            if (inp.px - NEXT_X) ** 2 + (inp.py - NEXT_Y) ** 2 <= NEXT_HIT ** 2:
                self._play(3, SND_POP)
                nxt = self.next_scene_index()
                self.start_wipe(nxt, NEXT_X, NEXT_Y, self.scene_tint(nxt))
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
            draw_next_icon(NEXT_X, NEXT_Y, self.time)
        else:
            draw_sound_icon(SOUND_X, SOUND_Y, self.sound_on)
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
