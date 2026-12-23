# LISS-0606 R6 G05・C01補正後のPhase 2 Green

2026-12-21。Feature Path、host / same_context。人間が[補正済み試験の受入れ](2026-12-21-liss-0606-history-r6-g05-c01-phase1-rereview.md)後に通常構成の全blocking再検証を承認。[R6-09・I10](../../specs/legacy-name-retirement.md)の作業ツリー検証は成功。実装・試験は変更せず。旧8件は維持。

## 検証範囲

codex/liss-0606-legacy-retirement-audit、HEAD 1ccb75fd049f0e7223349fa3bd2b3876132b1297 上の未コミット35パス、macOS、Python 3.12.6、pytest 9.0.3。16:24:56–16:37:35 JST。実行前後で受入れ対象14 SHA一致。記録更新前の検証。ローカル証跡 /tmp/g05green.nvaYHhHP の sha、allids、groups.json、run.py、progress、各JUnit、compare.py、smoke.log、review.log、spec.log、sanity.log、fixture-id。

- 重点338/338成功。前回の重点336件とG05・追加対照を照合。AST単独・全不在の隔離C01を含む。参照元など関連25ファイルの一覧は前回と一致。読取元6比較、改変拒否、依存方向、履歴比較、旧8件存在のsmoke成功。G05の6変異と不正な逆変換を拒否。動的import関連14箇所の位置・式を維持。
- リポジトリ直下で python3.12 -B -m pytest --collect-only -q tests/ の後、全IDを58群に分割し python3.12 -B -m pytest -q --tb=short で実行。全群終了0。重点を含め4027/4027成功、失敗・エラー・skip・除外・重複・過不足なし。群ごとの予定IDと実績も一致。単一プロセス通し実行は未実施。
- [前回](2026-12-21-liss-0606-history-r6-reader-phase2.md)の4026件のうち唯一の失敗G05が成功。既存の成功4025件を維持し、C01のG05変更対照1件を追加。新規失敗なし。
- python3.12 -B tests/spec_verification/run_all.py は161/161成功。Repository sanityは差分反映済み専用複製7594b8ec9cc1fac6a25412767733a3799673bffbで14/14成功。両方終了0。このSHAは検証用で作業ブランチのコミットではない。

次はローカルコミットと実SHA全blocking再検証の承認待ち。Phase 3の確定SHAを親とした旧8件の個別・一括不在予行は別工程。削除可否は未判定。削除・配送は未実施。
