// A simulated HX711 load-cell converter, down to the pulse level (HX711 datasheet, "Serial Interface").

const BITS = 24;
const POWER_DOWN_NS = 60_000;       // clock held high this long switches the chip off
const SETTLING_PERIODS = 4;         // 50 ms at 80 Hz or 400 ms at 10 Hz

export class Hx711 {
  // periodNs: time between conversions. readCounts(nowNs): the signed 24-bit value the cell would give now.
  constructor({ periodNs, readCounts }) {
    this.periodNs = periodNs;
    this.readCounts = readCounts;
    this.isConnected = true;
    this.nextReadyNs = SETTLING_PERIODS * periodNs;
    this.pulses = 0;
    this.latched = 0;
    this.clockHighSinceNs = null;
  }

  isReady(nowNs) {
    return nowNs >= this.nextReadyNs;
  }

  // Level of the data pin, as the microcontroller sees it (a pull-up holds a disconnected wire high).
  dataPin(nowNs) {
    if (!this.isConnected) return true;
    if (this.clockHighSinceNs !== null && nowNs - this.clockHighSinceNs > POWER_DOWN_NS) return true;
    if (this.pulses === 0) return !this.isReady(nowNs);
    if (this.pulses > BITS) return true;
    return Boolean((this.latched >>> (BITS - this.pulses)) & 1);
  }

  // Tell the chip about each edge of the clock pin.
  clockPin(isHigh, nowNs) {
    if (!this.isConnected) return;
    if (isHigh) this.#rise(nowNs);
    else this.#fall(nowNs);
  }

  #rise(nowNs) {
    this.clockHighSinceNs = nowNs;
    if (this.pulses === 0 && this.isReady(nowNs)) this.latched = this.readCounts(nowNs) & 0xffffff;
    if (this.pulses > 0 || this.isReady(nowNs)) this.pulses += 1;
  }

  #fall(nowNs) {
    const wasPoweredDown = this.clockHighSinceNs !== null && nowNs - this.clockHighSinceNs > POWER_DOWN_NS;
    this.clockHighSinceNs = null;
    if (wasPoweredDown) {
      this.pulses = 0;
      this.nextReadyNs = nowNs + SETTLING_PERIODS * this.periodNs;
    } else if (this.pulses > BITS) {
      this.pulses = 0;
      const elapsed = Math.floor(nowNs / this.periodNs) + 1;  // conversions free-run on their own clock
      this.nextReadyNs = elapsed * this.periodNs;
    }
  }
}
