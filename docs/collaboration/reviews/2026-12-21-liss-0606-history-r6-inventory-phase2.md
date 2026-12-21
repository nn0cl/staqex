# LISS-0606 R6 I01–I10 Phase 2 Green 検証と補正依頼

2026-12-21。Feature Path、host / same_context。[受入れ済みRed](2026-12-21-liss-0606-history-r6-inventory-phase1-rereview.md)から人間が実装再開と全blockingを承認。[I01–I10](../../specs/legacy-name-retirement.md)のGreen未達。Phase 3・削除・コミット・配送は未実施。

## 作業ツリー

codex/liss-0606-legacy-retirement-audit、1ccb75fd049f0e7223349fa3bd2b3876132b1297 上の未コミット候補。今回の変更は以下の補助3件。旧8件と受入済み試験は不変。既存の履歴処理内で完結させ、約300行の目標を超える補助の分割は今回の14パス外に新規ファイルを増やすため見送った。

- tests/liss_0596_guard_support.py（2345行）。検証済み予行元で欠けたsemantic旧パスのみ、0593の全体形状確認後に同世代の証跡を返す。別の複製は通常の読取を維持。
- tests/liss_0606_history.py（333行）。O07の完全パス、候補SHA、2箇所の一意な逆変換、旧SHAの照合を履歴用の複製に適用。
- tests/liss_0593_guard_support.py（332行）。実ファイル一致を確認後、同じ逆変換を固定比較に適用。新規の逆方向importを避けて既存0596経由とした。

~~~text
a1bd6fd1ace44575b58d1099d1fc2d4d35b0f1c35db30a029912de4745f9d61b  tests/liss_0596_guard_support.py
a710d81759cfffaf3ac71cbbaa91041d55fae472bba1a5518cf467074f866686  tests/liss_0606_history.py
f53573f09947b9ea1df134fe0752cc198ebab4f13533f5b4cdbe717ff0f1a359  tests/liss_0593_guard_support.py
~~~

## 検証

macOS、Python 3.12.6、pytest 9.0.3、リポジトリ直下。ローカル証跡 /tmp/r6i-green.BrOqjREP の sha、allids、run.py、groups.json、progress、各JUnit、compare.py、spec.log、sanity.log。11:39:05–11:52:32 JST。対象14件の実行前後SHA一致。

- 重点332件は323成功・9失敗。前回28失敗のうち19件成功へ移行、他の成功からの後退なし。単独・全不在のC01、O07・F06、独立digest、F09/G07、0596の先行失敗は解消。P10/R06の6件は旧semantic読取を通過し一覧検査で失敗する。
- 全blockingは失敗。python3.12 -B -m pytest --collect-only -q tests/ で収集後、全IDを58群に分割し -m pytest -q --tb=short で実行（重点を含む）。4013成功・9失敗、skip・error・除外なし。失敗群は終了1、成功群は0。前回全体3977 IDと重点の和集合に一致。単一プロセスの通し実行は未実施。
- python3.12 -B tests/spec_verification/run_all.py は161/161。Repository sanityは作業差分を反映した専用複製 b33abc15d382918621dfa05569adf82b88aaf886 で14/14。ブランチのコミットではない。0590/0591/0593/0596/0606 import、0591の6比較、依存方向、O07別パス・欠落・追記・改行・重複対照、差分検査は成功。

## 残り9件と承認事項

1. 0591 production_pathsでAST単独・semantic単独・全不在のP10とR06が失敗。検証済みの不在集合だけ期待値から引く案。0591単体の変更でもC01の読取元集合が不一致。直前版への厳密な逆変換後は集合一致を確認。
2. 0604 historical_bytesでF06の新しい内容が後期版に戻らず、G01、A06、C01 familyが失敗。正確な差分だけを戻す案はA07の旧版全バイト固定と両立しない。
3. 作業ツリーとは別の candidate 複製で両案とF10の0591逆変換を検証。locked2.log は13件中11成功、A07の実物一致とR5比較入口の2失敗。候補差分は同ディレクトリの candidate.patch。未適用。候補の全blockingは未実施。

次に必要な承認はPhase 1補正・再実行・再レビュー。既存14件内の tests/test_liss_0606_legacy_retirement.py だけで、0591と0604の完全パス・候補全バイト・SHAを独立固定し、変異拒否と旧版への一意な逆変換を追加する。従来のR6→R5→R4比較、読取元集合と動的検査の期待値は保持。現行補助のまま候補の不在をRedで確認する。受入れ、実装再開は別判断。
