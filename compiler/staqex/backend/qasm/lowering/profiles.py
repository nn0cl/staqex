"""Immutable target capability facts."""
from .capabilities import EvolutionTargetProfile as _LegacyEvolutionTargetProfile


class EvolutionTargetProfile(_LegacyEvolutionTargetProfile):
    """Compatibility-owned target profile during bounded extraction."""
