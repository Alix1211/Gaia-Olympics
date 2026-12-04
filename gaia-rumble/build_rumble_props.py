from pathlib import Path

root = Path(__file__).parent
game = (root / "GAIA_RUMBLE_CITY_R35_CHARACTER_MOTION.html").read_text()


def change(old, new):
    global game
    assert game.count(old) == 1, old[:120]
    game = game.replace(old, new, 1)


change("<title>GAIA RUMBLE R35</title>", "<title>GAIA RUMBLE R36</title>")
change("</style>", """
#streetPropHint{position:absolute;right:var(--edge);bottom:calc(var(--edge) + var(--key)*2 + var(--gap)*2);
  z-index:2;color:#fff0df;font-size:var(--small);padding:.5em 1em;text-align:center;pointer-events:none;
  background:var(--tab) center/100% 100% no-repeat;white-space:nowrap}
#interact:not([hidden])~#streetPropHint{transform:translateY(-125%)}
</style>""")
change('<div id="loading" role="status">', '<output id="streetPropHint" hidden></output>\n<div id="loading" role="status">')
change("function faceInput(){", (root / "rumble_street_props.js").read_text() + "\nfunction faceInput(){")
change("  for(const p of streetscape){\n    const span=", "  for(const p of streetscape){\n    if(spentStreetProps.has(p))continue;\n    const span=")
change("  sorted.push(...[hero,...rivals].map(a=>({y:a.y,a})));",
       "  sorted.push(...[hero,...rivals].map(a=>({y:a.y,a})));\n  for(const shot of propFlights)sorted.push({y:shot.y,shot});")
change("    }else if(entry.p){\n      drawStreetObject(entry.p);",
       "    }else if(entry.shot){\n      drawPropFlight(entry.shot);\n    }else if(entry.p){\n      drawStreetObject(entry.p);")
change("      renderActor(entry.a);", "      renderActor(entry.a);\n      if(entry.a.streetProp)drawHeldProp(entry.a);")
change("function reset(){\n  leaveStoryCast();", "function reset(){\n  spentStreetProps=new WeakSet();propFlights=[];\n  leaveStoryCast();")
change("function travelDistrict(exit){", "function travelDistrict(exit){\n  propFlights=[];")
change("  if(guard||hero.grabbed||hero.alt>0||hero.pose!=='rest')return;",
       "  if(guard||hero.grabbed||hero.streetProp||hero.alt>0||hero.pose!=='rest')return;")
change("guard=!!(active&&fight&&!dialogue&&panel.hidden&&!result);",
       "guard=!!(active&&fight&&!dialogue&&panel.hidden&&!result&&!hero.streetProp);")
change("  if(!fight&&(action==='attack'||action==='kick')&&!nearestPoint()){",
       """  if(hero.streetProp){
    if(action==='attack'){hero.intent='attack';hero.buffer=.38;wakeAudio();}
    return;
  }
  if(!fight&&(action==='attack'||action==='kick')&&!nearestPoint()){""")
change("  if(!target){hero.pose='recover';hero.time=.18;return;}",
       """  if(!target){
    const prop=nearbyProp();
    if(prop){grabStreetProp(prop);return;}
    hero.pose='recover';hero.time=.18;return;
  }""")
change("  releaseGrab();hero.heat=Math.min(heatCap(),hero.heat+25);", """
  releaseGrab();
  if(hero.streetProp){
    if(hero.streetProp.windup)hero.streetProp.swings--;
    hero.streetProp.windup=false;hero.streetProp.flash=0;
  }
  hero.heat=Math.min(heatCap(),hero.heat+25);""".strip("\n"))
change("  hero.flash=Math.max(0,hero.flash-dt);\n  if(hero.grabbed){", """  hero.flash=Math.max(0,hero.flash-dt);
  const held=hero.streetProp;
  if(held){
    held.lift=Math.min(.15,held.lift+dt);
    held.flash=Math.max(0,held.flash-dt);
    if(held.windup||held.flash>0){
      hero.paceAnim=0;
      hero.time-=dt;
      if(held.windup&&hero.time<=0){
        held.windup=false;held.flash=.2;
        hero.pose='strike';hero.time=.2;
        resolvePropSwing(held);
      }
      return;
    }
    if(hero.pose==='strike'){hero.pose='rest';hero.time=0;}
    if(hero.pose==='rest'&&hero.buffer>0&&hero.intent==='attack'){
      hero.buffer=0;hero.intent=null;
      swingStreetProp();return;
    }
  }
  if(hero.grabbed){""")
change("    updateFieldGroups(dt,!!art&&!fight);", "    advancePropFlights(dt);\n    updateFieldGroups(dt,!!art&&!fight);")
change("  updateStreet();drawNav();", "  updateStreet();updatePropHint();drawNav();")
change("  const fist=hold?35:launch*", "  const fist=a.streetProp?31+launch*23:hold?35:launch*")
change("bob-wave*11+struggle*14-raise*111-launch*7",
       "bob-wave*11+struggle*14-raise*111-launch*7-(a.streetProp?30:0)")
change("bob-wave*7-struggle*11-raise*117-(kicking?kickArc*16:launch*18)",
       "bob-wave*7-struggle*11-raise*117-(kicking?kickArc*16:launch*18)-(a.streetProp?29:0)")

(root / "GAIA_RUMBLE_CITY_R36_THROWABLE_PROPS.html").write_text(game)
