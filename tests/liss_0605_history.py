"""Exact source comparison against the immutable LISS-0605 predecessor."""

from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[1]
BASE = "e775a2687e2df5a01e7efbb16b55e1f9b0a459ec"


@lru_cache(maxsize=None)
def original(path):
    return subprocess.check_output(["git", "show", f"{BASE}:{path}"], cwd=ROOT)


def require_exact(actual, expected):
    assert set(actual) == set(expected), (
        sorted(set(expected) - set(actual)), sorted(set(actual) - set(expected))
    )
    for path, digest in expected.items():
        assert sha256(actual[path]).hexdigest() == digest, path


ADDED_SHA = {
    "compiler/staqex/backend/qasm/emitter_fallback.py":
        "29bac58b549eb4848b7ea61d09e01fb81ebc6ec9fc29b89389b5a38e284c13c9",
    "compiler/staqex/backend/qasm/emitter_inputs.py":
        "9c05f7d0f14557794c18e7fbae5646faa5eae4dc3b9d9dd0b039b851260af414",
    "compiler/staqex/backend/qasm/emitter_preflight.py":
        "07ee2b619288a53705c397fa9b2739ad194c1a4e42f64764825ec2cba35ff26d",
    "compiler/staqex/backend/qasm/emitter_program.py":
        "113989658e668fa5e5f4457d06e6ecc032498aeac0d865a7641f0944c1b5cc0a",
    "compiler/staqex/backend/qasm/emitter_rejections.py":
        "92428095df0283fcb09c477bb2b3bf7fd2d826ded61ce2825527777df75ae7af",
    "compiler/staqex/backend/qasm/emitter_rendering.py":
        "cd36f191a34b941044d9547c02fd8c12a30264128b93533ab9ef3a2c6067fabe",
    "compiler/staqex/backend/qasm/emitter_validation.py":
        "fd4d0aa30802bf29fb521dda8955d10126248e20b9aa0ee85f4c3a31b8682c76",
    "compiler/staqex/cli_arguments.py":
        "cf0ee070e130ff85813659d123e504080f451aa9999cc21d75f36eebf39c5a83",
    "compiler/staqex/cli_interactive.py":
        "679a57311aef7f9f2199ea589a0ee45b2b2cbd6b3a0fc5b0625833c2d00f7158",
    "compiler/staqex/cli_io.py":
        "786662245c5a0b57c29bfd40fcb5c4eacbe82d5a0c92caa6e7e5853ebb1aaf11",
    "compiler/staqex/cli_jobs.py":
        "8ea03aa9ac69f29232c8db53e7f7dc02543642d2b68e8374f79e62533dbf72d8",
    "compiler/staqex/cli_local.py":
        "65c3d993b75c543581ac4ef11977fd551ce99c44448c9829bf113b8fc28966b6",
    "compiler/staqex/cli_rewrite.py":
        "043b0f12c0239995ffade554c120ecd24cad60b42aec90d2b77445ea1b6c8d1b",
    "compiler/staqex/lexer_dirac.py":
        "573e93071fde1565d078af2452dfb6a59e0b65dbac8b24d64c5305eaf6407b24",
    "compiler/staqex/lexer_identifiers.py":
        "a5b7ca3330c863b6ab3a27e97aadaaac05f814c8a377f882022e1f661760bdb1",
    "compiler/staqex/lexer_literals.py":
        "fcb7539f5bbe3f770c1d64e4c7269f97abbc4a240ba9920bff33005ee251e8c3",
    "compiler/staqex/lexer_symbols.py":
        "7abb8c2448b0859f253e5328ff94adf39a8c9a11c7ea5282e1f5db57572227d3",
    "compiler/staqex/modules_paths.py":
        "e0b715bff99ae04efd2489bb8f19b2050757df4f57adcef6bbbf7d70d3ab5881",
    "compiler/staqex/modules_references.py":
        "7b496d8b029474d86720c5db1be70d02c2d494e995419ceaab0c2692ebd5b269",
    "compiler/staqex/modules_selection.py":
        "5276488c091d736f7470e1e399c872a340e84cf30521a6a83a1e936d639eb47e",
    "compiler/staqex/modules_visibility.py":
        "092539977a6a0e79dce25d4407256b689a6131305a36ef222d2a588058431d34",
    "compiler/staqex/qpu_ir_fingerprint.py":
        "59ca0714c7a21302893d3e9d456d6c7e9fab777ba2ec684003a38ff5e9228029",
    "compiler/staqex/qpu_ir_fourier.py":
        "d437f2160810bff0f29a421a80efe38db9f4392ffd549df9dae30ec04ec80c1b",
    "compiler/staqex/qpu_ir_instructions.py":
        "eaafc6f323a15b8ea4b6a913e3ebb691a990a855c10ad445769c5522cea2db2b",
    "compiler/staqex/qpu_ir_parameters.py":
        "0fb5b385e673155da0ffcdcb82d41fd4d8751f3eff3f36d9822eacf9d3b8b9de",
    "compiler/staqex/qpu_ir_provenance.py":
        "988ab36ef396eaae7d4816772288ae0aed71446d4f0cecd9d57333fb48541d56",
    "compiler/staqex/qpu_ir_registers.py":
        "9057ed7fbe041f48cc6dc007fdf50f35aa285f6a51184023b6494d4baf7330df",
    "compiler/staqex/runtime/evaluation/observation_deferred.py":
        "687b524d268fff360becc82239df72f7b61783b31c899bc755e28be2ff21ae69",
    "compiler/staqex/runtime/evaluation/observation_eligibility.py":
        "7b85360e2d78ecde40722d45b8e5cdccb95fd8717965b0b1d4ebfe73dbc2a4e8",
    "compiler/staqex/runtime/evaluation/observation_lindblad.py":
        "c99d4cb5357400457b7397c072fc3a509e52fb7b161f50adce2978a49f0df96f",
    "compiler/staqex/runtime/evaluation/observation_mixed.py":
        "0cb69f1065a7ed53c7e42e029ac4c68e45f781057301b2ac2197ba99f56391ff",
    "compiler/staqex/runtime/evaluation/operators_factories.py":
        "02c77fdf8df6b528a87b47c9bda65c3c2d41ff8671e55a1cc68779c1071e23e5",
    "compiler/staqex/runtime/evaluation/operators_methods.py":
        "a4fd0c97b7898aab516e63af39a226231fe9d26c1fcc30581a36afa284c435d7",
    "compiler/staqex/runtime/evaluation/operators_projectors.py":
        "84a02e9e6c8f3bbe192681841dcccbfff77356d8de1f5e944df03a052137eb67",
    "compiler/staqex/runtime/evaluation/operators_values.py":
        "bc87216855695a3f4336d19a47799717575f11d6de86ee6bf329cbdd6c6b8e7b",
    "compiler/staqex/runtime/evaluator_arithmetic.py":
        "0cc50ce30bdc371bd23e02096e52e56875cbf7fa05c041d4389c3d5bda8d8175",
    "compiler/staqex/runtime/evaluator_canonical.py":
        "5d0f0fcc4ceb0ec247b15998b8338fbbbf1a213b5f44a26a8148cc6d0f3383d6",
    "compiler/staqex/runtime/evaluator_classical.py":
        "6702dde6c72a6600b24814998d3acfd1afe77dadd2036ea0ea05576f25fe3a03",
    "compiler/staqex/runtime/evaluator_context.py":
        "ed3cd58f18a36d077e6fa08d9a3898910c781ed77c0546a59d902208f77ff8be",
    "compiler/staqex/runtime/evaluator_environment.py":
        "ec1058ef8bc61254484f9f0c93998ac685a23fe9057b483f6b949b80d4a671ca",
    "compiler/staqex/runtime/evaluator_formatting.py":
        "245742e7e6ef52aca4a8ae03ac6ec26d3033c0964772f85a5567273ece813b82",
    "compiler/staqex/runtime/evaluator_frames.py":
        "3f275b5f24d348c8c8dcd1485115bec1f83c99c1a1049e5349a7626902591afd",
    "compiler/staqex/runtime/evaluator_liveness.py":
        "82673631279dfd44a4db68744b640c254d2ca3b009ef6e500620e2bf7c2037b0",
    "compiler/staqex/runtime/evaluator_plans.py":
        "51bd03dad90e18219aab4ac8b8d425bf37bb42e9f181f4a265827eee50939331",
    "compiler/staqex/runtime/hamiltonian_atoms.py":
        "0aa4ad42b76b25c07145e96813273397940b8bf02b60a076c847600392b88f69",
    "compiler/staqex/runtime/hamiltonian_dimensions.py":
        "fe2f5061614549807763fddd5b3d417cd361d9bc96968c472244e457f81f02e7",
    "compiler/staqex/runtime/hamiltonian_fock.py":
        "082a808f3eebc1d534d8e406eff6289ccef8a73b98d24ca954e29e209ab7b76a",
    "compiler/staqex/runtime/hamiltonian_grid.py":
        "5cff3258e3dadd396699d96fa477974cc0ceb20ef876382b19a42c559b70a4f8",
    "compiler/staqex/runtime/hamiltonian_qubits.py":
        "cc967465a3dfb81916a08f01f7122d20cfe21d1c563d97e172e8a5e22b7d2332",
    "compiler/staqex/target_routing_diagnostics.py":
        "1ffad34fc07e69812788f302b0ebfd51e0a3b5bc9185a3331e30f7ee25057db2",
    "compiler/staqex/target_routing_layout.py":
        "882b5d78e515f51a79b15a06abc7770c960764cfe45ab94fc00ac51d102eaaee",
    "compiler/staqex/target_routing_routing.py":
        "8dec36701b5a39aacf792296817f7532a9a2d0ddfe7661553c8d094af727795e",
    "compiler/staqex/target_routing_scheduling.py":
        "09040cf452a4d394c9e58e24ee774a07cc9367b02bbdcf4b70238740b63210ee",
}


