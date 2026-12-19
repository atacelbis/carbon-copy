# Carbon Copy

**[Download the playable ZIP](https://github.com/atacelbis/carbon-copy/raw/refs/heads/main/downloads/Carbon-Copy-Meridian.zip)** · [Single HTML file](https://github.com/atacelbis/carbon-copy/raw/refs/heads/main/Carbon-Copy.html) · [Radio sampler (MP3)](https://github.com/atacelbis/carbon-copy/raw/refs/heads/main/downloads/Meridian-Radio.mp3) · [Controls](PLAY.txt) · [Floor directory](tower.png)

*16 October 1958, 11.17 p.m.* Dr E. Vale comes up from the soundproof laboratory under River Street. The night shift has disappeared. The time office has already stamped Vale’s departure for six tomorrow morning.

![Meridian Plaza and the Carbon Copy title screen](gallery/start.png)

## Switch homebrew test build

**[Download the Switch ZIP](https://github.com/atacelbis/carbon-copy/raw/refs/heads/main/downloads/Carbon-Copy-Switch.zip)** · [Player guide](switch/PLAY.txt) · [Lift](gallery/switch-lift.png) · [Title screen](gallery/switch-title.png)

This independent [nx.js](https://github.com/TooTallNate/nx.js) build requires a Switch already able to run homebrew .nro applications. A standard retail Switch cannot launch it. The package contains the game, runtime, five radio arrangements and recordings. Physical console compatibility and performance still need testing.

![Switch layout shown in the controller test harness](gallery/switch-lobby.png)

Merge the ZIP's `switch` folder into the SD card root and open Carbon Copy from your homebrew menu with full application memory. Keep the two alternating notebook files in `/switch/carbon-copy/` when updating. These saves are independent of the browser version.

Press **A** twice and follow the green carpet to the door marked **01**. The left panel tracks floors and discoveries. The right panel shows controls for the current scene.

| Input | Action |
| --- | --- |
| Stick or D-pad | Walk, browse and select digits |
| A / B | Confirm or interact / back or pause |
| X | Toggle notebook |
| Y | Replay audio, return to title from pause or request a new game at the title |
| L / R | Tabs, lift banks, cards and film. L erases a digit on a keypad |
| ZR | Magnify the Switch view. Pan with either stick or the D-pad. B closes zoom |
| ZL / Minus | Toggle music / all sound |
| Plus | Pause or resume while exploring. Quit from the Switch title screen |

The desktop HTML version also accepts standard Gamepad API controllers with Nintendo button positions. Press a controller button to switch prompts. The Switch magnifier and quit action are specific to the .nro build.

## Floor 22 (new, in progress)

A separate game in [floor22/](floor22/): a text-first life sim set in a New York architecture firm in October 1958, on East 46th Street off Park Avenue, with an IBM 704 on its computing floor. Ten people have moods, hidden feelings, gossip and schemes, and there is a home life to balance against the office. Open `floor22/index.html` to play. The design and the office plan are in [floor22/DESIGN.md](floor22/DESIGN.md).

## Play on iPhone

Open the hosted **Carbon-Copy.html** page in Safari. Turn the phone sideways for larger text. To launch from an icon, use **Share → Add to Home Screen** and choose **Open as Web App** if offered. Start your investigation from that icon so you keep using the same save storage. Progress stays on the device.

Tap **Start**, then **Enter**. Tap the teal door marked **01 A**, then the gold marker above the desk. Hold the arrows to walk, tap **Use** to inspect nearby objects and **Book** to check your notes. The arrows also navigate menus and change lift floors. **Pause** opens the music controls.

For a private test on a trusted Wi-Fi network, extract the game ZIP into its own folder on a computer. Run `python -m http.server 3000` from that folder and open `http://<computer-LAN-IP>:3000/Carbon-Copy.html` on the phone. Only serve the game folder. Stop the server with Ctrl+C when finished. For ongoing use, serve the HTML file from an HTTPS site.

## Begin the night shift

Extract the ZIP and open **Carbon-Copy.html** in a current desktop browser. The game, bitmap type, music and recorded voices all run offline from this one file.

Press **E** to begin. Walk right past the red bench to **01 A** and press **E**. Inside, inspect the gold mark above the reception desk. The notebook keeps a copy of everything you read. The clock advances as you resolve leads, so you can take your time.

| Keys | Action |
| --- | --- |
| WASD or arrows | Walk on the two isometric axes. You can also click a door or a marked object to walk to it. |
| E or Enter | Inspect, file a document, operate a machine or confirm a choice. |
| M | Open or close the notebook. A and D change tabs. W and S browse. E reopens an entry. |
| Number keys | Enter a code. A or Backspace erases a digit. You can consult your notebook mid-code. |
| R | Switch between the lift panel and tower section, or replay a recording. |
| J | Switch the music off or on independently of calls and sound effects. |
| Q | Toggle all sound. The written record carries the clues if you play silently. |
| Esc | Back or pause. N from pause returns to the title. |

The game saves progress in your browser when local storage is available. Use the same file path and browser profile to continue. Private sessions, storage restrictions or clearing site data can remove the save. The pause screen reports a failed save. Starting a new game from the title asks for confirmation.

## Two doors on each landing

![Street lobby with steel lift doors, a terrazzo floor and the two exits](gallery/street.png)

Every lift opens onto a 3 × 12 hall with three cars on the back wall. Car 01 is the middle one. The express and service cars stay parked. **A** opens in the left end wall and takes you straight to the department. **B**, at the far right, leads through a side room or passage to the same department. Retrace your steps to return to the lift. The door letters refer to the signs in the hall. Use **E** to enter either door on the keyboard.

On 01, A opens into [Reception](gallery/reception.png). B takes you through the [704 machine room](gallery/studio.png), with its 727 tape units, processor frames and operator's console. On 25 B, inspect the selector console, channel cabinet and disk pack in [Channel Control](gallery/channel.png).

The double-height halls on 01, 10, 20, 31, [41](gallery/partners.png) and 50 have dark piers and an illuminated ceiling grid. The [processing floors](gallery/processing.png) use cooler steel finishes.

## Four ranks in fifty storeys

![The shift cage, personnel office, director’s study and chairman’s suite in play](gallery/offices.png)

Order 6 passed through four pairs of hands. The shift supervisor kept the roll. The personnel manager kept a ticket. Each copy tells you something the next person up the chain would prefer you didn't know.

| Floors | Authority | Department | Office |
| --- | --- | --- | --- |
| 01–10 | Line management | General Offices | [04 · Shift supervisor Edith Shaw](gallery/line.png) |
| 11–30 | Middle management | Personnel and Data Processing | [20 · Department manager Inez Calder](gallery/middle.png) |
| 31–40 | Senior management | Control | [40 · Division director Arthur Lyle](gallery/senior.png) |
| 41–50 | Executive | Executive | [49 · Board chairman Leonard Voss](gallery/executive.png) |

Use the marked machine to release the named side door on each officer's floor. From the game, press **M** then **A** to see the reporting chain. W and S move between people. E reopens the evidence you found in that office. Your choices with Calder and Lyle affect the testimony and what happens after the inquiry.

## Day Shift

![The typing pool on floor 12 at 10.18](gallery/day-pool.png)

Press **D** on the title screen to spend Thursday 16 October 1958 on floor 12, from the 08.15 time clock to the last coat off the rack. The day shift is a separate mode. It does not touch your investigation save.

Twenty-six people work the floor. Four managers have offices along the windows. Ten typists sit in the pool facing their supervisor, Miss Graves. Keypunch, the verifier and the 704 machine room take the back-left corner. Four programmers share the right-hand bay. Kenny runs the mail and Mrs Dunn brings the tea trolley at 10.30 and 15.15.

Work passes from person to person:

- **Dictation.** A manager calls a free typist into the office. She takes shorthand, types the memo with two carbons and leaves it in the out-tray. Kenny collects the tray on his rounds and delivers each memo.
- **Programs.** A programmer writes FORTRAN on a coding form and takes it to keypunch. The cards are punched on an 026 and checked on an 056 verifier, which sometimes catches a mispunch. The deck goes to the console operator, who waits for the tape librarian to mount the reel, runs the job on the 704 and bursts the printout. Kenny takes it back to the programmer. The first pass often has a bug.
- **The day's rhythm.** Staff clock in from 08.15, break for tea, eat lunch in two sittings, chat at the water cooler and clock out from 17.45.

![Keypunch, the verifier and the 704 behind glass partitions](gallery/day-machines.png)

Walk up to anyone and press **E** to see what they are doing. **R** cycles the clock through 1×, 4× and 12×. The bar at the bottom counts memos, deliveries, punched cards, clean runs and bugs. **Esc** pauses, and **N** from the pause screen returns to the title.

## The 704 machine room

![The IBM 704 installation behind door B on floor 01](gallery/machine-room.png)

Door **B** in the street lobby opens on Meridian's IBM 704. Press **E** at the operator's console to take the night run, from 23.00 to 06.00. The same console in Channel Control on 25 B works too.

![Running the night schedule from the 704 console](gallery/night-run.png)

The 704 runs one program at a time. Twelve decks arrive during the night, each with a run sheet listing its reels, which reels take a write ring and which sense switches go down. The procedure follows IBM's 1955 *704 Manual of Operation* (Form 24-6661-2):

1. Pick a run sheet. Its deck goes in the card reader hopper.
2. On each 727 named on the sheet, thread the reel (3 min). Fit the write ring with **R** only on output reels, before Load-Rewind. Then press Load-Rewind and Start until the unit shows **READY**.
3. Set the six sense switches.
4. Press **RESET**, then **LOAD CARDS**. The console stops at address 00002 with the program read in.
5. Press **START**. Watch the instruction counter. A stop shows an octal address; [OPERATOR.md](OPERATOR.md) lists what each one means.
6. At 77777 the job is done. Unload the reels and print the output tape on the 717.

A stopped or reset job goes back on the shelf and can be run again before 06.00. A master reel mounted with its ring is overwritten and lost for the night.

![The operator tutorial](gallery/operator-tutorial.png)

### Operate the 704 on its own

Press **O** on the title screen to sit at the console without the investigation. The first time, a 13-step tutorial walks you through one job; press **T** to run it again. The clock is stopped while it runs, and each step highlights the control to use. Press **C** for the stop code book. The full guide is in [OPERATOR.md](OPERATOR.md).

## Inside Car 01

At the lift doors, press **E** to step into a one-tile car. The [panel](gallery/car.png) has five banks of buttons. The star marks your next lead. A red dash marks a restricted floor. The coloured strips show who oversees each department.

Press **R** to inspect the [tower section](gallery/section.png). The passenger car and its counterweight travel in opposite directions. The express and service cars stay parked on the night shift.

![A ride from the lobby to Wages on floor 08](gallery/lift.gif)

In either view, **W / S** select a floor, **A / D** jump ten floors and **E** confirms. Press **Esc** to step back onto the landing or **E** during transit to skip the ride. The game saves on the landing so reloading during a journey returns you to the departure floor. Older saves retain their clearances and decisions. Players in the former mezzanines resume on 20 or 40.

![The Tape Vault in the playable build](gallery/vault.png)

Alongside the moving car, the 157 mapped spaces include 50 lift lobbies, 50 side wings, 50 workrooms, four private offices and three hidden spaces. Some floors have L-shaped approaches and open atria. The relay gallery runs for 24 tiles. The Appeals telephone booth takes just four.

Search for 57 records, including outside calls, witness statements and dictation. Follow the 24 main leads or explore the offices in any order your clearance permits. Some detours change the last decision.

[Meet Calder](gallery/chief.png) · [Ride the lift](gallery/ride.png) · [Relay gallery](gallery/bridge.png) · [Atrium](gallery/atrium.png) · [Field book](gallery/map.png) · [Punched card reader](gallery/deck.png) · [Arithmetic](gallery/mainframe.png) · [Certification](gallery/certification.png)

The notebook maps visited rooms and lists findings, inventory and tasks. On the map, click a visited floor repeatedly to switch between its known spaces. The four endings share a final checkpoint. Press E after an ending to return with your notebook and look for another outcome.

## Art and sound

Every floor uses 50 × 25 pixel diamonds. A wall bay is 25 × 75 before projection. Dr Vale stands 51 pixels tall. Concourse is an original proportional pixel sans with seven-pixel capitals and two extra rows for descenders. Tabular numerals keep the lift indicator steady. All lettering stays on the 480 × 352 pixel grid. The 280 ms fade between rooms and the moving shaft view respect the browser's reduced-motion preference.

![Walking, punching cards, drinking coffee, sliding doors, tape reels and the printer](motion.gif)

The PC edition pairs smoke-blue glass and warm ivory partitions with walnut desks, slate carpet and oxblood runners. Green marks the exit doors and small glass lamp shades. The [office sheet](office-kit.png) shows all four views of three desks and three chairs. Compare the tight rows in the [typing pool](gallery/typing.png) with the lamp-lit desks in [Wages](gallery/wages.png) and the opposing seats in [Risk Committee](gallery/committee.png).

![Banker lamps and workstations on floor 08](gallery/wages.png)

The fictional 1958 lab borrows from mid-century glass towers and the later IBM System/360. The tower has a separate dawn illustration. The five fictional wire recordings are synthetic excerpts made with FFmpeg's Flite filter and the CMU rms, slt and awb voices. Vale’s written notes include additional observations.

[Base tile catalogue](catalogue.png) · [Meridian furniture](furnishings.png) · [Sprite proportions](proportions.png) · [Day shift character studies](staff.png) · [Animation atlas](motion.png)

The four original room studies survive in the tower as the [Punch Office](view0.png), [Tape Vault](view1.png), [Personnel](view2.png) and [Arithmetic](view3.png). These early illustrations differ from the playable rooms.

## Meridian Radio

[Listen to the full sampler](https://github.com/atacelbis/carbon-copy/raw/refs/heads/main/downloads/Meridian-Radio.mp3)

[Meridian Plaza](https://github.com/atacelbis/carbon-copy/raw/refs/heads/main/downloads/Meridian-Plaza.mp3) is the title theme. It begins on the first keypress and plays under the opening text, with a walking bass, a flute over reed lead and a glass chime every four bars. [No One at the Desk](https://github.com/atacelbis/carbon-copy/raw/refs/heads/main/downloads/No-One-at-the-Desk.mp3) takes over in the street lobby. The lift chime returns an octave lower over a sustained D. A second, slightly flat note answers it.

Elsewhere the game synthesises six original lounge arrangements from 8-bit wavetables, a brushed rhythm and a walking bass figure. Each station resumes its own tune. Music recedes while you read and during recordings. Use **J** for music or **Q** for all audio.

| Track | Heard in |
| --- | --- |
| Meridian Plaza | Title screen and opening text |
| No One at the Desk | Floor 01 |
| Sixteen Past Five | Floors 02 to 10 |
| Please Remain Seated | Lift directory and moving car |
| An Extra Copy | Personnel and Data Processing |
| For Internal Use | All four private offices |
| The Last Despatch | Control and Executive |

## Build and test

Run from the repository root with Python 3.11 or newer. The bundled recordings are ready to use.

```sh
python -m pip install Pillow
python build.py
python -m pip install playwright
python -m playwright install chromium
python test_walk.py
python test_game.py
python test_touch.py
```

The web build generates the art, validates grid coverage and walkable routes, then writes **Carbon-Copy.html**, **tower-plan.json** and **downloads/Carbon-Copy-Meridian.zip**. The layout checks cover every walkable tile. They check the direction of each operator chair, the approach to each cabinet and the open space in front of each waiting bench. Each lobby has a clear path from the lift to both exits. The gallery runners follow the walkable route around corners and atria.

The walking test checks rapid taps, turning, pausing and using doors with both motion settings. Movement accepts one buffered direction per step. The browser test uses a local in-memory copy of the HTML, with outside requests blocked. It checks clearance, rejected codes and cards, notebook use, audio, resuming a save, both direct and completionist playthroughs, all four endings and click-to-walk. It also exercises the four officers’ clearances, the hierarchy tab, three earlier save formats, the independent music switch and a round trip through the long relay gallery.

Run `python gallery.py` for fresh gameplay captures and `python soundtrack.py` for the opening track and the MP3 sampler. The latter requires FFmpeg.

### Rebuild the Switch version

Use the Python dependencies above and Node.js 24. Run these commands from the repository root.

```sh
npm --prefix switch ci --ignore-scripts
npm --prefix switch run build
python test_switch.py
```

The build checks the NRO metadata and compares every embedded game file to its input. The test runs the same entry point in Chromium with simulated controllers and storage. It plays through the tower, exercises controller disconnects and zoom, and reloads after a simulated interrupted save. Run `python test_switch.py --gallery` to refresh the layout captures. These checks do not execute the ARM binary.

| Source | Contents |
| --- | --- |
| [tower.py](tower.py), [world.py](world.py), [plans.py](plans.py), [wings.py](wings.py) | Exterior, departments, room layouts and reachability checks |
| [art.py](art.py), [fittings.py](fittings.py), [motion.py](motion.py), [meridian.py](meridian.py) | Pixel drawings, furniture, character poses and animations |
| [night.js](night.js), [machines.js](machines.js) | Investigation, travel, saves, puzzles and decisions |
| [gamepad.js](gamepad.js), [browser.js](browser.js), [switch/](switch/) | Shared controller input, browser controls and Switch platform support |
| [game.template](game.template), [render.js](render.js), [lettering.js](lettering.js) | Offline shell, rendering, controls and bitmap type |
| [score.js](score.js), [record.py](record.py) | Web Audio score and optional recording regeneration using FFmpeg with Flite |
| [casebook.py](casebook.py) | Story, exhibits, puzzle answers and endings. Contains spoilers. |
