# LISS-0606 R7 Phase 3 レビューと旧8ファイルの不在予行

2026-12-22、Feature Path、host / same_context。人間がレビューと個別8・一括1の予行を承認。**H11・R7-09の予行は全件成功。通常検査の物理依存が残るため削除保留8/8。** [仕様](../../specs/legacy-name-retirement.md) C07/C08・H01–H12、[移行仕様](../../specs/legacy-owner-migration.md) M08、[Green](2026-12-22-liss-0606-history-r7-phase2-green.md)、[作業記録](../traces/2026-12-18-liss-0606-legacy-audit.md)を照合した。

## 実SHAと方法

親 b0dbe3c8c1254a68edbb60e1bcc10b94bceac008、macOS arm64、Python 3.12.6、pytest 9.0.3。実SHA検証は通常4042/4042、重点353/353、隣接41/41、仕様161/161、sanity 14/14。受入テスト3件・補助2件のSHA一致。親の作業ツリーは予行前後ともclean。今回の変更はレビューと進捗記録のみ。

独立した共有オブジェクトのGit複製で、展開前に指定パスだけをindexから除き、各々単一親の一時コミットを作成。外部の親記録と申告を実行前後に照合した。各複製で LISS_0606_REHEARSAL_FILE と LISS_0606_REHEARSAL_HOST_FILE を指定し python3.12 -m pytest tests/ -q --tb=line にJUnit出力を付けた。仕様とsanityは別実行。各々4042 IDが親と一致し、重点353を含め失敗・準備エラー・skip・除外追加0。仕様161、sanity 14、git diff --check HEAD^ HEAD、clean確認も9構成とも成功。

|不在対象|成功|R6から解消|一時SHA|
|---|---:|---:|---|
|全8件|4042|15|73b0dbcdd45433f83fbd8904f0fa1128d15f96c3|
|ast_nodes_legacy|4042|6|2461b5415fe7ffc08a5fa2c3e2ed2b5b747ee136|
|hir_legacy|4042|4|cd421f928a399bd95f33a6eb84e7d9b41ff549be|
|finite_binder_legacy|4042|4|81a32772f12d2ec868487e59886ce431e45bd5dd|
|quantum_semantic_ir_legacy|4042|4|807d13ab69c15fa5c982e9f0864035e6d0ae6112|
|pipeline_legacy|4042|4|03db267d39665ebe6970c4b0b51273c9f93b7b7b|
|scientific_semantic.legacy|4042|13|7bfca028858f6a34f002c3cf304cd2794be86c1a|
|backend.qasm.lowering.legacy|4042|4|70cbf01f7aad15cd53f365577f968e70c9972b5f|
|runtime.evaluation.legacy_control_binding|4042|4|48deb8efc469692d6a185ca59938544980a8d87c|

合計36378成功。初回3833 IDの失敗和集合317・共通281、R5の3910 IDの失敗和集合332・共通318、R6の4027 IDの失敗和集合15・共通4（延べ58）を全て照合。新規失敗0。

## H12 現行と履歴の区別

親の追跡3181パスを走査。表の参照数は旧名またはパスの文字列があるファイル数。テストには負例と履歴読取が混在し、列挙経由の間接参照は含み切れない。右列は現行実装への入口で公開APIの新設ではない。各行とも製品の未移行import検出0、観測した動的旧名要求0、互換用旧ファイル1、通常検査で物理的に必要な旧ファイル1、外部利用不明。

|旧パス（compiler/staqex/ 以下）|現行入口|テスト|固定資料|文書|
|---|---|---:|---:|---:|
|ast_nodes_legacy.py|ast_nodes|3|7|24|
|hir_legacy.py|hir_analysis|2|5|23|
|finite_binder_legacy.py|binder_lowering|2|5|18|
|quantum_semantic_ir_legacy.py|quantum_semantics|2|5|14|
|pipeline_legacy.py|compilation|3|9|34|
|scientific_semantic/legacy.py|scientific_semantic.assembly|4|7|23|
|backend/qasm/lowering/legacy.py|backend.qasm.lowering.dispatch|2|5|15|
|runtime/evaluation/legacy_control_binding.py|runtime.evaluation.when_binding|2|5|15|

