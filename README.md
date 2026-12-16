# Carbon Copy

**Meridian Research Laboratories, 1958.** The night shift has vanished. Dr Vale finds a time card stamped with tomorrow’s departure.

![Arithmetic, with its ivory instrument bank and wall of indicator lights](view3.png)

## Play offline

[Download Carbon-Copy.html](https://github.com/atacelbis/carbon-copy/raw/refs/heads/main/Carbon-Copy.html) and open it in a desktop browser. The entire game fits in that file. You can also choose **Code → Download ZIP**, extract it and open `Carbon-Copy.html`.

Explore four linked rooms, recover three records in any order and consult the green scope in Arithmetic. There are two endings. Reloading starts a new game.

| Control | Action |
| --- | --- |
| WASD or arrow keys | Move along the two isometric axes. Walk through an open doorway or past a floor arrow to change rooms. |
| E | Inspect a record on or next to your tile, or consult the scope. |
| M | Show the rooms you’ve visited and the passages leading out. |
| A or D | Choose an ending when prompted. |

## Inside the lab

Soft green carpet, cool blue floors and warm enamel cabinets mark the departments. Narrow highlights and contact shadows give the panels depth. The night shift is empty, but the reels and printer are still running.

### Motion and personnel

![Walking, punching a card, drinking coffee, opening a door, spinning reels and feeding a line printer](motion.gif)

Stand beside the card punch or a desk with a cup and press **E**. In the Punch Office the card punch is on the left beside the filing drawers, and the cup is on the lamp desk at right. Green indicators mark passage doors that slide open as you approach. Coffee and blank cards are optional. Neither changes the record count. The game respects the browser’s reduced motion preference at startup.

![Day shift personnel with Dr Vale, a keypunch operator, a technician and a records clerk](staff.png)

The three day-shift staff are character studies. Only Dr Vale is present in the playable rooms.

[Animation atlas](motion.png) · [Motion source](motion.py)

The atlas uses eight frames per row. The rows are walking toward the camera, walking away, punch, coffee, door, tape and printer. Mirror the walk cycles for the opposite directions. Each frame uses the same anchor as the still tiles.

### 01 · Punch Office

![Dr Vale in the Punch Office with a red telephone and green carpet](view0.png)

### 02 · Tape Vault

![Rows of reel-to-reel units in the Tape Vault](view1.png)

### 03 · Personnel

![Personnel office with filing cabinets and glazed partitions](view2.png)

### 04 · Arithmetic

[Open the control room at full size](view3.png)

## Proportions and colour

![Dr Vale at the same pixel scale as a doorway, tape cabinet, paired screen and signal bay](proportions.png)

The upright modules use a 1∶3 width-to-height ratio measured on each face before isometric projection. A wall bay measures 25 × 75 pixels, a door or machine face 20 × 60, and each half of a divider 12 × 36. The horizontal work surfaces and floor grid keep their own proportions.

The offices pair green carpet with bone-white partitions and petrol glass. The computer rooms use red enamel, dark instrument panels and ivory controls. The fictional 1958 lab borrows visual cues from the later IBM System/360 and the office interiors of *Severance*.

## Modular pixel art

![Catalogue of walls, equipment, furniture, character sprites and control panels](catalogue.png)

[Browse all 87 still sprites](tiles/) · [Room layouts](plan.json) · [Art generator](art.py) · [Game source](game.template)

Each module occupies one cell or one edge. The control desk joins two gauge units to a central scope. The signal panels and transom walls include a strip of the fluorescent ceiling.

| Measurement | Native pixels |
| --- | --- |
| Floor diamond | 50 × 25 |
| Sprite canvas | 50 × 108, anchored at (25, 93) |
| Dr Vale at rest | 16 × 51 |
| Room canvas | 440 × 288, grid origin at (206, 96) |

For cell `(x, y)`, offset the origin by `(25 * (x - y), floor(25 * (x + y) / 2))`. Round once per cell so the vertical steps alternate between 12 and 13 pixels. Draw in ascending order of `x + y`. Use nearest-neighbour filtering at integer scales. The `_L` suffix marks a mirrored sprite.

## Rebuild

With Python 3 and Pillow, run these commands from the project folder.

```sh
python -m pip install Pillow
python build.py
```

Edit `art.py` for sprites and layouts, `motion.py` for the animation strips and staff, or `game.template` for gameplay. The build regenerates the PNGs, room plan and offline HTML, checks sprite dimensions, the palette, tile seams and reachability, and writes `Carbon-Copy-50.zip` in the parent directory.
