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
