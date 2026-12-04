from pathlib import Path

root = Path(__file__).parent
game = (root / "GAIA_RUMBLE_CITY_R34_MAIN_SCREEN.html").read_text()


def change(old, new):
    global game
    assert game.count(old) == 1, old[:120]
    game = game.replace(old, new, 1)


change("<title>GAIA RUMBLE R34</title>", "<title>GAIA RUMBLE R35</title>")
change("function renderStoryCastActor(actor){", (root / "rumble_motion.js").read_text() + """
function renderStoryCastActor(actor){
  const motion=actorMotion(actor,false);""")
change("    part(look.images[id],p.x*scale,(p.y-ground)*scale,p.width*scale,p.height*scale,0,p.anchorX,p.anchorY);", """
    const foot=id.startsWith('shoe-'),head=id==='head',hand=id.startsWith('hand-');
    const swing=motion.wave*(id.endsWith('left')?-1:1);
    const dx=foot?swing*10:hand?-swing*8:motion.shift;
    const dy=foot?-Math.max(0,swing)*6:motion.bob+(head?motion.headDrop:0);
    const angle=head?motion.headNod:foot?swing*.18:motion.lean*.6;
    part(look.images[id],(p.x+dx)*scale,(p.y-ground+dy)*scale,p.width*scale,
      p.height*scale*(id==='torso'?motion.chest:1),angle,p.anchorX,p.anchorY);""".strip("\n"))
change("if(a.hp===0&&a.stunned===0&&Math.abs(a.vx)<18&&a.lift===0)return;",
       "if(a.hp===0&&a.stunned===0&&Math.abs(a.vx)<18&&a.lift===0&&!a.downTime)return;")
change("""  const wave=Math.sin(a.phase)*a.paceAnim;
  const launch=a.pose==='strike'?1:a.pose==='windup'?-.44:a.pose==='recover'?.3:0;""",
       "  const {wave,drive:launch,struggle,bob,chest,lean,headNod,headDrop,shift}=actorMotion(a,player);")
change("""  const pop=(player?a.alt:a.lift)+(a.hp===0?Math.min(12,Math.abs(a.vx)*.023):0);
  const seated=a.ambientPose==='seat';
  const bob=-Math.abs(wave)*4+(a.pose==='windup'?5:0);
  const lean=.07*wave+.22*launch+(kicking?.19:0);""", """
  const pop=player?a.alt:a.held?a.carryLift:a.lift;
  const seated=a.ambientPose==='seat';
  const hold=player&&a.grabbed;
  const overhead=player&&(hold&&style==='beast'||a.throwFollow>0&&a.throwOverhead);
  const raise=overhead?(hold?smoothMotion(a.grabbed.carryTime/grabMotion.beast.rise):a.throwFollow/.29):0;
  const fallen=throwPose(a);""".strip("\n"))
change("    const p={...calibratedRig[id],...adjusted};", """    const p={...calibratedRig[id],...adjusted};
    if(id==='torso'){
      const height=p.height;p.height*=chest;
      p.y-=((p.height-height)*(1-p.anchorY));
    }""")
change("  if(a.hp===0||a.lift>0)ctx.rotate((a.hp===0?.78:.36)*Math.sign(a.vx||a.face)*a.face);",
       "  if(fallen){ctx.translate(0,pop===0?Math.abs(fallen)*9:0);ctx.rotate(fallen);}")
start = game.index("  drawPiece(shoes.shoeL.image,")
end = game.index("  if(player){\n    const h=calibratedRig.head;", start)
game = game[:start] + """  const kickArc=kicking?Math.max(.5,launch):0;
  const fist=hold?35:launch*(player?(a.combo===3?52:44):Math.max(40,(a.reach??95)*.48));
  drawPiece(shoes.shoeL.image,'shoe-left',-wave*step+struggle*12,
    -Math.max(0,wave)*10-(airborne?15:0)-Math.abs(struggle)*19,wave*.23+struggle*.4,boot);
  if(!kicking)drawPiece(shoes.shoeR.image,'shoe-right',wave*step-struggle*14,
    -Math.max(0,-wave)*10-(airborne?20:0)-Math.abs(struggle)*13,-wave*.23-struggle*.32,boot);
  drawPiece(player?art.leadHandL:art.handL,'hand-left',wave*10+struggle*22+raise*16,
    bob-wave*11+struggle*14-raise*111-launch*7,-wave*.29+struggle*.5-raise*.45);
  const npcHead=player?{}:{
    width:Math.min(144,calibratedRig.head.height*head.image.width/head.image.height),
    anchorX:head.ax??.5,anchorY:head.ay??.9
  };
  const collar=player?0:clamp(((kit.torso.ax??.5)-.4976)*calibratedRig.torso.width,-12,12);
  drawPiece(head.image,'head',collar+shift+lean*10,bob+headDrop,headNod,npcHead);
  drawPiece(body,'torso',shift*.72,bob,lean);
  if(kicking)drawPiece(shoes.shoeR.image,'shoe-right',32+kickArc*52,
    -37-kickArc*(airborne?99:83),-.23-kickArc*.59,boot);
  if(a.pose==='strike'&&launch>.7&&!a.held){
    const halo=player?(a.combo===3||kicking?'#ffd487aa':'#fff1ac94'):'#ff9b7d70';
    const y=(calibratedRig.torso.y-ground+bob)*scale;
    const reach=kicking?80:36+fist*.52;
    line(ctx,[[reach*.42,y+15],[reach*.75,y+2],[reach,y-3]],halo,kicking?3.6:2.2);
  }
  drawPiece(player?art.leadHandR:art.handR,'hand-right',fist-wave*9-struggle*20,
    bob-wave*7-struggle*11-raise*117-(kicking?kickArc*16:launch*18),launch*.7+struggle*.46-raise*.5);
""" + game[end:]
change("          let ay=sprite.ay;", """          const anchor=faceAnchors[key.slice(5)];
          const ax=anchor?.x??sprite.ax;
          let ay=sprite.ay;""")
