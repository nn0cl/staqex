"""Cli: jobs."""

from __future__ import annotations
import argparse
import json
import sys
from .adapters.aws_braket import (
    AwsBraketAdapter,
    BraketCredentialError,
    BraketDependencyError,
)
from .live_submit import submit_live_qpu
from .live_qpu_config import LiveQpuConfigError, load_aws_braket_config
from .qpu_submit import ProviderJobId
from .cli_io import _load_source, _print_diags


def cmd_submit_live_qpu(args: argparse.Namespace) -> int:
    """LISS-0396 (ADR 0203 named CLI follow-up): wires the already-shipped
    `submit_live_qpu` entrypoint to a real `AwsBraketAdapter`. This agent
    never invokes this command against a real device (ADR 0202 Decision
    5) -- it is the human Adjudicator's own terminal, own AWS credentials,
    own explicit invocation.
    """
    from .cli import _build_live_qpu_adapter

    if args.provider != "aws-braket":
        print(
            f"submit-live-qpu: unsupported --provider {args.provider!r} "
            "(only aws-braket is available)",
            file=sys.stderr,
        )
        return 1
    try:
        config = load_aws_braket_config(getattr(args, "config", None))
    except LiveQpuConfigError as exc:
        print(f"submit-live-qpu: {exc}", file=sys.stderr)
        return 1
    device_arn = getattr(args, "device_arn", None) or config.device_arn
    shots = getattr(args, "shots", None) if getattr(args, "shots", None) is not None else config.shots
    cost_ceiling = (
        getattr(args, "cost_ceiling_usd", None)
        if getattr(args, "cost_ceiling_usd", None) is not None
        else config.cost_ceiling_usd
    )
    if not device_arn:
        print("submit-live-qpu: device_arn is required in config or CLI", file=sys.stderr)
        return 1
    if shots is not None and shots <= 0:
        print("submit-live-qpu: shots must be positive", file=sys.stderr)
        return 1
    if cost_ceiling is None or cost_ceiling <= 0:
        print("submit-live-qpu: positive cost_ceiling_usd is required in config or CLI", file=sys.stderr)
        return 1
    source = _load_source(args)
    execution_settings: dict[str, object] = {}
    if shots is not None:
        execution_settings["shots"] = shots
    print(
        f"submit-live-qpu: AWS Braket device={device_arn} shots={shots or 100} "
        f"cost_ceiling_usd={cost_ceiling} -- this may incur real cost",
        file=sys.stderr,
    )
    try:
        answer = input("submit-live-qpu: approve this submission? [y/N] ").strip().lower()
    except EOFError:
        answer = ""
    if answer not in {"y", "yes"}:
        print("submit-live-qpu: submission cancelled; no provider call made", file=sys.stderr)
        return 1
    try:
        adapter = _build_live_qpu_adapter(device_arn)
        job_id, diagnostics = submit_live_qpu(
            source, adapter=adapter, execution_settings=execution_settings
        )
    except (BraketDependencyError, BraketCredentialError) as exc:
        print(f"submit-live-qpu: {exc}", file=sys.stderr)
        return 1
    if job_id is None:
        _print_diags(list(diagnostics))
        return 1
    print(f"provider={job_id.provider} id={job_id.opaque_id}")
    return 0


def _cmd_qpu_job(args: argparse.Namespace, *, action: str) -> int:
    """LISS-0397 (ADR 0203/0202 follow-up): shared dispatcher for the four
    `qpu-job-*` commands, wiring the already-shipped `QpuJobPort.status`/
    `wait`/`result`/`cancel` (all implemented, unchanged, by
    `AwsBraketAdapter`). `--device-arn` is still required to construct the
    adapter even though none of these four operations read it (disclosed
    LISS-0397 Plan wrinkle, not fixed here).
    """
    from .cli import _build_live_qpu_adapter

    if args.provider != "aws-braket":
        print(
            f"qpu-job-{action}: unsupported --provider {args.provider!r} "
            "(only aws-braket is available)",
            file=sys.stderr,
        )
        return 1
    job_id = ProviderJobId(provider=args.provider, opaque_id=args.id)
    try:
        adapter = _build_live_qpu_adapter(args.device_arn)
        outcome = getattr(adapter, action)(job_id)
    except (BraketDependencyError, BraketCredentialError) as exc:
        print(f"qpu-job-{action}: {exc}", file=sys.stderr)
        return 1
    if action == "result":
        try:
            print(json.dumps(outcome, indent=2))
        except TypeError:
            print(outcome)
    else:
        print(outcome.value)
    return 0
