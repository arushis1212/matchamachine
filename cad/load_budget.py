"""Offline mass sensitivity for the three free ends of the concept 03 beams."""
import argparse
from pathlib import Path

import cadquery as cq

CAD = Path(__file__).resolve().parent
CAPACITY = 1000
CUP_TARGET = 300
CASSETTE_LIMIT = 800
STEEL = (7.8, 8.0)
ALUMINIUM = (2.6, 2.8)
POLYMER = (0.95, 1.45)

# Each entry lists the STEP solids on one load path, counted once. A None
# density marks unresolved packaging volumes, never a prediction of zero mass.
GROUPS = {
    "LC1 shell": (STEEL, "cup"),
    "LC1 removable grips": (POLYMER, "cup_grip_-1 cup_grip_1 cup_standoff_-1 cup_standoff_1"),
    "LC1 platform": (ALUMINIUM, "cup_plate"),
    "LC1 unresolved": (None, "cup_isolator"),
    "LC2 shell": (STEEL, "kettle"),
    "LC2 lid": (STEEL, "vented_lid"),
    "LC2 platform": (ALUMINIUM, "kettle_plate"),
    "LC2 thermal package": (None, "heater_bond spreader thermal_jacket"),
    "LC2 plumbing": (None, "outlet_tube NC_valve nozzle"),
    "LC2 unresolved": (None, "kettle_isolator"),
    "LC3 upper deck": (ALUMINIUM, "cantilever_-1"),
    "LC3 supports": (ALUMINIUM, "drive_foot saddle"),
    "LC3 container": (STEEL, "hopper_tube dry_lid"),
    "LC3 feed": (STEEL, "feed_screw stirrer wiper_collar sweep_bar"),
    "LC3 gate": (STEEL, "gate_seat isolation_gate gate_stem gate_shoe shoe_tab_-1 shoe_tab_1"),
    "LC3 drives": (None, "auger_drive gate_actuator"),
    "LC3 unresolved": (None, "dry_free mesh_0p6 lid_grip"),
}


def read_volumes():
    assembly = cq.Assembly.load(str(CAD / "machine.step"))
    if len(assembly.children) != 117 or len(assembly.toCompound().Solids()) != 165:
        raise ValueError("Review load paths after the assembly change")
    volumes, seen = {}, set()
    for label, (_, names) in GROUPS.items():
        volumes[label] = 0.0
        for name in names.split():
            if name in seen:
                raise ValueError(f"Duplicate supported component {name}")
            seen.add(name)
            shape = assembly.objects[name].toCompound()
            if not shape.isValid() or not shape.Volume() > 0:
                raise ValueError(f"Invalid supported component {name}")
            volumes[label] += shape.Volume() / 1000.0
    return volumes


def span(pair):
    return f"{pair[0]:.1f}–{pair[1]:.1f}"


def remainder(limit, pair):
    return limit - pair[1], limit - pair[0]


