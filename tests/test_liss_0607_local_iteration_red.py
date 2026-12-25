"""Phase 1 acceptance for the R1 local experiment.

The Host entry and evidence fields below are candidates for the Red review.
The statistical oracle stays in the test. The normal path uses the real Host.
"""

from __future__ import annotations

import math
from collections import Counter
from dataclasses import replace

import pytest

from compiler.staqex import workflow
from compiler.staqex.host import Job, JobResult, MeasurementEnvelope, submit_source
from compiler.staqex.pipeline import compile_source


SOURCE = """package r1
pub fn main() -> Unit {
    Param<Angle> theta = parameter("theta")
    State q = |0>
    State q = apply(ry(theta), q)
    Measure q
}
"""
ANGLES = (0.0, math.pi / 4, math.pi / 2, 3 * math.pi / 4, math.pi)
SHOTS = 4096
HALF_WIDTH = math.sqrt(2 * math.log(2 * 39 / 0.05) / SHOTS)


def run_experiment(**options):
    entry = getattr(workflow, "run_local_iteration", None)
    assert callable(entry), "R1 Host entry run_local_iteration is missing"
    defaults = {
        "source": SOURCE,
        "parameter": "theta",
        "observable": "z",
        "angles": ANGLES,
        "seed": 17,
        "shots": SHOTS,
        "max_iterations": 8,
        "max_shots": 13 * SHOTS,
        "target": 0.5,
        "tolerance": 0.12,
        "comparison_count": 39,
    }
    return entry(**(defaults | options))


@pytest.mark.parametrize(("angle", "expected"), [(0.0, 0), (math.pi, 1)])
def test_literal_rotation_control(angle, expected):
    source = SOURCE.replace('    Param<Angle> theta = parameter("theta")\n', "")
    result = submit_source(source.replace("ry(theta)", f"ry({angle})"), settings={"seed": 17}).result()
    assert result.status == "succeeded", result.diagnostics
    assert result.measurements[0].value == expected


@pytest.mark.parametrize(("angle", "expected"), [(0.0, 0), (math.pi, 1)])
def test_same_typed_source_binds_two_angles_through_real_host(angle, expected):
    compiled = compile_source(SOURCE)
    assert compiled.ok, compiled.diagnostics
    result = submit_source(SOURCE, settings={"seed": 17, "inputs": {"theta": angle}}).result()
    assert result.status == "succeeded", result.diagnostics
    assert len(result.measurements) == 1
    assert result.measurements[0].value == expected


def check_point(point):
    samples = point["samples"]
    assert len(samples) == SHOTS and all(x in (0, 1) for x in samples)
    counts = Counter(samples)
    assert point["counts"] == {0: counts[0], 1: counts[1]}
    mean = (counts[0] - counts[1]) / SHOTS
    assert point["estimate"] == mean
    assert point["half_width"] == pytest.approx(HALF_WIDTH)
    assert abs(mean - math.cos(point["angle"])) <= HALF_WIDTH
    return mean


@pytest.mark.parametrize("seed", [17, 41, 103])
def test_real_sweep_and_feedback_with_simultaneous_interval(seed):
    observed = []
    report = run_experiment(seed=seed, observe_shot=observed.append)
    assert report["status"] == "converged"
    points = report["sweep"] + report["iterations"]
    assert tuple(point["angle"] for point in report["sweep"]) == ANGLES
    assert 1 <= len(report["iterations"]) <= 8
    assert report["shots_used"] == len(points) * SHOTS <= 53248
    check_observed_shots(points, observed)
    assert len({shot["seed"] for shot in observed}) == len(observed)
    for point in points:
        check_point(point)
    lower, upper = 0.0, math.pi
    for i, point in enumerate(report["iterations"]):
        assert point["angle"] == pytest.approx((lower + upper) / 2)
        mean = point["estimate"]
        if i == len(report["iterations"]) - 1:
            assert abs(mean - 0.5) + HALF_WIDTH <= 0.12
            assert report["final_angle"] == point["angle"]
        elif mean - HALF_WIDTH > 0.5:
            lower = point["angle"]
        else:
            assert mean + HALF_WIDTH < 0.5
            upper = point["angle"]


def shot_identity(shot):
    return shot["trial_id"], shot["shot_index"], shot["angle"], shot["seed"]


def check_observed_shots(points, observed):
    """Compare logical samples. A job may supply any number of shots."""
    expected = {}
    for point in points:
        for index, value in enumerate(point["samples"]):
            key = point["trial_id"], index
            assert key not in expected
            expected[key] = point["angle"], value
    actual = {}
    for shot in observed:
        trial, index, angle, seed = shot_identity(shot)
        assert type(seed) is int and shot["execution_id"]
        key = trial, index
        assert key not in actual
        actual[key] = angle, shot["value"]
    assert actual == expected


@pytest.mark.parametrize(("limit", "budget", "status"), [
    (1, 13 * SHOTS, "iteration_limit"),
    (8, 7 * SHOTS - 1, "shot_limit"),
])
def test_stops_on_last_measured_angle_without_spending_another_shot(limit, budget, status):
    shots, next_angles = [], []
    report = run_experiment(max_iterations=limit, max_shots=budget,
                            observe_shot=shots.append, observe_next_angle=next_angles.append)
    assert report["status"] == status
    assert len(report["iterations"]) == 1
    assert report["shots_used"] == 6 * SHOTS
    assert report["final_angle"] == report["iterations"][0]["angle"] == math.pi / 2
    check_observed_shots(report["sweep"] + report["iterations"], shots)
    assert not next_angles


