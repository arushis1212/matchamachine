# Build guide · revision 04

**Start with the unpowered fixture and separate balances.** The working software drives a simulated machine. No physical machine has been built, powered or qualified. The optional commercial kettle stays intact at a separate station. The automatic version needs a protected vessel, validated scale interfaces, a mechanically restrained tool and an independently tested protective system.

| Goal | Use | Stop point |
|---|---|---|
| Print a working mechanical fixture | [Dry scale jig and fasteners](../../cad/rev04/JIG.md) | Fit checks with a dummy beam or light, inert loads on a verified sensor |
| Measure transfer and supported loads | [04A instruments and procedure](BENCH-KIT.md) · [Six purchase references](bench.csv) | Independent dry and cold tests, no automatic dosing |
| Compare hot water manually | [Separate US kettle and spot thermometer](BENCH-KIT.md#separate-hot-reference) | No pouring over a scale or into the prototype |
| Review an automatic design | [04C drawing and STEP](../../cad/rev04/CUSTOM.md) · [Cabinet layout](../../cad/rev04/CABINET.md) · [29 candidates](parts.csv) | Supplier and safety review only |
| Understand the discarded design | [04B drawing](../../cad/rev04/README.md) · [Two-film tests](HEAT-TEST.md) | Do not buy or power the films for this design |

## First physical build

**[Download the print kit](matcha-04-dry-kit.zip)** with the files, illustrated guide and hardware list. Run `make dry-kit` from the repository root or use `python3 tools/dry_kit.py` to regenerate it. No CAD installation is needed.

1. **Print one each** of the [base](../../cad/rev04/jig_base.stl), [dummy beam](../../cad/rev04/jig_dummy.stl), [pan](../../cad/rev04/jig_pan.stl) and [cap](../../cad/rev04/jig_cap.stl) at 100% in millimetres. The [assembly drawing](../../cad/rev04/jig.png) shows the stack. Use four M3 × 16 socket cap screws and four M3 hex nuts. Check that the 100 × 60 mm base rests flat, the moving fasteners clear by 1.2 mm nominal and the top sits at 28.8 mm. Keep loads off the printed dummy.
2. **If practicing with a real beam**, verify the hole pattern first. The sensor version uses two M3 × 10 screws at the wired end and two M3 × 16 with nuts at the free end. [SparkFun SEN-14727 and SEN-13879](../../cad/rev04/JIG.md#optional-raw-data-exercise) list at $19.45 together, excluding the logger. The transducer alone allows ±0.05 g repeatability error. That exceeds the 0.03 g allocation for a tea channel. Never use this jig for a cup, water or an automatic dose.
3. **Measure independently.** With the calibrated [A&D EJ-123 and EJ-1202](BENCH-KIT.md), record empty gross masses before adding anything. Transfer about 2 g of an inert dry surrogate over a catch tray away from instruments. Weigh the boat before filling, after filling and after transfer. Weigh the destination before and after. Record 60 g and 80 g cold water trials separately. Use a properly sized alternate platform for unstable or oversized assemblies and review its data separately.
4. **Keep raw evidence.** Copy [measurements.csv](measurements.csv) to private storage. The [log guide](../../tools/bench/README.md) defines the fields and uncertainty assumptions. Run `python3 -B tools/bench/check.py /path/to/measurements.csv` from the repository root. Begin with at least two comparable trials to obtain a sample standard deviation. Preserve failed trials. A readable report cannot approve the [bench stages](../BENCH.md).

![Exploded print stack and dry sensor fit](../../cad/rev04/jig.png)

## Why the automatic design changed

**Heat.** Two Thermo TECH 3326100 films failed all 32 nominal-power cases with the existing controller. In the degraded contact study 235 cases met the drink goals while the model placed a film above 150 °C. These are warnings from an idealized model, not physical temperature predictions beyond material limits. A common wall signal missed the local hazard. The [stock heater and complete-appliance search](../research/integrated-parts.md) produced no verified drop-in replacement.

**Preferred inquiry.** Request a complete vented 24 V DC vessel near 200 W for an 80 g charge. [04C](../../cad/rev04/CUSTOM.md) improves level separation at the cost of higher heat flux. [The new simulation](VESSEL.md) shows a 1 °C change in transfer loss can break the recipe. The [qualification request](../HEATER-RFQ.md) is unsent. Thermowatt is a lead only. Do not substitute another unverified foil, increase voltage or relax the trips.

**Scales.** Reserve two Sartorius WZB1403-NC modules for cup and dry assembly and an A&D AD-4212C-3000 for the vessel. See [exact interfaces, masses and limitations](../research/scale-parts.md#oem-route-if-automatic-integration-remains-necessary). The bench balances stay independent. None of the three OEM modules produces HX711 counts. Do not connect RS-232 directly to a Pico or reuse the 80 samples/s stop algorithm. First capture isolated digital readings with device time or host timestamps, valid units, overload and stability status and independent reference masses. Reject stale or missing samples. Measure settling after small feed pulses with the drive stopped. Repeat with lead loops and temperature changes before redesigning dose control.

**Valve.** The [A.u.K. Müller 46.008.101](../research/wet-parts.md) needs confirmed suffix, flow, feedback, hot-water coverage and a real mounting solution. Check the 120 mm horizontal offset from LC2 in 04C. Include bending moments and every retained drop. Compare drained mass with source loss and receiver gain through closure and 30 seconds afterward. A draining tail can add more than 2 g. Aim for a seat directly above the receiver if residual variation cannot fit the budget. The proposed Gicar probes lack verified trip discrimination, independent electronics and safe fault response.

**Protection.** The [Pilz, Siemens and Miki selections](../research/safety-parts.md) define a separate evaluation, beginning with an inert load under qualified supervision. One bistable guard lock has two monitored outputs. It still provides one physical locking point. The [earlier two-pin checks](../../tools/access/README.md) cannot be used to clear it. The [external cabinet](../../cad/rev04/CABINET.md) includes no validated power wiring or heater disconnect. Its protective supply is separate from machine loads. The front control station, guard lock, parked tool proof, independent standstill, brake, drop arrest, level, thermal protection, interruption, manual reset and safe recovery must be evaluated together.

## Cost and purchasing limits

Listings checked 26 December 2026 UTC. US bench supply and 110–120 V service assumed for the optional kettle. Confirm local nameplates, stock and certificates before selection. Prices exclude tax, freight, fixtures, calibration and engineering. No orders, quotes or supplier approvals exist.

| Priced subset | Observed amount | Remaining cost |
|---|---:|---|
| B01 + B02, manual balances | $856.25 | Lab receivers, suitable verification masses and calibration |
| Same two plus optional B05 + B06 | $1,155.20 | Includes the previous row. A hot receiver is extra |
| OEM scale path | $4,464 budget for LC2 | Both Sartorius modules, matched supplies, data interfaces and mounts |
| Guard group with 04B stop | $1,754.09 + €336.00 | Lock cable, supports, separate commands, cabinet and supply |
| Guard group with 04C operator station | $1,480.97 + €336.00 | Replaces $273.12 of stop and cord with unpriced G1000001 and 570351 |
| Motion, priced item only | $926.78 provisional | Monitor, encoder, brake, controller, retention and integration |
| Single level-interface comparison | $222.16 | No qualified pairing, no second channel included |
| Rejected 04B films and two proposed supervisory units | £41.32 + $1,866.56 | No valid disconnect, independent probes or one-shots. Exclude from 04C |

Use [bench.csv](bench.csv) for independent instruments. In [parts.csv](parts.csv), `quote` means a price is missing, `budget` is provisional, `hold` means technical proof is outstanding, `reject` preserves a failed option and `inquiry` has no confirmed order code. Blank prices are unknown. Links and supporting reviews are included for every line. Quantities refer to the stated comparison. Avoid adding alternatives, mixing currencies or carrying forward the old [03 budget](../bom.csv). A fully priced machine total is unavailable.

## Before going further

The current evidence stops at drawings, numerical tests and an empty physical log. Mechanical restraint, spill capture, hygienic materials, supplier drawings, independent electrical design and measured performance remain unresolved. Keep food, live actuator wiring and in-machine heat out of this build. Use the [bench release criteria](../BENCH.md) and keep the automatic outputs physically absent until the applicable independent reviews and tests are completed.
