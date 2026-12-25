"""C06 actual execution, Dirac binding and Operator factory consumers."""

import ast
from functools import lru_cache
import io
from pathlib import Path
import sys
import types

import pytest

from compiler.staqex.ast_nodes import Call, Dirac, LitInt, Span, Var
from compiler.staqex.pipeline import compile_source
from compiler.staqex.runtime.evaluator import Evaluator
from compiler.staqex.runtime.evaluation.binding import bind
from compiler.staqex.runtime.evaluation.execution import execute_legacy_ast_body
from compiler.staqex.runtime.evaluation.operators import resolve_operator_factory_call
from compiler.staqex.runtime.joint import Joint

S = Span(1, 1)


def recording_hook(owner):
    calls = []
    original = Evaluator._is_closed

    def record(self, expr):
        caller = sys._getframe(1)
        calls.append((caller.f_code.co_filename, caller.f_lineno, expr))
        return original(self, expr)

    owner._is_closed = types.MethodType(record, owner)
    return calls


def test_c06_actual_execution_single_tuple_capture_and_dirac():
    compiled = compile_source('''package t
pub fn main() -> Unit {
    Float a = 2.0
    b, c = 3.0, 4.0
    State s = Dirac(a + b + c)
    Measure s
}
''')
    assert compiled.unit is not None, compiled.diagnostics
    owner = Evaluator(seed=0)
    calls = recording_hook(owner)
    # Characterize the actual shell sites, not an optimized alternate route.
    owner._main_interproc_trace_eligible = lambda stmts: False
    owner._main_deferred_eligible = lambda stmts: False
    result = execute_legacy_ast_body(owner, compiled.unit, stdout=io.StringIO())
    assert result.measure.value == 9.0
    assert {name: owner.scalars[name] for name in ('a', 'b', 'c')} == {'a': 2.0, 'b': 3.0, 'c': 4.0}
    assert_r1_execution_witness(compiled.unit, calls)
    for skipped in (("execution.py", 0), ("execution.py", 1), ("binding.py", 0)):
        assert_r1_missing_witness_rejected(compiled.unit, calls, skipped)


@lru_cache(maxsize=3)
def closed_call_site(owner, argument, *, comprehension=False):
    path = Path(owner.__code__.co_filename).resolve()
    module = ast.parse(path.read_bytes())
    function = next(node for node in module.body
                    if isinstance(node, ast.FunctionDef) and node.name == owner.__name__)
    nodes = (node.elt for node in ast.walk(function) if isinstance(node, ast.GeneratorExp)
             ) if comprehension else ast.walk(function)
    sites = [
        node.lineno for node in nodes
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute) and node.func.attr == "_is_closed"
        and len(node.args) == 1 and ast.unparse(node.args[0]) == argument
    ]
    assert len(sites) == 1, (owner.__name__, argument, sites)
    return path, sites[0]


def execution_witness_groups(unit, calls):
    single, pair, state = unit.main.body.stmts[:3]
    sites = {
        ("execution.py", 0): (closed_call_site(execute_legacy_ast_body, "stmt.expr"), (single.expr,)),
        ("execution.py", 1): (
            closed_call_site(execute_legacy_ast_body, "it", comprehension=True), pair.expr.items,
        ),
        ("binding.py", 0): (closed_call_site(bind, "expr.arg"), (state.expr.arg,)),
    }
    return {
        group: [call for call in calls
                if (Path(call[0]).resolve(), call[1]) == site
                and any(call[2] is expression for expression in expressions)]
        for group, (site, expressions) in sites.items()
    }


def assert_r1_execution_witness(unit, calls):
    groups = execution_witness_groups(unit, calls)
    assert len(groups["execution.py", 0]) == 1, "single capture"
    assert [id(call[2]) for call in groups["execution.py", 1]] == [
        id(item) for item in unit.main.body.stmts[1].expr.items
    ], "tuple capture"
    assert len(groups["binding.py", 0]) == 1, "Dirac capture"


def assert_r1_missing_witness_rejected(unit, calls, skipped):
    missing = execution_witness_groups(unit, calls)[skipped]
    remaining = [call for call in calls if not any(call is item for item in missing)]
    diagnostic = {("execution.py", 0): "single capture",
                  ("execution.py", 1): "tuple capture",
                  ("binding.py", 0): "Dirac capture"}[skipped]
    path, line, _ = missing[0]
    wrong_expression = [(path, line, Var("unrelated", S))]
    other_function = next(node for node in ast.parse(Path(path).read_bytes()).body
                          if isinstance(node, ast.FunctionDef) and node.lineno != line
                          and node.name not in {execute_legacy_ast_body.__name__, bind.__name__})
    wrong_site = [(path, other_function.lineno, expression) for _, _, expression in missing]
    for replacement in (wrong_expression, wrong_site):
        with pytest.raises(AssertionError, match=diagnostic):
            assert_r1_execution_witness(unit, remaining + replacement)


@pytest.mark.parametrize('closed', [False, True])
def test_c06_actual_dirac_constant_and_pushforward_paths(closed):
    owner = Evaluator.__new__(Evaluator)
    owner.scalars = {'q': None} if closed else {}
    owner.objects = {}
    calls = recording_hook(owner)
    evaluated = []

    def evaluate(expr, assign):
        evaluated.append((expr, dict(assign)))
        return assign['q'] if assign else 7

    owner._evaluate_nested_value = evaluate
    expr = Var('q', S)
    joint = Joint.unit().bind_const('q', 2)
    result = bind(owner, joint, 'out', Dirac(expr, S))
    assert result.marginal('out') == {(7 if closed else 2): 1.0}
    assert evaluated == [(expr, {} if closed else {'q': 2})]
    assert joint.marginal('q') == {2: 1.0}
    assert any(path.endswith('/evaluation/binding.py') and line == 168 for path, line, _ in calls)


@pytest.mark.parametrize('local_object', [False, True])
def test_c06_actual_factory_scalar_and_local_object_fallback(local_object):
    if local_object:
        source = '''package t
struct Coeff { val value: Float }
fn make(c: Coeff) -> Operator {
    Float x = c.value
    return x * Z[0]
}
pub fn main() -> Unit { Measure |0> }
'''
    else:
        source = '''package t
fn make() -> Operator {
    Float x = 2.0
    return x * Z[0]
}
pub fn main() -> Unit { Measure |0> }
'''
    compiled = compile_source(source)
    assert compiled.unit is not None, compiled.diagnostics
    owner = Evaluator(seed=0)
    # Initialize the real environment using the actual shell.
    execute_legacy_ast_body(owner, compiled.unit, stdout=io.StringIO())
    calls = recording_hook(owner)
    args = []
    if local_object:
        owner.objects['outer'] = owner._make_struct_value('Coeff', {'value': 2.0}, {})
        args = [Var('outer', S)]
    fun = next(d for d in compiled.unit.decls if getattr(d, 'name', None) == 'make')
    result = resolve_operator_factory_call(owner, Call(Var('make', S), args, S), fun)
    assert result is not None
    assert any(path.endswith('/evaluation/operators_factories.py') and line == 140 for path, line, _ in calls)
    assert 'x' not in owner.scalars
    if local_object:
        # Predicate itself rejects the parameter name; the consumer's explicit
        # local-object fallback must remain effective without changing closure.
        attr = next(expr for path, line, expr in calls if path.endswith('/evaluation/operators_factories.py') and line == 140)
        assert Evaluator._is_closed(owner, attr) is False
