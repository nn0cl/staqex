"""Exact reviewed LISS-0604 sources for inherited historical comparisons."""

from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import subprocess

from tests.liss_0604_ast_support import BASE, ROOT


ADDED_SHA = {
    "compiler/staqex/backend/qasm/lowering/allocation.py":
        "55e2a87c89990aec647487f6e88961a3f04fa6a9f30728ee3fbfe6096febc4d6",
    "compiler/staqex/backend/qasm/lowering/ast_circuit.py":
        "0301cd34b2e7414c8096aa084f4964f0e42d0439a49bd69072e4c43f2e7138c6",
    "compiler/staqex/backend/qasm/lowering/capabilities.py":
        "b29e985621fe61671cbc6bf531566d200b70bf4f535d14470addb4fee82ddb20",
    "compiler/staqex/backend/qasm/lowering/dag_circuit.py":
        "678a88ef0979a564344aeb809d512f47a59573e1558753e06f98f7287b490be9",
    "compiler/staqex/backend/qasm/lowering/dispatch.py":
        "0a5a42c3add59826ec36ffe3812fd732c553f355e3ae9e8cf617cca7ce64693d",
    "compiler/staqex/backend/qasm/lowering/evolution_circuit.py":
        "7b7e1d1ee2168ab1fe58cf1a68759549d2eeb30a3bb9fdec5ccc8aafbf78cc61",
    "compiler/staqex/backend/qasm/lowering/formal_limits.py":
        "7a60b4f9148853754ac8567b417e4b92c649cf3f6d33db5f7fcfa772673edde8",
    "compiler/staqex/backend/qasm/lowering/gate_patterns.py":
        "f2ea8330d9750ae21ffd406e842157750ab81b36913bffd0e627d19ce2fe73d2",
    "compiler/staqex/backend/qasm/lowering/register_expansion.py":
        "f4e269af07084c545b646c5e3e14810bcd7db3e0191c69cfffb403e89b253729",
    "compiler/staqex/backend/qasm/lowering/static_environment.py":
        "e54100ec2f125b91cc449b59e6bc185404dcb9bc463c995a2f2ce732437b31c2",
    "compiler/staqex/backend/qasm/lowering/target_checks.py":
        "4e078ff741afca0eb5d91edf28943f42a8843c6cc65f1cd4272a4f707fd5fd3f",
    "compiler/staqex/binder_lowering/__init__.py":
        "6247d266f55db6077f1c3467cf773dff46c00af4f3175ada308ed971514e8292",
    "compiler/staqex/binder_lowering/arrays.py":
        "587fb1f6ef63497836cc6c35b899cf67b895dce7dd308207c4f82bfa56d3ed19",
    "compiler/staqex/binder_lowering/bounds.py":
        "b036cf3de66d1c1ccfd93b664dd1dfef2b724832404a937057fbaa5df839da9b",
    "compiler/staqex/binder_lowering/coefficients.py":
        "3471eb3ba1ff26af0256f2c481b1cc006fcee819e611eba00399bc38cb093abb",
    "compiler/staqex/binder_lowering/executable.py":
        "e89b909740c4516cca68cef86ce23c6c126aeb0c5bf202efbe517a5a02bdeffa",
    "compiler/staqex/binder_lowering/expansion.py":
        "cdace78ed8a5ab4a26e39427c3c0ef74ff749bb79705c33fe10649fd27938e6b",
    "compiler/staqex/binder_lowering/indices.py":
        "ec995718323fc030a47bb0a969d281fead696d41f3a3e33b949a484aa910b2db",
    "compiler/staqex/binder_lowering/metadata.py":
        "b7bfe6af9b1be2e85cdca095652cea88db3ecdb22c14da4d2a1174b40a24204a",
    "compiler/staqex/binder_lowering/operators.py":
        "d6d61be5838ddd4f3dbbf3f3551af654963c3067b216e4438017f3ddeb39a390",
    "compiler/staqex/compilation/__init__.py":
        "f0f5a9e2e612f28eb4e8aef381255f37839ee2543de13b50dcf5dd577ad649ee",
    "compiler/staqex/compilation/analysis.py":
        "7c0e44149dec236804715a271a5d63928b111992d7bf77cc0753e99a7fe56800",
    "compiler/staqex/compilation/diagnostics.py":
        "bf6b4766c076658bdcc3a2ca9c4e84634f06cb31a309560ca9e0ce6ddf5aee12",
    "compiler/staqex/compilation/entrypoints.py":
        "718e8d348cd2a0d0f86e2f1d9202e0aeed1e666ea7900782e7dc1a8e66f3c542",
    "compiler/staqex/compilation/measurement.py":
        "874e59eece5a361611b8af404b610987633046abce54f0e592107b464a79b7ba",
    "compiler/staqex/compilation/provenance.py":
        "2de902a5dae5ba4a154d00a922bbf5c753694624162334c224d49e676adfeb28",
    "compiler/staqex/compilation/result.py":
        "aedf57a0499c7181a6edf402f7769dffab23ed7b335467cfb7c085bd7816e8e9",
    "compiler/staqex/compilation/timing.py":
        "3a35b2136703841b75c903f17cd8e4aa92d3cb0feafbffb66c052f23c3b57e46",
    "compiler/staqex/compilation/transforms.py":
        "54b09c351dd16268b9a3402ee1c8aae60b51575a26245aea43f4b54af20c7e6e",
    "compiler/staqex/hir_analysis/__init__.py":
        "b91e502178b0bb57ec3006c95c6c7cc0216d6b07361cc6d5e72cc0bad31c557e",
    "compiler/staqex/hir_analysis/binding.py":
        "2eb42e8e9071cd20a52c994fd85595d3fdbf03b42fb8cd898283fa81419f8bf3",
    "compiler/staqex/hir_analysis/block_analysis.py":
        "4b3261c7f43c198ea105e93552d3dcaf7b59f68cb6a451ed072cd8e91957453b",
    "compiler/staqex/hir_analysis/construction.py":
        "9a87eda715f271fe6cfe1c842609a258a16e096edd4efe436f4b237ce6972b1d",
    "compiler/staqex/hir_analysis/consumption.py":
        "bd00ecc45423781b8687920ca9df13e10b73ed7b75bf5143ca71a9ee67ae1706",
    "compiler/staqex/hir_analysis/control_flow.py":
        "67ea07a8942d1a876f7fbff6c1cb1547f0d1274a07d0d24f9487a4b7f469382a",
    "compiler/staqex/hir_analysis/expression_uses.py":
        "4f22fabdcf8ec81c2b4c380f41731695cc6ec269aca034f39edca6edaffcb712",
    "compiler/staqex/hir_analysis/linear_state.py":
        "e4f3ddacfa35218b443398e7eef348f1de207bfc4a88dcbf86d5e9316dab12d6",
    "compiler/staqex/hir_analysis/model.py":
        "6781cb70e853df74190c8bd0bbf25319dd6ef6f92b4c433af6ab715a6eeb40d2",
    "compiler/staqex/hir_analysis/verification.py":
        "75e3a8b21b08acc2f63f8f12c4e5724e4da58abbe2d81529b776c1148c0fac86",
    "compiler/staqex/quantum_semantics/__init__.py":
        "486777b795cadf98519bf702d1004a6e2602efcb88af2136f6abcab342c57acb",
    "compiler/staqex/quantum_semantics/dynamic_validation.py":
        "fcf1da4897d887a6934b40ad7983b1b006ac5f8b7c38e5df373ab5e1cbd10986",
    "compiler/staqex/quantum_semantics/evidence.py":
        "61819df19f7a9e20a2d823abca954b6789936e297bf283beb8e2f8b5501c11ee",
    "compiler/staqex/quantum_semantics/lowering.py":
        "d9d75e82390942cd2ac01981bfe2b4ed2a1518b14eb29c1ce27e87445879415a",
    "compiler/staqex/quantum_semantics/module.py":
        "3069932c29beb6af0365f257ad57e874f49a1b1a6254568bf94110ca1d89c7b4",
    "compiler/staqex/quantum_semantics/region_validation.py":
        "1d09ba968ea20fa4c0db4c10344e03d186f231a14f9d6d6a13a388055ff73494",
    "compiler/staqex/quantum_semantics/regions.py":
        "12cbc0286492f2cb15d154a96f58401f431e4f375455e787777400d10cbf2515",
    "compiler/staqex/quantum_semantics/validation.py":
        "71bc8f91495b4b923471114df2fec2be1fffb2bb3a957efa3bd04eb8614d2f6e",
    "compiler/staqex/quantum_semantics/values.py":
        "536f7a3843a3c561eab1144dfb8a98398eb7139b2523b97864045753590cd3d1",
    "compiler/staqex/quantum_semantics/verification.py":
        "9f321c3f57e09f11267523b6cf9f67a46723df45c120a8635b08c3a1e835c9d6",
    "compiler/staqex/runtime/evaluation/when_binding.py":
        "ead5d60cbf4df05b1bb66d550b85dbd33b903621e17ab6da3b64979735b7fdff",
    "compiler/staqex/scientific_semantic/assembly.py":
        "e75f5e11b190befd621eaf4336bd656294b29b62c75e45c4fd07c28fb0fbcd7e",
    "compiler/staqex/scientific_semantic/evolution_operations.py":
        "6cfbb15daeb7565b1f92c30f87f83c55286f146ff662cdfc33936c9508c82410",
    "compiler/staqex/scientific_semantic/evolution_policy.py":
        "c5e61b42d393a665b3135fb5b5665557dbe31703b5dfa7405f755a9a89facaac",
    "compiler/staqex/scientific_semantic/limits.py":
        "5aa686cdf58d4078156080b862b7534477e7811e5377b2c265389c66563dbb15",
    "compiler/staqex/scientific_semantic/observations.py":
        "d21225100de2c46cf33df5d4b46836025f3dcc303f1fe936a8f146727e19ca9b",
    "compiler/staqex/scientific_semantic/operation_inputs.py":
        "8e8a108a7a106fe8ec247dc181b6bbd74e31dc858ecbd1d4d11eccef9bacc55f",
    "compiler/staqex/scientific_semantic/operation_projection.py":
        "ce39a41e05b6ea9cac0d169f09cd0319055116ec2225efc32b12a5b391f668c5",
    "compiler/staqex/scientific_semantic/products.py":
        "f3dcd75374ca40d3adbb64e2c1078945aa7d1d90569a5e069d4455307ef747fc",
    "compiler/staqex/scientific_semantic/provenance.py":
        "e812b80c94f584ccadc8a1c86d7cf02193508dcf9cb9091116cbbf6d460010dc",
    "compiler/staqex/scientific_semantic/realization_records.py":
        "58d22f4e70acc240981fc393e91617cd374543e5b37a0dbe27aa2cf109468b08",
    "compiler/staqex/scientific_semantic/roles.py":
        "3a703555fe3717184f551b682e95a6bc406c2bcc49c3e92c47e4ddf2798b188a",
    "compiler/staqex/scientific_semantic/runtime_nodes.py":
        "1e277a74b2685b1f3f8c466b27df648da2fa680f9abbc34a583a1cbb385c1316",
    "compiler/staqex/scientific_semantic/source_nodes.py":
        "c5b1bbb37bf84cf460a362ec5b51a38d7a4e304cdbfce502ef853c837d1df4f4",
}
ADDED = set(ADDED_SHA)

