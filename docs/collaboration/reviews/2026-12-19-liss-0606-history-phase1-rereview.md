# LISS-0606 履歴検査一括移行 Phase 1 Red 再レビュー

2026-12-19　R1–R3対応済み。修正済み試験の受入れを推奨。人間の承認は試験3ファイルの補正、再実行、再レビューまで。受入れ後もPhase 2・削除・コミットは別判断。

[前回指摘](2026-12-19-liss-0606-history-phase1-review.md)・[H01–H12](../../specs/legacy-name-retirement.md)・[初回実行](2026-12-18-liss-0606-history-phase1-red.md)、下記3ファイル、0583/0584/0585の入口と0604/0605の履歴変換、runtime-routing、readiness、process-lessons-log、再実行結果を確認。host / same_context、指定モデルなし。独立レビューより隔離は弱い。既存の一覧独立性の教訓をR1に適用。

- R1 対応。Bをgit archiveで展開し、Bのaudit_dynamicの選択部分とcollect-onlyから31ファイル344 IDを独立取得。ソートしたJSONのSHA-256を固定。収集、setup、call、teardownで比較。C01正常通過。前回のF10選択解除は343成功・1除外でC01が該当IDを報告し失敗。単独対照でも欠落、同数置換、重複、call未完走を拒否。79箇所のH08照合も維持。ID照合で意味の同一性までは証明できないため今後の変更も差分レビューする。
- R2 対応。0585を[0585]と[0583]にパラメータ化。両入口で現行読み取りを検出。Bの生バイトと0584が検査する過去版への変換を区別。単独対照で実Git取得、正常コピー、改変と欠落の検知を確認。現行ROOTへの差替えと無関係なAssertionErrorは拒否。観測方法は対象rootをcwdにしたsubprocess.check_outputのgit show B:pathに限定。他のGit取得方式は同等性の再確認を要する。
- R3 対応。理由と対象を対で固定。実在する別SHA、未追跡代替、別ルート・子への漏れ、再検証を追加。誤った理由の例外を拒否。同じ浅い複製で親を取得しHEADを保持できることを独立確認。実際の正常予行と後続の変異検査はGreenで完走を要する。

基準5faaec8c52b130a9619ef12736d4cf12027bae82、未コミット、macOS / Python 3.12.6 / pytest 9.0.3。python3.12 -m pytest -q --tb=line で履歴試験全件と前回既存46 ID。110件中履歴26成功・38想定Red、既存46成功、エラー・スキップなし。前回と共通104 IDの合否一致。5件純増。実行中に復元後ハッシュと子ルート退避を調整し、該当3件を再実行して同じRedを確認。全blocking未実施。旧8件は維持。履歴試験299行。既存長大ファイルはC01の観測接続のみ。ローカル一時証跡 /private/tmp/review606h.jYYWVfLk の rerun.xml、final3.xml、reject.log、probe.log。

## 受入れ対象 SHA-256

- tests/liss_0606_history.py 結果 385b1b1ba5c9479a0303851152ce8c0666573a670c3eb5ec2f63d901f4bfa7bf
- tests/test_liss_0606_history.py 結果 f84bd4ee2100cebf4b28422e8d296d9250506f57a480a239cd8fe09e96df1fd1
- tests/test_liss_0606_legacy_retirement.py 結果 e8730e24ad00e2b4aa4cab0d938b53bdbbffb6a90a2d52f756064e0fca1d110b
