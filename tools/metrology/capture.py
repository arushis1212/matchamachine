"""Check an unedited three-channel scales.bin capture, without calibrating or resampling."""
import argparse
import csv
import json
from pathlib import Path
import re
import sys

CHANNELS = ('cup', 'kettle', 'cassette')
HEADER = ['time_us', 'channel', 'seq', 'status', 'counts']


def inspect_capture(source, required_s=300):
    lines = csv.reader(source, strict=True)
    if next(lines, None) != HEADER:
        raise ValueError("missing scales.bin header")
    summary = {name: dict(rows=0, max_gap_us=0) for name in CHANNELS}
    last = -1
    for n, row in enumerate(lines, 2):
        if len(row) != 5 or row[1] not in CHANNELS:
            raise ValueError(f"line {n}: malformed record or restart")
        stamp, name, seq, status, raw = row
        if status != 'raw':
            raise ValueError(f"line {n}: {name} reported a fault or unknown status")
        channel = summary[name]
        if not re.fullmatch(r'[0-9]{1,20}', stamp) or seq != str(channel['rows'] + 1):
            raise ValueError(f"line {n}: invalid timestamp or sequence")
        if not re.fullmatch(r'-?[0-9]{1,7}', raw) or not -8388608 < int(raw) < 8388607:
            raise ValueError(f"line {n}: missing, invalid or saturated count")
        now = int(stamp)
        if now < last or now >= 2**64:
            raise ValueError(f"line {n}: timer reset or invalid record order")
        last = now
        if not channel['rows']:
            channel['first_us'] = now
        else:
            gap = now - channel['last_us']
            if not 6250 <= gap <= 18750:
                raise ValueError(f"line {n}: {name} interval of {gap} us")
            channel['max_gap_us'] = max(channel['max_gap_us'], gap)
        channel['last_us'] = now
        channel['rows'] += 1

    for name, channel in summary.items():
        if channel['rows'] < 2:
            raise ValueError(f"{name}: incomplete series")
        duration = channel['last_us'] - channel['first_us']
        rate = (channel['rows'] - 1) * 1000000 / duration
        if not 72 <= rate <= 88:
            raise ValueError(f"{name}: mean rate outside 72–88 SPS")
        channel['mean_sps'] = round(rate, 3)
    overlap = min(c['last_us'] for c in summary.values()) - max(c['first_us'] for c in summary.values())
    if overlap < required_s * 1000000:
        raise ValueError(f"less than {required_s} s common coverage")
    return summary


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capture", type=Path)
    args = parser.parse_args()
    try:
        with args.capture.open(encoding="utf-8-sig", newline="") as stream:
            print(json.dumps(inspect_capture(stream), indent=2))
    except (ValueError, OSError, csv.Error) as exc:
        print(f"HOLD: {exc}", file=sys.stderr)
        sys.exit(1)
