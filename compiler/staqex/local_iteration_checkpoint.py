"""Atomic persistence for completed logical local experiment trials."""

from __future__ import annotations

from hashlib import sha256
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

from .workflow import WorkflowValidationError


def _encode(value):
    return json.dumps(value, allow_nan=False, sort_keys=True, separators=(",", ":")).encode()


def _digest(payload):
    return sha256(_encode(payload)).hexdigest()


def read_checkpoint(path, identity):
    try:
        envelope = json.loads(Path(path).read_bytes())
        payload = envelope["payload"]
        if envelope["digest"] != _digest(payload):
            raise ValueError("checkpoint checksum differs")
        saved = payload["identity"]
        trials = payload["trials"]
        if not isinstance(saved, dict) or not isinstance(trials, list):
            raise ValueError("checkpoint shape is invalid")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise WorkflowValidationError("checkpoint_corrupt") from exc
    for field, value in identity.items():
        if field not in saved or saved[field] != value:
            raise WorkflowValidationError(f"checkpoint_mismatch:{field}")
    return trials


def write_checkpoint(path, identity, points):
    trials = [{key: point[key] for key in ("trial_id", "angle", "samples")} for point in points]
    payload = {"identity": identity, "trials": trials}
    data = _encode({"payload": payload, "digest": _digest(payload)})
    destination = Path(path)
    temporary = None
    try:
        with NamedTemporaryFile(dir=destination.parent, delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, destination)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
