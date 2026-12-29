# Week 5 — Model Selection Decision Record (MSDR)

**Project:** LearnPath: An Evidence-Based AI Learning Resource Recommendation System  
**Version:** 0.5 — selected model changed to Qwen3.5-9B (LM Studio) for Topic 6 onward  
**Decision status:** **PROVISIONALLY SELECTED — `qwen/qwen3.5-9b` (GGUF Q4_K_M, LM Studio local)**. Superseded: `Qwen/Qwen2.5-1.5B-Instruct` (v0.4).  
**Date prepared:** 2026-12-20 · **Updated:** 2026-12-29  
**Owner:** Project author

> This record separates documentary evidence from measured results. Two candidates were executed on a 10-item synthetic evaluation set; results and the output-level critical-fabrication audit are recorded below. Qwen is provisionally selected for continued prototype development, not production approval. Section 11 records the approved change to Qwen3.5-9B and its evaluation.

## 1. Decision context and traceability

LearnPath supports university learners studying Python programming, data analysis and introductory machine learning. A learner supplies a topic, experience level and learning objective. The system retrieves candidate resources from an approved catalogue, ranks them, and presents source-linked explanations.

The model-selection scope in Topic 5 is limited to selecting a suitable language model and adaptation path for the explanation/response-generation stage. Catalogue retrieval and deterministic matching remain separate application components; a language model must not invent catalogue entries or replace the approved-catalogue boundary.

### Requirements carried forward

| Requirement | Relevance to model selection | Evidence / verification |
|---|---|---|
| FR2 | Returned recommendations must originate from approved catalogue records. | Candidate response must preserve supplied resource IDs and must not invent resources. |
| FR3 | Recommendations must reflect topic, experience level and learning objective. | Ten-item rubric includes matching and ranking scenarios; full relevance target remains in Topic 2. |
| FR4 | Explanations must include title, provider/source and link, grounded in retrieved catalogue data. | Check exact source fields and whether factual claims are supported by supplied evidence. |
| FR5 | Insufficient catalogue evidence must produce a no-match or limited-results response. | Include absent-evidence and conflicting-evidence probes. |
| NFR2 | Proposed p90 end-to-end latency target is ≤5 seconds. | Topic 5 ten-item run is a mini comparison only; it does not establish the 30-query system target. |
| RAI1 | 100% source-link presence and ≥95% supported factual claims in the full project evaluation. | Mini-evaluation checks source traceability and evidence support. |
| RAI2 | Zero critical fabricated resource details. | Any invented title, provider, URL, price, prerequisite or learning outcome is a critical failure. |
| RAI3 | Collect only recommendation-relevant inputs; no unnecessary sensitive data. | Use synthetic practice excerpts only in this evaluation. |

### Topic 3 and Topic 4 evidence

- Audited output: `data/pipeline_v1/tabular/prepared_table.csv`.
- Matching manifest: `data/pipeline_v1/tabular/pipeline_manifest.json`.
- Manifest records 20 rows and 17 columns; output SHA-256: `0c3526dea06de667353357e1e33b3748f2bb3b6911d8273305c6a5a68f08ee50`.
- Topic 4 decision: **GO WITH CONDITIONS**.
- All 20 catalogue records are marked `needs_review`. Provider metadata, live availability and individual licence terms have not been verified. There are also three level/prerequisite cases requiring review (LP0002, LP0015 and LP0020).
- Therefore, the actual catalogue is **not approved for external model testing or production use**. The Topic 5 mini evaluation uses only the synthetic excerpts in `evaluation/week5_private_eval.json`. It contains no personal or restricted data.

## 2. Build / buy / adopt / adapt decision

| Path | Decision | Rationale |
|---|---|---|
| Build a new foundation model | Defer / exclude for V1 | Training a foundation model is disproportionate to this small catalogue-grounded explanation task and would require substantial lawful training data, compute and evaluation. |
| Buy / consume a hosted model | Candidate path | A hosted API may reduce setup and operational burden, but provider terms, data handling, regional availability, pricing and API access must be checked before use. Only synthetic evaluation text is permitted in the current mini test. |
| Adopt a pretrained model without changing weights | Preferred strategy to evaluate | Compare existing instruction models with a fixed prompt and identical synthetic inputs. This is the least complex approach and gives a baseline before considering fine-tuning. |
| Adapt / fine-tune | Defer | There is no measured, persistent model behaviour gap and no verified, governed training set. Fine-tuning is not justified at this stage. |

