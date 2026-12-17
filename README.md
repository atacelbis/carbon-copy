# Carbon Copy

**[Download the playable ZIP](https://github.com/atacelbis/carbon-copy/raw/refs/heads/main/downloads/Carbon-Copy-Meridian.zip)** · [Single HTML file](https://github.com/atacelbis/carbon-copy/raw/refs/heads/main/Carbon-Copy.html) · [Radio sampler (MP3)](https://github.com/atacelbis/carbon-copy/raw/refs/heads/main/downloads/Meridian-Radio.mp3) · [Controls](PLAY.txt) · [Floor directory](tower.png)

*16 October 1958, 11.17 p.m.* Dr E. Vale comes up from the soundproof laboratory under River Street. The night shift has disappeared. The time office has already stamped Vale’s departure for six tomorrow morning.

![Meridian Plaza and the Carbon Copy title screen](gallery/start.png)

## Begin the night shift

Extract the ZIP and open **Carbon-Copy.html** in a current desktop browser. The game, bitmap type, music and recorded voices all run offline from this one file.

Press **E** to begin. Go right along the carpet to the green door marked **01**. Inside, inspect the gold mark above the reception desk. The notebook keeps a copy of everything you read. The clock advances as you resolve leads, so you can take your time.

| Keys | Action |
| --- | --- |
| WASD or arrows | Walk on the two isometric axes. You can also click a door or a marked object to walk to it. |
| E or Enter | Inspect, file a document, operate a machine or confirm a choice. |
| M | Open or close the notebook. A and D change tabs. W and S browse. E reopens an entry. |
| Number keys | Enter a code. A or Backspace erases a digit. You can consult your notebook mid-code. |
| R | Replay the current recording. |
| J | Switch the music off or on independently of calls and sound effects. |
| Q | Toggle all sound. The written record carries the clues if you play silently. |
| Esc | Back or pause. N from pause returns to the title. |

The game saves progress in your browser when local storage is available. Use the same file path and browser profile to continue. Private sessions, storage restrictions or clearing site data can remove the save. The pause screen reports a failed save. Starting a new game from the title asks for confirmation.

## A night in 52 storeys

![The lower windows of the atrium seen from the division directors’ lobby](gallery/atrium.png)

Two management mezzanines sit between the original five departments. On M1, section chief Inez Calder has a pair of nail scissors and a stack of forms. What you do with her name follows you to Arthur Lyle’s office on M2. The notebook keeps the version of each exchange you experienced. Existing saves keep their previous clearances. If a room changed shape, you resume at its entrance.

The lift occupies **one tile**. It suggests the next lead. Use W and S to select another floor, A and D to jump ten floors and E to ride. The brass M1 and M2 switches are below the numbered banks. A red dash marks a restricted floor. Press E during transit to skip the ride.

| Floors | Department |
| --- | --- |
| 01–10 | General Offices |
| 11–20 | Personnel |
| **M1** | **Section Chiefs** |
| 21–30 | Data Processing |
| 31–40 | Control |
| **M2** | **Division Directors** |
| 41–50 | Executive |

![The Tape Vault in the playable build](gallery/vault.png)

The 107 spaces include 52 landings, 52 rooms and three hidden spaces. The offices share modular furniture and room layouts. Some floors have L-shaped approaches and open atria. The relay gallery runs for 24 tiles. The Appeals telephone booth takes just four.

Search for 55 records, including outside calls, witness statements and dictation. Follow the 22 main leads or explore the offices in any order your clearance permits. Some detours change the last decision.

[Meet Calder](gallery/chief.png) · [Ride the lift](gallery/ride.png) · [Relay gallery](gallery/bridge.png) · [See the lift panel](gallery/car.png) · [Field book](gallery/map.png) · [Punched card reader](gallery/deck.png) · [Arithmetic](gallery/mainframe.png)

The notebook maps visited rooms and lists findings, inventory and tasks. On the map, click a visited floor repeatedly to switch between its known spaces. The four endings share a final checkpoint. Press E after an ending to return with your notebook and look for another outcome.

## Art and sound

Every floor uses 50 × 25 pixel diamonds. A wall bay is 25 × 75 before projection. Dr Vale stands 51 pixels tall. Concourse is an original proportional pixel sans with seven-pixel capitals and two extra rows for descenders. Tabular numerals keep the lift indicator steady. All lettering stays on the 480 × 352 pixel grid. The game respects the browser's reduced-motion preference.

![Walking, punching cards, drinking coffee, sliding doors, tape reels and the printer](motion.gif)

The palette pairs petrol glass, ivory partitions and green carpet with red enamel cabinets. The fictional 1958 lab borrows from mid-century glass towers and the later IBM System/360. The tower has a separate dawn illustration. The five fictional wire recordings are synthetic excerpts made with FFmpeg's Flite filter and the CMU rms, slt and awb voices. Vale’s written notes include additional observations.

[Base tile catalogue](catalogue.png) · [Meridian furniture](furnishings.png) · [Sprite proportions](proportions.png) · [Day shift character studies](staff.png) · [Animation atlas](motion.png)

The four original room studies survive in the tower as the [Punch Office](view0.png), [Tape Vault](view1.png), [Personnel](view2.png) and [Arithmetic](view3.png). These early illustrations differ from the playable rooms.

## Meridian Radio

[Listen to the two-minute sampler](https://github.com/atacelbis/carbon-copy/raw/refs/heads/main/downloads/Meridian-Radio.mp3)

The game synthesises five original lounge arrangements from 8-bit wavetables, a brushed rhythm and a walking bass figure. Each station resumes its own tune. Music recedes while you read and during recordings. Use **J** for music or **Q** for all audio.

| Track | Heard in |
| --- | --- |
| Sixteen Past Five | Lobby and General Offices |
| Please Remain Seated | Lift directory and moving car |
| An Extra Copy | Personnel and Data Processing |
| For Internal Use | Both management levels |
| The Last Despatch | Control and Executive |

## Build and test

Run from the repository root with Python 3.11 or newer. The bundled recordings are ready to use.

```sh
python -m pip install Pillow
python build.py
python -m pip install playwright
python -m playwright install chromium
python test_game.py
```

The build generates the art, validates grid coverage and walkable routes, then writes **Carbon-Copy.html**, **tower-plan.json** and **downloads/Carbon-Copy-Meridian.zip**. The browser test uses a local in-memory copy of the HTML, with outside requests blocked. It checks clearance, rejected codes and cards, notebook use, audio, resuming a save, both direct and completionist playthroughs, all four endings and click-to-walk. It also exercises both management encounters, a simulated older save, the independent music switch and a round trip through the long relay gallery.

Run `python gallery.py` for fresh gameplay captures and `python soundtrack.py` for the optional MP3 sampler. The latter requires FFmpeg.

| Source | Contents |
| --- | --- |
| [tower.py](tower.py), [world.py](world.py), [plans.py](plans.py) | Exterior, departments, room layouts and reachability checks |
| [art.py](art.py), [fittings.py](fittings.py), [motion.py](motion.py) | Pixel drawings, furniture, character poses and animations |
| [night.js](night.js), [machines.js](machines.js) | Investigation, travel, saves, puzzles and decisions |
| [game.template](game.template), [render.js](render.js), [lettering.js](lettering.js) | Offline shell, rendering, controls and bitmap type |
| [score.js](score.js), [record.py](record.py) | Web Audio score and optional recording regeneration using FFmpeg with Flite |
| [casebook.py](casebook.py) | Story, exhibits, puzzle answers and endings. Contains spoilers. |
