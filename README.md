[![make.fun · u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b](https://make.fun/badge/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b?utm_source=github&utm_medium=readme&utm_campaign=u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b)
[![rank](https://make.fun/badge/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b/inifikry/big-scoop-no-42-makefun/rank.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b)
[![reward](https://make.fun/badge/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b/inifikry/big-scoop-no-42-makefun/reward.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b?utm_source=github&utm_medium=readme&utm_campaign=u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b)

# The Big Scoop, No. 42

A shopfront drawn by a program: an ice-cream shop whose building is a
giant ice cream. The pink scoop with chocolate sauce, sprinkles and a
cherry is the roof, the waffle cone is the walls, round windows look
out of the scoop, a wooden sign reads "BIG SCOOP - ICE CREAM", a
striped awning shades the teal door, and the number 42 sits on a brass
plaque on the door, next to a hanging OPEN sign. Mini cone planters
flank the pavement.

Pure Python standard library, no Pillow: the picture is rasterised by
hand (shapes, a 5x7 bitmap font, and a hand-written PNG encoder).

## Run

```sh
python3 main.py
```

Writes a 600x800 portrait PNG to `/output/entry.png`. The output is
deterministic: every run produces the identical file.
