# LISS-0606 履歴検査の一括移行　Phase 0受入れ記録

[仕様 H01–H12](../../specs/legacy-name-retirement.md)・[不在予行](2026-12-18-liss-0606-phase3-absence-review.md)・[Issue](../../issues/LISS-0606-legacy-retirement-audit.md)・[Trace](../traces/2026-12-18-liss-0606-legacy-audit.md)

## 判断事項

Feature Path。2026-12-18 人間が範囲追加と設計開始を承認。同日、人間がH01–H12のPhase 0設計を受入れ。Phase 1の実行、実装、削除、コミット、配送は含まない。委任・バッチ実行なし。host / same_context。設計後はPhase 1の実行承認、試験の再レビュー・受入れが必要。

**対象は既存17件を変更候補の上限、新規2件とする。** 下表の回帰専用ファイルは編集しない。製品、旧8パス、fixture、過去のハッシュ、既存の合否条件、CI、ADRは変更しない。既存の読取経路を一か所で直せる場合は個別の試験には手を入れない。

## 依存の起点

- 0583のguarded_treeと0585のcopy_guarded_dependenciesは旧pipelineを現行ルートからコピーする。0586以降はこれを再利用する。履歴入力を作る時点だけで固定値を供給し、0584の照合時には渡された複製の変更をそのまま観測する。
- 0587–0589の所有権検査は0590のreadonly_bytesを共有。0590–0593と0596では現行と部分複製が混在する。0596のsource_shapeから0604 AST、0604その他、0605の順で過去へ戻す。ASTの旧パス不在で変換を打ち切る分岐と、他7件の直接読取を分けて扱う。
- 現行→履歴への変換を行う前に後継を検査する。ファイルを読む都度、欠落を自動で補う方式は、破損を注入した負例まで通してしまうため採用しない。0593の旧定義検査、0604の複製、0606の現行保護も同様に区別する。
- 読取補助にある過去の検査コードの固定比較は維持する。読み取り処理自体が比較対象なら、変更前後をパス単位で照合し、承認した完全一致差分だけを過去の比較入力に変換する。基準値を更新して既存の失敗を消さない。

## ファイル一覧

以下の件数は各試験が一括不在で失敗・エラーとなったID数。変更対象の関数数ではない。

|試験ファイル|ID数|扱い|
|---|---:|---|
|tests/test_liss_0583_repair_boundary_migration_red.py|26|変更候補|
|tests/test_liss_0584_repair_boundary_red.py|6|変更候補|
|tests/test_liss_0585_tensor_guard_migration_red.py|25|変更候補|
|tests/test_liss_0586_host_guard_migration_red.py|25|回帰専用|
|tests/test_liss_0587_partial_guard_migration_red.py|26|回帰専用|
|tests/test_liss_0587_partial_ownership_red.py|1|回帰専用|
|tests/test_liss_0588_closed_guard_migration_red.py|27|回帰専用|
|tests/test_liss_0588_closed_ownership_red.py|1|回帰専用|
|tests/test_liss_0589_capture_guard_migration_red.py|33|回帰専用|
|tests/test_liss_0589_capture_ownership_red.py|1|回帰専用|
|tests/test_liss_0590_operator_guard_migration_red.py|14|回帰専用|
|tests/test_liss_0590_operator_ownership_red.py|3|回帰専用|
|tests/test_liss_0591_guard_migration_red.py|60|回帰専用|
|tests/test_liss_0591_ownership_red.py|3|回帰専用|
|tests/test_liss_0592_boundary_red.py|2|回帰専用|
|tests/test_liss_0592_guard_migration_red.py|21|回帰専用|
|tests/test_liss_0593_guard_composition_red.py|8|変更候補|
|tests/test_liss_0593_pure_families_red.py|4|変更候補|
|tests/test_liss_0596_residual_body_split_red.py|25|変更候補|
|tests/test_liss_0604_legacy_migration.py|4|変更候補|
|tests/test_liss_0606_legacy_retirement.py|2|変更候補|

### 既存の補助ファイルの変更候補

- tests/liss_0590_guard_support.py
- tests/liss_0591_guard_support.py
- tests/liss_0592_guard_support.py
- tests/liss_0593_guard_support.py
- tests/liss_0596_guard_support.py
- tests/liss_0604_ast_support.py
- tests/liss_0604_history.py
- tests/liss_0605_history.py
- tests/liss_0606_retirement_support.py

### 新規2件と実行順

1. tests/test_liss_0606_history.py にH01–H12のうち自動検証できる受入例と負例を集約する。Phase 1では既存の0606試験のR3、0596のNEW_TESTSを限定更新。新規補助は登録・収集に必要な最小の宣言に限り、未実装は意図したassertionで検出する。変更が必要な既存試験は、読取経路だけの変更を明示した差分として同じレビューに提示する。
2. tests/liss_0606_history.py にPhase 2で現行検証と固定版入力の作成を実装。依存方向は検査側から共有補助へ限定し、既存の世代別変換を再利用する。通常と予行を区別する明示入力はテストに閉じ、対象外の環境や製品に伝播させない。
3. 既存の動的検査とC06は、通常モードの欠落拒否を必ず独立再現する。予行でのみ指定された8通り＋一括を照合し、旧名の読取要求が残る場合は失敗として記録する。全試験と配布検査を終えるまで使用終了を判定しない。

## 設計検証と引継ぎ

基準 5faaec8c52b130a9619ef12736d4cf12027bae82。前回の基準と9複製のJUnit XMLを再集計。各3,833 ID一致、和集合317、共通281、21試験ファイル。Git一覧756件との突合で既存候補の存在、新規2件の未登録を確認。独立した一覧を使う教訓を適用。今回は設計のみで試験の実行なし。CLI相対パス問題、外部利用、ADR-0227の配置判断は未解決で範囲外。次はPhase 1 Red実行の承認。
