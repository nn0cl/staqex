from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal, Union


@dataclass
class TypeRef:
    name: str
    args: list["TypeRef"] = field(default_factory=list)

    @property
    def is_inclusive_range(self) -> bool:
        return self.name == "Index" and len(self.args) == 2


@dataclass
class IndexDomain:
    """Inclusive Index<a..b> with static endpoint expressions (ADR 0117)."""

    start: "OpExpr"
    end: "OpExpr"
    span: Span


@dataclass
class RevDomain:
    """Descending enumeration wrapper `rev(D)` (ADR 0117 D5)."""

    inner: "TypeRef | IndexDomain | RevDomain"
    span: Span
