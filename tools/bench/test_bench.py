"""Synthetic records only. No collected measurements are stored in this repository."""
import csv
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from check import HEADER, analyze

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE.parents[1] / "docs/prototype/measurements.csv"


def row(trial="water60", **changes):
    data = dict(run_id="R-1", assembly_rev="A", trial=trial, instrument_id="large",
                calibration_ref="calL", receiver_id="receiver", room_C="21.5",
                relative_humidity_pct="55", bound_g="0.03", loaded_g="100.00", result="ok")
    if trial.startswith("water"):
        data.update(before_g="40.00")
    if trial == "dry":
        data.update(instrument_id="small+large", calibration_ref="calS+calL",
                    before_g="1.000", loaded_g="3.000", after_transfer_g="1.020",
                    received_before_g="222.00", received_after_g="223.97")
    if trial == "hot":
        data.update(instrument_id="probe", calibration_ref="calP", loaded_g="", bound_g="",
                    kettle_set_C="80", seconds_after_ready="20", receiver_C="75.2",
                    temperature_bound_C="0.4")
    return {**data, **changes}


class BenchTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "observations.csv"

    def write(self, *records):
        with self.path.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, HEADER)
            writer.writeheader()
            writer.writerows(records)
        return self.path

    def cli(self, path):
        return subprocess.run([sys.executable, "-B", str(HERE / "check.py"), str(path)],
                              capture_output=True, text=True)

    def test_template_and_empty_input_never_succeed(self):
        self.assertEqual(TEMPLATE.read_text().strip().split(","), HEADER)
        result = self.cli(TEMPLATE)
        self.assertEqual(result.returncode, 2)
        self.assertIn("no observations", result.stderr)
        for data in ("", ",\n", ",".join(HEADER) + "\n\n", ",".join(HEADER) + "\n1,2\n"):
            self.path.write_text(data)
            with self.assertRaises(ValueError):
                analyze(self.path)

    def test_balanced_dry_transfer_and_propagated_bounds(self):
        result = self.cli(self.write(row("dry", notes="catch, trial")))
        self.assertEqual(result.returncode, 0, result.stderr)
        for term in ("1.97 ±0.06 g", "residue=0.020", "transferred=1.980",
                     "gap=0.010 ±0.12 g", "|error|+bound=0.09", "sample_SD=unavailable"):
            self.assertIn(term, result.stdout)

    def test_water_groups_and_repeatability(self):
        report, code = analyze(self.write(row(), row(run_id="R2", loaded_g="100.02"),
                                          row("water80", run_id="R3", loaded_g="120.00"),
                                          row(run_id="R4", assembly_rev="B")))
        self.assertEqual(code, 0)
        self.assertIn("n=2 mean=60.010000 range=60.00..60.02 sample_SD=0.014142", report)
        self.assertEqual(report.count("n=1 "), 2)
        self.assertIn("water80 80.00", report)

    def test_static_loads_are_gross(self):
        labels = ("cup", "cassette_empty", "kettle_empty")
        report, code = analyze(self.write(*(row(t, run_id=t) for t in labels)))
        self.assertEqual(code, 0)
        self.assertEqual(report.count("100.00 ±0.03 g  gross"), 3)

    def test_temperature_keeps_delay_and_setting_separate(self):
        report, code = analyze(self.write(row("hot"), row("hot", run_id="R2", seconds_after_ready="35"),
                                          row("hot", run_id="R3", kettle_set_C="85")))
        self.assertEqual(code, 0)
        self.assertEqual(report.count("n=1 "), 3)
        self.assertIn("difference=-4.8 C", report)

    def test_operator_reject_is_visible_and_excluded(self):
        failed = row(run_id="R2", result="reject", notes="spilled", before_g="", loaded_g="", bound_g="")
        result = self.cli(self.write(row(), failed))
        self.assertEqual(result.returncode, 1)
        self.assertIn("HOLD R2", result.stdout)
        self.assertIn("n=1 ", result.stdout)
        self.assertEqual(self.cli(self.write(failed)).returncode, 1)

    def test_holds(self):
        for record in (row(room_C="31"), row(relative_humidity_pct="86"), row(loaded_g="40"),
                       row("dry", received_after_g="223.00"), row("dry", after_transfer_g="0.93")):
            with self.subTest(record=record):
                text, code = analyze(self.write(record))
                self.assertEqual(code, 1)
                self.assertIn("HOLD", text)
                self.assertNotIn("sample_SD=", text)

    def test_invalid_or_mixed_readings(self):
        for record in (row("typo"), row("dry", received_before_g=""), row("dry", instrument_id="s+S"),
                       row("dry", calibration_ref="one"), row("dry", loaded_g="120.001"),
                       row("dry", after_transfer_g="1.0001"), row("hot", loaded_g="10"),
                       row("hot", temperature_bound_C="0.2"), row("hot", kettle_set_C="101"),
                       row("hot", seconds_after_ready="-1"), row("cup", before_g="1"), row(receiver_C="50"),
                       row(result="pass"), row(result="reject"), row(receiver_id=""), row(run_id="a b"),
                       row(loaded_g="1200.01"), row(loaded_g="20.001"), row(loaded_g="0"), row(bound_g="0.004"),
                       row(before_g="NaN"), row(room_C="1e1"), row(relative_humidity_pct="101")):
            with self.subTest(record=record), self.assertRaises(ValueError):
                analyze(self.write(record))

    def test_role_conflict(self):
        with self.assertRaisesRegex(ValueError, "different role"):
            analyze(self.write(row("dry"), row(run_id="R2", instrument_id="small")))

    def test_late_invalid_record_suppresses_partial_report(self):
        result = self.cli(self.write(row(), row(run_id="r-1")))
        self.assertEqual(result.returncode, 2)
        self.assertIn("line 3", result.stderr)
        self.assertEqual(result.stdout, "")
