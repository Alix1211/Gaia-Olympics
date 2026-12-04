const faceAnchors={
  'citizen-w5':{x:.568,y:.784},
  'citizen-w1':{x:.541,y:.919},
  'punks/denim-hoodie':{x:.624},
};
const grabMotion={
  normal:{height:20,reach:44,hold:.9,rise:.15,side:1080,depth:810,start:22,up:290,down:.58},
  beast:{height:140,reach:20,hold:1.2,rise:.31,side:1520,depth:1150,start:124,up:260,down:.82}
};
function smoothMotion(t){
  t=clamp(t,0,1);
  return t*t*(3-2*t);
}
function actorMotion(actor,player){
  const walk=actor.held||actor.stunned>0||actor.throwAir||actor.downTime>0?0:actor.paceAnim;
  const beat=actor.phase;
  const wave=Math.sin(beat)*walk;
  const breath=Math.sin(clock*2.75+actor.id*1.618);
  const move=player?techniques[actor.technique]:null;
  const tempo=player?styleData[style].tempo:1;
  const duration=actor.pose==='windup'?(move?move.windup*tempo:actor.windup):
    actor.pose==='strike'?(move?move.release*tempo:.13):(move?(actor.combo===3?.21:move.recover)*tempo:.42);
  const progress=1-clamp(actor.time/(duration||.2),0,1);
  let drive=0;
  if(actor.pose==='windup')drive=-.58*smoothMotion(progress);
  if(actor.pose==='strike')drive=1-.38*smoothMotion(progress);
  if(actor.pose==='recover')drive=.62*(1-smoothMotion(progress));
  const flinch=clamp(actor.flash/(player?.28:.19),0,1);
  const recoil=-(actor.hitFacing??1)*flinch;
  const struggle=actor.held?Math.sin(clock*33+actor.id):0;
  const release=clamp((actor.throwFollow??0)/.29,0,1);
  if(release)drive=.94*release;
  return {
    wave, drive, struggle,
    bob:-Math.abs(wave)*(3.2+walk*3)-breath*1.35-Math.abs(recoil)*5,
    chest:1+breath*.017+(actor.pose==='windup'?drive*.027:0),
    lean:wave*.09+drive*.28+recoil*.29+struggle*.11,
    headNod:Math.sin(beat-.6)*walk*(.086+walk*.085)+drive*.13+recoil*.22+struggle*.12,
    headDrop:Math.cos(beat*2-.5)*walk*2.1+recoil*3,
    shift:drive*(player&&actor.combo===3?22:13)+recoil*13
  };
}
function throwPose(actor){
  if(actor.held)return actor.carryAngle??0;
  if(actor.throwAir){
    return actor.throwSign*(.25+1.17*smoothMotion(actor.throwTime/(actor.throwDuration||.5)));
  }
  if(actor.downTime>0){
    const stand=actor.hp>0?smoothMotion(actor.downTime/.24):1;
    return actor.throwSign*1.48*stand;
  }
  if(actor.hp===0)return (actor.hitFacing??1)*1.25;
  return actor.lift>0?.26*(actor.hitFacing??1):0;
}
function setCarryPose(captive,dt){
  const move=style==='beast'?grabMotion.beast:grabMotion.normal;
  captive.carryTime+=dt;
  const lift=smoothMotion(captive.carryTime/move.rise);
  const x=hero.x+hero.aimX*move.reach,y=hero.y+hero.aimY*move.reach-6;
  if(walkable(x,y)){captive.x=x;captive.y=y;}
  captive.face=-hero.face;
  captive.carryLift=move.height*lift+Math.sin(clock*24)*lift*3;
  captive.carryAngle=(style==='beast'?1.35:.18)*lift;
}
function launchCaptive(captive){
  const beast=style==='beast',move=beast?grabMotion.beast:grabMotion.normal;
  damage(captive,1,hero.aimX*move.side,hero.aimY*move.depth,new Set([captive.id]));
  captive.lift=Math.max(beast?36:move.start,captive.carryLift??0);
  captive.liftVelocity=move.up;
  captive.throwAir=true;
  captive.throwTime=0;
  captive.throwDuration=(move.up+Math.sqrt(move.up**2+2120*captive.lift))/1060;
  captive.throwSign=hero.face*captive.face;
  captive.downDuration=move.down;
  captive.downTime=0;
  hero.throwFollow=.29;
  hero.throwOverhead=beast;
}
function landThrownActor(actor){
  actor.throwAir=false;
  actor.downTime=actor.downDuration;
  actor.vx*=.18;actor.vy*=.18;
  actor.paceAnim=0;
  sparks(actor.x,actor.y-8,actor.throwSign*actor.face,true);
  shake=Math.max(shake,actor.downDuration>.7?11:6);
}
