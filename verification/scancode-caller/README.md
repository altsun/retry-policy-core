# Advisory ScanCode caller: scoped offline integration

Consumer: altsun/retry-policy-core, exact reviewed base `118a33178220d078c48a819397c4655bb21ac980`.
Central reusable workflow: `altsun/agent-ops/.github/workflows/scancode-license-receipt.yml@1f0bf2fbaf1afc81efdcac07a7946a653db6eee8`.
Root must independently verify that exact merged central SHA, signature, workflow identity, existing main CI and owner authority before publication; this generator cannot establish them.

L2 local caller identity and admission model. The exact caller exposes only default-main push and workflow_dispatch (no inputs), a fixed owned/public/nonfork repository identity, default branch and exact ref; permissions contents:read, no caller steps, secrets or options. The central workflow must independently enforce the same boundary. No raw scanner output or artifacts are authorized by this caller. Existing CD scope remains separately governed.

Exactly three added paths: the workflow, check.py and this evidence. In-repo check uses independently specified literal caller bytes, exact pre-existing base, added path set, literal finite expected tuples and typed Boolean guard projection. It compares 13,122 worlds, two admitted events, FP/FN=0 expected, ten modeled guard mutants and 13 source-byte/path negative controls. This is not a proof of GitHub expression semantics, hosted execution, actual content/license results, scanner correctness, vulnerability or legal compliance. No UI change.

Replay after staging (and again at signed HEAD):
- `python -I -B verification/scancode-caller/check.py --staged`
- `python -I -B -O verification/scancode-caller/check.py --staged` (expected exit 1)
- `python -I -B verification/scancode-caller/check.py HEAD`

**Actual consumer receipt pending**: append observed commands, exact exit statuses, result and limitations before creating a real PR. Do not describe synthetic template tests as actual CI/scan.

## Actual staged native receipt

- Exact active owned public nonfork default main and shared rule pins verified; current open PRs #8/#10/#13 have no caller path overlap. Existing Verify workflow runs PR/main Python3.13/3.15; no auto-CD. No new trigger for PR on ScanCode.
- Merged central #172 Verified at the pin above, exact workflow Git blob e6cd1f115231d3292b05fc287b1599a88ee58617. First actual ForkLens main 972a0c724b914a68f8be414d3e8c3cf096ddd318 hosted run 52326120293 job 161832968112 succeeded publishing REVIEW_REQUIRED (80 verified files, 77 unknown file licenses, authority false; no raw artifacts). Not security/legal clearance.
- Prior authorized exact same-base preview 14 files exit 0; no new runner preview or scan. New three ordinary static path/blob additions and tracked file count/byte bounds checked from Git tree metadata only; future hosted actual source preview remains mandatory and may HOLD.
- Native Windows Python3.12.0 normal exit 0, optimized exit 1 explicit guard (no traceback); existing native policy replay using PYTHONPATH=src python -B verification/check-policy.py exit 0: 7,075 bounded cases, four mutants rejected, 7 valid and 7 refusal reason witnesses, 14 reason-specific source mutants rejected. Hosted Python3.13/3.15 NOT RUN here. Diff check exit 0. No scan, provider, CI invocation, deployment or UI changes.

```json
{"admitted": 2, "base": "118a33178220d078c48a819397c4655bb21ac980", "central_file": "scancode-license-receipt.yml", "central_pin": "1f0bf2fbaf1afc81efdcac07a7946a653db6eee8", "changed_paths": [".github/workflows/scancode-license-inventory.yml", "verification/scancode-caller/README.md", "verification/scancode-caller/check.py"], "fn": 0, "fp": 0, "modeled_mutation_detections": {"default": 4, "event": 4, "fork": 4, "loose-fork": 2, "loose-private": 2, "owner": 4, "payload": 4, "private": 4, "ref": 4, "repo": 4}, "negative": 13, "negative_controls": ["arbitrary-input", "extra-trigger", "missing-fork-guard", "missing-public-guard", "mutable-pin", "raw-artifact-step", "secret-inheritance", "write-permission", "wrong-branch", "wrong-pin", "wrong-repository", "missing-path", "extra-path"], "positive": 1, "repo": "retry-policy-core", "scope": "exact local caller bytes and finite model; no workflow execution", "status": "PASS", "workflow_sha256": "db4a3ebedea6a4c2078166d1a6f2c2295405aca7915fb8c3a90408bbd6d9d8f4", "worlds": 13122}
```
Static exact staged tree metadata: 14 base files / 60209 bytes, 17 candidate files / 72380 bytes before this short metadata note. All three new paths ordinary 100644 blobs; no fresh preview or scanner invocation.
