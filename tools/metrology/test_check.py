"""Generated inputs are mathematical examples only. No measured data are stored here."""
import csv
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from decimal import Decimal as D
from pathlib import Path

if __package__:
    from . import check
else:
    import check


class Trials(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.series = Path(temp.name) / "synthetic"
        self.source = Path(temp.name) / "plan.json"
        template = Path(__file__).with_name("plan.template.json")
        self.plan = {key: "test-" + key for key in json.loads(template.read_text())}
        self.plan.update(lots=["A", "B"], fills=["low", "full"], humidity_pct=["40", "60"],
                         cold_fixture_c="20", warm_fixture_c="35",
                         balance_readability_g="0.001", cell_temp_uncertainty_c="0.2")
        self.source.write_text(json.dumps(self.plan))
        check.initialize(self.source, self.series)
        self.data = {}
        for name in check.FILES:
            with (self.series / name).open(newline="") as file:
                self.data[name] = rows = list(csv.DictReader(file))
            for row in rows:
                temp = self.plan[row["fixture"] + "_fixture_c"]
                row.update(fixture_c=temp, uncertainty_g="0.005")
                if name == "scales.csv":
                    base = {"cup": 300, "cassette": 135, "kettle": 200}[row["cell"]]
                    row.update(reference_g=row["nominal_g"], status="ok", cell_c=temp,
                               indicated_g=str(base + int(row["nominal_g"])))
                elif name == "doses.csv":
                    row.update(rh_pct=row["target_rh_pct"], delivered_g="2", tail_g="0.005", status="ok")
                else:
                    row.update(rh_pct=row["target_rh_pct"], idle_s="600", leak_g="0.015",
                               screen="ok", shutter="ok", vibration="ok", carryover="ok")

    def write(self):
        for name, rows in self.data.items():
            with (self.series / name).open("w", newline="") as file:
                writer = csv.DictWriter(file, fieldnames=rows[0].keys())
                writer.writeheader()
                writer.writerows(rows)

    def result(self, expected, action="all"):
        output = io.StringIO()
        with redirect_stdout(output), redirect_stderr(output):
            code = check.main([action, str(self.series)])
        self.assertEqual(code, expected, output.getvalue())
        self.assertIn("HOLD" if code else "Numeric checks passed", output.getvalue())
        return output.getvalue()

    def change(self, name, field, invalid, expected, index=0):
        row = self.data[name][index]
        original = row[field]
        row[field] = invalid
        self.write()
        report = self.result(expected)
        row[field] = original
        return report

    def test_blank_inputs_and_existing_destination_cannot_pass(self):
        self.result(2)
        with self.assertRaises(FileExistsError):
            check.initialize(self.source, self.series)

    def test_complete_matrix_and_standalone_scales(self):
        self.write()
        report = self.result(0)
        self.assertEqual(len(self.data["scales.csv"]), 564)
        self.assertEqual(report.count("n=20 "), 16)
        self.assertIn("cassette warm -2 g", report)
        (self.series / "doses.csv").unlink()
        self.result(0, "scale")
        self.result(2)

    def test_missing_extra_or_reordered_rows_and_entire_group(self):
        for name, rows in self.data.items():
            for bad in (rows[:-1], rows + rows[:1], [rows[1], rows[0]] + rows[2:], rows[20:]):
                if not bad:
                    continue
                self.data[name] = bad
                self.write()
                self.result(2)
            self.data[name] = rows

    def test_invalid_numbers_and_conditions(self):
        for value in ("", "-1", "0", "NaN", "Infinity", "1e-12"):
            self.change("scales.csv", "uncertainty_g", value, 2)
        self.change("scales.csv", "reference_g", "60", 2, 1)
        self.change("doses.csv", "rh_pct", "43", 2)
        self.change("doses.csv", "fixture_c", "33", 2)
        self.change("doses.csv", "delivered_g", "2.0001", 2)
        self.change("doses.csv", "tail_g", "", 2)
        self.change("doses.csv", "attempt", "2", 2)
        self.change("inspection.csv", "screen", "", 2)

    def test_independent_ids_balance_lots_and_humidity(self):
        for key, value in (("lots", ["A"]), ("lots", ["A", "a"]), ("fills", []),
                           ("humidity_pct", ["55", "56"]), ("warm_fixture_c", "21"),
                           ("reference_balance_id", self.plan["cassette_cell_id"]),
                           ("balance_readability_g", "0.011"), ("trace_record", "")):
            self.source.write_text(json.dumps(dict(self.plan, **{key: value})))
            with self.assertRaises(ValueError, msg=key):
                check.load_plan(self.source)

    def test_cup_guard_bands_and_reseating(self):
        name = "scales.csv"
        self.change(name, "indicated_g", "301.020", 0, 1)
        self.change(name, "indicated_g", "301.021", 1, 1)
        self.change(name, "indicated_g", "360.490", 0, 4)
        self.change(name, "indicated_g", "360.491", 1, 4)
        self.change(name, "cell_c", "39.81", 1)
        self.change(name, "indicated_g", "300.05", 1, 10)
        self.change(name, "indicated_g", "300.05", 1, 30)

    def test_original_zero_applies_across_temperatures_and_holds(self):
        rows = self.data["scales.csv"]
        for row in rows:
            if row["cell"] == "cassette" and row["fixture"] == "warm":
                row["indicated_g"] = str(D(row["indicated_g"]) + D("0.04"))
        self.write()
        self.assertIn("warm shift", self.result(1))
        for row in rows:
            if row["cell"] == "kettle" and row["direction"] == "hold":
                row["indicated_g"] = str(D(row["indicated_g"]) + (D(".3") if row["hold_s"] == "0" else D("-.3")))
        self.write()
        self.assertIn("five-minute drift", self.result(1))

    def test_observed_hysteresis_and_sample_sd(self):
        report = self.change("scales.csv", "indicated_g", "301.012", 0, 1)
        self.assertIn("repeat SD=0.00693  hysteresis=0.01200", report)

    def test_cassette_loss_and_hose_load(self):
        name = "scales.csv"
        rows = self.data[name]
        dry = next(i for i, r in enumerate(rows) if r["position"] == "drive_connected" and
                   r["nominal_g"] == "-2")
        hose = next(i for i, r in enumerate(rows) if r["position"] == "hose_displaced" and
                    r["nominal_g"] == "60")
        self.change(name, "indicated_g", "132.979", 1, dry)
        self.change(name, "indicated_g", "133.020", 0, dry)
        self.change(name, "indicated_g", "260.491", 1, hose)
        for r in rows:
            if r["cell"] == "cassette":
                r["indicated_g"] = str(45 + int(r["nominal_g"]))
        self.write()
        self.assertIn("gross indication", self.result(1))

    def test_header_shape_and_duplicate_plan_field(self):
        self.write()
        file = self.series / "doses.csv"
        file.write_text(file.read_text().replace("tail_g", "status", 1))
        self.result(2)
        plan = self.series / "plan.json"
        plan.write_text('{"series_id":"duplicate",' + plan.read_text()[1:])
        self.assertIn("duplicate plan key", self.result(2))

    def test_dose_limits_and_jams(self):
        self.change("doses.csv", "delivered_g", "2.095", 0)
        self.change("doses.csv", "delivered_g", "1.904", 1)
        self.assertIn("jams=1", self.change("doses.csv", "status", "jam", 1))
        self.change("inspection.csv", "leak_g", "0.016", 1)
        self.change("inspection.csv", "idle_s", "599", 1)
        self.change("inspection.csv", "carryover", "fail", 1)

    def test_doses_use_sample_sd_not_population_or_pooled(self):
        for i, row in enumerate(self.data["doses.csv"][:20]):
            row["delivered_g"] = "2.050" if i % 2 else "1.950"
        self.write()
        self.assertIn("sample SD exceeds", self.result(1))


if __name__ == "__main__":
    unittest.main()
