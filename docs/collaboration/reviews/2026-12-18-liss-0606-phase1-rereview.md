# LISS-0606 Phase 1 Red R1–R3 再レビュー

## 判定と次の承認

**2026-12-18 人間がPhase 1 Redの修正内容と再レビュー結果を受入れ。** 2026-12-18に範囲追加、テスト修正、再レビューを人間が承認。今回の判断はテストの妥当性に限定する。Phase 2、既存利用者の移行、除外、製品変更、ファイル削除、配送は含まない。受入れ後に残存候補の分類と移行対象を確定してから実装判断へ進む。

[仕様](../../specs/legacy-name-retirement.md)・[初回指摘](2026-12-18-liss-0606-phase1-red-review.md)・[Issue](../../issues/LISS-0606-legacy-retirement-audit.md)・[作業記録](../traces/2026-12-18-liss-0606-legacy-audit.md)。Feature Path、host / same_context。独立レビューより分離が弱い。実装後にディスクの判定式・差分を再読し、初回の反例を再現、確定した3件だけを履歴付き複製に適用した。追加の分離指定なし。

|対象|SHA-256|
|---|---|
|[tests/test_liss_0606_legacy_retirement.py](../../../tests/test_liss_0606_legacy_retirement.py)|93554d69d986560c0b623d4660cc8379cebbd364dd8749eeba50ae8ea7f973ea|
|[tests/liss_0606_retirement_support.py](../../../tests/liss_0606_retirement_support.py)|83ef8071b587e6ba4260a7f3244c5c2b6bdba4c10e503f5f31e8e0750a8c7b63|
|[tests/liss_0596_guard_support.py](../../../tests/liss_0596_guard_support.py)|64035d02ba5a12521762438d4f7e681ef6ac54e605cc5e2fb2343c6c606423ff|

## 指摘への対応

- R1（C01/C06）定数連結の動的import、生成した親モジュールからのimport、実行用設定、モック、未解決の動的名を区別した。単独の説明用文字列は候補一覧に残し、依存とは数えない。固定版の資料はバイト一致を確認し、同じ複製に混入した現行importと資料の改変をともに検出。旧名を要求する負例と現行公開入口を巡回する専用補助の2箇所は、対象名と呼出式を限定して照合する。任意の生成コードの完全な静的解析はできない。
- R2（C06）基準fc468cbfの全378件の一律固定から、0604のAST・移行台帳が示す89件と承認前の旧8件、計97件の内容照合に変更。対象ディレクトリの追加検査を維持。後継の欠落・改変・余分なファイル、旧窓口への実装再導入・欠落は拒否。無関係なlexer.pyの内容変更を許容。既存の履歴検査には変更なし。
- R3（C01/C06）0596のNEW_TESTSに2行だけ追加。旧684件と追加済み70件を保ち、新規2件を含む実一覧756件を固定Git基準から独立に検証。追加2件の片方ずつの欠落・同数置換、旧項目欠落、余分な1件を拒否。初回の0592 R06は解消。新規試験294行、補助297行。今後ファイルを追加するときも一覧の明示レビューが必要。
- C02–C05の正逆順起動、旧名禁止、現行の挙動・保存、固定版の復元の各対照も成功。既存製品と保存済みの試料、履歴ハッシュには変更なし。

## 検証

macOS 27.2.1 arm64、CPython 3.12.6、pytest 9.0.3。基準 fc468cbf2431bd2264d27ca31fb03c54b23fee24 に上記3件だけを重ねた未コミット環境。2026-12-18 09:26–09:39 JST、複製ルートから python3.12 -m pytest -q --tb=short。証跡は一時領域 /private/tmp/phase1-606.Kjkl6roH 配下。

|対象|結果|ログ|
|---|---|---|
|新規0606全件|27成功、想定Red 1、終了1|focus.log|
|0591 B08、0592境界、0594、0593 G03/G07/F09の選択検査|49成功、選択外231、終了0|history.log|
|0604、finite_binder互換、0591利用者、0582公開import、0592復元、0605、0596残存本体|310成功、終了0|adjacent.log|

