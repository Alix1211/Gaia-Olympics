const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const assert = require('node:assert/strict');

const root = __dirname;
const input = path.join(root, 'upload', 'GAIA_RUMBLE_CITY_R44_CAST(1).html');
const output = path.join(root, 'GAIA_RUMBLE_CITY_R45_REINA.html');
const portrait = fs.readFileSync(process.argv[2]);
assert(portrait.subarray(0, 8).equals(Buffer.from('89504e470d0a1a0a', 'hex')));
assert.equal(portrait[25], 6, 'Expected RGBA PNG.');
let html = fs.readFileSync(input, 'utf8');

const portraitMarker = 'const castPortraitArt=';
const start = html.indexOf(portraitMarker) + portraitMarker.length;
const end = html.indexOf(';\n', start);
assert(start >= portraitMarker.length && end > start);
const originalPortraits = JSON.parse(html.slice(start, end));
assert.equal(Object.keys(originalPortraits).length, 32);
assert(!originalPortraits['04']);
const src = 'data:image/png;base64,' + portrait.toString('base64');
const portraits = {...originalPortraits, '04': src};
html = html.slice(0, start) + JSON.stringify(portraits) + html.slice(end);
html = html.replace('<title>GAIA RUMBLE R44</title>', '<title>GAIA RUMBLE R45</title>');

const source = html.match(/<script>([\s\S]*?)<\/script>/)[1];
new vm.Script(source);
const resolver = source.slice(source.indexOf('function resolveCastPortrait('), source.indexOf('const storyImageCache='));
const resolvePortrait = vm.runInNewContext(resolver + '\nresolveCastPortrait', {
  castPortraitArt: portraits,
  storyCast: {'04': {name:'레이나'}},
  storyCastAssets: {},
});
assert.match(source, /\{id:'serena',name:'세레나',when:2,castId:'04'/);
assert.match(source, /resolveCastPortrait\(speaker,castId\)/);
for (const [speaker, castId] of [['세레나', '04'], ['레이나', undefined]]) {
  const resolved = resolvePortrait(speaker, castId);
  assert.equal(resolved.id, '04');
  assert.equal(resolved.src, src);
  assert.equal(resolved.fallback, false);
}
fs.writeFileSync(output, html);
console.log('R45 validated: 33 portrait slots and both Reina dialogue lookup paths.');
