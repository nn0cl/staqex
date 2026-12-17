# LISS-0596 inherited-guard compatibility — Phase 1 Red execution request

## Review Target

- Artifact: [accepted Phase 0 design](2026-12-10-liss-0596-inherited-guard-phase0-design.md) and this execution packet.
- Current phase: Phase 1 Red execution authorized under the 2026-12-11
  LISS-0596 refactor-autonomy grant.
- Requested approval: AI-delegated execution of this bounded Phase 1 Red
  correction.
- Approval type: AI-delegated phase decision.
- Approved scope: exact inherited-reader projection for the accepted LISS-0596 source shape, with regression tests for historical and successor trees.
- Implementation allowed: no. No production source edits or behavior changes.
- Post-review required: same-context review and AI-delegated Phase 1
  acceptance under the grant; Phase 2 remains a distinct decision after this
  Red and all compatibility checks pass.
- Execution batch ID: none.

## Scope and allowed paths

Phase 0 accepted a closed test-side compatibility design. This Phase 1 request
authorizes only test/support/fixture changes in these paths:

- `tests/liss_0590_guard_support.py`
- `tests/liss_0591_guard_support.py`
- `tests/liss_0592_guard_support.py`
- `tests/liss_0593_guard_support.py`
- `tests/test_liss_0593_pure_families_red.py`
- `tests/liss_0596_guard_support.py`
- `tests/test_liss_0596_residual_body_split_red.py`
- `tests/fixtures/liss_0596/baseline.json`
- `tests/fixtures/liss_0596/source-typecheck.txt`
- `tests/fixtures/liss_0596/source-parser.txt`
- `tests/fixtures/liss_0596/carrier-00.txt` through `carrier-15.txt` (one exact original for each accepted carrier).
- 15 immutable predecessor module snapshots at the following exact paths; the two new production paths remain absent from predecessor evidence:
  - `tests/fixtures/liss_0596/predecessors/compiler/staqex/typechecking/context.py.txt`
  - `tests/fixtures/liss_0596/predecessors/compiler/staqex/typechecking/declarations.py.txt`
  - `tests/fixtures/liss_0596/predecessors/compiler/staqex/typechecking/dimensions.py.txt`
  - `tests/fixtures/liss_0596/predecessors/compiler/staqex/typechecking/evolution.py.txt`
  - `tests/fixtures/liss_0596/predecessors/compiler/staqex/typechecking/inference.py.txt`
  - `tests/fixtures/liss_0596/predecessors/compiler/staqex/typechecking/operators.py.txt`
  - `tests/fixtures/liss_0596/predecessors/compiler/staqex/parsing/context.py.txt`
  - `tests/fixtures/liss_0596/predecessors/compiler/staqex/parsing/expressions.py.txt`
  - `tests/fixtures/liss_0596/predecessors/compiler/staqex/parsing/operators.py.txt`
  - `tests/fixtures/liss_0596/predecessors/compiler/staqex/parsing/recovery.py.txt`
  - `tests/fixtures/liss_0596/predecessors/compiler/staqex/parsing/scientific.py.txt`
  - `tests/fixtures/liss_0596/predecessors/compiler/staqex/parsing/statements.py.txt`
  - `tests/fixtures/liss_0596/predecessors/compiler/staqex/parsing/top_level.py.txt`
  - `tests/fixtures/liss_0596/predecessors/compiler/staqex/typecheck.py.txt`
  - `tests/fixtures/liss_0596/predecessors/compiler/staqex/parser.py.txt`
- One exact carrier snapshot for `tests/test_liss_0593_pure_families_red.py`, represented by its declared carrier fixture.

`docs/testing/active-red-tests.toml` may receive only the LISS-0596 phase and
review-condition metadata update needed to register the new Red node IDs.
This phase transition update is included in this request. No other paths are
allowed. Four already-dirty LISS-0593/0594 files are user worktree inputs;
their existing content must be preserved and hashed as the starting carrier
state before additive edits:
`tests/liss_0593_guard_support.py`,
`tests/test_liss_0591_guard_migration_red.py`,
`tests/test_liss_0593_guard_composition_red.py`, and
`tests/test_liss_0594_unitarity_family_red.py`.

