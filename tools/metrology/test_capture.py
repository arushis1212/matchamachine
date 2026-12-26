from io import StringIO
import unittest

from capture import inspect_capture, CHANNELS


def log(duration=1):
    yield "time_us,channel,seq,status,counts\n"
    for n in range(80 * duration + 2):
        for index, channel in enumerate(CHANNELS):
            yield f"{50000+n*12500+index},{channel},{n+1},raw,{index-1}\n"


class CaptureTests(unittest.TestCase):
    def test_five_minute_capture(self):
        summary = inspect_capture(log(300))
        for channel in CHANNELS:
            self.assertEqual(summary[channel]['rows'], 24002)
            self.assertEqual(summary[channel]['mean_sps'], 80)
            self.assertEqual(summary[channel]['max_gap_us'], 12500)

    def test_malformed_records_or_faults_block_the_series(self):
        original = ''.join(log())
        for broken in ('50100,cup,1,raw,0', '50000,cup,1,raw,-8388608',
                       '50000,cup,1,raw,8388607', '50000,cup,1,timeout,',
                       '50000,cup,1,stuck_low,', '50000,cup,1,rail,8388607',
                       '50000,cup,1,raw,', '50000,cup,1,raw,nan', '50000,extra,1,raw,10',
                       '50000,cup,1,raw,2,0', '50000,cup,2,raw,1'):
            with self.subTest(broken=broken), self.assertRaises(ValueError):
                inspect_capture(StringIO(original.replace('50000,cup,1,raw,-1', broken)), 1)

    def test_gaps_reset_partial_stream_and_duplicate_header(self):
        original = ''.join(log())
        for broken in (original[:200], original+original, original.replace('62500,cup','73500,cup'),
                       original.replace('62500,cup,2,raw,-1\n',''),
                       ''.join(x for x in log() if 'cassette' not in x)):
            with self.assertRaises(ValueError):
                inspect_capture(StringIO(broken), 1)

    def test_reject_short_or_wrong_rate(self):
        with self.assertRaises(ValueError):
            inspect_capture(log())
        slow = [row if i == 0 else str(int(row.split(',')[0])*4//3)+','+row.split(',',1)[1]
                for i, row in enumerate(log())]
        with self.assertRaisesRegex(ValueError, 'rate'):
            inspect_capture(slow, 1)
