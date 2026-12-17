---
name: resume-truth-seeker
description: Resume an interrupted Truth Seeker investigation from an existing run. Use when the user invokes /resume-truth-seeker, reports a rate limit or interruption, or asks to continue a paused Truth Seeker run.
---

# Resume Truth Seeker

## User contract

既存の調査だけを再開する。新しいrunを作成しない。
中断時の `progress.json`、タスク状態、成功済みgenerationを再利用し、完了済みタスクを再調査しない。
レートリミットや外部制約が解消していない間は、進捗を保持したまま安全に中断する。

調査を完走した場合のみ、通常の `/truth-seeker` と同じ品質検証とレンダーを行い、一枚のPDFとExplorer HTMLを正式成果物として扱う。
調査内容を推測で補完せず、実際に確認できた事実、出典、検査だけを完了扱いにする。

## Working location

- リポジトリ直下で作業する。
- 既存runはリポジトリ内の `runs/` にある。
- Pythonの再開機能は再利用する: `truth_seeker/store.py` の `resume()` と `python -m truth_seeker resume <run_dir>`。
- Pythonはrun、generation、タスク状態、検証、描画を管理し、調査・裏付け・意味判断はホストAIエージェントが実施する。
- レンダー・QA・タスク更新も通常のTruth Seekerと同じCLIを使う。

## 1. 再開対象を特定する

1. `runs/` 配下の各ディレクトリから `manifest.json` と `progress.json` を確認する。
2. 候補は、完了済みではなく未完了の調査に限定する。
   - `progress.run_status` が `paused` または `complete_limited_review` のrun
   - タスク状態に `pending`、`running` または `retryable` が残るrun
   - 未完了のタスクやQAが残っているrun
3. `manifest.status == "complete"` または `progress.run_status == "complete"` のrunは再開候補から除外する。
4. ユーザーがrunディレクトリを明示した場合はそれを使用し、候補探索は不要。
5. 候補が一つなら質問せず再開する。
6. 候補が複数でも、現在のセッションのテーマ・run名・直前の調査内容から一意に特定できる場合は質問せず再開する。
7. 候補が複数で、セッション情報から一意に特定できない場合だけ、候補のテーマとrunディレクトリを提示して選択を求める。

候補提示には無関係な完了済みrunや推測による候補を含めない。

## 2. チェックポイントを検証する

対象を決めたら、必ず既存のCLI再開処理を実行する:

```bash
python -m truth_seeker status <run_dir>
python -m truth_seeker resume <run_dir>
```

モデルやハーネスの識別子を確認できる場合は `--model` と `--harness` を指定する。ホスト設定があれば読み取り、未確認項目は unknown として今回の履歴に残す。過去の履歴は残して再開する。

このコマンドは既存の `resume()` が次を行うことを利用する:

- `active_generation` のスナップショット整合性とチェックサムを検証する。
- 壊れたactive generationの場合は、検証済みの直近世代へフォールバックする。
- `running` タスクを `retryable` に戻し、既存の進捗を保持する。
- runとmanifestを `paused` にする。
- 新しいrunフォルダを作成しない。

コマンド失敗時は既存の世代・ファイルを上書きまたは削除せず、失敗内容と正常性を報告する。

再開後に `progress.json` を読み直し、次を確認する:

- `active_generation`
- `tasks[].status`
- `completed_task_ids`
- `blocked_task_ids`
- `frontier_task_ids`
- `last_successful_phase`
- `kind: illustration_search` のタスク。途中記録は `illustration_report` に残る。旧runで未登録なら再開時に追加される。完了記録が現行generationから外れた場合は再点検する。
- `kind: representative_search` のタスクと `representative_report`。保存済みの人物・場所・遺物などの候補を引き継ぎ、未決の採否を調査する。

## 3. 未完了タスクだけを続行する

