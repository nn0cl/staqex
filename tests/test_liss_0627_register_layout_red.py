"""R01–R07 register element layout (ADR 0236)."""

import io
import re

import pytest

from compiler.staqex.backend.qasm.emitter import QASM3Emitter
from compiler.staqex.backend.qasm.lower import lower_unit_to_circuit
from compiler.staqex.pipeline import compile_source
from compiler.staqex.runtime.evaluator import Evaluator

ONE = "    QubitRegister<1> reg = system()\n"
TWO = "    QubitRegister<1> a = system()\n    QubitRegister<1> b = system()\n"
END = "    State o = |0>\n    Measure o\n"


def each(register, gate, element="q"):
    return f"    ForEach {element} in {register} {{\n        apply({gate}, {element})\n    }}\n"


def program(body, functions=""):
    return (
        "// staqex-lane: circuit\n"
        + functions
        + "pub fn main() -> Unit {\n"
        + body
        + "}\n"
    )


def compiled(source):
    result = compile_source(source)
    assert result.ok, result.diagnostics
    return result


def simulate(source):
    result = compiled(source)
    return Evaluator(seed=0).run_canonical_unit(
        result.unit,
        semantic_ir=result.scientific_semantic_ir,
        stdout=io.StringIO(),
    ).joint


def element_marginals(joint):
    """Marginals of the compiler-internal element wires, without naming them."""
    return [joint.marginal(name) for name in joint.variables() if name.startswith("__")]


def certain(value):
    return {value: pytest.approx(1.0)}


HALVES = {0: pytest.approx(0.5), 1: pytest.approx(0.5)}


def emit(source):
    result = compiled(source)
    return QASM3Emitter(route=False).emit_unit(
        result.unit, semantic_ir=result.scientific_semantic_ir
    )


def gates(qasm):
    """(gate name, qubits) for every gate line."""
    found = []
    for line in qasm.splitlines():
        code = line.split("//", 1)[0].strip()
        match = re.match(r"^([a-z]+)(?:\([^)]*\))?\s+(q\[.*);$", code)
        if match:
            found.append(
                (match.group(1), tuple(int(n) for n in re.findall(r"q\[(\d+)\]", match.group(2))))
            )
    return found


def measured(qasm):
    return int(re.search(r"measure q\[(\d+)\]", qasm).group(1))


@pytest.mark.parametrize("gate,value", [("H", 0), ("X", 0)])
def test_r01_two_blocks_over_one_register_act_on_one_wire(gate, value):
    joint = simulate(program(ONE + each("reg", gate) + each("reg", gate) + END))
    assert element_marginals(joint) == [certain(value)]
    assert joint.norm() == pytest.approx(1.0)


def test_r01b_a_user_function_call_does_not_reset_an_element(monkeypatch):
    identity = "fn id(x: State) -> State {\n    return x\n}\n"
    source = program(
        ONE
        + each("reg", "X")
        + "    State a = |0>\n    State b = id(a)\n"
        + each("reg", "X")
        + "    Measure b\n",
        functions=identity,
    )
    original = Evaluator._run_foreach
    after_block = []

    def record(context, joint, statement):
        result = original(context, joint, statement)
        after_block.append(element_marginals(result))
        return result

    class Observer:
        def after_statement(self, observation):
            pass

    monkeypatch.setattr(Evaluator, "_run_foreach", record)
    result = compiled(source)
    # An observer selects the statement loop, where call cleanup runs.
    Evaluator(seed=0, observer=Observer()).run_canonical_unit(
        result.unit,
        semantic_ir=result.scientific_semantic_ir,
        stdout=io.StringIO(),
    )
    assert after_block == [[certain(1)], [certain(0)]]


def test_r02_the_loop_variable_name_does_not_decide_identity():
    joint = simulate(program(ONE + each("reg", "X") + each("reg", "X", element="r") + END))
    assert element_marginals(joint) == [certain(0)]


def test_r03_registers_do_not_share_wires():
    source = program(TWO + each("a", "X") + each("b", "H") + END)
    marginals = element_marginals(simulate(source))
    assert len(marginals) == 2
    assert certain(1) in marginals and HALVES in marginals

    qasm = emit(source).qasm
    applied = dict(gates(qasm))
    assert applied["x"] != applied["h"]


