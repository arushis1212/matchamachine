"""Adversarial checks for a proposed operating sequence. No device interface."""
import unittest
from dataclasses import replace
from itertools import product

from review import Frame, Phase, Review, assess, observations


def through(phase):
    result = Review()
    for frame in observations():
        result = assess(result, frame)
        if result.phase == phase:
            return result, frame
    raise AssertionError(phase)


class AccessTests(unittest.TestCase):
    def test_all_required_phases(self):
        result = Review()
        states = []
        for frame in observations():
            result = assess(result, frame)
            if not states or states[-1] != result.phase:
                states.append(result.phase)
        self.assertEqual(states, list(Phase)[:-1])

    def test_no_start_on_boot_reset_or_held_buttons(self):
        idle = Frame(reset=True, start=True, release=True)
        state = Review()
        for _ in range(5):
            state = assess(state, idle)
        self.assertEqual(state.phase, Phase.LOCKED)
        state = assess(state, Frame())
        state = assess(state, Frame(reset=True))
        self.assertEqual(state.phase, Phase.READY)
        self.assertNotEqual(assess(state, Frame(start=True)).phase, Phase.OPENING)

    def test_no_release_by_completion_or_held_request(self):
        state, frame = through(Phase.CLOSING)
        closed = replace(frame, shield_open=False, shield_closed=True, release=True)
        for _ in range(5):
            state = assess(state, closed)
        self.assertEqual(state.phase, Phase.SECURED)
        state = assess(state, replace(closed, release=False))
        self.assertEqual(assess(state, closed).phase, Phase.ACCESS)

    def test_access_requires_every_proof_simultaneously(self):
        state, frame = through(Phase.SECURED)
        fields = ('left_lock', 'right_lock', 'screen', 'safety_ok', 'fresh', 'stopped',
                  'dry', 'no_flow', 'supported', 'parked', 'pin_in', 'shield_closed',
                  'k1_open', 'k2_open', 'kh_open', 'no_current', 'safe_to_handle')
        accepted = 0
        for bits in product((True, False), repeat=len(fields)):
            condition = replace(frame, release=True, **dict(zip(fields, bits)))
            verdict = assess(state, condition)
            if verdict.phase == Phase.ACCESS:
                accepted += 1
                self.assertTrue(all(bits))
        self.assertEqual(accepted, 1)

    def test_multiple_hazards_at_completion(self):
        state, frame = through(Phase.RUNNING)
        for bad in ('k1_open', 'k2_open', 'kh_open', 'no_current', 'stopped',
                    'parked', 'no_flow', 'safe_to_handle'):
            finished = replace(frame, finished=True, k1_open=True, k2_open=True)
            unsafe = replace(finished, **{bad: False})
            result = assess(state, unsafe)
            for _ in range(10):
                result = assess(result, replace(unsafe, release=True))
                self.assertNotIn(result.phase, (Phase.PINNING, Phase.CLOSING, Phase.SECURED, Phase.ACCESS))

    def test_fault_latches_and_power_cycle_cannot_unlock(self):
        state, frame = through(Phase.RUNNING)
        for change in (dict(fault=True), dict(pin_out=False), dict(shield_open=False),
                       dict(right_lock=False), dict(fresh=False), dict(dry=False),
                       dict(safety_ok=False), dict(screen=False), dict(cup=False)):
            stopped = assess(state, replace(frame, **change))
            self.assertEqual(stopped.phase, Phase.HOLD)
            for attempt in (Frame(), Frame(reset=True), Frame(start=True), Frame(release=True)):
                stopped = assess(stopped, attempt)
                self.assertEqual(stopped.phase, Phase.HOLD)
            self.assertEqual(assess(Review(), Frame(release=True)).phase, Phase.LOCKED)

    def test_pin_and_shield_sequence(self):
        opening, frame = through(Phase.OPENING)
        self.assertEqual(assess(opening, replace(frame, pin_in=False)).phase, Phase.HOLD)
        unpin, frame = through(Phase.UNPINNING)
        self.assertEqual(assess(unpin, replace(frame, supported=False)).phase, Phase.HOLD)
        closing, frame = through(Phase.CLOSING)
        for change in (dict(no_flow=False), dict(pin_in=False), dict(stopped=False),
                       dict(k1_open=False), dict(safe_to_handle=False)):
            self.assertEqual(assess(closing, replace(frame, **change)).phase, Phase.HOLD)

    def test_contradictions_and_active_power_before_start(self):
        state, frame = through(Phase.READY)
        for change in (dict(k2_open=False), dict(pin_out=True), dict(shield_open=True),
                       dict(no_current=False), dict(parked=False)):
            self.assertEqual(assess(state, replace(frame, **change)).phase, Phase.HOLD)

    def test_after_access_release_cannot_restart(self):
        state, frame = through(Phase.ACCESS)
        removed = replace(frame, left_lock=False, right_lock=False, screen=False, cup=False)
        self.assertEqual(assess(state, removed).phase, Phase.ACCESS)
        self.assertEqual(assess(state, replace(removed, k1_open=False)).phase, Phase.HOLD)
        for frame in observations():
            state = assess(state, frame)
            self.assertNotIn(state.phase, (Phase.RUNNING, Phase.OPENING))

    def test_scenario_end_states_do_not_grant_access(self):
        import csv
        from pathlib import Path

        with (Path(__file__).resolve().parents[2] / 'docs/scenarios.csv').open(newline='') as source:
            rows = list(csv.DictReader(source))
        self.assertEqual(len(rows), 32)
        for row in rows:
            with self.subTest(scenario=row['scenario']):
                state, synthetic = through(Phase.RUNNING)
                # Neither an indicated endpoint nor a 0 rpm measurement is independent proof.
                finished = row['stage'] == 'Done'
                frame = replace(synthetic, finished=finished, fault=not finished,
                                parked=float(row['lift_mm']) >= 70, stopped=False,
                                no_flow=False, safe_to_handle=False, k1_open=False,
                                k2_open=False, kh_open=False, no_current=False)
                for release in (False, True, False, True):
                    state = assess(state, replace(frame, release=release))
                    self.assertEqual(state.phase, Phase.WAITING if finished else Phase.HOLD)
