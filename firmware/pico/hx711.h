#pragma once
#include <cstdint>

#include "hardware/sync.h"
#include "pico/stdlib.h"

namespace hx711 {
struct Channel {
  const char* name;
  uint data, clock;
};
constexpr Channel scales[] = {{"cup", 2, 3}, {"kettle", 4, 5}, {"cassette", 1, 13}};

// AVIA HX711, Fig. 2 and Table 3. Keep interrupts from stretching a high pulse into power-down.
inline bool pulse(Channel ch) {
  const auto irq = save_and_disable_interrupts();
  gpio_put(ch.clock, true);
  busy_wait_us_32(1);
  const bool bit = gpio_get(ch.data);
  gpio_put(ch.clock, false);
  restore_interrupts(irq);
  busy_wait_us_32(1);
  return bit;
}

inline void init(Channel ch) {
  gpio_init(ch.data);
  gpio_pull_up(ch.data);
  gpio_init(ch.clock);
  gpio_put(ch.clock, false);
  gpio_set_dir(ch.clock, GPIO_OUT);
}

// Caller checks DOUT is low. This transfer never waits for the next conversion.
inline std::int32_t readReady(Channel ch) {
  busy_wait_us_32(1);
  std::int32_t raw = 0;
  for (unsigned i = 0; i < 24; ++i) { raw = raw * 2 + static_cast<int>(pulse(ch)); }
  pulse(ch);  // select channel A, gain 128 again
  if (raw >= 0x800000) { raw -= 0x1000000; }
  return raw;
}
}  // namespace hx711
