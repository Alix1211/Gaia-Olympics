const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const html=fs.readFileSync('GAIA_RUMBLE_CITY_R36_THROWABLE_PROPS.html','utf8');
const script=html.match(/<script>([\s\S]*?)<\/script>/)[1];
new vm.Script(script);
const section=(a,b)=>script.slice(script.indexOf(a),script.indexOf(b));
const hero={x:0,y:0,aimX:1,aimY:0,face:1,stunned:0,comboTime:0,flash:0,pose:'rest',alt:0,pace:1};
const props=[{x:36,y:0,kind:6,w:72},{x:50,y:0,kind:7,w:36},{x:60,y:0,kind:11,w:59},{x:10,y:0,kind:5,w:19}];
const rival={x:90,y:0,hp:20,id:1};
const damageLog=[];
const game={
  hero,streetscape:props,streetscapeSprites:Array(14).fill({}),fieldGroups:[],rivals:[],
  document:{getElementById:()=>({})},art:{},panel:{hidden:true},cityMap:{hidden:true},dialogue:null,
  result:'',guard:false,fight:null,progress:{body:0},style:'brawler',styleData:{brawler:{speed:1,tempo:1}},
  techniques:{attack:{recover:.135}},clock:0,freeze:0,shake:0,
  clamp:(n,a,b)=>Math.min(b,Math.max(a,n)),walkable:()=>true,
  moveIntent:()=>[0,0],moveActor(){},wakeAudio(){},blip(){},sparks(){},nearestPoint:()=>null,
  damage(target,power){damageLog.push(power);target.hp-=power;},
};
vm.createContext(game);
vm.runInContext(section("function press(","function startStrike(")+section("function grab(){","function extreme(){")
  +section("function consumeIntent(","function sparks(")+section("function heroBeat(","function rivalBeat(")
  +"\nthis.flights=()=>propFlights;this.spent=prop=>spentStreetProps.has(prop);",game);
const tick=(n=50)=>{for(let i=0;i<n;i++)game.heroBeat(1/120);};
for(const prop of props.slice(0,3)){
  game.fight=null;game.rivals=[];
  game.press('grab');tick();
  assert.equal(hero.streetProp.prop,prop);
  assert(game.spent(prop));
  game.fight={};game.rivals=[rival];damageLog.length=0;
  game.press('attack');tick();
  assert.equal(hero.streetProp.swings,1);assert.equal(damageLog.length,1);
  game.press('attack');tick();
  assert.equal(hero.streetProp.swings,2);assert.equal(damageLog.length,2);
  game.press('attack');tick();
  assert.equal(hero.streetProp,null);assert.equal(game.flights().length,1);
  for(let i=0;i<90;i++)game.advancePropFlights(1/120);
  assert.equal(game.flights().length,0);assert.equal(damageLog.length,3);
}
assert.equal(game.nearbyProp(),null);
console.log('All three prop families: grab, two landed swings, third input throws, one projectile hit and cleanup.');
