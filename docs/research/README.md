# Evidence for a countertop matcha prototype

Reviewed 26 December 2026. Read the right-hand column first. The first four studies are preserved to make corrections traceable. The other three were completed from the [original questions](research-workflow.js) with new source checks. The old [link collection](unfinished-tracks-sources.md) is search history.

| Topic | Study | Review that governs use |
|---|---|---|
| Existing machines | [Machines and users](products-and-users.md) | [Products](products-review.md) |
| Powder | [Dosing and storage](powder-handling.md) | [Powder](powder-review.md) |
| Whisk | [Mechanics](whisk-mechanism.md) | [Whisk](whisk-review.md) |
| Materials | [Hygiene](food-contact-and-cleaning.md) | [Food](food-review.md) |
| Patents and builders | [Prior art](patents-and-open-builds.md) | [Claims and builds](prior-review.md) |
| Preparation | [Recipes and measurements](preparation-science.md) | [Preparation](prep-review.md) |
| Heating | [Water and electrical hazards](heating-and-electrical-safety.md) | [Thermal](thermal-review.md) |
| Firmware | [Source](../../firmware/core) | [Interfaces and calculations](firmware-review.md) |

After the narrow-band simulation failed, the [supplier review](heater-options.md) checked packaged heaters and independent DC protection. It supplements the heating review. The [current signal allocation](../HARDWARE.md#signal-allocation) and [design](../DESIGN.md) supersede earlier implementation assumptions. They include a third scale, outlet monitoring and a chilled trial.

## Physical parts review

| Question | What to use for decisions |
|---|---|
| Can a stock heater fit? | [Film specifications, voltage corners and independent interruption](integrated-parts.md) |
| What can resolve a small change under a heavy load? | [Balances, embedded weighing modules and timing](scale-parts.md) |
| What can detect unsafe access and interrupt loads? | [Guard lock, stop, controller, contactors and brake](safety-parts.md) |
| What fits the outlet and can detect shallow water? | [Dispense valve, level probes and interface limits](wet-parts.md) |

Begin with the [independent bench kit](../prototype/BENCH-KIT.md). Part numbers identify candidates. Specifications on individual pieces do not establish that their combination works.

## Method and limits

Reviewers grouped claims by source and experiment, checked the original units, recalculated derived values and recorded conflicts and inaccessible sources. Each of the three new studies was cross-checked by a different reviewer. No public study of a related appliance qualifies this one. Treat anything outside the confirmed subset as unverified, including undated prices, anecdotal rankings and unreproduced catalogue specifications. A negative search does not establish that a product, claim or hazard is absent.

## What can be specified now

- Use a named reference recipe. Water temperature means temperature at addition. Record bulk, stream and mixed drink separately.
- Measure the delivered powder on a separate reference balance in trials. Neither a nominal volume, a nominal auger revolution nor ADC resolution establishes delivered mass.
- Keep steam out of the powder. Check shutter leakage with the drive stopped and under vibration. Exclude multi-day storage claims.
- Compare whisk heads at measured speed and immersion. A hand stroke rate does not specify shaft rpm. Evaluate residual clumps and foam independently.
- Budget for overshoot after removing power. Require an independent means of interrupting faults, stop without restart on loss of feedback, and contain a full accidental discharge.
- Require documented materials, disassembly and removal of residue. A rinse cannot establish sanitation. No food, powered hot trials, consumer release, IP clearance or regulatory conformity follows from this review.
