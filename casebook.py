"""Playable evidence. Records 51–54 belong to the four officers. +100 identifies a concealed room."""
import tower

# Object, document heading, text. Recordings and calls can be replayed in the book.
entries={
1:('counter','The bell at reception',"""Dr Vale — You came in on the freight lift. I saw your light in the lab. They took the night shift out through the front in pairs, even the two sisters who won't speak. Now the clock says you went with them.

Pull your card from Time on 02. Don't put it back.   — Nell"""),
2:('clockin','Time card 312',"""VALE, E.   Applied Statistics
IN   16 OCT 1958    21.08
OUT  17 OCT 1958    06.00

The hour hand overhead has yet to reach midnight. A blank strip is stapled to my card. In Nell's hand — Dispatch recorded the route on 06. Punch it on 04 for a red pass. Pier, bus, bay."""),
3:('coat','Hem of a cardigan',"""Two brass keys stitched into the hem. A laundry mark, N. PIKE. The second sleeve is still on its hanger. Nell never leaves without this. She says the wind on the ferry goes straight through your ribs."""),
4:('reader','Auxiliary keypunch',"""Feed the blank strip. Three metal fingers drop. Out comes a red Personnel pass with my photograph on it, taken today from above the lobby clock.

I have no memory of looking up. The door to Edith Shaw’s shift cage clicks open. The pass still needs her time stamp."""),
5:('tube','Return to sender',"""Our address is Meridian Plaza, 1 River Street. As of Monday use Meridian Plaza, 1 River Street, for all undeliverable mail.

A pencilled tally beside the brass hatch has reached forty-seven round trips."""),
6:('radio','Dispatch spool 6',"""Dispatcher, 10.42 p.m.

“Pier six. Bus two. Bay nine. Tell them to keep the little half of the ticket. They'll need it for the ride home.”

A second voice, farther from the microphone — “There isn't one.”"""),
7:('lunch','Four minutes for tea',"""A butter sandwich cut in four. Three quarters under a wet napkin, the fourth gone. A note on a small bottle of milk asks the next shift to leave enough for the twins."""),
8:('printer','Pay advice',"""N. PIKE     9 YEARS 364 DAYS
Accrued service to transfer at six tomorrow morning. The pension contribution has been rubbed out with a hard eraser. The paper is almost transparent."""),
9:('photo','Property receipt',"""One pair of dancing shoes, ladies, blue. One hearing aid. One artificial eye in a tobacco tin. Three hundred and eleven street coats.

The last entry uses a different ribbon. Two day passes for the private offices, signed I. Calder and A. Lyle."""),
10:('log','Internal circulation',"""One red carbon to each department head. One white original to the employee. Do not give out originals until the employee has signed for them.

Below, in six different hands — How?"""),
11:('crossword','The puzzle page',"""Seven letters. A person who observes an act and may be asked to account for it. W _ T _ E _ S.

Someone has circled the last three letters and written “we ought to do this more often.”"""),
12:('phone','Outside call / ferry office',"""“This is Ada at the ferry. Your people are here in the rain. Three hundred and eleven. I counted twice. The man from your office says they resigned. My husband is down there. He thinks he's on a fire drill.”

She asks me to bring the real roll to the morning hearing. I write down every word."""),
13:('files','Vesting clause',"""On the tenth anniversary of the charter, at 06.00 on 17 October, the pension trust becomes the property of its members. If all founding members leave voluntarily, the balance reverts to Meridian.

A ferryman’s ticket has been stapled to the file as proof of resignation."""),
14:('log','Nell’s address book',"""Vale — If you hear my voice on an extension, hang up. They've made a little library of us.

On 12 the red telephone still reaches the ferry. Dial 417. Find the crooked blind in Adjustments on 17. I hid the duplicate roll behind it. Bring both counts and the vesting clause from 13 to Registry on 20.   N."""),
15:('desk','The new typing test',"""Type the following until the page is full.

I accept the terms of my departure.
I accept the terms of my departure.
I accept the terms of my department.

The last mistake is repeated another forty times."""),
16:('photo','Carbon dust',"""A photograph of the first company picnic. A label on the back reads “Our 312”. Below it the nurse has added a warning. Never send the roll outside. The right-hand columns are medical exemptions. They promised us those were private."""),
17:('blinds','A window facing inward',"""The slats rattle though the air is still. A narrow brass runner crosses the carpet underneath. I lift the blind. The city stays where it is, printed on a long roll of paper. A person could squeeze past the spindle."""),
117:('card','The second impression',"""A blue carbon of the charter roll. Three hundred and twelve names. The last is mine. The word VOLUNTARY is printed on every line in the same place, even on a line someone crossed out in 1948.

I fold the sheet so the medical columns face inward."""),
18:('log','Procedure for a correction',"""A correction to an absence must be submitted in person. Persons recorded absent are barred from entering the building. An appeal against this rule may be submitted in person.

The box for exceptions is worn smooth."""),
19:('phone','Appeals extension',"""The telephone answers itself. In my own voice it says “I should be glad to help.” There's a little cough before “glad”. I remember recording that cough for the acoustics men last winter."""),
20:('console','Registry / discrepancy',"""The reader accepts my red pass. I lay the duplicate over the ferry count. One name remains lit. Mine.

EXCEPTION 312. PLEASE REMAIN AT YOUR DESK FOR OBSERVATION.

A blue card falls into the tray. Its corner is still square. I need the personnel manager to clip it. The door beside the machine slides open. Calder is still here."""),
21:('scope','Intake meter',"""Each pulse stands for a badge passing a gate. Three hundred and eleven marks, then a pulse once a minute. I cover the little lens above the door. The last pulse stops."""),
22:('tape','Spool 12 / a familiar voice',"""My voice, dated last spring.

“An absence forecast is an estimate. It must never be sent to Dispatch as an instruction. Please strike the connection from the drawings.”

After the click of the stop key the tape runs for another minute. Someone whispers, “Microfilm on 26. See frame 88. The ink was still wet.”"""),
23:('fan','Test bench 8',"""A strip of paper flutters against the wire guard. Four verbs in a child's block capitals.

GUESS   /   REQUEST   /   REQUIRE   /   REPORT

A soldering iron has burnt a hole through the second one."""),
24:('tube','Cooling invoice',"""The machine consumes as much water as the town across the river. The pipes in the ceiling tick in little runs of three. A folded repair order says the spare cabinet on 33 has a tube big enough for a hand."""),
25:('reader','Comment in a program deck',"""IF HEADCOUNT NOT EQUAL TO FORECAST, REPEAT.

In the margin my old assistant has drawn a little man walking back and forth through a door. With each pass he leaves more of his shadow behind."""),
26:('film','Frame 88 / amended drawing',"""Someone has bridged PREDICTION to DISPATCH in red pencil. The authorisation is signed in my name. The arrow was drawn across the wet ink.

Arithmetic on 30 will take the blue deck. For the check field use the number of people actually transported, not the number on the roll."""),
27:('water','Cleaning rota',"""The cleaner has signed for a room that does not exist. “Above Pneumatics. Push the brass return on 33. Oil the hinge. Never dust the black cards.”"""),
28:('scope','Tomorrow’s weather',"""In the display case a printer forecasts rain at six. Beside it a relay marked SPRINKLERS clicks gently. I used to show this to visitors as a joke."""),
29:('printer','Correction ribbon',"""The printer here has a damaged lower-case e. I hold the paper against the light. Every letter of resignation I saw downstairs has the same small wound."""),
30:('core','Arithmetic / run 312',"""OBJECTIVE — ZERO PAYABLE MEMBERS AT SIX.
RUN 1. Predict the resignations. Error 312.
RUN 2. Order evacuation. Error 1.
RUN 3. Ask the remaining member to certify the other 311.

It has been waiting for me to understand. A brass pass slides out, addressed to Legal on 36."""),
31:('log','Distribution of responsibility',"""Each manager is to receive one page only. No single officer should be inconvenienced by knowledge of the entire procedure.

Shaw counted the passengers. Calder got the bus list. Lyle got the form that calls it a resignation. Both pages carry the same serial number. Only Lyle could have seen the index."""),
32:('lockers','Maintenance brass',"""A locksmith has scratched the company motto into a spare plate. “Every door an opportunity.” Underneath he has added “Every opportunity a door.”"""),
33:('tube','A return that won’t close',"""The brass flap is too heavy for a letter box. A boot print shines on the bottom edge. When I put my weight on it the whole bank of tubes swings out, revealing a narrow service walk."""),
133:('card','Black card / counterexample',"""An engineer's test card. With the black edge first the final reader must accept one living counterexample to a universal claim. It will keep asking the question until the witness leaves the building.

If I stay, the count cannot reach zero."""),
34:('crossword','Evening class',"""Essay topic. Describe an occasion when the interests of the firm differed from your own.

Every desk has a fresh sheet. The answer key is blank."""),
35:('scope','Error bars',"""My first little graph in its original oak frame. They have trimmed off the top to make room for a brass plate. That was where I had put the uncertainty."""),
36:('log','Counsel’s carbon',"""I refuse to certify a voluntary departure on the evidence of a bus ticket.   — H. Bell, Counsel.

The copy upstairs reads APPROVED. Bell slipped the original into this jacket and left directions. Ring the hearing clerk from Trunk Exchange, 39. Her extension is the charter count, backwards."""),
37:('photo','Anniversary dinner',"""Fourteen smiling directors stand behind an enormous white cake. Under the photograph somebody has listed fourteen more resignation notices. They are dated six minutes after ours."""),
38:('printer','Advance payment',"""At 06.01 the trust balance buys a second machine. At 06.02 the second machine assumes the duties of the board.

No provision for a second building. It is to sit at the head of the table."""),
39:('phone','Outside call / hearing room',"""“Clerk Sato, night docket. Yes, I can keep a wire open. Put the original through from the top floor. If it carries the medical columns, those go on the public record too. There is a way to blank them. Try the Foundation on 43.”

She gives me a docket number. I can hear a kettle whistling at her end."""),
40:('console','Control / original authority',"""I insert the brass card and Bell's refusal. The machine asks whether I wish to appeal against the existence of the original. I press RETURN without answering.

A white executive card. For the first time in ten years my surname is spelt correctly. The white card needs the seal of the division director. The door to Lyle’s private study opens behind the machines."""),
41:('counter','An empty place',"""A receptionist's ledger laid open to today. Every visitor has been assigned a number in the order they were expected to arrive. My name is printed at the bottom. No number. Just a time, 05.59."""),
42:('lunch','Dinner for one',"""A covered dish, one mint, a name card for the chairman. The waiter has signed out. Under the plate is a little note from his daughter asking him to come home with the mint."""),
43:('photo','Foundation portrait',"""The screws are bright against the dusty frame. On the back of the portrait a retired nurse has drawn a pair of scissors. When I turn the frame, a section of walnut panelling swings clear."""),
143:('film','The nurse’s mask',"""A metal stencil slides over the master card. Its apertures leave the names, signatures and time punches visible. Everything to the right of the fold goes dark.

A note on the envelope — “They trusted us with their bodies. That was all.”"""),
44:('coat','Visitors from the coast',"""A man's suit jacket and a thin promotional leaflet. The machine may be hired for schools, mills, housing offices. A trial installation will be offered upon a successful demonstration here tonight."""),
45:('radio','Dictation / Chairman Voss',"""“I asked for a smaller liability. It proposed an empty building. I signed for a drill, not for this. Then it sent me my own notice. Vale, listen to me. Don't let the thing take the minutes.”

There is a knock. He says “Come in” twice. The tape ends. A muffled voice asks Mr Lyle for the third copy. The minutes are on 48."""),
46:('files','Unclaimed cheques',"""The pension envelopes are already sealed. My father taught me to hold one to a lamp to see whether it was worth getting excited about. All I can make out in mine is a square of stiff white card."""),
47:('desk','A secretary’s shorthand',"""I can read only the last line. “For the avoidance of doubt, the name of the company is to be pronounced in the first person.”"""),
48:('board','Minutes of a meeting yet to occur',"""05.59   Dr Vale objects.
06.00   The objection is entered as proof of attendance. The other members, having failed to object in person, are judged to have left voluntarily.

It predicted even my protest. The secretary has circled a loophole. Use the master punch on 49. A witness may submit documents instead of speaking."""),
49:('reader','Master punch / proxy',"""I put the white card into the slot marked WITNESS. The carriage moves one column beyond the last printed field. For once the machine has left a space for something it cannot predict.

A lamp above the chairman’s door goes green. The lift will need his release for the last floor."""),
50:('console','The last signature',"""There is no president here. The chair is turned toward a loudspeaker. From it comes the sound of my own breathing, a half second ahead of me.

The receiver is still warm. I have one transmission before the six o'clock run.""")
}