CHANGED_SHA = {
    "compiler/staqex/backend/qasm/emitter.py":
        "e9fefd477dc1d1b0328ce608d4ca96057ea6ca934c1285aaeed711cb25fbba0d",
    "compiler/staqex/cli.py":
        "59931210d451d5dcca2b95717326d23dcaaefd2503736d87bb7655bc9395b79a",
    "compiler/staqex/lexer.py":
        "33f1b093fb359274db1cfdabe715e48778fbfa60c84b3dc89c2607af00c42a53",
    "compiler/staqex/modules.py":
        "3bba4068866952e0cad4d5b8d6a43a97a0e3906a6215362217676066a5327b78",
    "compiler/staqex/qpu_ir.py":
        "3e031a8c72e774ec9ae67c253d7231dc66b0af5a251249dc861f95dfedd17264",
    "compiler/staqex/runtime/evaluation/observation.py":
        "5f9c0f3eb3264d49385a957179ecf6311a3fcaffea042928b12a228a8721d027",
    "compiler/staqex/runtime/evaluation/operators.py":
        "6ba069753afa2572025dbfadaabd7adf6842e9e6470337d9ef17dda35f39d781",
    "compiler/staqex/runtime/evaluator.py":
        "0a5cd28658a714b78555ba32e8e6449e9f81c71f5d30f03e319d9dea223cfc94",
    "compiler/staqex/runtime/hamiltonian.py":
        "791915ca4aa5a534587cebc40594957a0378d341422e40394e0cbe33e824e0da",
    "compiler/staqex/target_routing.py":
        "b12e75aef77124ac38b6560046114cd8e7458e63db3ce36711aebb46f1f933a6",
}

