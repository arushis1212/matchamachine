# Pico diagnostics and raw scale logger

Both images are for disconnected measurements or emulation. Keep the motor, heater, valves, pump and other actuator wiring physically absent. No appliance power, construction or food use is approved. Follow the [hardware review](../../docs/HARDWARE.md) and [bench plan](../../docs/BENCH.md).

| Image | UART0 TX on GP0 | Function |
|---|---|---|
| `machine.bin` | 115200 baud | Attempts two readings per converter, then runs a simulated brew with independent virtual inputs. |
| `scales.bin` | 230400 baud | Continuously reports three HX711 data streams. Contains no brew controller or plant. |

## Build and emulate

From the repository root with the [compiler image and Node dependencies](../../README.md#run-the-checks) installed, run

```sh
docker run --rm --network none -v "$PWD":/work -w /work matcha-build sh -c \
  'cmake -S firmware/pico -B build/pico -G Ninja -DCMAKE_BUILD_TYPE=Release -DPICO_NO_PICOTOOL=1 && ninja -C build/pico scales machine'
node --test tests/emulator/scales.test.mjs
```

The binaries are in `build/pico/`. The compiler runs offline. The host emulator needs the checksum-verified [RP2040 boot ROM](../../tests/emulator/bootrom.mjs), downloaded on its first run. It checks pulse timing, signed counts, rails, independent timeouts, stuck-low detection, UART configuration and GPIO use. It does not model real UART transmission delays, electrical noise, calibration error or drift.

## Collect a raw trace

For a separately reviewed stage 2 instrument setup, use the original RP2040 Pico and 3.3 V digital interfaces. The only outputs are TX and the three converter clocks. Leave the receiver's transmit wire disconnected. GP1 belongs to the cassette. The logger has no command interface, USB console, storage or retransmission.

| Channel | DOUT input with pull-up | PD_SCK output |
|---|---|---|
| cup | GP2 | GP3 |
| kettle | GP4 | GP5 |
| cassette | GP1 | GP13 |

The [shared reader](hx711.h) clocks 24 signed bits, MSB first, then one more pulse to select A at gain 128 for the next conversion. The logger polls each input independently, reads every ready channel before printing the rows and sleeps 1 ms between scans. Verify the actual RATE setting and cadence on each board. The design target is 80 samples/s per converter. See the [HX711 review](../../docs/research/firmware-review.md).

Capture UART0 TX at **230400 baud, 8 data bits, no parity, one stop bit, no flow control** with the approved isolated receiver. Begin saving plain text before reset. Keep the entire log privately alongside the test series and record the image revision, cell IDs, calibration IDs, reference masses, temperatures and load-change times. Synthetic rows illustrate the CSV format below.

```csv
time_us,channel,seq,status,counts
50167,cup,1,raw,-2000
50218,kettle,1,raw,0
50270,cassette,1,rail,8388607
```

- `time_us` records the local 64-bit microsecond timer at the poll, before clocking the sample. It measures elapsed time since boot. It does not identify the exact conversion edge or host receipt time.
- `seq` starts at 1 separately for each channel and increments for every row including faults. A repeated header indicates a restart. Inspect both sequence numbers and elapsed times. A complete UART sequence alone cannot detect skipped conversions.
- `raw` carries signed 24-bit ADC **counts**. Zero is a possible reading. `rail` preserves −8388608 or 8388607 for diagnosis.
- `timeout` leaves counts blank after 500 ms without a reading, repeating at 500 ms intervals. `stuck_low` leaves counts blank if DOUT fails to return high after pulse 25. The channel waits for high before another transfer, reporting the persistent fault every 500 ms. Other channels continue.

## Stage 2 evidence

Preserve the full startup and five-minute hold traces. Check the proposed 80 SPS capture with the [offline trace checker](../../tools/metrology/README.md#stage-2-raw-capture). Record the independently observed settling interval and mark the sample windows used for each [scale trial](../../tools/metrology/README.md#stage-2--scalescsv). Stop and investigate rail values, timeouts, stuck lines, resets, unexpected cadence or missing records. Keep failed records. Do not interpolate gaps or treat blank fields as zero.

No calibration, filtering or tare is applied on the Pico. Apply the independently established calibration for each installed cell to derive **gross grams** with documented uncertainty. Preserve the initial loaded zero across warm and cold measurements. Do not enter counts into `indicated_g` or use the logger as the independent reference. The stage 2 worksheet and the raw trace are separate records. Stage 4 delivered mass requires a separate calibrated balance.
