from pathlib import Path
import re

root = Path(__file__).parent
game = (root / "GAIA_RUMBLE_CITY_R39_LARGER_MINIMAP.html").read_text()


def edit(old, new):
    global game
    assert game.count(old) == 1, old[:120]
    game = game.replace(old, new, 1)


edit("<title>GAIA RUMBLE R39</title>", "<title>GAIA RUMBLE R40</title>")
edit('  <div class="hud-kicker" id="chapterName">1장</div>\n  <h1 id="districtName">남쪽 입구 상권</h1>\n', "")
edit('    <div class="status-foot"><output id="wallet"></output><output id="remaining"></output></div>\n    <progress id="xp" aria-label="다음 PP까지의 경험치" max="1000" value="0"></progress>',
     '''    <progress id="xp" aria-label="다음 능력 포인트까지의 경험치" max="1000" value="0"></progress>
    <div class="status-foot"><output id="wallet"></output><output id="remaining"></output></div>
    <button id="statusMenu" type="button" aria-label="상태·능력·소지품 메뉴 열기" aria-haspopup="dialog"></button>''')
edit('    <div class="gauge-line heat"', '    <div class="gauge-line heat"')
edit('<div id="utility"><button type="button" id="style" aria-label="전투 스타일 전환">불한당</button><button type="button" id="statusMenu" aria-label="상태·능력·소지품 메뉴">메뉴</button></div>',
     '<button type="button" id="style" aria-label="전투 스타일 전환">불한당</button>')
edit('  <button id="fullscreen" type="button" aria-label="전체화면" aria-pressed="false" title="전체화면">⛶</button>\n</div>',
     '</div>\n<button id="fullscreen" type="button" aria-label="전체화면" aria-pressed="false" title="전체화면">⛶</button>')
edit('<output id="streetPropHint" hidden></output>\n', '')
game = re.sub(r'#streetPropHint\{[^}]*\}\n#interact:not\(\[hidden\]\)~#streetPropHint\{[^}]*\}\n', '', game)
game = game.replace('#streetPropHint,#interact{', '#interact{')
edit("      if(art&&entry.a!==hero&&!entry.a.passerby&&!entry.field)warning(entry.a);\n", "")
start = game.index("function warning(r){")
end = game.index("function renderActor(a){", start)
game = game[:start] + game[end:]
edit("const districtNameLabel=document.getElementById('districtName');\nconst chapterNameLabel=document.getElementById('chapterName');\nfunction showCurrentDistrict(){\n  districtNameLabel.textContent=districtNames[activeDistrict];\n  chapterNameLabel.textContent=progress.chapter+'장';\n}\n", "")
edit("  showCurrentDistrict();\n", "")
edit("progress.district=activeDistrict;persist();showCurrentDistrict();", "progress.district=activeDistrict;persist();")
edit("+' · '+points+' PP';", "+'  ·  능력 포인트 '+points;")
edit("if(!dialogue&&!result&&art)openPanel('status');", "if(!dialogue&&!result&&art&&cityMap.hidden&&panel.hidden)openPanel('status');")
edit("const streetPropHint=document.getElementById('streetPropHint');\n", "")
edit("function updatePropHint(){", "function updatePropControls(){")
start = game.index("  const text=usable&&held?")
end = game.index("  el.attack.setAttribute", start)
game = game[:start] + game[end:]
edit("updateStreet();updatePropHint();drawNav();", "updateStreet();updatePropControls();drawNav();")
edit("</style>", """
.hud{inset:1.35cqw auto auto var(--edge);width:clamp(150px,23cqw,380px)}
.hud .status{position:relative;display:grid;grid-template-rows:auto auto auto auto;gap:.42cqw;
  background:none;padding:0;box-shadow:none;border:0;text-shadow:0 1px 3px #170a16}
.hud .gauge-line{grid-template-columns:1fr 3.4em;gap:.35em}
#hpLabel,#heatLabel{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}
.hud .life{height:clamp(4px,.58cqw,10px)}
.hud #xp{grid-row:2;display:block;height:clamp(3px,.33cqw,6px);margin:0;width:calc(100% - 3.8em)}
.hud .status-foot{grid-row:3;margin:0;justify-content:space-between;gap:.4em}
.hud #wallet{display:block;margin:0;font-size:var(--small)}
.hud .heat{grid-row:4;margin:0}
.hud #heat{height:clamp(3px,.43cqw,8px)}
#statusMenu{position:absolute;inset:0;width:100%;min-height:32px;padding:0;pointer-events:auto;
  background:none;border:0;cursor:pointer;touch-action:manipulation}
.joy{bottom:var(--edge)}
#style{
  position:absolute;z-index:2;right:var(--edge);
  bottom:calc(var(--edge) + 2 * clamp(40px,5.9cqw,106px) + max(7px,1.1cqw) + 1.05cqw);
  min-width:max(68px,8.3cqw);min-height:max(29px,3cqw);padding:.25em .8em;
  background:var(--tab) center/100% 100% no-repeat;border:0!important;
  font-size:var(--small);color:var(--style,#ffdfb9);white-space:nowrap
}
#interact{bottom:calc(var(--edge) + 2 * clamp(40px,5.9cqw,106px) + max(7px,1.1cqw) + max(29px,3cqw) + 1.85cqw)}
.access{top:1.35cqw;right:var(--edge)}
#mapToggle{width:clamp(97px,17.4cqw,345px)}
#mapToggle span{font-size:clamp(10px,1.1cqw,18px)}
#fullscreen{position:absolute;bottom:var(--edge);left:50%;transform:translateX(-50%);width:max(36px,3.8cqw)}
</style>""")
(root / "GAIA_RUMBLE_CITY_R40_HUD_LAYOUT.html").write_text(game)
