# LISS-0590 inherited operator hash investigation — closed

## Review Target

- Artifact: this bounded scope request, prompted by the LISS-0596 C08
  inherited-reader verification.
- Current phase: LISS-0596 Phase 1 Red review.
- Requested approval: none; the requested investigation is complete.
- Approval type: scope investigation only; no LISS-0590 scope amendment is
  needed.
- Proposed paths: none. No LISS-0590 file changed.
- Refactor autonomy grant: LISS-0596 on
  `codex/liss-0596-residual-bodies`; this request seeks an explicit scope
  amendment because the current verification exposed an inherited consumer
  failure outside its approved correction paths.

## Investigation Result

No LISS-0590 file changed. The LISS-0596 copied-root checks invoke the actual
The byte-pinned `original-operator.txt` fixture and recorded AST hash agree
under CPython 3.12.6, the runtime pinned in GitHub Actions. The same
`ast.dump(..., include_attributes=False)` calculation produces different
hashes under CPython 3.14.8 and 3.15.2. The apparent LISS-0590 mismatch was a
runtime-version artifact, not a stale LISS-0590 baseline.

## Why It Matters

The LISS-0596 checks must use the repository's CI Python 3.12 runtime when
comparing version-sensitive AST dump hashes. No LISS-0590 oracle update is
required.

## Adjudicator Checklist

- [x] The phase, current failure, and proposed two-path design scope are clear.
- [x] Python 3.12.6 reproduces the recorded AST hash.
- [x] LISS-0590 test/support/fixture paths remain unchanged.
- [x] No scope or implementation amendment is required.

## Decision

- [x] Scope to investigate/design approved by the Adjudicator on 2026-12-11.
- [x] Closed without a LISS-0590 amendment after CPython-version
  investigation showed the pinned value is correct under 3.12.6.