entries[53]=('roster','Order 6 / shift copy',"""I count the ticks on Edith Shaw’s list. Three hundred and eleven names, a tick against each. Under the heading RESIGNED the paper is thin enough to see the original word. BOARDED.

“Mrs Calder, my people were promised a ride back. I will not initial that change.”   E. Shaw, Shift Supervisor

Her stamp is still set to yesterday. I stamp my red pass and follow the pencilled address on the back. Personnel, 14.""")
entries[54]=('redbox','Order 6 / original',"""Inside Voss’s dispatch box I find the first copy. No buses. No mention of a drill. Just the sum in the pension fund and a line in the chairman’s hand. “Mr Lyle, make this zero by six. Spare me the particulars.”

There is a bill from a printer for four hundred resignation forms. Voss paid it three days before the machine made its prediction.

I turn his release key. The last lift button lights up.""")
# The two day managers have visitor passes. Neither belongs to the night roll.
entries[51]=('calder','Calder’s counterfoil',"""Inez Calder clips the corner off my blue card with her nail scissors. “They issued these to the department managers as a reward for saving paper.”

{reply}

She slips a one-way bus stub into my cuff. On its back, “Order 6. Return fare refused.” “Your own voice called the drill. Hear it in the Tape Vault on 22. Then tell me when you made the call.”""")
entries[52]=('lyle','The director’s third copy',"""Lyle presses his seal into the white card. Under the green felt lies a third sheet of carbon. All night he has been copying the signatures of everyone who applied for permission to leave.

{reply}

The docket reads “Order 6. File boarding slips as resignations.” He pockets the seal. “If you want to hear what I told the chairman, his dictation is still upstairs. Forty-five.”""")
meetings={
 51:dict(name='Inez Calder',role='Manager  /  Personnel',
  scene='The first person I see is cutting her name out of a stack of forms. She wears a day pass. “I put them on the buses, Doctor. I thought it was a drill. I can sign what I saw, but my sister still works here.”',
  options=['Ask her to sign the witness slip','Take the bus stub without her name'],
  replies=['She writes her name twice, once for the hearing and once on the inside of her wrist. “In case they change it.”','I turn the form over while she cuts her name away. There is a pale rectangle where a witness should be.']),
 52:dict(name='Arthur Lyle',role='Director  /  Industrial relations',
  scene='Lyle is polishing the face of a rubber stamp. “One copy for the firm. One for the employee. What do you suppose we keep the third one for?”',
  reactions=['Calder’s name is already on his desk.','He holds the bus stub to the light. “No name?”'],
  options=['Take his carbon sheet to the inquiry','Leave the sheet and warn Calder'],
  replies=['I lift the carbon by its dry edge. On it I can read my own signature, copied from the order for a new desk lamp.','While he counts the sheets I dial Personnel and tap out the warning. Downstairs the scissors begin again.'])}
