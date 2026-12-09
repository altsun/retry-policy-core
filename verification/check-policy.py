"""Exhaustively compare the pure implementation to a bounded decision model."""
import ast
from dataclasses import dataclass, replace
from datetime import datetime, timedelta, timezone
from itertools import product
from pathlib import Path

import altsun_retry_policy as policy


@dataclass(frozen=True)
class Implementation:
    history: object = policy.next_action
    options: object = policy.chain_options
    checkpoint: object = policy.checkpoint_mode
    deadline: object = policy.retry_deadline


def observed(fn, *args, **kwargs):
    try:
        return fn(*args, **kwargs)
    except policy.UnsafeState:
        return "reject"


def verify(impl=Implementation()):
    counts = {}
    source = ast.parse(Path(policy.__file__).read_text(encoding="utf-8"))
    imports = [
        (node.level, node.module, tuple(alias.name for alias in node.names))
        if isinstance(node, ast.ImportFrom) else node
        for node in ast.walk(source) if isinstance(node, (ast.Import, ast.ImportFrom))
    ]
    assert imports == [(0, "datetime", ("timedelta",))], "core direct imports"
    # Independent decision table: row is terminal state, column is chain size.
    F = ("completed", "failure")
    S = ("completed", "success")
    Q = ("queued", None)
    R = ("in_progress", None)
    C = ("completed", "cancelled")
    U = ("completed", None)
    states = (F, S, Q, R, C, U)
    stop = (("not-retryable", None), ("not-retryable", None), ("attempt-limit", None))
    pending = (("in-progress", None),) * 3
    table = {F: (("check-retry", 2), ("check-retry", 3), ("attempt-limit", None)),
             S: (("succeeded", None),) * 3,
             Q: pending, R: pending, C: stop, U: stop}
    counts["history"] = 0
    for size in range(4):
        for vector, start in product(product(states, repeat=size), (False, True)):
            if not vector:
                expected = (("no-run", None), ("dispatch", 1))[start]
            else:
                expected = table[vector[-1]][size - 1] if vector[:-1] == (F,) * (size - 1) else "reject"
            assert observed(impl.history, vector, start=start) == expected, ("history", vector, start)
            counts["history"] += 1

    # A valid configuration must explain EVERY non-absent evidence item.
    valid_pairs = tuple(product((0, 1, 612, 999999), (0, 2)))
    invalid_ledger = ((None, 0), (-1, 0), (True, 0), (1000000, 0),
                      (0, None), (0, False), (0, 1))
    counts["options"] = 0
    for run, stored, extra_stored, requested_f, requested_p in product(
        (None, *valid_pairs), (None, *valid_pairs, *invalid_ledger),
        (None, (0, 0), (612, 2)),
        (None, 0, 1, 612, 999999), (None, 0, 2),
    ):
        supplied = tuple(x for x in (run, stored, extra_stored) if x is not None)
        consistent = [
            pair for pair in valid_pairs
            if all(type(x[0]) is int and type(x[1]) is int and x == pair for x in supplied)
            and requested_f in (None, pair[0]) and requested_p in (None, pair[1])
        ]
        expected = consistent[0] if consistent else "reject"  # order picks default 0 if unconstrained
        actual = observed(impl.options, () if run is None else (run,),
                          tuple(x for x in (stored, extra_stored) if x is not None),
                          requested_f, requested_p)
        assert actual == expected, ("options", supplied, requested_f, requested_p)
        counts["options"] += 1

    counts["checkpoint"] = 0
    valid = {("success", "success"): "required", ("skipped", "skipped"): "absent"}
    for ready, saved, verified in product((None, "success", "failure", "skipped"), repeat=3):
        expected = valid.get((saved, verified), "reject") if ready == "success" else "not-retryable"
        assert observed(impl.checkpoint, ready, saved, verified) == expected, (
            "checkpoint", ready, saved, verified)
        counts["checkpoint"] += 1

    counts["timing"] = 0
    finished = datetime(2026, 12, 9, 17, 59, tzinfo=timezone.utc)
    for delay, difference, offset in product((10, 20), (-1, 0, 1), (0, 7)):
        exact = finished.timestamp() + delay * 60
        now = datetime.fromtimestamp(exact + difference, timezone(timedelta(hours=offset)))
        deadline = impl.deadline(finished, now, delay)
        assert deadline.timestamp() == exact and (now >= deadline) == (difference >= 0), (
            "timing", delay, difference, offset)
        counts["timing"] += 1
    assert observed(impl.deadline, finished, finished - timedelta(seconds=1), 10) == "reject"
    counts["timing"] += 1
    return counts


def verify_negative_controls():
    real = Implementation()
    mutants = {
        "fourth attempt": replace(real, history=lambda h, *, start: (
            ("check-retry", 4) if h == (("completed", "failure"),) * 3
            else real.history(h, start=start))),
        "discard stored parameters": replace(real, options=lambda r, _s, f, p: real.options(r, (), f, p)),
        "trust mismatched evidence": replace(real, checkpoint=lambda r, s, _v: real.checkpoint(r, s, s)),
        "retry a minute early": replace(real, deadline=lambda f, n, d: real.deadline(f, n, d - 1)),
    }
    for name, mutant in mutants.items():
        try:
            verify(mutant)
        except AssertionError:
            continue
        raise AssertionError(f"Negative control survived: {name}")
    return len(mutants)


if __name__ == "__main__":
    counts = verify()
    print(f"{sum(counts.values())} bounded cases {counts}; {verify_negative_controls()} mutants rejected")
