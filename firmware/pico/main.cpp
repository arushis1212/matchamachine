// Standalone Pico diagnostic image. UART0 reports three scale channels and a simulated brew.
// Never connect actuators. Only UART and the HX711 clocks have output functions.
#include <cmath>
#include <cstdint>
#include <cstdio>

#include "hardware/sync.h"
#include "hardware/watchdog.h"
#include "pico/stdlib.h"

#include "machine.h"

namespace {
struct Channel {
  const char* name;
  uint data, clock;
};
constexpr Channel scales[] = {{"cup", 2, 3}, {"kettle", 4, 5}, {"cassette", 1, 13}};
constexpr unsigned MAX_TICKS = 50000;

// AVIA HX711, Fig. 2 and Table 3. Keep interrupts from stretching a high pulse into power-down.
bool pulse(Channel ch) {
  const auto irq = save_and_disable_interrupts();
  gpio_put(ch.clock, true);
  busy_wait_us_32(1);
  const bool bit = gpio_get(ch.data);
  gpio_put(ch.clock, false);
  restore_interrupts(irq);
  busy_wait_us_32(1);
  return bit;
}

void checkScale(Channel ch) {
  gpio_init(ch.data);
  gpio_pull_up(ch.data);
  gpio_init(ch.clock);
  gpio_put(ch.clock, false);
  gpio_set_dir(ch.clock, GPIO_OUT);

  for (unsigned sample = 0; sample < 2; ++sample) {
    // Allow the longer startup settling interval of a 10 SPS module.
    const auto deadline = make_timeout_time_ms(500);
    while (gpio_get(ch.data)) {
      if (time_reached(deadline)) {
        std::printf("hx711 %s timeout\n", ch.name);
        return;
      }
      sleep_ms(1);
    }
    busy_wait_us_32(1);
    std::int32_t raw = 0;
    for (unsigned i = 0; i < 24; ++i) { raw = raw * 2 + static_cast<int>(pulse(ch)); }
    pulse(ch);  // select channel A, gain 128 again
    if (raw >= 0x800000) { raw -= 0x1000000; }
    std::printf("hx711 %s counts=%ld\n", ch.name, static_cast<long>(raw));
    watchdog_update();
  }
}

void simulate() {
  // The GPIO samples above are diagnostic only. The simulation generates its own sensor data.
  static sim::Machine machine{};
  std::puts("simulation start");
  for (unsigned step = 1; step <= MAX_TICKS; ++step) {
    sim::tick(machine);
    watchdog_update();
    const auto stage = machine.control.stage;
    if (stage == matcha::Stage::Done || stage == matcha::Stage::Fault || step == MAX_TICKS) {
      const char* result = stage == matcha::Stage::Done ? "done" :
                           stage == matcha::Stage::Fault ? "fault" : "timeout";
      if (stage == matcha::Stage::Done) {
        std::printf("plant powder_mg=%ld water_mg=%ld\n",
                    std::lround(machine.powderG * 1000), std::lround(machine.deliveredG * 1000));
      }
      std::printf("simulation %s elapsed_ms=%lu fault=%u\n", result, static_cast<unsigned long>(machine.ms),
                  static_cast<unsigned>(machine.control.fault));
      return;
    }
  }
}
}  // namespace

int main() {
  stdio_init_all();
  watchdog_enable(1000, true);
  // GP1 is a scale input. Only the transmit side of UART0 is used.
  for (const auto& ch : scales) {
    watchdog_update();
    checkScale(ch);
  }
  simulate();
  while (true) {
    watchdog_update();
    sleep_ms(250);
  }
}