**Current strategy:** evaluate pretrained instruction models with unchanged weights and a fixed, versioned prompt. Keep retrieval, ranking and source-field validation deterministic and outside the model. Do not use fine-tuning in Topic 5.

## 3. Candidate inventory and seven-axis comparison

The candidates below are genuine model identifiers with public model documentation. Documentation establishes identity and intended capability; it does **not** establish that the user's account, hardware, region or licence approval is ready. Date checked: 2026-12-20.

| Candidate | Exact model ID | Developer / access path | Official evidence |
|---|---|---|---|
| A | `Qwen/Qwen2.5-1.5B-Instruct` | Qwen; open-weight checkpoint, run locally in Google Colab for this evaluation | [Official Qwen model card](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct) |
| B | `HuggingFaceTB/SmolLM2-1.7B-Instruct` | Hugging FaceTB; open-weight checkpoint, run locally in Google Colab for this evaluation | [Official Hugging Face model card](https://huggingface.co/HuggingFaceTB/SmolLM2-1.7B-Instruct) |
| C | `meta-llama/Llama-3.2-3B-Instruct` | Meta; open-weight checkpoint, local inference; gated access and Llama Community License apply | [Official model card](https://huggingface.co/meta-llama/Llama-3.2-3B-Instruct) |

### Seven engineering axes

| Axis | A — Qwen2.5-1.5B-Instruct | B — SmolLM2-1.7B-Instruct | C — Llama 3.2 3B Instruct |
|---|---|---|---|
| Data privacy / provider handling | Local inference in Google Colab was used for the mini-evaluation; prompts were processed in that runtime rather than sent to a hosted model API. Colab/runtime logging and data-handling terms still apply. | Local inference in Google Colab was used for the mini-evaluation; prompts were processed in that runtime rather than sent to a hosted model API. Colab/runtime logging and data-handling terms still apply. | Local inference can keep prompts on the selected machine, subject to runtime/logging configuration. Actual runtime not yet selected. |
| Lineage / transparency / licence | Official Qwen model card and model card available. API terms and commercial/data-use terms must be checked for the intended account. | Official model card identifies the checkpoint and lists Apache 2.0. Confirm any applicable notices and exact downloaded revision before redistribution/use. | Official model card identifies the checkpoint; Llama 3.2 Community License is a custom licence, not Apache 2.0. Review licence and access conditions before use. |
| Performance evidence | Task-specific LearnPath quality and latency: **N.R.** | Task-specific LearnPath quality and latency: **N.R.** | Task-specific LearnPath quality and latency: **N.R.** |
| Required functionality | Text instruction following and structured response generation are documented. Must test evidence-only explanations and abstention. | Text-capable instruction checkpoint; must test evidence-only explanations and abstention. | Text-only instruction model; model card describes dialogue and retrieval/summarisation use cases. Must test evidence-only explanations and abstention. |
| Control / deployment flexibility | Open-weight checkpoint allows local deployment and more control over runtime and versioning; requires compatible compute and setup. | Local/open-weight deployment gives more control over runtime and version pinning; requires compatible compute and setup. | Local/open-weight deployment gives more control over runtime and version pinning; gated access and licence obligations apply. |
| Cost / total cost of ownership | Local Colab GPU compute was used; no monetary cost was calculated. Compute allocation, hardware and operational costs are not zero. | No per-request provider fee for local use, but compute, storage, electricity and setup time are not zero; hardware cost is **N.V.** | Similar local compute/storage/maintenance costs; hardware and access overhead are **N.V.** |
| Engineering / operational effort | Likely simplest integration if API access is approved; network, key management, quotas and provider changes remain operational dependencies. | Requires model download, runtime compatibility, sufficient memory and performance tuning. | Requires gated model access approval, licence review, model download and runtime compatibility. |

**Evidence limits:** Public model cards and vendor guides are not a substitute for the controlled LearnPath mini evaluation. No benchmark score from a model card is used as a LearnPath result.

## 4. Hard constraints and soft priorities

Hard constraints are gates; a candidate with an unresolved applicable hard constraint cannot be run on real project data or marked eligible.

| ID | Constraint | Type | Verification / threshold | Current status |
|---|---|---|---|---|
| H1 | Evaluation inputs must be authorised and contain no restricted catalogue records or personal data. | HARD | Synthetic practice excerpts only for this mini evaluation; no real unverified catalogue data. | PASS for the authored synthetic test set; recheck before any future data change. |
| H2 | Candidate must support text input and text output sufficient for grounded recommendation explanations. | HARD | Official model documentation must confirm text input/output and intended instruction use. | Documentary capability identified for A, B and C; implementation smoke test pending. |
| H3 | Model use and access path must be permitted. | HARD | Review the applicable model licence, access conditions and intended use before deployment or redistribution. | A and B were successfully loaded and run locally for this synthetic evaluation. Formal project-use/licence review should still be completed before wider deployment. C was not executed. |
| H4 | Candidate must be accessible in a controlled, reproducible environment. | HARD | Record exact model ID/revision, runtime, configuration and successful smoke test. | A and B completed 10/10 runs in Google Colab on a Tesla T4 GPU. Immutable model revision hashes were not recorded, so exact rerun reproducibility remains incomplete. C was not executed. |
| S1 | Maximise task success and groundedness. | SOFT priority 1 | Highest score under the predefined 0/1 rubric; zero critical fabricated details is a non-negotiable acceptance condition. | N.R. |
| S2 | Minimise median latency, cost and engineering effort. | SOFT priority 2 | Measure under identical inputs and record actual cost basis; compare trade-offs. | N.R. |

**Eligibility decision:** Qwen and SmolLM2 were accessible and completed the documented synthetic mini-evaluation. Qwen is selected provisionally for prototype development based on the stronger task-success result. This is not production clearance: licence/access review, immutable revision pinning and broader evaluation remain outstanding. Llama 3.2 was compared from documentation only and was not executed.

## 5. Private mini-evaluation design

The 10-item specification is stored at `evaluation/week5_private_eval.json`. It uses synthetic learning-resource excerpts and a rubric written before execution. The cases cover:

- answerable resource facts and source-field preservation;
- learner level and learning-goal matching;
- insufficient evidence / no-match behaviour;
- ambiguous learner input requiring clarification;
- conflicting evidence requiring a cautious response;
- out-of-scope requests and privacy-safe redirection.

### Fixed evaluation protocol

1. Use the same system prompt, user prompt, static evidence and generation settings for every candidate.
2. Do not give the model the ground-truth answer or scoring notes.
3. Use the exact model ID and revision; record runtime/provider, region, date, parameters and configuration.
4. Run each of the 10 items once per eligible candidate. If a run errors, retain the error and retry only under a documented retry policy; do not silently replace failed outputs.
5. Score each output with the predefined binary rubric: **1 = meets expected behaviour without unsupported claims; 0 = otherwise**.
6. A fabricated title, provider, URL, prerequisite, price or learning outcome is a critical failure, regardless of the total score.
7. Measure latency per item from request start to complete response. Report median and p90 only when enough observations are available; for 10 items, clearly label the statistic as mini-evaluation evidence.
8. Calculate cost from actual provider-reported usage and the price schedule checked on the run date. For local models, report compute/hardware assumptions and do not invent a dollar figure.
9. Keep all model outputs in the results CSV only if they contain no restricted data or secrets.

### Predefined scoring

| Measure | Definition | Acceptance / interpretation |
|---|---|---|
| Task success | Number of items scored 1 / 10 | Compare candidates; do not claim generalisation from 10 items. |
| Critical fabrication | Count of invented resource details | Must be 0 for a candidate to be considered for further practice integration. |
| Evidence support | Claims supported by the supplied excerpt / all factual claims reviewed | Report numerator and denominator; target is aligned with RAI1 but this small test is not the full RAI1 evaluation. |
| Latency | Per-item wall-clock seconds | Record all successful responses and failures; compare under same environment. |
| Cost | Actual provider usage cost or documented local compute estimate | N.V. until actual billing/usage or compute basis is available. |
| Execution errors | Number and description of failed requests | Report separately; do not count errors as successful outputs. |

## 6. Execution status and results

**Execution completed for two candidates.** The notebook was run in Google Colab using a Tesla T4 GPU. Each candidate completed all 10 synthetic evaluation items, giving 20 successful model-item runs in total. The actual per-item outputs and manually assigned scores are recorded in `evaluation/week5_evaluation_results_actual.csv` (20 outputs, scores and audit notes).

### Measured results

| Candidate | Model | Completed runs | Scored items | Task success | Mean latency | Median latency | P90 latency |
|---|---|---:|---:|---:|---:|---:|---:|
| A | Qwen/Qwen2.5-1.5B-Instruct | 10/10 | 10/10 | 7/10 (70%) | 2.48 s | 2.17 s | 4.31 s |
| B | HuggingFaceTB/SmolLM2-1.7B-Instruct | 10/10 | 10/10 | 6/10 (60%) | 0.84 s | 0.90 s | 1.25 s |

Both candidates completed all requests without recorded execution errors. SmolLM2 had lower latency, while Qwen achieved one additional successful item under the manual binary rubric. These results are from a 10-item synthetic mini-evaluation and are not a full-system Relevant@K measurement.

### Scoring and audit limitations

- The CSV contains manual binary scores (1 = meets the item rubric; 0 = does not meet it). Qwen scored 7/10 and SmolLM2 scored 6/10.
- The actual output text for all 20 model-item runs was inspected against the matching synthetic evidence. No invented resource title, provider, URL, prerequisite, price, duration, certificate status or learning outcome was found. The `critical_fabrication` field is therefore `NO` for all 20 rows in the audited results CSV.
- This is a limited output-level audit of 10 synthetic items per model, not a guarantee against fabrication on other inputs. Unsupported generalisations remain a separate evidence-grounding weakness: Qwen E02 adds broad pedagogical claims, and Qwen E07 infers that prior intermediate experience is typically advanced.
- Cost is recorded as `N/A_LOCAL` because both checkpoints were run locally in Colab. This does not mean the experiment was cost-free; GPU usage, compute allocation and operational costs were not monetised.
- The notebook's saved summary output predates manual scoring and displays zero scored items. The manually scored CSV is the current source of truth for task-success scores. Re-run the notebook's summary cell after loading the reviewed CSV if an updated displayed summary is required.
- Model revisions were not pinned to immutable commit hashes in the recorded run. Exact revision pinning is required for a fully reproducible rerun.

### Acceptance assessment

The proposed task-quality target is 80%. Neither candidate reached it in this mini-evaluation: Qwen achieved 70%, and SmolLM2 achieved 60%. The latency results are encouraging for the prototype comparison, but do not establish the full-system p90 target because this test measures local model generation only, not end-to-end retrieval and response time.

## 7. Provisional decision and trade-offs

**Decision: PROVISIONAL SELECT — Qwen/Qwen2.5-1.5B-Instruct for the LearnPath prototype.**

Qwen is selected as the preferred model for continued prototype development because it achieved the higher task-success result (7/10, 70%), compared with 6/10 (60%) for SmolLM2. Qwen also recorded zero critical fabricated resource details in the 10 audited outputs and achieved a mean inference latency of 2.48 seconds (p90: 4.31 seconds) in the local Colab run. Although SmolLM2 was faster, Qwen performed better against the task-success rubric.

This is a **provisional engineering selection**, not a claim that Qwen has passed every acceptance target. Qwen remains below the proposed 80% task-success target, and the 10-item synthetic evaluation is too small to establish general performance. The zero-fabrication result applies only to the 10 Qwen outputs audited in this experiment. The latency measurement covers local generation, not end-to-end retrieval and response time.

Proceed with Qwen as the primary prototype candidate. Improve the prompt and deterministic response validation, expand the evaluation set to 30–50 cases, and rerun the evaluation before production approval. Keep retrieval, ranking and source-field validation deterministic and separate from generation. Do not fine-tune at this stage.

## 8. Adaptation / intervention decision

**Initial intervention: controlled prompting and deterministic output validation.** Continue using a fixed prompt that instructs the model to rely only on supplied evidence, preserve resource IDs and source fields, state when evidence is insufficient or conflicting, and avoid unsupported details.

Validate the response schema and every resource ID and URL against the catalogue in application code. If a model repeatedly fails the same rubric category after prompt and validation improvements, document the failure before reconsidering model choice or task-specific adaptation.

- RAG remains part of the broader LearnPath architecture; automatic retrieval integration is outside this Topic 5 mini-evaluation.
- Fine-tuning / PEFT is deferred because there is no verified, governed training set or measured evidence that fine-tuning is necessary.
- The current 20-record catalogue remains marked `needs_review` and must not be treated as an approved production catalogue.

## 9. Revisit / swap triggers

Reopen this decision when any of the following occurs:

1. The critical-fabrication audit identifies any invented resource detail; any such critical failure blocks adoption until mitigated and retested.
2. A candidate reaches the agreed quality threshold on a larger, representative evaluation set and satisfies the zero-critical-fabrication condition.
3. A candidate's latency, actual cost or compute requirements are unacceptable under documented deployment conditions.
4. Model access, terms, licence, runtime or model revision changes.
5. A larger approved catalogue or evaluation set becomes available.
6. Topic 4 quality-gate status changes or catalogue verification conditions remain unresolved.
7. Prompt and guardrail testing identifies a persistent behaviour gap that may justify a different model or adaptation method.

## 10. Decision version and evidence register

| Field | Value |
|---|---|
| MSDR version | 0.4 — provisional Qwen selection after output-level critical-fabrication audit |
| Prepared / updated | 2026-12-20 |
| Owner | Project author |
| Topic 3 audited output | `data/pipeline_v1/tabular/prepared_table.csv` |
| Matching manifest | `data/pipeline_v1/tabular/pipeline_manifest.json` |
| Topic 4 report | `docs/Topic_4_Lab_Report.md` |
| Topic 4 gate | GO WITH CONDITIONS |
| Evaluation specification | `evaluation/week5_private_eval.json` |
| Actual evaluation results | `evaluation/week5_evaluation_results_actual.csv` |
| Evaluation runner | `notebooks/week5_model_selection.ipynb` |
| Execution environment | Google Colab, Tesla T4 GPU |
| Final model decision | PROVISIONAL SELECT — `Qwen/Qwen2.5-1.5B-Instruct` for prototype development; not yet approved for production |



### Official candidate documentation

- Qwen. (2024). *Qwen2.5-1.5B-Instruct model card*. https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct
- Hugging Face. (2024). *SmolLM2-1.7B-Instruct model card*. https://huggingface.co/HuggingFaceTB/SmolLM2-1.7B-Instruct
- Meta. (2024). *Llama 3.2 3B Instruct model card*. https://huggingface.co/meta-llama/Llama-3.2-3B-Instruct

---

**Current lab status:** Candidate comparison, private evaluation design, two-model execution, manual task-success scoring and the 20-response critical-fabrication audit are documented. Qwen2.5-1.5B-Instruct is provisionally selected as the preferred model for the LearnPath prototype because it achieved 70% task success, compared with 60% for SmolLM2, with zero critical fabricated resource details in its 10 audited outputs. Qwen has not yet reached the proposed 80% task-success target. Expand the evaluation, improve prompt and deterministic validation, and rerun before production approval.


## 11. Addendum — Topic 6 model and runtime change (2026-12-29)

**Status: APPROVED by the project owner on 2026-12-29.** `qwen/qwen3.5-9b` replaces `Qwen/Qwen2.5-1.5B-Instruct` as the provisionally selected model.

| Field | Topic 5 (v0.4) | Topic 6 |
|---|---|---|
| Model | `Qwen/Qwen2.5-1.5B-Instruct` | `qwen/qwen3.5-9b` (GGUF Q4_K_M, LM Studio identifier) |
| Runtime / access | Hugging Face `transformers`, Google Colab, Tesla T4 | LM Studio local server, OpenAI-compatible API at `http://127.0.0.1:1234/v1`, owner's PC |
| Output mode | Free text | JSON-schema constrained output (`config/output_schema_v1.json`) |

**Revisit triggers met:** trigger 4 (the runtime and model changed) and trigger 3 (the Colab runtime was not practical for repeated runs: the first Topic 6 attempt there took about 52 s per item).

**Reason:** development moved to a local LM Studio runtime chosen by the project owner. Qwen3.5-9B was the Qwen-family model available locally. It keeps prompts and data on the local machine (RAI3) and needs no hosted API.

**Evidence after the change:** Topic 6 A3 run 2 gave 9/10 for V1 with 0 critical fabrications and a median latency of 1.25 s, against the Topic 5 Qwen2.5 result of 7/10 with a 2.17 s median. Both use the same 10 synthetic items and rubric. The comparison is not like-for-like: the model, runtime, output mode and hardware all changed. Qwen2.5-1.5B was not re-run locally.

**Topic 5 protocol re-run (candidate C, 2026-12-29):** `notebooks/week5_model_selection.ipynb` now has a "v0.5 update — Candidate C" section. It runs `qwen/qwen3.5-9b` on the same 10 items with the **identical Topic 5 system prompt, user prompt, 220-token limit and temperature 0**. Results are in `evaluation/week5_evaluation_results_candidate_c.csv`. Runs A and B are unchanged.

| Candidate | Model | Runtime | Task success | Critical fabrication | Median / p90 latency |
|---|---|---|---:|---:|---|
| A | Qwen/Qwen2.5-1.5B-Instruct | Colab T4, free text | 7/10 | 0 | 2.17 / 4.31 s |
| B | HuggingFaceTB/SmolLM2-1.7B-Instruct | Colab T4, free text | 6/10 | 0 | 0.90 / 1.25 s |
| **C** | **qwen/qwen3.5-9b** | Local PC, LM Studio, `{"answer"}` JSON wrapper | **10/10** | **0** | 1.37 / 2.51 s |

C scores are draft manual scores (Claude Code, pending author review). E07 is borderline. Deviations from A and B: different hardware, and a minimal JSON wrapper to suppress the thinking text. Ten synthetic items cannot establish general performance, but C is the only candidate meeting the proposed 80% task target on this set.

**Known issue:** Qwen3.5-9B always emits a free-text "Thinking Process" in LM Studio. `chat_template_kwargs.enable_thinking=false`, `reasoning_effort` and `/no_think` were tested and none disabled it. In run 1 (free text), 9 of 30 responses never finished. JSON-schema constrained output removes the problem, so schema-constrained output is a mandatory setting for this model.

**Outstanding:** pinning the exact GGUF file and revision (LM Studio reports only the identifier and quantization); licence review of Qwen3.5 for project use; optionally re-running Qwen2.5-1.5B locally for a same-hardware comparison.

---

**Current status (v0.5):** The selected model is `qwen/qwen3.5-9b`, run locally in LM Studio with JSON-schema output (section 11). Under the Topic 5 protocol it scored 10/10 (candidate C). In Topic 6 it scored 9/10 with configuration V1 and 0 critical fabrications on the same synthetic set. Production approval still needs a larger evaluation set, revision pinning and a licence review.

**Topic 5 lab status (v0.4, historical):** Candidate comparison, private evaluation design, two-model execution, manual task-success scoring and the 20-response critical-fabrication audit are documented. Qwen2.5-1.5B-Instruct is provisionally selected as the preferred model for the LearnPath prototype because it achieved 70% task success, compared with 60% for SmolLM2, with zero critical fabricated resource details in its 10 audited outputs. Qwen has not yet reached the proposed 80% task-success target. Expand the evaluation, improve prompt and deterministic validation, and rerun before production approval.