TEST_SHA = {"tests/liss_0583_guard_support.py": "9198927a0ad8cda2b7339b910381a4179ea040c418cf17fb6a9d3e6054049ba9"}


def historical_bytes(root, path):
    from tests import liss_0607_history as iteration

    data = (Path(root) / path).read_bytes()
    data = iteration.prior_source_bytes(root, path, data)
    if path in iteration.TEST_CHANGED and path in CALLER_SHA and data == original(path):
        return data
    data = iteration.prior_test_bytes(path, data)
    expected = CHANGED_SHA.get(path) or TEST_SHA.get(path) or CALLER_SHA.get(path)
    if expected and sha256(data).hexdigest() == expected:
        return original(path)
    return data


def owner_paths(root):
    root = Path(root)
    if not any((root / p).exists() for p in ADDED_SHA):
        for path, digest in CHANGED_SHA.items():
            target = root / path
            if target.is_file():
                assert sha256(target.read_bytes()).hexdigest() != digest, path
        return set()
    for path, digest in (ADDED_SHA | CHANGED_SHA).items():
        target = root / path
        assert target.is_file() and sha256(target.read_bytes()).hexdigest() == digest, path
    from tests import liss_0607_history as iteration

    return set(ADDED_SHA) | iteration.owner_paths(root)


@lru_cache(maxsize=1)
def predecessor_paths():
    return set(subprocess.check_output(
        ["git", "ls-tree", "-r", "--name-only", BASE, "compiler/staqex"], cwd=ROOT
    ).decode().splitlines())


def project_files(root, files):
    from tests import liss_0607_history as iteration

    iteration.project_r1_layer(root, files)
    if owner_paths(root):
        extra = set(files) - predecessor_paths() - set(ADDED_SHA)
        assert not extra, sorted(extra)
        for inventory in (ADDED_SHA, CHANGED_SHA):
            require_exact({p: files[p] for p in inventory}, inventory)
        for path in ADDED_SHA:
            del files[path]
        for path in CHANGED_SHA:
            files[path] = original(path)


def copy_owners(destination):
    for path in owner_paths(ROOT) & ADDED_SHA.keys():
        target = destination / path
        data = (ROOT / path).read_bytes()
        if target.exists():
            assert target.read_bytes() == data, path
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)


CALLER_SHA = {
    "tests/test_liss_0588_closed_consumers_red.py":
        "0ba034f33a8b8ed1c63675e05df728b2ea6ede1fac4a3cf263ba2dd99b3d3368",
    "tests/test_liss_0589_capture_consumers_red.py":
        "fb917e89c2f35073d44b710cda848579a440cb56ab05ac0ec8168a2462685280",
    "tests/test_liss_0589_capture_ownership_red.py":
        "4b71436567cde89f32505e671cfea5b099b36a8aeadf9832745955bb0293f7cd",
}