CHANGED_SHA = {
    "compiler/staqex/backend/qasm/lower.py":
        "7aaecc92ca497d9dff9e0c235878e7074c9704c8b4b6f9df0dd4c2eea95afd38",
    "compiler/staqex/backend/qasm/lowering/ast_compat.py":
        "5917ec5da3dd678c95bcf7bc73c77307cf2266e410e43b7f667efb7544f9c9d8",
    "compiler/staqex/backend/qasm/lowering/evolution.py":
        "626e591da7f12d4879a2aa3a98201850e4405a3bd4a06795585d5963a8f7af92",
    "compiler/staqex/backend/qasm/lowering/legacy.py":
        "e4503a7109e43fced8fd5f207dcb4faa1ff75b30e1e64a757ffc7f08c7b1869d",
    "compiler/staqex/backend/qasm/lowering/preflight.py":
        "c87fd6e5ffb5b59a485202cd9f629a1ba5d4ff3877763c969c710c1471b53661",
    "compiler/staqex/backend/qasm/lowering/profiles.py":
        "8765d669f1cc00b2cd0554e85b01d617ef0094bb41191b0908a2437edadc9397",
    "compiler/staqex/backend/qasm/lowering/resources.py":
        "37e5a008926f5830fb3fd1e5476e578aa19f266c3cccce6df3060ae3716ec5bc",
    "compiler/staqex/backend/qasm/lowering/semantic.py":
        "c8a1d56b8df716171abb947c46d10a331be23769f24638a0848ae586a338ab0c",
    "compiler/staqex/finite_binder.py":
        "dabf82f2cb271eb6c17bc839ecc13b6e0308001907b3aea5ed41ef14cb8372c1",
    "compiler/staqex/finite_binder_legacy.py":
        "76a3522c181035afb63ea5235833fafc290913ddce552dc2ba5e01d8607744a7",
    "compiler/staqex/hir.py":
        "9f7091b036d28b9b4afdcb0bdbdc443862cab76db17edb5b47fc7c8d85ef183d",
    "compiler/staqex/hir_legacy.py":
        "913c2a7603132921b08decc207e17658163a32e2dbe0127ac8b97540ca35f090",
    "compiler/staqex/pipeline.py":
        "602e15bd6176e4c20f4ced27b8b7bfbf5e2424af75f66327964773a842048903",
    "compiler/staqex/pipeline_legacy.py":
        "65bfe055c2f8aa3927e094c404aec881bb6b0fe181b3d165c0e64eca76baf2ee",
    "compiler/staqex/quantum_semantic_ir.py":
        "6a7d06dfbda8f9c3d588629af55627e433244ad7e80dfeb0137df4b43be6f69e",
    "compiler/staqex/quantum_semantic_ir_legacy.py":
        "b5f74c5991818bf75910e17e7b7e413bebce0c88f5fcc17ef78dc9636e274672",
    "compiler/staqex/runtime/evaluation/compatibility.py":
        "f9d2bf09a3a1517d0d3c2e70e18be7ad34c4c0854d087ba34e84a8995dd1907b",
    "compiler/staqex/runtime/evaluation/legacy_control_binding.py":
        "477d369d9609fc76ff6509f1279248873a37da4b1e8168c21d2aabf6b18c3768",
    "compiler/staqex/scientific_semantic/builder.py":
        "6c7512ce5ef28d6811d62f4a546cc80ca75aac537a18f703908eeb7693a412c6",
    "compiler/staqex/scientific_semantic/legacy.py":
        "42203bdd45a9c24e77988f7b6e09ac880309f49e1e5385377c905f1199496406",
    "compiler/staqex/scientific_semantic/qpu_projection.py":
        "101bc2d6b0e4662bbbaae89e10c88eaa6d1c9d81e84d5dc96d0c64eb3eb917e7",
    "compiler/staqex/scientific_semantic/realization.py":
        "d86ae275af38127fcb36e225677b6ad2b0731200ef899d279b922bda3cf55877",
    "compiler/staqex/scientific_semantic/runtime_plan.py":
        "3f4ad327564d0c2c9c11bd48732325848474a1178e51fd40c1c7033f1186e360",
    "compiler/staqex/scientific_semantic_ir.py":
        "eb3a0f8b6f5e0b5e16bced89115a81e89db5366e82f7f93b9f331edb870a83a6",
}
CHANGED = set(CHANGED_SHA)

