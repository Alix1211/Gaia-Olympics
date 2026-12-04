const fs=require('node:fs');
const vm=require('node:vm');
const assert=require('node:assert/strict');
const html=fs.readFileSync('GAIA_RUMBLE_CITY_R33_IMAGE_UI.html','utf8');
const script=html.match(/<script>([\s\S]*?)<\/script>/)[1];
new vm.Script(script);
class Element {
  children=[];dataset={};attributes={};style={setProperty(){}};
  append(...elements){this.children.push(...elements);}
  replaceChildren(...elements){this.children=elements;}
  setAttribute(key,value){this.attributes[key]=value;}
}
const state={
  progress:{soul:0,body:0,tech:0,chapter:1,xp:4000},
  hero:{maxHp:5,hp:3},
  document:{createElement:()=>new Element()},
  persist(){},showProgress(){},updateHud(){},openPanel(){},
};
vm.createContext(state);
vm.runInContext(
  script.slice(script.indexOf('const ringCosts='),script.indexOf('const ringChapters=')+ 'const ringChapters=[1,1,3,6,9];'.length)
  +'\nconst xpPerPoint=1000;function skillPoints(){return Math.floor(progress.xp/xpPerPoint)}\n'
  +script.slice(script.indexOf('function upgradeEffect'),script.indexOf('const products='))
  +script.slice(script.indexOf('const abilityTrees'),script.indexOf('function renderMenuTabs'))
  +'\nthis.renderAbilityBoard=renderAbilityBoard;',state);
const list=new Element();
state.renderAbilityBoard(list);
const [board,detail]=list.children[0].children;
const nodes=board.children.filter(e=>e.dataset.node);
assert.equal(nodes.length,15);
nodes.find(e=>e.dataset.node==='soul2').onclick();
assert.equal(detail.children[2].textContent,'3장 개방');
assert(detail.children[2].disabled);
nodes.find(e=>e.dataset.node==='body0').onclick();
const purchase=detail.children[2];
assert(!purchase.disabled);
purchase.onclick();purchase.onclick();
assert.deepEqual([state.progress.body,state.progress.xp,state.hero.maxHp,state.hero.hp],[1,3000,6,4]);
console.log('HTML script syntax and 15 ability nodes, chapter lock, PP deduction, and duplicate-purchase guard passed.');
