# Trying the retry policy offline

Run these examples from the repository root with Python 3.12 or later.
The command uses the checkout directly and needs no package installation.

```sh
PYTHONPATH=src python -m doctest EXAMPLES.md
```

No returned action authorizes dispatch. The caller still has to verify the
predecessor, check the cutoff and reserve the attempt atomically. If the policy
raises `UnsafeState`, stop and reconcile the evidence.

## Read the attempt history

One completed failure makes attempt two a candidate for further checks.
A success ends the chain, as does a third failed attempt.

```pycon
>>> from altsun_retry_policy import next_action
>>> failure = ("completed", "failure")
>>> next_action([failure], start=False)
('check-retry', 2)
>>> next_action([failure, ("completed", "success")], start=False)
('succeeded', None)
>>> next_action([failure] * 3, start=False)
('attempt-limit', None)

```

## Keep options fixed across attempts

The stored coverage floor and pause still apply when the caller omits them.
Asking for a different floor conflicts with the stored evidence.

```pycon
>>> from altsun_retry_policy import UnsafeState, chain_options
>>> stored = [(80, 2)]
>>> chain_options([], stored, requested_floor=None, requested_pause=None)
(80, 2)
>>> try:
...     chain_options([], stored, requested_floor=90, requested_pause=None)
... except UnsafeState as error:
...     print(error)
Conflicting coverage floors for report

```

## Check the predecessor and deadline

Check readiness first. If the predecessor was not ready, stop without a
lookup. Once readiness succeeds, look up a saved and verified checkpoint.
Saving it but skipping verification leaves inconsistent evidence.

```pycon
>>> from altsun_retry_policy import checkpoint_mode
>>> checkpoint_mode("failure", "success", "success")
'not-retryable'
>>> checkpoint_mode("success", "success", "success")
'required'
>>> try:
...     checkpoint_mode("success", "success", "skipped")
... except UnsafeState as error:
...     print(error)
Inconsistent checkpoint step outcomes

```

The delay starts at completion. At 12:01 UTC, a five-minute delay after
a 12:00 completion still has four minutes left.

```pycon
>>> from datetime import UTC, datetime
>>> from altsun_retry_policy import retry_deadline
>>> finished = datetime(2026, 1, 1, 12, 0, tzinfo=UTC)
>>> now = datetime(2026, 1, 1, 12, 1, tzinfo=UTC)
>>> retry_deadline(finished, now, delay_minutes=5).isoformat()
'2026-01-01T12:05:00+00:00'

```