Python候補37ファイルは旧パス読取5、文字列のみ1、動的候補31。C01/H08で79箇所と隔離子344 IDを照合。旧名の意図的な失敗対照は製品要求から分離。過去専用の比較資料は変更せず、現行で動く履歴検査は依存に含めた。予行許可を外した対照では全9構成の test_c06_live_successors_match_reviewed_tree が tests/liss_0606_retirement_support.py:108 で指定した旧パスのmissingを報告。これはH01の期待動作。通常運用での削除後の検査には、旧名の再導入を拒否し、後継の完全性と歴史上の比較を維持する移行が必要。許可の常設化やテストの除外はしない。この対照は1検査だけであり、他の通常検査の依存数は未確定。

## C07とリスク

6モードの挙動・呼出し・値・負例の出力と終了値が親と一致。ソースとgit archive（compilerとサンプル）で新規プロセス起動、旧名不在の確認、CLI checkと絶対パスrun（seed 0、42）に成功。相対パスrunは親を含む全構成で E_EVALUATOR_CANONICAL_AUTHORITY、終了値1。既存の制約であり今回の回帰なし。ADR-0227の旧配置と異なりruntime/evaluation/when_binding.pyが実装、compatibility.pyが配線。Evaluator._bind_whenとbind_whenの同一性を確認。旧AST実行とフォールバックは維持。

外部リポジトリ、私有データ、旧名のモックと旧pickleの利用は8件とも不明。保証終了後も物理削除で旧import・復元が失敗し得る。切戻しは現時点で不要。将来は旧ファイルと対応する検査変更を合わせて復元し全件再検証する。

## レビューと次の判断

独立レビューより分離の弱いsame_context。追加隔離指定なし。実装差分と実行証跡を再読。0596は内側の形状と外側の3入力を独立検証し、0606のO09は完全パス、候補SHA、2つの一意な差分、旧SHAを照合。O07、コピー先の独立性、異常入力と環境復元の対照を維持。R7内の要修正指摘なし。検査補助2361行・363行は履歴比較と既存責務の範囲に留め、追加分割や表面的な変更は見送った。製品・テスト・固定資料・旧8ファイルの編集なし。

R7最終検証・レビュー記録コミット・実SHA再検証は承認済み。通常検査の廃止後構成への移行は別設計。未使用確認、削除の人間判断、外部配送は未完了。ローカル一時証跡 /private/tmp/r7absence.207t80R6 のmatrix.log、verify.log、references.json、各番号のroot.xml・ordinary.log・request.json・probes.json・sanity.log・spec.log。通常実SHAは /private/tmp/r7sha.9RjFXvAS。

2026-12-22 LISS-0606 R7。人間が最終検証とレビュー記録コミットを承認。親 b0dbe3c8 の全9構成のJUnit再照合結果は一致。記録コミット後にそのSHAで全blockingを再検証する。結果のローカル一時保存先は /private/tmp/r7final.gCExTFHq 。旧8件の削除・配送は対象外。

## R7 最終レビュー受入れ（2026-12-22）

人間が実SHA `72475fac3b5f8eba0d693e97213717cab942995a` の最終レビュー結果を受入れ。macOS arm64、Python 3.12.6、pytest 9.0.3。通常4042/4042（重点353、隣接41を含む）、仕様161/161、Repository sanity 14/14、5構成の重点各30/30。全58グループ成功。従前のRed 21種類は解消し、テストIDの欠落・重複・skipなし。全9構成の36378件は親 b0dbe3c8 で実行した結果を再照合した。

R7の履歴検査修復は受入れ済み。予行指定なしのC06が旧ファイルを要求するため、LISS-0606の廃止判定は継続。旧8件を保持し、通常検査の移行設計・削除・外部配送は別判断とする。
