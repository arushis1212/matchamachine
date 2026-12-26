import { readFileSync as read, writeFileSync as write } from 'node:fs';
import assert from 'node:assert/strict';
import vm from 'node:vm';

const bytes = read('build/machine.wasm');
const module = new WebAssembly.Module(bytes);
assert.deepEqual(WebAssembly.Module.imports(module), []);
const api = new WebAssembly.Instance(module).exports;
api._initialize();
const model = read('web/model.js','utf8');
const {simulate, scenarios, csvRow, columns} = vm.runInNewContext(model + '\n({simulate,scenarios,csvRow,columns})');
const results = ['scenario,terminal_ms,goals_met,'+columns.join(',')];
for (const [i, name] of scenarios.entries()) {
  const r = simulate(api,i);
  assert.equal(r.last[1], i === 0 ? 15 : 16, name);
  assert.equal(r.meets, i === 0, name);
  if (!i) {
    assert.equal(r.end,265480);
    assert.ok(Math.abs(r.last[3]-1.9776)<0.0001 && Math.abs(r.last[4]-59.94)<0.0001);
  }
  results.push([name,r.end,r.meets,csvRow(r.last)].join(','));
}
for (const [name,params] of [['High line loss',[20,200,0.48,0,6]],['Biased sensor',[20,200,0.48,3,1]]]) {
  const r = simulate(api,0,...params);
  assert.equal(r.meets,false);
  results.push([name,r.end,r.meets,csvRow(r.last)].join(','));
}
for (const setup of [1,2,3,4]) {
  const r = simulate(api,0,20,200,0.48,0,1,setup);
  assert.equal(r.meets, setup===1);
  assert.equal(r.last[1], setup===2 ? 16 : 15);
}
write('docs/scenarios.csv',results.join('\n')+'\n');
const html = read('web/view.html','utf8').replace('/*MODEL*/',()=>model).replace('/*WASM*/',bytes.toString('base64'));
write('docs/simulator.html',html);
console.log('Verified',results.length-1,'scenarios. Wrote standalone simulator and scenario log.');
