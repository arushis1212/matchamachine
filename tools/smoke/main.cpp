// Not the machine's firmware. A small program that proves the toolchain and the emulator work: it counts for two
// seconds, then hangs on purpose so that the watchdog has to restart the chip.
#include <cmath>
#include <cstdio>
#include "hardware/adc.h"
#include "hardware/pwm.h"
#include "hardware/watchdog.h"
#include "pico/stdlib.h"
int main() {
  stdio_init_all();
  adc_init(); adc_gpio_init(26); adc_select_input(0);
  gpio_init(15); gpio_set_dir(15, GPIO_OUT);
  gpio_set_function(16, GPIO_FUNC_PWM);
  const uint slice = pwm_gpio_to_slice_num(16);
  pwm_set_wrap(slice, 999); pwm_set_gpio_level(16, 250); pwm_set_enabled(slice, true);
  watchdog_enable(500, true);
  for (int i = 0; i < 20; ++i) {
    const uint16_t raw = adc_read();
    const float ln = std::log(static_cast<float>(raw) + 1.0f);
    printf("tick %d t=%u raw=%u ln=%.3f\n", i, to_ms_since_boot(get_absolute_time()), raw, ln);
    gpio_put(15, i & 1); watchdog_update(); sleep_ms(100);
  }
  printf("done\n");
  while (true) { tight_loop_contents(); }  // stop feeding: the watchdog must reset the chip
}
