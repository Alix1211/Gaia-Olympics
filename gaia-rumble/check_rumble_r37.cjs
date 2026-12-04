const fs=require('node:fs'), vm=require('node:vm'), assert=require('node:assert/strict');
const html=fs.readFileSync('GAIA_RUMBLE_CITY_R37_INTERFACE_OVERHAUL.html','utf8');
const code=html.match(/<script>([\s\S]*?)<\/script>/)[1];
new vm.Script(code);
const between=(a,b)=>code.slice(code.indexOf(a),code.indexOf(b,code.indexOf(a)+a.length));
class Element {
  constructor(tag){this.tag=tag;this.children=[];this.dataset={};this.attrs={};this.style={setProperty(){}};}
  append(...elements){this.children.push(...elements);}
  replaceChildren(...elements){this.children=elements;}
  setAttribute(k,v){this.attrs[k]=v;}
}
const root=()=>new Element('div');
const ctx={document:{createElement:tag=>new Element(tag)}, hero:{hp:2,maxHp:5,heat:30},art:{},
  progress:{body:0,tech:0,soul:0,xp:4000,chapter:1,extremes:{},bag:[1,1,1],yen:2000},style:'brawler',
  clamp:(n,a,b)=>Math.min(b,Math.max(a,n)),persist(){},showProgress(){},updateHud(){},openPanel(){}};
vm.createContext(ctx);
vm.runInContext(between('const styleData=','// Planned guaranteed')+between('function upgradeEffect','const freshProgress')
  +between('const abilityTrees','let previousPanelFocus')+'\nfunction skillPoints(){return progress.xp/1000} function heatCap(){return 100}',ctx);
const ability=root();ctx.renderAbilityBoard(ability);
const [stage,aside]=ability.children[0].children;
assert.equal(stage.children[0].children.filter(n=>n.tag==='button').length,15);
assert.equal(aside.children[1].children.length,4);
aside.children[0].children.at(-1).onclick();assert.equal(ctx.progress.body,1);
const bag=root();ctx.renderInventory(bag,'bag');
const [shelf,detail]=bag.children[0].children;
assert.equal(shelf.children.length,3);
shelf.children[1].onclick();detail.children.at(-1).onclick();
assert.equal(ctx.hero.heat,64);assert.equal(ctx.progress.bag[1],0);
const shop=root();ctx.renderInventory(shop,'shop');
shop.children[0].children[1].children.at(-1).onclick();assert.equal(ctx.progress.yen,1730);
const status=root();ctx.renderStatus(status);
assert.equal(status.children[0].children[1].children.length,3);
assert.equal((html.match(/<div id="utility">([^\n]*)/)[1].match(/<button/g)||[]).length,2);
console.log('R37 syntax, 15 nodes, four extra abilities, upgrade, item use/buy, status groups and two HUD utility controls passed.');