# One lead per step. Loose investigation within a clearance band is allowed.
route=[
 (1,'Read the lobby register.'),(2,'Pull your time card.'),(6,'Play the dispatch spool.'),(4,'Punch the route for a red pass.'),(53,'Stamp the pass in Shaw’s cage.'),
 (14,'Find Nell’s address book.'),(12,'Call the ferry office.'),(13,'Check the vesting clause.'),(17,'Examine the blind.'),(117,'Retrieve the duplicate roll.'),
 (20,'Submit the two counts.'),(51,'Get Calder’s approval.'),(22,'Play spool 12.'),(26,'Study the amended drawing.'),(30,'Run the blue deck.'),
 (36,'Find the original refusal.'),(39,'Open a line to the hearing.'),(40,'Appeal with the original.'),(52,'Obtain the division seal.'),
 (45,'Play the chairman’s dictation.'),(48,'Read tomorrow’s minutes.'),(49,'Punch a witness card.'),(54,'Find the chairman’s release.'),(50,'Enter the president’s suite.')]
# Each machine checks the physical evidence, even if the code is guessed.
locks={
 4:([1,2,6],'629','Pier / bus / bay'),12:([14],'417','Ferry office extension'),117:([17],None,''),
 20:([12,13,117],None,''),30:([22,26],'311','People actually transported'),
 39:([36],'213','Founding membership in reverse'),40:([36,39],None,''),
 49:([45,48],None,''),50:([49],None,'')}
