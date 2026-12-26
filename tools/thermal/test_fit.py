"""Numerical fixtures only. These measurements do not come from an appliance."""
import contextlib
import csv
from io import StringIO
import json
import math
from pathlib import Path
import tempfile
import unittest

import fit


def synthetic(run, mass=80, power=120, bond=3.4, capacity=119, duration=100, noise=0):
    """Independent 5 ms energy balances, sampled at 1 Hz."""
    rows = []
    element = wall = bulk = 20.
    for t in range(duration + 1):
        heat = power if t < duration - 20 else 0.
        room = 20. + 0.5 * math.sin(t / 20)
        rows.append(fit.Sample(t, heat, room, mass, element + noise * math.sin(t),
                               wall + noise * math.sin(t * 7), bulk + noise * math.sin(t * 5)))
        for _ in range(200):
            q1 = (element - wall) * bond / 200
            q2 = (wall - bulk) * 12 / 200
            e_loss = (wall - room) * .12 / 200
            b_loss = (bulk - room) * .15 / 200
            element += (heat / 200 - q1) / 35
            wall += (q1 - q2 - e_loss) / capacity
            bulk += (q2 - b_loss) / (mass * 4.186)
    return fit.Trace("fixture", run, tuple(rows))


class ThermalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.train = synthetic("A", noise=.03)
        cls.test = synthetic("B", 95, 95, noise=.02)

    def test_reference_80g_row_and_coast(self):
        # Published numerical check in docs/research/heating-and-electrical-safety.md.
        times = list(range(146)) + [145.63 + i for i in range(61)]
        rows = [fit.Sample(t, 200 if t < 145.63 else 0, 20, 80, 20, 20, 20)
                for t in times]
        errors, peaks = fit.predict(rows, 35, (math.log(3.4), math.log(45)))
        at_switch = [20 + e for e in errors[145 * 3:146 * 3]]
        self.assertAlmostEqual(at_switch[0], 147.3, places=1)
        self.assertAlmostEqual(at_switch[1], 93.0, places=1)
        self.assertAlmostEqual(at_switch[2], 80, places=2)
        self.assertAlmostEqual(peaks[2], 85.20, places=2)

    def test_bounded_search_cannot_pass_outside_range(self):
        cold = synthetic("outside", power=40, bond=.05, duration=40)
        result = fit.analyze(cold, self.test, 35, .1, .4)
        self.assertIn("conductance near search boundary", result["flags"])
        self.assertEqual(result["status"], "hold")

    def test_recovers_parameters_and_scores_holdout(self):
        result = fit.analyze(self.train, self.test, 35, .1, .4, series=True)
        self.assertEqual(result["flags"], [])
        self.assertAlmostEqual(result["heater_to_wall_w_k"], 3.4, delta=.01)
        self.assertAlmostEqual(result["wall_j_k"], 119, delta=.5)
        self.assertEqual(result["fit"]["input_j"], 9600)
        self.assertEqual(result["holdout"]["coast_s"], 20)
        self.assertEqual(result["holdout"]["samples_scored"], 100)
        self.assertEqual(len(result["fit"]["series"]), 100)
        self.assertEqual(result["fit"]["series"][0]["time_s"], 1)
        for name in fit.CHANNELS:
            self.assertLess(result["holdout"]["residuals"][name]["max_abs_c"], .06)

    def test_different_coupling(self):
        result = fit.analyze(synthetic("A", power=70, bond=.85, capacity=55),
                             synthetic("B", 100, 50, bond=.85, capacity=55), 35, .05, .4)
        self.assertEqual(result["flags"], [])
        self.assertAlmostEqual(result["heater_to_wall_w_k"], .85, delta=.005)
        self.assertAlmostEqual(result["wall_j_k"], 55, delta=.3)

    def test_holdout_cannot_change_fit(self):
        reference = fit.analyze(self.train, self.test, 35, .1, .4)
        changed = fit.analyze(self.train, synthetic("C", bond=2.7), 35, .1, .4)
        for key in ("fit", "heater_to_wall_w_k", "wall_j_k", "diagnostics"):
            self.assertEqual(reference[key], changed[key])
        self.assertTrue(any("holdout: heater" in flag for flag in changed["flags"]))

    def test_unidentifiable(self):
        rows = tuple(fit.Sample(i, 0, 20, 80, 20, 20, 20) for i in range(21))
        result = fit.analyze(fit.Trace("fixture", "quiet", rows), self.test, 35, .1, .4)
        self.assertIsNone(result["diagnostics"]["sensitivity_condition"])
        self.assertTrue(any("unidentifiable" in flag for flag in result["flags"]))
        self.assertTrue(any("no measured heating" in flag for flag in result["flags"]))
        self.assertEqual(result["status"], "hold")

    def test_out_of_domain_prediction(self):
        rows = tuple(fit.Sample(i, 270 if i < 160 else 0, 20, 60, 20, 20, 20) for i in range(181))
        result = fit.analyze(self.train, fit.Trace("fixture", "bad", rows), 35, .1, .4)
        self.assertTrue(any("water_c exceeds model domain" in flag for flag in result["flags"]))

    def test_checks_measurement_budget(self):
        rows = list(self.test.samples)
        rows[-1] = rows[-1]._replace(water=rows[-1].water + .34)
        result = fit.analyze(self.train, fit.Trace("fixture", "last", tuple(rows)), 35, .1, .4)
        self.assertTrue(any("holdout: water_c exceeds" in flag for flag in result["flags"]))
        water = result["holdout"]["residuals"]["water_c"]
        self.assertLess(water["max_abs_c"], .4)
        self.assertEqual(water["worst_time_s"], 100)

    def test_rejects_duplicate_run_and_different_fixture(self):
        for trace in [self.train, fit.Trace("fixture", "A", self.test.samples),
                      fit.Trace("fixture", "other", self.train.samples),
                      fit.Trace("fixture", "other", self.train.samples[:50]),
                      fit.Trace("another", "other", self.test.samples)]:
            with self.assertRaises(ValueError):
                fit.analyze(self.train, trace, 35, .1, .4)

    def test_rejects_invalid_assumptions(self):
        for settings in ((0, .1, .4), (math.inf, .1, .4), (35, 0, .4),
                         (35, math.nan, .4), (35, .4, .4), (35, .2, 50)):
            with self.assertRaises(ValueError):
                fit.analyze(self.train, self.test, *settings)

    def write(self, path, trace, edit=None):
        rows = [list(fit.HEADER)]
        rows.extend([trace.fixture, trace.run, *sample] for sample in trace.samples)
        if edit:
            idx, col, value = edit
            rows[idx][col] = value
        with path.open("w", newline="", encoding="utf-8") as stream:
            csv.writer(stream).writerows(rows)

    def test_rejects_invalid_csv(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "trace.csv"
            for edit in [(0, 0, "fixture"), (1, 1, ""), (3, 1, "other"), (1, 2, -1),
                         (2, 2, 0), (2, 2, 2), (2, 2, .005), (1, 3, -1), (-1, 3, 2),
                         (5, 3, "NaN"), (5, 4, "Inf"), (1, 5, 49), (2, 5, 79),
                         (2, 6, "bad"), (3, 7, ""), (5, 8, 100)]:
                with self.subTest(edit=edit):
                    self.write(path, self.train, edit)
                    with self.assertRaises(ValueError):
                        fit.read_trace(path)

    def test_cli_reports_only_finite_json_or_errors(self):
        with tempfile.TemporaryDirectory() as folder:
            a, b = Path(folder) / "fit.csv", Path(folder) / "holdout.csv"
            self.write(a, self.train)
            self.write(b, self.test)
            options = [str(a), str(b), "--heater-j-k", "35",
                       "--uncertainty-c", ".10", "--max-error-c", ".40"]
            for expected in [0, 1, 2]:
                stdout, stderr = StringIO(), StringIO()
                with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                    self.assertEqual(fit.main(options), expected)
                if expected == 2:
                    self.assertFalse(stdout.getvalue())
                    self.assertIn("separate runs", stderr.getvalue())
                else:
                    self.assertEqual(bool(json.loads(stdout.getvalue())["flags"]), bool(expected))
                self.write(b, synthetic("C", bond=2.8) if expected == 0 else self.train)


if __name__ == "__main__":
    unittest.main()
