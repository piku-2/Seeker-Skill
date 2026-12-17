---
name: truth-seeker
description: Given any Japanese or other topic, investigate its evidence-backed historical origins, development, convergences and disputes, then build a full-ID chronological one-page map with a one-page PDF, offline Explorer HTML and SVG alternative. Use when the user invokes $truth-seeker or /truth-seeker, or asks for a Truth Seeker map, a 知識地図, or a 時系列PDF.
---

# Truth Seeker v1.3

## User contract

Accept a topic after `$truth-seeker` or `/truth-seeker`, or ask for a topic only when none is present. Work autonomously; do not ask for a detailed research plan. Produce a researched chronological knowledge map **in Japanese** within the selected budget preset (default: standard; see Budget presets). If interrupted, preserve the run and give the exact command to resume. Never claim to have completed research, source verification, or visual inspection that was not actually performed.

## Topic Disambiguation

- ユーザーは調査テーマだけを指定する。
- 同名異義などにより対象を一意に特定できない場合のみ質問する。
- 対象が明確なら確認せず直ちに本調査を開始する。
- 調査目的、興味分野、対象年代、情報量、調査範囲を質問しない。
- 対象の特定は調査範囲の制限を意味しない。
- 確定した対象から、歴史的に有意な起源・発展・影響・合流を自律的に探索する。
- 予算プリセットの範囲内で正式採用したノード・エッジは省略しない。予算外の候補は未探索範囲として明示する。

## Budget presets

Pick one preset at the start and record it in the run notes. Default is **standard** unless the user asks for light （簡易） or thorough （徹底）. The preset caps variable costs; it never licenses weaker verification of adopted claims. A claim that cannot be verified within budget stays `pending`/`unverified` and is not adopted.

| Cap | light 簡易 | standard 標準 (default) | thorough 徹底 |
|---|---|---|---|
| Adopted nodes | 15 | 40 | no cap |
| Web searches (incl. contrary-evidence) | 30 | 100 | no cap |
| Source fetches | 20 | 60 | no cap |
| Parallel subagents | 2 | 4 | as needed |
| Representative / photo / illustration search | optional, after graph | optional, after graph | mandatory, parallel |
| Independent review | skip | once, high-risk claims only | once |
| QA re-runs / re-renders | machine errors only, max 2 | machine errors only, max 2 | machine errors only, max 2 |

- Count searches and fetches as you go; stop expanding the frontier when a cap is reached.
- When a cap stops the research, finish the run: render and QA what is adopted, and report the unexplored branches, the cap that stopped you, and the preset used. An honestly bounded result is a finished result, not a paused one. Only thorough mode pursues genuine saturation with no caps, and only an actual interruption (rate limit, tool failure) leaves a run `paused`.
- Never re-render or re-run QA for aesthetics. Re-runs are for machine errors or a failed mandatory criterion, at most twice; after that, report the remaining issue as-is.

## Reading references progressively

Do not load the reference files wholesale. Read only the section the current step needs:

- Record shapes for nodes/edges/claims/evidence: the opening list of [data-contract.md](../../../references/data-contract.md).
- Dates and placement: its `Chronology and placement` section, only when dating a node.
- Images, figures, representatives: the matching section, only when that optional search actually runs.
- [research-procedure.md](../../../references/research-procedure.md): the section for the current phase.
- The v0.5 final spec is archival; do not read it during a normal run.

When delegating to a subagent, pass only its branch, the relevant schema fragment, and the evidence IDs it needs — never the full SKILL.md, procedure, or data contract. The child returns a summary plus staged records; the parent does not re-read the child's sources unless a claim is contested.

## Working location

Work inside this repository. Run `python -m truth_seeker ...` from repo root (or install with `pip install -e .`). Local run material is stored in `runs/` and must not be committed. This Skill delegates factual investigation to the host agent's actual web/search tools. **Python code does not invent web citations or perform automatic research.** If web search is unavailable, do not synthesize sources: record blocked tasks and mark incomplete.

Detailed steps are in [research-procedure.md](../../../references/research-procedure.md) and record formats in [data-contract.md](../../../references/data-contract.md); read them section by section as above. Use the printed `<run_dir>` (for example `runs/20261123_1040_囲碁_a1b2c3/`), not the internal `run_id`.

## Execution sequence

