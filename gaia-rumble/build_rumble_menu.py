from pathlib import Path

root = Path(__file__).parent
game = (root / "GAIA_RUMBLE_CITY_R36_THROWABLE_PROPS.html").read_text()


def edit(old, new):
    global game
    assert game.count(old) == 1, old[:100]
    game = game.replace(old, new, 1)


edit("<title>GAIA RUMBLE R36</title>", "<title>GAIA RUMBLE R37</title>")
edit("</style>", (root / "rumble_menu_r37.css").read_text() + "\n</style>")
edit('<button type="button" id="closePanel" aria-label="닫기">×</button></div><nav class="panelTabs" id="panelTabs" aria-label="메뉴 탭"></nav>',
     '<nav class="panelTabs" id="panelTabs" aria-label="메뉴 탭"></nav><button type="button" id="closePanel" aria-label="닫기">×</button></div>')
edit('<button type="button" id="statusMenu">상태</button><button type="button" id="skills">능력</button><button type="button" id="bag">소지품</button>',
     '<button type="button" id="statusMenu" aria-label="상태·능력·소지품 메뉴">메뉴</button>')
for button, label in [('attack','공격'),('kick','차기'),('jump','점프'),('guard','가드'),('grab','잡기'),('extreme','극')]:
    edit(f'id="{button}" type="button" disabled', f'id="{button}" type="button" data-label="{label}" disabled')
edit("  detail.className='abilityDetail';", """  detail.className='abilityDetail';
  const stage=menuElement('div',undefined,'boardStage');
  const aside=menuElement('div',undefined,'abilityAside');
  const extra=menuElement('div',undefined,'abilityExtra');""")
edit("    const effect=document.createElement('p');\n    effect.textContent=upgradeEffect(tree.key,index)+' → '+upgradeEffect(tree.key,index+1);", """    const effect=menuElement('div',undefined,'abilityEffect');
    const oldValues=upgradeEffect(tree.key,index).split(' · ');
    const newValues=upgradeEffect(tree.key,index+1).split(' · ');
    oldValues.forEach((entry,i)=>{
      const at=entry.lastIndexOf(' ');
      const row=menuElement('div');
      row.append(menuElement('span',entry.slice(0,at)),menuElement('strong',entry.slice(at+1)+' → '+newValues[i].split(' ').at(-1)));
      effect.append(row);
    });""")
edit("detail.replaceChildren(title,effect,purchase);",
     "detail.replaceChildren(menuElement('span',acquired?'습득 완료':locked?'잠김':'능력 효과','menuKicker'),title,effect,purchase);")
edit("  layout.append(board,detail);", "  stage.append(board);aside.append(detail,extra);layout.append(stage,aside);\n  renderExtraAbilities(detail,extra,nodes);")
start = game.index("function renderStatus(list) {")
end = game.index("let previousPanelFocus=", start)
game = game[:start] + (root / "rumble_menu_r37.js").read_text() + "\n" + game[end:]
start = game.index("  function row(title,desc,action,disabled,run){", game.index("function openPanel"))
end = game.index("  const buttons=panel.querySelectorAll", start)
game = game[:start] + """  if(kind==='skill')renderAbilityBoard(list);
  else if(kind==='status')renderStatus(list);
  else renderInventory(list,kind);
""" + game[end:]
edit("document.getElementById('skills').onclick=()=>{if(!dialogue&&!result)openPanel('skill');};\ndocument.getElementById('bag').onclick=()=>{if(!dialogue&&!result)openPanel('bag');};\n", "")
edit("closePanel')).focus({preventScroll:true});", "closePanel')).focus({preventScroll:true,focusVisible:false});")
edit("tabs.children[[ 'status','skill','bag' ].indexOf(key)].focus({preventScroll:true});",
     "tabs.children[[ 'status','skill','bag' ].indexOf(key)].focus({preventScroll:true,focusVisible:false});")
edit("  el.grab.setAttribute('aria-label',hero.grabbed?", """  el.attack.dataset.label=held?(held.swings<2?'휘두르기':'투척'):'공격';
  el.grab.dataset.label=hero.grabbed?'던지기':near?'집기':'잡기';
  el.grab.setAttribute('aria-label',hero.grabbed?""")
(root / "GAIA_RUMBLE_CITY_R37_INTERFACE_OVERHAUL.html").write_text(game)
