# LISS-0596 Phase 1 correction amendment — inherited guard hash

The all-blocking run against dirty HEAD `7a8a38c5802e7356f85119e3eca194802e3bfef0` completed with 3,627 passed / 1 failed in 1,400.87s. The only failure was `test_g01_g06_production_and_original_consumer_contracts_remain_fixed`: it pinned the previous SHA for `tests/test_liss_0593_pure_families_red.py`, whose one F06 inventory assertion was updated under the reviewed LISS-0596 Phase 1 correction.

This amendment updates only the expected SHA in `tests/test_liss_0593_guard_composition_red.py` to `c3fbf5867cfb8055b840952ffad29527cbe3c9b2a8a8a9c53c489d5f28522c2c`. It preserves the original frozen-file assertion, all production assertions and the accepted test behavior. The LISS-0596 Phase 1 correction scope is extended by this single historical digest synchronization under the task-local refactor-autonomy grant. Phase 2 remains in verification/review; no production behavior or new path is added.
