# LISS-0606 Phase 2 残存依存調査と判定依頼

## 現在地と承認範囲

人間が残存調査・対象確定・Phase 2実装を承認。Feature Path、codex/liss-0606-legacy-retirement-audit、fc468cbf2431bd2264d27ca31fb03c54b23fee24 + [再レビュー](2026-12-18-liss-0606-phase1-rereview.md)の3ファイル。SHA-256は全件一致。host実行、same_context確認。委任・バッチなし。

## 移行対象

C01の現行Python候補は製品側0件。再レビューの14パスはすべてtests配下。以下の番号は同表のテストを示す。

|対象|移行内容と残す検査|
|---|---|
|finite_binder_compatibility_facade|finite_binderとbinder_loweringのprivate 4関数を同一性比較|
|0445、0582|scientific_semantic.assemblyの呼出回数・順序と例外同一性を保持。旧import表は基準版で検査|
|0591、0592 boundary・serialization、0594|生成コードを含めpipelineのParser、ParseError、check_unitarityへ。実行入口・例外型・検査関数との同一性を保持|
|0593 pure_families、0604 legacy_migration|現行定義の検査を維持。旧名での復元は固定版の独立プロセスへ隔離。保存3件、332定義・6実体を保持|
|0590・0591 guard_support、0583 repair_boundary_migration、0604 ast_support・history|旧ファイルのパス・バイト照合と現行構成検査を分離。履歴ハッシュを維持し欠落・変更・余分なファイルを拒否|

現行環境でassemblyと旧モジュール、Parserとcompilation.entrypoints.Parser、ParseErrorと旧例外、check_unitarityとcompilation.analysis.check_unitarity、binderの4関数の同一性を確認。これは移行先の照合で、移行完了の証明ではない。

## 実行結果

macOS、CPython 3.12.6、pytest 9.0.3。作業ツリーで python3.12 -m pytest -q tests/test_liss_0606_legacy_retirement.py は27成功、test_c01_no_remaining_current_consumers のみ失敗。全blocking未実施。

同じHEADに受入れ済み3ファイルを重ねた複製で、下記の計測を別々の新規プロセスで実施。動的参照だけの26ファイルは65箇所を全て観測。通常184成功、旧名禁止184成功。記録は完全一致し、禁止対象の要求ゼロ。記録には定数による呼出し、失敗し得る探索も含む。別途14件中の混在5ファイルは14箇所を全て観測し194成功、旧8名すべての要求あり。禁止は親プロセス限定。固定入力以外・別プロセス・外部利用は未確定。

## 判断依頼と引継ぎ

[承認規則](../ai-human-scheme.md)によりPhase 2で受入済みテストを変更できない。C01は動的な引数が残れば一律失敗する。製品の変更だけでは解消できない。

- [ ] 範囲追加・Phase 1補正実行と再レビューを承認する。対象は上記14パスと0606の試験・補助2件。26件を一律除外せず、入力集合・呼出元・解決先を照合。未知入力、未観測箇所、旧名混入、履歴改変が失敗する対照を追加する。
- [ ] 補正後の受入れは別途行う。補正中の製品実装、旧8ファイル削除、配送は含めない。

変更は本記録・Issue・specの状態・WP-0176・trace。次は上記判断後に試験を補正し、重点・継承試験と差分を再レビューする。旧名の未使用判定、Phase 3予行、削除判断は未実施。

## 計測の再現

複製ルートから下記を外部ファイルとして python3.12 -IB で実行。通常時はguardの挿入と末尾のattempts検査を外す。混在群は通常時の抽出条件を len(t.python_references(p,src)) < 2 に変更。各回の出力は別保存する。

```python
import ast, importlib, json, sys, runpy, subprocess
from pathlib import Path
from collections import defaultdict
root=Path.cwd()
sys.path.insert(0,str(root))
from tests import test_liss_0606_legacy_retirement as t
assert not (set(sys.modules) & t.support.RETIRED)
guard=t.support.DenyOld()
sys.meta_path.insert(0,guard)
sites=defaultdict(set)
for p in t.git("ls-files","--cached","--others","--exclude-standard","*.py").decode().splitlines():
    src=Path(p).read_text()
    if t.python_references(p,src)!={'unresolved'}:continue
    for n in ast.walk(ast.parse(src)):
        if isinstance(n,ast.Call) and ast.unparse(n.func).split('.')[-1] in ('import_module','__import__') and n.args and t.support.static_text(n.args[0]) is None:
            sites[p].add(n.lineno)
print(len(sites),sum(map(len,sites.values())),flush=True)
events=defaultdict(set)
orig=importlib.import_module
def observe(name,package=None):
    f=sys._getframe(1)
    file=f.f_code.co_filename.removeprefix(str(root)+'/')
    key=file+':'+str(f.f_lineno)
    if file in sites:
        events[key].add(name)
    return orig(name,package)
importlib.import_module=observe
from tests import test_liss_0605_responsibilities as snapshot
snapshot.snapshot(list(snapshot.OWNERS))
capture=runpy.run_path('scripts/capture-refactor-baseline.py')
baseline=capture['build_baseline'](root,root/'tests/fixtures/liss_0543/baseline-cases.toml')
assert baseline==json.loads(Path('docs/testing/refactor-baseline.json').read_text())
import pytest
args=[]
for path in sites:
    if not path.startswith('tests/'): continue
    if '0593_guard' in path:
        args.append(path+'::test_f09_actual_unmodified_reader_accepts_future_shape')
    elif '0596_residual' in path:
        args.extend(path+'::'+test for test in ['test_c10_public_exports_and_private_facade_aliases_are_exact','test_operator_helper_owners_preserve_original_imports','test_six_owner_exports_and_projection'])
    else: args.append(path)
rc=pytest.main(['-q','--tb=short',*args])
missing=[f'{p}:{i}' for p in sites for i in sites[p] if not events[f'{p}:{i}']]
print('missing',missing)
print('legacy',set().union(*events.values()) & t.support.RETIRED)
Path('../events.json').write_text(json.dumps({k:sorted(v) for k,v in sorted(events.items())},indent=2))
print("attempts",guard.attempts)
assert not guard.attempts
sys.exit(rc)
```
