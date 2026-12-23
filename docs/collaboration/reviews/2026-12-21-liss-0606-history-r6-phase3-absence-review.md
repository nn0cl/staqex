# LISS-0606 R6 Phase 3 不在予行とレビュー

2026-12-21、Feature Path、host / same_context。人間がレビューと9構成の予行を承認。[仕様](../../specs/legacy-name-retirement.md) C07・H11/H12・R6-09・I10。[作業記録](../traces/2026-12-18-liss-0606-legacy-audit.md)。独立レビューではない。追加の隔離指定なし。**H11未達。削除保留8/8。** テストの入力境界に関わるため可読性だけの変更は見送り。製品・テスト・比較基準・旧8件は変更なし。

## 検証

macOS arm64、Python 3.12.6。直前の親 e1aa873c5aa75874279e04254ffe3ef14ea57ba5 で重点338/338、全体4027/4027、仕様161/161、sanity 14/14成功。親を共有元に独立cloneを9件作り、指定パスだけを除いた単一親の一時コミットを各々作成。外部の指定と親側の記録を照合し、各cloneで LISS_0606_REHEARSAL_FILE と LISS_0606_REHEARSAL_HOST_FILE を指定して python3.12 -m pytest tests/ -q --tb=line をJUnit付きで実行。除外・skipなし。各構成で親の全IDと一致。仕様161、sanity 14、差分検査、clean確認は各構成とも成功。重点は全体の内数。

|不在対象（compiler.staqex以下）|現行の入口|成功|失敗|重点338中失敗|文字列参照 テスト/fixture/docs|複製SHA|
|---|---|---:|---:|---:|---|---|
|全8件|—|4012|15|13|—|beef1cea26adf390548ee360951ec56758a2a386|
|ast_nodes_legacy|ast_nodes|4021|6|4|3/7/23|e6f149feaeb78507b77c0f456a8962478e0a3463|
|hir_legacy|hir_analysis|4023|4|4|2/5/22|7e899b3aff4e96cebc796181fca95e91c2135813|
|finite_binder_legacy|binder_lowering|4023|4|4|2/5/17|c985840890731a1f105d7ec4bace6e4a9ce6915c|
|quantum_semantic_ir_legacy|quantum_semantics|4023|4|4|2/5/13|8715945d6a56877d823bfa6e084d8bc55a602612|
|pipeline_legacy|compilation|4023|4|4|3/9/33|2996e11bcf52282b192e7e45f9270cadfd0057c1|
|scientific_semantic.legacy|scientific_semantic.assembly|4014|13|13|4/7/22|7e2830416aad9d260e1e399afd13bb489a2972db|
|backend.qasm.lowering.legacy|backend.qasm.lowering.dispatch|4023|4|4|2/5/14|3ac8c714b38f9ab8b2aab51c4eb860fbb2b958cf|
|runtime.evaluation.legacy_control_binding|runtime.evaluation.when_binding|4023|4|4|2/5/14|41356d79dab5c70d6eeff5fb472d747348327b23|

全36243件中36185成功、延べ58失敗。9構成の失敗IDは和集合15、共通4。全15件がR5の3910件に含まれ、重点187中13件。R5失敗和集合332中317件、共通318中312件が全構成で解消。初回予行の317件中残存2件。R6追加117件の失敗なし。IDの重複は原因の同一性を意味しない。ローカル一時証跡 /private/tmp/r6absence.0Mleb4a6 のmatrix.log、各番号配下のroot.xml、o09.log、h05.log、c06-with.log、c06-without.logを参照。

## 残存する依存

- C06、全構成で4件。test_liss_0606_legacy_retirement.py の421・489行付近で完全な一時コピーに対し check_successors が外側の指定で authorized_absences を呼び、liss_0606_history.py の192行で InvalidRehearsal。欠落・変更・追加と旧名復活の検査前に停止。hir複製でこの4件だけを再現し、環境指定ありで4失敗、指定なしで4成功。後者は診断専用。コピーには外側の欠落許可を与えず、実予行の識別検査は維持する必要がある。
- O09、AST単独と一括で各2件。test_liss_0590_operator_guard_migration_red.py の55行でpre/postとも旧ASTを直接コピー。0588・0589のreadonly_sha256由来。単純な旧stubの補充では歴史上のASTと一致しない。0587–0589の比較、0591・0592・0596の継承元と固定入力への影響も調査対象。
- H05–H07、scientific_semantic単独と一括で各9件。test_liss_0606_history.py の294行付近で内側の複製用に指定を切り替えた後、liss_0596_guard_support.py の1561行付近から外側ROOTの旧semanticを取得。0604_history経由で0606_historyが実ファイルを読めず、さらに298行の相対化が元例外を隠す。内側の実測と外側の真正な基準入力を分離し、誤ったrootを受理しない設計が必要。

## C07・H12

追跡3175パスを照合。旧名ごとに直接import 0。表は文字列のあるファイル数で、マニフェスト経由の間接利用は含み切れない。Python候補37ファイルのうち旧パス読取5、文字列のみ1、動的解決候補31ファイル79箇所。過去専用の固定入力と意図的な欠落・改変の負例を現行の製品依存と区別。通常時の無許可の不在は引き続き拒否する。

通常と9構成で6モード、ソースとgit archiveのcold import、CLI check、絶対パスrun（seed 0、42）が一致。相対パスrunは通常を含め E_EVALUATOR_CANONICAL_AUTHORITY で終了コード1。ADR-0227の旧配置に対し現行実装はwhen_binding.py、配線はcompatibility.py。Evaluator._bind_whenとbind_whenの同一性を確認。機能自体は維持する。

全8名とも外部import、モック、旧pickle利用は不明。保証終了方針だけでは未使用を証明できない。切戻しは現時点で不要。将来の削除時は関連検査と旧ファイルを合わせて復元し再検証する。次は同Issue内で3原因と関連履歴検査の一括調査・Phase 0設計開始の判断。再修復後は通常と9構成を再検証。最終検証、削除、配送は別判断。
