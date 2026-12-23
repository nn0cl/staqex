# LISS-0606 R6 レビュー後の補足設計

2026-12-20、Feature Path、host / same_context。人間が[レビュー指摘](2026-12-20-liss-0606-history-r6-phase1-review.md)を一括で扱う範囲と補足設計開始を承認。[A01–A08](../../specs/legacy-name-retirement.md)と最大11ファイルの修復方針を同日、人間が受入れ。Phase 1補正実行、再レビュー、受入れ、Phase 2実装はそれぞれ別判断。旧8件・製品・CI・固定資料を変更しない。

## 上限と担当

[当初設計](2026-12-20-liss-0606-history-r6-phase0.md)の10件を継承し、tests/ 内の既存11件を上限とする。前回の7試験ファイルのSHAはレビュー時と一致した。新規ファイルや追加の比較元が必要な場合は再判断する。

- Phase 1補正候補は test_liss_0606_history.py（A01–A05、A08）、test_liss_0606_legacy_retirement.py（A06–A07）、test_liss_0593_guard_composition_red.py（A06）。承認済み上限内の test_liss_0592_guard_migration_red.py、test_liss_0593_pure_families_red.py、test_liss_0596_residual_body_split_red.py、test_liss_0604_legacy_migration.py は現在の入力準備を維持する。
- Phase 2候補は liss_0606_history.py、liss_0606_retirement_support.py、liss_0596_guard_support.py と追加の liss_0604_history.py。追加分は履歴比較対象の列挙と過去版への変換に限定する。0591と0593の補助本体は変更対象外。

## 検査の独立性

保護元の実パス、共通ディレクトリ、事前確定SHA、許可集合を複製前に固定。複製後にroot/headを加え、複製外に保持する。別保護元の対照には同じコミットを持つ別の実リポジトリを用い、hostとcommonを同時に置換する。片方だけの変更では検出できない参照先の誤りを検出する。拒否理由と対象は、保護元不一致なら保護元、親移動なら事前SHA、対象外ルートなら対象パスなど、各負例で期待する組を入力側で固定する。未実装時の包括的拒否で後続の独立試験を止めない。

copied-root-inventory-isolationの教訓を適用する。R5実SHA 1ccb75fd049f0e7223349fa3bd2b3876132b1297 の3,910件のJUnitから、0591、0592、0593 pure、F09、G07、0596 C09、0604、0606 C01の順に8、4、3、2、2、4、3、1件。各構成27件。classnameとパラメータ付きnameを二重コロンで結合し、全27件を辞書順に並べ、末尾改行なしのLF区切りUTF-8としたSHA-256は 10738ef8b5708e56c9fc66b748e5b6ca2ae377e4348e22c53ff1c08b5f4eb321。Phase 1で独立の期待IDを既存テスト内に明記し、この値と照合する。実行環境の一時ログには依存しない。

## 固定比較の移行順

1. 0592の候補fc7805027e4dは0604のoriginalと0591 carrier_afterが一致する4524a168dc8eへ戻す。0593 historical_carrier_bytesとG07の履歴準備はともに0604のTESTSを参照する。追加による他の順序・入力の変化がないことも検査する。
2. 0593 pureの候補5d914e016f32はR5の792206621aabを経て後期版a457c1213e12へ戻す。0604 originalの07573cc0ac9dを使うと比較世代が変わる。G01の先頭231行の現在値5bcad6bf8a56と既存値4366338f72aaの差は既存7件とは別に扱う。承認差分をテスト内で一意に逆変換し、比較処理自体を含む全ファイルの自己ハッシュを避ける。全ファイルは別ファイルのC01で固定する。
3. 追加補助のR5 SHA-256は 70b1d431cb8585953784b2527c16cdda6241cbc52a9807a96fdbf08d785ba9f3。Phase 1でこれを起点に候補差分と変異対照を独立に用意し、補助本体には書かない。R5の固定比較へ渡す前にR6候補だけを逆変換する。短縮値は説明用で、実検査では完全パスと全バイトを照合する。

今回の証拠は原本・差分・既存JUnitの照合。再実行や修復成功の証明は含まない。次はPhase 1 Red補正の実行判断。
