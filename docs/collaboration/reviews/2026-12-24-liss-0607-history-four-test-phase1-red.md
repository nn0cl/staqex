# LISS-0607 追加補正 Phase 1 実行記録(テスト4ファイル)

2026-12-24。[J01–J08 補足仕様](2026-12-24-liss-0607-history-four-test-phase0.md)に基づく Phase 1 実行。作業は Codex(GPT-6 Luna、GPT-6.2 Sol)が開始し、利用上限で停止した後に Claude Sonnet 5.6 が引き継いだ。レビュー方式は same_context。状態は**受入れ済み**(下記)。

## 対象と固定値

ブランチ `codex/wp-0177-experiment-releases`、HEAD `f10f9dfd719b39cb3eca34fbb1e4c80f413ff488`、未コミット候補。macOS arm64、Python 3.12.6。

```text
9d7605dc822524f7a32f7135ca1433d39d3999fe3af12a755bf7de1f165fbdbe  tests/test_liss_0607_history_boundary_red.py
a6e6ae5c193a1dae77335be9ff120be8862d062390a2696aced1d868625380d2  tests/test_liss_0593_guard_composition_red.py
c24cee9b8e03421458400c1534b406f63cddddc9ee9c61386c1d5a1f76b5cf70  tests/test_liss_0606_legacy_retirement.py
e0d9bf76f96431c622f8e9a82f3c42f79f56145e3620f36d081a17f444cb9a5e  tests/test_liss_0606_history.py
```

## 結果

上記4ファイルと `tests/test_liss_0607_local_iteration_red.py` を一括実行し、581件成功、失敗0、エラー0(1時間22分)。実装が先に存在するため、この時点で Red は残っていない。

## 引継ぎ後の補正

|対象|停止していた箇所|補正|
|---|---|---|
|0593 G01、R6-A06|引継ぎ前の補正で固定先頭部分の照合が不一致|レビュー対象の追加行を含む厳密一致に更新。固定 SHA と負例は維持|
|0593 G03(2件)|段階複製に R1 履歴補助と依存ファイルがない|G03 の複製にだけ2ファイルを配置。補正前から失敗していた|
|0606 R6-I07|0591 の R1 差分を戻さず旧版と比較|固定した差分を戻してから比較。補正前から失敗していた|
|0606 C01|0593 の追加差分が未登録|`R1_READER_EDITS` に同じ差分を追記|
|0606 保護親|旧複製の準備で R1 の変更3パスを拒否|R1 がある作業ツリーでは、旧複製の入力を公開版の bytes にする。R1 がない複製は元の経路|

## 受入れ判断が必要な点

J07 は現行と公開版のテスト差分を「各集合と bytes」で検証する。`tests/test_liss_0606_history.py` は自分自身の SHA を固定できないため、このファイルは集合の一致だけを検査し、bytes は本記録の SHA で固定している。この扱いを J07 の範囲内として受け入れるかは人間の判断。

## 未実施・残る確認

- `released_rehearsal_inputs` 専用の負例テストは追加していない。
- ヘルパー3件(0593、0596、0605)の固定値は現行候補の bytes から取得した。レビューで差分を確認する必要がある。
- 全 blocking(CI 相当の検査、`pytest tests/`、`spec_verification`、配布検証)は未実行。

## 受入れと全 blocking 検証の承認

2026-12-24。人間が追加補正 Phase 1 を「受け入れて全検証へ」と承認。J07 の自己参照の扱い(`tests/test_liss_0606_history.py` の bytes は本記録の SHA で固定)を含む。次は固定候補に対する全 blocking 検証。コミット、配送は承認範囲外。
