# Phase 1 merge and cleanup governance adoption

Risk L1: immutable policy-text identity, with a strict no-operational-authority
boundary. No code, settings, rule definitions, workflows, hooks, deployment,
scanner or real Git cleanup is changed. This adopts only the source sections
"Merge commits (required)" and "Post-merge cleanup" through the final content-line LF, excluding the single inter-section blank
line before "Source code provenance". Existing local instructions and historical
pins/receipts remain byte-identical except the additive AGENTS.md section.

Exact Retry Policy Core base `17f584e5e1ae43fea7aa657a82b945dcbf6b89f6`,
tree `920b836c7b8e6bce8b370cc16141c963c4b1fcc8`. Immutable Agent Ops
canonical merge `320b1385ca3cde6140c07b17b60bebab3d491efb`,
tree `94807cef25676eba5d5a0988a5def1d8804041d7`, Git blob
`d7c3cc5ebf3db68f9d466c8846d085e8c331758b`, SHA-256
`ad552438bec7f1661040a639dfbf916ac9dcbb29dc763d37a4eb8e6f9c490212`.
The full 14,635-byte public source in canonical-git.md is verification input
only, not an additional adopted rule. Its exact 4,446-byte excerpt has SHA-256
`d854889acd1f950a5a92544c06860fb3f37f5723a807c17528c554b3b6b932ed`
and Git blob `3d56cd44ffcb3ba3b1b69d471dfd4b238d7f5049`.
Relative links inside the byte-exact excerpt are canonical-repository links;
follow the immutable canonical links in AGENTS.md for canonical evidence.
The local source file was read from the identical reviewed tree and confirmed
against the actual merged commit/blob returned by GitHub. Canonical main
applicable CI and CodeQL completion must be independently verified before
this candidate is published.

Replay in a clean exact-base candidate checkout after staging the five paths:

    python -I -B verification/shared-rule-merge-cleanup-adoption/check.py --staged
    python -I -B -O verification/shared-rule-merge-cleanup-adoption/check.py --staged

For an exact one-parent candidate commit replace --staged with its SHA.
The checker enforces the exact base, path additions, prior AGENTS blob,
strict append, full canonical Git blob and SHA-256, unique section boundaries,
exact snapshot bytes and digest. Independent 64-world Boolean identity oracle
has one known-valid admission; individual literal negatives and six actual
predicate omission mutants exercise the real byte checker. Seven literal
safety witnesses independently corroborate the intended canonical semantics.
Explicit errors are not Python assertions and survive optimized mode.
This is bounded local identity evidence, not formal proof of live GitHub
policy/enforcement, operational ownership, CI authority or safe deletion.

Preflight observed owner-controlled active public nonfork repository, current
main protected; exact active baseline 30976216 and strict quality gate
31047195, no merge queue or linear-history requirement observed. Merge/squash/
rebase and auto-delete are currently enabled; auto-merge disabled. A later
authorized native settings change must disable squash, rebase and automatic
branch deletion and narrow the baseline rule's allowed merge methods to merge,
without relaxing other protections or quality gate. No setting mutation now.
Active external PRs #19, #13, #10, #8 have only disjoint README/EXAMPLES/test
paths; keep all contributor refs and work undisturbed and recheck before push.
No Pages/environment/deployment observed, existing public free CI and advisory
main scanner workflow retained; no manual scan or deployment.

Phase 1 only. Retain all real refs and worktrees even with ELIGIBLE dry-run
and successful post-merge CI. Phase 2 (#309) remains HOLD; overall #288 stays
open. No operational cleanup, activation, automatic deletion, cleanup hook,
executor or scheduling is authorized. No provider, credential, paid call,
actual deletion, new scanner, workflow dispatch or deployment in this proof.

## Actual offline staged receipt

Native Windows CPython 3.12.0 / Git 2.45.2.windows.1 and existing WSL
Ubuntu-22.04 CPython 3.10.12 / Git 2.34.1 (unprivileged network-isolated
namespace) executed the two commands above, normal and optimized, all four
exit 0. Actual output for each: 64 identity worlds / 1 admitted / FP 0 /
FN 0; 7 literal safety witnesses; 15 reason-specific negatives; 6/6 real
guard omission mutants killed; authority NONE. Exact resulting AGENTS blob
`7621e72b1ba157570ce2bdab2df5a79c2f2ccae4`. The earlier full raw boundary
including the final blank separator caused git diff --cached --check to flag
a new blank at EOF; the documented deterministic content-line interval
excludes that separator only. Final staged diff check exits 0.
Existing tracked rules/receipts and all contributor paths preserved.
The actual existing hosted Verify retry policy CI commands remain unchanged;
full existing CI is a separate gate, not claimed by this local identity proof.

## V2 correction and actual Git identity receipt

The preceding V1 receipt is historical and does not establish acceptance.
Independent review reproduced two false accepts: changing the snapshot index
entry to 120000 with the identical blob, and passing an unreferenced merge
commit whose first parent was BASE but which had a second parent. V2 checks
all five exact entries, stage 0 and ordinary 100644 blob mode in the staged
index or committed tree, and exactly one ordered parent equal to BASE in
committed mode. A candidate reference is resolved to its full commit ID.
No canonical or adopted rule content, prior pins or source scope changed.

The V2 checker additionally creates a unique disposable Git repository with
a read-only alternate object store, a private index and unreferenced synthetic
commit objects, no checkout of a symlink, no real ref changes, no hooks or
remote. The real Git metadata is read through the same entry and parent
projector/guard used by the CLI. It checks two actual ordinary positives
(staged and committed); 20 actual mode negatives (120000/100755 for each
of all five paths, both index and commit); one single nonzero stage;
three wrong parent shapes (2-parent, wrong single parent, root); and one
missing index entry. Each fails its intended reason. Four actual metadata
predicate-removal mutants reproduce their counterexample while accepting
the ordinary positive. All previous 64-world, 15 negative, seven literal
safety witness and six content omission mutant checks remain.

Native Windows CPython 3.12.0 / Git 2.45.2.windows.1 and WSL Ubuntu-22.04
CPython 3.10.12 / Git 2.34.1 (unshare -Urn) normal and -O: all four
exit 0. Each reports 2 actual Git positives, 25 actual negatives,
4 metadata mutants killed, plus the identical prior 64 worlds/1 admit/
FP 0/FN 0, 15 negatives, 7 safety witnesses and six content mutants.
The isolated actual fixture needs the BASE and its first parent objects
available locally; shallow/missing history fails rather than relaxing
the evidence. No network, live GitHub write, deletion of real refs,
deployment or operational authority. Phase 2 remains HOLD.
