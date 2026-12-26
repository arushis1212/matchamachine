// The simulated HX711 must behave like the chip's datasheet says, or tests that use it prove nothing.
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { Hx711 } from './hx711.mjs';

const US = 1000;

// A tiny driver that clocks the chip the way firmware does.
function clockOut(chip, pulses, startNs, highNs = 1 * US, lowNs = 1 * US) {
  let now = startNs;
  const bits = [];
  for (let i = 0; i < pulses; i++) {
    chip.clockPin(true, now);
    now += highNs;
    bits.push(chip.dataPin(now) ? 1 : 0);
    chip.clockPin(false, now);
    now += lowNs;
  }
  return { bits, now };
}
const toSigned24 = (bits) => {
  const raw = bits.reduce((value, bit) => value * 2 + bit, 0);
  return raw >= 0x800000 ? raw - 0x1000000 : raw;
};

test('data line stays high until a conversion is ready, then drops', () => {
  const chip = new Hx711({ periodNs: 12_500 * US, readCounts: () => 1234 });
  assert.equal(chip.dataPin(1 * US), true);
  assert.equal(chip.dataPin(50_001 * US), false);
});

for (const counts of [0, 1, -1, 84000, -84000, 0x7fffff, -0x800000]) {
  test(`shifts out ${counts} most significant bit first`, () => {
    const chip = new Hx711({ periodNs: 12_500 * US, readCounts: () => counts });
    const { bits } = clockOut(chip, 24, 51_000 * US);
    assert.equal(toSigned24(bits), counts);
  });
}

test('the 25th pulse ends the reading and raises the data line until the next conversion', () => {
  const chip = new Hx711({ periodNs: 12_500 * US, readCounts: () => 77 });
  const { now } = clockOut(chip, 25, 51_000 * US);
  assert.equal(chip.dataPin(now), true);
  assert.equal(chip.dataPin(62_501 * US), false);
});

test('holding the clock high for over 60 microseconds powers the chip down', () => {
  const chip = new Hx711({ periodNs: 12_500 * US, readCounts: () => 77 });
  chip.clockPin(true, 51_000 * US);
  assert.equal(chip.dataPin(51_061 * US), true);
  chip.clockPin(false, 51_100 * US);
  assert.equal(chip.dataPin(51_200 * US), true, 'needs time to wake');
  assert.equal(chip.dataPin(51_100 * US + 50_000 * US + 1), false, 'awake after the settling time');
});

test('a disconnected chip never becomes ready', () => {
  const chip = new Hx711({ periodNs: 12_500 * US, readCounts: () => 77 });
  chip.isConnected = false;
  assert.equal(chip.dataPin(90_000 * US), true);
});

test('settling follows the selected rate on power up and after reset', () => {
  for (const periodNs of [12_500_000, 100_000_000]) {
    const chip = new Hx711({ periodNs, readCounts: () => 1 });
    const ready = 4 * periodNs;
    assert.equal(chip.dataPin(ready - 1), true);
    assert.equal(chip.dataPin(ready), false);
    chip.clockPin(true, ready);
    chip.clockPin(false, ready + 61 * US);
    assert.equal(chip.dataPin(2 * ready + 61 * US - 1), true);
    assert.equal(chip.dataPin(2 * ready + 61 * US), false);
  }
});
