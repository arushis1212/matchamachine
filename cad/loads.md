# Supported mass of the three weighing assemblies

The current STEP leaves **two tare questions open**. The modeled cup falls short of the controller's start window. The cassette exceeds the simulated empty mass for the material choices below, even before counting the drives. These are static sensitivity calculations. None of the three cells has a demonstrated load margin.

## What the controller would see

- **LC1 · Cup.** With the platform zeroed, the shell, standoffs and grips give **207.7–236.7 g** against the 295–305 g check. To reach 300 g the removable carrier and attachments in [BOM C1](../docs/bom.csv) would have to contribute **63.3–92.3 g**, depending on materials. The STEP has no separate locating carrier. Verify the actual removable assembly and repeat the extraction check if the geometry changes. Counting the permanently supported plate toward the removable tare would be an error.
- **LC2 · Kettle.** The ported shell alone gives 237.1 g at 7.9 g/cm³. The controller expects the cold empty fixture to read within ±1 g of its separately established zero. The shell, lid and platform remain physically supported. The 80 g batch case leaves **545.6–556.6 g** before the 1 kg rating for the entire unknown package and all other loads. The 150 g case is a static fill check only. The controller trips above 84 g after the initial check.
- **LC3 · Dry cassette.** The illustrative empty subtotal is **512.2–536.5 g** versus the simulator's 450 g. The 50–800 g start check includes powder. At 6 g the remaining allowance to 800 g is **257.5–281.8 g** for both drives, all unresolved hardware and any other indicated load. At 19.2 g it is **244.3–268.6 g**. Changing just the upper deck from aluminium to steel gives 891.0–915.2 g empty before drives, already above the start check. Measure the completed deck with its heaviest intended charge before adopting a material or buying drives.

## Physical load on each cell

Each subtotal includes the free-end plate or deck. The last column subtracts that subtotal from the provisional 1,000 g TAL221 capacity. Its lower number uses the heavier material case. **All unresolved masses and any reserve must still come out of this remainder.** Taring changes the indicated value only.

| Cell | Static case | Subtotal (g) | Remainder to 1 kg (g) |
|---|---|---:|---:|
| LC1 | Modeled cup + 62 g serving | 335.8–370.0 | 630.0–664.2 |
| LC1 | 300 g target cup + 62 g serving | 428.2–433.3 | 566.7–571.8 |
| LC1 | 305 g cup + 90 g net | 461.2–466.3 | 533.7–538.8 |
| LC2 | Empty | 363.4–374.4 | 625.6–636.6 |
| LC2 | 80 g batch | 443.4–454.4 | 545.6–556.6 |
| LC2 | 150 g nominal vessel fill | 513.4–524.4 | 475.6–486.6 |
| LC3 | Empty | 512.2–536.5 | 463.5–487.8 |
| LC3 | 6 g powder | 518.2–542.5 | 457.5–481.8 |
| LC3 | 19.2 g powder | 531.4–555.7 | 444.3–468.6 |

The 62 g serving combines 60 g of water and 2 g of powder. The 305 + 90 g case combines the controller's upper cup and net checks. Both target-cup cases replace the entire modeled removable group. For LC2 use 1 g/mL for the 150 mL example. For LC3, 40 mL × 0.48 g/mL illustrates a heavier charge using the [design study](../docs/DESIGN.md) assumptions. This excludes possible powder already in the screw and does not establish usable volume or maximum fill.

## Volume ledger

The calculation reads named components from [machine.step](machine.step). Each cubic centimetre is 1,000 mm³. For sensitivity only, multiply the unrounded volume by 7.8–8.0 g/cm³ for solid steel, 2.6–2.8 for solid aluminium and 0.95–1.45 for solid polymer. These are illustrative inputs, independent of display colour. No alloy, polymer, thickness, void fraction or purchased mass has been verified. The endpoints put all assigned densities low or all high together. They are not confidence intervals.

| Load path | STEP names | Volume (cm³) | Scenario | Mass (g) |
|---|---|---:|---|---:|
| LC1 shell | `cup` | 20.549 | Steel | 160.3–164.4 |
| LC1 removable grips | `cup_grip_-1`, `cup_grip_1`, `cup_standoff_-1`, `cup_standoff_1` | 49.886 | Polymer | 47.4–72.3 |
| LC1 platform | `cup_plate` | 25.447 | Al | 66.2–71.3 |
| LC1 unresolved | `cup_isolator` | 0.384 | Unknown | Open |
| LC2 shell | `kettle` | 30.015 | Steel | 234.1–240.1 |
| LC2 lid | `vented_lid` | 12.554 | Steel | 97.9–100.4 |
| LC2 platform | `kettle_plate` | 12.076 | Al | 31.4–33.8 |
| LC2 thermal package | `heater_bond`, `spreader`, `thermal_jacket` | 52.945 | Unknown | Open |
| LC2 plumbing | `outlet_tube`, `NC_valve`, `nozzle` | 4.468 | Unknown | Open |
| LC2 unresolved | `kettle_isolator` | 0.384 | Unknown | Open |
| LC3 upper deck | `cantilever_-1` | 72.830 | Al | 189.4–203.9 |
| LC3 supports | `drive_foot`, `saddle` | 10.570 | Al | 27.5–29.6 |
| LC3 container | `hopper_tube`, `dry_lid` | 24.170 | Steel | 188.5–193.4 |
| LC3 feed | `feed_screw`, `stirrer`, `wiper_collar`, `sweep_bar` | 8.578 | Steel | 66.9–68.6 |
| LC3 gate | `gate_seat`, `isolation_gate`, `gate_stem`, `gate_shoe`, `shoe_tab_-1`, `shoe_tab_1` | 5.124 | Steel | 40.0–41.0 |
| LC3 drives | `auger_drive`, `gate_actuator` | 35.614 | Unknown | Open |
| LC3 unresolved | `dry_free`, `mesh_0p6`, `lid_grip` | 1.905 | Unknown | Open |

Open rows are **volume only**. A solid cylinder reserved for a motor, valve or hollow pipe cannot give its mass. The jacket and heater package include unspecified construction. The mesh disc ignores openings. Weigh these items, pads, grip hardware, seals, couplings, sensors, cable reactions and any omitted fasteners on their actual load paths. Include any retained material.

The beams and their fixed pads, lower frames, fixed and moving guards, catch tray, lift, roof-mounted vent cowl, cold tank and pump are excluded. This assumes the clearances and air gaps described in the [CAD notes](README.md) hold. No calculation here covers off-axis moments, shock, heating, hose or lead bias, mixing forces or overload stops. Confirm each loaded fixture independently under the [bench protocol](../docs/BENCH.md). A capacity check alone cannot establish dose resolution or repeatability.

## Reproduce

Use the [CAD environment](requirements.txt) from this directory. `python load_budget.py` prints the report. `python load_budget.py --check` compares it to this file. Recheck the supported parts, material assumptions and constants after any design or controller change.

Inputs come from the [three balance definitions](../docs/HARDWARE.md), [controller admission checks](../firmware/core/brew.cpp), [simulated tare values](../sim/machine.cpp) and [default 6 g charge](../sim/machine.h). This calculation changes none of those inputs.
