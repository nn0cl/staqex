# LISS-0607 Phase 3 レビュー（責務分割の評価）

2026-12-25。人間が Phase 3 の実施を承認。isolation は `same_context`（別コンテキストより弱い）。比較基準は Phase 2 の全 blocking 通過候補（`2026-12-24-liss-0607-full-blocking-verification.md` 2 回目）。

## 読み直した対象

LISS-0607、R1 受入仕様、`docs/collaboration/source-code-quality.md`、`compiler/staqex/` の R1 差分と新規 3 ファイル、`tests/liss_0607_history.py`、`tests/test_liss_0607_history_boundary_red.py`、R1 サンプル。

## 実施した変更

- `host.py::prepare_local_submit` から R1 専用の「無名の終端 Z 読み出しに観測名を付ける」処理を分離し、`local_iteration_sampling.py::bind_unnamed_z_readout` に移動。Host 側はコンパイル済みソースの再実行と execution_id の付与だけを持つ。
- `local_iteration.py` は既定の submit にだけ名前付けを適用（利用者が渡す submit の扱いは不変）。
- 履歴固定値: `tests/liss_0607_history.py` の 3 ファイル分の SHA-256 を更新。assertion・fixture・対象ファイル一覧は不変。

## 利用側の棚卸し

|対象|利用者|
|---|---|
|`prepare_local_submit`|`local_iteration.py` のみ（本候補で新設、未公開）|
|`bind_unnamed_z_readout`|`local_iteration.py` のみ|
|`run_local_iteration`|`workflow.py` の遅延 import 窓口、R1 テスト（`getattr`）、`examples/host/local_iteration/run.py`|
|`select_z_sample` / `measure_point` / `make_point` / `sample_seed`|`local_iteration*.py` 内のみ|
|`read_checkpoint` / `write_checkpoint`|`local_iteration.py` のみ|
|`_bind_angle_parameter` / `ExecutionContext`|`execution.py` 内のみ|

検索は静的な名前検索。動的読込みの網羅は保証しない。公開 import の追加・削除はない。`host.py` → `local_iteration*` の依存は作らず、`local_iteration_sampling` → `host.Job` を追加。

## 行数と分割の判断

|ファイル|行数（前→後）|判断|
|---|---|---|
|`host.py`|430→424|保持。R1 追加分は汎用の 17 行。超過は既存部分によるもの|
|`runtime/evaluation/execution.py`|494→494|保持（下記）|
|`local_iteration.py`|166→166|保持。設定検証・反復状態・実行順は一緒に読む方が分かりやすい|
|`local_iteration_sampling.py`|64→84|保持。試行の測定と読み出し検証の責務内|
|`local_iteration_checkpoint.py`|55→55|保持|
|`workflow.py`|186→186|保持（窓口のみ）|

`execution.py` の角度束縛（約 24 行と Protocol）は別責務として切り出せる。ただし受入れ済み境界テストがファイル一覧を固定しており、移動にはテストの対象一覧の変更が要る。移動しても 300 行は超えるため、今回は保持する。フォローアップ: `execution.py` 全体の責務分割を扱う Issue を別に起こすか、人間が判断する（担当: Adjudicator、期限: R1 の統合前に要否を判断）。

## 互換性の確認

- サンプルを seed 17 / 41 / 103 で変更前後に実行し、出力 JSON がバイト一致。
- 変更前に 3 試行で中断したチェックポイントを変更後に再開し、変更前の完走結果（seed 17）とバイト一致。
- R1 受入れ・隣接（hybrid workflow、local observation、workflow surface）・0607 history boundary の 63 件 pass。

## 指摘と扱い

- 受入仕様 6（インストールした配布物からの再現、リリース候補 SHA での CI）は未確認。Phase 3 の範囲外で、commit 後の課題。
- `workflow.run_local_iteration(**options)` は引数が窓口から読めない。実装は `local_iteration.run_local_iteration` の明示引数が検証するため今回は保持。
- 阻害要因: なし（全 blocking の結果は下記）。

## 次に必要な承認

commit の指示。このレビューは commit・push・PR を許可しない。

## 全 blocking の結果

- Status: **passed**。Tested: `f10f9dfd` + 未コミットの候補（dirty、暫定）。実行前後の SHA-256 一覧は同一（一覧の SHA `79a5ad69d8fb687e85f018f9ea89970fa437d6be66f0326282b577df27df2bd2`）。
- 2026-12-25 08:53:29 – 10:45:06 JST、macOS arm64、Python 3.12.6、pytest 9.0.3。コマンドは 2026-12-24 の記録と同じ。
- CI 相当の 13 手順 exit 0、仕様検証 161/161、pytest 4,143/4,143 pass（fail・error・skip 0、追加の除外なし）。
- Evidence: `/private/tmp/claude-501/s/074613133686/scratchpad/full/`（一時領域）。pytest.log `e3055356e9ea57b4c20cf9a2fb2e427e8732bab0e046cd441af5c5f8cc647d42`、pytest.xml `4c7a8c96ea0dd2876722b75d23a6c8ef6f263b6168c3c5b4c83babb8425094a2`、spec.log `2cfd717140c051efb95a4a7a767f7adf2d6e41eea61cf7b495ced0f6585113fa`。
- Full Green: **yes**（この未コミット候補とローカル環境に限る。この追記など検証後の文書変更は含まない。CI と commit 後の再実行は未実施）。
