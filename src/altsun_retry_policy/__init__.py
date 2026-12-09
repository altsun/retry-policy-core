"""Pure retry decisions; callers supply observed evidence, clock and delays.

No network, durable state, third-party dependencies or application configuration.
The coordinator remains responsible for validating transport evidence and reserving
an attempt atomically before sending a request.
"""

from datetime import timedelta


class UnsafeState(Exception):
    """Insufficient evidence: stop rather than dispatch."""


def require(condition, message):
    if not condition:
        raise UnsafeState(message)


def valid_floor(value):
    return type(value) is int and 0 <= value <= 999999


def valid_pause(value):
    return type(value) is int and value in (0, 2)


def chain_options(observed, stored, requested_floor, requested_pause):
    """Choose immutable report options from normalized run and ledger evidence."""
    floors = {floor for floor, _ in observed}
    pauses = {pause for _, pause in observed}
    for floor, pause in stored:
        require(valid_floor(floor), "Unknown coverage floor in legacy ledger")
        require(valid_pause(pause), "Unknown pacing in legacy ledger")
        floors.add(floor)
        pauses.add(pause)
    if requested_floor is not None:
        floors.add(requested_floor)
    require(len(floors) <= 1, "Conflicting coverage floors for report")
    if requested_pause is not None:
        pauses.add(requested_pause)
    require(len(pauses) <= 1, "Conflicting pacing for report")
    return next(iter(floors), 0), next(iter(pauses), 0)


def next_action(history, *, start):
    """Return (action, target) from contiguous, reconciled attempt evidence."""
    if not history:
        return ("dispatch", 1) if start else ("no-run", None)
    require(all(item == ("completed", "failure") for item in history[:-1]),
            "Earlier attempt was not a completed failure")
    status, conclusion = history[-1]
    if status != "completed":
        return "in-progress", None
    if conclusion == "success":
        return "succeeded", None
    if len(history) == 3:
        return "attempt-limit", None
    if conclusion != "failure":
        return "not-retryable", None
    return "check-retry", len(history) + 1


def checkpoint_mode(ready, save, verify):
    """Classify predecessor evidence before looking up a checkpoint."""
    if ready != "success":
        return "not-retryable"
    require((save, verify) in {("success", "success"), ("skipped", "skipped")},
            "Inconsistent checkpoint step outcomes")
    return "required" if save == "success" else "absent"


def retry_deadline(finished, now, delay_minutes):
    """Compute the first eligible instant for a verified predecessor."""
    require(finished <= now, "Predecessor completion is in the future")
    return finished + timedelta(minutes=delay_minutes)
