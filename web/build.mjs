import { readFileSync as read, writeFileSync as write, readdirSync } from 'node:fs';
import assert from 'node:assert/strict';
import vm from 'node:vm';
import { createHash } from 'node:crypto';

const check = process.argv[2] === '--check';
if (process.argv.length > (check ? 3 : 2)) throw new Error('Usage: node web/build.mjs [--check]');
const published = check ? read('docs/simulator.html','utf8') : '';
const embedded = published.match(/atob\('([a-zA-Z0-9+/=]+)'\)/);
if (check && !embedded) throw new Error('Missing embedded simulator. Rebuild the WebAssembly page.');
const bytes = check ? Buffer.from(embedded[1],'base64') : read('build/machine.wasm');

// Record the source set and binary together to detect accidental drift, not provenance.
const inputs = ['web/bridge.cpp'];
for (const dir of ['firmware/core','sim']) {
  for (const file of readdirSync(dir).sort()) {
    if (/\.(cpp|h)$/.test(file)) inputs.push(dir+'/'+file);
  }
}
const digest = createHash('sha256');
for (const path of inputs) digest.update(path+'\0').update(read(path)).update('\0');
const buildID = digest.update(bytes).digest('hex');
const module = new WebAssembly.Module(bytes);
assert.deepEqual(WebAssembly.Module.imports(module), []);
const api = new WebAssembly.Instance(module).exports;
api._initialize();
const model = read('web/model.js','utf8');
const {simulate, scenarios, csvRow, columns, traceCsv} = vm.runInNewContext(model + '\n({simulate,scenarios,csvRow,columns,traceCsv})');
const results = ['scenario,terminal_ms,goals_met,'+columns.join(',')];
for (const [i, name] of scenarios.entries()) {
  const r = simulate(api,i);
  assert.equal(r.last[1], i === 0 ? 15 : 16, name);
  assert.equal(r.meets, i === 0, name);
  assert.ok(csvRow(r.last).split(',')[2], 'Missing fault label for '+name);
  if (!i) {
    assert.equal(r.end,265680);
    const exported = traceCsv(r,['hot',0,0,20,200,0.48,0,1]).split('\n');
    assert.equal(exported.length,r.frames.length+1);
    assert.ok(exported.every(line=>line.split(',').length===34));
    assert.ok(exported.at(-1).endsWith('hot,0,0,20,200,0.48,0,1'));
    assert.ok(Math.abs(r.last[3]-1.9776)<0.0001 && Math.abs(r.last[4]-59.94)<0.0001);
  }
  results.push([name,r.end,r.meets,csvRow(r.last)].join(','));
}
for (const [name,params] of [['High line loss',[20,200,0.48,0,6]],['Biased sensor',[20,200,0.48,3,1]]]) {
  const r = simulate(api,0,...params);
  assert.equal(r.meets,false);
  assert.equal(r.last[2],16);
  results.push([name,r.end,r.meets,csvRow(r.last)].join(','));
}
for (const setup of [1,2,3,4,5,6,7,8]) {
  const r = simulate(api,0,20,200,0.48,0,1,setup);
  assert.equal(r.meets, setup===1 || setup===8);
  assert.equal(r.last[2], [0,0,9,15,15,0,2,15,0][setup]);
  if (setup === 6 || setup === 7) assert.equal(r.last[3],0);
  if (setup === 8) assert.ok(Math.abs(r.last[21]-704)<0.1);
  assert.equal(r.last[25],1);
  if (setup === 5) results.push(['Correlated drift',r.end,r.meets,csvRow(r.last)].join(','));
}
{
  const r = simulate(api,0,8,200,0.48,0,1,2,true);
  assert.ok(r.meets);
  assert.equal(r.last[9],0);
  assert.ok(!r.frames.some(row=>row[1]===5 || row[1]===6));
  results.push(['Chilled water',r.end,r.meets,csvRow(r.last)].join(','));
}
const log = results.join('\n')+'\n';
const html = read('web/view.html','utf8').replace('/*MODEL*/',()=>model)
  .replace('/*WASM*/',bytes.toString('base64')).replace('/*BUILD*/',buildID);
if (check) {
  assert.ok(html === published, 'Simulator differs from its sources. Rebuild WebAssembly and run node web/build.mjs.');
  assert.ok(log === read('docs/scenarios.csv','utf8'), 'Replayed results differ from docs/scenarios.csv');
  console.log('Replayed',results.length-1,'published scenarios. HTML, model inputs and CSV agree.');
} else {
  write('docs/scenarios.csv',log);
  write('docs/simulator.html',html);
  console.log('Verified',results.length-1,'scenarios. Wrote standalone simulator and scenario log.');
}