- `completed` タスクは再実行しない。
- `superseded` タスクは通常再実行しない。
- `retryable`、`running` または `pending` タスクだけを調査対象として選ぶ。
- 優先度やチェックポイントに基づき、未完了タスクを順に処理する。
- `blocked` タスクは、レートリミットや資料制約が解消して再試行可能になった場合だけ `retryable` に戻して処理する。
- 新しい意味のある調査分岐が見つかった場合のみ `task-add` で既存runへ追加する。これは新runではなく既存runのタスク追加である。
- 途中タスクの証拠・参照・mergeに問題がない場合のみ `task-update ... completed` にする。
- `images-status <run_dir>` で写真・作品画像の収集記録を引き継ぐ。公式の提供ページと画像本体を別々に扱い、未取得、取得失敗、同定待ち、権利確認待ち、掲載保留の候補を再点検する。権利未確認は取得を省く理由にしない。取得済みファイル、チェックサム、失敗履歴、用途別判断は再開後も同じカタログに残る。掲載条件を更新したら `images-stage` で次世代に反映し、個人閲覧用と配布向けを同じ設定で混在させない。
- 写真・実物史料の `photo_plan` を引き継ぐ。`photo-candidates <run_dir>` で採用済み代表対象、作品の画面・パッケージ・書影、新しいノードとの差分を確認し、検索・取得・同定・掲載の未完了箇所を再開する。取得不能は試行と代替探索を記録する。`not_suitable` は検討した視覚資料の種類と具体的理由があるときだけ維持する。年代や仕様の説明であることを、画像探索を終える理由にしない。
- 図版探索は保存済みの検索結果や候補を引き継ぎ、未確認の出典・利用条件・採否を優先する。`illustrations-save` で途中経過を保存し、残りのグラフ変更と図版登録をすべて `merge` してから `--complete` を付けて現行generationに対して確定する。`--complete` の後にさらに `merge` すると、保存済みの `illustration_generation` が `active_generation` と食い違い、`resume` は完了タスクを `retryable` に戻し、QAも再点検を要求する。保存済みの `figure_plan` と登録済みの図表を引き継ぎ、`figure-candidates <generation_dir>` で新版の候補との差分を確認する。年代推定は保存済みstagingやgenerationを引き継ぎ、物語の年代と文献の各成立段階を区別して根拠・不確実性を補う。詳細は [データ契約](../../../references/data-contract.md) を参照。
- 代表的対象の探索は `representatives-save` で保存し、採用ノードを含む残りの `merge` を終えてから `--complete` で確定する。図版と同様、確定後の追加 `merge` は代表対象タスクをやり直しにする。確認済みの出典を元に図表を作成する場合は、その根拠を記録する。

レートリミットが解消していない場合は、進行中タスクを再試行可能状態に保ち、`progress.json`・manifest・既存のチェックポイントを更新したうえで中断する。

## 4. チェックポイントへ研究成果を保存する

未完了タスクの調査が完了し、必要なJSONLを構築したら通常のTruth Seeker手順を使う:

```bash
python -m truth_seeker merge <run_dir> <complete-staging-generation>
```

`merge` はコミット前に検証する。世代を作らず下書きだけ確認したいときは、任意で `validate <complete-staging-generation>` を使う。

mergeは既存runの新しいgenerationとして保存する。
アクティブな `snapshots/*.jsonl` を直接上書きしない。
既存のstaging、snapshot、render、qaファイルを不要に削除しない。

## 5. 完走時の品質検証と生成

調査が飽和した場合、または選択した予算プリセット（簡易/標準/徹底、既定は標準）の上限に達した場合に完走とする。上限到達時は未探索範囲と停止理由を明示して完了扱いにし、無期限に再開待ちにしない。徹底モードのみ上限なしで飽和まで行う。
通常の `/truth-seeker` と同じ手順で、以下を実施する:

1. `python -m truth_seeker render <run_dir>`
2. `render/scene.json`、`render/render_result.json`、一枚のPDF、Explorer HTML、SVGを検査する。画像プロファイルに対応する成果物とQAを照合する。描画だけを修復する場合は README の部分再生成手順を使う。
3. 全採用ノードと採用エッジ、時系列、未知日、異説表示、`ID` の安定性を確認する。
4. メインエージェントによる資料・意味・視覚レビューを実施する。
5. 利用可能なら独立レビュアーによる高リスクな因果・異説レビューを実施する。
6. レビューには現行 `generation`、`representative_review`、`illustration_review`、`chronology_review`、`figure_review`、`photo_review` を含め、候補の網羅性、採否理由、図版と図表の説明力および出典・権利を確認する。図版が0件の場合も探索と不採用理由を点検する。有用候補の未取得、取得失敗、権利確認待ちを、不採用理由だけを書いて視覚資料が十分だと扱わない（簡易/標準では任意範囲外の候補は未探索として報告し、完了を妨げない）。歴史調査の完了と視覚資料の充足は分け、制約がある場合は `visual_coverage: constrained` と理由を残す。
7. レビューJSONを既存runの `qa/` または同等の明示的な位置へ保存し、実行する:

```bash
python -m truth_seeker qa <run_dir> --review <review.json>
```

機械検査だけで歴史的正確性や視覚品質を証明したことにしない。
独立レビューが利用不能でも、必要な検査を実際に通過した場合は限界を明示した `complete_limited_review` とする。
重要な資料・意味・視覚の問題が未解決なら完了扱いにしない。

## 6. レートリミット時

レートリミット、認証制限、資料アクセス制限などで調査を続けられない場合:

- 完了済みタスクを完了のまま保持する。
- 未完了または中断タスクを `retryable` または `blocked` として保存する。
- その時点までの通常チェックポイントを保持する。
- 新しいrunや空のgenerationを作成しない。
- runを `paused` のまま、正確な再開時点と未完了理由を報告する。

## 7. 保守と整合性

- READMEの再開手順と本Skillの手順を一致させる。
- 通常の再開・品質検証手順は `/truth-seeker` のSkillを基準にする。
- 詳細なデータ契約は `references/data-contract.md` を参照する。
- 再利用可能な既存Python機能を優先し、Skill内に同等の再開・検証ロジックを重複実装しない。
