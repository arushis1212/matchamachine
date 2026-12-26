"""Paper design review only. A Frame is a synthetic observation, never a hardware input."""
from dataclasses import dataclass, replace
from enum import Enum, auto


class Phase(Enum):
    LOCKED = auto()
    READY = auto()
    OPENING = auto()
    UNPINNING = auto()
    RUNNING = auto()
    WAITING = auto()
    PINNING = auto()
    CLOSING = auto()
    SECURED = auto()
    ACCESS = auto()
    HOLD = auto()


@dataclass(frozen=True)
class Frame:
    # Synthetic reference fixture, initially seated, supported, locked, isolated and cold.
    left_lock: bool = True
    right_lock: bool = True
    screen: bool = True
    safety_ok: bool = True
    fresh: bool = True
    stopped: bool = True
    dry: bool = True
    no_flow: bool = True
    supported: bool = True
    parked: bool = True
    pin_in: bool = True
    pin_out: bool = False
    shield_closed: bool = True
    shield_open: bool = False
    k1_open: bool = True
    k2_open: bool = True
    kh_open: bool = True
    no_current: bool = True
    safe_to_handle: bool = True
    cup: bool = True
    reset: bool = False
    start: bool = False
    release: bool = False
    finished: bool = False
    fault: bool = False


@dataclass(frozen=True)
class Review:
    phase: Phase = Phase.LOCKED
    neutral: bool = False


def assess(previous, f):
    """Check one ordered observation. The result classifies a trace and drives nothing."""
    p = previous.phase
    invalid = (p == Phase.HOLD or f.fault or not (f.fresh and f.safety_ok and f.dry)
               or (f.shield_closed and f.shield_open) or (f.pin_in and f.pin_out))
    if invalid:
        return Review(Phase.HOLD)
    resting = (f.parked and f.stopped and f.supported and f.no_flow and f.safe_to_handle
               and f.k1_open and f.k2_open and f.kh_open and f.no_current)
    secured = resting and f.pin_in and f.shield_closed
    if p == Phase.ACCESS:
        return Review(Phase.ACCESS if secured else Phase.HOLD)
    if not (f.screen and f.left_lock and f.right_lock and f.cup):
        return Review(Phase.HOLD)

    buttons = int(f.reset) + int(f.start) + int(f.release)
    edge = previous.neutral and buttons == 1
    following = p
    if p in (Phase.LOCKED, Phase.READY, Phase.SECURED):
        if not secured:
            return Review(Phase.HOLD)
        if edge:
            if p == Phase.LOCKED and f.reset:
                following = Phase.READY
            if p == Phase.READY and f.start:
                following = Phase.OPENING
            if p == Phase.SECURED and f.release:
                following = Phase.ACCESS
    elif p == Phase.OPENING:
        if not (resting and f.pin_in):
            return Review(Phase.HOLD)
        if f.shield_open:
            following = Phase.UNPINNING
    elif p == Phase.UNPINNING:
        if not (resting and f.shield_open):
            return Review(Phase.HOLD)
        if f.pin_out:
            following = Phase.RUNNING
    elif p in (Phase.RUNNING, Phase.WAITING):
        if not (f.pin_out and f.shield_open):
            return Review(Phase.HOLD)
        if p == Phase.RUNNING and f.finished:
            following = Phase.WAITING
        elif p == Phase.WAITING and resting:
            following = Phase.PINNING
    elif p == Phase.PINNING:
        if not (resting and f.shield_open):
            return Review(Phase.HOLD)
        if f.pin_in:
            following = Phase.CLOSING
    elif p == Phase.CLOSING:
        if not (resting and f.pin_in):
            return Review(Phase.HOLD)
        if f.shield_closed:
            following = Phase.SECURED
    else:
        return Review(Phase.HOLD)
    return Review(following, buttons == 0)


def observations():
    """Synthetic ordered events. No claim about dwell, tolerances or physical feasibility."""
    idle = Frame()
    yield idle
    yield replace(idle, reset=True)
    yield idle
    yield replace(idle, start=True)
    yield replace(idle, shield_closed=False)
    clear = replace(idle, shield_closed=False, shield_open=True)
    yield clear
    yield replace(clear, pin_in=False)
    ready = replace(clear, pin_in=False, pin_out=True)
    yield ready
    yield replace(ready, k1_open=False, k2_open=False, stopped=False, parked=False,
                  safe_to_handle=False)
    yield replace(ready, finished=True, safe_to_handle=False)
    yield ready
    yield replace(clear, pin_in=False)
    yield clear
    yield replace(idle, shield_closed=False)
    yield idle
    yield replace(idle, release=True)


if __name__ == "__main__":
    state = Review()
    for index, event in enumerate(observations(), start=1):
        state = assess(state, event)
        print(index, state.phase.name)
