"""AT-TDD Phase 1 Red: LISS-0614 step 2 -- discarding keeps the environment.

Spec: docs/specs/staqex-discard-keeps-environment-acceptance.md (Slice A).
Rebinding a live name is step 3 and is not covered here.

The static checker rejects most programs that discard an entangled coordinate
(LINEAR_IMPLICIT_DISCARD). Those routes are exercised through the evaluator;
`_accepted` marks the programs that the checker lets through.
"""

from __future__ import annotations

import io
import sys
from collections import defaultdict
from pathlib import Path

import pytest

_REPO = Path(__file__).resolve().parents[1]
if str(_REPO) not in sys.path:
    sys.path.insert(0, str(_REPO))

from canonical_execution import run_canonical  # noqa: E402

from compiler.staqex.ast_nodes import Call, DynamicQpuStmt, Span, Var  # noqa: E402
from compiler.staqex.cli import main as cli_main  # noqa: E402
from compiler.staqex.pipeline import HARD_CODES, compile_source  # noqa: E402
from compiler.staqex.runtime.evaluator import Evaluator  # noqa: E402
from compiler.staqex.runtime.joint import Joint, World  # noqa: E402

_BELL = """
    State c = |+>
    State t = |0>
    State b = cnot(c, t)
"""
_GHZ = """
    State a = |+>
    State t = |0>
    State b = cnot(a, t)
    State u = |0>
    State d = cnot(a, u)
"""
_HALF = """
pub fn half() -> State {
    State a = |+>
    State t = |0>
    State b = cnot(a, t)
    return b
}
"""
_PASS = "pub fn id(q: State) -> State { return apply(I, q) }"
_EVEN = {(0,): 0.5, (1,): 0.5}


def _source(body: str, functions: str = "") -> str:
    return f"package t\n{functions}\npub fn main() -> Unit {{\n{body}\n}}\n"


def _evaluate(body: str, functions: str = ""):
    compiled = compile_source(_source(body, functions))
    assert compiled.unit is not None, compiled.diagnostics
    return run_canonical(compiled, Evaluator(seed=0))


def _accepted(body: str, functions: str = ""):
    compiled = compile_source(_source(body, functions))
    hard = [d for d in compiled.diagnostics if d.get("code") in HARD_CODES]
    assert compiled.unit is not None and not hard, compiled.diagnostics
    return run_canonical(compiled, Evaluator(seed=0))


def _distribution(joint: Joint, *names: str) -> dict[tuple, float]:
    masses: dict[tuple, float] = defaultdict(float)
    for world in joint.worlds:
        masses[tuple(world.assign[n] for n in names)] += world.mass
    return {key: mass for key, mass in masses.items() if mass > 1e-12}


def _assert_distribution(joint: Joint, expected: dict, *names: str) -> None:
    assert _distribution(joint, *names) == pytest.approx(expected, abs=1e-9)


def _correlated(*names: str) -> Joint:
    """(|0..0> + |1..1>) / sqrt(2) over `names`."""
    amp = complex(0.5**0.5, 0.0)
    return Joint(
        worlds=[World(assign={n: bit for n in names}, amp=amp) for bit in (0, 1)]
    )


# Discard routes: one half of a Bell pair, then H on the other half.


def test_explicit_trace_out_leaves_a_mixed_half() -> None:
    result = _evaluate(
        _BELL + "trace_out(b)\n State x = apply(H, c)\n Measure x"
    )

    _assert_distribution(result.joint, _EVEN, "x")


def test_return_from_a_function_leaves_a_mixed_half() -> None:
    result = _accepted(
        "State c = half()\n State x = apply(H, c)\n Measure x", _HALF
    )

    _assert_distribution(result.joint, _EVEN, "x")


def test_cleanup_after_a_call_leaves_a_mixed_half() -> None:
    # A program with functions runs on the terminal-Measure path, which skips
    # the unused `cnot`. The cleanup after a call runs statement by statement;
    # the `trace_out` statement keeps that path from deferring again.
    compiled = compile_source(
        _source(
            "State q = |0>\n trace_out(q)\n"
            + _BELL
            + "State z = |0>\n State w = id(z)\n State x = apply(H, c)\n"
            + " Measure (x, w)",
            _PASS,
        )
    )
    assert compiled.unit is not None, compiled.diagnostics

    joint = (
        Evaluator(seed=0)
        ._run_legacy_ast_body(compiled.unit, stdout=io.StringIO())
        .joint
    )

    assert "b" not in joint.variables()
    assert any(
        name.startswith("%env:") for world in joint.worlds for name in world.assign
    ), "the cleanup must have discarded the entangled `b`"
    _assert_distribution(joint, _EVEN, "x")


