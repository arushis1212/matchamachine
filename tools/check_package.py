"""Offline consistency checks for the engineering package. No third-party imports."""
import csv
from decimal import Decimal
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
    docs = list((ROOT / "docs").rglob("*.md")) + list(ROOT.glob("*.md")) + [ROOT / "cad/README.md"]
    checked = 0
    for path in docs:
        for dest in re.findall(r'\]\(([^)]+)\)', path.read_text(encoding="utf-8")):
            link = urlsplit(dest)
            if not link.scheme and link.path:
                target = (path.parent / unquote(link.path)).resolve()
                assert ROOT in target.parents and target.exists(), (path, dest)
                checked += 1
    bom = records("bom.csv")
    assert len(bom) == len({r["ref"] for r in bom}) == 37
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
    assert (total, listed) == (Decimal("2883.95"), Decimal("127.95"))
    root = ET.parse(ROOT / "docs/wiring.svg").getroot()
    assert root.tag == "{http://www.w3.org/2000/svg}svg"
    cases = records("scenarios.csv")
    assert len(cases) == 32 and sum(r["stage"] == "Fault" for r in cases) == 29
    assert all(int(r["ms"]) - int(r["terminal_ms"]) == 5000 for r in cases)
    sensitivity = {r["case"]: r for r in records("sensitivity.csv")}
    assert len(sensitivity) == 11
    assert sensitivity["shell only"]["terminal_s"] == "293.36"
    assert sensitivity["shell area scaled bond"]["result"] == "fault"
    for case in ("positive dose drift", "negative dose drift"):
        assert sensitivity[case]["result"] == "fault" and sensitivity[case]["fault_id"] == "15"
        assert float(sensitivity[case]["energy_J"]) == 0
    assert (ROOT / "cad/machine.step").read_bytes().rstrip().endswith(b"END-ISO-10303-21;")
    assert len(list((ROOT / "cad").glob("*.stl"))) == 2
    print(f"{checked} local references, {len(bom)} BOM rows (USD {total}), wiring SVG, "
          f"{len(cases)} runs, {len(sensitivity)} sensitivity cases and CAD files checked.")


if __name__ == "__main__":
    verify()
