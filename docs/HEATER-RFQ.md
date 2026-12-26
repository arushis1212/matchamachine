# Request for technical qualification and budget pricing

**04C · Unsent draft · 26 December 2026 · Evaluation on paper only**

To the applications engineering team,

Can you supply a protected, open-vented vessel assembly for a single-serving hot-water dispenser? We seek a feasibility assessment and an indicative quotation. No fabrication, paid engineering or shipment is authorized. Please identify any part of the assembly that another supplier would have to qualify.

## Operating envelope

| Item | Proposed design basis |
|---|---|
| Service | Fresh potable water only. One supervised cycle, then cooling, draining and cleaning. No pressurization or unattended reheating. |
| Vessel | Permanently vented, gravity-drained. Suggested internal footprint 70 × 70 mm, 38 mm wall, 3° slope, nominal 0.5 mm sheet, about 62 g shell. Low outlet opening 12 × 2 mm with 0.5 mm sill. See [requested interface](../cad/rev04/CUSTOM.md). Alternative geometry welcome with coverage, freeboard and drainage evidence. |
| Batch | 80 g initially, inlet 12–25 °C, ambient 17–25 °C. Target delivery of 60 ±2 g at 80 ±2 °C measured in the stream over at most 18 s. Approximately 20 g remains after delivery. Heat is prohibited during filling, discharge and residual storage. |
| Power | 24 V DC nominal. Assess 23.28–24.72 V at the source and specify minimum at load including distribution losses. Can you hold near 200 W with ±3% spread at nominal voltage across service conditions? Give actual full-duty extremes and fault currents. Protective supply is separate. No power architecture is approved. |
| Thermal design | Budget 60 × 60 × 10 mm below floor for a factory-integrated dry-side assembly. Please identify any necessary changes. Report effective element-to-wall conductance relative to 8 W/K, thermal capacities, heat losses and local peaks. The [simulation](prototype/VESSEL.md) is sensitive to even 1 °C extra stream loss. |
| Timing | Proposed heating ceiling 225 s. Current simulation checks for at least 3 °C indicated rise after 30 s, then requires a coast of at least 9 s after heating. The controller limits commanded energy to 40 kJ on a fixed 200 W basis. Please report measured input separately. |
| Weighing | A&D AD-4212C-3000 weighing module. Keep total eccentric moment below 0.3 N·m and cell below 40 °C without condensation. Report assembled mass, centre of gravity, thermal isolation and service forces over fill and drain. Include the valve and pipe support strategy. |

## Evidence requested

1. **Assembly definition.** Please provide a revision-controlled outline, tolerances, mass breakdown, active versus unheated area, interface thermal resistance and maximum local heat flux under the proposed mounting and service conditions. State the limitations associated with voids, scale, aging, cleaning, tolerances and partial loss of contact.
2. **Electrical envelope.** Provide cold and hot resistance limits, peak and sustained current, allowable control waveform, transient limits, insulation system, terminal and lead temperature limits, leakage and dielectric test reports. Include the supply, upstream protection and fault-current assumptions for all ratings.
3. **Thermal performance.** Supply existing measured time histories or clearly labelled predictions for water, wall, element hot spot, thermal protectors, outlet, exposed surfaces and scale interface. Include power and cumulative input energy, starting conditions, uncertainty, response lag, afterheat and recovery time. Distinguish vessel performance from any assumed transfer loss beyond the outlet.
4. **Independent protection.** Identify independent low-water protection, a latched manual-reset overtemperature limit and a separate non-resettable thermal link. Provide exact part numbers, current certificates, permitted installed conditions and evidence of DC interruption at worst-case demand. Identify any supervisory devices that cannot themselves disconnect the load. Explain protection against failure of the primary switch, sensor or controller and against a welded disconnect.
5. **Fault evidence.** Provide existing applicable reports for empty or partial fill, continued power, loss of thermal contact, blocked drainage or vent, scale deposits, sensor detachment, interrupted supply and restart. State earliest and latest trip conditions including aging, local self-heating and tolerance. Show normal operating margin and peak post-trip temperatures against each limiting material and exposure criterion. Flag missing tests and the proposed independent laboratory scope. No physical fault testing is commissioned by this inquiry.
6. **Materials and compliance.** Identify every wetted material including joints and seals, repeat-use hot-water declarations by jurisdiction, cleaning and descaling restrictions, drainability and inspection intervals. Distinguish component approvals from the assembly's covered applications and the end-product assessment still required.
7. **Level and outlet evidence.** Can independent level sensing reliably distinguish operation at 80 g from an inhibited state at or below 70 g under tilt, bubbles, scale and condensation? Address local dry areas and independent overfill shutdown. Give actual drain curves down to 20 g, closure feedback, post-stop volume, hold-up, discharge after loss of power, cold-start temperature drop and downstream splash protection. Include a safer arrangement if the proposed side outlet is unsuitable.

Please return a compliance table marking each item supported, conditional, unsupported or unknown with a document reference. Include budget costs for one and ten assemblies, any nonrecurring charges, minimum order, lead time, service life and replacement policy. If no safe envelope fits these constraints, please identify the limiting condition and the smallest design change your evidence supports.
