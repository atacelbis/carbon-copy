# Operating the IBM 704

A guide to the night run in *Carbon Copy*. Open it from the title screen with **O · Operate the 704**, or press **E** at the operator's console in the machine room behind door **01 B** (also 25 B). The first time you use **Operate the 704**, a 13-step tutorial walks you through one complete job. Press **T** to repeat it. The clock stands still during the tutorial, the cursor moves to each control in turn, and only the highlighted control responds. Press **C** at any time for the stop code book; it highlights the code the console is showing.

The procedures follow IBM's *704 Electronic Data-Processing Machine, Manual of Operation* (Form 24-6661-2, 1955). Page numbers refer to that manual.

## The equipment

| Unit | What it is | In the game |
| --- | --- | --- |
| **704** | The central processing unit and its operator's console (p. 13–15). It runs one program at a time. | The **CONSOLE** panel on the right |
| **711 card reader** | Reads the program deck. Pressing **Load Cards** makes the 704 read a self-loading program from the reader (p. 15). | The **hopper**. A run sheet goes in by pressing **E** on it |
| **727 tape units** | Half-inch magnetic tape on 10½-inch reels, 200 bits per inch, 75 inches per second (p. 30). | The six **727 TAPE UNITS** |
| **717 printer** | A tape-controlled printer that runs off-line from the 704 at 150 lines a minute (p. 70). | The **717 PRINTER** box |

## Reading a run sheet

Every deck arrives with a sheet. Select it in the **RUN SHEETS** column to see it on the clipboard at the bottom left.

- **Reels.** Each reel the program uses, with **RING IN** or **NO RING**.
  - **RING IN** means the program writes to the reel. It needs its write ring.
  - **NO RING** means the reel is a master file that must only be read. Leave the ring out so the tape is protected.
- **SW DOWN.** The sense switches that must be down (on) for this run. All the others must be up.
- **DUE.** When the printed output must be sent upstairs. It turns red when the job can no longer make it.

## The panel lights

**On each tape unit** (after figure 20, p. 36):

| Light | Meaning |
| --- | --- |
| **S** · Select | The 704 is reading or writing this unit. |
| **R** · Ready | The tape is loaded, at the load point and under the 704's control. |
| **F** · File Protect | No write ring is fitted. The 704 cannot write to this reel (p. 36–37). |

**On the console:**

- The **instruction counter** is a row of 15 lights showing an octal address. It flickers while running and freezes when the machine stops.
- **AUTOMATIC** means a program is running. **MANUAL** means nothing is running.
- **STOP** and an octal address mean a program stop. Look up the address below.

## Running one job, step by step

1. **Load the hopper.** Press **E** on the run sheet. The deck goes into the 711. Press **E** on it again to take it back out.
2. **Thread each reel.** Press **E** on an empty tape unit. The next reel the sheet needs goes on the hub. It always goes on without its ring, so **F** lights.
3. **Fit the ring if the sheet says RING IN.** Press **R** while the reel is still on the hub. **F** goes out. Once the tape is loaded you cannot change the ring without unloading the reel. That is how the real ring works: it sits in a groove on the back of the reel (p. 36).
4. **Load-Rewind.** Press **E** on the unit. The tape drops into the vacuum columns and searches for the load point, the reflective spot near the start of the tape (p. 30, 36).
5. **Start.** Press **E** again. **R** lights and the unit is ready.
6. **Set the sense switches.** Press **E** on each of the six switches until they match **SW DOWN**.
7. **Reset.** Press **RESET** on the console to clear the registers (p. 15).
8. **Load Cards.** Press **LOAD**. The 704 reads the deck and stops at **00002**, so you can check the switches.
9. **Start.** Press **START**. The program runs. The **S** lights come on and the reels turn.
10. **Wait.** Use **WAIT 5 MIN** or **WAIT 15 MIN** until the **END OF JOB** stop at **77777**.
11. **Print.** Press **E** on the 717 to mount the output tape and print it. The job counts as delivered when printing finishes.
12. **Clear the machine.** Press **RESET** before the next deck. Unload reels you no longer need by pressing **E** on their unit. Unloading rewinds the reel and takes 2 minutes.

## Stops and what to do

| Stop | Cause | What to do |
| --- | --- | --- |
| **00002** | Normal stop after Load Cards. | Check the switches and press **START**. |
| **77777** | End of job. | Print the output tape on the 717. Press **RESET**. |
| **00411 – 00466** | Wrong sense switch. The run book lists the switch for each address: 00411 is switch 1, 00422 is switch 2, and so on in steps of 11 octal, up to 00466 for switch 6. | The job has failed. Press **RESET**, fix the switches and run the deck again later. |
| **01205** | File protect. A reel that must be written has no ring. | The job has failed. **RESET**, unload the reel, fit the ring and run the deck again. |
| **01012** | Tape check. The unit drops out of ready. | Press **E** on that unit twice (Load-Rewind, Start), then **START** on the console. The job continues. |
| **03301** | A master reel had its ring in and the program wrote over it. | The job fails and the master is lost for the rest of the night. Any later job that needs that reel stops with a tape check. |

Pressing **RESET** while a program is running abandons the job.

## Time

The clock only moves when you do something. Each action takes operator minutes:

| Action | Minutes |
| --- | --- |
| Put a deck in the hopper | 1 |
| Thread a reel | 3 |
| Fit or remove a ring | 1 |
| Load-Rewind | 1 |
| Start a unit, set a switch, Reset, Start | 0 |
| Load Cards | 1 |
| Unload a reel | 2 |
| Mount a tape on the 717 or clear a jam | 3 |

Twelve decks arrive between 23.00 and 04.40, and the shift ends at 06.00. Expect one tape check per night and a 717 jam about every 17 minutes of printing.

## Getting a good night

- **Work in deadline order, not arrival order.** NIGHT ROSTER arrives after PAYROLL but is due 50 minutes earlier.
- **Keep shared reels mounted.** TM-58, PAY-1, PAY-2, RS-3, DSP-6, PEN-1, LED-4, TR-9 and MED-2 each appear in more than one job. Check the ring setting, though. A reel may be read-only for one job and written by the next.
- **Thread the next job's reels while the 704 runs.** There are six units.
- **Keep the 717 busy.** Printing runs at the same time as the 704.

If you follow every sheet in arrival order without mistakes, you can send up 8 of 12 on time. Doing better than that takes planning.

## Controls

| Keyboard | Controller | Action |
| --- | --- | --- |
| A / D | L / R | Change panel |
| W / S | Stick, D-pad | Select within a panel |
| E | A | Operate the selected control |
| R | Y | Fit or remove the write ring |
| T | | Restart the tutorial (Operate the 704 only) |
| C | | Open or close the stop code book |
| Esc | B | Leave |

You can also click or tap any control. Tap **RING** on a unit to fit the ring.
