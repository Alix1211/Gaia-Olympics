from pathlib import Path
import sys

from chapter_presentation import update_chapter_presentation


def replace_once(source, old, new):
    if source.count(old) != 1:
        raise ValueError(f"Expected one R60 match for {old[:80]!r}")
    return source.replace(old, new, 1)


def update_rush_extreme(source):
    edits = [
        (
            "    const target=currentCloseExtremeTarget();",
            "    if(guard||hero.stunned>0)return null;\n"
            "    const target=currentCloseExtremeTarget();",
        ),
        (
            "  if(hero.streetProp){\n    const throwProp=action",
            "  if(action==='extreme'&&style==='rush'){\n"
            "    wakeAudio();extreme();return;\n"
            "  }\n"
            "  if(hero.streetProp){\n    const throwProp=action",
        ),
        (
            "  if(hero.evadeTime>0){\n"
            "    if(style==='rush'&&enemy.hp>0)closeExtremeChance={target:enemy,until:clock+.76};\n"
            "    return;\n"
            "  }",
            "  if(hero.evadeTime>0)return;",
        ),
        (
            "  closeExtremeChance=null;extremeCut=null;",
            "  extremeCut=null;",
        ),
        (
            "let closeExtremeChance=null,extremeCut=null;",
            "let extremeCut=null;",
        ),
        (
            """  const chance=closeExtremeChance;
  if(!fight||style!=='rush'||!chance||clock>chance.until||!rivals.includes(chance.target))return null;
  const target=chance.target;
  if(target.hp<=0||target.held||target.healTime>0||Math.hypot(target.x-hero.x,target.y-hero.y)>165)return null;
  return propPathClear(hero.x,hero.y,target.x,target.y)?target:null;""",
            """  let nearest=null;
  let nearestDistance=165;
  for(const target of rivals){
    if(target.hp<=0||target.held||target.healTime>0)continue;
    const distance=Math.hypot(target.x-hero.x,target.y-hero.y);
    if(distance>nearestDistance||(nearest&&distance===nearestDistance))continue;
    if(!propPathClear(hero.x,hero.y,target.x,target.y))continue;
    nearest=target;
    nearestDistance=distance;
  }
  return nearest;""",
        ),
        (
            "  closeExtremeChance=null;\n  if(move.key==='beast')",
            "  if(move.key==='rush')hero.evadeTime=0;\n  if(move.key==='beast')",
        ),
        (
            "보스의 공격을 피한 뒤 밀착의 극 명중 시 해금",
            "가까운 보스에게 밀착의 극 명중 시 해금",
        ),
    ]
    for old, new in edits:
        source = replace_once(source, old, new)
    return source


def update_vibration(source):
    source = replace_once(
        source,
        "gameVibrate(18);playSample(kindOfImpact(),.72);",
        "gameVibrate(heavy?18:80);playSample(kindOfImpact(),.72);",
    )
    source = replace_once(source, "function gameVibrate(pattern){\n  if(pattern===0||preferences.vibration){try{navigator.vibrate?.(pattern);}catch{}}\n}", "const nativeHaptics=window.GaiaHaptics;\nconst vibrationAvailable=nativeHaptics\n  ? nativeHaptics.isAvailable()\n  : typeof navigator.vibrate==='function';\nfunction gameVibrate(pattern){\n  if(!vibrationAvailable||(pattern!==0&&!preferences.vibration))return;\n  try{\n    if(nativeHaptics)nativeHaptics.play(String(pattern));\n    else navigator.vibrate(pattern);\n  }catch{}\n}")
    return replace_once(
        source,
        "vibToggle.disabled=typeof navigator.vibrate!=='function';",
        "vibToggle.disabled=!vibrationAvailable;",
    )


