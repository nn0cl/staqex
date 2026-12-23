# LISS-0606 履歴検査移行 Phase 2 検証とR4依頼

## 判断と引継ぎ

2026-12-19、Feature Path。人間が[H01–H12](../../specs/legacy-name-retirement.md)の補助実装と全blocking検証を承認。[受入れ済みR1–R3](2026-12-19-liss-0606-history-phase1-rereview.md)の試験本体は固定。Phase 2 は未達。仕様の「段階」に従い、既存試験の読み取り変更をPhase 1補正として提示する。host / same_context。独立レビューなし、AI委任・batchなし。

**求める判断はPhase 1 R4の3ファイルに限定した読取変更、再実行、再レビュー。** 変更後は人間の受入れとPhase 2再開判断が必要。追加実装、製品変更、旧8ファイルの削除、実ブランチのコミット、配送は含まない。

## 変更内容

- tests/liss_0606_history.py に予行のルート、親・子SHA、親の旧8件とBのGitツリー、許可集合、差分、作業状態の照合と履歴入力を追加。tests/liss_0606_retirement_support.py は通常のリンク差替えを拒否し、明示予行で検証された欠落だけを除く。
- tests/liss_0604_ast_support.py、tests/liss_0604_history.py、tests/liss_0593_guard_support.py でAST・他7件・科学意味解析の過去の比較入力を分離。0593は従来の依存先を使い許可リストを維持。実際の定義元を検証後に限り、科学意味解析の一覧をメモリ上で復元。9構成の一覧比較が成功。
- 過去の検査コードの固定比較、旧8ファイルと製品コードは変更していない。Phase 3の全構成予行、外部利用確認、ADR-0227の扱い、削除判断は未完了。今回の予行テストはBを親とし、移行後の実SHAの予行は未実施。

## 検証

codex/liss-0606-legacy-retirement-audit、基準 5faaec8c52b130a9619ef12736d4cf12027bae82 の未コミット作業ツリー、リポジトリ直下、macOS / Python 3.12.6 / pytest 9.0.3。検証対象8ファイルは再実行前後のSHA-256一致。ログはローカル一時領域 /private/tmp/h606green.JBQHOuUo。

- 対象は初回105/110成功。科学意味解析の一覧修正で107/110。依存修正後のrepaired.xml、f09.xml、g07.xmlの計128件で125成功・3失敗。内部検査は別プロセスで31ファイル79箇所、344成功、解決先一致。これをC01の合格とは扱わない。
- python3.12 -m pytest tests/ -q --tb=line。初回は修正と並行してしまい新旧が混在したため判定に使用しない。初回22失敗中、依存・複製17件、科学意味解析2件の再実行成功を確認。固定後のroot-final.xmlは3894成功・3失敗、エラー・スキップ・除外0、終了1。基準3833 IDの欠落0、既存C01のみ失敗。追加64件中62成功。
- python3.12 tests/spec_verification/run_all.py は161/161。Repository sanityは作業側で12項目成功後、13番の配布で未コミットの仕様書を拒否。実ブランチにコミットせず、独立した使い捨て複製で検証対象の17ファイルを写し、検証用Gitオブジェクト 4436db1edc9708503187619788c78f126da8a810 を作成。CIの14項目を実行し全成功。実ブランチの実SHA検証は別途必要。git diff --check成功。

## R4 修正候補と確認条件

1. tests/test_liss_0583_repair_boundary_migration_red.py の guarded_tree で旧pipelineを直接読むため、H03/H04が現行側アクセスを検出。最初の履歴入力を作る箇所だけ historical_input(ROOT, name) を使用する。
2. tests/test_liss_0585_tensor_guard_migration_red.py の copy_guarded_dependencies も同様に historical_input(origin, path) を使う。後継のコピーと0584の検査は維持。部分複製に対してBから再補充しない。0585を比較する0591・0596の固定検査に追加変更が必要なら停止し報告。
3. tests/test_liss_0606_legacy_retirement.py のC01。既存5読取元のうち0604の2件の差分が既存の固定値と不一致。0583の補正も含め、Bと比較してレビュー済みの差分だけを逆変換する。Bの元バイト、現物の変更箇所、任意の追記・欠落拒否を検証。既存READER_INPUTSを維持する。機械的なハッシュ更新、検査削除、対象除外は禁止。

再レビューで通常と予行、誤った取得元、改変・欠落、部分複製、C01の5読取元と動的344 IDを確認する。実際の読取変更差分を照合し受入れ前に報告する。次の担当者は[作業記録](../traces/2026-12-18-liss-0606-legacy-audit.md)と本記録、現行差分を照合する。

## 固定後の検証ファイル

```
a33268a9e9033753014f0f46b5816edac286d0ce061fb4a56df3fb9573946145  tests/liss_0606_history.py
c6737c65fa44eccb7ca6462fc19667463fe5a97ae11fc7d80669fed61e9658a6  tests/liss_0606_retirement_support.py
f84bd4ee2100cebf4b28422e8d296d9250506f57a480a239cd8fe09e96df1fd1  tests/test_liss_0606_history.py
e8730e24ad00e2b4aa4cab0d938b53bdbbffb6a90a2d52f756064e0fca1d110b  tests/test_liss_0606_legacy_retirement.py
1f4d3db25a64bcddb52b7905971f7a34cfc12602e216049038e5156d55c04c68  tests/liss_0593_guard_support.py
6f5a3941c8d2622c03d80c7bff7572fdbfe28f6769f55bb5dbec24406d12cb00  tests/liss_0596_guard_support.py
f56c67ee15603234c06fdd4448f4b761854eea44bbb16ad66d43620a5ef0a0df  tests/liss_0604_ast_support.py
740bac0b8b20e7a52ecf1b12baf40a4bf8540c4950e34052d19941ea469fa94f  tests/liss_0604_history.py
```
