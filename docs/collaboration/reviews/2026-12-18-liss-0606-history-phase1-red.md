# LISS-0606 履歴検査一括移行 Phase 1 Red 実行記録

[仕様 H01–H12](../../specs/legacy-name-retirement.md)・[対象範囲](2026-12-18-liss-0606-history-phase0.md)・[不在予行](2026-12-18-liss-0606-phase3-absence-review.md)・[Issue](../../issues/LISS-0606-legacy-retirement-audit.md)

2026-12-18 人間がPhase 1 Red実行と限定された既存検査の移行を承認。Feature Path、host実行。基準 5faaec8c52b130a9619ef12736d4cf12027bae82 に対する作業ツリー。人間のレビュー実施判断待ち。試験の受入れ、Phase 2の実装、旧ファイル削除、コミット・配送の権限は含まない。

## 実施内容

- H01–H03　通常ルートでの保護、8通り＋一括の実Git複製、親・HEAD・ルート・対象集合・余分な差分・再出現・リンク・改変の拒否。指定は別ファイルで渡し、拒否理由を専用例外で識別する。親履歴不足の負例だけはローカルの浅い複製で親オブジェクトがないことを独立確認する。
- H04–H07　0585の複製と0584のハッシュ照合、部分複製の欠落、0596の既存一覧比較、0604のASTと残る実装先の検査を直接呼ぶ。複製済みの入力を現行側から補充しないこと、モデルの欠落・追記・追加・同数置換を検出することを確認する。
- H08–H09　基準Git版から動的呼出し31ファイル79箇所を列挙して現行と照合。従来のC01は維持。0596のNEW_TESTSに2件だけ登録し、R3では754→756→758の集合を独立した履歴で確認。旧2件と新2件を対象に欠落・同数置換の負例を保つ。
- H10–H12　9構成のGitアーカイブから絶対パスのCLI実行、正逆順の公開入口、動作・旧ASTフォールバック、呼出し、保存復元を比較。通常の探索で不在名と宣言が一致するか確認。外部利用の調査や人間の削除判断は自動化しない。既存3,833件・関連317件と共通281件、追加試験を含む全構成の検証は実装後に実施する。試験内で全pytestを再帰実行しない。

## 既存検査の読み取り差分案（未適用）

登録・履歴一覧以外の既存試験は現在の失敗を再現するため維持した。以下は実装前の同一レビューで判断する変更箇所。対象の比較式、例外、期待値を変更しない。Phase 2で受入れ済み試験を後から書き換えない。

|対象|現在の読み取り|移行後に必要な入力|
|---|---|---|
|0583 guarded_tree、0585 copy_guarded_dependencies|現行の各パスを直接コピー|最初の履歴複製時だけ検証済みの旧pipelineをBから取得。部分ルートの再コピーはそのルートの現物|
|0584 F05|0604 historical_bytes経由|渡された複製での再読と改変検出は保持。通常の入口からの呼出しだけ共有補助で分離|
|0593 pure_families F01/F06、guard_composition full_guard_root|旧名の内容・現行の一覧・複製を同じ世代として参照|旧定義と過去の一覧のみB由来。現行の所有者検証は現物。合成した検査の改変は検出|
|0604 test_remaining_history_requires_complete_migration|ROOTのCHANGEDを一括コピー|履歴の旧パスと現行の後継を区別してから複製。負例注入後の再構成は禁止|
|0606 C06、0596 inventory|旧パスの現物が必須|通常保護は維持。明示された独立複製だけで宣言と実際の差分を照合|

補助の実装は未着手。新規補助は入力名と拒否例外の宣言のみ。先に受入れ済みの検査に未実装の関数呼出しを追加して、無関係な通常実行を停止させない。


## 確認結果

macOS 27.2.1、Python 3.12.6、pytest 9.0.3。ルートで python3.12 -m pytest -q --tb=line を実行。新規59件は33件Red・26件成功。既存46件は全成功。合計105件、終了1、収集・準備エラー0、スキップ・除外0。Active-Red登録なし。全blockingと外部配送は未実施。一時記録 /private/tmp/h0606-red.Ts9G9jgV/combined.xml、combined.log。

|新規の失敗ID（パラメータを集約）|件数|
|---|---:|
|test_h01_h02_h09_only_explicit_rehearsals_allow_absence|9|
|test_h01_ordinary_root_still_protects_retained_paths|1|
|test_h02_invalid_request_is_not_a_waiver|12|
|test_h03_h04_pipeline_evidence_is_copied_once|1|
|test_h03_unavailable_parent_is_rejected_as_invalid_history|1|
|test_h05_h06_h07_predecessor_inventory_matches_intact|9|

明示した不在の受理9件、誤指定12件と浅い履歴1件の拒否理由の識別、通常の同内容リンク1件、旧pipelineの複製1件、世代別一覧9件。途中で発生した部分複製のparser.py不足は試験データをBの完全な複製に直し、単独と合同の両方で成功した。これはRedに算入していない。

既存の対象は0606の31件、0591 B08、0592 R06、0593 G01/G06、0583の永続バイト改変、0584 F05、0593 F01/F05、0604の移行不完全性検査。基準での3,833件成功は前回の実SHA結果。今回の合同実行は全件の再検証ではない。

## レビュー対象

|ファイル|SHA-256|
|---|---|
|tests/liss_0596_guard_support.py|6f5a3941c8d2622c03d80c7bff7572fdbfe28f6769f55bb5dbec24406d12cb00|
|tests/test_liss_0606_legacy_retirement.py|b8b10095fb4d95d5865b301e01877b9a926b1787286eac01cc5b70d8f49f0ec5|
|tests/liss_0606_history.py|082afefd757f574a14ef1d9a0bf54fde76377ad3e10aa1e6357fc1f7706155d7|
|tests/test_liss_0606_history.py|b7db68d29f77d6911060d2de4a98c95f465437d38c1914513f3e676f328c4a17|
