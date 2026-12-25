// An emulated RP2040 running the real firmware image, with the resets a real chip would do.
import { Simulator } from 'rp2040js';

const FLASH_START = 0x10000000;
const NS_PER_CYCLE = 8;             // 125 MHz
const WATCHDOG = 0x40058;           // peripheral address >> 12
const WATCHDOG_REASON_TIMER = 1;
const WALL_CHECK_EVERY = 0x3ffff;   // instructions between looks at the real clock

class WatchdogReset extends Error {}

const SILENT = { debug() {}, info() {}, warn() {}, error() {} };

export class Chip {
  // onBoot(mcu, clock) wires up the board: it runs again after every reset, as pins and peripherals start afresh.
  constructor({ bootrom, image, onBoot = () => {} }) {
    this.bootrom = bootrom;
    this.image = image;
    this.onBoot = onBoot;
    this.resets = 0;
    this.log = '';
    this.bootedAtNs = 0;
    this.#boot(false);
  }

  get nowNs() {
    return this.bootedAtNs + this.clock.nanos;
  }

  // Runs for this much simulated time. Gives up loudly if the real clock runs far longer than it should.
  run(milliseconds, { wallLimitMs = 60_000 } = {}) {
    const until = this.nowNs + milliseconds * 1e6;
    const startedAt = performance.now();
    for (let i = 1; this.nowNs < until; i++) {
      this.#step(until);
      if ((i & WALL_CHECK_EVERY) === 0 && performance.now() - startedAt > wallLimitMs) {
        throw new Error(`Emulation too slow: gave up after ${wallLimitMs} ms at ${(this.nowNs / 1e9).toFixed(2)} s`);
      }
    }
  }

  #step(until) {
    try {
      const { core } = this.mcu;
      const idleNs = core.waiting ? Math.min(this.clock.nanosToNextAlarm || NS_PER_CYCLE, until - this.nowNs) : 0;
      this.clock.tick(core.waiting ? idleNs : core.executeInstruction() * NS_PER_CYCLE);
    } catch (problem) {
      if (!(problem instanceof WatchdogReset)) throw problem;
      this.resets += 1;
      this.#boot(true);
    }
  }

  #boot(wasWatchdog) {
    if (this.clock) this.bootedAtNs += this.clock.nanos;
    const simulator = new Simulator();
    this.mcu = simulator.rp2040;
    this.clock = simulator.clock;
    this.mcu.logger = SILENT;
    this.mcu.loadBootrom(this.bootrom);
    this.mcu.flash.set(this.image, 0);
    this.mcu.uart[0].onByte = (byte) => { this.log += String.fromCharCode(byte); };
    const watchdog = this.mcu.peripherals[WATCHDOG];
    watchdog.reason = wasWatchdog ? WATCHDOG_REASON_TIMER : 0;
    watchdog.onWatchdogTrigger = () => { throw new WatchdogReset(); };
    this.onBoot(this.mcu, this.clock);
    this.mcu.core.PC = FLASH_START;
  }
}
