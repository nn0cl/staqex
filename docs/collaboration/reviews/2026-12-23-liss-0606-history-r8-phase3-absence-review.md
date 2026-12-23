# LISS-0606 R8 Phase 3 レビューと旧8件の不在予行

2026-12-22 23:45〜23日01:55 JST。人間が承認した範囲はPhase 3 Refactor／reviewと申告付き9構成。判定はPhase 3合格。旧名削除は未承認。Feature Path、host、runtime-routing.toml の same_context。別コンテキストより独立性は低い。

## レビューと判断

[仕様 C01–08・H12・R6-09・R8-01–11](../../specs/legacy-name-retirement.md)、[M08](../../specs/legacy-owner-migration.md)、[Red再レビュー](2026-12-22-liss-0606-history-r8-phase1-r1-r3-review.md)、[Green](2026-12-22-liss-0606-history-r8-phase2-green.md)、[作業記録](../traces/2026-12-18-liss-0606-legacy-audit.md)、tests/liss_0606_history.py と tests/liss_0606_retirement_support.py の差分、受入検査と実行証跡を照合。

- 申告付き予行は完全な親と申告差分の検査を通る。申告が不正なとき通常構成に切り替えない。申告なしの宣言は実行元に限定し、HEAD、index、現物と固定内容を照合する。外側の宣言や申告を内側の複製へ流用しない。R1・R3解消を維持。
- 旧名の復活判定はパッケージ名も含め、後継の検査より先に行う。履歴専用の旧入力は固定Bで取得し、コピー後の欠落・改変は補わない。R2の故障対照を維持。ファイル有無から廃止済みと推測しない。
- 既存2件は400行と342行。申告・履歴の権限判定と旧名集合・後継比較の責務は別れている。変更可能なGit状態のキャッシュは検査を古くするため導入しない。追加分割は承認された2ファイルを越える。今回の再編集を要する指摘なし。製品・受入テスト・補助の変更なし。

## 結果

親 e492f76299891fc67edc0a9e774142b85141fe7b、macOS arm64、Python 3.12.6、pytest 9.0.3。親は記録追記までclean。Phase 2実SHA検証（12月22日19:56–20:21 JST）は親と、旧8件を外して正規宣言を追加した隔離子 5f3406aa267020eae6224aa5fdcc63e610c27d35 の双方で4092/4092、重点403、隣接41、仕様161、sanity 14、固定比較成功。実SHAでの配布検査も成功。証跡 /private/tmp/r8sha.b1yhRwZp/results.txt。

Phase 3は親から一時複製を9件作り、展開前に指定旧パスだけを除外した。宣言は置かず、外部に保持した親記録と各申告の正当性を実行前後に確認。各複製で LISS_0606_REHEARSAL_FILE と LISS_0606_REHEARSAL_HOST_FILE を指定し python3.12 -m pytest tests/ -q --tb=line をJUnit出力付きで実行。9件とも終了0、各4092件、延べ36828件成功。重複・欠落・失敗・準備エラー・skip・追加除外ゼロ。親のID集合と一致し、重点403件、隣接41件、R8全50件を含む。R5の失敗和集合332・共通318、R6の15種類延べ58件も成功。各々 python3.12 tests/spec_verification/run_all.py 161/161、CI sanity 14/14、差分検査成功。申告を外したC06は全9件で該当する旧パスの欠落を拒否（意図した終了1）。一括不在の一時SHAは b166a793d9428cef0c2846164c8ccdc3d6f17969。

## 旧名別の再棚卸し

旧パスは compiler/staqex/ 以下。単独予行SHA、文字列として該当したファイル数を記載。テスト数は間接列挙を含む総利用者数ではない。全行に共通して製品の未移行静的import検出0、観測した通常動作での動的旧名要求0、親の互換ファイル各1、正規宣言後に必要な現行旧ファイル各0。外部は各件不明。

