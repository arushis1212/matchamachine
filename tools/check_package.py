"""Offline consistency checks for the engineering package. No third-party imports."""
import csv
from decimal import Decimal
from collections import Counter
from itertools import product
from pathlib import Path
import re
import runpy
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


def verify_physical_parts():
    kit = records("prototype/bench.csv")
    assert [r["ref"] for r in kit] == [f"B{i:02d}" for i in range(1, 7)]
    assert all(r["listing"].startswith("https://") and int(r["qty"]) == 1 for r in kit)
    assert [r["unit_usd"] for r in kit] == ["393.75", "462.50", "", "", "179.95", "119.00"]
    assert sum(Decimal(r["unit_usd"] or "0") for r in kit) == Decimal("1155.20")
    items = records("prototype/parts.csv")
    by_ref = {item["ref"]: item for item in items}
    assert len(by_ref) == len(items) == 29
    totals = Counter()
    for r in items:
        assert r["status"] in {"budget", "inquiry", "hold", "quote", "reject"}
        assert r["source"].startswith("https://") and r["reviewed_utc"] == "2026-12-26"
        evidence = (ROOT / r["evidence"]).resolve()
        assert ROOT in evidence.parents and r["source"] in evidence.read_text(encoding="utf-8")
        assert int(r["qty"]) > 0 and r["order_code"] and r["manufacturer"]
        if not r["unit_price"]:
            assert not r["currency"] and r["status"] in {"hold", "inquiry", "quote"}
            continue
        cost = Decimal(r["unit_price"]) * int(r["qty"])
        assert cost > 0 and r["status"] not in {"quote", "inquiry"}
        totals[r["group"], r["currency"]] += cost
    assert totals == {
        ("guard", "USD"): Decimal("1754.09"), ("guard", "EUR"): Decimal("336"),
        ("scale", "USD"): Decimal("4464"), ("motion", "USD"): Decimal("926.78"),
        ("film", "GBP"): Decimal("41.32"), ("thermal", "USD"): Decimal("1866.56"),
        ("water", "USD"): Decimal("222.16"),
    }
    assert by_ref["LC1"]["order_code"] == by_ref["LC3"]["order_code"] == "WZB1403-NC"
    assert by_ref["LC2"]["order_code"] == "AD-4212C-3000"
    assert by_ref["H1A-H1B"]["status"] == "reject" and by_ref["HV"]["status"] == "inquiry"
    assert by_ref["K1-K2"]["qty"] == "2" and by_ref["GB"]["group"] == "alternative"
    cad = ROOT / "cad/rev04"
    for name in ("layout", "custom", "jig"):
        assert (cad / f"{name}.step").read_bytes().rstrip().endswith(b"END-ISO-10303-21;")
    assert len(list(cad.glob("jig_*.stl"))) == 4
    study = runpy.run_path(str(cad / "drain.py"))["study"]
    for prefix, side, height, report, counts in (
        ("", 110, 18, "checks.txt", "93 records and 141 solids"),
        ("custom-", 70, 38, "custom-checks.txt", "94 records and 142 solids"),
    ):
        assert counts in (cad / report).read_text(encoding="utf-8")
        with (cad / f"{prefix}drain.csv").open(newline="") as stream:
            rows = list(csv.reader(stream, strict=True))[1:]
        assert len(rows) == 32
        assert [list(map(float, r)) for r in rows] == list(study(side, height))


def verify_heat_models():
    films = records("prototype/heater-runs.csv")
    keys = "wall_J_K films_J_K nominal_bond_W_K inlet_C line_V a_factor b_factor".split()
    factors = [0.9, 1, 1.1]
    expected = {(case, *combination) for case in ("open_b", "paired", "weak_a")
                for combination in product([40, 65], [15, 35], [2.9, 4, 6, 8], [12, 20],
                                           [23.28, 24, 24.72], factors, [0] if case == "open_b" else factors)}
    assert len(films) == len(expected) == 2016
    assert {(r["case"], *(float(r[k]) for k in keys)) for r in films} == expected
    assert Counter(r["case"] for r in films if r["delivery_goals"] == "yes") == {"paired": 102, "weak_a": 235}
    nominal = []
    for r in films:
        for branch in "ab":
            watts = 75 * float(r[f"{branch}_factor"]) * (float(r["line_V"]) / 24) ** 2
            assert abs(float(r[f"{branch}_W"]) - watts) < 0.000006
        assert float(r["min_heat_g"]) >= 70
        if r["case"] == "paired" and float(r["a_W"]) == float(r["b_W"]) == 75:
            nominal.append(r["result"])
        if r["case"] == "weak_a" and r["delivery_goals"] == "yes":
            assert float(r["peak_a_C"]) > 150
    assert Counter(nominal) == {"timeout": 29, "command": 3}
    vessel = records("prototype/vessel.csv")
    powers = [169.36, 180, 190, 200, 210, 220, 233.40]
    inputs = "full_W wall_J_K element_J_K contact_W_K room_C inlet_C line_loss_C".split()
    expected = set(product(powers, [40, 65], [15, 35], [4, 6, 8], [17, 25], [12, 20, 25], [1, 2]))
    assert len(vessel) == len(expected) == 1008
    assert {tuple(float(r[k]) for k in inputs) for r in vessel} == expected
    passed = Counter((float(r["full_W"]), int(r["line_loss_C"])) for r in vessel if r["delivery_goals"] == "yes")
    assert [passed[p, 1] for p in powers] == [55, 72, 72, 72, 72, 72, 72]
    assert [passed[p, 2] for p in powers] == [6, 12, 18, 24, 36, 39, 48]
    assert sum(passed.values()) == 670
    print("Checked 6 bench references, 29 candidates, 64 drain cases, 2016 film cases and 1008 vessel cases.")



def verify():
    if not __debug__:
        raise RuntimeError("Run without -O to enable checks")
    verify_physical_parts()
    verify_heat_models()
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
