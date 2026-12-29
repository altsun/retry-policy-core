# Retry Policy Core / Lõi quyết định retry

No runtime dependencies. The package decides which
retry action to consider, how to reconcile immutable options, when a checkpoint
is required, and the earliest retry time. It does not fetch, persist, schedule,
reserve or dispatch anything.

```python
from altsun_retry_policy import next_action

assert next_action([("completed", "failure")], start=False) == ("check-retry", 2)
```

**Caller contract.** Supply normalized, contiguous history of zero to three
attempts; previously validated options; normalized checkpoint states; and
comparable, timezone-aware timestamps. An action from this library does not
authorize dispatch. The application must verify the predecessor, enforce
the report cutoff, and reserve the attempt atomically. Inconsistent supplied
evidence may raise `UnsafeState`; do not treat that outcome as a retry.

**Tiếng Việt.** Thư viện chỉ tính quyết định từ dữ liệu đầu vào đã chuẩn hóa:
chuỗi tối đa ba lần thử, cấu hình đã kiểm tra, checkpoint và mốc thời gian có
múi giờ. SQLite, scheduler, kiểm tra dữ liệu và gửi yêu cầu vẫn do ứng dụng
đảm nhiệm. Khi gặp `UnsafeState`, không được gửi lại.

## Build and check / Tạo và kiểm chứng

With setuptools and wheel already installed, run from this directory:

```sh
python -m pip wheel --no-index --no-deps --no-build-isolation -w dist .
python -m pip install --no-index --no-deps dist/altsun_retry_policy-0.1.0-py3-none-any.whl
python -I verification/check-policy.py
```

The checker enumerates 7,075 bounded cases: normalized attempt states
(518), immutable options (6,480), checkpoint classification (64), and
retry-time cases (13). It must reject four intentionally faulty versions:
attempt four, discarded stored options, mismatched checkpoints, and early
retry. This demonstrates the declared finite model, not all Python inputs,
transport, durable idempotency, or hosted CI savings. The scheduler's
database and provider integration tests remain outside this package.

The installed wheel passed the model on Python 3.12 and 3.13. GitHub Actions
checks the source on Python 3.13 and 3.15; the package requires Python 3.12+.

## License / Giấy phép

MIT. This repository is source-only; the package is not published to PyPI.

## CodeRabbit (optional / tùy chọn)

This repository is configured for manual reviews only. If the CodeRabbit GitHub
App has access to this repository, use `@coderabbitai review` on a ready PR.
Do not grant access to other repositories or enable paid or automatic features
for this setup. This configuration is not a required merge check.

Chỉ gọi review thủ công bằng `@coderabbitai review` trên PR không còn draft.
Việc cấp quyền cho app chỉ áp dụng riêng repo này; không bật gói trả phí hay tự
duyệt, sửa hoặc chặn PR. Cấu hình trong repo không tự cấp quyền cho app.

Run `python verification/coderabbit/check_policy.py` to verify the declared
policy. The checker, copied from Agent Ops at `4a46498ac9db971dfd2622f83a243b2435e21128`,
covers 64 modeled event combinations and six formatting variants, and rejected
seven negative controls. It does not test the service, GitHub permissions, or
the delivery of a real review. / Bộ kiểm chứng chỉ xác nhận chính sách khai báo,
không xác nhận quyền app hay hành vi thực tế của dịch vụ.

## Reason-specific verification extension (2026-12-27)

Risk L3 (retry invariant verification only). Evaluated base revision
c8d8284e4ec94f2bef469dc0a178074d1865cf0e, tree
b1da3f4d5606dab69d37150c9082d9bfcf5b8c65. The production policy is
unchanged (Git blob fb9d9372055393a70eb568b956b2cb185ca78d46);
package metadata and existing CI workflow are also unchanged. The
historical wheel and hosted evidence above retain their original scope.

The existing independent 7,075-case decision model and four fault classes
are preserved. New literal known-answer controls pair a valid return
with an exact UnsafeState refusal for each of seven independently specified
reasons: earlier non-failure predecessor, unknown ledger floor, unknown
ledger pacing, conflicting floor, conflicting pacing, inconsistent
checkpoint, and future completion. The cases respect the caller contract
except for the precise invalid evidence deliberately varied.

A positive case must return the literal value; an invalid case must raise
UnsafeState with exactly the expected reason. For every reason, the verifier
changes exactly one real source guard to a permissive condition or changes
only its refusal message, compiling the resulting pure in-memory policy.
Both the original and mutant must accept that reason's positive case. A
disabled-guard mutant must actually return for invalid evidence, and a
wrong-message mutant must reject with the wrong literal reason. Thus neither
a crash nor an unrelated assertion is credited as a killed mutant. The four
historical wrapper mutants now require a typed actual/expected mismatch
from their intended model section, not arbitrary AssertionError.

Reproduce from the checkout (no package install or network):

    PYTHONPATH=src python verification/check-policy.py
    PYTHONPATH=src python -O verification/check-policy.py

Exact offline execution receipts on the candidate verification source:
- Windows Python 3.12.0: normal exit 0; 7,075 bounded cases, four existing
  mutants, seven valid and seven exact refusal witnesses, 14 actual source
  mutants all rejected for their intended behavior (no surviving mutant).
  Optimized mode exit 1, explicit refusal before evaluation; no PASS.
- WSL Ubuntu-22.04 Python 3.10.12: same observed results and exit codes,
  supplementary only (below supported Python 3.12+ floor). No supported
  Python 3.12/3.13/3.15 executable was available in that distribution;
  separate Ubuntu WSL distribution could not mount its disk. No packages
  downloaded. Hosted 3.13/3.15 and a new installed-wheel run NOT RUN.

The evidence remains bounded to the normalized pure policy and explicit
reason witnesses; it does not prove unbounded histories, input
normalization, atomic dispatch reservation, network or checkpoint storage.
No production, scanner, CI dispatch, adoption, merge or deployment.



## Installed-wheel verification

Run from the repository root:

```powershell
python verification/check-installed-wheel.py
```

The verifier builds the wheel using locally available build tools, without
package-index access or build isolation. It creates a fresh virtual environment,
installs only the locally built wheel, and runs isolated checks from outside
the source checkout.

The checks verify the installed package's import location and version,
representative retry-policy behaviour, and rejection of inconsistent
checkpoint evidence. The existing policy verification suite is also run
against the installed environment.

Evidence from the Windows Python 3.13.3 run:
- Offline wheel build: exit 0.
- Offline wheel installation: exit 0.
- Installed-wheel behavioural checks: passed.
- Existing policy verification suite: passed.
- Overall process: exit 0.

The wheel SHA-256 is printed for each run. It identifies that particular
build artifact and should not be treated as a permanent digest across builds.

This verifies the tested wheel on the recorded local environment. It does
not establish compatibility across every supported Python version, prove
hosted CI behaviour, or replace tests of application-level persistence,
scheduling, and atomic dispatch. The build also requires setuptools and
wheel to be available locally.
 
Source commit: "0dc29a51d47a1bc1a560635e5122431faacd37c0"