change("          if(key.startsWith('head/')&&key!=='head/kazuha'){",
       "          if(key.startsWith('head/')&&key!=='head/kazuha'&&anchor?.y===undefined){")
change("const x=(sprite.ax??.5)*cut.width;", "const x=(ax??.5)*cut.width;")
change("resolve([key,{...sprite,image,sdImage,ay}]);", "resolve([key,{...sprite,image,sdImage,ax,ay:anchor?.y??ay}]);")
change("contacts:null, held:false, lift:0,liftVelocity:0", "contacts:null, held:false, lift:0,liftVelocity:0,carryLift:0,throwAir:false,downTime:0")
change("a.lift=a.liftVelocity=0;});", "a.lift=a.liftVelocity=0;a.throwAir=false;a.downTime=0;a.carryLift=0;});")
change("  actor.paceAnim=Math.min(1,Math.hypot(dx,dy)/(actor===hero?290:125));\n  actor.phase+=Math.hypot(dx,dy)*dt*.055;", """  const speed=Math.hypot(actor.x-startX,actor.y-startY)/dt;
  const amount=Math.min(1,speed/(actor===hero?290:125));
  actor.paceAnim+=(amount-actor.paceAnim)*Math.min(1,dt*17);
  actor.phase+=speed*dt*.055;""")
change("function moveActor(actor,dx,dy,dt){", "function moveActor(actor,dx,dy,dt){\n  const startX=actor.x,startY=actor.y;")
change("""    damage(captive,1,hero.aimX*1080,hero.aimY*810,new Set([captive.id]));
    captive.lift=22;captive.liftVelocity=290;""", "    launchCaptive(captive);")
change("r.hp>0&&!r.held&&r.lift<15&&", "r.hp>0&&!r.held&&!r.throwAir&&!r.downTime&&r.lift<15&&")
change("target.held=true;hero.grabbed=target;hero.hold=.9;", """target.held=true;hero.grabbed=target;
  const motion=style==='beast'?grabMotion.beast:grabMotion.normal;
  target.carryTime=0;target.carryLift=0;target.carryAngle=0;hero.hold=motion.hold;
  setCarryPose(target,0);""")
change("  captive.held=false;hero.grabbed=null;", """  captive.held=false;
  captive.lift=Math.max(captive.lift,captive.carryLift??0);
  hero.grabbed=null;""")
change("rival.flash=.19;rival.stunned", "rival.hitFacing=Math.sign(dx||rival.face)*rival.face;\n  rival.flash=.19;rival.stunned")
change("hero.flash=.28;hero.stunned", "hero.hitFacing=enemy.face*hero.face;hero.flash=.28;hero.stunned")
change("  if(actor.lift>0||actor.liftVelocity>0){", """  actor.downTime=Math.max(0,actor.downTime-dt);
  if(actor.throwAir)actor.throwTime+=dt;
  if(actor.lift>0||actor.liftVelocity>0){""")
change("    if(actor.lift===0)actor.liftVelocity=0;", """    if(actor.lift===0){
      actor.liftVelocity=0;
      if(actor.throwAir)landThrownActor(actor);
    }""")
change("  actor.vx*=Math.exp(-3.6*dt);actor.vy*=Math.exp(-3.8*dt);", """  const drag=actor.throwAir?4.2:actor.downTime>0?9:3.6;
  actor.vx*=Math.exp(-drag*dt);actor.vy*=Math.exp(-(drag+.2)*dt);""")
change("  hero.buffer=Math.max(0,hero.buffer-dt);", "  hero.throwFollow=Math.max(0,(hero.throwFollow??0)-dt);\n  hero.buffer=Math.max(0,hero.buffer-dt);")
change("hero.intent=action;hero.buffer=.24;", "hero.intent=action;hero.buffer=hero.grabbed?.4:.24;")
change("""    if(consumeIntent())return;
    hero.hold-=dt;
    const captive=hero.grabbed;
    const x=hero.x+hero.aimX*44,y=hero.y+hero.aimY*44-6;
    if(walkable(x,y)){captive.x=x;captive.y=y;}captive.face=-hero.face;""", """    const captive=hero.grabbed;
    const rise=style==='beast'?grabMotion.beast.rise:grabMotion.normal.rise;
    if(captive.carryTime>=rise*.82&&consumeIntent())return;
    hero.hold-=dt;
    setCarryPose(captive,dt);""")
change("  if(bossRecovery(rival,dt)){rival.paceAnim=0;return;}\n  if(rival.held){rival.paceAnim=0;return;}",
       "  if(rival.held){rival.paceAnim=0;return;}\n  if(rival.throwAir||rival.downTime>0){knockback(rival,dt);return;}\n  if(bossRecovery(rival,dt)){rival.paceAnim=0;return;}")
change("else if(rivals.every(rival=>rival.hp<=0))settleFight();",
       "else if(rivals.every(rival=>rival.hp<=0&&!rival.throwAir&&rival.downTime<=.28))settleFight();")

(root / "GAIA_RUMBLE_CITY_R35_CHARACTER_MOTION.html").write_text(game)
