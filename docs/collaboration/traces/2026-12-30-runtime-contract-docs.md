# Runtime contract documentation

- Date: 2026-12-30
- Request: document methods as contracts, state-changing methods first.
- Approved by the Adjudicator: Google-style docstrings and MkDocs.
- Scope of this step: the methods of `runtime/joint.py` that build a new joint,
  and `world_workers`. Docstrings and documentation config only.

## Dependency adoption note

`mkdocs` 1.6.1, `mkdocstrings` 1.0.8, `mkdocstrings-python` 2.0.12, documentation
build only, not imported by the compiler. The Adjudicator approved downloading
them from PyPI. Checked 2026-12-30: PyPI lists no advisories for these three
versions (their other dependencies were not audited), and
`mkdocs build --strict` succeeds on Python 3.12.6.

## Findings while writing the contracts

Run against `origin/main` 463a38fe; not changed here.

- Overwriting a name: `bind_const` and `bind_pushforward` keep duplicate rows;
  `bind_multi` and `bind_split` add them and the norm changes (1.0 to 2.0).
- A missing source name gives an empty joint in `map_coord`, `rename_coord`,
  `project_coord` and `phase_copy`, not an error.
- `bind_split` does not check that the weights sum to 1.
- `trace_out` of an entangled coordinate loses phases (LISS-0614).

Whether callers can reach these is not checked.
