from pathlib import Path
import sys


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


if __name__ == "__main__":
    game_path = Path(sys.argv[1])
    source = update_rush_extreme(game_path.read_text(encoding="utf-8"))
    game_path.write_text(update_vibration(source), encoding="utf-8")
