# Week 5 — Model Selection Decision Record (MSDR)

**Project:** LearnPath: An Evidence-Based AI Learning Resource Recommendation System  
**Version:** 0.1 — candidate-screening draft  
**Decision status:** **PENDING CONTROLLED EVALUATION — no model selected yet**  
**Date prepared:** 2026-12-20  
**Owner:** Project author

> This record separates documentary evidence from measured results. No model inference was executed while preparing this document. Quality, latency, cost and operational scores are therefore **Not Run (N.R.)**, not estimated or copied from public benchmarks.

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
| A | `Qwen/Qwen2.5-1.5B-Instruct` | Qwen; local open-weight inference | [Qwen model card](https://docs.cloud.google.com/gemini/platform/models/guides/gemini-3-5-flash-lite), [model card](https://deepmind.google/models/model-cards/gemini-3-5-flash-lite/) |
| B | `HuggingFaceTB/SmolLM2-1.7B-Instruct` | Qwen; open-weight checkpoint, local inference through a compatible runtime | [Official Hugging Face model card](https://huggingface.co/HuggingFaceTB/SmolLM2-1.7B-Instruct) |
| C | `meta-llama/Llama-3.2-3B-Instruct` | Meta; open-weight checkpoint, local inference; gated access and Llama Community License apply | [Official model card](https://huggingface.co/meta-llama/Llama-3.2-3B-Instruct) |

### Seven engineering axes

| Axis | A — Qwen2.5-1.5B-Instruct | B — SmolLM2-1.7B-Instruct | C — Llama 3.2 3B Instruct |
|---|---|---|---|
| Data privacy / provider handling | Hosted API: payload is sent to provider. Terms, retention and permitted use for this account/region: **N.V.** Synthetic-only test until checked. | Local inference can keep prompts on the selected machine, subject to runtime/logging configuration. Actual runtime not yet selected. | Local inference can keep prompts on the selected machine, subject to runtime/logging configuration. Actual runtime not yet selected. |
| Lineage / transparency / licence | Official Qwen model card and model card available. API terms and commercial/data-use terms must be checked for the intended account. | Official model card identifies the checkpoint and lists Apache 2.0. Confirm any applicable notices and exact downloaded revision before redistribution/use. | Official model card identifies the checkpoint; Llama 3.2 Community License is a custom licence, not Apache 2.0. Review licence and access conditions before use. |
| Performance evidence | Task-specific LearnPath quality and latency: **N.R.** | Task-specific LearnPath quality and latency: **N.R.** | Task-specific LearnPath quality and latency: **N.R.** |
| Required functionality | Text instruction following and structured response generation are documented. Must test evidence-only explanations and abstention. | Text-capable instruction checkpoint; must test evidence-only explanations and abstention. | Text-only instruction model; model card describes dialogue and retrieval/summarisation use cases. Must test evidence-only explanations and abstention. |
| Control / deployment flexibility | Hosted service; provider controls model serving and updates. API configuration depends on account access. | Local/open-weight deployment gives more control over runtime and version pinning; requires compatible compute and setup. | Local/open-weight deployment gives more control over runtime and version pinning; gated access and licence obligations apply. |
| Cost / total cost of ownership | API price, token usage, free tier and billing for the user's region/account: **N.V.** | No per-request provider fee for local use, but compute, storage, electricity and setup time are not zero; hardware cost is **N.V.** | Similar local compute/storage/maintenance costs; hardware and access overhead are **N.V.** |
| Engineering / operational effort | Likely simplest integration if API access is approved; network, key management, quotas and provider changes remain operational dependencies. | Requires model download, runtime compatibility, sufficient memory and performance tuning. | Requires gated model access approval, licence review, model download and runtime compatibility. |

**Evidence limits:** Public model cards and vendor guides are not a substitute for the controlled LearnPath mini evaluation. No benchmark score from a model card is used as a LearnPath result.

## 4. Hard constraints and soft priorities

Hard constraints are gates; a candidate with an unresolved applicable hard constraint cannot be run on real project data or marked eligible.

| ID | Constraint | Type | Verification / threshold | Current status |
|---|---|---|---|---|
| H1 | Evaluation inputs must be authorised and contain no restricted catalogue records or personal data. | HARD | Synthetic practice excerpts only for this mini evaluation; no real unverified catalogue data. | PASS for the authored synthetic test set; recheck before any future data change. |
| H2 | Candidate must support text input and text output sufficient for grounded recommendation explanations. | HARD | Official model documentation must confirm text input/output and intended instruction use. | Documentary capability identified for A, B and C; implementation smoke test pending. |
| H3 | Model use and access path must be permitted. | HARD | Check provider/API terms or model licence, gated access, account permissions and intended use before execution. | A: unresolved terms/account; B: licence identified, local runtime unverified; C: licence/access review and gated access unresolved. No candidate is yet cleared for execution. |
| H4 | Candidate must be accessible in a controlled, reproducible environment. | HARD | Record exact model ID/revision, runtime, configuration and successful smoke test. | PENDING for all candidates. |
| S1 | Maximise task success and groundedness. | SOFT priority 1 | Highest score under the predefined 0/1 rubric; zero critical fabricated details is a non-negotiable acceptance condition. | N.R. |
| S2 | Minimise median latency, cost and engineering effort. | SOFT priority 2 | Measure under identical inputs and record actual cost basis; compare trade-offs. | N.R. |

**Eligibility decision:** All three candidates remain **UNRESOLVED / NOT CLEARED FOR EXECUTION** until H3 and H4 are verified. The synthetic test set is prepared, but a documentary shortlist is not the same as an eligible model run.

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

**No model calls have been executed for this report. The reproducible runner has now been committed at `notebooks/week5_model_selection.ipynb`; execution remains pending.** The result file `evaluation/week5_evaluation_results.csv` is a blank structured template with 30 candidate/item rows. Its blank output and metric fields are intentional; they are not zero scores.

| Candidate | Eligibility | Attempted | Task success | Median latency | Cost | Decision |
|---|---|---:|---|---|---|---|
| A — Qwen2.5-1.5B-Instruct | Unresolved (H3/H4) | 0 | N.R. | N.R. | N.R. | Not tested |
| B — SmolLM2-1.7B-Instruct | Unresolved (H4; local runtime not confirmed) | 0 | N.R. | N.R. | N.R. | Not tested |
| C — Llama 3.2 3B Instruct | Unresolved (H3/H4; gated access/licence/runtime) | 0 | N.R. | N.R. | N.R. | Not tested |

### Blocking evidence and next action

- Confirm whether Google Gemini API access and billing are available, and review current service/data handling terms. If not, do not send any project data.
- Confirm whether a local runtime and adequate compute are available for SmolLM2-1.7B-Instruct. Record machine/GPU/RAM and exact revision.
- For Llama, request gated access if required and review the Llama 3.2 Community License before use.
- Run a one-item smoke test for each candidate only after H3/H4 pass. Smoke tests do not count toward the 10-item evaluation.
- Run the complete 10-item set on at least two eligible candidates using identical settings. Update the CSV with outputs, scores, latency, errors and actual cost evidence.

## 7. Provisional decision and trade-offs

**No final model is selected in this version.** The evidence currently supports an approach, not a winning candidate:

- Adopt an existing pretrained instruction model with unchanged weights.
- Keep retrieval and ranking deterministic and separate from generation.
- Pass only the minimum retrieved catalogue fields needed for the response.
- Require the model to return structured fields and abstain when evidence is missing or conflicting.
- Validate every resource ID and source URL against the catalogue in application code; do not trust model-generated identifiers or links.
- Defer fine-tuning until a larger, verified and governed dataset exists and a repeatable failure demonstrates a need.

A final preferred model can only be selected after at least two candidates pass the hard filters and complete the same mini evaluation. If no two candidates can be made eligible, document the access attempts and retain a HOLD / unresolved decision rather than inventing a comparison.

## 8. Adaptation / intervention decision

**Initial intervention: controlled prompting and output validation.** Use a fixed prompt that instructs the model to rely only on the supplied evidence, preserve resource IDs and source fields, state when evidence is insufficient, and avoid adding unsupported details. Validate the response schema and catalogue references outside the model.

- RAG is part of the broader LearnPath architecture, but automatic retrieval integration is outside the Topic 5 lab boundary.
- Fine-tuning / PEFT is deferred because there is no verified training set or measured stable behaviour gap.
- If the model repeatedly fails the same rubric category after prompt and validation improvements, record the failure and reconsider the model or a task-specific intervention.

## 9. Revisit / swap triggers

Reopen this decision when any of the following occurs:

1. A candidate fails a hard constraint or its access, terms or licence change.
2. A candidate scores below the agreed mini-evaluation threshold or produces any critical fabricated resource detail.
3. The preferred candidate's median latency or actual cost is unacceptable under documented conditions.
4. A larger approved catalogue or evaluation set becomes available.
5. Topic 4 quality-gate status changes or catalogue verification conditions remain unresolved.
6. Topic 6 prompt/guardrail tests show a persistent behaviour gap.

## 10. Decision version and evidence register

| Field | Value |
|---|---|
| MSDR version | 0.1 — candidate-screening draft |
| Prepared | 2026-12-20 |
| Owner | Project author |
| Topic 3 audited output | `data/pipeline_v1/tabular/prepared_table.csv` |
| Matching manifest | `data/pipeline_v1/tabular/pipeline_manifest.json` |
| Topic 4 report | `docs/week4_data_quality_report.md` |
| Topic 4 gate | GO WITH CONDITIONS |
| Evaluation specification | `evaluation/week5_private_eval.json` |
| Evaluation results | `evaluation/week5_evaluation_results.csv` — blank template, no runs |
| Runner | `notebooks/week5_model_selection.ipynb` — committed; execution pending |

### Official candidate documentation

- Google. (2026). *Develop with Qwen2.5-1.5B-Instruct*. https://docs.cloud.google.com/gemini/platform/models/guides/gemini-3-5-flash-lite
- Google DeepMind. (2026). *Qwen2.5-1.5B-Instruct model card*. https://deepmind.google/models/model-cards/gemini-3-5-flash-lite/
- Hugging Face. (2024). *SmolLM2-1.7B-Instruct model card*. https://huggingface.co/HuggingFaceTB/SmolLM2-1.7B-Instruct
- Meta. (2024). *Llama 3.2 3B Instruct model card*. https://huggingface.co/meta-llama/Llama-3.2-3B-Instruct

---

**Current lab status:** Part A documentary comparison and Part B test specification drafted. Controlled execution, final candidate selection, PDF export and README verification remain outstanding.
