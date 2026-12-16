# Carbon Copy

**Meridian Research Laboratories, 1958.** The night shift has vanished. Dr Vale finds a time card stamped with tomorrow’s departure.

![Arithmetic, with its ivory instrument bank and wall of indicator lights](view3.png)

## Play offline

[Download Carbon-Copy.html](https://github.com/atacelbis/carbon-copy/raw/refs/heads/main/Carbon-Copy.html) and open it in a desktop browser. The entire game fits in that file. You can also choose **Code → Download ZIP**, extract it and open `Carbon-Copy.html`.

Explore four linked rooms, recover three records in any order and consult the green scope in Arithmetic. There are two endings. Reloading starts a new game.

| Control | Action |
| --- | --- |
| WASD or arrow keys | Move along the two isometric axes. Walk through a dark doorway or past a floor arrow to change rooms. |
| E | Inspect a record on or next to your tile, or consult the scope. |
| M | Show the rooms you’ve visited and the passages leading out. |
| A or D | Choose an ending when prompted. |

## Inside the lab

The room studies use extra lighting. The playable prototype uses the same modules with simpler lighting and immediate transitions.

### 01 · Punch Office

![Dr Vale in the Punch Office with a red telephone and blue floor stripes](view0.png)

### 02 · Tape Vault

![Rows of reel-to-reel units in the Tape Vault](view1.png)

### 03 · Personnel

![Personnel office with filing cabinets and glazed partitions](view2.png)

### 04 · Arithmetic

[Open the control room at full size](view3.png)

## Modular pixel art

![Catalogue of walls, equipment, furniture, character sprites and control panels](catalogue.png)

[Browse all 84 PNGs](tiles/) · [Room layouts](plan.json) · [Art generator](art.py) · [Game source](game.template)

Each module occupies one cell or one edge. The control desk joins two gauge units to a central scope. The signal panels and transom walls include a strip of the fluorescent ceiling.

| Measurement | Native pixels |
| --- | --- |
| Floor diamond | 50 × 25 |
| Sprite canvas | 50 × 90, anchored at (25, 75) |
| Dr Vale at rest | 19 × 41 |
| Room canvas | 440 × 270, grid origin at (206, 78) |

For cell `(x, y)`, offset the origin by `(25 * (x - y), floor(25 * (x + y) / 2))`. Round once per cell so the vertical steps alternate between 12 and 13 pixels. Draw in ascending order of `x + y`. Use nearest-neighbour filtering at integer scales. The `_L` suffix marks a mirrored sprite.

## Rebuild

With Python 3 and Pillow, run these commands from the project folder.

```sh
python -m pip install Pillow
python build.py
```

Edit `art.py` for sprites and layouts or `game.template` for gameplay. The build regenerates the PNGs, room plan and offline HTML, checks tile seams and reachability, and writes `Carbon-Copy-50.zip` in the parent directory.
