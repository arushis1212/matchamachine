# Request for technical qualification and budget pricing

**Unsent draft · 26 December 2026 · Evaluation on paper only**

To the applications engineering team,

Can you supply a protected, open-vented vessel assembly for a single-serving hot-water dispenser? We seek a feasibility assessment and an indicative quotation. No fabrication, paid engineering or shipment is authorized. Please identify any part of the assembly that another supplier would have to qualify.

## Operating envelope

| Item | Proposed design basis |
|---|---|
| Service | Fresh potable water only. One supervised cycle, then cooling, draining and cleaning. No pressurization or unattended reheating. |
| Vessel | 150 mL nominal capacity, 56 mm bore, 60 mm outside diameter, 67 mm inside depth. Gravity outlet starts approximately 4 mm above the floor. The proposed shell weighs roughly 238 g before fittings. Dimensional changes are negotiable. |
| Batch | 80 g initially, inlet 12–25 °C, ambient 17–25 °C. Target delivery of 60 ±2 g at 80 ±2 °C measured in the stream over at most 18 s. Approximately 20 g remains after delivery. Heat is prohibited during filling, discharge and residual storage. |
| Power | 24 V DC nominal, 23.28–24.72 V at supply, before distribution losses. Supply nameplate 11.67 A. Nominal allowance for other loads during heating is 30 W. Compare 160 W and 200 W or explain a different recommendation. |
| Thermal design | Preference for a broad dry-side base with an indicative 50 mm contact diameter. A narrow jacket failed a sensitivity study of thermal coupling. We welcome a revised vessel and spreader if justified. |
| Timing | Proposed heating ceiling 225 s. Current simulation checks for at least 3 °C indicated rise after 30 s, then requires a coast of at least 9 s after heating. The controller limits commanded energy to 40 kJ on a fixed 200 W basis. Please report measured input separately. |
| Weighing | The vessel, attachments and water share a 1 kg scale. Load-cell environment target ≤40 °C. Report installed mass, thermal isolation requirement and service connection forces. |

## Evidence requested

1. **Assembly definition.** Please provide a revision-controlled outline, tolerances, mass breakdown, active versus unheated area, interface thermal resistance and maximum local heat flux under the proposed mounting and service conditions. State the limitations associated with voids, scale, aging, cleaning, tolerances and partial loss of contact.
2. **Electrical envelope.** Provide cold and hot resistance limits, peak and sustained current, allowable control waveform, transient limits, insulation system, terminal and lead temperature limits, leakage and dielectric test reports. Include the supply, upstream protection and fault-current assumptions for all ratings.
3. **Thermal performance.** Supply existing measured time histories or clearly labelled predictions for water, wall, element hot spot, thermal protectors, outlet, exposed surfaces and scale interface. Include power and cumulative input energy, starting conditions, uncertainty, response lag, afterheat and recovery time. Distinguish vessel performance from any assumed transfer loss beyond the outlet.
4. **Independent protection.** Identify independent low-water protection, a latched manual-reset overtemperature limit and a separate non-resettable thermal link. Provide exact part numbers, current certificates, permitted installed conditions and evidence of DC interruption at worst-case demand. Identify any supervisory devices that cannot themselves disconnect the load. Explain protection against failure of the primary switch, sensor or controller and against a welded disconnect.
5. **Fault evidence.** Provide existing applicable reports for empty or partial fill, continued power, loss of thermal contact, blocked drainage or vent, scale deposits, sensor detachment, interrupted supply and restart. State earliest and latest trip conditions including aging, local self-heating and tolerance. Show normal operating margin and peak post-trip temperatures against each limiting material and exposure criterion. Flag missing tests and the proposed independent laboratory scope. No physical fault testing is commissioned by this inquiry.
6. **Materials and compliance.** Identify every wetted material including joints and seals, repeat-use hot-water declarations by jurisdiction, cleaning and descaling restrictions, drainability and inspection intervals. Distinguish component approvals from the assembly's covered applications and the end-product assessment still required.

Please return a compliance table marking each item supported, conditional, unsupported or unknown with a document reference. Include budget costs for one and ten assemblies, any nonrecurring charges, minimum order, lead time, service life and replacement policy. If no safe envelope fits these constraints, please identify the limiting condition and the smallest design change your evidence supports.
