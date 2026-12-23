# LISS-0606 Phase 1 Red レビューと既存一覧の移行設計

## 判定

**修正後に再レビュー。** 人間が承認したのはC案のPhase 0、新規2件のRed実行、今回のレビューと移行設計。Redの受入れ、既存検査の編集、実装、削除は未承認。Feature Path、host、same_context。独立した別コンテキストによる検査ではない。新規2件は432行（215行と217行）。ルーティング設定は同一コンテキストで、追加の分離条件は未設定。

[仕様 C01–C08](../../specs/legacy-name-retirement.md)・[Issue](../../issues/LISS-0606-legacy-retirement-audit.md)・[経緯](../traces/2026-12-18-liss-0606-legacy-audit.md)を照合した。再読対象は以下の2件と、0591のhistorical_test_paths、0593のnew_test_paths、0596のNEW_TESTS、0591 B08・0592 R06の検査。

- [新規試験](../../../tests/test_liss_0606_legacy_retirement.py) SHA-256 516b2578528fa247191a595c5597fd5bac7e86388c2c8b6dd00b87b6a756b1b2
- [専用補助](../../../tests/liss_0606_retirement_support.py) SHA-256 d2aa3aa722f3d9d00e4982f393f6952f7ea90b29824159da417cd7a11ef06241

## 観測と処置

1. **R1 判定の見逃し・過検出（C01・C06）**　python_references に渡すと、分割した文字列による `importlib.import_module("compiler.staqex."+"pipeline_"+"legacy")` と生成コード `program="from compiler.staqex.scientific_semantic import legacy"` は空集合。単なる `note="pipeline_legacy"` はliteralで、現在の合否判定は全Python参照を一律に失敗させる。非Pythonの候補も分類後に合否へ反映されない。15件の内訳は静的5、動的候補3、文字列のみ7。15件全部が稼働中の利用者とは確定していない。
   - 修正案は定数連結と生成されるimportの構文を実行せず解析する。直接・間接・モック・実際に旧パスを読む検査と、固定版だけの証拠・説明を分離する。分類不能は根拠付きで保留し、未使用としない。上記3例、実行用設定の旧名、未知の動的名、履歴専用の複製に現行側の参照を混ぜた例を対照にする。ファイル単位の無条件除外は禁止。
2. **R2 過大な固定範囲（C06）**　source_files と check_successors は旧8件を除いた compiler/staqex の378 Pythonファイルすべてを基準とバイト比較している。将来の無関係な編集も失敗する。旧8パスに実装を戻してもこの比較では検出できない。
   - 修正案は[移行台帳](2026-12-17-liss-0604-post-migration.md)から後継と関連入口を列挙し、0605分割後の基準と照合する。後継の欠落・改変・予期しない追加は管理対象の複製で厳密に拒否する。旧8件は存在中の内容を確認し、削除承認前の欠落を許さない。単独・一括不在はC07専用の複製に限定。無関係な既存ファイルだけを変更する対照を追加し、旧来の全体検査はそのまま維持する。
3. **R3 構成検査（C01・C06）**　下記の移行案を適用し、R06を再実行する。既存の失敗を想定Redに含めない。
4. **C02–C05**　正逆順の新規プロセス、旧名の拒否対照、QASM・実行・whenフォールバック、呼出順、例外、現行保存、旧版試料の検査は成功。旧試料は699ee028とfc468cbfの固定複製だけで処理。現在の製品で旧名の復元成功を必須にしていない。これらの条件を維持する。外部利用と削除判断は対象外。

## 構成検査の移行設計（未適用）

旧684件に既存の追加分を足した期待集合754件に対し、実ファイルは756件。欠落0、余分なものは本票冒頭の2件のみ。0591 B08は合成した一覧で確認し、0592 R06はGitの追跡・未追跡一覧を直接確認する。前者だけでは実ファイルとの差を検出できない。

- 既存ファイルで変更を提案するのは [tests/liss_0596_guard_support.py](../../../tests/liss_0596_guard_support.py) の NEW_TESTS だけ。0605と同じ場所に上記2パスを明記し、7件を9件にする。0593 new_test_paths がこの集合を取り込み、0591 historical_test_paths が旧集合の包含と追加集合の完全一致を確認する。0593の複製処理、0594の一覧検査も同じ集合を利用する。
- 既存の判定、旧684件、固定試料、ハッシュ、テストIDを変更しない。自動列挙や件数だけの一致で許可しない。切戻しは追加2パスの登録と専用試験を一体で扱う。
- 新規試験側で、固定基準の754件に承認された2パスだけを加えた期待集合と照合する。実際の一覧で成功、片方ずつ欠落、旧項目欠落、余分な1件、件数を保った置換では失敗すること。B08、R06、0593 G03/G07、0594と関連回帰を再実行する。不整合が残れば編集範囲を自動拡張しない。

## 再検証と次の判断

2026-12-18、macOS 27.2.1 arm64、CPython 3.12.6、pytest 9.0.3。リポジトリルートで python3.12 -m pytest -q --tb=short に以下を指定。除外なし。詳細は一時ログ /tmp/review606.log。

- 新規試験全件。23成功、1失敗（test_c01_no_remaining_current_consumers）。失敗は目的に沿うが、R1のため未移行数の確定に使えない。
- test_b08_closed_new_test_inventory_rejects_extra_or_missing_paths は成功。test_r06_only_two_reviewed_carrier_substitutions_and_old_tests_unchanged は unexpected/missing new test path で失敗。計24成功・2失敗、終了1。履歴付きクリーン複製fc468cbfの既存2件は両方成功、終了0。全blocking未実施。
- 次の判断はR1–R3の範囲追加とPhase 1修正実行。新規2件と既存1件の一覧だけ。修正後のテストレビュー・受入れが必要。Phase 2、除外登録、製品変更、旧名ファイル削除を含まない。
