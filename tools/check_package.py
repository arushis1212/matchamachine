"""Offline consistency checks for the engineering package. No third-party imports."""
import csv
from decimal import Decimal
from collections import Counter
from itertools import product
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]


def records(filename):
    with (ROOT / "docs" / filename).open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream, strict=True))
    for row in rows:
        if None in row or None in row.values():
            raise ValueError(f"Column mismatch in {filename}: {row}")
    return rows


def verify():
    if not __debug__:
        raise RuntimeError("Run without -O to enable checks")
    docs = list((ROOT / "docs").rglob("*.md")) + list(ROOT.glob("*.md")) + list((ROOT / "cad").rglob("*.md"))
    docs.extend((ROOT / "firmware").rglob("README.md"))
    docs.extend((ROOT / "tools").rglob("README.md"))
    checked = 0
    for path in docs:
        for dest in re.findall(r'\]\(([^)]+)\)', path.read_text(encoding="utf-8")):
            link = urlsplit(dest)
            if not link.scheme and link.path:
                target = (path.parent / unquote(link.path)).resolve()
                assert ROOT in target.parents and target.exists(), (path, dest)
                checked += 1
    bom = records("bom.csv")
    assert len(bom) == len({r["ref"] for r in bom}) == 40
    total = listed = Decimal(0)
    for item in bom:
        cost = Decimal(item["unit_usd"]) * int(item["qty"])
        assert cost == Decimal(item["extended_usd"]) and cost > 0, item["ref"]
        total += cost
        if item["pricing"] == "listing":
            assert item["reference_url"].startswith("https://")
            listed += cost
        else:
            assert item["pricing"] == "allowance"
    assert (total, listed) == (Decimal("3208.90"), Decimal("132.90"))
    refs = {item["ref"]: int(item["qty"]) for item in bom}
    assert refs["LC1-LC3"] == refs["A1-A3"] == 3
    for path in [ROOT / "README.md", ROOT / "docs/HARDWARE.md"]:
        body = path.read_text(encoding="utf-8")
        assert f"{len(bom)}-line" in body and f"${total:,.2f}" in body and f"${total-listed:,.0f}" in body
    root = ET.parse(ROOT / "docs/wiring.svg").getroot()
    assert root.tag == "{http://www.w3.org/2000/svg}svg"
    cases = records("scenarios.csv")
    assert len(cases) == 32 and sum(r["stage"] == "Fault" for r in cases) == 29
    assert all(r["isolated"] == "1" and float(r["heater_duty"]) == 0 for r in cases)
    assert len({r["scenario"] for r in cases}) == len(cases)
    assert all(r["fault"] and (r["fault"] == "None") == (r["stage"] == "Done") for r in cases)
    assert {r["scenario"] for r in cases if r["goals_met"] == "true"} == {"Normal cycle", "Chilled water"}
    cold = next(r for r in cases if r["scenario"] == "Chilled water")
    assert float(cold["heater_J"]) == 0 and 5 <= float(cold["stream_min_C"]) <= float(cold["stream_max_C"]) <= 18
    assert all(int(r["ms"]) - int(r["terminal_ms"]) == 5000 for r in cases)
    sensitivity = {r["case"]: r for r in records("sensitivity.csv")}
    assert len(sensitivity) == 11
    assert sensitivity["shell only"]["terminal_s"] == "293.56"
    assert sensitivity["shell area scaled bond"]["result"] == "fault"
    for case in ("positive dose drift", "negative dose drift"):
        assert sensitivity[case]["result"] == "fault" and sensitivity[case]["fault_id"] == "15"
        assert float(sensitivity[case]["energy_J"]) == 0
    screen = records("heater-screen.csv")
    keys = ("nominal_W", "bond_W_K", "wall_J_K", "inlet_C", "line_V")
    expected = set(product([140, 160, 180, 200], [0.603, 1.7, 2.6, 3.4, 4.5, 6, 8],
                           [119, 150], [12, 20], [23.28, 24, 24.72]))
    assert len(screen) == len(expected)
    assert {tuple(float(r[k]) for k in keys) for r in screen} == expected
    assert Counter(r["fault_id"] for r in screen) == {"0": 74, "9": 258, "16": 4}
    for r in screen:
        assert (r["delivery_goals"] == "yes") == (r["fault_id"] == "0")
        watts = float(r["nominal_W"]) * (float(r["line_V"]) / 24) ** 2
        assert abs(watts - float(r["actual_W"])) < 0.0051
    counts = Counter((int(r["nominal_W"]), float(r["bond_W_K"])) for r in screen
                     if r["delivery_goals"] == "yes")
    report = (ROOT / "docs/RESULTS.md").read_text(encoding="utf-8")
    for power in [140, 160, 180, 200]:
        cells = [str(counts[power, g]) for g in [0.603, 1.7, 2.6, 3.4, 4.5, 6, 8]]
        assert f"| {power} W | " + " | ".join(cells) + " |" in report
    clearance = (ROOT / "cad/clearance.txt").read_text(encoding="utf-8")
    assert "117 component records, 165 solids" in clearance and "330 × 252 × 344" in clearance
    assert (ROOT / "cad/machine.step").read_bytes().rstrip().endswith(b"END-ISO-10303-21;")
    assert len(list((ROOT / "cad").glob("*.stl"))) == 2
    print(f"{checked} local references, {len(bom)} BOM rows (USD {total}), wiring SVG, "
          f"{len(cases)} runs, {len(sensitivity)} sensitivity cases, {len(screen)} heater trials and CAD files checked.")


if __name__ == "__main__":
    verify()
