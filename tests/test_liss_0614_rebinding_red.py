"""AT-TDD Phase 1 Red: LISS-0614 step 3 -- rebinding a live name.

Spec: docs/specs/staqex-discard-keeps-environment-acceptance.md (Slice A,
"rebinding the name y"). A new value that does not come from a reversible
update of the old one discards the old value first. `x = x + 1` and the like
are replaced in place.

The rebound name is read or traced out afterwards, so the binding is never
skipped as unused.
"""

from __future__ import annotations

import sys
from collections import defaultdict
from pathlib import Path

import pytest

_REPO = Path(__file__).resolve().parents[1]
if str(_REPO) not in sys.path:
    sys.path.insert(0, str(_REPO))

from canonical_execution import run_canonical  # noqa: E402

from compiler.staqex.pipeline import HARD_CODES, compile_source  # noqa: E402
from compiler.staqex.runtime.evaluator import Evaluator  # noqa: E402

_EVEN = {0: 0.5, 1: 0.5}
_BELL = "State c = |+>\n State t = |0>\n State b = cnot(c, t)\n "


def _compile(body: str):
    compiled = compile_source(f"package t\npub fn main() -> Unit {{\n {body}\n }}\n")
    assert compiled.unit is not None, compiled.diagnostics
    return compiled


def _accepted(body: str):
    compiled = _compile(body)
    hard = [d for d in compiled.diagnostics if d.get("code") in HARD_CODES]
    assert not hard, compiled.diagnostics
    return run_canonical(compiled, Evaluator(seed=0))


def _masses(result, name: str) -> dict[object, float]:
    masses: dict[object, float] = defaultdict(float)
    for world in result.joint.worlds:
        masses[world.assign[name]] += world.mass
    return {value: mass for value, mass in masses.items() if mass > 1e-12}


def _partner_after_h(rebind: str) -> str:
    """Rebind one half of a Bell pair, then apply H to the other half."""
    return _BELL + rebind + "\n State x = apply(H, c)\n Measure x tracing_out b"


@pytest.mark.parametrize(
    ("rebind", "total"),
    [
        ("State b = |+>", 1.0),
        ("State b = Dirac(0)", 1.0),
        ("State b = Coin()", 1.0),
        # A Sigma ket-sum is unnormalized by design (LISS-0422).
        ("State b = Sigma (i In {0,1}^1) { |i> }", 2.0),
        ("State b = b * 0", 1.0),
        ("State b = Inspect(|0>)", 1.0),
        ("State b = 0", 1.0),
    ],
    ids=["ket", "dirac", "coin", "ket-sum", "times-zero", "inspect", "literal"],
)
def test_rebinding_a_name_leaves_its_partner_mixed(rebind: str, total: float) -> None:
    result = _accepted(_partner_after_h(rebind))

    assert result.measure.marginal == pytest.approx(
        {value: share * total for value, share in _EVEN.items()}
    )


def test_rebinding_to_zero_ket_leaves_its_partner_mixed() -> None:
    # The static checker rejects this spelling, so only the evaluator runs it.
    compiled = _compile(_partner_after_h("State b = |0>"))

    result = run_canonical(compiled, Evaluator(seed=0))

    assert result.measure.marginal == pytest.approx(_EVEN)


@pytest.mark.parametrize(
    "rebind",
    ["State x = x * 0", "State x = |0>", "State x = Dirac(0)"],
    ids=["times-zero", "ket", "dirac"],
)
def test_rebinding_a_lone_superposition_keeps_the_total_probability(
    rebind: str,
) -> None:
    result = _accepted(
        f"State x = |+>\n {rebind}\n State y = apply(H, x)\n Measure y"
    )

    assert _masses(result, "y") == pytest.approx(_EVEN)


def test_rebinding_an_independent_name_removes_the_old_value() -> None:
    # The static checker rejects this spelling, so only the evaluator runs it.
    compiled = _compile(
        "State p = |->\n State q = |+>\n State q = |0>\n"
        " State x = apply(H, p)\n Measure x tracing_out q"
    )

    result = run_canonical(compiled, Evaluator(seed=0))

    assert _masses(result, "x") == pytest.approx({1: 1.0})


# Guards: true before and after the change.


def test_reversible_update_of_a_lone_name_is_replaced_in_place() -> None:
    result = _accepted("State x = |+>\n State x = x + 1\n Measure x")

    assert _masses(result, "x") == pytest.approx({1: 0.5, 2: 0.5})
    assert all(set(world.assign) == {"x"} for world in result.joint.worlds)


def test_reversible_update_from_the_partner_disentangles_it() -> None:
    # `b - c` is reversible for each value of `c`, so nothing is discarded.
    result = _accepted(_partner_after_h("State b = b - c"))

    assert result.measure.marginal == pytest.approx({0: 1.0})


@pytest.mark.parametrize(
    "rebind",
    ["State b = b + 1", "State b = c + 0", "State b = apply(X, b)"],
    ids=["plus-one", "copy-of-partner", "gate"],
)
def test_partner_stays_mixed_when_correlation_remains(rebind: str) -> None:
    result = _accepted(_partner_after_h(rebind))

    assert result.measure.marginal == pytest.approx(_EVEN)


# A math function called by its bare name computes a value too.

_SIGNED_BELL = _BELL + "State b = b * 2 - 1\n "


def test_bare_math_function_leaves_its_partner_mixed() -> None:
    # `abs` maps the partner's -1 and 1 to the same value.
    result = _accepted(
        _SIGNED_BELL + "State b = abs(b)\n State x = apply(H, c)\n"
        " Measure x tracing_out b"
    )

    assert result.measure.marginal == pytest.approx(_EVEN)


def test_reversible_bare_math_function_is_replaced_in_place() -> None:
    # Guard: true before and after the change.
    result = _accepted("State x = |+>\n State x = abs(x)\n Measure x")

    assert _masses(result, "x") == pytest.approx(_EVEN)
    assert all(set(world.assign) == {"x"} for world in result.joint.worlds)
