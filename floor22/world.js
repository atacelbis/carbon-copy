// Floor 22: places, the calendar, world events and work.
(function(root){

// The Lassiter Building, 112 East 46th Street, off Park Avenue, a block from
// Grand Central. Pruitt, Hensley & Dane, Architects, rent floors 20 to 22:
// the IBM 704 and its keypunches on 20, the drafting floor on 21, the
// partners on 22. You live on the sixth floor of the Ardmore, West 86th
// Street. The IRT and the shuttle run between them.
const PLACES={
 // Home
 apt:{name:'Your apartment, 6C',area:'ardmore',exits:['hall6'],
  desc:{morning:'Grey light through the blind. The radiator knocks like a visitor. Yesterday\'s shirt is on the chair.',day:'Quiet. The refrigerator hums in a key of its own.',evening:'The lamp makes a small warm island. The rest of the room waits.',night:'Dark, but for the sign of the drugstore across the street, blinking pink on the ceiling.'}},
 hall6:{name:'The sixth-floor hall',area:'ardmore',exits:['apt','lift_ard'],
  desc:{any:'Brown linoleum, a rubber plant nobody owns, and a smell of somebody\'s onions. Mrs Greene\'s door, 6D, is opposite yours.'}},
 lift_ard:{name:'The Ardmore lift',area:'ardmore',lift:{floors:{'1':'lobby_ard','6':'hall6'}},
  desc:{any:'An automatic car with a brass gate and a mirror that has seen better tenants. It thinks about each floor before committing.'}},
 lobby_ard:{name:'The Ardmore lobby',area:'ardmore',exits:['lift_ard','w86'],
  desc:{any:'Mailboxes, a cracked marble floor, and a sign: NO BICYCLES, NO PERAMBULATORS, NO EXCEPTIONS.'}},
 w86:{name:'West 86th Street',area:'street',exits:['lobby_ard'],travel:'mad49',stand:true,
  desc:{morning:'Doormen hosing the pavement. The IRT entrance breathes warm air at Broadway.',day:'Prams, delivery boys and a man selling chestnuts.',evening:'Lit windows stacked up like ledgers. Someone is practising the trumpet.',night:'Quiet, wet, and amber under the streetlamps.'}},
 // Midtown
 mad49:{name:'East 46th Street, off Park Avenue',area:'street',exits:['lobby_las','kerrigans'],travel:'w86',stand:true,
  desc:{morning:'Hats, briefcases and taxis. At the end of the block, Grand Central breathes steam, and the new glass towers on Park Avenue catch the sun.',day:'The lunch crowd moves in waves between the delicatessens and the Biltmore. Somewhere a riveter is putting up another office building.',evening:'The office lights go out floor by floor. Kerrigan\'s has its door propped open.',night:'A few taxis and a man in a tuxedo looking for one of them.'}},
 kerrigans:{name:'Kerrigan\'s Bar & Grill',area:'midtown',exits:['mad49'],
  desc:{any:'Dark wood, a long mirror, a television nobody watches showing the fights. The barman knows everyone\'s drink, which is the problem.'}},
 lobby_las:{name:'The Lassiter Building lobby',area:'lassiter',exits:['mad49','lift_las'],
  desc:{any:'Travertine, a gilded directory board, and a clock that is always exactly right. PRUITT, HENSLEY & DANE, ARCHITECTS: 20-22.'}},
 lift_las:{name:'Car 3, Lassiter Building',area:'lassiter',lift:{floors:{G:'lobby_las','20':'keypunch','21':'recep21','22':'recep22'}},
  desc:{any:'Walnut panels, a brass gate, a little folding seat for the operator, and a dial whose needle sweeps the floors like a slow clock.'}},
 // 20: the computing floor
 keypunch:{name:'The keypunch room',area:'agency',floor:20,exits:['lift_las','machine'],
  desc:{any:'Eight IBM 026 keypunches clattering in a row, trays of cards, and a glass wall onto the machine room. The air already feels colder.'}},
 machine:{name:'The 704 room',area:'agency',floor:20,exits:['keypunch'],machine:true,
  desc:{any:'A raised floor, chilled air, the operator\'s console with its rows of lights, and eight tape units turning in jerks. The firm leases the IBM 704 for more than the partners admit, and sells its spare hours to engineers to help pay for it.'}},
 // 21: the working floor
 recep21:{name:'Reception, 21',area:'agency',floor:21,exits:['lift_las','typing','bullpen','pantry'],
  desc:{any:'A teak counter, a receptionist\'s switchboard, two Saarinen chairs nobody sits in, and the firm\'s name in brass: PRUITT, HENSLEY & DANE, ARCHITECTS.'}},
 typing:{name:'The typing pool',area:'agency',floor:21,exits:['recep21'],
  desc:{any:'Eighteen desks in three rows, eighteen Remingtons going at once: letters, specifications, contracts. It sounds like rain on a tin roof.'}},
 bullpen:{name:'The drafting room',area:'agency',floor:21,exits:['recep21','outer','art'],
  desc:{any:'Tilted drafting tables under fluorescent tubes, parallel rules, ashtrays, a stick file of blueprints that smell of ammonia. A sign: MEASURE TWICE. Someone has added: BILL THREE TIMES.'}},
 outer:{name:'Your outer office',area:'agency',floor:21,exits:['bullpen','office'],
  desc:{any:'Dee\'s desk, a spike of messages, a philodendron, and your door with your name on it, in letters slightly smaller than you\'d like.'}},
 office:{name:'Your office',area:'agency',floor:21,exits:['outer'],desk:true,
  desc:{any:'A desk, a drafting table by the window, a view of the back of the Roosevelt Hotel. This week\'s roll of drawings sits waiting.'}},
 art:{name:'The model shop',area:'agency',floor:21,exits:['bullpen'],
  desc:{any:'Balsa, card, a bandsaw, jars of glue and brushes, and under the north light a half-finished model of a building no client has agreed to yet.'}},
 pantry:{name:'The pantry',area:'agency',floor:21,exits:['recep21'],coffee:true,
  desc:{any:'A Silex coffee maker, a water cooler, and a bulletin board with a softball sign-up sheet from June.'}},
 // 22: the partners' floor
 recep22:{name:'Reception, 22',area:'agency',floor:22,exits:['lift_las','conf','pruitt','hensley'],
  desc:{any:'Deeper carpet. Quieter. A Calder print, framed photographs of the firm\'s buildings, and a client man\'s desk by the window.'}},
 conf:{name:'The conference room',area:'agency',floor:22,exits:['recep22'],
  desc:{any:'A walnut table for fourteen, an easel, a silver water jug sweating on a tray, and a view of the Chrysler Building. Every presentation in this room happens under its spire.'}},
 pruitt:{name:'Mr Pruitt\'s office',area:'agency',floor:22,exits:['recep22'],
  desc:{any:'The corner office. Leather, mahogany, a ship model, and a portrait of the founder who looks as though he is about to cut your salary.'}},
 hensley:{name:'Mr Hensley\'s office',area:'agency',floor:22,exits:['recep22'],
  desc:{any:'A white sofa, a bar cart, framed ads with Roy\'s initials on all of them, and a golf putter leaning on the window.'}}
}

// Weekday schedules: [minutes after midnight, place]. 'gone' is off the map.
const SCHEDULE={
 pruitt:[[570,'pruitt'],[750,'gone'],[870,'pruitt'],[1020,'gone']],
 hensley:[[580,'hensley'],[660,'recep22'],[690,'hensley'],[720,'gone'],[885,'hensley'],[990,'bullpen'],[1020,'hensley'],[1035,'kerrigans@034'],[1035,'gone@12'],[1170,'gone']],
 dee:[[530,'outer'],[750,'pantry'],[795,'outer'],[1035,'gone']],
 margaret:[[510,'typing'],[720,'pantry'],[765,'typing'],[1065,'gone']],
 frank:[[560,'bullpen'],[660,'pantry'],[680,'bullpen'],[750,'kerrigans'],[840,'bullpen'],[960,'art'],[990,'bullpen'],[1050,'kerrigans'],[1200,'gone']],
 ruth:[[535,'bullpen'],[750,'pantry'],[780,'bullpen'],[960,'keypunch'],[990,'bullpen'],[1080,'gone']],
 arthur:[[585,'art'],[780,'kerrigans'],[840,'art'],[1110,'gone']],
 teddy:[[540,'recep22'],[630,'bullpen'],[660,'recep22'],[720,'gone'],[885,'recep22'],[960,'pantry'],[990,'recep22'],[1050,'kerrigans@134'],[1050,'gone@02'],[1140,'gone']],
 lou:[[450,'lift_las'],[1140,'gone']],
 hattie:[[450,'hall6'],[495,'gone'],[1080,'hall6'],[1290,'gone']]
}
// '@' on a place lists the weekdays (0 Monday) that entry applies to.

const DAYS=['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']
const START={year:1958,month:9,date:20} // Monday 20 October 1958

// Results come out in the morning paper.
const TEAMS={
 yale:{name:'Yale',fans:['pruitt'],days:[0],opps:['Cornell','Columbia','Dartmouth','Brown','Harvard','Army']},
 princeton:{name:'Princeton',fans:['teddy'],days:[0],opps:['Penn','Harvard','Brown','Cornell','Colgate','Rutgers']},
 giants:{name:'the Giants',fans:['hensley','teddy'],days:[0],opps:['the Cardinals','the Eagles','the Browns','the Redskins','the Steelers','the Colts']},
 rangers:{name:'the Rangers',fans:['lou'],days:[0,3],opps:['Montreal','Toronto','Boston','Detroit','Chicago']},
 horses:{name:'Aqueduct',fans:['frank'],days:[0,1,2,3,4],opps:['Rosebud Lane','Sure Thing','Admiral Coffee','Little Duchess','Night Ledger','Plumb Line','Mister Pomade']}
}

// This week's job: one commission at a time, presented to the client on Friday.
const ACCOUNTS=[['the Northway Airlines terminal','Northway Airlines'],['the Crestline headquarters','Crestline'],['the Harbor Savings Bank branch','Harbor Savings'],['the Westchester high school','the school board'],['the Bellwether Coffee plant','Bellwether Coffee'],['the Monarch Typewriter tower','Monarch Typewriter'],['the Atlas Tire showroom','Atlas Tire'],['the Riverside Houses','the Housing Authority']]

// How each mood takes each tone. Added to the person's own taste.
const MOODTONE={
 elated:{warm:1,joke:1,formal:.5,flatter:1,blunt:0,sympathy:.5},
 happy:{warm:.5,joke:1,formal:0,flatter:.5,blunt:0,sympathy:0},
 content:{},
 bored:{warm:0,joke:1.5,formal:-1,flatter:0,blunt:.5,sympathy:-.5},
 tired:{warm:0,joke:-.5,formal:.5,flatter:-.5,blunt:-.5,sympathy:1},
 exhausted:{warm:-.5,joke:-1,formal:-.5,flatter:-1,blunt:-1,sympathy:1.5},
 irritable:{warm:-.5,joke:-1.5,formal:.5,flatter:-1,blunt:-1,sympathy:0},
 angry:{warm:-1,joke:-3,formal:0,flatter:-2,blunt:-2,sympathy:.5},
 sad:{warm:1,joke:-1.5,formal:-.5,flatter:-.5,blunt:-2,sympathy:2}
}

// Daily happenings. public: printed in the paper or posted on 21.
// hidden ones just change people; you notice the mood, not the reason.
// fx: [who, change] where who is an id, 'all', 'office' or 'random'.
const EVENTS=[
 {id:'rain',w:3,text:'RAIN ALL DAY, WINDS FROM THE EAST. The Weather Bureau advises galoshes.',public:true,fx:[['all',{energy:-8,val:-5}]]},
 {id:'indian',w:2,text:'INDIAN SUMMER: 72 DEGREES IN CENTRAL PARK. Office workers lunch on the grass.',public:true,fx:[['all',{val:12}]]},
 {id:'fog',w:1,text:'FOG GROUNDS FLIGHTS AT IDLEWILD. Ferries run on horns.',public:true,fx:[['all',{energy:-4}],['lou',{val:-5}]]},
 {id:'dow_down',w:2,text:'STOCKS SLIDE: DOW OFF 9 POINTS IN HEAVY TRADING.',public:true,fx:[['pruitt',{anger:25,val:-15}],['hensley',{anger:15}]]},
 {id:'dow_up',w:2,text:'MARKET RALLIES TO A NEW HIGH FOR THE YEAR.',public:true,fx:[['pruitt',{val:15}],['hensley',{val:20}]]},
 {id:'irt',w:2,text:'IRT DELAYS: LEXINGTON LINE STALLED FOR 40 MINUTES AT RUSH HOUR.',public:true,fx:[['margaret',{energy:-15,anger:20}],['ruth',{energy:-10}],['you',{stress:8}]]},
 {id:'radiators',w:2,text:'NOTICE: The building heating will not be turned on until 1 November. The Management.',public:'office',fx:[['office',{anger:15,energy:-5}]]},
 {id:'silex',w:2,text:'NOTICE: The pantry coffee maker is out of order. Mrs Ashby has been informed.',public:'office',fx:[['office',{energy:-10,anger:8}]],flag:'no_coffee'},
 {id:'payday',w:0,text:'Pay envelopes are on the desks.',public:'office',fx:[['office',{val:15}],['you',{money:95}]]},
 {id:'client_visit',w:2,text:'NOTICE: Clients on 22 at eleven. Jackets on, ashtrays emptied.',public:'office',fx:[['hensley',{energy:-10,val:5}],['teddy',{energy:-10}],['margaret',{anger:10}],['pruitt',{bore:-30}]]},
 {id:'fire_drill',w:1,text:'NOTICE: Fire drill at 11. All staff to use the stairs. Mr Ortega will not be operating the car.',public:'office',fx:[['office',{bore:-30,anger:5}],['lou',{val:10,bore:-40}]]},
 {id:'birthday',w:1,text:'There is a cake in the pantry. It is someone\'s birthday. Nobody is quite sure whose.',public:'office',fx:[['office',{val:10}]]},
 {id:'private_good',w:3,hidden:true,fx:[['random',{val:40}]],why:['had a letter with good news','was asked to dinner by someone they like','found ten dollars in a winter coat']},
 {id:'private_bad',w:3,hidden:true,fx:[['random',{val:-45,energy:-10}]],why:['had bad news from home','had a row before breakfast','was passed over for something','had a sick parent call']},
 {id:'private_tired',w:2,hidden:true,fx:[['random',{energy:-40}]],why:['didn\'t sleep','sat up with a child','had a long night out']},
 {id:'sick',w:1,hidden:true,fx:[['random',{absent:true}]],why:['is home with the flu']},
 {id:'feud',w:3,hidden:true,feud:true}
]

const D={PLACES,SCHEDULE,DAYS,START,TEAMS,ACCOUNTS,MOODTONE,EVENTS}
if(typeof module!=='undefined')module.exports=D
root.F22WORLD=D
})(typeof window!=='undefined'?window:globalThis)
