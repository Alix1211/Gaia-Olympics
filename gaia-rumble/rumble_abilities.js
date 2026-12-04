const abilityTrees = [
  {key:'soul', name:'심', title:[600,179], nodes:[[428,242],[480,140],[599,96],[714,140],[766,242]]},
  {key:'tech', name:'기', title:[410,525], nodes:[[321,405],[270,513],[316,613],[426,665],[529,625]]},
  {key:'body', name:'체', title:[788,525], nodes:[[872,405],[925,513],[878,613],[772,665],[667,625]]}
];
let selectedAbility = null;
function renderAbilityBoard(list) {
  const layout=document.createElement('div');
  layout.className='abilityLayout';
  const board=document.createElement('div');
  board.className='abilityBoard';
  const detail=document.createElement('div');
  detail.className='abilityDetail';
  const position=(element,[x,y])=>{
    element.style.left=(x-194)/804*100+'%';
    element.style.top=y/740*100+'%';
    board.append(element);
  };
  const medallion=document.createElement('b');
  medallion.className='pp';
  medallion.textContent=skillPoints()+' PP';
  position(medallion,[598,406]);
  selectedAbility??=['body',Math.min(progress.body,ringCosts.length-1)];
  const nodes=[];
  function select(tree,index) {
    selectedAbility=[tree.key,index];
    for(const node of nodes)node.setAttribute('aria-pressed',String(node.dataset.node===tree.key+index));
    const rank=progress[tree.key], cost=ringCosts[index];
    const acquired=index<rank, locked=progress.chapter<ringChapters[index];
    const title=document.createElement('h3');
    title.textContent=tree.name+' '+(index+1)+'단계';
    const effect=document.createElement('p');
    effect.textContent=upgradeEffect(tree.key,index)+' → '+upgradeEffect(tree.key,index+1);
    const purchase=document.createElement('button');
    purchase.type='button';
    purchase.className='purchase';
    purchase.textContent=acquired?'습득 완료':locked?ringChapters[index]+'장 개방':index>rank?'이전 단계 필요':cost+' PP로 습득';
    purchase.disabled=acquired||locked||index!==rank||skillPoints()<cost;
    purchase.onclick=()=>{
      if(progress[tree.key]!==index||progress.chapter<ringChapters[index]||skillPoints()<cost)return;
      progress.xp-=cost*xpPerPoint;
      progress[tree.key]++;
      if(tree.key==='body'){hero.maxHp=5+progress.body;hero.hp=Math.min(hero.maxHp,hero.hp+1);}
      selectedAbility=[tree.key,Math.min(index+1,ringCosts.length-1)];
      persist();showProgress();updateHud();openPanel('skill');
    };
    detail.replaceChildren(title,effect,purchase);
  }
  for(const tree of abilityTrees) {
    const label=document.createElement('b');
    label.textContent=tree.name;
    position(label,tree.title);
    tree.nodes.forEach((xy,index)=>{
      const node=document.createElement('button');
      node.type='button';
      node.className='abilityNode';
      node.dataset.node=tree.key+index;
      const acquired=index<progress[tree.key];
      const locked=index>progress[tree.key]||progress.chapter<ringChapters[index];
      node.style.setProperty('--node',`var(--${acquired?tree.key:locked?'lock':'next'})`);
      node.textContent=acquired?'✓':locked?'':String(index+1);
      node.setAttribute('aria-label',tree.name+' '+(index+1)+'단계'+(acquired?' 습득 완료':locked?' 잠김':''));
      node.onclick=()=>select(tree,index);
      nodes.push(node);
      position(node,xy);
    });
  }
  layout.append(board,detail);
  list.append(layout);
  select(abilityTrees.find(tree=>tree.key===selectedAbility[0]),selectedAbility[1]);
}
function renderMenuTabs(kind) {
  const tabs=document.getElementById('panelTabs');
  tabs.replaceChildren();
  tabs.hidden=kind==='shop';
  if(tabs.hidden)return;
  for(const [key,label] of [['status','상태'],['skill','능력'],['bag','소지품']]){
    const button=document.createElement('button');
    button.type='button';button.textContent=label;
    button.setAttribute('aria-pressed',String(key===kind));
    button.onclick=()=>{openPanel(key);tabs.children[[ 'status','skill','bag' ].indexOf(key)].focus({preventScroll:true});};
    tabs.append(button);
  }
}
function renderStatus(list) {
  const grid=document.createElement('div');
  grid.className='statusGrid';
  const portrait=document.createElement('div');
  portrait.className='statusPortrait';
  const preview=document.createElement('img');
  preview.alt='주인공';
  const head=art?.heads[hero.head]?.image;
  if(head){preview.src=head.src;portrait.append(preview);}
  const vitals=document.createElement('p');
  vitals.textContent='체력 '+hero.hp+' / '+hero.maxHp+' · 히트 '+Math.floor(hero.heat)+' / '+heatCap();
  const growth=document.createElement('p');
  growth.textContent='심 '+progress.soul+' · 기 '+progress.tech+' · 체 '+progress.body;
  grid.append(portrait,vitals,growth);
  list.append(grid);
}