|旧パス|現行入口|単独予行|テスト|固定資料|文書|
|---|---|---|---:|---:|---:|
|ast_nodes_legacy.py|ast_nodes|a97acd1a|4|7|26|
|hir_legacy.py|hir_analysis|f67af449|3|5|24|
|finite_binder_legacy.py|binder_lowering|e82703e7|3|5|19|
|quantum_semantic_ir_legacy.py|quantum_semantics|f3201210|3|5|15|
|pipeline_legacy.py|compilation|158cfb69|4|9|36|
|scientific_semantic/legacy.py|scientific_semantic.assembly|37c942ba|5|7|24|
|backend/qasm/lowering/legacy.py|backend.qasm.lowering.dispatch|b57ad4dc|3|5|16|
|runtime/evaluation/legacy_control_binding.py|runtime.evaluation.when_binding|9f7f34d0|3|5|16|

親の追跡3187ファイルを検索。Python候補37件のうち旧パス読取5件は0590・0591・0604の補助と0583の移行検査、文字列のみ1件は0583の補助。残り31件は動的候補で、C01/H08で79箇所と隔離子各344 IDを検査。履歴検査は実行中の利用者であり、過去のGitオブジェクトは引き続き必要。固定資料と過去の記録、復活・欠落・禁止importの負例を現行製品の要求から区別した。未宣言の通常構成では8件とも保持が必須。

全構成で正逆import・挙動・イベント・値・負例の6モードが親と一致。ソースとgit archiveで旧名不在、後継起動、CLI check、絶対パスrun（seed 0、42）成功。相対パスrunは親を含め E_EVALUATOR_CANONICAL_AUTHORITY で終了1。今回の回帰ではなく別課題。ADR-0227の旧配置と異なりwhen_binding.pyが実装、compatibility.pyが配線。Evaluator._bind_when と bind_when の同一性を確認。

外部リポジトリ、旧名モック、私有pickleの実利用は未確認。旧名importや旧保存データの復元が失敗し得る。内部移行は検証済み、外部を含む未使用の断定は保留。物理削除は人間が8件を明示した後の別作業。部分承認時は再設計。将来の切戻しは旧8件の復元と宣言撤回を同時に行い全blockingを再実行する。

一時証跡 /private/tmp/r8absence.OKt0gFW0 の matrix.log、verify.log、references.json、各番号の root.xml、root.result、request.json、anchor.json、ordinary.log、probes.json、spec.log、sanity.log。人間が最終検証・レビュー記録コミット・実SHA全blocking再検証を承認。削除・配送は含まない。

2026-12-23 LISS-0606 R8。人間が最終検証とレビュー記録のコミットを承認。親 e492f762 の申告付き9構成の検証記録を再照合、全36828件成功。文書のみのコミット後、実SHAと隔離廃止後の両構成で全blockingを再実行する。旧8件は保持。ローカル一時証跡 /private/tmp/r8final.QWqSccPz 。

## 2026-12-23 最終レビュー受入れ

人間が R8 の最終レビュー結果を受入れ。実SHA c3f535195a2eb96bbd9d07a59a4d61b5d8a91a99 と隔離廃止後 0dfb7d347e7f0a78ba5cb794eb305f8806dca2db の保存結果を照合。両構成とも全4092件成功（重点403、隣接41、R8の50件を含む）。仕様161/161、sanity 14/14、固定比較成功。各62群が終了0、失敗・準備エラー・skip・除外なし。受入れ時に実SHAとテスト・補助4件のSHA-256一致を確認。9構成の予行は親 e492f762 の結果。

内部の移行検証は完了。外部の旧名import・モック・旧pickleの利用は不明。実作業ツリーでは旧8件を保持し、廃止宣言は未配置。LISS-0606は対象を明示した人間の削除判断待ち。今回の受入れに削除や配送は含まない。

2026-12-23 LISS-0606 C08・R8-11。人間が旧8件すべての物理削除、docs/testing/legacy-retirement.toml の同時配置、全blocking再検証を承認。親 c3f53519 で検証済みの隔離子 0dfb7d34 と同じ8削除・1追加を適用。旧名の外部importと旧pickleの復元は保証対象外。切戻しは同じ8件を親から復元して宣言を同時に撤回し、全件再検証する。実SHAの検証証跡は /private/tmp/liss0606-retire.m8F5hcvV 。外部配送は未承認。
