# Floor 22

A day-to-day life sim set in a New York architecture firm in October 1958. It is text-first: you explore room by room and talk to people. The game is in the people. Each one has moods, hidden feelings about you and about each other, and schemes you are not told about. Later, the same engine will drive an isometric view built with Carbon Copy's tile pipeline.

Play it by opening `index.html`. Every choice is numbered at the bottom of the page: press the number or click it. Talking takes two steps. First pick a subject, then pick how to say it, where each answer is tagged with its tone. **H** shows how to play, **N** opens your notebook, and **`** (backtick) shows the hidden state the game normally keeps from you.

## The setting

You are Nick Hale, a project architect newly given an office of your own at **Pruitt, Hensley & Dane, Architects**. The firm rents floors 20 to 22 of the Lassiter Building, 112 East 46th Street, just off Park Avenue and a block from Grand Central. The address fits the time: in 1958 the Park Avenue corridor is filling with new glass towers (Lever House in 1952, the Seagram Building finished this year), and the firms that design them want to be near their clients. You live in 6C at the Ardmore on West 86th Street, and the IRT and the shuttle run between the two. Every Friday at three there is a client presentation on 22.

Floor 20 is the computing floor. The firm leases an IBM 704, which was the machine big engineering and architecture offices were starting to use for structural calculations, and sells its spare hours to engineers to help pay for it. You can hand in your structural sums once a week, and the printout comes back next morning and strengthens your drawings.

### Office plan

```
LASSITER BUILDING, 112 EAST 46TH ST

 22  PARTNERS' FLOOR
     ┌──────────────┬──────────────┬───────────────┐
     │ Mr Pruitt's  │ Conference   │ Mr Hensley's  │
     │ corner office│ room         │ office        │
     │ (Pruitt)     │ (Fri client) │ (Roy)         │
     └──────┬───────┴──────┬───────┴───────┬───────┘
            └──────── Reception 22 ────────┘
                (Teddy's desk) ── Car 3 (Lou)
                                     │
 21  THE WORKING FLOOR               │
     ┌────────────┐   ┌──────────────┴─┐   ┌──────────┐
     │ Typing pool├───┤  Reception 21  ├───┤ Pantry   │
     │ (Mrs Ashby)│   │  switchboard   │   │ water    │
     └────────────┘   └───────┬────────┘   │ cooler   │
                              │            └──────────┘
              ┌───────────────┴──┐
              │  Drafting room   │───── Model shop
              │  (Frank, Ruth)   │      (Arthur)
              └───────┬──────────┘
                      │
              Your outer office (Dee) ── Your office

 20  THE COMPUTING FLOOR
     Car 3 ── Keypunch room (IBM 026s) ── the 704 room
              (Ruth takes cards down        (console, tape units,
               late afternoon)               card reader, printer)

  G  Lobby ── East 46th St, off Park ── Kerrigan's Bar & Grill
                     │
                    IRT + shuttle to Grand Central (30 min) / taxi (20 min)
                     │
  THE ARDMORE, W 86th ST
     Lobby ── automatic lift ── 6th-floor hall ── 6C (you)
                                     └── 6D (Mrs Greene)
```

People follow weekday schedules. Lunch empties the floor: the partners go out, Frank and Arthur go to Kerrigan's, and the women eat in the pantry. Roy and Teddy take clients for drinks on set evenings. Lou runs Car 3 from 7.30 until 7 at night.

## The cast

| | Who | What they're like | Hidden ranking (what matters most to them) |
|---|---|---|---|
| Walter Pruitt | Senior partner, 61 | Clipped, formal, Yale. Hides every bad day. | Respect, then trust |
| Roy Hensley | Partner, clients and contracts, 44 | A salesman at all hours. Wants the corner office. | Liking and gratitude; holds grudges hard |
| Dee Marchetti | Your secretary, 29 | Bensonhurst, sardonic, the office's news service. Mourning the Dodgers. | Liking, then gratitude |
| Margaret Ashby | Office manager, 52 | Precise, proper, secretly reads romances. | Respect, then trust; disgust weighs heavily |
| Frank Kowalski | Senior designer, 38 | Funny and bitter. Bets on horses. Your rival. Changes his mind often. | Respect; resentment weighs heavily |
| Ruth Feldman | Junior draughtswoman, 26 | Earnest, brilliant, three credits from a degree. Rarely credited. | Respect, then trust |
| Arthur Bell | Chief renderer and model maker, 41 | Quiet, exact, easily hurt, slow to forgive. Jazz. | Liking and trust; disgust weighs heavily |
| Teddy Vance | Junior associate, client liaison, 25 | Princeton, eager, blurts. Roy's protégé. | Liking, then gratitude |
| Lou Ortega | Lift operator, 50 | From Ponce. Twenty-two years on Car 3. Hears everything. | Liking and trust |
| Harriet Greene | Your neighbour, 67 | Retired teacher, widowed, feeds you, notices when you come home. | Liking |

Each person has, in `npcs.js`:
- **Greetings for nine moods** (elated, happy, content, bored, tired, exhausted, irritable, angry, sad), two each.
- **Asides** for when they're warm, cold or hostile toward you.
- **Six grades of reaction** (delighted, pleased, neutral, cool, offended, furious), two each.
- **Lines on sport and on work**, and a way of opening gossip.
- **A favour** they can do for you.
- **A line for confronting you** when they hear you talked about them.
- **Two personal storylines**, unlocked by trust or liking, with three answers each. Several leave flags that come back later.

## The engine

### Mood
Each person carries energy, valence, anger and boredom. These produce one of nine moods. Sleep resets them partly. Events, conversations and the news push them around. A proud or guarded person (Pruitt, Roy, Mrs Ashby, Lou) often shows you a calm face when they're not calm. The more they trust you, the more you see.

### Talking
Every answer you give has a **tone**: warm, joke, formal, flatter, blunt or sympathy. Whether it lands depends on several things:
- the person's own taste for that tone (Pruitt hates flattery, Roy loves it);
- their mood (never joke with someone angry; sympathy works on someone sad);
- how they already feel about you;
- how long you've kept them talking;
- your own energy;
- a little chance, more for fickle people.

When your stress is high, a gentle answer sometimes comes out blunt.

### Hidden feelings and their ranking
Each person holds seven feelings about you: liking, respect, trust, gratitude, resentment, disgust and fear. They hold the same seven about every colleague. Each person **ranks** them differently: Pruitt runs on respect, Dee on liking, Frank on resentment. Their weighted sum is their attitude toward you. Their strongest feeling decides behaviour:
- **gratitude** leads them to praise you upstairs;
- **resentment** leads them to run you down;
- **disgust** makes them leave the room when you walk in.

You never see the numbers. The notebook gives impressions, and those are blurred by how little the person trusts you.

### Witnesses, rivals and favouritism
What you say in front of others counts with them too. Praise someone in front of their rival, and the rival resents you. Snap at someone's friend, and the friend remembers. Flattery in front of an audience disgusts the audience.

### Gossip
What you do becomes a **memory**. The person it was done to keeps it, and so does everyone who saw it. Every hour, people who share a room may pass memories on. The hearer is affected in proportion to how much they trust the teller. Fickle tellers exaggerate, and now and then garble a story into its opposite. A remark you made to Dee on Monday can reach Arthur by Wednesday in a worse form. If it reaches the person you talked about, they come and have it out with you.

### Changing minds
Overnight, fickle people (Frank most of all) drift in how they feel. Sometimes they reread a recent memory differently: the joke wasn't funny, or the snub wasn't meant. You are not told.

### Schemes
People start plans without telling you:

| Scheme | Who | What happens |
|---|---|---|
| Steal credit | Frank or Roy, if they resent you | At Friday's presentation they claim your work. You can warn Pruitt beforehand, confront them, correct them in the room, or let it go. |
| Run you down | Anyone who resents or is disgusted by you | Pruitt's respect for you sinks day by day. |
| Praise you upstairs | Anyone grateful or fond | Pruitt's respect rises. |
| Resign | Ruth, Arthur, Dee or Teddy, after days of gloom with no reason to stay | They leave at the end of the week. If they trust you, they may tell you first, and you can change their mind. |
| Alliance | Roy or Frank, if they like you | They come to you with an offer. Taking Roy's is taking sides against Pruitt. |
| Surprise | Dee, Mrs Greene or Teddy, if they're very fond of you | Something kind is waiting for you somewhere. |

Lou, Dee and Mrs Ashby learn about schemes before anyone else. You find out by asking them what they've heard, by asking Lou to keep an ear out, or by earning Lou's trust until he tells you on the ride up.

### Things that happen without you
Every morning the paper brings results, and fans' moods follow them:
- Yale and Princeton on Saturday;
- the Giants on Sunday;
- the Rangers;
- Frank's horses at Aqueduct.

There are also weather, the stock market, IRT delays, office notices (no heating until November, the coffee maker broken, clients on 22, a fire drill) and payday.

Some events are **private** and never announced: someone had bad news from home, didn't sleep, or found ten dollars in a coat. You only see the mood. Ask how they *really* are and, if they trust you, they'll tell you why. Colleagues also feud among themselves, and may ask you to take a side.

### Work and home
- **Work.** Your drawings and Arthur's model decide Friday's presentation. You can work on the drawings yourself at your desk, hand your structural calculations to the 704 on floor 20, or ask favours of Ruth, Frank, Arthur, Teddy, Roy or Mrs Ashby. Each week is a different job: an airline terminal, a bank branch, a high school, a typewriter tower, public housing. Who you thank at the presentation matters a great deal: the person you promised, the person you didn't, and the person whose work you took.
- **Home life.** This falls when you get home late, drink at Kerrigan's or go in on Saturday. It rises with an early night, dinner with Mrs Greene, or a weekend with the neighbours. Low home life raises your stress, and high stress makes you snap.

## The map view

You don't steer. The strip across the top of the screen is an isometric view of wherever Nick is, with the text and the choices below it. Choose a place and Nick walks there along a real path, through doors and round desks. Choose a lift and he walks to the lift; the other floor comes up with him stepping out of it. Choose a person and he walks over and stands beside them. Everyone else walks their own timetable in the same view, so you see the typing pool fill at nine, the pantry at lunch, and Frank leave for Kerrigan's.

Floors 20, 21 and 22 and the Ardmore's sixth floor have maps (`maps.js`). The street, the lobbies and Kerrigan's show a stage card for now. The art is placeholder, drawn in code (`iso.js`), and the light changes with the time of day. Any key skips a walk.

## The dialogue screen

When you talk to someone, the right half becomes a conversation:
- **Their portrait,** which shows the mood they let you see: brows down when angry, heavy eyes when tired.
- **Their name, role and how they look.**
- **This conversation only,** in speech bubbles.
- **How your last answer landed:** lights up, looks pleased, takes it in, cools a little, stiffens, goes white. Guarded people like Pruitt and Roy often give nothing away unless they trust you.

Step 1 shows subjects as cards. Gold cards are personal subjects that only open up with liking or trust, red cards are showdowns, and small notes warn you where a subject carries a risk. Step 2 shows answers as cards, each tagged with its tone and a short description of it.

## Art direction for the isometric version

The Carbon Copy art is a research lab at night: steel, slate, cold blue light, consoles. Floor 22 keeps the same grid, modular wall and floor tiles, the two-phase wall pattern and the walking figures, but moves toward ordinary 1958 life:

- **Palette.** Warm before cool: teak, walnut, mustard, olive, terracotta, cream plaster and tobacco brown. Use teal and turquoise as accents, not as the base. Avoid slate grey and console blue except in Lou's lift and the street at night.
- **Light.** Daylight through windows during the day, and pools of warm lamplight in the evening. A different light at each time of day is the main way to show time passing.
- **Materials.** Wood grain, patterned carpet, linoleum with a fleck, terrazzo in the lobby, venetian blinds and potted plants. Signs of use: ashtrays, coffee rings, coats on hooks, papers on desks.
- **Furniture.** Lounge chairs with splayed legs, Saarinen-style pedestal tables, drawing boards and parallel rules in the drafting room, a model table under a lamp, an executive walnut desk on 22, a bar cart, a water cooler and Remingtons.
- **People.** More variety in silhouette: hats, cardigans, pencil skirts, shirtsleeves rolled up, a doorman's coat, Mrs Greene's housecoat. Each person has a colour of their own, so you can pick them out across a room.
- **Grid.** Floor tiles cover 2x2 cells, every piece of furniture fits in one 1x1 cell, and a wall panel is one cell wide and three cell-heights high. The cell size is being chosen between 40x20 (walls 60 px, people 28 px) and 32x16 (walls 48 px, people 22 px, the current game map's size). `art/concept.py` draws both from the same code with `set_scale`, with little texture so it reads at that size; people are drawn for their size rather than shrunk.
- **Shading.** Light from the top left: tops lightest, left faces mid, right faces dark. Every object has a 1 px outline and a soft, dithered contact shadow, and the floor darkens where it meets the walls.
- **Light.** By day, sunlight falls through the windows in soft patches and the windows bloom. In the evening the room drops to a cool dark, and each lamp throws a warm falloff with a glow around the shade, banded and ordered-dithered so it stays pixel art. Lit windows show across the street.

The concept sheet is `art/concept.png` (drawn by `art/concept.py`): Nick's office by day and in the evening, the furniture and the cast, at both cell sizes.

- **The apartment.** The first version is a one-bedroom walk-up kitchen and living room. More types of apartment can come later.

## Files

| File | What's in it |
|---|---|
| `npcs.js` | The ten people: voices, mood lines, reactions, favours, storylines, approach scenes, scheme hints. |
| `world.js` | Places, schedules, teams, accounts, how moods take tones, and daily events. |
| `engine.js` | Everything that happens. Runs in Node and in the browser. |
| `maps.js` | Floor plans for the map view, and what each person looks like. |
| `iso.js` | The isometric map, walking, and the portraits. |
| `ui.js`, `index.html` | The page: map, text, conversation screen, choices. |
| `test.js` | Plays 30 runs of 26 days with a random player and checks nothing breaks. `NICE=1 node test.js` plays a considerate player instead. |

## Next steps

1. Play it and tune: how fast feelings move, how often schemes start, how hard the presentation is.
2. Write more: a third storyline for each person, more events, more variety in small talk.
3. Add more apartment types, and a promotion path from project architect to associate.
4. Do the civilian art pass described above.