def test_resume_retries_only_uncommitted_trial_with_identical_shot_identity(tmp_path):
    checkpoint = tmp_path / "r1.json"
    before, after, control = [], [], []

    def interrupt_before_commit(point):
        if len(before) == 4 * SHOTS:
            raise KeyboardInterrupt

    try:
        partial = run_experiment(checkpoint=checkpoint, observe_shot=before.append,
                                 before_trial_commit=interrupt_before_commit)
    except KeyboardInterrupt:
        pass
    else:
        assert partial["status"] == "interrupted"
    assert checkpoint.is_file() and len(before) == 4 * SHOTS
    resumed = run_experiment(checkpoint=checkpoint, resume=True, observe_shot=after.append)
    uninterrupted = run_experiment(observe_shot=control.append)
    assert [shot_identity(x) for x in before] == [shot_identity(x) for x in control[:4 * SHOTS]]
    assert [shot_identity(x) for x in after] == [shot_identity(x) for x in control[3 * SHOTS:]]
    assert [x["value"] for x in after] == [x["value"] for x in control[3 * SHOTS:]]
    for key in ("status", "final_angle", "shots_used"):
        assert resumed[key] == uninterrupted[key]
    for key in ("sweep", "iterations"):
        assert [(x["trial_id"], x["angle"], x["samples"]) for x in resumed[key]] == [
            (x["trial_id"], x["angle"], x["samples"]) for x in uninterrupted[key]
        ]
    check_observed_shots(resumed["sweep"] + resumed["iterations"], before[:3 * SHOTS] + after)


@pytest.mark.parametrize(("fault", "field", "value"), [
    ("corrupt", None, None),
    ("changed", "seed", 41),
    ("changed", "source", SOURCE.replace("    Measure q", "    State q = apply(X, q)\n    Measure q")),
    ("changed", "angles", ANGLES[:-1]),
    ("changed", "observable", "x"),
])
def test_rejects_unusable_checkpoint_before_any_submission(tmp_path, fault, field, value):
    checkpoint = tmp_path / "r1.json"
    assert run_experiment(checkpoint=checkpoint, stop_after_trials=1)["status"] == "interrupted"
    expected = "checkpoint_corrupt" if fault == "corrupt" else f"checkpoint_mismatch:{field}"
    if fault == "corrupt":
        checkpoint.write_text("broken checkpoint", encoding="utf-8")

    def forbidden_submit(*args, **kwargs):
        pytest.fail("invalid checkpoint reached the execution port")

    with pytest.raises(workflow.WorkflowValidationError) as error:
        run_experiment(checkpoint=checkpoint, resume=True, submit=forbidden_submit,
                       **({field: value} if field else {}))
    assert error.value.args == (expected,)


def observation_submit(fault, value, requests):
    """Synthetic samples only for decisions and validation at the Host port."""
    def submit(source, *, settings):
        assert source == SOURCE
        assert settings["inputs"]["theta"] >= 0
        execution = settings["execution_id"]
        requests.append((settings["inputs"]["theta"], execution))
        z = MeasurementEnvelope(value, {value: 1.0}, False, "z", str(value))
        other = replace(z, sink="other", value=1 - value)
        measurements = (other, z) if fault == "reverse" else (z, other)
        result = JobResult("succeeded", measurements, metadata={"execution_id": execution})
        changes = {
            "missing": {"measurements": (other,)},
            "duplicate": {"measurements": (z, z)},
            "contradictory": {"measurements": (z,), "metadata": {
                "execution_id": execution, "observable": "other",
            }},
            "execution": {"metadata": {"execution_id": "different-execution"}},
            "failed": {"status": "failed"},
            "partial": {"status": "running"},
        }
        return Job(execution, replace(result, **changes.get(fault, {})))

    return submit


@pytest.mark.parametrize(("value", "next_angle"), [(0, 3 * math.pi / 4), (1, math.pi / 4)])
def test_same_initial_binding_uses_observation_to_choose_next_angle(value, next_angle):
    for order in ("normal", "reverse"):
        requests, transitions = [], []
        report = run_experiment(angles=(), max_iterations=2,
                                submit=observation_submit(order, value, requests),
                                observe_next_angle=transitions.append)
        assert report["status"] == "iteration_limit"
        assert len(requests) >= 2
        assert [row["angle"] for row in report["iterations"]] == pytest.approx([math.pi / 2, next_angle])
        assert {angle for angle, _ in requests} == {math.pi / 2, next_angle}
        assert transitions == pytest.approx([next_angle])


@pytest.mark.parametrize(("fault", "diagnostic"), [
    ("missing", "observation_missing"),
    ("duplicate", "observation_duplicate"),
    ("contradictory", "observation_conflict"),
    ("execution", "execution_mismatch"),
    ("failed", "job_failed"),
    ("partial", "job_not_terminal"),
])
def test_invalid_observation_blocks_feedback(fault, diagnostic):
    requests, transitions = [], []
    with pytest.raises(workflow.WorkflowValidationError) as error:
        run_experiment(angles=(), submit=observation_submit(fault, 0, requests),
                       observe_next_angle=transitions.append)
    assert len(requests) == 1 and requests[0][0] == math.pi / 2
    assert error.value.args == (diagnostic, "z", requests[0][1])
    assert not transitions
