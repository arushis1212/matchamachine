# 04C · Preferred geometry for supplier review

![Room reserved for a deeper custom vessel, heater and probes](custom.png)

[Assembly STEP](custom.step) · [Geometric checks](custom-checks.txt) · [Drain study](custom-drain.csv) · [Thermal study](../../docs/prototype/VESSEL.md) · [Unsent request](../../docs/HEATER-RFQ.md)

**Keep this model unpowered.** It replaces the failed [04B film pair](README.md) with a space request for a complete, open-vented, protected vessel. There is no confirmed heater for this geometry. Both versions share the same frame, scales, valve, cup, lift, barrier, drive and [unresolved access constraints](README.md#access-and-protection). The 04B STEP and results are preserved for comparison.

## Differences from 04B

| Feature | 04B, films rejected | 04C, inquiry only |
|---|---|---|
| Inside floor and wall height | 110 × 110 × 18 mm | 70 × 70 × 38 mm |
| Base centre X, Y, Z | 205, −16, 270 | 185, −16, 270 |
| LC2 receptor X, Y, Z | 205, −16, 216 | 185, −16, 216 |
| Nominal heater space | Two 100 × 50 × 1.6 films | Single 60 × 60 × 10 mm allowance centered on the dry underside |
| Slotted 0.5 mm shell at 7.9 g/cm³ | 80.00 g | 62.15 g before fittings |
| Feed opening elevation | 308 mm | 333 mm |
| Front operator device | Pilz 400453 stop | [G1000001](../../docs/research/safety-parts.md#operator-controls-and-park-proof) with 570351 cable, replacing both stop and cord |

The new pan's low edge remains near X149.5. Both pans pitch uphill 3° toward +X with a 12 × 2 mm outlet and 0.5 mm sill. Shifting the weighing module inboard reduces the hypothetical 150 g valve moment from 0.206 to 0.177 N·m. The actual load and mounting reaction remain unknown. Nominal clearance between each rail and heater space is 2 mm. A 200 W element covering all 36 cm² would average **5.56 W/cm²**. This is a significant heat-flux penalty. No spreader, hot spot, surface wattage or temperature has been qualified. A supplier may need to change the dimensions.

The red slab on the left reserves the pushbuttons and operator projection. The adjacent 293 mm tall housing is shown nominally. Check cable exit, stand-off, body access and stop reach independently. The gold cylinders above the pan are two independent Ø25 × 75 mm mounting allowances, centered at X167 and Y−33, +1 starting at Z316. These are for evaluating [Gicar probes](../../docs/research/wet-parts.md). They omit supports, insulators, wiring, reference electrodes, sensing tips and service tooling. The inlet and enclosure do not provide a qualified air gap or steam path.

## Why go deeper?

Using 1 g/mL and a perfectly flat floor at 3°, [the same calculation](drain.py) gives the following results.

| Quantity | 04B | 04C |
|---|---:|---:|
| Low-edge depth at 80 g | 9.49 mm | 18.16 mm |
| High-edge depth at 70 g | 2.90 mm | 12.45 mm |
| Change in indicated depth from 70 to 80 g | 0.83 mm | 2.04 mm |
| Low-edge shift for 3° to 3.5° tilt | 0.48 mm | 0.31 mm |
| High-edge depth at 20 g | 0 mm | 2.25 mm |
| Freeboard at 80 g | 8.51 mm | 19.84 mm |
| Ideal time from 80 to 20 g, coefficient 0.65, no added head | 12.08 s | 8.89 s |

The smaller pan improves static discrimination. It also drains faster in this calculation, which tightens the shutoff requirement. The same downstream tail could still retain 2.12 mL at an assumed 8 mm bore. Neither the [valve](../../docs/research/wet-parts.md) nor the thermal model predicts that transient. Heating must stay inhibited during discharge, even when the floor appears covered. The initial 70 g and 80 g comparison is a sensitivity study. Independent trip points require measured uncertainty, hysteresis and coverage. Prove the worst overflow against the maximum upstream inventory and a separate passive catch.

## Regenerate from this directory

```sh
python -B layout.py --custom
python -B verify.py --custom
python -B view.py --custom
python -B drain.py
```

The final command generates both drainage tables. The [shared checker](verify.py) reopens 142 solids across 94 components, checks both lift stops and repeats the head, hatch withdrawal and shield travel screens. Neither version includes a qualified safety system or any verified manufactured interfaces.
