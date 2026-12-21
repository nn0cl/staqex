# LISS-0606 R6 読取元補助3件のGreen検証とG05補正依頼

2026-12-21、Feature Path、host / same_context。人間が[補正済みRed受入れ](2026-12-21-liss-0606-history-r6-reader-phase1-rereview.md)後に補助3件の実装・全blocking検証を承認。[A07・I07・I10](../../specs/legacy-name-retirement.md)。既存Red 11件は解消、全体で新規1失敗のためGreen未達。試験、旧8件、製品は変更せず、コミット・配送なし。

## 実装と検証

受入れ記録の候補と全バイト一致。0591は申告元の検証済み欠損だけを期待集合から除き、0593はその正確な変更を履歴比較時に戻す。0604はF06の指定差分だけを直前版に戻して従来の世代比較を行う。各480・347・336行。既存の履歴判定の責務内に限定し、今回の3件外への分割は見送った。

~~~text
e3e08da4b00d77226c59886875e1c1a0ffe74fc2927058e5f78f6552d05131a4  tests/liss_0604_history.py
d881d729c87e980fe67ee312330604266b64780ddeecdfc5a93dcff141ece6e9  tests/liss_0591_guard_support.py
eede24cda42a2927b92ae89501a4f376470f0dfc5987b63665a1a8a7ed8b8357  tests/liss_0593_guard_support.py
~~~

codex/liss-0606-legacy-retirement-audit、1ccb75fd049f0e7223349fa3bd2b3876132b1297 上の未コミット候補。macOS、Python 3.12.6、pytest 9.0.3。12:30:32–12:43:19 JST。証跡 /tmp/r6readgreen.tgp8xfpm の sha、run.py、groups.json、progress、各JUnit、compare.py、consumers、smoke.py、spec.log、sanity.log。実行前後14 SHA一致。

- 重点336/336成功。前回の一覧6、世代比較3、実物照合2の全11件が成功。読取元6比較・改変拒否・逆依存・読取元集約・後期版・旧8件存在のsmoke成功。テスト配下の関連名参照25ファイルを抽出。
- リポジトリ直下で python3.12 -B -m pytest --collect-only -q tests/ 後、全IDを58群に分け -m pytest -q --tb=short で実行。57群が終了0、suite12が終了1。4025成功・1失敗。前回4022 IDと補正後重点336 IDの和集合に一致。skip・error・除外なし。単一プロセス全件および確定SHA検証は未実施。
- python3.12 -B tests/spec_verification/run_all.py は161/161、専用複製 c9ef4230a7e91b424d50ff4ddb99fc30f46473e0 のRepository sanityは14/14、両方終了0。作業ブランチのコミットではない。

## 残る阻害点と次の承認

tests/test_liss_0593_guard_composition_red.py:698 の test_g05_live_generator_and_installed_caller_match_exact_repaired_bytes が単独でも失敗。0591実物のSHA d881d729… と旧9137f807… を直接比較する。生成3世代の照合は成功。実物が独立した受入候補と完全一致し、prior_inventory_readerの逆変換結果が旧版全バイト・SHAと一致することを別途確認。旧定数の上書きは行わない。

次は既存14件内のPhase 1試験2件の補正・再実行・再レビューを依頼する。G05は実物の新候補一致と逆変換後の従来SHA照合を両立させる。tests/test_liss_0606_legacy_retirement.py:213 のC01もG05を含むファイル全体を固定している。完全パス・候補全バイト・SHA・一意な差分のみを確認後に旧入力へ戻し、元の動的参照行と比較値、変異拒否を維持する。G05を重点に追加。受入れと全blocking再検証は別判断。削除は人間の判断まで保留。
