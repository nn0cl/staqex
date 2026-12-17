"""Capability and pre-allocation rejection decisions."""
from __future__ import annotations
from typing import Any
from . import dispatch as _dispatch

def qudit_capability_reject(unit: Any):
    return _dispatch.qudit_capability_reject(unit)

def explicit_evolution_capability_reject(unit: Any, target_profile: Any = None):
    return _dispatch.explicit_evolution_capability_reject(unit, target_profile)

def formal_limit_capability_reject(unit: Any, target_profile: Any = None):
    return _dispatch.formal_limit_capability_reject(unit, target_profile)

def preflight(unit: Any, target_profile: Any = None):
    for check in (qudit_capability_reject, formal_limit_capability_reject, explicit_evolution_capability_reject):
        rejected = check(unit, target_profile) if check is not qudit_capability_reject else check(unit)
        if rejected is not None:
            return rejected
    return None
