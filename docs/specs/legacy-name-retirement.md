# 旧8モジュール名の保証終了と廃止判定

2026-12-18 人間がC案、旧版pickle互換性と旧import保証の終了方針、Phase 0を承認。基準は fc468cbf2431bd2264d27ca31fb03c54b23fee24。以下は承認方針の検証項目。Phase 1 Red実行とR1–R3の修正・再レビューを経て人間が受入れ済み。Phase 2の依存調査・移行対象確定・実装は承認済み。その後、下記のPhase 1補正と再レビューを人間が承認。物理削除・外部配送は未承認。

## 対象

compiler.staqex 以下の完全一致する8名に限定する。右列は実装の所在を追う入口であり、新たな公開APIの指定ではない。

|旧名|現行の参照先|
|---|---|
|ast_nodes_legacy|ast_nodes|
|hir_legacy|hir_analysis|
|finite_binder_legacy|binder_lowering|
|quantum_semantic_ir_legacy|quantum_semantics|
|pipeline_legacy|compilation|
|scientific_semantic.legacy|scientific_semantic.assembly|
|backend.qasm.lowering.legacy|backend.qasm.lowering.dispatch|
|runtime.evaluation.legacy_control_binding|runtime.evaluation.when_binding|

旧名を含む保存物（入れ子を含む）の復元と旧名の直接・動的importの継続提供を今後の必須条件から外す。旧名が引き続き動いても失敗としない。代替の保存形式や旧名への転送機構は追加しない。利用者のデータには触れない。

[移行仕様](legacy-owner-migration.md)のM02・M03・M07と[科学意味解析のF04](scientific-semantic-pure-family-batch.md)の旧名固有の検査は、当時の移行結果を示す証拠として保持する。M08の未使用確認と人間による削除判断は維持する。[D02](top-ten-responsibility-split.md)の現行評価器、[PartialValue](evaluator-partial-filling-successor.md)、[ParseError](parseerror-serialization-repair.md)の独立した保証は維持する。[ADR-0227](../architecture/adr/0227-legacy-when-binding-module-boundary.md)の旧AST実行とフォールバックを廃止しない。物理削除前に同ADRのファイル配置と現行構成との差を明示する。

## 受入条件

|ID|前提と操作|期待する観測結果|
|---|---|---|
|C01|基準SHAと候補の全追跡パスを調べ、静的・関数内・動的import、テスト生成コード、モック、固定資料を分類|実行中の参照と旧版だけの証拠を区別し、未知の参照を未使用に数えない|
|C02|キャッシュのない別プロセスで旧8名を禁止し、現行の公開入口を正逆順に読み込む|現行の型・関数の同一性とシグネチャを保つ。禁止した旧名を要求する負例は当該名で検出する|
|C03|通常入力、不正入力、QASMの許可・拒否例、固定seedでの実行、旧ASTのwhen分岐を比較|出力、測定、診断順、拒否理由とフォールバックが基準と一致する|
|C04|有限バインダー、Parser、ParseError、ユニタリ検査、意味解析の実呼出先を観測|旧名を介さず処理対象、呼出順・回数、例外、差し替え効果を維持する|
|C05|現行名で保存・復元、例外コピーを実行し、旧名の試料は固定した移行前後の複製で検査|現行名での往復が成功。旧332定義、6実体、F04の3件の証拠を保持し、現行版で旧名の復元成功も失敗も強制しない|
|C06|旧名を再導入した利用者、後継欠落・改変、余分なファイルを複製に注入|該当する理由で失敗する。履歴ハッシュの更新や一括除外で通さない|
|C07|移行完了後、一時複製で個別8通りと一括不在の構成を検証|起動、配布、関連回帰と全体検査の結果を記録。旧版専用資料を除き現行側の依存がゼロのものだけを候補にする|
|C08|候補ごとに外部利用の確認範囲、不明点、代替入口、破壊的影響、切戻しを報告|人間が明示した対象だけを後日削除。実SHAで全blockingを再検証する|

## Phase 1 の実行範囲

新規 tests/test_liss_0606_legacy_retirement.py と必要な専用補助 tests/liss_0606_retirement_support.py でC01–C06の受入試験を作成。R3で tests/liss_0596_guard_support.py のNEW_TESTSへの2パス登録だけを追加承認。基準版で通常経路は成功、現行側に残る旧名利用者の検出は想定Redとする。C07–C08は後続の判定手順。上記以外の既存試験・履歴資料の書換え、製品変更、削除を含めない。Redの失敗ID、対照、差分をレビューし、受入れ後に移行範囲を確定する。

## 2026-12-18 Phase 1 補正範囲

[依存調査](../collaboration/reviews/2026-12-18-liss-0606-phase2-dependency-audit.md)の既存14ファイルと0606試験・補助2ファイルを対象とする。製品・固定資料の書換えなし。現行の利用者は実際の現行入口で検査し、旧名の復元は固定版の独立プロセスだけで検査する。

C01は動的な読み込み先を実行記録と静的な呼出箇所の両方で照合する。未知入力、未観測、解決先変更、旧名混入は失敗。パスのみの履歴検査は入力を固定し、削除前の物理依存として別途追跡する。履歴比較で今回の移行を扱う場合、対象パスと変更後の完全な内容が一致した場合だけ元のGit版と比較し、追記・欠落を正規化しない。
