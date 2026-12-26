import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { GPIOPinState } from 'rp2040js';
import { loadBootrom } from './bootrom.mjs';
import { Chip } from './chip.mjs';
import { Hx711 } from './devices/hx711.mjs';

export const channels = [
  ['cup', 2, 3],
  ['kettle', 4, 5],
  ['cassette', 1, 13],
];
const PERIOD_NS = 12_500_000;  // 80 samples/s

// A missing channel simulates an open DOUT. Connected channels repeat their sample pattern.
export async function scaleBoard(image, input, { periods = {}, stuckLow = [] } = {}) {
  const counts = {};
  const chip = new Chip({
    bootrom: await loadBootrom(),
    image: await readFile(image),
    onBoot(mcu, clock) {
      for (const [name, DOUT, SCK] of channels) {
        const samples = input[name] ?? [];
        const pulses = counts[name] = [];
        const scale = new Hx711({
          periodNs: periods[name] ?? PERIOD_NS,
          readCounts() {
            pulses.push(0);
            return samples[(pulses.length - 1) % samples.length];
          },
        });
        scale.isConnected = samples.length > 0;

        const data = mcu.gpio[DOUT];
        // Inject stuck low at first ready, keeping the line low through the 25th pulse.
        const stuckAtNs = stuckLow.includes(name) ? scale.nextReadyNs : Infinity;
        const driveData = () => data.setInputValue(clock.nanos < stuckAtNs && scale.dataPin(clock.nanos));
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
