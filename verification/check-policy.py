"""Exhaustively compare the pure implementation to a bounded decision model."""
import ast
from dataclasses import dataclass, replace
from datetime import datetime, timedelta, timezone
from itertools import product
from pathlib import Path
from types import ModuleType

if not __debug__:
    raise SystemExit("Verification requires Python assertions (no -O)")

import altsun_retry_policy as policy


@dataclass(frozen=True)
class Implementation:
    history: object = policy.next_action
    options: object = policy.chain_options
    checkpoint: object = policy.checkpoint_mode
    deadline: object = policy.retry_deadline


class Mismatch(AssertionError):
    """A defined oracle disagreed with an actual observation, not a crash."""

    def __init__(self, section, case, actual, expected):
        self.section = section
        self.case = case
        self.actual = actual
        self.expected = expected
        super().__init__((section, case, actual, expected))


def compare(section, case, actual, expected):
    if actual != expected:
        raise Mismatch(section, case, actual, expected)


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
            compare("history", (vector, start),
                    observed(impl.history, vector, start=start), expected)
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
        compare("options", (supplied, requested_f, requested_p), actual, expected)
        counts["options"] += 1

    counts["checkpoint"] = 0
    valid = {("success", "success"): "required", ("skipped", "skipped"): "absent"}
    for ready, saved, verified in product((None, "success", "failure", "skipped"), repeat=3):
        expected = valid.get((saved, verified), "reject") if ready == "success" else "not-retryable"
        compare("checkpoint", (ready, saved, verified),
                observed(impl.checkpoint, ready, saved, verified), expected)
        counts["checkpoint"] += 1

    counts["timing"] = 0
    finished = datetime(2026, 12, 9, 17, 59, tzinfo=timezone.utc)
    for delay, difference, offset in product((10, 20), (-1, 0, 1), (0, 7)):
        exact = finished.timestamp() + delay * 60
        now = datetime.fromtimestamp(exact + difference, timezone(timedelta(hours=offset)))
        deadline = impl.deadline(finished, now, delay)
        compare("timing", (delay, difference, offset),
                (deadline.timestamp(), now >= deadline), (exact, difference >= 0))
        counts["timing"] += 1
    compare("timing", "future completion",
            observed(impl.deadline, finished, finished - timedelta(seconds=1), 10), "reject")
    counts["timing"] += 1
    counts["midnight timing"] = verify_midnight_witnesses(impl)
    return counts


def midnight_witnesses():
    # Literal arithmetic: 23:55 + 10 minutes = 00:05 on the next date.
    # 05:25Z is 23:55 at UTC-05:30; 05:35Z is 00:05 on its next local date.
    # These expected instants do not come from retry_deadline or its model.
    negative_half_hour = timezone(timedelta(hours=-5, minutes=-30))
    return (
        (
            "UTC date boundary",
            datetime(2026, 12, 10, 23, 55, tzinfo=timezone.utc),
            10,
            datetime(2026, 12, 11, 0, 5, tzinfo=timezone.utc),
            (
                ("before", datetime(2026, 12, 11, 0, 4, 59, tzinfo=timezone.utc), False),
                ("exact", datetime(2026, 12, 11, 0, 5, tzinfo=timezone.utc), True),
                ("after", datetime(2026, 12, 11, 0, 5, 1, tzinfo=timezone.utc), True),
            ),
        ),
        (
            "UTC-05:30 local date boundary",
            datetime(2026, 12, 11, 5, 25, tzinfo=timezone.utc),
            10,
            datetime(2026, 12, 11, 5, 35, tzinfo=timezone.utc),
            (
                (
                    "before",
                    datetime(2026, 12, 11, 0, 4, 59, tzinfo=negative_half_hour),
                    False,
                ),
                (
                    "exact",
                    datetime(2026, 12, 11, 0, 5, tzinfo=negative_half_hour),
                    True,
                ),
                (
                    "after",
                    datetime(2026, 12, 11, 0, 5, 1, tzinfo=negative_half_hour),
                    True,
                ),
            ),
        ),
    )


def verify_midnight_witnesses(impl=Implementation()):
    checks = 0
    for name, finished, delay, expected_deadline, observations in midnight_witnesses():
        for position, now, expected_eligible in observations:
            actual_deadline = impl.deadline(finished, now, delay)
            compare(
                "midnight timing",
                (name, position),
                (actual_deadline, now >= actual_deadline),
                (expected_deadline, expected_eligible),
            )
            checks += 1
    return checks


def verify_midnight_negative_control():
    real = Implementation()
    mutant = replace(
        real,
        deadline=lambda finished, now, delay: real.deadline(
            finished, now, delay - 1
        ),
    )
    try:
        verify_midnight_witnesses(mutant)
    except Mismatch as mismatch:
        expected_deadline, expected_eligible = mismatch.expected
        actual_deadline, actual_eligible = mismatch.actual
        if (
            mismatch.section != "midnight timing"
            or mismatch.case != ("UTC date boundary", "before")
            or actual_deadline != expected_deadline - timedelta(minutes=1)
            or expected_eligible
            or not actual_eligible
        ):
            raise AssertionError("Early-retry mutant failed for an unrelated reason") from mismatch
        return 1
    raise AssertionError("Early-retry mutant survived the midnight timing witnesses")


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
    sections = ("history", "options", "checkpoint", "timing")
    for (name, mutant), section in zip(mutants.items(), sections, strict=True):
        try:
            verify(mutant)
        except Mismatch as mismatch:
            if mismatch.section == section and mismatch.actual != mismatch.expected:
                continue
            raise AssertionError(f"Wrong oracle mismatch: {name}") from mismatch
        raise AssertionError(f"Negative control survived: {name}")
    return len(mutants)