失敗IDは test_c01_no_remaining_current_consumers のみ。現行のテストと補助に移行の検討対象が残る。Active-Red登録や全blocking検証は実施していない。外部利用と削除可否は未確認。

## C01 内訳

前回15候補のうち、0583の相対import文字列は旧ASTの投影用で、実モジュールのロードではない。下表の14件にはパス照合や文字列からの生成も含む。別の26件は読み込み先を静的に確定できず、旧名依存と断定できない。未使用判断の前に入力集合と実行記録を確認する。両区分ともC01の判定を保留する。

|対象|検出内容|
|---|---|
|tests/liss_0590_guard_support.py|['path']|
|tests/liss_0591_guard_support.py|['path']|
|tests/liss_0604_ast_support.py|['path']|
|tests/liss_0604_history.py|['path']|
|tests/test_finite_binder_compatibility_facade.py|['import']|
|tests/test_liss_0445_consumer_migration_red.py|['import']|
|tests/test_liss_0582_public_import_repair_red.py|['dynamic', 'path', 'unresolved']|
|tests/test_liss_0583_repair_boundary_migration_red.py|['path']|
|tests/test_liss_0591_consumers_red.py|['generated', 'literal', 'path', 'unresolved']|
|tests/test_liss_0592_boundary_red.py|['import', 'unresolved']|
|tests/test_liss_0592_serialization_red.py|['import']|
|tests/test_liss_0593_pure_families_red.py|['dynamic', 'path', 'unresolved']|
|tests/test_liss_0594_unitarity_family_red.py|['import']|
|tests/test_liss_0604_legacy_migration.py|['dynamic', 'literal', 'unresolved']|
|scripts/capture-refactor-baseline.py|['unresolved']|
|tests/test_liss_0545_evaluator_domain_families_red.py|['unresolved']|
|tests/test_liss_0546_typechecker_families_red.py|['unresolved']|
|tests/test_liss_0547_parser_families_red.py|['unresolved']|
|tests/test_liss_0560_evaluator_orchestration_red.py|['unresolved']|
|tests/test_liss_0561_evaluator_observation_dynamic_red.py|['unresolved']|
|tests/test_liss_0562_evaluator_evolution_operator_red.py|['unresolved']|
|tests/test_liss_0566_evaluator_stateful_successor_red.py|['unresolved']|
|tests/test_liss_0566_unit_b_red.py|['unresolved']|
|tests/test_liss_0566_unit_c_red.py|['unresolved']|
|tests/test_liss_0566_unit_d_red.py|['unresolved']|
|tests/test_liss_0567_classical_frame_red.py|['unresolved']|
|tests/test_liss_0568_value_continuous_red.py|['unresolved']|
|tests/test_liss_0569_classical_value_red.py|['unresolved']|
|tests/test_liss_0577_classical_calls_red.py|['unresolved']|
|tests/test_liss_0580_legacy_when_binding_red.py|['unresolved']|
|tests/test_liss_0581_evaluator_coordinate_liveness_red.py|['unresolved']|
|tests/test_liss_0582_runtime_plan_eligibility_red.py|['unresolved']|
|tests/test_liss_0583_static_foreach_behavior_red.py|['unresolved']|
|tests/test_liss_0583_static_foreach_successor_red.py|['unresolved']|
|tests/test_liss_0585_tensor_ownership_red.py|['unresolved']|
|tests/test_liss_0590_operator_ownership_red.py|['unresolved']|
|tests/test_liss_0593_guard_composition_red.py|['unresolved']|
|tests/test_liss_0596_residual_body_split_red.py|['unresolved']|
|tests/test_liss_0605_responsibilities.py|['unresolved']|
|tests/test_simulator_resource_execution_wiring_red.py|['unresolved']|
