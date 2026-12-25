// Runs a real Pico binary on the emulated chip. Build it first: see "Commands" in HANDOFF.md.
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { test } from 'node:test';
import { loadBootrom } from './bootrom.mjs';
import { Chip } from './chip.mjs';

const IMAGE = new URL('../../build/smoke/smoke.bin', import.meta.url);

test('boots a real Pico binary, and the watchdog restarts it when it hangs', async () => {
  const chip = new Chip({
    bootrom: await loadBootrom(),
    image: await readFile(IMAGE),
    onBoot: (mcu) => { mcu.adc.channelValues[0] = 1000; },
  });
  chip.run(6000);
  assert.equal(chip.resets, 2);
  assert.equal(chip.log.split('tick 0 ').length - 1, 3, 'first boot plus one after each reset');
  assert.match(chip.log, /raw=1000/, 'the program read the simulated ADC');
});