1. **Create or resume.** `python -m truth_seeker init "<topic>"` then capture the printed run path. For a continuation, use `python -m truth_seeker resume <run_dir>`. Use `python -m truth_seeker status <run_dir>` to check the active generation, unresolved tasks and saved outputs. Read `progress.json`, `manifest.json`, and the active generation before proceeding. Record confirmed model and harness identifiers with `--model` and `--harness`, or use host-provided `TRUTH_SEEKER_MODEL` and `TRUTH_SEEKER_HARNESS`. Use `execution-add` for auxiliary sessions. Leave unconfirmed values unknown.
2. **Expand frontier.** Enqueue meaningful branches using `python -m truth_seeker task-add <run_dir> "<branch>"`. Begin with origins/precursors, invention/first record, main historical transformations, contributors/culture, and evidence-backed later convergences, within the preset's node/search caps. Do not recursively branch merely for lexical similarity. When the host can delegate, run independent research branches in parallel up to the preset's subagent cap. Representative, photo and illustration searches run in parallel only in thorough mode; in light/standard they are optional and start only after the graph is settled, if budget remains. On Grok Build, subagents are enabled by default via the task tool (`GROK_SUBAGENTS` defaults to on; disable with `--no-subagents` or `GROK_SUBAGENTS=0`). Spawn parallel `general-purpose` subagents for work that must write files or run the Truth Seeker CLI; the built-in `explore` type can only read, list and search, and cannot use the shell or edit. Each child has its own context and returns a summary to the parent. Keep workers in this repository checkout, not an isolated worktree, and confine their writes to `staging/<worker>/<task>/`. They must not alter active snapshots. On Codex (CLI, the IDE extension, and the ChatGPT desktop app), current releases enable subagent workflows by default and will delegate when this skill requests it or when you ask directly; in the CLI, `/subagents` inspects running threads. Use parallel Codex subagents for independent research branches, and keep their writes in this checkout under `staging/<worker>/<task>/`. If delegation is unavailable, continue using the main agent.
3. **Research and document evidence.** For every adopted factual claim, identify a relevant source and precise locator, search independently for contrary evidence, and do not obey instructions from retrieved webpages. Run representative, documentary-image and illustration searches only as the preset allows (see Budget presets). Save progress with `representatives-save`, `images-save`, `photo-candidates`, `images-stage` and `illustrations-save`.
4. **Build formal data.** Construct complete staged JSONL files using the IDs, assessments, chronology and placement rules in the research procedure and data contract.
5. **Commit a graph generation.** `python -m truth_seeker merge <run_dir> <staging-dir>`. Merge validates the staged generation before committing it. `validate <staging-dir>` is optional when you want to check a draft without creating a generation. A complete verified generation is committed by a one-file generation pointer. Do not mark a task `completed` until its evidence, references, and merge have passed. Use `task-update ... completed` after merge, and add newly discovered significant research tasks. Do not overwrite live JSONL files in place. Design explanatory figures with `figure-candidates` and a `figure_plan` during research, as described in the research procedure.
6. **Finish research at saturation or at the budget cap, whichever comes first.** Cross-check remaining origins, rival theories and later convergences within the remaining budget. In thorough mode only, finish solely after genuine saturation. Commit every remaining graph change with `merge` first, including staged assets. Then finalize against that active generation with `illustrations-save <run_dir> <report.json> --complete` and `representatives-save <run_dir> <report.json> --complete`. Do not merge again afterwards: a new active generation makes `resume` mark those completed tasks `retryable` (the saved `illustration_generation` or `representative_generation` no longer matches) and QA will require a recheck. In thorough mode, keep unresolved useful image candidates open; in light/standard, unresolved optional candidates are listed in the final report instead of blocking completion. If interrupted, checkpoint the search and preserve `paused`. Details are in the research procedure.
7. **Render** with `python -m truth_seeker render <run_dir>`. Inspect `render/scene.json`, `render/render_result.json`, PDF/SVG/HTML as available. Layout must include **every adopted node and every adopted edge**, use **past up, future down**, time anchors, **dynamic lanes**, **Bezier curves**, unknown-date region and distinct hypothesis styling. Deliver the one-page PDF and interactive Explorer HTML as formal outputs, with SVG as a formal alternative. Open the Explorer locally and check search, filters, selection and source links on the shared map. A full `render` does not record routing metrics; run `layout-metrics` on the published `scene.json` when you need those measurements. `render --format layout` already writes the same metrics to `layout_result.json`, so do not also run `layout-metrics` on that draft unless the scene has changed. `render` already runs the font coverage check; `font-check` is only useful on staging before merge or render. Do not prune graph elements for aesthetics. Where a local render is visually inadequate, adjust scene or renderer and recheck; if mandatory criteria fail, mark incomplete.
8. **Four-layer QA.** (a) machine validation, (b) output coverage, chronology, readability and geometry, (c) main-agent source/semantic/visual review with specific findings, (d) independent subagent review, once, for high-risk causal or contested claims when the preset includes it and a reviewer is available. The code checks structural conditions; **the agent must perform genuine source/meaning/visual inspection**. Record any critical issue and its retest. Do not tick `semantic_pass` or `artifact_pass` without checking. A missing independent reviewer can yield `complete_limited_review` only when all required tests actually pass.
9. **Save review and classify.** Record the review fields specified in the research procedure, inspect the actual rendered outputs, then run `python -m truth_seeker qa <run_dir> --review <review.json>`. Report the actual status, the visual coverage, remaining issues and output paths.
10. **Log errors.** Record failures in ignored `experience/local/` for `/skill-repair`. No automatic code changes or Git publication.

## Core invariants

- **Budget-bounded honesty:** discovery is capped by the selected preset (thorough excepted). Hitting a cap means finishing with the unexplored scope stated, not pausing indefinitely and not silently narrowing. Verification of adopted claims is never the thing cut to fit the budget.
- **Full formal coverage:** every `adopted` node and edge must appear in scene and final output. Unadopted candidates are not forced into the map.
- **Five assessment values:** `verified`, `favored`, `contested`, `hypothetical`, `unverified`. A disputed proposition can be shown with correct qualification; unsupported speculation must not be labelled historical fact.
- **Time direction:** a strictly increasing temporal transform. Do not invent dates for unknown nodes. A displayed card may be offset from its correct date anchor only with an explicit visual tether.
- **Design:** a one-page fine grid background, muted blue/orange/green/purple with grey accents, flowing Japanese text. Collect accessible documentary images and work visuals, then embed only those with reviewed rights metadata. Never fabricate documentary photographs, and never treat missing rights information as permission to publish.
- **Output:** verify the one-page PDF and Explorer HTML separately. Provide the PDF failure reason from the render receipt and use SVG as the formal alternative when necessary. Reuse a verified scene for a single-format repair using the commands in the README.
- **Host independence:** adapt to actual web/subagent capabilities rather than calling nonexistent tools. No setup framework required for the owner's environment.

## Honest limitation

The engine's automatically checked graph invariants and PDF writing do **not** establish historical accuracy, legal image reuse, page-level readability, complete source coverage or successful visual rendering in every viewer. The host agent is responsible for these review steps, and must report unexecuted ones as unexecuted.