TESTS_SHA = {
    "tests/liss_0583_guard_support.py":
        "ca5d9908ae61b70afcacfafca39146554f85b0566634fb2544cb5a4cec3c5c7d",
    "tests/test_liss_0580_legacy_when_binding_red.py":
        "3a9e6ba958ba2c00ad8ad01756f23f07f796a7d0604ac4699e1dcb1a62792868",
    "tests/test_liss_0584_repair_boundary_red.py":
        "6ba4c3ef1f7b3a65ff0bbd33504d011f4d74aa2489efe7b27cc93d8bc80529e7",
}
from tests.liss_0605_history import CALLER_SHA

# These files are identical at the 0604 and 0606 bases. Only the reviewed
# migration bytes map back to the earlier input for inherited comparisons.
RETIREMENT_SHA = {
    "tests/test_finite_binder_compatibility_facade.py":
        "2bd6d30b918f6c9c6eb30bf101dc8ad7ad81f4713108810857ecd103b7080e0d",
    "tests/test_liss_0445_consumer_migration_red.py":
        "8e4e4f8430c75377fe92a66a4f533f28bb46c2aae5e483ccef8ecfeb6e6c6484",
    "tests/test_liss_0582_public_import_repair_red.py":
        "74d3c544f1ad4d521bd4483732e68160d06bb50a66a7fe9f605469defa5cc4f0",
    "tests/test_liss_0591_consumers_red.py":
        "f3a3955a0158050d82e002ff62b7059cebda8aebd06454b43ccb8f062c2d93c2",
    "tests/test_liss_0592_boundary_red.py":
        "0956b66a49ae77c13f1cfc48d5af166b57dd93c1050b27b22f734f708bb747f8",
    "tests/test_liss_0592_serialization_red.py":
        "afd4da14ee1ab0e964fed6fcc4457d04d8e6fbfb248387219d5833328db2aeab",
}
R4_COPY_SHA = {
    "tests/test_liss_0583_repair_boundary_migration_red.py":
        "72f585c323f4284ca5b7aeff1573d31707aefc79275e94fc80863c27540e2d82",
    "tests/test_liss_0585_tensor_guard_migration_red.py":
        "5e9aeedb41e7379252e4eeca9775e0e6f6300d36ace0fdf1f8ff6f6a5e331765",
}
R6_COPY = "tests/test_liss_0592_guard_migration_red.py"
TESTS = set(TESTS_SHA) | set(CALLER_SHA) | set(RETIREMENT_SHA) | set(R4_COPY_SHA) | {R6_COPY}

