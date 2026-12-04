const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const prior=fs.readFileSync('GAIA_RUMBLE_CITY_R34_MAIN_SCREEN.html','utf8');
const html=fs.readFileSync('GAIA_RUMBLE_CITY_R35_CHARACTER_MOTION.html','utf8');
const script=html.match(/<script>([\s\S]*?)<\/script>/)[1];
new vm.Script(script);
for(const marker of ['const modularSprites=','const storyCastAssets=','const storageKey=']){
  const line=text=>text.split('\n').find(row=>row.startsWith(marker));
  assert.equal(line(html),line(prior));
}
const titleArt=text=>text.match(/class="titleArt" src="([^"]+)"/)[1];
assert.equal(titleArt(html),titleArt(prior));
function slice(begin,end){return script.slice(script.indexOf(begin),script.indexOf(end));}
const hero={x:0,y:0,aimX:1,aimY:0,face:1,technique:'attack',time:.1,id:0,paceAnim:0,phase:0,hp:5,flash:0};
const context={
  clock:0,shake:0,hero,style:'brawler',fight:null,
  clamp:(n,a,b)=>Math.max(a,Math.min(b,n)),walkable:()=>true,sparks(){},
  damage(target,power,vx,vy){Object.assign(target,{hp:target.hp-power,vx,vy,stunned:.31,flash:.19});},
};
vm.createContext(context);
vm.runInContext(slice('const faceAnchors=','function renderStoryCastActor')
  +slice('const styleData=','const styleKeys=')
  +slice('const techniques=','function press(')
  +slice('function makeActor(','function showDialogue(')
  +slice('function moveActor(','function moveIntent(')
  +slice('function knockback(','function chainHits('),context);
const standing=context.actorMotion(hero,true);
context.clock=.52;
assert.notEqual(context.actorMotion(hero,true).chest,standing.chest);
hero.phase=1.6;
hero.paceAnim=.9;
assert(Math.abs(context.actorMotion(hero,true).headNod)>.07);
hero.paceAnim=0;hero.phase=0;
hero.pose='windup';hero.time=.001;
assert(context.actorMotion(hero,true).drive<-.5);
hero.pose='strike';hero.time=.075;
assert(context.actorMotion(hero,true).drive>.85);
hero.pose='rest';hero.flash=.28;hero.hitFacing=1;
assert(context.actorMotion(hero,true).lean<-.2);
hero.flash=0;
function checkThrow(style,hp){
  context.style=style;
  const actor=context.makeActor({id:1,x:25,y:0,hp});
  actor.carryTime=0;actor.held=true;
  for(let i=0;i<45;i++)context.setCarryPose(actor,1/120);
  const height=actor.carryLift;
  assert(Math.abs(context.throwPose(actor))>0);
  assert(context.actorMotion(actor,false).struggle!==0);
  actor.held=false;
  const before=actor.x;
  context.launchCaptive(actor);
  for(let i=0;i<180&&actor.throwAir;i++)context.knockback(actor,1/120);
  assert(!actor.throwAir&&actor.lift===0&&actor.downTime>.5);
  assert(Math.abs(context.throwPose(actor))>1.4);
  for(let i=0;i<180;i++)context.knockback(actor,1/120);
  assert.equal(actor.downTime,0);
  if(hp>1)assert.equal(context.throwPose(actor),0);
  return {height,distance:actor.x-before};
}
const regular=checkThrow('brawler',2),beast=checkThrow('beast',1);
assert(beast.height>100&&regular.height<25);
assert(beast.distance>regular.distance*1.35);
console.log('R35 syntax, untouched title/sprites/save key, breathing/gait/windup/hit, normal throw, beast throw, landing and getting up passed.');
console.log({regular,beast});
