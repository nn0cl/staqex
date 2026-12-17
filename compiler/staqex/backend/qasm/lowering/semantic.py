"""Canonical semantic/QPU to circuit lowering boundary."""
from __future__ import annotations
from typing import Any
from . import dispatch as _dispatch
from ....scientific_semantic.model import ScientificSemanticIR

def lower_semantic_to_circuit(
    value: ScientificSemanticIR | Any, *args: Any, **kwargs: Any
):
    return _dispatch._from_dag(value, *args, **kwargs)
