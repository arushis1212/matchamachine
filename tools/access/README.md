# Guard release sequence review

This is an offline check of the proposed [mechanical sequence](../../cad/README.md#the-two-shutters-and-access-sequence). The three Pico scale channels, virtual brew and browser are separate. This program has no hardware interface. Its synthetic fixtures assume healthy signals by default for tests. Never use them as boot values or as a machine controller.

Run from the project root with Python 3.9 or newer.

```sh
python3 tools/access/review.py
python3 -B -m unittest discover -s tools/access
```

The first command prints a successful synthetic sequence. The tests also examine [all 32 recorded terminal states](../../docs/scenarios.csv). A simulated completion supplies no independent proof of contactor separation, safe temperature, stopped flow or standstill. All three completions must stay in WAITING with those proofs withheld. The other 29 cases latch HOLD. The software never orders the front locks to open.

| Phase | Proposed evidence before progressing |
|---|---|
| LOCKED → READY | Seated cup, both bolts engaged, front screen present, slide supported and pinned, shield closed, no flow or motion, independent isolation and access conditions healthy. Require neutral buttons followed by reset alone. |
| READY → OPENING | Separate start edge after neutral. Maintain all existing proofs. |
| OPENING → UNPINNING | Keep parking pin in until shield fully clear. Verify passive support throughout. |
| UNPINNING → RUNNING | Confirm pin out while shield stays clear. Only now could a separate system start the brew. |
| RUNNING → WAITING | Keep guard locked. A controller completion ends the brew request. Any fault requires HOLD. |
| WAITING → PINNING | Confirm raised and supported slide, standstill, no flow, no current, K1, K2 and KH independently open, acceptable temperature and access conditions. |
| PINNING → CLOSING | Verify park pin engaged before covering the access opening. |
| CLOSING → SECURED | Shield closed with isolation and retention continuously confirmed. |
| SECURED → ACCESS | Require a distinct release edge after neutral while all proofs remain true. The screen may then be removed. This ends the sequence. |
| HOLD | Remain locked and require separate isolated service review. Reset, start or release cannot clear this trace. |

The suite varies all **131,072 combinations** of 17 binary proofs at a single release decision. Exactly one is eligible when the other observations and request are fixed. Separate cases inject conflicting contacts, stale feedback, a power interruption, a held button and failure during the run.

The observer checks event order. It does not model speed, timeouts, opening forces, brake capacity, thermal thresholds, independent contact testing, actuator power for moving the shield, wiring integrity or implementation reliability. The dry tray indication is distinct from a proof of no flow. True contact welding, correlated false indications and missed events need physical analysis. An already removed shield cannot be made safe by a subsequent software fault. [Bench stages 0, 1 and 5](../../docs/BENCH.md) remain mandatory for this proposal.
