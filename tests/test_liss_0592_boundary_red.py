"""R04/R06/R07: actual production repair requirement and frozen outside scope."""

import importlib
import json
from pathlib import Path

FIXTURES = Path(__file__).parent / "fixtures/liss_0592"


def test_r04_actual_public_exports_and_class_identity_stay_available():
    from compiler.staqex.parser import ParseError
    from compiler.staqex import pipeline, modules
    assert ParseError is pipeline.ParseError is modules.ParseError
    for name, expected in json.loads((FIXTURES / "baseline.json").read_bytes())["exports"].items():
        module = importlib.import_module(name)
        actual = set(module.__all__ if hasattr(module, "__all__") else (n for n in vars(module) if not n.startswith("_")))
        assert actual == set(expected), name
