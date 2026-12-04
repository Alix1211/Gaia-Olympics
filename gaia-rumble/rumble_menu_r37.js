function menuElement(tag,text,className){
  const node=document.createElement(tag);
  if(text!==undefined)node.textContent=text;
  if(className)node.className=className;
  return node;
}
function renderStatus(list){
  const grid=menuElement('div',undefined,'menuStatus');
  const identity=menuElement('div',undefined,'statusIdentity');
  const portrait=menuElement('div',undefined,'statusPortrait');
  const head=art?.heads?.[hero.head]?.image;
  if(head){
    const image=menuElement('img');
    image.alt='키류 카즈하';image.src=head.src;portrait.append(image);
  }
  identity.append(portrait,menuElement('h3','키류 카즈하'),menuElement('small',styleData[style].name,'menuKicker'));
  const info=menuElement('div',undefined,'statusInformation');
  for(const [label,value,max,texture] of [
    ['체력',Math.ceil(hero.hp),hero.maxHp,'hp'],
    ['히트',Math.floor(hero.heat),heatCap(),'heat']
  ]){
    const row=menuElement('div',undefined,'statusMetric');
    const meter=menuElement('span',undefined,'statusMeter');
    const fill=menuElement('i');
    fill.style.width=clamp(value/max*100,0,100)+'%';
    fill.style.setProperty('--fillArt','var(--'+texture+')');
    meter.append(fill);
    row.append(menuElement('span',label),meter,menuElement('strong',value+' / '+max));
    info.append(row);
  }
  const ranks=menuElement('div',undefined,'statusRanks');
  for(const [key,name,color] of [['soul','심','#edb5c4'],['tech','기','#d0b8ed'],['body','체','#f1c38c']]){
    const rank=menuElement('div');rank.style.setProperty('--rankColor',color);
    rank.append(menuElement('b',name),menuElement('strong',progress[key]+' / '+ringCosts.length));
    ranks.append(rank);
  }
  info.append(ranks);grid.append(identity,info);list.append(grid);
}
let inventorySelections={bag:0,shop:0};
function renderInventory(list,kind){
  const isShop=kind==='shop';
  const grid=menuElement('div',undefined,'menuInventory');
  const shelf=menuElement('div',undefined,'inventoryShelf');
  const detail=menuElement('div',undefined,'menuDetails');
  const cards=products.map((item,index)=>{
    const card=menuElement('button',undefined,'shelfItem');
    card.type='button';
    card.append(menuElement('span',['체력','히트','복합'][index],'itemMark'),
      menuElement('strong',item.name),menuElement('small',isShop?'¥'+item.cost.toLocaleString():'×'+progress.bag[index]));
    card.onclick=()=>select(index);
    return card;
  });
  function select(index){
    inventorySelections[kind]=index;
    cards.forEach((card,i)=>card.setAttribute('aria-pressed',String(i===index)));
    const item=products[index],quantity=progress.bag[index];
    const effects=[
      item.hp&&['체력',hero.hp,Math.min(hero.maxHp,hero.hp+item.hp),item.hp],
      item.heat&&['히트',Math.floor(hero.heat),Math.floor(Math.min(heatCap(),hero.heat+item.heat)),item.heat]
    ].filter(Boolean);
    const canUse=(item.hp>0&&hero.hp<hero.maxHp)||(item.heat>0&&hero.heat<heatCap());
    const action=menuElement('button',isShop?'구매 · ¥'+item.cost.toLocaleString():!quantity?'보유 없음':canUse?'사용':'회복 필요 없음','purchase');
    action.type='button';
    action.disabled=isShop?progress.yen<item.cost:!quantity||!canUse;
    action.onclick=()=>{
      if(isShop){
        if(progress.yen<item.cost)return;
        progress.yen-=item.cost;progress.bag[index]++;showProgress();
      }else{
        if(!progress.bag[index]||!canUse)return;
        progress.bag[index]--;
        hero.hp=Math.min(hero.maxHp,hero.hp+item.hp);
        hero.heat=Math.min(heatCap(),hero.heat+item.heat);
        updateHud();
      }
      persist();openPanel(kind);
    };
    detail.replaceChildren(menuElement('span','보유 '+quantity+'개','menuKicker'),menuElement('h3',item.name),
      ...effects.map(([label,from,to,amount])=>menuElement('p',label+' +'+amount+(isShop?'':'  ·  '+from+' → '+to))),action);
  }
  shelf.append(...cards);grid.append(shelf,detail);list.append(grid);select(inventorySelections[kind]);
}
function renderExtraAbilities(detail,area,nodes){
  function select(name,description,actionLabel,disabled,run){
    nodes.forEach(node=>node.setAttribute('aria-pressed','false'));
    const action=menuElement('button',actionLabel,'purchase');
    action.type='button';action.disabled=disabled;action.onclick=run;
    detail.replaceChildren(menuElement('span','전투 기술','menuKicker'),menuElement('h3',name),menuElement('p',description),action);
  }
  for(const key of styleKeys.slice(0,3)){
    const name='초 '+styleData[key].name+' 극';
    const button=menuElement('button',name);
    button.type='button';
    button.onclick=()=>select(name,'같은 색의 보스 회복을 중단합니다.',progress.extremes[key]?'습득 완료':'3 PP로 습득',
      progress.extremes[key]||skillPoints()<3,()=>{
        if(progress.extremes[key]||skillPoints()<3)return;
        progress.xp-=3*xpPerPoint;progress.extremes[key]=true;persist();showProgress();openPanel('skill');
        document.getElementById('panelList').querySelector('[data-extra="'+key+'"]').click();
      });
    button.dataset.extra=key;area.append(button);
  }
  const dragon=menuElement('button','용 스타일');
  dragon.type='button';
  dragon.onclick=()=>select('용 스타일','삼도천 수련으로 개방합니다.',progress.dragon?'개방 완료':'수련 필요',true,null);
  area.append(dragon);
}