def report(volumes):
    rows = []
    masses = {}
    for label, (density, names) in GROUPS.items():
        volume = volumes[label]
        if density:
            masses[label] = tuple(volume * d for d in density)
            values = span(masses[label])
            material = {STEEL: "Steel", ALUMINIUM: "Al", POLYMER: "Polymer"}[density]
        else:
            material, values = "Unknown", "Open"
        parts = ", ".join(f"`{part}`" for part in names.split())
        rows.append(f"| {label} | {parts} | {volume:.3f} | {material} | {values} |")

    def total(channel, contents=0, omit=()):
        return tuple(contents + sum(pair[i] for key, pair in masses.items()
                                    if key.startswith(channel) and key not in omit)
                     for i in (0, 1))

    cup = total("LC1", omit=("LC1 platform",))
    dry = total("LC3")
    steel_deck = tuple(part + density * volumes["LC3 upper deck"] for part, density in
                       zip(total("LC3", omit=("LC3 upper deck",)), STEEL))
    full_powder = 40 * 0.48
    cases = [
        ("LC1", "Modeled cup + 62 g serving", total("LC1", 62)),
        ("LC1", "300 g target cup + 62 g serving", total("LC1 platform", CUP_TARGET + 62)),
        ("LC1", "305 g cup + 90 g net", total("LC1 platform", 305 + 90)),
        ("LC2", "Empty", total("LC2")),
        ("LC2", "80 g batch", total("LC2", 80)),
        ("LC2", "150 g nominal vessel fill", total("LC2", 150)),
        ("LC3", "Empty", dry),
        ("LC3", "6 g powder", total("LC3", 6)),
        ("LC3", f"{full_powder:.1f} g powder", total("LC3", full_powder)),
    ]
    cases_table = []
    for channel, desc, subtotal in cases:
        cases_table.append(f"| {channel} | {desc} | {span(subtotal)} | "
                           f"{span(remainder(CAPACITY, subtotal))} |")

    return f"""# Supported mass of the three weighing assemblies

The current STEP leaves **two tare questions open**. The modeled cup falls short of the controller's start window. The cassette exceeds the simulated empty mass for the material choices below, even before counting the drives. These are static sensitivity calculations. None of the three cells has a demonstrated load margin.

## What the controller would see

- **LC1 · Cup.** With the platform zeroed, the shell, standoffs and grips give **{span(cup)} g** against the 295–305 g check. To reach 300 g the removable carrier and attachments in [BOM C1](../docs/bom.csv) would have to contribute **{span(remainder(CUP_TARGET, cup))} g**, depending on materials. The STEP has no separate locating carrier. Verify the actual removable assembly and repeat the extraction check if the geometry changes. Counting the permanently supported plate toward the removable tare would be an error.
- **LC2 · Kettle.** The ported shell alone gives {volumes["LC2 shell"] * 7.9:.1f} g at 7.9 g/cm³. The controller expects the cold empty fixture to read within ±1 g of its separately established zero. The shell, lid and platform remain physically supported. The 80 g batch case leaves **{span(remainder(CAPACITY, total("LC2", 80)))} g** before the 1 kg rating for the entire unknown package and all other loads. The 150 g case is a static fill check only. The controller trips above 84 g after the initial check.
- **LC3 · Dry cassette.** The illustrative empty subtotal is **{span(dry)} g** versus the simulator's 450 g. The 50–800 g start check includes powder. At 6 g the remaining allowance to 800 g is **{span(remainder(CASSETTE_LIMIT, total("LC3", 6)))} g** for both drives, all unresolved hardware and any other indicated load. At {full_powder:.1f} g it is **{span(remainder(CASSETTE_LIMIT, total("LC3", full_powder)))} g**. Changing just the upper deck from aluminium to steel gives {span(steel_deck)} g empty before drives, already above the start check. Measure the completed deck with its heaviest intended charge before adopting a material or buying drives.

## Physical load on each cell

Each subtotal includes the free-end plate or deck. The last column subtracts that subtotal from the provisional 1,000 g TAL221 capacity. Its lower number uses the heavier material case. **All unresolved masses and any reserve must still come out of this remainder.** Taring changes the indicated value only.

| Cell | Static case | Subtotal (g) | Remainder to 1 kg (g) |
|---|---|---:|---:|
{chr(10).join(cases_table)}

The 62 g serving combines 60 g of water and 2 g of powder. The 305 + 90 g case combines the controller's upper cup and net checks. Both target-cup cases replace the entire modeled removable group. For LC2 use 1 g/mL for the 150 mL example. For LC3, 40 mL × 0.48 g/mL illustrates a heavier charge using the [design study](../docs/DESIGN.md) assumptions. This excludes possible powder already in the screw and does not establish usable volume or maximum fill.

## Volume ledger

The calculation reads named components from [machine.step](machine.step). Each cubic centimetre is 1,000 mm³. For sensitivity only, multiply the unrounded volume by 7.8–8.0 g/cm³ for solid steel, 2.6–2.8 for solid aluminium and 0.95–1.45 for solid polymer. These are illustrative inputs, independent of display colour. No alloy, polymer, thickness, void fraction or purchased mass has been verified. The endpoints put all assigned densities low or all high together. They are not confidence intervals.

| Load path | STEP names | Volume (cm³) | Scenario | Mass (g) |
|---|---|---:|---|---:|
{chr(10).join(rows)}

Open rows are **volume only**. A solid cylinder reserved for a motor, valve or hollow pipe cannot give its mass. The jacket and heater package include unspecified construction. The mesh disc ignores openings. Weigh these items, pads, grip hardware, seals, couplings, sensors, cable reactions and any omitted fasteners on their actual load paths. Include any retained material.

The beams and their fixed pads, lower frames, fixed and moving guards, catch tray, lift, roof-mounted vent cowl, cold tank and pump are excluded. This assumes the clearances and air gaps described in the [CAD notes](README.md) hold. No calculation here covers off-axis moments, shock, heating, hose or lead bias, mixing forces or overload stops. Confirm each loaded fixture independently under the [bench protocol](../docs/BENCH.md). A capacity check alone cannot establish dose resolution or repeatability.

## Reproduce

Use the [CAD environment](requirements.txt) from this directory. `python load_budget.py` prints the report. `python load_budget.py --check` compares it to this file. Recheck the supported parts, material assumptions and constants after any design or controller change.

Inputs come from the [three balance definitions](../docs/HARDWARE.md), [controller admission checks](../firmware/core/brew.cpp), [simulated tare values](../sim/machine.cpp) and [default 6 g charge](../sim/machine.h). This calculation changes none of those inputs.
"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Compare report to loads.md")
    args = parser.parse_args()
    output = report(read_volumes())
    if args.check:
        if output != (CAD / "loads.md").read_text(encoding="utf-8"):
            raise SystemExit("Mass report changed. Review STEP and inputs before regenerating.")
        print("Mass report matches loads.md")
    else:
        print(output, end="")
