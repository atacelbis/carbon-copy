// Floor 22: floor plans for the map view. Placeholder art, real layout.
// Grid cells: x runs to the lower right, y to the lower left.
// rooms: the engine's place ids with a rectangle and a floor finish.
// doors: pairs of cells either side of a wall that you can walk through.
// furniture: boxes that block cells. spots: where each person stands or sits.
(function(root){
const MAPS={
 f21:{name:'Floor 21',W:22,H:12,lift:[11,0],
  rooms:{
   typing:{x:0,y:0,w:8,h:6,floor:['#cfc4a4','#c8bc9b'],wall:'#e6dcc3'},
   recep21:{x:8,y:0,w:6,h:6,floor:['#ddd6c6','#d4ccba'],wall:'#e9e0c9'},
   pantry:{x:14,y:0,w:6,h:6,floor:['#e2d6b0','#b9c2a4'],wall:'#e4dcc4'},
   office:{x:0,y:6,w:4,h:6,floor:['#7f7a52','#787349'],wall:'#d9ccaa'},
   outer:{x:4,y:6,w:4,h:6,floor:['#a08c62','#988459'],wall:'#e0d3b2'},
   bullpen:{x:8,y:6,w:8,h:6,floor:['#bdb08e','#b5a885'],wall:'#e3d8bd'},
   art:{x:16,y:6,w:6,h:6,floor:['#b98a5a','#b0814f'],wall:'#e8dfc8'}},
  doors:[[[7,3],[8,3]],[[13,3],[14,3]],[[10,5],[10,6]],[[11,5],[11,6]],[[8,9],[7,9]],[[4,9],[3,9]],[[15,9],[16,9]]],
  furniture:[
   // typing pool: three rows of desks with Remingtons
   ...[1,3,5].flatMap(x=>[1,3].map(y=>({x,y,w:1,h:1,ht:7,top:'#8a5a34',side:'#6e4527',thing:'typewriter'}))),
   {x:9,y:1,w:2,h:1,ht:9,top:'#9a5a2e',side:'#7a4522',thing:'switchboard'},
   {x:13,y:4,w:1,h:1,ht:5,top:'#c9962d',side:'#9c7322'},{x:12,y:4,w:1,h:1,ht:5,top:'#c9962d',side:'#9c7322'},
   {x:15,y:0,w:4,h:1,ht:9,top:'#d8cdb6',side:'#a89a7c',thing:'counter'},{x:19,y:2,w:1,h:1,ht:12,top:'#cfe3e3',side:'#8fb0b0',thing:'cooler'},
   {x:16,y:3,w:2,h:1,ht:6,top:'#e6dcc6',side:'#b3a688'},
   {x:1,y:8,w:2,h:1,ht:8,top:'#6e4527',side:'#53331c',thing:'typewriter'},{x:0,y:11,w:1,h:1,ht:14,top:'#5f6b3a',side:'#47502b',thing:'plant'},
   {x:5,y:7,w:2,h:1,ht:7,top:'#8a5a34',side:'#6e4527',thing:'typewriter'},{x:7,y:11,w:1,h:1,ht:14,top:'#5f6b3a',side:'#47502b',thing:'plant'},
   {x:9,y:7,w:1,h:1,ht:7,top:'#8b8f88',side:'#6c706a'},{x:11,y:7,w:1,h:1,ht:7,top:'#8b8f88',side:'#6c706a'},{x:13,y:7,w:1,h:1,ht:7,top:'#8b8f88',side:'#6c706a'},
   {x:9,y:10,w:1,h:1,ht:7,top:'#8b8f88',side:'#6c706a'},{x:12,y:10,w:1,h:1,ht:7,top:'#8b8f88',side:'#6c706a'},
   {x:17,y:7,w:1,h:1,ht:11,top:'#efe6d2',side:'#b9ab8c',thing:'board'},{x:19,y:7,w:1,h:1,ht:11,top:'#efe6d2',side:'#b9ab8c',thing:'board'},{x:17,y:10,w:1,h:1,ht:11,top:'#efe6d2',side:'#b9ab8c',thing:'board'}],
  spots:{
   typing:{you:[6,5],margaret:[6,2],gather:[[2,5],[4,5]]},
   recep21:{you:[11,3],gather:[[9,4],[12,2],[10,3]]},
   pantry:{you:[15,2],gather:[[16,2],[18,2],[16,4],[18,4],[15,4],[19,4]]},
   office:{you:[1,9],gather:[[2,10],[1,7]]},
   outer:{you:[5,9],dee:[6,8],gather:[[4,10],[6,10]]},
   bullpen:{you:[10,9],frank:[9,8],ruth:[11,8],gather:[[13,8],[12,9],[14,10],[11,11]]},
   art:{you:[17,9],arthur:[18,8],gather:[[19,9],[18,10],[20,8]]}},
  extras:[[2,1,'#b8603f'],[4,1,'#4d6a6b'],[6,1,'#8a6a9a'],[2,3,'#c9962d'],[4,3,'#7a8f5a'],[6,3,'#a8432f'],[9,0,'#4d5a6b']]},
 f22:{name:'Floor 22',W:20,H:12,lift:[10,0],
  rooms:{
   pruitt:{x:0,y:0,w:6,h:8,floor:['#7a4436','#713e31'],wall:'#d9c8a6'},
   recep22:{x:6,y:0,w:8,h:6,floor:['#8f7a5a','#877253'],wall:'#e6dcc3'},
   hensley:{x:14,y:0,w:6,h:8,floor:['#d4ccb8','#cbc2ad'],wall:'#ebe3cf'},
   conf:{x:6,y:6,w:8,h:6,floor:['#9a6a42','#92633c'],wall:'#e3d6b8'}},
  doors:[[[5,3],[6,3]],[[13,3],[14,3]],[[9,5],[9,6]],[[10,5],[10,6]]],
  furniture:[
   {x:2,y:3,w:2,h:1,ht:9,top:'#5a3220',side:'#3f2214'},{x:0,y:6,w:2,h:1,ht:6,top:'#4a3a2a',side:'#33281c'},{x:4,y:0,w:1,h:1,ht:12,top:'#c9b78f',side:'#9c8a62',thing:'ship'},
   {x:7,y:1,w:1,h:1,ht:8,top:'#9a5a2e',side:'#7a4522'},{x:12,y:4,w:1,h:1,ht:8,top:'#8a5a34',side:'#6e4527'},{x:13,y:0,w:1,h:1,ht:14,top:'#5f6b3a',side:'#47502b',thing:'plant'},
   {x:16,y:3,w:2,h:1,ht:8,top:'#e8e2d4',side:'#b8b0a0'},{x:15,y:6,w:2,h:1,ht:6,top:'#f3efe6',side:'#c9c2b2'},{x:19,y:1,w:1,h:1,ht:9,top:'#c9962d',side:'#9c7322',thing:'barcart'},
   {x:8,y:8,w:4,h:2,ht:7,top:'#6e4527',side:'#53331c'}],
  spots:{
   pruitt:{you:[3,5],pruitt:[2,2],gather:[[1,5],[4,5]]},
   recep22:{you:[10,3],teddy:[12,5],gather:[[8,3],[11,2],[8,4]]},
   hensley:{you:[16,5],hensley:[17,2],gather:[[15,4],[18,5]]},
   conf:{you:[12,9],pruitt:[7,9],hensley:[12,8],gather:[[8,7],[9,7],[10,7],[11,7],[8,10],[9,10],[10,10],[11,10],[7,8]]}},
  extras:[[7,0,'#4d5a6b']]},
 f20:{name:'Floor 20, the computer',W:17,H:10,lift:[3,0],
  rooms:{
   keypunch:{x:0,y:0,w:7,h:10,floor:['#c9c3b2','#c1bba9'],wall:'#e3ddcc'},
   machine:{x:7,y:0,w:10,h:10,floor:['#d6dad6','#cdd2ce'],wall:'#e8ebe6'}},
  doors:[[[6,5],[7,5]]],
  furniture:[
   // eight 026 keypunches in two rows
   ...[1,3,5].flatMap(x=>[2,5].map(y=>({x,y,w:1,h:1,ht:9,top:'#8a9aa8',side:'#6a7a88',thing:'keypunch'}))),
   {x:1,y:8,w:2,h:1,ht:6,top:'#b9ad8c',side:'#9a8e6e',thing:'cards'},
   // the 704: processor and core frames along the back wall, tape units, console, printer
   {x:8,y:0,w:2,h:1,ht:22,top:'#4d5a6b',side:'#38424f',thing:'frame'},{x:10,y:0,w:2,h:1,ht:22,top:'#4d5a6b',side:'#38424f',thing:'frame'},{x:13,y:0,w:2,h:1,ht:22,top:'#4d5a6b',side:'#38424f',thing:'frame'},
   ...[8,10,12,14].map(x=>({x,y:3,w:1,h:1,ht:18,top:'#5a6676',side:'#434d5b',thing:'tape'})),
   ...[9,11,13,15].map(x=>({x,y:5,w:1,h:1,ht:18,top:'#5a6676',side:'#434d5b',thing:'tape'})),
   {x:10,y:7,w:3,h:1,ht:9,top:'#c9962d',side:'#9c7322',thing:'console'},{x:15,y:8,w:1,h:1,ht:10,top:'#8b8f88',side:'#6c706a',thing:'printer'}],
  spots:{
   keypunch:{you:[4,4],ruth:[4,7],gather:[[2,7],[5,8],[3,1]]},
   machine:{you:[9,8],gather:[[13,8],[8,6],[16,6]]}},
  extras:[[1.4,2.8,'#b8603f'],[3.4,2.8,'#4d6a6b'],[5.4,5.8,'#8a6a9a'],[1.4,5.8,'#c9962d'],[11,8,'#4d5a6b']]},
 a6:{name:'The Ardmore, sixth floor',W:11,H:10,lift:[5,0],
  rooms:{
   hall6:{x:0,y:0,w:10,h:3,floor:['#8a6a48','#82623f'],wall:'#cdbb96'},
   apt:{x:2,y:3,w:7,h:7,floor:['#a07850','#98704a'],wall:'#e2d2ae'}},
  doors:[[[4,2],[4,3]]],
  furniture:[
   {x:8,y:0,w:1,h:1,ht:14,top:'#5f6b3a',side:'#47502b',thing:'plant'},
   {x:6,y:3,w:3,h:1,ht:9,top:'#e6dcc6',side:'#b3a688',thing:'counter'},
   {x:3,y:5,w:2,h:1,ht:6,top:'#8a5a34',side:'#6e4527'},{x:8,y:5,w:1,h:1,ht:7,top:'#6e4527',side:'#53331c',thing:'radio'},
   {x:5,y:8,w:1,h:1,ht:6,top:'#b8603f',side:'#8f4a30'},{x:7,y:7,w:2,h:2,ht:5,top:'#efe6d2',side:'#b9ab8c',thing:'bed'}],
  spots:{
   hall6:{you:[3,1],hattie:[8,1],gather:[[6,2]]},
   apt:{you:[4,6],gather:[[5,6]]}}}
}
// Which map a place appears on. The lift shows whichever floor it stands at.
const PLACE_MAP={keypunch:'f20',machine:'f20',typing:'f21',recep21:'f21',pantry:'f21',office:'f21',outer:'f21',bullpen:'f21',art:'f21',
 pruitt:'f22',recep22:'f22',hensley:'f22',conf:'f22',hall6:'a6',apt:'a6'}
// What each person looks like, on the map and in the portrait.
const LOOKS={
 you:{suit:'#2f3a4f',skin:'#e8b894',hair:'#4a3020',style:'short',tie:'#a8432f'},
 pruitt:{suit:'#3a3a40',skin:'#e6b99c',hair:'#d8d4cc',style:'bald',tie:'#2a2f4a',glasses:true},
 hensley:{suit:'#6b5a3f',skin:'#e0aa84',hair:'#2a1c12',style:'slick',tie:'#c9962d'},
 dee:{suit:'#b8603f',skin:'#d9a07a',hair:'#1e1410',style:'curly',dress:true},
 margaret:{suit:'#4d5a6b',skin:'#ecc3a6',hair:'#8a8070',style:'bun',dress:true,glasses:true},
 frank:{suit:'#7a7466',skin:'#e2ae8a',hair:'#3a2a1e',style:'messy',tie:'#5f6b3a',shirt:true},
 ruth:{suit:'#2f6b6b',skin:'#e8b894',hair:'#5a3320',style:'bob',dress:true},
 arthur:{suit:'#2a2a2a',skin:'#e6c0a0',hair:'#7a5a3a',style:'short',tie:null,turtleneck:true,glasses:true},
 teddy:{suit:'#4a5f86',skin:'#f0c4a0',hair:'#c9a050',style:'short',tie:'#a8432f'},
 lou:{suit:'#6b2e2e',skin:'#b07a52',hair:'#2a2a2a',style:'cap',tie:'#c9962d'},
 hattie:{suit:'#9a5a7a',skin:'#f0ccb0',hair:'#cfcac2',style:'bun',dress:true}
}
const D={MAPS,PLACE_MAP,LOOKS}
if(typeof module!=='undefined')module.exports=D
root.F22MAPS=D
})(typeof window!=='undefined'?window:globalThis)
