"""Verify a complete AST migration before projecting pre-0604 source bytes."""

import ast
from functools import lru_cache
import hashlib
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[1]
BASE = "699ee028189ed1282a018d34733395e52b07bcd3"
LEGACY = "compiler/staqex/ast_nodes_legacy.py"
FACADE = "compiler/staqex/ast_nodes.py"
PREFIX = "compiler/staqex/ast_model/"
# Inclusive ranges in the immutable file, including comments and decorators.
SECTIONS = {
    "atoms": ((8, 146),),
    "expressions": ((149, 317), (468, 494)),
    "operators": ((320, 465),),
    "types": ((497, 521),),
    "statements": ((559, 688),),
    "declarations": ((691, 855),),
    "scientific": ((858, 1052),),
}
ADDED = {PREFIX + name + ".py" for name in (*SECTIONS, "__init__")}


@lru_cache(maxsize=1)
def original():
    data = subprocess.check_output(["git", "show", f"{BASE}:{LEGACY}"], cwd=ROOT)
    assert hashlib.sha256(data).hexdigest() == (
        "41979816eecebec8294e8cd9a79d7f2a4df36b1c74c526aaab0df128cab88806"
    )
    return data


def section_bytes(name):
    lines = original().splitlines(keepends=True)
    return b"\n\n".join(b"".join(lines[start-1:end]) for start, end in SECTIONS[name])


def declarations(data):
    for node in ast.parse(data).body:
        if isinstance(node, ast.ClassDef):
            yield node.name
        elif isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
            yield node.targets[0].id


@lru_cache(maxsize=1)
def expected_sources():
    lines = original().splitlines(keepends=True)
    imports = b"".join(lines[2:7])
    result = {}
    index = [imports.decode()]
    for name in SECTIONS:
        body = section_bytes(name)
        result[PREFIX + name + ".py"] = imports + b"\n" + body
        index.append(f"from .{name} import (\n")
        index.extend(f"    {symbol} as {symbol},\n" for symbol in declarations(body))
        index.append(")\n")
    # The recursive expression sum and compilation unit use multiple families.
    index.extend(["\n\n", b"".join(lines[523:556]).decode(), "\n\n",
                  b"".join(lines[1054:]).decode()])
    # Resolve annotations only after the recursive sums have been bound.
    index.append("\n\n# Cross-family names for runtime annotation resolution.\n")
    for family, symbols in {
        "atoms": "Expr IndexDomain OpExpr OpVar RevDomain TypeRef",
        "expressions": "Expr Span",
        "operators": "IndexDomain RevDomain Span TypeRef",
        "types": "OpExpr Span",
        "statements": "Expr Span TypeRef Visibility",
        "declarations": "Block Expr Span StateBind TypeRef Visibility",
        "scientific": "Param Span TypeRef",
    }.items():
        index.extend(f"{family}.{symbol} = {symbol}\n" for symbol in symbols.split())
    result[PREFIX + "__init__.py"] = "".join(index).encode()
    return result


def model_paths(root):
    package = Path(root) / PREFIX
    if not package.is_dir():
        return set()
    paths = {p.relative_to(root).as_posix() for p in package.rglob("*.py")}
    assert paths == ADDED, "unexpected or missing AST model files"
    for path, expected in expected_sources().items():
        assert (root / path).read_bytes() == expected, f"AST model drift: {path}"
    return paths


@lru_cache(maxsize=1)
def facade():
    names = "".join(f"    {name} as {name},\n" for name in declarations(original()))
    return (
        '"""Public compatibility facade for Staqex AST nodes."""\n\n'
        + "".join(original().decode().splitlines(keepends=True)[2:7])
        + "from .ast_model import (\n" + names + ")\n"
    ).encode()


def shim():
    return (
        b'"""Historical pickle and import path for AST nodes."""\n\n'
        b'from .ast_nodes import *  # noqa: F401,F403\n'
    )


@lru_cache(maxsize=1)
def original_facade():
    data = subprocess.check_output(["git", "show", f"{BASE}:{FACADE}"], cwd=ROOT)
    assert hashlib.sha256(data).hexdigest() == (
        "6c89851e9176bed372cc24de8344e92376ab007388e2114b8825f81dd6dd4d79"
    )
    return data


def historical_ast(root, path=LEGACY):
    from tests.liss_0606_history import historical_input

    raw = historical_input(root, LEGACY)
    if raw == original():
        assert not (root / PREFIX).exists(), "mixed AST owners"
        assert (root / FACADE).read_bytes() == original_facade()
    else:
        assert raw == shim(), "unreviewed AST compatibility shim"
        assert (root / FACADE).read_bytes() == facade(), "unreviewed AST exports"
        assert model_paths(root) == ADDED, "missing AST model"
    return {LEGACY: original(), FACADE: original_facade()}[path]


def project_files(root, files):
    if LEGACY not in files:
        from tests.liss_0606_history import authorized_absences

        if LEGACY not in authorized_absences(root):
            return
    files[LEGACY] = historical_ast(root)
    files[FACADE] = original_facade()
    for path in ADDED:
        files.pop(path, None)


def copy_model_for_typechecker(destination):
    """The inherited readonly manifests copy both AST entrypoints separately."""
    from tests.liss_0604_history import copy_owners
    copy_owners(destination)
    from tests import liss_0605_history as batch
    batch.copy_owners(destination)
    if (destination / PREFIX).exists():
        assert model_paths(destination) == ADDED
        return
    historical_ast(ROOT)
    for path in model_paths(ROOT):
        target = destination / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((ROOT / path).read_bytes())
