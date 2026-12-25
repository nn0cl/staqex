# R2 IBM Quantum Open Plan 接続と実験

2026-12-23。Phase 0補足仕様。2026-12-23に人間が受入れ。[IBM経路選定](../issues/LISS-0515-ibm-quantum-route-selection.md) と[IBM実機計画](../work-plans/WP-0132-ibm-quantum-real-qpu.md)が担当する。[既存選定](../collaboration/reviews/2026-09-10-provider-technology-selection-review.md)と[共通契約](staqex-multi-provider-qpu-execution-contract.md)を参照。

## 公式仕様との差分（2026-12-23）

|項目|確認結果と差分|実環境で残る確認|
|---|---|---|
|SDK|既存の qiskit-ibm-runtime・QiskitRuntimeService・Sampler V2を維持する提案。IBMの現行例は Qiskit 2.6.3系・runtime 0.52系。0.50以降のクライアント側SamplerはExecutorを使用。サーバー側の非推奨経路を前提にした実装・結果回収手順は改訂。候補の依存境界とバージョンはPhase 0受入れで判断する。[Sampler quickstart](https://quantum.cloud.ibm.com/docs/en/ibm-quantum-compute/get-started-with-sampler)・[入力と出力](https://quantum.cloud.ibm.com/docs/en/ibm-quantum-compute/sampler-input-output)|固定バージョンの導入・回収互換性、別プロセスでのジョブ復旧|
|変換と配列|承認済みのOpenQASM 3をHost入力に維持。インポーターには追加パッケージが必要。静的な対応構文に限定して読み込み、選定QPUのTargetに合わせISA回路に変換。右端がビット0となる文字列表現を論理・測定レジスタの対応表から正規化。[QASM 3](https://quantum.cloud.ibm.com/docs/en/qiskit/interoperate-qiskit-qasm3)・[Bit ordering](https://quantum.cloud.ibm.com/docs/en/guides/bit-ordering)|出力実例の読み込み、対応ゲート、配置と結果の往復|
|プランと実行モード|Open Planは us-east、28日ローリングで最大10分相当のRU。jobまたはbatchを利用でき、sessionは利用不可。初版はjob modeに限定し、R4の反復は別ジョブ間の待ち時間を設計に含める。IBMのdry-runをOpen Planの前提にしない。[プラン](https://quantum.cloud.ibm.com/docs/en/ibm-quantum-platform/plans-overview)・[実行モード](https://quantum.cloud.ibm.com/docs/en/ibm-quantum-compute/run-jobs-session)|利用者のOpenインスタンス、候補QPU、実行時間・枠・待ち時間|
|利用残量|インスタンス使用量APIはRUの使用量と割当を扱い、IAMの読取権限が必要。表示秒数やショット数をRU残量とみなさない。[Instances API](https://quantum.cloud.ibm.com/docs/en/api/qiskit-runtime-rest/tags/instances)・[RU移行](https://quantum.cloud.ibm.com/docs/en/guides/migrate-to-resource-units)|同一CRNのプラン確認方法、許可されたアカウントでの取得、予算の上限根拠|

公開文書に基づく確認。アカウント・ライブ機器の挙動は未確認。SDKの厳密な固定値と追加インポーターの採用は、再現環境の候補としてレビューする。Kernel、Semantic IR、公開ポートの設計は既存契約を継承する。

## オフラインのアダプター受入れ案

- 候補パスは `compiler/staqex/adapters/ibm_quantum.py` と `tests/test_ibm_quantum_adapter_red.py`。SDK・認証・実機能力・変換はHostに限定。既存QPUポートで要求と結果を扱い、実験の観測ID、実行ID、元回路・変換後回路の識別、レジスタ対応、実行先、ショット、計数を保持する。非対応ゲート・測定・動的操作は投入前に拒否する。
- Open Planの明示的なインスタンス指定と同一インスタンスの取得証拠を必要とする。機種・割当・残量・実行上限が不明、古い、または不一致なら停止する。有料インスタンスへの選び直しや無断再投入を拒否する。残枠照会は予約を意味しないため、他クライアント消費で拒否されるケースも扱う。
- 申請に使った識別子と受領したジョブIDを保持する。待機・完了・取消・失敗・タイムアウトを区別し、再起動後に未確定の送信を盲目的に繰り返さない。IDを失った場合は確実に照合できるまで保留。クライアント側Sampler経由で別プロセスから回収した結果のビット対応とショット数を検証する。SDK通信の代替は故障試験に使い、配布時の接続証拠は下記を使う。

## 人間が承認する実機パイロット案

独立した実機試験として、BellのZZ・XX、3量子ビットGHZのZZZ・XXX測定、非対称既知ビット列のZ測定の5回路を候補にする。GHZのZZZ測定のビット列から隣接2組のZZ相関を得る。非対称入力は単一の既知ビットを1にし、左右反転を検出。各回路1,024ショット、計5,120を初回上限案とする。投入直前に機器・回路・RU上限を明示承認。予算の根拠が取れなければ保留。

Bellの2相関、GHZの2つのZZ相関とXXX相関、既知列の頻度の6指標を保存する。各指標に範囲に応じたHoeffding区間を使い、Bonferroni補正で同時信頼水準95%。案として各相関の下限0.70、既知列確率の下限0.80を上回ることを公開判定にする。これらは実機パイロットの判定値であり、解析解との完全一致や量子もつれの証明を主張しない。結果を見て閾値を変更したり、成功したジョブだけを抽出したりしない。相関の基底、解析解とローカル対照、実生データ、ジョブID、機種、校正情報の取得可否、使用RU、停止理由を残す。実機で到達した値が閾値を満たさなければ公開を保留し、証拠を保存する。

Phase 0補足仕様は受入れ済み。固定SDKとインポーターの採用判断、実機に関する未確認項目およびPhase 1 Red実行は既存計画に沿って扱う。オフラインアダプターと人間が行うパイロットの実施判断はそれぞれ既存WPの手順に従う。R1とR3のローカル開発は並行して進められる。

## 2026-12-23 追加確認

- 再現検証用の固定版候補は `qiskit==2.6.2`、`qiskit-ibm-runtime==0.52.0`、`qiskit-qasm3-import==0.6.0`。2.6.2／0.52.0は確認時のIBM公式Sampler例、0.6.0はQiskit Ecosystem掲載版。公式ページ間には2.6.3の例もあるため、2.6.2を検証の出発点とする。3つの公開情報を確認した段階で、組み合わせの依存解決・ISA変換・別プロセス回収は未検証。採用の最終判断は隔離環境での検証後。[IBM公式Sampler](https://quantum.cloud.ibm.com/docs/en/ibm-quantum-compute/get-started-with-sampler) · [Runtime配布](https://pypi.org/project/qiskit-ibm-runtime/0.52.0/) · [インポーター](https://qiskit.github.io/ecosystem/pypi/qiskit-qasm3-import/)
- 機器は認証済みの対象インスタンスで `QiskitRuntimeService.backends()` またはCompute resourcesのインスタンスフィルタで確認。公式資料の `ibm_kingston`、`ibm_fez` は識別名の例で、そのOpen Planアカウントで使える証拠にはならない。候補が取得できたら、動作中、3量子ビット以上、GHZに必要な接続、終端測定、対応命令、ショット上限で絞る。[IBM公式の機器確認手順](https://quantum.cloud.ibm.com/docs/en/ibm-quantum-compute/qpu-information)
- 一般枠はus-eastで直近28日につき最大10分相当のRU。残量の確認は対象CRNと同じインスタンスのWorkloads画面、または使用量API。APIでは `quantum-computing.instance-usage.read` が必要。ローカルの標準Qiskit設定ファイルと主要IBM認証環境変数を確認し、この環境から使える設定は見つからなかった。実際の機器、割当、残量、投入上限は未確認。次の確認に必要なのは、ユーザーの対象インスタンスでの認証済み一覧・使用量、またはそれらの共有可能な表示値。秘密鍵の共有は不要。[IBMプラン](https://quantum.cloud.ibm.com/docs/en/ibm-quantum-platform/plans-overview) · [使用量API](https://quantum.cloud.ibm.com/docs/en/api/qiskit-runtime-rest/tags/instances)
