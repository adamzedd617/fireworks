#!/usr/bin/env python3
"""ASCII fireworks over a bridge in the terminal.

Renders a suspension bridge along the bottom of the screen, with
fireworks launched from the deck and exploding in the sky above it.
Plain ASCII characters + ANSI colors. Press Ctrl+C to stop.

Usage:
    python3 fireworks.py
"""
import math
import random
import shutil
import sys
import time
import tty
import termios

DIM = "\033[2m"
BOLD = "\033[1m"
RESET = "\033[0m"
HIDE_CURSOR = "\033[?25l"
SHOW_CURSOR = "\033[?25h"
GRAY = "\033[97m"
DIM_GRAY = DIM + "\033[97m"
DIM_CYAN = DIM + "\033[96m"
COLORS = [
    "\x1b[91m",  # red
    "\033[93m",  # yellow
    "\033[92m",  # green
    "\033[96m",  # cyan
    "\033[94m",  # blue
    "\033[95m",  # magenta
    BOLD + "\033[97m",  # bright white
]


def build_scene(cols, rows):
    """Precompute the bridge + water scene as a {(x, y): (char, color)} dict."""
    cells = {}
    deck_y = rows - 2
    top_y = max(0, rows - 6)

    if cols >= 40:
        tx1 = int(cols * 0.30)
        tx2 = int(cols * 0.70)

        # Cables first (so the towers drawn afterwards take precedence)

        # Left cable: from edge of deck up to left tower top
        for x in range(0, tx1):
            t = x / tx1
            row = top_y + round((deck_y - top_y - 1) * (1 - t) ** 2)
            cells[(x, row)] = (".", DIM_GRAY)

        # Middle cable: drapes between the two tower tops
        span = tx2 - tx1
        for x in range(tx1 + 2, tx2 - 1):
            frac = (x - tx1) / span
            row = top_y + round(2 * math.sin(math.pi * frac))
            cells[(x, row)] = (".", DIM_GRAY)
            # Hanger cables down to the deck (avoid the towers)
            if x % 4 == 0 and min(abs(x - tx1), abs(x - tx2)) > 2:
                for y in range(row + 1, deck_y):
                    cells[(x, y)] = (".", DIM_GRAY)

        # Right cable: mirror of the left one
        for x in range(tx2 + 1, cols):
            t = (x - tx2) / (cols - 1 - tx2)
            row = top_y + round((deck_y - top_y - 1) * t ** 2)
            cells[(x, row)] = (".", DIM_GRAY)

        # Towers (two wide), drawn on top of the cables
        for tx in (tx1, tx2):
            for y in range(top_y, deck_y):
                cells[(tx, y)] = ("|", GRAY)
            cells[(tx - 1, top_y)] = ("_", GRAY)
            cells[(tx + 1, top_y)] = ("_", GRAY)

    # Deck
    for x in range(cols):
        cells[(x, deck_y)] = ("=", GRAY)

    # Water is animated per-frame in main(); not part of the static scene
    return cells, deck_y


class Explosion:
    def __init__(self, x, y, color):
        self.x, self.y, self.color = x, y, color
        self.life = random.randint(14, 20)
        speed = random.uniform(0.45, 0.9)
        angles = [i * math.tau / 40 + random.uniform(-0.03, 0.03)
                  for i in range(40)]
        self.pts = [
            (x, y, math.cos(a) * speed * random.uniform(0.7, 1.2),
             math.sin(a) * speed * random.uniform(0.7, 1.2))
            for a in angles
        ]
        self.char = random.choice(list("*.x+o#%&@"))

    def step(self):
        self.life -= 1
        for i, (x, y, dx, dy) in enumerate(self.pts):
            x += dx
            y += dy
            dy += 0.03          # gravity
            dx *= 0.985         # drag
            dy *= 0.985
            self.pts[i] = (x, y, dx, dy)

    @property
    def particles(self):
        return [(int(x), int(y), self.char, self.color)
                for x, y, _, _ in self.pts
                if self.life > 0]


class Firework:
    def __init__(self, cols, rows, launch_y):
        self.w = cols
        self.x = random.randint(2, cols - 3)
        self.y = launch_y
        # Explode in the sky, well above the bridge
        self.explode_at = random.randint(1, max(2, launch_y - 8))
        self.color = random.choice(COLORS)
        self.char = random.choice(list("*.+x#"))
        self.explosion = None

    @property
    def done(self):
        return self.explosion is not None and self.explosion.life <= 0

    def step(self):
        """Advance one frame; return [(x, y, char, color), ...] to draw."""
        if self.explosion:
            self.explosion.step()
            if self.explosion.life <= 0:
                self.explosion = None
                return []
            return self.explosion.particles
        # Rocket flying up from the bridge deck
        self.y -= random.randint(2, 3)
        if self.y <= self.explode_at:
            self.explosion = Explosion(self.x, self.y, self.color)
        return [(self.x, self.y, self.char, self.color)]


def main():
    cols, rows = shutil.get_terminal_size((80, 24))
    old = None
    if sys.platform != "win":
        try:
            old = termios.tcgetattr(sys.stdin.fileno())
            tty.setcbreak(sys.stdin.fileno())
        except termios.error:
            old = None  # stdin is not a TTY; run without cbreak

    scene, deck_y = build_scene(cols, rows)
    fireworks = []
    frame = 0
    print(HIDE_CURSOR, end="", flush=True)
    try:
        while True:
            frame += 1
            # Spawn fireworks above the bridge now and then
            if len(fireworks) < 3 and random.random() < 0.07:
                fireworks.append(Firework(cols, rows, deck_y - 1))

            fireworks = [f for f in fireworks if not f.done]

            # Base frame: bridge scene, with the water shimmering
            cells = {}
            for x in range(cols):
                cells[(x, rows - 1)] = ("~" if x % 2 == frame % 2 else " ",
                                        DIM_CYAN)
            cells.update(scene)

            # Overlay the fireworks
            for f in fireworks:
                for x, y, ch, col in f.step():
                    if 0 <= x < cols and 0 <= y < rows:
                        cells[(x, y)] = (ch, col)

            # Render
            lines = []
            for r in range(rows):
                row = [" "] * cols
                for x in range(cols):
                    cell = cells.get((x, r))
                    row[x] = cell[1] + cell[0] + RESET if cell else " "
                lines.append("".join(row))
            print("\033[H")
            print("\n".join(lines))

            time.sleep(0.05)
    except KeyboardInterrupt:
        pass
    finally:
        print(RESET, end="")
        print(SHOW_CURSOR, end="")
        if old is not None:
            termios.tcsetattr(sys.stdin.fileno(), termios.TCSAFLUSH, old)
        print()
        print("Bye! ✳")


if __name__ == "__main__":
    main()
