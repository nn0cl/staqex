"""AT-TDD Phase 1 Red: LISS-0614 step 1 -- `project` takes over its source.

Spec: docs/specs/staqex-discard-keeps-environment-acceptance.md
(Prerequisite: project takes over its source).
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

_REPO = Path(__file__).resolve().parents[1]
if str(_REPO) not in sys.path:
    sys.path.insert(0, str(_REPO))

from canonical_execution import run_canonical  # noqa: E402

from compiler.staqex.host import submit_path  # noqa: E402
from compiler.staqex.pipeline import compile_source  # noqa: E402
from compiler.staqex.runtime.evaluator import Evaluator, KernelError  # noqa: E402

_B19 = _REPO / "examples/basics/B19_constrained_selection"


def _run(body: str):
    compiled = compile_source(f"package t\npub fn main() -> Unit {{ {body} }}\n")
    assert compiled.unit is not None, compiled.diagnostics
    return run_canonical(compiled, Evaluator(seed=0))


def _amplitudes(result, name: str) -> dict[object, complex]:
    """Amplitudes of `name`, relative to the value (0, 1), up to global phase."""
    amps = {w.assign[name]: w.amp for w in result.joint.worlds}
    assert len(amps) == len(result.joint.worlds), "rows differ outside `name`"
    return {value: amp / amps[(0, 1)] for value, amp in amps.items()}


# A tuple State with relative phases. The static checker reports
# PREDICATE_PROJECTOR_ERROR for `project` on an evolved State, so these two
# programs run on the evaluator only, as the LISS-0431 tests do.
_PHASED = """
    Operator Zs = Sigma (i In 0..1) { 1.0 * Z[i] }
    Energy scale = 1.0.eV to J
    Operator H = scale * Zs
    Time dur = 0.6.fs
    Operator U = exp(-i * H * dur / hbar)
    State psi = (1.0 / 2.0) * Sigma (x In {0,1}^2) { |x> }
    State rot = Evolve() { U * psi }.run()
"""


def test_projected_state_keeps_relative_phases_after_source_is_discarded() -> None:
    reference = _amplitudes(_run(_PHASED + "Measure rot"), "rot")
    projected = _amplitudes(
        _run(
            _PHASED
            + """
            Set F = { x In {0,1}^2 : Sigma (i In 0..1) { x[i] } >= 1 }
            Operator P_F = Sigma (x In F) { |x><x| }
            State sel = (project rot onto P_F) / ||project rot onto P_F||
            trace_out(rot)
            Measure sel
            """
        ),
        "sel",
    )

    assert set(projected) == {(0, 1), (1, 0), (1, 1)}
    assert abs(reference[(1, 1)] - 1.0) > 0.1, "the program must have a phase"
    for value, amplitude in projected.items():
        assert amplitude == pytest.approx(reference[value], abs=1e-9)


_BY_OPERATOR = """
    State psi = Sigma (x In {0,1}^2) { |x> }
    Set F = { x In {0,1}^2 : x[0] == 1 }
    Operator P_F = Sigma (x In F) { |x><x| }
    State sel = project psi onto P_F
    Measure psi
"""
_BY_LABEL = """
    State psi = |+>
    State sel = project psi onto 0
    Measure psi
"""


@pytest.mark.parametrize("body", [_BY_OPERATOR, _BY_LABEL], ids=["operator", "label"])
def test_projected_source_cannot_be_read_again(body: str) -> None:
    with pytest.raises(KernelError, match="was moved"):
        _run(body)


def test_projected_source_leaves_the_joint() -> None:
    result = _run(
        """
        State psi = |+>
        State sel = project psi onto 0
        Measure sel
        """
    )

    assert "psi" not in result.joint.variables()


# Guards: true before and after the change.


def test_projection_onto_the_same_name_still_reads() -> None:
    result = _run(
        """
        State psi = |+>
        State psi = project psi onto 0
        Measure psi
        """
    )

    assert set(result.measure.marginal) == {0}


def test_official_constrained_selection_is_unchanged_at_seed_0() -> None:
    sys.path.insert(0, str(_B19 / "host"))
    try:
        from run_selection import build_objective_weight_arrays
    finally:
        sys.path.remove(str(_B19 / "host"))
    activity, selectivity = build_objective_weight_arrays()
    pairwise = [[True] * 8 for _ in range(8)]
    pairwise[0][1] = pairwise[1][0] = False
    diversity = [[max(0.0, 1.0 - 0.15 * abs(i - j)) for j in range(8)] for i in range(8)]

    result = submit_path(
        str(_B19 / "constrained_selection.sqx"),
        settings={
            "seed": 0,
            "inputs": {
                "pairwise_compatible": pairwise,
                "diversity": diversity,
                "z_field_values": activity,
                "x_field_values": selectivity,
            },
        },
    ).result()

    envelope = result.measurements[0]
    assert envelope.value == (0, 1, 1, 1, 1, 1, 0, 0)
    assert envelope.marginal[(1, 0, 1, 1, 0, 0, 0, 0)] == pytest.approx(
        0.03136941239386911, abs=1e-9
    )