The LISS-0596 grant protects these existing bytes as starting inputs. Captured
before this Phase 1 correction:

| Dirty carrier | Starting SHA-256 |
|---|---|
| `tests/liss_0593_guard_support.py` | `1c788a811de94c2019658dab70912d139a263625cdbd4d24253ab902abacfef5` |
| `tests/test_liss_0591_guard_migration_red.py` | `6994f0f3e70b6a88b5f90b795cb93366dce9eb93693809f85e6cebd256a4a606` |
| `tests/test_liss_0593_guard_composition_red.py` | `f4babe20462fe361975cb78c01365e32f2cb008ac2bdbb93be58b5a0f53aea53` |
| `tests/test_liss_0594_unitarity_family_red.py` | `949f912f725f571b43eff9ab267909d43d90e34aab5bbc015362990a3f29c8c3` |

All 15 predecessor snapshots were confirmed byte-identical to accepted base
`d79fd9cf7eaaf705c5d97d76c2ec1a34657d10d4` immediately before execution. A
starting-hash mismatch stops edits to that path.

## Red scenarios

- C07: fail against baseline because the exact 17-path successor inventory and
  owner shape are absent; accept only the two declared new modules and the
  reviewed facade/family ownership form.
- C08: verify predecessor readers return their exact original module bytes
  after a validated successor projection, using a deterministic synthetic
  post-shape fixture in both original and copied roots. These compatibility
  harness checks are expected to pass before production implementation; the
  structural Red nodes are C03, C05, C07, and C10.
- C09: prove that missing/extra production paths, owner/signature/import
  mutations, altered frozen bytes, and unauthorized carrier changes are
  rejected. Each negative control must assert rejection by the actual reader.
- C10: preserve public export names and identities while allowing only the
  three specified private aliases (`check_access_bounds`,
  `parse_module_info`, `type_of`) plus the existing constructor-port alias.
- Keep C01–C06 and inherited test meanings intact. C03's nine relative-import
  depth normalizations remain pinned to resolved module, imported names,
  aliases, and order.

Exact test node IDs and candidate SHA-256 values must be computed from the
approved starting tree during execution, written into the test evidence and
Active-Red registration where applicable, and reported in the review. Do not
guess or predeclare hashes in this packet.
Production-structure nodes must demonstrate the declared Red on the
pre-implementation baseline; compatibility harness and negative-control nodes
must pass. Previously passing nodes must remain passing. No existing assertion
or exclusion may be weakened to obtain Red.

## Verification after execution

Run and report separately:

1. Focused LISS-0596 Red suite, with only the reviewed new structural nodes
   expected to fail before implementation.
2. Affected LISS-0590–0594 consumers and the full inherited consumer cohort.
3. Copy-root pre/post composition and exact predecessor-byte projection checks.
4. Active-Red lifecycle and spec verification.
5. Root blocking suite; compare all failures/errors against the recorded
   baseline. No failure is waived as expected unless its exact node and
   reason are listed in the manifest.

Record tested HEAD and dirty-worktree state, Python and platform, focused and
all-blocking counts, new/resolved failures, exclusions, and `git diff --check`.
The expected structural Red is not a license to ignore unrelated failures.
The four user-dirty carrier inputs must be distinguishable from this phase's
delta in the review evidence.

## Decision

- [x] AI-delegated approval — execute only the Phase 1 Red scope above under
  the LISS-0596 grant, recorded 2026-12-11 after same-context scope review.
- [x] AI-delegated acceptance — accepted 2026-12-11 after same-context review
  and all declared verification. Result: 73 passed, seven expected structural
  Reds, 807 inherited consumers passed, 3,628 blocking tests passed, and
  spec/lifecycle checks passed. C08 compatibility controls pass; only C03,
  C05, C07, and C10 remain Red.
- [ ] Needs revision
- [ ] Rejected

Evidence: [Phase 1 Review Summary](2026-12-11-liss-0596-inherited-reader-phase1-review-summary.md).

Reply fallback if the approval buttons are not visible: `承認`.