def test_reset_in_the_dynamic_lane_leaves_a_mixed_half() -> None:
    compiled = compile_source(
        _source(
            "dynamic qpu {\n" + _BELL + "reset b\n State x = apply(H, c)\n }\n"
            " State<Int> seen = Coin()\n Measure seen"
        )
    )
    assert compiled.unit is not None, compiled.diagnostics
    block = next(
        s for s in compiled.unit.main.body.stmts if isinstance(s, DynamicQpuStmt)
    )

    joint = Evaluator(seed=0)._run_dynamic_arm_body(Joint.unit(), block.body.stmts)

    _assert_distribution(joint, _EVEN, "x")
    _assert_distribution(joint, {(0,): 1.0}, "b")


def test_the_same_name_can_be_discarded_twice() -> None:
    result = _evaluate(
        _BELL
        + "trace_out(b)\n State v = |0>\n State b = cnot(c, v)\n trace_out(b)\n"
        + " State x = apply(H, c)\n Measure x"
    )

    _assert_distribution(result.joint, _EVEN, "x")


# The remaining correlation.


def test_ghz_after_one_discard_still_agrees_and_is_not_coherent() -> None:
    kept = _evaluate(_GHZ + "trace_out(d)\n Measure a").joint
    turned = _evaluate(
        _GHZ
        + "trace_out(d)\n State x = apply(H, a)\n State y = apply(H, b)\n"
        + " Measure x"
    ).joint

    _assert_distribution(kept, {(0, 0): 0.5, (1, 1): 0.5}, "a", "b")
    _assert_distribution(
        turned, {(x, y): 0.25 for x in (0, 1) for y in (0, 1)}, "x", "y"
    )


def test_ghz_after_two_discards_leaves_a_mixed_coordinate() -> None:
    result = _evaluate(
        _GHZ
        + "trace_out(d)\n trace_out(b)\n State x = apply(H, a)\n Measure x"
    )

    _assert_distribution(result.joint, _EVEN, "x")


def test_discarded_coordinate_is_kept_under_a_hidden_name() -> None:
    reduced = _correlated("c", "b").trace_out("b")

    assert reduced.variables() == ["c"]
    hidden = {name for w in reduced.worlds for name in w.assign if name != "c"}
    assert len(hidden) == 1
    assert hidden.pop().startswith("%env:")
    _assert_distribution(reduced, _EVEN, "c")


# Convergence compares what is visible.


def _converged(previous: Joint, current: Joint) -> bool:
    span = Span(1, 1)
    predicate = Call(
        callee=Var(name="converged", span=span),
        args=[Var(name="c", span=span)],
        span=span,
    )
    return Evaluator(seed=0)._eval_until_predicate(
        current, ["c"], predicate, previous=previous
    )


def test_a_mixed_state_has_not_converged_to_a_pure_one() -> None:
    mixed = _correlated("c", "b").trace_out("b")
    pure = Joint.unit().bind_split("c", {0: 0.5, 1: 0.5})

    assert not _converged(mixed, pure)


# Guards: true before and after the change.


def test_same_visible_state_with_more_environment_has_converged() -> None:
    one = _correlated("c", "b").trace_out("b")
    two = _correlated("c", "b", "d").trace_out("b").trace_out("d")

    assert _converged(one, two)


def test_tracing_out_at_measure_gives_a_mixed_half() -> None:
    result = _accepted(_BELL + "State x = apply(I, c)\n Measure x tracing_out b")

    assert result.measure.marginal == pytest.approx({0: 0.5, 1: 0.5})


def test_independent_coordinate_is_still_removed_with_phases_kept() -> None:
    result = _evaluate(
        "State p = |->\n State q = |+>\n trace_out(q)\n"
        " State x = apply(H, p)\n Measure x"
    )

    assert len(result.joint.worlds) == 1
    assert set(result.joint.worlds[0].assign) <= {"x", "__expr_stmt"}
    _assert_distribution(result.joint, {(1,): 1.0}, "x")


def test_environment_does_not_appear_in_what_the_user_sees(capsys, tmp_path) -> None:
    body = "State c = half()\n Snapshot c to stdout\n Measure c"
    path = tmp_path / "program.sqx"
    path.write_text(_source(body, _HALF), encoding="utf-8")

    result = _accepted(body, _HALF)
    code = cli_main(["inspect", str(path), "--steps", "--seed", "0"])
    shown = capsys.readouterr()

    assert code == 0, shown.err
    assert "# inspect c" in shown.out, "the steps must have been printed"
    assert set(result.joint.variables()) == {"c"}
    assert "%env" not in shown.out + shown.err


def test_support_rows_do_not_list_the_environment() -> None:
    reduced = _correlated("c", "b").trace_out("b")

    rows = reduced.support_rows()

    # The rows stay apart, because they belong to different environment values.
    assert [row["assignment"] for row in rows] == [{"c": 0}, {"c": 1}]
    assert [row["mass"] for row in rows] == pytest.approx([0.5, 0.5])
