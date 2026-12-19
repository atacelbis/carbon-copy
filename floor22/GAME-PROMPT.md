# Prompt for ChatGPT: build Floor 22

Paste everything inside the block. It is written so ChatGPT builds the game in stages; at the end of each reply, say "next stage".

```
You are building a small browser game called FLOOR 22. Write plain HTML, CSS and JavaScript with no libraries and no build step. The game must run by opening index.html. Keep the game logic in a pure engine file (no DOM access) so it can also run in Node for tests. Use a seeded random number generator so a run can be replayed.

Build it in stages. In each reply, deliver one stage as complete files, then stop and wait for me to say "next stage". Stages are listed at the end.

=== THE GAME ===
A day-to-day life sim set in a New York architecture firm in October 1958. It is text-first: you move room by room and talk to people. The game is in the people. Each person has moods, hidden feelings about you and about each other, and plans you are not told about. Success is keeping your work good, your colleagues on side and your home life intact, week after week.

You are Nick Hale, a project architect newly given an office of your own at Pruitt, Hensley & Dane, Architects, on floors 20 to 22 of the Lassiter Building, 112 East 46th Street, off Park Avenue, a block from Grand Central. You live in apartment 6C at the Ardmore on West 86th Street. You commute by the IRT and the shuttle (30 minutes) or taxi (20 minutes, costs money). The game starts on Monday 20 October 1958.

=== PLACES ===
Floor 22 (partners): Reception 22 (Teddy's desk), Mr Pruitt's corner office, Mr Hensley's office, the conference room (Friday client presentation).
Floor 21 (working floor): Reception 21 with the switchboard, the typing pool (Mrs Ashby), the pantry with the water cooler, the drafting room (Frank, Ruth), the model shop (Arthur), your outer office (Dee), your office (your desk).
Floor 20 (computing): the keypunch room and the IBM 704 room. Once a week you can hand in structural calculations; the printout arrives next morning and improves your drawings.
Ground: the building lobby, East 46th Street, Kerrigan's Bar & Grill.
Home: the Ardmore lobby, an automatic lift, the 6th-floor hall, 6C (you) and 6D (Mrs Greene).
The office lift is Car 3, run by Lou from 7.30 am to 7 pm. Choosing a floor takes you there directly; the way back is always listed last.
Every person follows a weekday schedule (arrive, lunch, meetings, leave). At lunch the partners go out, Frank and Arthur go to Kerrigan's, and the women eat in the pantry.

=== THE CAST (ten people) ===
Each has a distinct voice. Write their lines in period-appropriate, natural American English, without parody.
1. Walter Pruitt, 61, senior partner. Clipped, formal, Yale. Hides every bad day. Values respect, then trust. Hates flattery.
2. Roy Hensley, 44, partner for clients and contracts. A salesman at all hours, wants the corner office. Values liking and gratitude, holds grudges hard. Loves flattery.
3. Dee Marchetti, 29, your secretary. Bensonhurst, sardonic, the office news service, mourning the Dodgers. Values liking, then gratitude.
4. Margaret Ashby, 52, office manager. Precise, proper, secretly reads romances. Values respect, then trust; disgust weighs heavily.
5. Frank Kowalski, 38, senior designer. Funny and bitter, bets on horses, your rival, changes his mind often. Respect matters; resentment weighs heavily.
6. Ruth Feldman, 26, junior draughtswoman. Earnest, brilliant, three credits from a degree, rarely credited. Values respect, then trust.
7. Arthur Bell, 41, chief renderer and model maker. Quiet, exact, easily hurt, slow to forgive, loves jazz. Values liking and trust; disgust weighs heavily.
8. Teddy Vance, 25, junior associate and client liaison. Princeton, eager, blurts. Roy's protégé. Values liking, then gratitude.
9. Lou Ortega, 50, lift operator. From Ponce, twenty-two years on Car 3, hears everything. Values liking and trust.
10. Harriet Greene, 67, your neighbour in 6D. Retired teacher, widowed, feeds you, notices when you come home late. Values liking.

For each person, write: two greetings for each of nine moods; asides for warm, cold and hostile attitudes; two reactions for each of six outcomes; real answers to small talk, sport and work questions (good, ok and bad versions); a favour they can do for you; a line for confronting you; and two personal storylines, each unlocked by trust or liking, with three answer choices that leave consequences for later.

=== THE ENGINE ===
Mood: each person has energy, valence, anger and boredom. These map to one of nine moods: elated, happy, content, bored, tired, exhausted, irritable, angry, sad. Sleep partly resets them. Guarded people (Pruitt, Roy, Mrs Ashby, Lou) often show a calm face when they are not calm; the more they trust you, the more of the real mood you see.

Talking: first pick a subject (small talk, work, sport, gossip, ask how they really are, a favour, a personal storyline when unlocked), then pick an answer. Every answer has a tone: warm, joke, formal, flatter, blunt or sympathy. The result depends on the person's taste for that tone, their current mood (never joke with someone angry; sympathy works on the sad), their attitude toward you, how long the conversation has run, your own energy, and a little chance. Outcomes: delighted, pleased, neutral, cool, offended, furious. When your stress is high, a gentle answer sometimes comes out blunt.

Hidden feelings: each person holds seven feelings toward you: liking, respect, trust, gratitude, resentment, disgust, fear. They hold the same seven toward each colleague. Each person weighs them differently, and the weighted sum is their attitude. Their strongest feeling drives behaviour: gratitude makes them praise you upstairs, resentment makes them run you down, disgust makes them leave a room when you enter. The player never sees numbers; a notebook shows blurred impressions, less blurred for people who trust you.

Witnesses: what you say in front of others counts with them. Praising someone in front of their rival makes the rival resent you. Snapping at someone's friend is remembered by the friend. Flattery in front of an audience disgusts the audience.

Memories and gossip: actions become memories (kind, rude, praised, flattered, badmouthed, took credit, gave credit, took sides, helped, lied, betrayed, late, drunk, blamed). The target and every witness keep them. Each hour, people sharing a room may pass memories on; the hearer is affected in proportion to how much they trust the teller. Fickle tellers exaggerate and sometimes garble a story into its opposite. If someone hears you talked about them, they come to confront you.

Changing minds: overnight, fickle people drift in how they feel and sometimes reinterpret a recent memory. The player is not told.

Schemes (started in secret, at most one new one every few days, none on the first day):
- Steal credit (Frank or Roy, if they resent you): at Friday's presentation they claim your work. You can warn Pruitt, confront them, correct them in the room, or let it go.
- Run you down (anyone resentful or disgusted): Pruitt's respect for you sinks daily.
- Praise you upstairs (anyone grateful or fond): Pruitt's respect rises.
- Resign (Ruth, Arthur, Dee or Teddy after days of gloom): they leave at the end of the week; if they trust you, they tell you first and you can talk them round.
- Alliance (Roy or Frank, if they like you): they come to you with an offer. Taking Roy's is taking sides against Pruitt.
- Surprise (Dee, Mrs Greene or Teddy, if very fond of you): something kind is waiting for you.
Lou, Dee and Mrs Ashby learn of schemes first. The player finds out by asking what they've heard, asking Lou to keep an ear out, or earning Lou's trust.

World events: every morning the paper brings sports results (Yale and Princeton on Saturday, the Giants on Sunday, the Rangers, Frank's horses at Aqueduct) and fans' moods follow. Also weather, the stock market, subway delays, office notices (no heating until November, the coffee maker broken, clients on 22, a fire drill) and payday. Some events are private and never announced (bad news from home, a sleepless night, ten dollars found in a coat): you only see the mood, unless you ask how they really are and they trust you. Colleagues also feud and may ask you to take a side.

Work and home: each week is a different building for a different client (an airline terminal, a bank branch, a high school, a typewriter tower, public housing). The Friday 3 pm presentation is scored from your drawings, Arthur's model, chance and Pruitt's attitude toward you. Who you thank matters: the person you promised, the person you didn't, the person whose work you took. You can work at your desk, send calculations to the 704, or ask favours of colleagues. Your own stats: energy, stress, home life and money (pay $95 on Friday, rent $22 on Friday). Home life falls when you get home late, drink at Kerrigan's or work Saturday, and rises with an early night, dinner with Mrs Greene or a weekend with the neighbours. Low home life raises stress.

End of day: a ledger screen between days, like a pause. It shows what you did, who you talked to and how it went in plain words, money in and out, and how your energy, stress and home life changed and why. On Friday it shows the week, then weekend choices (rest, go in to the office, see the neighbours).

=== THE SCREEN ===
- Top: an isometric map strip of wherever Nick is. The player never steers: choosing a place makes Nick walk there along a real path through doors; choosing a person makes him walk over. Everyone else walks their own schedule in the same view. Any key skips a walk. Label the player's own office and apartment clearly.
- Below, two columns. Left: where you are (firm, building, floor, room), the room description, the newest lines of text, and a collapsible "Earlier" log for older lines. Right: choices grouped under People, Go and Do, numbered 1 to 9 and 0 for keyboard.
- Conversation screen: the person's portrait (expression follows the mood they let you see), name and role, the conversation so far in speech bubbles, and a verdict on your last answer in plain words with a few pips (for example "Pleased", "Cools a little"). Step 1 shows subject cards (gold for personal storylines, red for showdowns, small notes warning of risk). Step 2 shows answer cards, each tagged with its tone. Always offer Back.
- Keys: H help, N notebook, backtick shows the hidden state for debugging.

=== ART ===
Isometric pixel art in a strict style: 2:1 projection with every diagonal stepping 2 pixels across for 1 down; one 50x25 pixel floor diamond per tile; walls 75 pixels high; people about 51 pixels tall and slim; each piece of furniture fits in one tile; flat colour with three tones per surface (light top, mid left face, dark right face, light from the top left); a 1-pixel outline on furniture and people in a darker shade of their own colour, never black; floors and walls unoutlined with only sparse regular patterns (board seams, dots on a grid), no random noise. Draw it in code on a canvas, scaled up with nearest-neighbour so pixels stay square.
Palette: warm civilian mid-century, not scientific. Woods #513736 #77483c #976251 #bf8866 #d6ae81 #c99a62; plaster #e9ddc2 #d3c3a0 #b7a47f; olive #7d7a3a #5d5b2d #9c9752; terracotta #b8573a #8a3f2a #d4774f; mustard and brass #d4a23c #a87c26 #dca35a #f2c87a; teal accents #3f8a84 #7bbcae; sky #cfe3e0 #9fc2c8; navy and darks #1d2635 #2f3a4f #344053; skin #efc599 #bf8866 #976251 #77483c. Background around the rooms is dark navy #1d2635. The light changes with the time of day, with warm lamplight in the evening.

=== QUALITY BAR ===
- Choices must never be confusing: always say where you are, keep the way back last, and never make the player guess which step of a conversation they are on.
- Every question a person is asked gets a real answer, not "Sure."
- Write a Node test that plays 30 runs of 26 game days with a random player and asserts nothing breaks (no exceptions, no person stuck, schemes start and finish).

=== STAGES ===
1. Engine core: data model, clock and schedules, places and lifts, moods, the seeded RNG, and a text-only page where you can move around and see who is where.
2. The cast data: all ten people with every line described above.
3. Talking: subjects, tones, outcomes, witnesses, memories and gossip, and the conversation screen.
4. Feelings, mind changes, schemes, approaches and world events, plus the notebook and the debug view.
5. Work and home: the weekly presentation, the 704, favours and credit, money, home life, the end-of-day ledger and weekends.
6. The isometric map strip with walking, pathfinding and portraits, in the art style above.
7. The Node test, balancing passes and a help screen.
```