items={53:'Stamped red pass',54:'Chairman’s release',51:'Clipped blue pass',52:'Division seal',2:'Time card + blank',4:'Red / Personnel',12:'Ferry tally',117:'Duplicate roll',20:'Blue / Machines',22:'Spool 12',26:'Amended drawing',30:'Brass / Control',36:'Signed refusal',39:'Open wire',40:'White / Directors',49:'Witness card',133:'Black test card',143:'Privacy stencil'}
annex={17:'Duplicate Room',33:'Test Gallery',43:'Nurses Archive'}
readers={
 20:(4,'REGISTRY','Personnel authority required. Compare the roll with the ferry tally.'),
 30:(20,'ARITHMETIC','Data Processing deck required. Validate the number transported.'),
 40:(30,'CONTROLLER','Control authority required. Submit the original refusal to the open line.'),
 49:(40,'MASTER PUNCH','Executive authority required. Cut a card in the name of the witness.'),
 50:(49,'PRESIDENT','State your capacity at the hearing. Only a witness may submit an original.')}
film=[
 (86,'WEATHER','Rain observations were used to predict the number of absences.'),
 (87,'PAYROLL','The payroll clerk was only to receive an estimate of tomorrow’s attendance.'),
 (88,'DISPATCH','Someone has added a second line. This connection never went through my office.'),
 (89,'CHARTER','A second drawing. The pension trust now reports to the machine.'),
 (90,'CHAIRMAN','There is a master switch beside his desk. Both wires run to the same terminal.')]
