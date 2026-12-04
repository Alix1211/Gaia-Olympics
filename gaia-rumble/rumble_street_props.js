const propTypes={
  6:{name:'자전거',reach:154,depth:80,power:1.45,flight:660},
  8:{name:'자전거',reach:154,depth:80,power:1.45,flight:660},
  9:{name:'자전거',reach:154,depth:80,power:1.45,flight:660},
  7:{name:'입간판',reach:131,depth:65,power:1.2,flight:710},
  10:{name:'입간판',reach:131,depth:65,power:1.2,flight:710},
  11:{name:'화분',reach:108,depth:60,power:1.3,flight:580}
};
let spentStreetProps=new WeakSet();
let propFlights=[];
const streetPropHint=document.getElementById('streetPropHint');
function propPathClear(x,y,targetX,targetY){
  const dx=targetX-x,dy=targetY-y;
  const segments=Math.ceil(Math.hypot(dx,dy)/18);
  for(let i=1;i<segments;i++){
    if(!walkable(x+dx*i/segments,y+dy*i/segments,3))return false;
  }
  return true;
}
function nearbyProp(){
  let closest=null,distance=84;
  for(const prop of streetscape){
    if(!propTypes[prop.kind]||!streetscapeSprites[prop.kind]||spentStreetProps.has(prop))continue;
    const gap=Math.hypot(prop.x-hero.x,prop.y-hero.y);
    if(gap<distance&&propPathClear(hero.x,hero.y,prop.x,prop.y)){
      closest=prop;distance=gap;
    }
  }
  return closest;
}
function updatePropHint(){
  const usable=art&&!dialogue&&!result&&panel.hidden&&cityMap.hidden&&!hero.grabbed;
  const held=hero.streetProp,near=usable&&!held?nearbyProp():null;
  const text=usable&&held?propTypes[held.prop.kind].name+' · '+(held.swings<2?'휘두르기 '+held.swings+'/2':'공격으로 던지기'):
    near?'잡기 · '+propTypes[near.kind].name:'';
  if(streetPropHint.textContent!==text)streetPropHint.textContent=text;
  streetPropHint.hidden=!text;
  el.attack.setAttribute('aria-label',held?(held.swings<2?'소품 휘두르기':'소품 던지기'):'공격');
  el.grab.setAttribute('aria-label',hero.grabbed?'적 던지기':near?'집기: '+propTypes[near.kind].name:'잡기');
}
function grabStreetProp(prop){
  spentStreetProps.add(prop);
  hero.streetProp={prop,swings:0,lift:0,flash:0};
  hero.pose='recover';hero.time=.15;
  blip(192,.035,.08);
}
function swingStreetProp(){
  const held=hero.streetProp;
  faceInput();
  if(held.swings===2){
    throwStreetProp(held);
    return;
  }
  held.swings++;
  hero.technique='attack';hero.combo=0;hero.comboTime=0;
  hero.pose='windup';hero.time=.14;
  held.windup=true;
  blip(136,.045,.15);
}
function propTargetsAt(x,y,test){
  if(!fight){
    const group=fieldGroups.find(group=>group.visible&&group.members.some(target=>test(target)&&propPathClear(x,y,target.x,target.y)));
    if(group)beginFieldFight(group);
  }
  return rivals.filter(target=>target.hp>0&&!target.held&&test(target)&&propPathClear(x,y,target.x,target.y));
}
function resolvePropSwing(held){
  const spec=propTypes[held.prop.kind];
  const targets=propTargetsAt(hero.x,hero.y,target=>inFront(target,spec.reach,spec.depth));
  const contacts=new Set(targets.map(target=>target.id));
  for(const target of targets){
    damage(target,spec.power+progress.body*.18,hero.aimX*460,hero.aimY*360,contacts);
  }
  if(targets.length){freeze=.055;shake=Math.max(shake,8);}
  blip(targets.length?99:164,.07,.13);
}
function throwStreetProp(held){
  const spec=propTypes[held.prop.kind];
  propFlights.push({prop:held.prop,x:hero.x,y:hero.y,
    vx:hero.aimX*spec.flight,vy:hero.aimY*spec.flight*.84,
    spin:hero.face,age:0,air:.52,hit:false});
  hero.streetProp=null;
  hero.throwFollow=.29;hero.throwOverhead=false;
  hero.pose='recover';hero.time=.29;
  blip(148,.06,.17);
}
function advancePropFlights(dt){
  for(const shot of propFlights){
    if(shot.done)continue;
    shot.age+=dt;
    const x=shot.x+shot.vx*dt,y=shot.y+shot.vy*dt;
    const height=propFlightHeight(shot);
    if(walkable(x,y,3)){
      shot.x=x;shot.y=y;
      if(!shot.hit&&shot.age>=.045){
        const radius=shot.prop.w*.28+23;
        const targets=propTargetsAt(x,y,target=>Math.hypot(x-target.x,y-target.y)<radius);
        if(targets.length){
          const spec=propTypes[shot.prop.kind];
          const contacts=new Set(targets.map(target=>target.id));
          for(const target of targets)damage(target,spec.power+.55,shot.vx*.72,shot.vy*.72,contacts);
          shot.hit=true;shot.vx*=.38;shot.vy*=.38;
          shot.impactAge=shot.age;shot.impactHeight=height;
          shot.air=Math.min(shot.air,shot.age+.12);
          shake=Math.max(shake,11);freeze=Math.max(freeze,.05);
          blip(91,.08,.14);
        }
      }
    }else if(shot.age>.045){
      shot.done=true;
      sparks(shot.x,shot.y-height,shot.spin,true);
    }
    if(!shot.done&&shot.age>=shot.air){
      shot.done=true;
      sparks(shot.x,shot.y-5,shot.spin,true);
      blip(shot.prop.kind===11?220:94,.06,.12);
    }
  }
  propFlights=propFlights.filter(shot=>!shot.done);
}
function propFlightHeight(shot){
  if(shot.hit){
    const fall=clamp((shot.age-shot.impactAge)/Math.max(.001,shot.air-shot.impactAge),0,1);
    return shot.impactHeight*(1-fall);
  }
  const t=clamp(shot.age/.52,0,1);
  return (1-t)*(61+210*t);
}
function drawPropArt(prop,x,y,angle){
  const sprite=streetscapeSprites[prop.kind];
  if(sprite)part(sprite.image,x,y,prop.h*sprite.ratio,prop.h,angle);
}
function drawPropFlight(shot){
  const height=propFlightHeight(shot);
  ellipse(shot.x,shot.y,shot.prop.w*.32,5,'#21172960');
  drawPropArt(shot.prop,shot.x,shot.y-height,shot.spin*shot.age*13);
}
function drawHeldProp(actor){
  const held=actor.streetProp;
  const raised=smoothMotion(held.lift/.15);
  const turn=held.flash>0?Math.sin((1-held.flash/.2)*Math.PI):0;
  const reverse=held.swings===2?-1:1;
  const preparation=held.windup?smoothMotion(1-actor.time/.14):0;
  const angle=-.17+reverse*(turn*1.7-preparation*.86);
  const handX=actor.face*(30+turn*40-preparation*18);
  const handY=-27-raised*43+turn*22;
  drawPropArt(held.prop,actor.x+handX,actor.y+handY,actor.face*angle);
}
