"""Bounded, reproducible local experiment over a binary terminal Z readout."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from hashlib import sha256
from math import isfinite, log, pi, sqrt
from pathlib import Path

from .host import prepare_local_submit
from .local_iteration_checkpoint import read_checkpoint, write_checkpoint
from .local_iteration_sampling import bind_unnamed_z_readout, make_point, measure_point
from .workflow import WorkflowValidationError


@dataclass(frozen=True, slots=True)
class LocalExperiment:
    source: str
    parameter: str
    observable: str
    angles: tuple[float, ...]
    seed: int
    shots: int
    max_iterations: int
    max_shots: int
    target: float
    tolerance: float
    comparison_count: int

    @property
    def half_width(self):
        return sqrt(2 * log(2 * self.comparison_count / 0.05) / self.shots)

    def identity(self):
        identity = asdict(self)
        identity["source"] = sha256(self.source.encode()).hexdigest()
        identity["angles"] = list(self.angles)
        identity["protocol_version"] = 1
        return identity

    def validate(self):
        if not all(isinstance(x, str) and x.strip() for x in (
            self.source, self.parameter, self.observable,
        )):
            raise WorkflowValidationError("invalid experiment identity")
        if type(self.seed) is not int:
            raise WorkflowValidationError("seed must be an integer")
        for name in ("shots", "max_iterations", "max_shots", "comparison_count"):
            value = getattr(self, name)
            if type(value) is not int or value <= 0:
                raise WorkflowValidationError(f"{name} must be a positive integer")
        if self.comparison_count < len(self.angles) + self.max_iterations:
            raise WorkflowValidationError("comparison_count is smaller than the trial limit")
        if any(not _finite_real(angle) or not 0 <= angle <= pi for angle in self.angles):
            raise WorkflowValidationError("sweep angles must be in [0, pi] radians")
        if not _finite_real(self.target) or not -1 <= self.target <= 1:
            raise WorkflowValidationError("target must be in [-1, 1]")
        if not _finite_real(self.tolerance) or not 0 < self.tolerance <= 2:
            raise WorkflowValidationError("tolerance must be in (0, 2]")


def _finite_real(value):
    return type(value) in (int, float) and isfinite(value)


class LocalRun:
    def __init__(self, config):
        self.config = config
        self.points = []
        self.lower = 0.0
        self.upper = pi

    @property
    def iterations(self):
        return self.points[len(self.config.angles):]

    @property
    def shots_used(self):
        return len(self.points) * self.config.shots

    def next_trial(self):
        config = self.config
        iterations = self.iterations
        if iterations:
            last = iterations[-1]
            distance = abs(last["estimate"] - config.target)
            if distance + last["half_width"] <= config.tolerance:
                return "converged", None
            if distance <= last["half_width"]:
                return "inconclusive", None
        if len(iterations) >= config.max_iterations:
            return "iteration_limit", None
        if self.shots_used + config.shots > config.max_shots:
            return "shot_limit", None
        index = len(self.points)
        angle = config.angles[index] if index < len(config.angles) else (self.lower + self.upper) / 2
        return "running", (f"trial-{index}", angle)

    def commit(self, point):
        self.points.append(point)
        if len(self.points) > len(self.config.angles):
            if point["estimate"] > self.config.target:
                self.lower = point["angle"]
            else:
                self.upper = point["angle"]

    def restore(self, trials):
        for row in trials:
            _, planned = self.next_trial()
            if not isinstance(row, dict) or planned is None:
                raise WorkflowValidationError("checkpoint_corrupt")
            trial_id, angle = planned
            samples = row.get("samples")
            if (
                (row.get("trial_id"), row.get("angle")) != planned
                or not isinstance(samples, list)
                or len(samples) != self.config.shots
                or any(type(value) is not int or value not in (0, 1) for value in samples)
            ):
                raise WorkflowValidationError("checkpoint_corrupt")
            self.commit(make_point(trial_id, angle, samples, self.config.half_width))

    def report(self, status):
        return {"status": status, "shots_used": self.shots_used,
                "final_angle": self.points[-1]["angle"] if self.points else None,
                "sweep": self.points[:len(self.config.angles)], "iterations": self.iterations}


def run_local_iteration(
    *, source, parameter, observable, angles, seed, shots, max_iterations,
    max_shots, target, tolerance, comparison_count, submit=None, checkpoint=None,
    resume=False, stop_after_trials=None, observe_shot=None,
    observe_next_angle=None, before_trial_commit=None,
):
    """Run an experiment. A resume replays only trials lacking a durable result."""
    config = LocalExperiment(source, parameter, observable, tuple(angles), seed, shots,
                             max_iterations, max_shots, target, tolerance, comparison_count)
    config.validate()
    if stop_after_trials is not None and (type(stop_after_trials) is not int or stop_after_trials <= 0):
        raise WorkflowValidationError("stop_after_trials must be a positive integer")
    if resume and checkpoint is None:
        raise WorkflowValidationError("checkpoint_required")
    if checkpoint is not None and not resume and Path(checkpoint).exists():
        raise WorkflowValidationError("checkpoint_exists")
    identity = config.identity()
    run = LocalRun(config)
    if resume:
        run.restore(read_checkpoint(checkpoint, identity))
    if submit is None:
        submit = bind_unnamed_z_readout(prepare_local_submit(source))
    start = len(run.points)
    while True:
        status, planned = run.next_trial()
        if planned is None:
            return run.report(status)
        if stop_after_trials is not None and len(run.points) - start >= stop_after_trials:
            return run.report("interrupted")
        trial_id, angle = planned
        if observe_next_angle is not None and run.iterations:
            observe_next_angle(angle)
        point = measure_point(config, submit, trial_id, angle, observe_shot)
        if before_trial_commit is not None:
            before_trial_commit(point)
        if checkpoint is not None:
            write_checkpoint(checkpoint, identity, [*run.points, point])
        run.commit(point)
