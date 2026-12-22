# LISS-0606 R8 Phase 2 Green

2026-12-22 17:53–18:23 JST。Feature Path、host実装、レビュー設定 same_context。人間が[Red受入れ](2026-12-22-liss-0606-history-r8-phase1-r1-r3-review.md)後に[仕様 R8-01–10](../../specs/legacy-name-retirement.md)の補助2件の実装・全blocking検証を承認。R8-11の廃止判断は未実施。[作業記録](../traces/2026-12-18-liss-0606-legacy-audit.md)。

## 実装と境界

- tests/liss_0606_history.py は明示申告を優先し、申告なしでは実行元のGitルートだけで宣言の固定SHA-256、HEAD、index、現物を照合する。正規の廃止後だけ旧8件の履歴読取りを既存の固定B経路に委ねる。別rootとコピーは継承しない。
- tests/liss_0606_retirement_support.py は旧モジュールと同名パッケージの復帰をGitと物理パスで拒否。後継の固定比較を保持。各400行・342行は履歴の権限判定と廃止対象の集合検査を既存の担当に収めるための例外。新規ファイル、公開API、製品変更なし。
- 受入済みテスト2件は変更なし。検証時SHA-256は次の通り。

    485af0e8246d6735057d6fcca62c7ebc5ede79a65254bb9a54154372fe6423aa  tests/liss_0606_history.py
    71675087835cbe68e9d26b845653ed7358ca8c8499de93a14ad3fa3d21c6f480  tests/liss_0606_retirement_support.py
    c30b79a01a9133e042fc757fba05b1cf6ce057bb9bb2f965e462dc035d0869b5  tests/test_liss_0606_history.py
    716f4aca542bc626d6a5b488ee744330b986495978460b6498b811d8f04e15f1  tests/test_liss_0606_legacy_retirement.py

## 検証

macOS arm64、Python 3.12.6、pytest 9.0.3。廃止前は作業ツリー 72475fac3b5f8eba0d693e97213717cab942995a ＋未コミット差分。廃止後は同基準に上記4件を反映した隔離親 c8d1783499547fa44fb5c50097e988a36d838d34 から旧8件を除き宣言を加えた 0987bd73cc4c2bf3598f77923b86edd087ee9ddf。いずれも各ルートで予行変数なし。実作業ブランチでのコミット後検証は未実施。

|検査|廃止前|隔離廃止後|
|---|---|---|
|重点（R8 50件を含む）|403/403|403/403|
|隣接|41/41|41/41|
|全 pytest（上記を含む）|4092/4092|4092/4092|
|仕様|161/161|161/161|
|Repository sanity（文書を含む隔離複製）|14/14|14/14|

python3.12 -B -m pytest -q --tb=short で各62群すべて終了0。JUnitをR7の4042件とR8の50件の和集合と照合。失敗・準備エラー・skip・重複・除外は各0。Redの判定差31件、前段停止11件は解消。隔離の既存49件も49成功（前回14失敗・O09準備エラー2件）。別集計の明示予行4成功、無申告の全欠落はC06が指定の旧ASTパスで拒否（期待した終了1）。0591・0593・0604の読取元、6 carrier、改変対照、固定digest、旧8件の有無を両構成で別途確認。ソース・配布物の起動検査も通過。

python3.12 -B tests/spec_verification/run_all.py は双方終了0。CIのsanity 14手順は廃止後複製で成功。廃止前作業ツリーは未コミット仕様書で配布手順が停止（終了1）。検査を変更せず、検証時の文書を含めて隔離複製した廃止前 55a3a1c0aa84276093252382064e199b448624c6、廃止後 9b5c09f2ca4aea67da051c3f0883a80f11213d28 で全手順を再実行し双方終了0。記録追記は検証後。ローカル一時証跡 /private/tmp/r8green.VjWQWRHS の pre・post 各 run.log、groups.json、JUnit XML、spec.log、clean-sanity.log、status.py、heads.json。

人間がR8のローカルコミットと実SHAでの全blocking再検証を承認。Phase 3の申告付き全9構成、M08/H12再棚卸し、実際の宣言配置・旧8件削除、配送は含めない。
