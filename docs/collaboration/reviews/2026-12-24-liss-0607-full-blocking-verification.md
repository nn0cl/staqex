# LISS-0607 全 blocking 検証記録（追加補正 Phase 1 受入れ後）

- Scope: all-blocking（focused・adjacent の内訳を併記）
- Status: **failed**（4,143 件中 2 件失敗）
- Tested SHA and tree/dirty state: `f10f9dfd719b39cb3eca34fbb1e4c80f413ff488` + 未コミットの候補（dirty）。実行前後で変更・未追跡ファイルの SHA-256 一覧は同一（一覧自体の SHA `b7f175a5fff168f442a3127d07583c3a308c220f4b22ad995b9fd179e02c9403`）。未コミットのため暫定結果。
- Baseline SHA and comparable environment: `f10f9dfd`、同じ端末と Python。baseline で実行したのは失敗した 2 件だけで、baseline の全件実行はしていない。
- Command and working directory: リポジトリ直下。`.github/workflows/ci.yml` の repository-sanity 13 手順（PR 専用の contract-change は省略、`/tmp` 出力は scratchpad に変更）、`python3 tests/spec_verification/run_all.py`、`python3 -m pytest tests/ -q -rfE --tb=short`（active-Red 除外引数付き、登録 entries=0）。
- OS, runtime and dependency versions: macOS (Darwin 27.3.0) arm64、Python 3.12.6、pytest 9.0.3。CI（Linux 等）では未実行。
- Start/end time, exit code: 2026-12-24 13:30:21 – 15:22:00 JST。13 手順と仕様検証は exit 0、pytest は exit 1。
- Total, failures, errors, skipped/excluded: pytest 4,143 件、4,141 pass / 2 fail / 0 error / 0 skip。仕様検証 161/161。配布検証（手順 8・13）pass。
- Failure IDs, new/resolved failures: 新規 2 件（baseline では 2 件とも pass）。
  - `tests/test_liss_0594_unitarity_family_red.py::test_follow_on_stays_outside_the_26_path_semantic_cohort[liss_0591_guard_support]`
  - 同 `[liss_0593_guard_support]`
- Root causes and affected/unassessed suites: 複製ツリーの subprocess が `ImportError: cannot import name 'liss_0607_history'`。`tests/liss_0596_guard_support.py` が新たに import するヘルパーを、`tests/test_liss_0593_guard_composition_red.py` の `g_stage` が複製していない。先の補正は同ファイルの 1 テスト内だけに複製を追加しており、別ファイルから `g_stage` を使う本テストに届かなかった。
- Exclusions and human disposition: 追加の除外なし。
- Evidence location tied to tested SHA: `/private/tmp/claude-501/s/074613133686/scratchpad/full-run1/`（一時領域で、消える可能性がある）。SHA-256: pytest.log `01d98a70e49b39e01df357f479e90725bbc325b78ed6032fdb865fee0fab7dfc`、pytest.xml `9d0dd30cbcd41b6fcb66d86ee439ee0401af3d5d610160eba66f9a01574c6d34`、spec.log `2cfd717140c051efb95a4a7a767f7adf2d6e41eea61cf7b495ced0f6585113fa`。
- 内訳（同じ実行の JUnit から）:
  - focused（R1 受入れ `test_liss_0607_local_iteration_red`）: 23/23 pass
  - adjacent（履歴・guard 系）: 0606 history 237/237、0606 retirement 54/54、0607 history boundary 25/25、0593 composition 242/242、0594 unitarity 33/35
- Consumer inventory, before/after imports, private symbols, dynamic-loading limits: unknown（本実行では棚卸ししていない。Phase 3 で扱う）。
- Acceptance clause → change → test mapping: `2026-12-24-liss-0607-history-four-test-phase1-red.md` を参照。
- Assertion/fixture/exclusion/behavior changes and disposition: 同上（受入れ済み）。
- Structure exceedances: 未評価（Phase 3）。
- Review routing evidence, availability and budget gaps: review same_context。別コンテキストのレビューはしていない。
- Full Green established: **no**

## 2 回目（修正後の再検証）

上の記録は 1 回目の結果。現在の結果はこの節。

- Status: **passed**
- 修正（テストのみ）: ヘルパー複製を `test_liss_0593_guard_composition_red.py` の G03 テスト内から `g_stage` へ移動し、`test_liss_0606_legacy_retirement.py` の reviewed delta と `test_liss_0606_history.py` の固定 SHA を追従させた。
- Tested SHA and tree/dirty state: `f10f9dfd` + 未コミットの候補（dirty、暫定）。実行前後の SHA-256 一覧は同一（一覧の SHA `e9abc96f38108f49deabd5fbc1bda31fff85f454890193d14ce0ec33bb8ea8ab`）。
- 事前確認: 0593 composition・0594・0606 retirement・0607 boundary の 4 ファイル 356/356 pass、0606 history の固定値を使う 9 件 pass。
- Command, environment: 1 回目と同じ。
- Start/end time, exit code: 2026-12-24 17:27:54 – 19:17:29 JST。13 手順・仕様検証・pytest はすべて exit 0。
- Total, failures, errors, skipped/excluded: pytest 4,143/4,143 pass、0 fail / 0 error / 0 skip。仕様検証 161/161。追加の除外なし。
- Failure IDs: なし（1 回目の 2 件は解消）。
- 内訳: R1 受入れ 23/23、0606 history 237/237、0606 retirement 54/54、0607 boundary 25/25、0593 composition 242/242、0594 unitarity 35/35。
- Evidence: `/private/tmp/claude-501/s/074613133686/scratchpad/full-run2/`（一時領域）。pytest.log `6124968cc059c851b0a76354e866bb97fa0c37926b23d2655cfa4af67d575870`、pytest.xml `65917b9af255f0a3f391f70710f377b8c67b7e56b67f096a033774280ca663a3`、spec.log `2cfd717140c051efb95a4a7a767f7adf2d6e41eea61cf7b495ced0f6585113fa`。
- Full Green established: **yes**（この未コミット候補とローカル環境に限る。この追記など検証後の文書変更は含まない。CI と commit 後の再実行は未実施）。
