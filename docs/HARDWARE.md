# Prototype hardware review

**Revision 03 simulation baseline.** The following estimates and GPIO assignments describe the earlier concept. Use the [physical parts review](research/README.md#physical-parts-review) and the [revision 04 build guide](prototype/README.md) with its [candidate schedule](prototype/parts.csv). In particular, the earlier three load cells, 30 W protection budget, small front lock envelopes and single 200 W band are superseded for physical selection. The earlier BOM is retained to reproduce the simulation assumptions.

[Design](DESIGN.md) · [Costed parts list](bom.csv) · [Functional diagram](wiring.svg) · [Thermal evidence](research/thermal-review.md) · [Sensor review](research/firmware-review.md)

**Simulation and design review only. Keep all actuator connectors absent.** The [Pico brew diagnostic](../firmware/pico/README.md) uses UART0 TX and attempts two signed samples from each of three HX711s. Its brew uses a simulated machine, irrespective of those readings. It implements no power control, continuous sensor acquisition, motion control, interlocks or guard release. A separate scales.bin logger streams raw converter counts, without a controller or simulated plant. No board, wiring harness, protective device, food path or heated assembly has been released for construction.

![Power distribution, hardwired protection, Pico interfaces and actuator groups](wiring.svg)

## Cost of one engineering unit

The [40-line BOM](bom.csv) separates four US retail listings opened on 26 December 2026 UTC from planning allowances. The four listings cover six items including three scale boards. All values are USD. Reference links on allowance rows support technical comparisons only.

| Subsystem | Extended cost |
|---|---:|
| Power conversion and distribution | $249.10 |
| Controller and interfaces | $104.00 |
| Sensors and scales | $224.85 |
| Independent protection | $1,345.00 |
| Water circuit | $389.95 |
| Powder cassette | $235.00 |
| Motion and switching | $361.00 |
| Frame and contact parts | $300.00 |
| **Planning total** | **$3,208.90** |

[Adapter](https://www.bravoelectro.com/gst280a24-c6p.html) $89.10 + [Pico](https://www.adafruit.com/product/4864) $4 + three [HX711 boards](https://www.sparkfun.com/sparkfun-load-cell-amplifier-hx711.html) at $4.95 + [pump](https://www.adafruit.com/product/1150) $24.95 = **$132.90**. The remaining **$3,076** is unquoted. Treat the total as a placeholder until custom fabrication, independent safety controls and test requirements have quotes. Excludes labor, shipping, tax, lab instrumentation, certification, consumables and rework. The new T3, S6 and S7 rows are unquoted placeholders. S2 covers front guard monitoring, C3 the enclosure and S6 the sliding overhead barrier. A separate cabinet and its cost may be needed. CAD envelopes do not establish supplier fit.

## Energy and isolation

The [GST280A24-C6P data sheet](https://www.meanwell.com/Upload/PDF/GST280A/GST280A-SPEC.PDF), pp. 1–3, gives 24 V ±3%, 11.67 A nominal capacity, a Class I C14 input and a C6P plug equivalent to Molex 39-01-2060. **DC negative is connected to frame ground.** Keep the factory supply and its protective earth intact, dry and outside the machine. Do not assume floating outputs, SELV qualification for this installation or limited-power classification. Have a qualified reviewer assess regional ground-fault protection, chassis bonding, return currents, spill barriers and touch temperatures.

| Operating case | Calculated or allocated demand | Consequence |
|---|---|---|
| H1 alone, 2.88 Ω fixed | 200 W and 8.33 A nominal. At 24.72 V, 212.18 W and 8.58 A. | Confirm minimum cold resistance, duty, ambient derating, cable loss and surge. Nominal PWM duty never bounds peak current. |
| Heat with control and protection | Reserve 30 W input for electronics, coils and independent supervision. About 242.2 W at high line. | Before derating, about 38 W below nominal 280 W. Verify S6/S7 holding loads within this budget. This allocation requires proof. The heater must be inhibited during powered motion, filling and release. |
| Motion with heater isolated | Allocate 24 W per stepper branch, 12 V × 3 A / 0.85 = 42.4 W converter input, 24 W combined for valve and shutter, 30 W controls. | Approximately 144.4 W including conservative simultaneous allocations. These values are design budgets. Verify winding demand, coil pull-in and actual efficiency separately. |
| All commands asserted | Over 350 W in the high-line example. | Inhibit conflicting requests independently. Power supply overload protection cannot substitute for this function. |

J1 needs a reviewed mating connector and harness with all required contacts, polarity and face orientation confirmed from the purchased assembly. Check unequal current sharing and connector rise under a lost contact. F1 means a service disconnect plus coordinated DC branch protection. Select conductors, interrupting capacity, creepage, thermal margins, reverse protection, suppression and strain relief after fault-current calculations. Separate motor returns from ADC and bridge returns. Isolate the service computer and prevent simultaneous USB and converter backfeed. Verify unpowered I/O leakage. No loose jumpers, breadboard or logic headers in the load circuit.

## Independent stop and interlocks

S1 represents a separate protective system specified by function. Its implementation, architecture and integrity level require a hazard review. The scheme assumes S1 can veto each request, test K1 and K2 independently and interrupt energy without Pico code. It must remain fail-safe during power loss. A second controller running the same brew model would not establish independence.

| Condition | Required hardwired behavior |
|---|---|
| Cold start, reset, stuck start button or brownout | K1, K2 and KH open. Inhibit every driver, mechanically retain lift, spring-close valve and shutter. Verify feedback and require local manual reset followed by a separate start edge. Reset cannot initiate a brew. |
| Stop pressed, guard defeated, missing cup, leak, stale heartbeat, conflicting requests or invalid monitored circuit | Drop both monitored DC disconnects and heater enable, latch, prevent restart and contain residual discharge. Safety contacts act directly through S1. GPIO sees only a conditioned copy. |
| Prepare for one cycle | Monitor both front bolts and the coded target, then retract S6 and verify full travel. Require supported lift before withdrawing S7 parking pin. S1 permits a cycle only when both are clear. Keep access locked on any discrepancy. See the [CAD sequence](../cad/README.md#the-two-shutters-and-access-sequence). |
| Chilled recipe | Independently isolate KH for the whole cycle. Use an independently monitored mode selector with agreement checking. A physical recipe selector and feedback interface are still unspecified. |
| Heat requested | Require independent liquid coverage, no high-level fault, temperature limits healthy, both outlets closed, no motion, cup and guard secured. KH must isolate heat outside this phase. Low water must prevent heating even when software reports a full vessel. |
| Unexpected heater current or welded switch | Independent current monitor compares switched power to heat permission. Interrupt upstream, check mirrored feedback with each device commanded open, latch discrepancy. A separately mounted manual-reset limit and one-shot thermal link must survive fault conditions. No verified DC cutoff pair or trip setting is available. |
| Lift travel and mixing | Directional end limits and independent overtravel stops inhibit further travel into a stop. Require lower endpoint for mixing, verified standstill for raising, closed guard for all motion and passive anti-drop retention without holding current. |
| End of cycle or fault | Keep access locked until independent safe standstill, stable parked head, isolated loads and no flow are confirmed. A stuck-open gravity valve can still empty the vessel. Keep the hot compartment inaccessible through cool-down. After confirmed parking and isolation, close and verify S6 before separate access release. A stalled lift requires isolated service. |

The [offline guard sequence check](../tools/access/README.md) exercises proposed event order and interlocks. A virtual Done or a measurement of zero speed cannot grant physical access.

Neither the simulated 60 g level indication nor its ideal 110 °C wall disconnect specifies a physical switch setting. The controller's 105 °C wall, 88 °C water, 225 s and 40 kJ limits cannot detect every jacket hot spot. The energy integral estimates commanded power. Qualify actual cutoff placement, hotspot temperature, lag and residual heat under supplier tolerances before any powered trial. See [heating and electrical safety](research/heating-and-electrical-safety.md).

## Signal allocation

Proposed [Pico 1 pinout](https://datasheets.raspberrypi.com/pico/Pico-R3-A4-Pinout.pdf) using the original RP2040 board. Directions are relative to U1. Reserve GPIO at 3.3 V, isolate or translate field wiring in IF1. No 5 V or 24 V signals may reach U1. Hardware bias and separate permissives must keep every request inactive during boot and cable loss.

| GPIO | Header | Direction | Net and function |
|---|---|---|---|
| GP0 | 1 | Out | UART0 TX for local diagnostics |
| GP1 / GP13 | 2 / 17 | In / out | A3 cassette DOUT / PD_SCK |
| GP2 / GP3 | 4 / 5 | In / out | A1 cup DOUT / PD_SCK |
| GP4 / GP5 | 6 / 7 | In / out | A2 kettle DOUT / PD_SCK |
| GP6 / GP7 | 9 / 10 | Out | U3 lift STEP / DIR, positive travel raises head |
| GP8 / GP9 | 11 / 12 | Out / in | UART1 TX / RX to the TMC single-wire interface |
| GP10 / GP11 | 14 / 15 | Out | U4 screw STEP / DIR, normal feed forward only |
| GP12 | 16 | Out | U5 whisk PWM. Fix direction at carrier after validating polarity. |
| GP14 | 19 | In | Conditioned output shaft tach pulses, separate S5 standstill supervision |
| GP15 / GP16 | 20 / 21 | Out | U6 cold pump run / hot valve open requests |
| GP17 / GP18 | 22 / 24 | Out | U6 shutter open / heater PWM requests |
| GP19 | 25 | Out | Cycle permit request to S1, inactive on reset |
| GP20 / GP21 | 26 / 27 | Bidirectional | I²C0 SDA / SCL for U2 and proposed T3 interface, 3.3 V pull-ups only |
| GP22 | 29 | In | S1 overall ready, deassert on loss. Separate from actual contactor state. |
| GP26 / GP27 | 31 / 32 | Analog in | ADC0 water / ADC1 wall NTC divider |
| GP28 | 34 | Out | Dynamic heartbeat to independent window watchdog, static level invalid |

Exclude GP23–25 and GP29 from the header allocation. Keep RUN 30, AGND 33, ADC_VREF 35, 3V3 OUT 36, 3V3_EN 37, VSYS 39 and VBUS 40 for their board functions. GND pins are 3, 8, 13, 18, 23, 28 and 38. Keep SWD service-only. PS3 and the 3.3 V rail need a complete current, sequencing and noise budget.

U2 is a [TCA9555](https://www.ti.com/lit/ds/symlink/tca9555.pdf), address 0x20 with all address inputs low. Ports [start as inputs with weak pull-ups](https://www.ti.com/product/TCA9555). Read monitored status through line-supervised conditioning. Loss of field power or an open wire must never look healthy. Use active-low assertions with external bias and fault detection. Keep P16/P17 high until safe initialization and leave the interrupt output unused. A stalled I²C bus, stale image or readback mismatch invalidates the cycle and heartbeat.

| Port 0 status | Meaning | Port 1 | Meaning |
|---|---|---|---|
| P00 | Guard locked | P10 | Independent heater level OK |
| P01 | Emergency stop loop healthy | P11 | K1 and K2 monitored closed summary |
| P02 | Bowl seated | P12 | KH closed feedback |
| P03 | Tray dry | P13 | Heater current detected |
| P04 | Dry shutter closed | P14 | Drive and level monitor healthy |
| P05 | Hot valve closed | P15 | Start button edge |
| P06 | Lift at top | P16 | Output request, lift driver enabled low |
| P07 | Lift at bottom | P17 | Output request, auger driver enabled low |

The [controller input contract](../firmware/core/brew.h) needs a future physical adapter. Combine GP22, communications health and S1 diagnostics for chainOk. Monitor actual closure separately against the commanded state. S1 must see individual contacts, overfill, overspeed and travel stops directly. P13 is measured current, independent of GP18. A future interface must capture pulses over a defined PWM observation window, verify on and off behavior and test missed pulses. The I²C status copy cannot provide the fast trip. The proposed T3 outlet channel needs separate sensing from the kettle probes, a unique bus address, bounded latency, timestamps, diagnostics and validated contact materials. A stuck shared bus must invalidate the cycle. A second, independent lab thermometer and reference weights stay outside the controller loop.

## Qualification by subsystem

**Three balances.** Cup LC1, kettle LC2 and cassette LC3 each provisionally use the [1 kg TAL221](https://cdn.sparkfun.com/assets/9/9/a/f/3/TAL221.pdf). Keep actual supported mass including fixtures below capacity. Provide mechanical overload stops, thermal isolation and flexible strain-relieved connections. The operating range ends at 40 °C. A 5 °C rise permits 0.5 g zero shift, and rated repeatability alone is ±0.5 g. Both exceed the 0.10 g powder goal. Reject or replace the cell if independent repeatability and thermal-cycle tests fail. Never zero away drift mid-dose. Confirm the entire dry mechanism including the actuator and lead forces lies within the 50–800 g tare window. Include removable grips in the cup tare. Calibrate a known empty platform, verify the nominal 300 ±5 g cup assembly and independently establish the cold, empty kettle tare. A full vessel cannot be detected reliably if automatically tared on boot.

The [load budget](../cad/loads.md) flags a second problem before accuracy testing. The bare assembly in the CAD estimate is too light for the modeled cup check and the dry mechanism already exceeds the assumed 450 g before adding drives. Weigh the actual removable carrier and complete cassette. Do not widen the admission window or add ballast to make a simulated tare agree. Any change to the calibrated nominal needs new wrong-cup and capacity tests.

Check each [HX711](https://cdn.sparkfun.com/datasheets/Sensors/ForceFlex/hx711_english.pdf) board revision. Use 3.3 V digital supply, a documented bridge supply and measured excitation. Verify RATE high and effective sample cadence on all three modules. Channel A gain 128 takes 25 pulses. Allow converter settling after reset and fresh samples for the 32-reading window, nominally 0.4 s at 80 SPS. With assumed 3.3 V bridge excitation, 1 mV/V sensitivity gives 3.3 µV/g. The quoted 90 nV RMS at 80 SPS corresponds to 0.027 g RMS before mechanical and thermal errors. Verify supply, gain, density of samples and dead-time in hardware.

**Water.** Start with the [1150](https://www.adafruit.com/product/1150) on the cold side only. It lists a 27 mm motor diameter, 72 mm total length, 12 V, 200–300 mA and at most 100 mL/min. At 1.5 g/s, 80 g takes 53.3 s. Verify the complete pump head, priming, startup current, tube wear and siphon break. A 150 mL tank feeds a separately vented 150 mL kettle. For a 56 mm bore, nominal 80 mL depth is 32.5 mm and 60 mL depth is 24.4 mm. The [CAD](../cad/machine.py) places an 11 mm bond band at 11–22 mm above the floor. Uniformly applying 200 W over π × 60 × 11 mm² implies **9.65 W/cm²** before seams or voids. At 60 mL the ideal waterline clears its upper edge by only 2.4 mm. Treat the band as a space reservation. Verify local watt density, tilt, spreading, dry fault response and supplier limits.

**Reconcile CAD with simulation before heating.** The nominal unported kettle shell occupies π × (30² × 69 − 28² × 67) mm³ ≈ 30.1 cm³. At an assumed 7.9 g/cm³ it would weigh about 238 g before lid, spreader or fittings. The [simulation](../sim/kettle.h) assumes 90 g and 45 J/K. At the same specific heat, this shell alone would contribute about 119 J/K. Remeasure and refit the thermal model, or redesign the vessel, before relying on timeouts or coasting predictions.

The [supplier comparison](research/heater-options.md) and [336-case study](RESULTS.md#heater-screen) leave H1 and S3 unresolved. The [technical request](HEATER-RFQ.md) has not been sent.

Keep the vent free and protect against overfill. T1 and T2 use [10 kΩ, beta 3950 and 2.2 kΩ](../firmware/core/ntc.h) as simulation assumptions. Specify separate probe constructions, reference loading and calibration. Open and short checks cannot detect every detachment.

V1 must work at near-zero differential pressure, close on loss of energy and signal actual closure. Prove 60 g delivery within 18 s as head declines, including valve lag and retained volume. At 6 g/s a 250 ms delay alone adds 1.5 g. About 20 g stays hot after dispensing. It represents only 8.1 mm nominal depth in the 56 mm bore. Check the outlet remains effective at low head. Drain after cooling and isolation. Require secondary containment beyond the small drip tray for both 150 mL vessels and the cup, with displacement and slosh margin. Verify protection against leakage into the load cells, electronics and operator area.

**Motion.** U3/U4 [TMC2209](https://www.analog.com/en/products/TMC2209.html) carriers need 3.3 V logic, protected motor rails and verified sense resistors. The 29 V upper supply specification leaves just 4.28 V above the high-line example. Validate regeneration and transient control. [UART §§4–5](https://www.analog.com/media/en/technical-documentation/data-sheets/TMC2209_datasheet_rev1.09.pdf) uses MS1 as address bit 0 and MS2 as bit 1. Reserve addresses 0 and 1 for lift and feed. Check onboard series resistors, echo, address straps, readback and active-low enable bias. The firmware assumes 0.11 Ω external sensing. An axis must remain mechanically safe when disabled.

The [RS-385SH-2270 comparison](https://blixnet.mx/ops/data/products/7478/SH-385_HOJA_DATOS.pdf) gives 9,800 rpm free and 3.9 A stall at 12 V. The [Pololu 4037](https://www.pololu.com/product/4037) carrier lists about 1.1 A continuous and a 2 A default limit with 5 V on SLEEP. Verify the limit at the actual logic voltage. Current limiting may prevent starting, and cannot prevent unloaded overspeed. Measure start, jam, rundown, thermal rise and loaded speed at 600 and 2,000 rpm. Resolve any reduction ratio and independent speed protection before running. Verify the 40 mm tool and 8 mm offset through the full 70 mm lift, including coupling retention, head deflection and bowl misalignment. Confirm that the common feed drive actually agitates, meters and wipes the 0.60 mm screen without contaminating the bowl.

**Release remains blocked** pending reviewed schematics, selected DC protective components, electrical and thermal fault qualification, independent containment and guarding tests, measurement capability, and supplier documentation for every wetted, powder and drip-back surface. The [cleaning review](research/food-review.md) excludes hobby prints in these areas. No power, food or safety approval follows from a passing simulation.