def test_r04_a_state_does_not_share_a_register_qubit():
    qasm = emit(program(ONE + each("reg", "H") + END)).qasm
    assert [name for name, _ in gates(qasm)] == ["h"]
    assert all(measured(qasm) not in qubits for _, qubits in gates(qasm))


def test_r04_evolution_seeds_do_not_share_register_qubits():
    source = program(
        "    QubitRegister<2> register = system()\n"
        + each("register", "H")
        + "    Operator H2 = -1.0545718e-19 * (Z[0] * Z[1])\n"
        + "    State a = |+>\n    State c = |0>\n"
        + "    State (a, c) = Evolve { (a, c) under H2 for 0.1.fs "
        + "using Suzuki(order = 2, steps = 1) }.run()\n"
        + "    Measure a tracing_out c\n"
    )
    found = gates(emit(source).qasm)
    pairs = [qubits for _, qubits in found if len(qubits) == 2]
    assert pairs, found
    assert all(set(qubits) == {2, 3} for qubits in pairs)


def test_r05_qft_uses_its_register_qubits():
    source = program(
        "    QubitRegister<1> a = system()\n    QubitRegister<2> reg = system()\n"
        + each("reg", "H")
        + "    Operator F = qft(reg)\n"
        + END
    )
    qasm = emit(source).qasm
    assert {qubit for _, qubits in gates(qasm) for qubit in qubits} == {1, 2}
    assert measured(qasm) == 3


def test_r05_cqft_uses_both_register_positions():
    source = program(
        "    QubitRegister<2> reg = system()\n    QubitRegister<1> ctrl = system()\n"
        + each("reg", "H")
        + "    Operator CF = cqft(ctrl, reg)\n"
        + END
    )
    operations = compiled(source).scientific_semantic_ir.qpu_projection.operations
    cqft = [operation for operation in operations if operation.kind == "cqft"]
    assert [(operation.control, operation.target_offset) for operation in cqft] == [(2, 0)]


def test_r06_a_fourier_operator_applied_to_states_is_rejected():
    source = program(
        "    QubitRegister<2> register = system()\n"
        + each("register", "H")
        + "    Operator F = qft(register)\n"
        + "    State x = |+>\n    State y = |0>\n"
        + "    State (x, y) = apply(F, x, y)\n"
        + "    Measure y tracing_out x\n"
    )
    emitted = emit(source)
    assert not emitted.ok
    assert emitted.qasm == ""
    assert any("E_QPU_CANONICAL_PROJECTION_UNAVAILABLE" in note for note in emitted.notes)


HEADER = 'OPENQASM 3.0;\ninclude "stdgates.inc";\n// Staqex QASM3Emitter (Phase 4.1)\n'


def test_r07_a_program_without_foreach_is_unchanged():
    source = program(ONE + "    State s = |0>\n    State s = apply(H, s)\n    Measure s\n")
    assert emit(source).qasm == (
        HEADER
        + "qubit[1] q;\nbit[1] c;\nh q[0];  // canonical H\n"
        + "c[0] = measure q[0];  // terminal measure\n"
    )


def test_r07_a_fourier_apply_without_foreach_is_still_emitted():
    source = program(
        "    QubitRegister<2> register = system()\n"
        + "    Operator F = qft(register)\n"
        + "    State x = |+>\n    State y = |0>\n"
        + "    State (x, y) = apply(F, x, y)\n"
        + "    Measure y tracing_out x\n"
    )
    emitted = emit(source)
    assert emitted.ok, emitted.notes
    assert "qubit[2] q;" in emitted.qasm and measured(emitted.qasm) == 1


def test_compatibility_lowering_keeps_registers_apart():
    source = program(TWO + each("a", "X") + each("b", "H") + END)
    circuit = lower_unit_to_circuit(compiled(source).unit)
    applied = {gate.name: gate.qubits for gate in circuit.gates}
    assert applied["x"] != applied["h"]
