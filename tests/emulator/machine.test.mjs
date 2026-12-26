// Exercise the diagnostic Pico image on the RP2040 emulator. Three scales are on the pins.
// The separate brew runs against the C++ plant inside the image, with no actuator wiring.
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { test } from 'node:test';
import { GPIOPinState } from 'rp2040js';
import { loadBootrom } from './bootrom.mjs';
import { Chip } from './chip.mjs';
import { Hx711 } from './devices/hx711.mjs';

const IMAGE = new URL('../../build/pico/machine.bin', import.meta.url);
const channels = [
  ['cup', 2, 3],
  ['kettle', 4, 5],
  ['cassette', 1, 13],
];
const PERIOD_NS = 12_500_000;  // 80 samples/s

async function diagnostic(input) {
  const counts = {};
  const chip = new Chip({
    bootrom: await loadBootrom(),
    image: await readFile(IMAGE),
    onBoot(mcu, clock) {
      for (const [name, DOUT, SCK] of channels) {
        const samples = input[name] ?? [];
        const pulses = counts[name] = [];
        const scale = new Hx711({
          periodNs: PERIOD_NS,
          readCounts() {
            pulses.push(0);
            return samples[pulses.length - 1];
          },
        });
        scale.isConnected = samples.length > 0;

        const data = mcu.gpio[DOUT];
        const driveData = () => data.setInputValue(scale.dataPin(clock.nanos));
        driveData();
        const ready = clock.createAlarm(driveData);
        ready.schedule(scale.nextReadyNs - clock.nanos);
        const shifted = clock.createAlarm(driveData);

        // HX711 datasheet Fig. 2. Delay each bit by T2, and verify T1, T3 and T4 on actual edges.
        let lastFall = 0;
        mcu.gpio[SCK].addListener((state, previous) => {
          const now = clock.nanos;
          if (state === GPIOPinState.High) {
            assert.ok(scale.isConnected, 'clocked a disconnected converter');
            assert.equal(previous, GPIOPinState.Low);
            assert.ok(now - lastFall >= 200, 'clock low shorter than 200 ns');
            assert.ok(now - scale.nextReadyNs >= 100, 'clock before conversion ready');
            scale.clockPin(true, now);
            pulses[pulses.length - 1]++;
            shifted.schedule(100);
          } else if (previous === GPIOPinState.High) {
            assert.equal(state, GPIOPinState.Low);
            const width = now - scale.clockHighSinceNs;
            assert.ok(width >= 200 && width <= 50_000, `high pulse lasted ${width} ns`);
            lastFall = now;
            scale.clockPin(false, now);
            if (scale.pulses === 0) ready.schedule(scale.nextReadyNs - now);
          }
        });
      }

      for (const pin of mcu.gpio) {
        if (pin.index === 0 || channels.some(([, , clockPin]) => clockPin === pin.index)) continue;  // UART TX, scale clock
        pin.addListener(() => assert.equal(pin.outputEnable, false, `unexpected output GP${pin.index}`));
      }
    },
  });
  return { chip, counts };
}

test('Pico clocks signed samples on three HX711 inputs and finishes a simulated brew', async (t) => {
  const samples = {cup: [0x234567, -0x345678], kettle: [-1, 0], cassette: [0x7fffff, -0x800000]};
  const { chip, counts } = await diagnostic(samples);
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
  const { chip, counts } = await diagnostic({});
  chip.run(1600);
  assert.equal(chip.resets, 0);
  for (const [name] of channels) {
    assert.deepEqual(counts[name], []);
    assert.match(chip.log, new RegExp('hx711 ' + name + ' timeout'));
  }
  assert.match(chip.log, /simulation start/);
  assert.doesNotMatch(chip.log, /counts=/);
});
