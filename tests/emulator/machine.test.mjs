// Exercise the diagnostic Pico image on the RP2040 emulator. Three scales are on the pins.
// The separate brew runs against the C++ plant inside the image, with no actuator wiring.
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { channels, scaleBoard } from './scale-board.mjs';

const IMAGE = new URL('../../build/pico/machine.bin', import.meta.url);

test('Pico clocks signed samples on three HX711 inputs and finishes a simulated brew', async (t) => {
  const samples = {cup: [0x234567, -0x345678], kettle: [-1, 0], cassette: [0x7fffff, -0x800000]};
  const { chip, counts } = await scaleBoard(IMAGE, samples);
  // The CPU advances the plant by 10 ms per call without sleeping for the corresponding brew time.
  for (let i = 0; i < 200 && !/fault=\d+\r?\n/.test(chip.log); ++i) {
    chip.run(100);
    assert.equal(chip.resets, 0, chip.log);
  }
  t.diagnostic(chip.log.trim());
  for (const [name] of channels) {
    assert.deepEqual(counts[name], [25, 25], name);
    const pattern = new RegExp('hx711 '+ name +' counts=(-?[0-9]+)', 'g');
    assert.deepEqual([...chip.log.matchAll(pattern)].map(m => Number(m[1])), samples[name]);
  }
  const result = /simulation done elapsed_ms=(\d+) fault=0\r?\n/.exec(chip.log);
  assert.ok(result, chip.log);
  const elapsed = Number(result[1]);
  assert.ok(elapsed >= 180_000 && elapsed <= 420_000 && elapsed % 10 === 0, chip.log);
  const delivered = /plant powder_mg=(\d+) water_mg=(\d+)/.exec(chip.log);
  assert.ok(delivered, chip.log);
  assert.ok(Math.abs(Number(delivered[1]) - 2000) <= 100, chip.log);
  assert.ok(Math.abs(Number(delivered[2]) - 60_000) <= 2000, chip.log);
});

test('three open scale inputs time out separately without a watchdog reset', async () => {
  const { chip, counts } = await scaleBoard(IMAGE, {});
  chip.run(1600);
  assert.equal(chip.resets, 0);
  for (const [name] of channels) {
    assert.deepEqual(counts[name], []);
    assert.match(chip.log, new RegExp('hx711 ' + name + ' timeout'));
  }
  assert.match(chip.log, /simulation start/);
  assert.doesNotMatch(chip.log, /counts=/);
});