@dataclass(frozen=True)
class ReasonCase:
    name: str
    method: str
    good: tuple
    good_result: object
    bad: tuple
    reason: str
    guard: str
    keywords: tuple = ()


def reason_cases():
    # Literal known-answer controls from the caller contract and fail-closed
    # policy: one valid and one invalid input for each distinct refusal reason.
    F = ("completed", "failure")
    S = ("completed", "success")
    now = datetime(2026, 12, 9, 17, 59, tzinfo=timezone.utc)
    return (
        ReasonCase("earlier attempt", "next_action", ((F, F),), ("check-retry", 3),
                   ((S, F),), "Earlier attempt was not a completed failure",
                   'all(item == ("completed", "failure") for item in history[:-1])',
                   (("start", False),)),
        ReasonCase("unknown floor", "chain_options", ((), ((0, 0),), None, None), (0, 0),
                   ((), ((-1, 0),), None, None),
                   "Unknown coverage floor in legacy ledger", "valid_floor(floor)"),
        ReasonCase("unknown pacing", "chain_options", ((), ((0, 2),), None, None), (0, 2),
                   ((), ((0, 1),), None, None),
                   "Unknown pacing in legacy ledger", "valid_pause(pause)"),
        ReasonCase("conflicting floor", "chain_options", (((1, 0),), ((1, 0),), None, None), (1, 0),
                   (((1, 0),), ((2, 0),), None, None),
                   "Conflicting coverage floors for report", "len(floors) <= 1"),
        ReasonCase("conflicting pacing", "chain_options", (((0, 0),), (), None, 0), (0, 0),
                   (((0, 0),), (), None, 2),
                   "Conflicting pacing for report", "len(pauses) <= 1"),
        ReasonCase("checkpoint evidence", "checkpoint_mode", ("success", "skipped", "skipped"), "absent",
                   ("success", "skipped", "success"),
                   "Inconsistent checkpoint step outcomes",
                   '(save, verify) in {("success", "success"), ("skipped", "skipped")}'),
        ReasonCase("future completion", "retry_deadline", (now, now, 10), now + timedelta(minutes=10),
                   (now + timedelta(seconds=1), now, 10),
                   "Predecessor completion is in the future", "finished <= now"),
    )


def reason_observation(module, case, args):
    try:
        return ("return", getattr(module, case.method)(*args, **dict(case.keywords)))
    except module.UnsafeState as error:
        return ("reject", error.args)


def check_reason(module, case, *, valid):
    expected = ("return", case.good_result) if valid else ("reject", (case.reason,))
    compare("reason", (case.name, valid),
            reason_observation(module, case, case.good if valid else case.bad), expected)


def synthetic_module(source):
    module = ModuleType("synthetic_policy_mutant")
    exec(compile(source, "<synthetic policy mutant>", "exec"), module.__dict__)
    return module


def replace_once(source, old, new):
    if source.count(old) != 1:
        raise AssertionError(f"Non-unique mutation target: {old}")
    changed = source.replace(old, new)
    if changed == source:
        raise AssertionError(f"Vacuous mutation: {old}")
    return changed


def verify_reason_controls():
    cases = reason_cases()
    assert len(cases) == len({case.name for case in cases}) == len({case.reason for case in cases}) == 7
    source = Path(policy.__file__).read_text(encoding="utf-8")
    for case in cases:
        check_reason(policy, case, valid=True)
        check_reason(policy, case, valid=False)
    killed = 0
    for case in cases:
        # Removing a real guard or corrupting its actual UnsafeState reason
        # must each produce a behavioral disagreement on that guard's witness.
        guard = "require(" + case.guard + ","
        variants = (("disabled guard", replace_once(source, guard, "require(True,")),
                    ("wrong reason", replace_once(source, repr(case.reason).replace("'", '"'),
                                                  '"Synthetic wrong refusal reason"')))
        for kind, variant in variants:
            mutant = synthetic_module(variant)
            check_reason(mutant, case, valid=True)
            try:
                check_reason(mutant, case, valid=False)
            except Mismatch as mismatch:
                assert mismatch.section == "reason"
                assert mismatch.case == (case.name, False)
                assert mismatch.expected == ("reject", (case.reason,))
                assert mismatch.actual != mismatch.expected
                # Guard removal must actually accept the invalid evidence;
                # reason mutation must still reject, but for the wrong reason.
                if kind == "disabled guard":
                    assert mismatch.actual[0] == "return", (case.name, mismatch.actual)
                else:
                    assert mismatch.actual == ("reject", ("Synthetic wrong refusal reason",))
                killed += 1
            else:
                raise AssertionError(f"Reason-specific mutant survived: {case.name}, {kind}")
    return len(cases), killed


if __name__ == "__main__":
    counts = verify()
    print(f"{sum(counts.values())} bounded cases {counts}; {verify_negative_controls()} mutants rejected")
    cases, mutants = verify_reason_controls()
    print(f"{cases} valid reason witnesses; {cases} exact refusal witnesses; "
          f"{mutants} actual reason-specific source mutants rejected")
    print(f"{verify_midnight_negative_control()} early-retry midnight mutant rejected for its timing mismatch")
