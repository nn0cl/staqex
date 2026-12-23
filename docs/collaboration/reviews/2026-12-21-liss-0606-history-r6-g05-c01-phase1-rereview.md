# LISS-0606 R6 G05・C01 Phase 1補正と再レビュー

2026-12-21、Feature Path。人間が[全blockingで判明したG05とC01](2026-12-21-liss-0606-history-r6-reader-phase2.md)の試験2件の補正・再実行・再レビューを承認。[仕様A07・I07・I09](../../specs/legacy-name-retirement.md)、[Trace](../traces/2026-12-18-liss-0606-legacy-audit.md)。**再レビューで阻害指摘なし。補正済み試験の受入れを推奨**。人間への判断依頼はPhase 1 acceptanceのみ。全blocking再検証、コミット、削除、配送は含まない。

## 受入れ対象と確認

~~~text
93b1abe2d400608c1d150942c61d47bf0ec336295e22ed64bde36987c583d6ad  tests/test_liss_0593_guard_composition_red.py
676b3ff97e988a9e5118db0e8b9f8d0158ca2930531e6a3aa0753681d1593a83  tests/test_liss_0606_legacy_retirement.py
~~~

- G05は0591の現行SHAを独立固定し、prior_inventory_readerで変更を戻した上で旧SHAも照合。既存の生成各世代の比較と固定値は維持。専用入力で正例、旧版への差し戻し、追記、改行差、切詰め、重複、同長置換、逆変換なしを確認。原本の6変異は696行、逆変換なしは698行で拒否。
- C01はG05の完全パス、変更後SHA、一意な4行差分、直前SHAを要求し、既存のR6_DYNAMICへ渡す。実ファイルからの復元は保存した補正前の全バイトと一致。動的import関連14呼出の位置と式、C01の固定5定義も一致。既存の変異対照に対象パス1件を追加した。
- runtime-routing.tomlのhost / same_context。別コンテキストより独立性は弱い。役割を切り替え、仕様、変更2件、前回の失敗、実行証跡を再読。copied-root-inventory-isolationに沿って保存した旧入力とIDを独立照合。補助実装、製品、旧8ファイル不変。構造・依存方向の変更なし。

## 再実行

codex/liss-0606-legacy-retirement-audit、1ccb75fd049f0e7223349fa3bd2b3876132b1297 上の未コミット候補。macOS、Python 3.12.6、pytest 9.0.3。/tmp/r6g05.GEyrFA1n の start、end、sha、pre.xml、run.py、progress、各JUnit、compare.py、review.py、review.log。リポジトリ直下で python3.12 -B -m pytest -q --tb=short を使用。先行9件成功。重点は前回336件にG05と新規C01変異対照を加え338/338成功。全群終了0。ID重複・欠落・skip・errorなし。実行前後14 SHA一致。前回の全件で唯一失敗したG05を解消。全blockingは補正後未実施。次は受入れ後のPhase 2全blocking再検証判断。旧名削除の判断は保留。

## Phase 1 受入れ

2026-12-21、人間が上記SHA-256のG05・C01補正済み試験2件と再レビュー結果を承認。14ファイルのSHA一致を確認。保存済みJUnitを再集計し、既存336件とG05・追加対照の計338件が全件成功、IDの過不足なし。補正後の全blocking再検証は未実施。Phase 2再開は別承認待ち。旧8件は維持。
