"""Emitter: rendering."""

from __future__ import annotations
from .circuit import Circuit, Gate
from .topology import Topology, grid, linear


_QASM_GATE_NAMES = {
    "H": "h",
    "X": "x",
    "Y": "y",
    "Z": "z",
    "S": "s",
    "T": "t",
    "CX": "cx",
    "CZ": "cz",
    "RX": "rx",
    "RY": "ry",
    "RZ": "rz",
}


def _resolve_topo(self, n_logical: int) -> Topology:
    n = self.n_physical or n_logical
    n = max(n, n_logical)
    if isinstance(self.topology_spec, Topology):
        return self.topology_spec
    spec = self.topology_spec.lower()
    if spec.startswith("grid"):
        # grid-2x2 or grid
        if "x" in spec:
            try:
                _, rc = spec.split("-", 1)
                r, c = rc.split("x")
                return grid(int(r), int(c))
            except ValueError:
                pass
        side = max(2, int(n**0.5) + (0 if int(n**0.5) ** 2 >= n else 1))
        return grid(side, side)
    return linear(n)


def render(
    self,
    circ: Circuit,
    *,
    parameters: list[dict[str, str]] | None = None,
) -> str:
    lines = [
        "OPENQASM 3.0;",
        'include "stdgates.inc";',
        "// Staqex QASM3Emitter (Phase 4.1)",
    ]
    for param in parameters or []:
        lines.append(f"input float {param['name']};")
    lines.extend(
        [
            f"qubit[{circ.n_qubits}] q;",
            f"bit[{max(circ.n_bits, 1)}] c;",
        ]
    )
    for g in circ.gates:
        lines.append(self._fmt_gate(g))
    lines.append("")
    return "\n".join(lines)


def _fmt_gate(self, g: Gate) -> str:
    cmt = f"  // {g.comment}" if g.comment else ""
    if g.name == "h":
        return f"h q[{g.qubits[0]}];{cmt}"
    if g.name == "x":
        return f"x q[{g.qubits[0]}];{cmt}"
    if g.name == "y":
        return f"y q[{g.qubits[0]}];{cmt}"
    if g.name == "z":
        return f"z q[{g.qubits[0]}];{cmt}"
    if g.name == "s":
        return f"s q[{g.qubits[0]}];{cmt}"
    if g.name == "t":
        return f"t q[{g.qubits[0]}];{cmt}"
    if g.name in {"rx", "ry", "rz"}:
        if g.angle is None:
            ang: float | str = 0.0
        else:
            ang = g.angle
        return f"{g.name}({ang}) q[{g.qubits[0]}];{cmt}"
    if g.name == "cx":
        return f"cx q[{g.qubits[0]}], q[{g.qubits[1]}];{cmt}"
    if g.name == "cz":
        return f"cz q[{g.qubits[0]}], q[{g.qubits[1]}];{cmt}"
    if g.name == "swap":
        return f"swap q[{g.qubits[0]}], q[{g.qubits[1]}];{cmt}"
    if g.name == "measure":
        b = g.bits[0] if g.bits else 0
        return f"c[{b}] = measure q[{g.qubits[0]}];{cmt}"
    return f"// unknown gate {g.name}"
