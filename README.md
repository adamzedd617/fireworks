# ASCII Fireworks 🎆

An animated fireworks show in your terminal — rendered with plain ASCII
characters and ANSI colors. Rockets launch from the deck of a suspension
bridge, explode into particle rings in the sky, and fall back onto the
water below.

```
                ........_|_.                           ._|_........
         .......        | x..x...      xx  x    ......  |         .......
    .....               |   .   .................   .   |                ....
...                     |   . xx. xx.   .   .   .   .   |                    ...
================================================================================
~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~
```

## Run it

Requires Python 3.8+ and a terminal that supports ANSI colors.

```bash
python3 fireworks.py
```

Press `Ctrl+C` to stop; your terminal (cursor, colors) is restored
cleanly.

## What you'll see

- A suspension bridge spans the bottom of the screen:
  towers, main cables, hanger cables, deck, and shimmering water.
- Fireworks launch randomly from the bridge deck and burst into a ring of
  particles that expands with drag and gravity, then fades out.
- Each burst gets a random color (red, yellow, green, cyan, blue,
  magenta, bright white).

## Tweak it

All the fun knobs are at the top of `fireworks.py`:

| Setting | What it does |
| --- | --- |
| `COLORS` | Burst colors |
| `time.sleep(0.05)` | Frame rate (~20 fps) |
| `random.random() < 0.07` | How often a new firework launches |
| `range(40)` in `Explosion.__init__` | Ring density (particles per burst) |
| `cols * 0.30` / `cols * 0.70` in `build_scene` | Tower positions |

## How it works

- `build_scene()` precomputes the bridge as a `{(x, y): (char, color)}`
  grid — towers, cables (parabolic sag), and deck.
- `Firework` is the rocket phase: flies up from the deck, then spawns an
  `Explosion`.
- `Explosion` simulates 40 ring particles with velocity, drag, and
  gravity, and fades out over ~14–20 frames.
- Each frame re-renders the whole screen in place using the ANSI
  "cursor home" escape (`\033[H`) in cbreak mode (no screen scrolling).

No dependencies beyond the Python standard library.
