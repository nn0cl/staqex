# LISS-0606 R5 Phase 3 不在予行とレビュー

2026-12-20、Feature Path、host / same_context。人間がPhase 3レビューと独立複製9構成を承認。[受入仕様](../../specs/legacy-name-retirement.md) C07・H11/H12・R5-08。**H11未達。削除可能0/8。** 製品・テスト・旧8件を変更せず、承認範囲外の修復・削除・配送を行わない。

## 比較方法

親 1ccb75fd049f0e7223349fa3bd2b3876132b1297。macOS 27.2.1、Python 3.12.6、pytest 9.0.3。直前の実SHA検証は重点187/187、root 3910/3910、consumer import 20件、仕様161件、sanity 14項目成功。今回も親の差分検査成功。過去のB 5faaec8cの3833 IDすべてを含む。copied-root-inventory-isolationの教訓に従い、各JUnitのclassnameとnameを親・前回予行と独立照合。

各cloneで親のindexから指定パスのみ除き単一親commit-treeを作成。外部JSONにparent/head/root/pathsを明示し、親からauthorized_absencesで全9件照合。各複製内でLISS_0606_REHEARSAL_FILEにその絶対パスを指定し python3.12 -m pytest tests/ -q --tb=line をJUnit出力付きで実行。3910 ID一致、除外・skipなし。仕様run_all.py 161/161、CI Repository sanity 14/14、git diff --check HEAD^ HEAD、作業ツリーcleanは各9構成とも成功。

|不在対象|成功|失敗|準備エラー|重点187中不成功|旧パスFileNotFoundError|文字列参照 テスト/fixture/docs|複製SHA|
|---|---:|---:|---:|---:|---:|---|---|
|全8件|3578|164|168|77|19|—|b9e9ec806ffbf818c824a66da2c4923a4bc0632d|
|ast_nodes_legacy|3592|150|168|63|13|3/7/22|358da1e518d4179feb5fa632f6e1dc55ec1dd93a|
|hir_legacy|3589|153|168|66|36|2/5/21|2d6c40a2e527388023e4f9a8923dff9d22f90e3b|
|finite_binder_legacy|3589|153|168|66|36|2/5/16|c8d14685afc23f481b4cc529af018ce70db299c6|
|quantum_semantic_ir_legacy|3589|153|168|66|36|2/5/12|acae3100ee8cdad6353b54b71ea7c6ddf4254e59|
|pipeline_legacy|3588|154|168|67|36|3/9/32|d54cd396eceaeec63ba1b5d1517bced1b577a63e|
|scientific_semantic.legacy|3579|163|168|76|35|4/7/20|95f5abaf1baee268b20e641b3dc89dca8a7fbe6f|
|backend.qasm.lowering.legacy|3589|153|168|66|36|2/5/13|d672b7a65977a6e67d08aa1ca1142972822fe3b6|
|runtime.evaluation.legacy_control_binding|3589|153|168|66|36|2/5/13|d489f71e4a5ff77400d587ab947b640c6273dfae|

不成功IDの和集合332、共通318。前回の和集合317件すべてが一括不在で再現し、共通281件も全構成で不成功。前回の和集合外15件も一括で不成功。失敗原因の同一性は仮定しない。

## レビュー指摘と再開条件

1. Blocking。tests/liss_0606_history.py の _check_identity は自分の配置先を検証ホストとみなす。親から通る申告でも複製内ではroot一致で拒否。次の親SHA照合も複製HEADを参照する。一括で準備168件と失敗122件が直接root拒否。さらに本来の異常理由を期待する正規表現検査等にも波及。自分自身を許可する緩和は不可。親に固定した検証主体と対象複製を子プロセスまで識別する設計が必要。
2. Blocking。個別8件すべてに旧パス読取失敗。一括で0591が8、0592が4、0593が3、0596が1、0604が3。pipeline 13、finite_binder 3、scientific_semantic 3。現行入力の存在確認と履歴専用入力の境界を再調査し、コピー先の意図的な欠落を復元しないこと。C01動的検査の子プロセスも失敗し未使用判定は未確定。先行エラーが覆う経路も再検証する。
3. R5の取得・コピー・固定比較は通常構成で成功。上記は責務境界と負例の受入条件に関わるため読みやすさのみの変更は見送り。次は同Issue内で上記2点の範囲とPhase 0設計開始の人間判断。再開後は負例、通常、全9構成を再確認。最終検証・削除判断は未実施。

## 消費者・外部影響

親3157パスの静的照合で旧名への直接importは各0。表の文字列件数はファイル数であり利用者数ではない。6モードの比較、ソースとgit archiveのcold import、CLI checkと絶対パスrun（42）は通常と全9構成で一致。相対パスrunは通常を含めE_EVALUATOR_CANONICAL_AUTHORITYで終了。ADR-0227の旧配置と異なりwhen_binding.pyが実装、compatibility.pyが配線。Evaluator._bind_whenの同一性を確認。旧配置の扱いは削除前に判断する。

各旧名の外部import、モック、旧pickle利用は不明で、廃止時に解決不能となり得る。今回の切戻しは不要。将来問題があれば削除と関連検査変更を一緒に戻し再検証する。全件成功後も削除は人間の別判断。