SEMANTIC = {
    "compiler/staqex/scientific_semantic/legacy.py",
    "compiler/staqex/scientific_semantic/builder.py",
}


@lru_cache(maxsize=None)
def original(path):
    return subprocess.check_output(["git", "show", f"{BASE}:{path}"], cwd=ROOT)


def historical_bytes(root, path):
    from tests import liss_0605_history as batch
    if path in CHANGED and not (Path(root) / path).exists():
        from tests.liss_0606_history import historical_input

        data = historical_input(root, path)
    else:
        data = batch.historical_bytes(root, path)
    if path == R6_COPY and sha256(data).hexdigest() == (
        "fc7805027e4d226a12f89c07f1d7c25e164ca2152c096a789d88e72b2cbe94b0"
    ):
        return original(path)
    if path == "tests/test_liss_0593_pure_families_red.py":
        if sha256(data).hexdigest() == (
            "4d2dca7741d920e79d70af3890b8575492de0219a9bf0e3816b58275bea757d6"
        ):
            updated = (
                b"    from tests.liss_0606_history import source_absences\n"
                b'    assert ((set(guard.baseline()["production_sha256"]) - source_absences(guard.ROOT))\n'
            )
            assert data.count(updated) == 1, path
            data = data.replace(updated, b'    assert (set(guard.baseline()["production_sha256"])\n', 1)
            assert sha256(data).hexdigest() == "5d914e016f321bcfb4bb7412bd3a54aa552f95e3ee6227ba6bac83b8f8bca120"
        if sha256(data).hexdigest() == (
            "5d914e016f321bcfb4bb7412bd3a54aa552f95e3ee6227ba6bac83b8f8bca120"
        ):
            data = subprocess.check_output(
                ["git", "show", f"1ccb75fd049f0e7223349fa3bd2b3876132b1297:{path}"], cwd=ROOT
            )
        # G01 compares with the version after 0605, not the earlier 0604 tree.
        if sha256(data).hexdigest() == "792206621aab587e3851de831d028472adc4babddb5ddd1b1f764dede9b6872b":
            return subprocess.check_output(
                ["git", "show", f"fc468cbf2431bd2264d27ca31fb03c54b23fee24:{path}"], cwd=ROOT
            )
    expected = (
        CHANGED_SHA.get(path) or TESTS_SHA.get(path)
        or RETIREMENT_SHA.get(path) or R4_COPY_SHA.get(path)
    )
    if expected and sha256(data).hexdigest() == expected:
        return original(path)
    return data


