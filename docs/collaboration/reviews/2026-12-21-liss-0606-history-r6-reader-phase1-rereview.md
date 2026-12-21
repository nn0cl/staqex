# LISS-0606 R6 0591・0604読取元固定のPhase 1補正・再レビュー

2026-12-21。Feature Path。人間が[Phase 2で確認した競合](2026-12-21-liss-0606-history-r6-inventory-phase2.md)について試験1件の補正・再実行・再レビューを承認。[仕様I07–I09・A07](../../specs/legacy-name-retirement.md)および[Trace](../traces/2026-12-18-liss-0606-legacy-audit.md)。**補正済みRedの受入れを推奨**。今回の依頼はphase acceptanceのみ。実装再開、削除、コミット、配送を含まない。

## 差分とレビュー

対象は tests/test_liss_0606_legacy_retirement.py のみ。SHA-256 は 43d9c5d6410cf4f9386c18dc673127d08e668903f5a0dadd9b7654c3768ac9d9 から 7e9788c38d034995053ee360f00e0480ff4ac7c4101e2755cd7f0b8284d455f0 へ。ほか13件は不変。runtime-routing.tomlのhost / same_context。担当を切り替え、仕様、試験差分、既存比較、前回の候補、実行証跡を再読した。別コンテキストより独立性は弱い。追加の分離指定なし。

- I07。0591はR5のGit原本、0604は原本と従来のR6確定差分から候補を組み立てる。各直前版と候補のSHA、完全パス、全バイト、差分の一意性を確認。候補だけを直前版に戻す。0604のA07で復元後の全バイト一致を要求し、実物の候補一致も両ファイルで別途要求する。旧世代を通すだけではGreenにならない。
- 対照。別パス、切詰め、追記、改行差、重複、同長置換、部分変更、他方の候補との入替え、削除を検査。読取元と動的参照に関する9定義のASTは変更前と一致。既存のR6→R5→R4照合を維持。copied-root-inventory-isolationを適用し、実装候補を期待値生成に使わず、独立に復元した内容を別複製の候補と全バイト比較した。
- I08・I09。対象14件の実行前後SHA一致。既存332 IDの増減・成否変化なし。テスト追加による製品コード、補助実装、依存方向の変更なし。レビューで新しい阻害指摘なし。

## 実行証跡

codex/liss-0606-legacy-retirement-audit、1ccb75fd049f0e7223349fa3bd2b3876132b1297 上の未コミット候補。macOS、Python 3.12.6、pytest 9.0.3。11:55:05–12:07:50 JST。リポジトリ直下から python3.12 -B -m pytest -q --tb=short で重点336 IDを分割実行。/tmp/r6readers.gxhg4BjR の before、sha、run.py、progress、各JUnit、compare.py、review.py、proposal.xml、adjacent.xml。

- 作業ツリーは325成功・11失敗。既存323成功・9失敗（一覧6、世代比較3）と、新規対照2成功・実物不一致2失敗。skip・準備エラーなし。
- 別の検証用複製で前回の0591・0593・0604候補を使用。11件と関連10件、重複なしで21件成功。作業ツリーの11失敗IDをすべて含む。候補のSHA-256は順に d881d729c87e980fe67ee312330604266b64780ddeecdfc5a93dcff141ece6e9、eede24cda42a2927b92ae89501a4f376470f0dfc5987b63665a1a8a7ed8b8357、e3e08da4b00d77226c59886875e1c1a0ffe74fc2927058e5f78f6552d05131a4。候補は作業ツリーに未適用。
- 全blockingはPhase 2再開後の検証事項。旧8ファイル維持。受入れ後は補助3件の実装再開・全blocking検証の別承認が必要。

## Phase 1 Red 受入れ

2026-12-21、人間が0591・0604読取元固定の補正済み試験と再レビュー結果を承認。受入対象のSHA-256は 7e9788c38d034995053ee360f00e0480ff4ac7c4101e2755cd7f0b8284d455f0。14ファイルのSHA一致を確認。保存JUnit再集計で作業ツリーは325/336成功、残る11 IDは隔離複製の成功21 IDにすべて含まれる。候補の適用と全blocking検証はPhase 2の別承認待ち。旧8件維持。