def update_play_controls(source):
    edits = [
        (
            "  if(player)ellipse(a.x,a.y+4,23,4,'#ffdd8f92');\n",
            "",
        ),
        (
            "  hero.flash=Math.max(0,hero.flash-dt);\n  const held=hero.streetProp;",
            "  hero.flash=Math.max(0,hero.flash-dt);\n  const [x,y]=moveIntent();\n  const pace=hero.pace*styleData[style].speed*(1+accessoryBonus('speed'));\n  const walkX=x*pace,walkY=y*pace*.86;\n  const held=hero.streetProp;",
        ),
        (
            "    if(held.windup||held.flash>0){\n      hero.paceAnim=0;",
            "    if(held.windup||held.flash>0){\n      moveActor(hero,walkX*.62,walkY*.62,dt);",
        ),
        (
            "  const [x,y]=moveIntent();\n  if(hero.pose==='rest'){\n    if(consumeIntent())return;\n    faceInput();\n    moveActor(hero,x*hero.pace*styleData[style].speed*(1+accessoryBonus('speed'))*(hero.alt>0?.89:1),y*hero.pace*styleData[style].speed*(1+accessoryBonus('speed'))*.86*(hero.alt>0?.74:1),dt);\n    return;\n  }\n  hero.paceAnim=0;\n  if(hero.alt>0)moveActor(hero,x*hero.pace*.45,y*hero.pace*.33,dt);",
            "  if(hero.pose==='rest'){\n    if(consumeIntent())return;\n    faceInput();\n    moveActor(hero,walkX*(hero.alt>0?.89:1),walkY*(hero.alt>0?.74:1),dt);\n    return;\n  }\n  if(hero.alt>0)moveActor(hero,x*hero.pace*.45,y*hero.pace*.33,dt);\n  else moveActor(hero,walkX*.62,walkY*.62,dt);",
        ),
        (
            "if(hero.strikeQueue.length<2)hero.strikeQueue.push({action,until:clock+1.35});",
            "if(hero.strikeQueue.length<3)hero.strikeQueue.push({action,until:clock+1.8});",
        ),
        (
            "  selectedAbility??=['body',Math.min(progress.body,ringCosts.length-1)];",
            "  selectedAbility??=['tech',Math.min(progress.tech,techniqueUnlocks.length-1)];",
        ),
        (
            "    if(tree.key==='tech'&&techniqueUnlocks[index]){\n      for(const [input,name] of techniqueUnlocks[index]){",
            "    if(tree.key==='tech'&&techniqueUnlocks[index]){\n      const availability=acquired?'사용 가능':ringChapters[index]+'장부터 · '+cost+' PP로 습득';\n      effect.append(menuElement('small',availability,'menuKicker'));\n      for(const [input,name] of techniqueUnlocks[index]){",
        ),
        (
            "[['점프 → 주먹','바디 스플래쉬'],['점프 → 발','날라차기 · 정타 다운']]",
            "[['점프 후 공중에서 주먹','바디 스플래쉬'],['점프 후 공중에서 발','날라차기 정타 시 다운']]",
        ),
        (
            "index>rank?'이전 단계 필요':cost+' PP로 습득';",
            "index>rank?'이전 단계 필요':skillPoints()<cost?cost+' PP 필요':cost+' PP로 습득';",
        ),
        (
            "function phoneKey(event){",
            "window.gaiaHandleBack=()=>{\n  if(!phoneModal.hidden){\n    if(!settingsBox.hidden)settingsOpen(false);\n    else phoneClose.onclick();\n  }else if(!panel.hidden)closePanel();\n  else if(!cityMap.hidden)setMap(false);\n  else if(titleScreen.hidden&&art&&!dialogue&&!result&&!chase&&!extremeCut)openPanel('status');\n};\nfunction phoneKey(event){",
        ),
    ]
    for old, new in edits:
        source = replace_once(source, old, new)
    return source


def fix_technique_purchase_layout(source):
    css = """
/* Keep the purchase action visible when the technique list fills its card. */
#panel .abilityDetail:has(> .abilityEffect > .techniqueUnlock){
  justify-content:flex-start;padding-top:2.15cqw;padding-bottom:2.55cqw;gap:.42cqw;
}
#panel .abilityDetail:has(> .abilityEffect > .techniqueUnlock) > .menuKicker,
#panel .abilityDetail:has(> .abilityEffect > .techniqueUnlock) > h3{flex:0 0 auto}
#panel .abilityDetail:has(> .abilityEffect > .techniqueUnlock) > h3{min-height:3.25cqw;padding-block:.36cqw}
#panel .abilityDetail:has(> .abilityEffect > .techniqueUnlock) > .abilityEffect{
  flex:1 1 auto;min-height:0;overflow-y:auto;overscroll-behavior:contain;touch-action:pan-y;align-content:start;gap:.28cqw;
}
#panel .abilityDetail:has(> .abilityEffect > .techniqueUnlock) > .abilityEffect > div{padding-block:.3cqw;line-height:1.2}
#panel .abilityDetail:has(> .abilityEffect > .techniqueUnlock) > .abilityEffect > .menuKicker{padding-block:.25cqw}
#panel .abilityDetail:has(> .abilityEffect > .techniqueUnlock) > .purchase{
  flex:0 0 auto;align-self:center;margin-top:.12cqw;min-height:30px;height:max(30px,3.65cqw);
}
"""
    return replace_once(source, "</style>", css + "\n</style>")


if __name__ == "__main__":
    game_path = Path(sys.argv[1])
    source = update_rush_extreme(game_path.read_text(encoding="utf-8"))
    source = update_vibration(source)
    source = update_play_controls(source)
    source = fix_technique_purchase_layout(source)
    game_path.write_text(update_chapter_presentation(source), encoding="utf-8")
