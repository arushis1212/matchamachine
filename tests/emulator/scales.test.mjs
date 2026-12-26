// Continuous three-cell raw logger. All inputs are synthetic converter words.
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { channels, scaleBoard } from './scale-board.mjs';

const IMAGE = new URL('../../build/pico/scales.bin', import.meta.url);

function parseTrace(chip) {
  assert.equal(chip.resets, 0);
  // rp2040js models UART bytes separately from pin state. Check muxing as well as drive edges.
  const UART = 2, SIO = 5, DISABLED = 31;
  for (const pin of chip.mcu.gpio) {
    const data = channels.some(([, dout]) => pin.index === dout);
    const clock = channels.some(([, , sck]) => pin.index === sck);
    assert.equal(pin.functionSelect, pin.index === 0 ? UART : data || clock ? SIO : DISABLED, 'GP' + pin.index);
    if (pin.index !== 0) assert.equal(pin.outputEnable, clock);
    if (data) assert.ok(pin.pullupEnabled);
    if (clock) assert.equal(pin.outputValue, false);
  }
  const uart = chip.mcu.uart[0];
  assert.ok(uart.enabled && uart.txEnabled);
  assert.equal(uart.wordLength, 8);
  assert.ok(Math.abs(uart.baudRate - 230400) < 2304, 'unexpected baud rate ' + uart.baudRate);
  const [header, ...lines] = chip.log.trimEnd().split(/\r?\n/);
  assert.equal(header, 'time_us,channel,seq,status,counts');
  const traces = Object.fromEntries(channels.map(([name]) => [name, []]));
  let previous = 0;
  for (const line of lines) {
    const fields = line.split(',');
    assert.equal(fields.length, 5, line);
    const [time, name, seq, status, counts] = fields;
    assert.ok(Object.hasOwn(traces, name), line);
    const us = Number(time);
    assert.ok(Number.isSafeInteger(us) && us > previous && us <= chip.nowNs / 1000, line);
    previous = us;
    assert.equal(seq, String(traces[name].length + 1), line);
    traces[name].push({ us, status, counts });
  }
  return traces;
}

function verifySamples(trace, pulses, pattern, periodUs, expected) {
  assert.equal(trace.length, expected);
  assert.deepEqual(pulses, Array(expected).fill(25));
  trace.forEach(({ us, status, counts }, index) => {
    const value = pattern[index % pattern.length];
    assert.equal(counts, String(value));
    assert.equal(status, value === -8388608 || value === 8388607 ? 'rail' : 'raw');
    // Four startup periods, then a free-running converter. Include poll latency and timer start.
    const scheduled = (4 + index) * periodUs;
    assert.ok(Math.abs(us - scheduled) < 2500, 'time ' + us + ' expected near ' + scheduled);
  });
}

test('scales records signed values and both rails continuously on all channels', async () => {
  const samples = { cup: [1, -2, 0], kettle: [0x123456, -0x123456], cassette: [0x7fffff, -0x800000, -1] };
  const { chip, counts } = await scaleBoard(IMAGE, samples);
  chip.run(195);
  const traces = parseTrace(chip);
  for (const [name] of channels) verifySamples(traces[name], counts[name], samples[name], 12_500, 12);
});

test('an open input times out twice while 10 and 80 SPS channels continue', async () => {
  const samples = { cup: [-101, 102], cassette: [0, 0x1234] };
  const { chip, counts } = await scaleBoard(IMAGE, samples, { periods: { cassette: 100_000_000 } });
  chip.run(1007);
  const traces = parseTrace(chip);
  verifySamples(traces.cup, counts.cup, samples.cup, 12_500, 77);
  verifySamples(traces.cassette, counts.cassette, samples.cassette, 100_000, 7);
  assert.deepEqual(counts.kettle, []);
  assert.equal(traces.kettle.length, 2);
  traces.kettle.forEach(({ us, status, counts }, index) => {
    assert.equal(status, 'timeout');
    assert.equal(counts, '');
    const elapsed = us - (index ? traces.kettle[index - 1].us : 0);
    assert.ok(elapsed >= 500_000 && elapsed < 502_500);
  });
});

test('a stuck-low DOUT cannot create a train of zero samples', async () => {
  const samples = { kettle: [-7], cassette: [15] };
  const { chip, counts } = await scaleBoard(IMAGE, samples, { stuckLow: ['cassette'] });
  chip.run(120);
  const traces = parseTrace(chip);
  verifySamples(traces.kettle, counts.kettle, samples.kettle, 12_500, 6);
  assert.deepEqual(counts.cassette, [25]);
  assert.equal(traces.cassette.length, 1);
  assert.equal(traces.cassette[0].status, 'stuck_low');
  assert.equal(traces.cassette[0].counts, '');
});
