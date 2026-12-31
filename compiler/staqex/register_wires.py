"""Names of the compiler-internal wires that hold register elements (ADR 0236)."""

_PREFIX = "__register_"


def element_wire_name(register: str, index: int) -> str:
    """One wire per (register, index), whatever the loop variable is called."""
    return f"{_PREFIX}{register}_{index}"


def is_element_wire(name: str) -> bool:
    return name.startswith(_PREFIX)
