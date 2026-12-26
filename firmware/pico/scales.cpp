// Standalone instrument logger. The only outputs are UART0 TX and the three HX711 clocks.
#include <cstdint>
#include <cstdio>
#include <iterator>

#include "hardware/watchdog.h"
#include "pico/stdio_uart.h"
#include "hx711.h"

namespace {
constexpr std::uint64_t TIMEOUT_US = 500000;  // Includes 10 SPS settling at startup.

struct Stream {
  std::uint64_t timeUs = 0;
  unsigned sequence = 0;
  bool waitHigh = false;
  bool hasCounts = false;
  std::int32_t counts = 0;
  const char* status = nullptr;
};

void poll(Stream& stream, hx711::Channel ch) {
  stream.status = nullptr;
  const auto now = time_us_64();
  const bool high = gpio_get(ch.data);
  if (high) { stream.waitHigh = false; }
  if (high || stream.waitHigh) {
    if (now - stream.timeUs < TIMEOUT_US) { return; }
    stream.hasCounts = false;
    stream.status = high ? "timeout" : "stuck_low";
  } else {
    stream.counts = hx711::readReady(ch);
    // DOUT must return high by pulse 25. A short to ground would otherwise report repeated zeros.
    stream.waitHigh = !gpio_get(ch.data);
    stream.hasCounts = !stream.waitHigh;
    const bool rail = stream.counts == -0x800000 || stream.counts == 0x7fffff;
    stream.status = stream.waitHigh ? "stuck_low" : rail ? "rail" : "raw";
  }
  stream.timeUs = now;
  ++stream.sequence;
}

void logRow(const Stream& stream, hx711::Channel ch) {
  if (!stream.status) { return; }
  std::printf("%llu,%s,%u,%s,", static_cast<unsigned long long>(stream.timeUs),
              ch.name, stream.sequence, stream.status);
  if (!stream.hasCounts) { std::puts(""); }
  else { std::printf("%ld\n", static_cast<long>(stream.counts)); }
}
}  // namespace

int main() {
  stdio_uart_init_full(uart0, 230400, 0, -1);  // GP1 is the cassette DOUT. Never configure RX.
  watchdog_enable(1000, true);
  Stream streams[std::size(hx711::scales)]{};
  for (const auto& ch : hx711::scales) { hx711::init(ch); }
  std::puts("time_us,channel,seq,status,counts");
  while (true) {
    // Read all ready inputs before writing any rows, so serial output cannot skew this scan.
    for (unsigned i = 0; i < std::size(streams); ++i) { poll(streams[i], hx711::scales[i]); }
    for (unsigned i = 0; i < std::size(streams); ++i) { logRow(streams[i], hx711::scales[i]); }
    watchdog_update();
    sleep_ms(1);
  }
}
