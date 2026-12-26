"""Pack only the disconnected practice fixture. Requires Python 3.9+."""
from pathlib import Path
import argparse
import re
from urllib.parse import urljoin
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
CAD = ROOT / "cad/rev04"
ONLINE = "https://github.com/arushis1212/matchamachine/blob/main/cad/rev04/"
FILES = ("jig.png", "jig.step", "jig_base.stl", "jig_dummy.stl", "jig_pan.stl", "jig_cap.stl")
START = """MATCHA 04   /   DRY PRACTICE JIG

Read JIG.md and open jig.png before printing. Use millimetres at 100%.
Print one base, one dummy beam, one pan and one cap.
Use four M3 x 16 socket cap screws and four M3 nuts with the dummy.
The STEP depicts the sensor version. The dummy is for fit checks only.

Check the unloaded moving fastener gap and keep the free end clear.
Never put a cup, liquid, food, heat or power wiring on this fixture.
This design has passed virtual checks only. Inspect every physical print.
"""


def pack(check=False):
    path = ROOT / "docs/prototype/matcha-04-dry-kit.zip"
    files = {name: (CAD / name).read_bytes() for name in FILES}
    guide = (CAD / "JIG.md").read_text(encoding="utf-8")

    # Make out-of-kit repository references usable from a standalone copy.
    def rewrite(match):
        dest = match.group(1)
        return "](" + (dest if dest in files else urljoin(ONLINE, dest)) + ")"

    files["JIG.md"] = re.sub(r"\]\(([^)]+)\)", rewrite, guide).encode("utf-8")
    files["START.txt"] = START.encode("utf-8")
    if not check:
        with ZipFile(path, "w") as bundle:
            for name, data in sorted(files.items()):
                entry = ZipInfo(name, (2026, 12, 26, 0, 0, 0))
                entry.create_system = 3
                entry.external_attr = 0o100644 << 16
                bundle.writestr(entry, data, compress_type=ZIP_DEFLATED)
    with ZipFile(path) as bundle:
        if bundle.namelist() != sorted(files):
            raise ValueError("Archive verification failed")
        for name, data in files.items():
            if not data or bundle.getinfo(name).file_size != len(data) or bundle.read(name) != data:
                raise ValueError(name)
    print(path.relative_to(ROOT))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare existing archive with sources")
    pack(parser.parse_args().check)
