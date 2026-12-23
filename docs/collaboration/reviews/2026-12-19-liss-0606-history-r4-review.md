# LISS-0606 履歴検査 Phase 1 R4 再レビュー

2026-12-19、Feature Path、host / same_context。独立レビューより隔離が弱い。[人間が承認したR4](2026-12-19-liss-0606-history-phase2-r4-request.md)の3ファイルに限った読取補正・再実行・再レビュー。**一括受入れは保留。** 補助実装・削除・コミット・配送は未承認。基準 5faaec8c52b130a9619ef12736d4cf12027bae82、codex/liss-0606-legacy-retirement-audit の未コミット作業ツリー。Python 3.12、リポジトリ直下。

## 再読した範囲と判定

[仕様H03/H04/H08](../../specs/legacy-name-retirement.md)、[Phase 0対象一覧](2026-12-18-liss-0606-history-phase0.md)、R4依頼、下記実差分、0584 F05、0591・0593・0596の履歴比較、0604と0606の履歴入力、作業トレース、runtime-routingと実行結果を照合した。コピー元と検証先を独立させる既存教訓を適用。

- 0583 guarded_tree、0585 copy_guarded_dependencies は各1か所の初回コピー読取とローカルimportのみ変更。Bから取得したこと、コピー後の追記拒否までは両方成功。現行側への誤った差替えも両方検出。複製後にファイルを消すと0604 historical_bytesから0606 historical_inputへ再入し、申告したルートと複製先の不一致でInvalidRehearsal。期待するFileNotFoundErrorに到達しない。同じ複製を申告なしで再確認すると正しいパスのFileNotFoundError。許可の解除や例外条件の緩和は本体に入れていない。
- C01は成功。5件中、0583・0604のAST・0604履歴補助の全バイトをSHA-256で限定し、合致時だけBの対応Gitオブジェクトに戻して既存READER_INPUTSを照合。他2件と動的入力は現物のまま。判定対象の追記・末尾欠落・削除の5×3対照を全件拒否。動的344 ID、31ファイル79箇所の検査を維持。
- 0591 P10・0592 R06は新たに失敗。0591の6ファイル中、0585だけが拒否された。独立した対照でBの0585は0591と0596 carrier-04の双方が受理し、R4の内容は双方が拒否した。0596の直接対照はpytest失敗件数に加算していない。依頼書の停止条件に従い範囲外の検査は変更しなかった。

## 実行結果

python3.12 -m pytest により、前回の110 IDは107成功・3失敗。重点5件は3成功・2失敗。0583/0585、0591 P10とB04/B05、0592 R06、0593 F10、0596 carrierの選択実行は68成功・2失敗（対象外120件）。重複IDの合否は一致。合計174 IDで170成功・4失敗。前回全件結果との比較でC01が改善、2件継続、2件新規失敗。全blockingは今回の対象外。ローカル一時証跡 /private/tmp/h606r4.Ex6RdFMD の combined.xml、quick.xml、inherited.xml、controls.log、wrong_source.log。

## 次の判断

Phase 0 R5の範囲・設計開始を依頼。対象は既存候補の tests/liss_0606_history.py（予行元と複製先の区別）、tests/liss_0591_guard_support.py、tests/liss_0593_guard_support.py、tests/liss_0596_guard_support.py（0585の完全一致差分の復元経路）、必要時のC01照合と関連テスト。まず最少変更箇所を確定する。直接の予行申告違反は厳格に拒否し、複製後の欠落を補わない。承認したコピー変更以外は拒否し、Bのハッシュと確認パスを維持する。設計承認ではテスト修正・実装・旧8件の削除を許可しない。

## R4差分のSHA-256

- tests/test_liss_0583_repair_boundary_migration_red.py  72f585c323f4284ca5b7aeff1573d31707aefc79275e94fc80863c27540e2d82
- tests/test_liss_0585_tensor_guard_migration_red.py  5e9aeedb41e7379252e4eeca9775e0e6f6300d36ace0fdf1f8ff6f6a5e331765
- tests/test_liss_0606_legacy_retirement.py  b2ef381be43a6170ed10cf57dcba785d617657ce396e81b88ac941276d70783b
