# LISS-0618: Binding a name that does not exist raises a raw KeyError

- Status: fact checked; awaiting the Adjudicator's decision
- Phase: none (no fix approved)
- Type: bug (suspected)
- Priority: to be decided
- Initial planning size: S
- Current planning size: S
- Owner or agent: Claude
- GitHub issue: none
- Parent issue: none
- Depends on: none
- Blocks: none
- Related branch: codex/liss-0614-discard-environment (records only)

## Observations

Observed 2026-12-30 on `origin/main` 7e0c3017 and on the LISS-0614 branch
16e92aea (Python 3.12.6, seed 0). The cause is unverified.

```staqex
package t
pub fn main() -> Unit {
    State u = nope
    Measure u
}
```

Both trees raise `KeyError: 'nope'`. The static checker reports no hard
diagnostic. `State u = vacuum` (retired spelling) also raises `KeyError`, with a
`RETIRED_KEYWORD` diagnostic. LISS-0616 item 2 concerns other operations.

## Acceptance notes

Not defined.

## Adjudicator decision points

Whether, when, and in which issue to fix this.

## Fact check

2026-12-30, separate context (subagent) on the branch at 240468a2 and on
`origin/main` 7e0c3017. It received the records, specifications and code. It ran
no test suite and prototyped no fix. "Accepted" means the static checker reports
no hard diagnostic. Paths are relative to `compiler/staqex/`.

**Confirmed, reachable from an accepted program.** Same on both trees.
Cause: `runtime/evaluation/binding.py:179-182` reads the row without a check;
there is no static unbound-name diagnostic. `Float u = nope` also raises
`KeyError`. By form: `nope + 1` "unbound variable"; `apply(H, nope)` misleading
"apply expects qubit bits"; `phase(nope, 1.0)` "unbound coordinate";
`Math.sin(nope)` silent empty state (fixed by PR 651, which leaves the plain
binding); `Measure nope` silent vacuum.

Proposed (not approved): A, recommended, M: static unbound-name diagnostic.
B, S: raise `KernelError` in the binding and in `_expr_marginal`. B then A is
reasonable.

## After main 1230a557 (d6580e81, 2026-12-30)

Not a duplicate of LISS-0616. PR #651 fixed only its observation 2: here
`Math.sin(nope)` now raises `unbound coordinate`. `State u = nope` still raises
`KeyError`, and `apply(H, nope)` still reports "apply expects qubit bits".
