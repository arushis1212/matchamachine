// Standalone Pico diagnostic image. UART0 reports two GPIO samples and a simulated brew.
// Never connect actuators. Only UART and the HX711 clock have output functions.
#include <cmath>
#include <cstdint>
#include <cstdio>

#include "hardware/sync.h"
#include "hardware/watchdog.h"
#include "pico/stdlib.h"

#include "machine.h"

namespace {
constexpr uint DOUT = 2;
constexpr uint SCK = 3;
constexpr unsigned MAX_TICKS = 50000;

// AVIA HX711, Fig. 2 and Table 3. Keep interrupts from stretching a high pulse into power-down.
bool pulse() {
  const auto irq = save_and_disable_interrupts();
  gpio_put(SCK, true);
  busy_wait_us_32(1);
  const bool bit = gpio_get(DOUT);
  gpio_put(SCK, false);
  restore_interrupts(irq);
  busy_wait_us_32(1);
  return bit;
}

void checkScale() {
  gpio_init(DOUT);
  gpio_pull_up(DOUT);
  gpio_init(SCK);
  gpio_put(SCK, false);
  gpio_set_dir(SCK, GPIO_OUT);

  for (unsigned sample = 0; sample < 2; ++sample) {
    // Allow the longer startup settling interval of a 10 SPS module.
    const auto deadline = make_timeout_time_ms(500);
    while (gpio_get(DOUT)) {
      if (time_reached(deadline)) {
        std::puts("hx711 timeout");
        return;
      }
      sleep_ms(1);
    }
    busy_wait_us_32(1);
    std::int32_t raw = 0;
    for (unsigned i = 0; i < 24; ++i) { raw = raw * 2 + static_cast<int>(pulse()); }
    pulse();  // select channel A, gain 128 again
    if (raw >= 0x800000) { raw -= 0x1000000; }
    std::printf("hx711 counts=%ld\n", static_cast<long>(raw));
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
  checkScale();
  simulate();
  while (true) {
    watchdog_update();
    sleep_ms(250);
  }
}
