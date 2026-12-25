"""Shot identity, terminal readout validation and Z estimation for R1."""

from __future__ import annotations

from dataclasses import replace
from hashlib import sha256
from io import StringIO
from uuid import uuid4

from .host import Job
from .workflow import WorkflowValidationError


def sample_seed(seed, trial_id, index):
    key = f"staqex-r1-shot-v1:{seed}:{trial_id}:{index}".encode()
    return int.from_bytes(sha256(key).digest(), "big")


def bind_unnamed_z_readout(submit):
    """Name the single unnamed Z readout after the experiment's observable."""

    def submit_named(source, *, settings):
        job = submit(source, settings=settings)
        result = job.result()
        # This route has a single declared Z readout. An unnamed terminal
        # computational-basis readout in that route is bound by position.
        measurements = result.measurements
        if (result.metadata.get("measurement_kind") != "ComputationalBasis"
                or len(measurements) != 1 or measurements[0].sink is not None):
            return job
        named = replace(measurements[0], sink=settings["observable"])
        return Job(job.id, replace(result, measurements=(named,)))

    return submit_named


def select_z_sample(job, observable, execution_id):
    result = job.result()

    def reject(reason):
        raise WorkflowValidationError(reason, observable, execution_id)

    if job.id != execution_id or result.metadata.get("execution_id") != execution_id:
        reject("execution_mismatch")
    if result.status in {"queued", "running"}:
        reject("job_not_terminal")
    if result.status != "succeeded":
        reject("job_failed")
    if result.metadata.get("observable", observable) != observable:
        reject("observation_conflict")
    matching = [measurement for measurement in result.measurements if measurement.sink == observable]
    if not matching:
        reject("observation_missing")
    if len(matching) != 1:
        reject("observation_duplicate")
    measurement = matching[0]
    if measurement.vacuum or type(measurement.value) is not int or measurement.value not in (0, 1):
        reject("observation_invalid")
    return measurement.value


def make_point(trial_id, angle, samples, half_width):
    zeros = samples.count(0)
    ones = len(samples) - zeros
    return {"trial_id": trial_id, "angle": angle, "samples": tuple(samples),
            "counts": {0: zeros, 1: ones}, "estimate": (zeros - ones) / len(samples),
            "half_width": half_width}


def measure_point(config, submit, trial_id, angle, observe_shot):
    samples = []
    for index in range(config.shots):
        seed = sample_seed(config.seed, trial_id, index)
        execution_id = f"local-{uuid4().hex}"
        settings = {"seed": seed, "inputs": {config.parameter: angle},
                    "execution_id": execution_id, "observable": config.observable,
                    "stdout": StringIO()}
        job = submit(config.source, settings=settings)
        value = select_z_sample(job, config.observable, execution_id)
        samples.append(value)
        if observe_shot is not None:
            observe_shot({"trial_id": trial_id, "shot_index": index, "angle": angle,
                          "seed": seed, "execution_id": execution_id, "value": value})
    return make_point(trial_id, angle, samples, config.half_width)
