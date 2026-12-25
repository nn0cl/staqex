# LISS-0607 R1 ローカル量子実験の走査と反復

- 状態はPhase 1 Red R1〜R4補正済みテスト受入れ済み、Phase 2実装済み、履歴検査のPhase 0補足仕様受入れ済み、補正Phase 1 Red H1〜H4受入れ済み、補正Phase 2実装済み、全blocking未通過、追加補正4ファイルの範囲承認済み、J01–J08のPhase 0補足仕様受入れ済み、追加補正Phase 1受入れ済み、Phase 3実施済み、全blocking検証pass（未コミット候補、4,143/4,143）。commit・CIは未実施。2026-12-23に人間がR1受入仕様を承認した。
- 優先度P0、初期・現在L。実装はFeature Path。今の作業ブランチは `codex/wp-0177-experiment-releases`。
- 親は[WP-0177](../work-plans/WP-0177-experiment-releases.md)。[LISS-0035](LISS-0035-hybrid-scientific-workflow.md) のレビュー済みHost反復契約を継承する。LISS-0521のライフサイクルは関連契約。R3 VQEは本件の実測・反復・再現記録に依存する。
- 受入れ対象は[R1受入仕様](../specs/staqex-r1-reproducible-local-iteration.md)。2026-12-23にPhase 1 Redの作成・実行を承認。結果は[実行記録](../collaboration/reviews/2026-12-23-liss-0607-phase1-red.md)。

- [Phase 1 Redテストレビュー](../collaboration/reviews/2026-12-23-liss-0607-phase1-review.md)の判定は受入れ保留。指摘R1–R4のテスト補正・再実行・再レビューが次の対象。

- 2026-12-23 人間がR1–R4のテスト1ファイル補正・再実行・再レビューを承認。[補正と再レビュー](../collaboration/reviews/2026-12-23-liss-0607-phase1-r1-r4-review.md)を完了。同日、人間が補正済みRedを受入れ。

2026-12-23。人間がPhase 2の実装と検証を承認。[R1実装・履歴検査の境界](../collaboration/reviews/2026-12-23-liss-0607-phase2-history-boundary.md)。受入23件、隣接27件、仕様161件成功。履歴検査は未解決のため全体Greenを保留。

- [履歴検査のPhase 0補足設計](../collaboration/reviews/2026-12-23-liss-0607-history-phase0.md)。全4,115件の集計完了。狭いHost入力境界を隔離複製で確認。

## Green後の責務分割レビュー

2026-12-23。人間の指示により、R1と履歴検査の補正が全blockingで通過した後、Phase 3のレビューで今回の変更範囲の分割可否を評価する。[前回の分割方針](../specs/top-ten-responsibility-split.md)と[ソース品質基準](../collaboration/source-code-quality.md)を適用する。約300物理行を目安とし、300行以下でも責務を分けると読みやすくなる箇所を候補にする。一緒に読んだ方が分かりやすい責務はまとめ、目安を超えて保持する場合は実測行数と理由を記録する。

- [Hostのローカル準備](../../compiler/staqex/host.py)で、コンパイル済みソースを再利用する汎用処理とR1専用の終端Z観測への名前付けを別々に理解できるか確認する。[実行の入口](../../compiler/staqex/runtime/evaluation/execution.py)では角度束縛の責務が既存の実行順制御や共通コンテキストに広がっていないか確認する。
- [反復](../../compiler/staqex/local_iteration.py)、[ショットと観測](../../compiler/staqex/local_iteration_sampling.py)、[保存と復旧](../../compiler/staqex/local_iteration_checkpoint.py)の境界を維持し、追加分割で理解に必要な移動先が減るかを評価する。R3が再利用する入出力の境界も確認する。履歴投影の処理はテスト側に保持する。
- Green時点を比較基準として、旧ファイルと移動先の公開・private import、再公開、Hostとサンプルの起動入口、履歴検査・複製の読取先を棚卸しする。分割案では実装本体の行数、変更する利用者、依存方向を示す。観測ID、乱数とショットの対応、停止理由、既存チェックポイントの再開互換性を確認する。
- 分割を行う場合は、同一入力・seedの実行結果、利用者のimportと実行、R1重点・隣接回帰、履歴検査、全blockingをGreen時点と照合する。追加のファイル移動や互換性変更が承認済みの作業範囲を越える場合は、その範囲と影響を示して別判断とする。[検証方針](../collaboration/verification-policy.md)

2026-12-23。[履歴検査の補正Phase 1 Red実行記録](../collaboration/reviews/2026-12-23-liss-0607-history-phase1-red.md)。54件中43件成功、補助未実装による前段停止10件、共有Contextの固定比較失敗1件。

2026-12-23。[履歴検査の補正Phase 1 Redテストレビュー](../collaboration/reviews/2026-12-23-liss-0607-history-phase1-review.md)を実施。受入れ保留、テスト2ファイルのH1〜H4補正承認待ち。

2026-12-23。[履歴検査補正Red H1〜H4再レビュー](../collaboration/reviews/2026-12-23-liss-0607-history-phase1-h1-h4-review.md)を実施。70件中44成功、26失敗。同日、人間が補正済みRedを受入れ。

2026-12-24。人間が履歴補助の実装と全blocking検証を承認。[履歴検査補正 Phase 2の実装・検証結果と追加範囲](../collaboration/reviews/2026-12-24-liss-0607-history-phase2-blockers.md)を記録。受入済みテストのSHA-256は一致。全体Green判定は追加テスト補正後に行う。

2026-12-24。人間がテスト4ファイルの追加補正範囲とPhase 0設計開始を承認。[J01–J08の補足仕様](../collaboration/reviews/2026-12-24-liss-0607-history-four-test-phase0.md)を作成。規模M、Phase 0 acceptance待ち。

人間が[J01–J08のPhase 0 acceptance](../collaboration/reviews/2026-12-24-liss-0607-history-four-test-phase0.md#phase-0受入れとphase-1実行依頼)を承認。対象4ファイルの補正前SHA-256を再照合。次は追加補正Phase 1 Red実行承認。

2026-12-24。[追加補正Phase 1実行記録](../collaboration/reviews/2026-12-24-liss-0607-history-four-test-phase1-red.md)。5ファイル581件成功。J07の自己参照の扱いを含め受入れ待ち。全blockingは未実行。

2026-12-25。人間がPhase 3を承認。[責務分割の評価と全blocking結果](../collaboration/reviews/2026-12-25-liss-0607-phase3-review.md)。`execution.py` の分割は保持の理由とフォローアップを記録。