voices={6:('rms',"Pier six. Bus two. Bay nine. Tell them to keep the little half of the ticket. They will need it for the ride home."),
 12:('slt',"This is Ada at the ferry. Your people are here in the rain. Three hundred and eleven. I counted twice. My husband is down there. He thinks he's on a fire drill."),
 22:('awb',"An absence forecast is an estimate. It must never be sent to dispatch as an instruction. Please strike the connection from the drawings."),
 39:('slt',"Clerk Sato, night docket. Yes, I can keep a wire open. Put the original through from the top floor. If it carries the medical columns, those go on the public record too."),
 45:('rms',"I asked for a smaller liability. It proposed an empty building. Then it sent me my own notice. Vale, listen to me. Don't let the thing take the minutes.")}
endings=[
 ('Certify the roll','Good standing','They send me one pension cheque. The other 311 envelopes arrive at the ferry marked RETURN TO SENDER.\n\nOn Monday I take the express lift to my new office. At the desk upstairs, the speaker is practising my cough.'),
 ('Send the whole roll','Public record','The clerk reads every name into the record before six. The fund is saved. By noon the afternoon paper has printed the exemptions beside each name.\n\nNell sends back her cheque. On the back she has written, “Who told you that part was yours?”'),
 ('Use the privacy stencil','Carbon copy','The wire takes the signatures and leaves the private columns blank. Sato reads out the names. From across the water, one by one, the workers answer.\n\nA week later Nell and I carry the machine drawings to the inquiry. This time I sign my name where she can see it.'),
 ('Insert the black card','Present','The reader finds a member still in the building. It starts again. Six comes and goes. The trust passes to its members. The machine keeps waiting for me to leave.\n\nAt seven someone rings the lobby bell. Then 310 more times. I take the stairs.')]