def semantic_source_bytes(root, path):
    """Read the assembly before the separate 0593 definition comparison."""
    from tests.liss_0606_history import historical_input

    if path in SEMANTIC:
        return historical_input(root, path)
    return (Path(root) / path).read_bytes()


def is_migrated_semantic(files):
    return all(sha256(files[p]).hexdigest() == CHANGED_SHA[p] for p in SEMANTIC)


def owner_paths(root):
    root = Path(root)
    present = {p for p in ADDED if (root / p).is_file()}
    if not present:
        assert not any(
            (root / p).is_file() and sha256((root / p).read_bytes()).hexdigest() == digest
            for p, digest in CHANGED_SHA.items()
        ), "missing owner modules"
        return set()
    assert present == ADDED, "partial owner migration"
    for path, digest in ADDED_SHA.items():
        assert sha256((root / path).read_bytes()).hexdigest() == digest, path
    from tests.liss_0606_history import historical_input

    for path in CHANGED - SEMANTIC:
        assert sha256(historical_input(root, path)).hexdigest() == CHANGED_SHA[path], path
    from tests.liss_0593_guard_support import source_shape
    source_shape(root)
    return present


def project_files(root, files):
    if owner_paths(root):
        for path in ADDED:
            del files[path]
        for path in CHANGED - SEMANTIC:
            files[path] = historical_bytes(root, path)
        # 0593 owns the subsequent semantic projection. Preserve its input
        # inventory only after owner_paths has validated the assembly.
        for path in SEMANTIC - files.keys():
            files[path] = historical_bytes(root, path)


def copy_owners(destination):
    for path in owner_paths(ROOT):
        target = destination / path
        data = (ROOT / path).read_bytes()
        if target.exists():
            assert target.read_bytes() == data, path
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
