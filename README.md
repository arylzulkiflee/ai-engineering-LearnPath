# LearnPath: An Evidence-Based AI Learning Resource Recommendation System Using Retrieval-Augmented Generation

> Recommends free courses, tutorials, and documentation that match a learner's topic and level,
> grounded in an approved resource catalogue and explaining why each resource was picked.

## Problem Statement

Free learning resources for Python, data analysis, and introductory machine learning are scattered across different platforms, making it difficult for beginners to find materials that match their skill levels and learning goals. Manually searching and comparing resources can also be time-consuming.

LearnPath uses Retrieval-Augmented Generation (RAG) to recommend suitable free learning resources from an approved catalogue based on learners' topics, experience levels, and goals. It also provides evidence-based explanations for each recommendation, helping learners find relevant and reliable learning materials more efficiently.

## Evidence of the Problem

- Interviews with 12 STEM students found that online learning resources were often disorganized and there were too many choices. Students struggled to assess trustworthiness and usefulness (Nguyen et al., 2022).
- A 2025 Malaysian ODL study identified information overload and difficulties independently finding relevant learning resources among students.

## Related Work / Existing Approaches

- [Coursera](https://www.coursera.org/) provides online courses, professional certificates, and learning programmes. It helps learners discover educational content based on their interests and learning goals. However, its recommendations mainly focus on courses available within its own platform rather than a broader catalogue of learning resources.
- [Class Central](https://www.classcentral.com/) collects courses from many providers with filters for level, duration, language, and free or paid options, plus reviews. Learners still choose filters and read reviews, and results do not necessarily explain why a course fits.
- Li et al. (2025) conducted a systematic survey of RAG applications in education, reviewing 51 studies. Their research found that RAG can support interactive learning systems, educational content generation, and personalized learning.

## Engineering Gap

AI-generated recommendations may include irrelevant or unsupported information if they are not grounded in verified resource data. LearnPath addresses this by retrieving from an approved catalogue and requiring explanations to be grounded in the retrieved evidence.

## Project Objectives

1. Develop a RAG-based AI learning resource recommendation system that retrieves information from an approved catalogue of free learning resources.
2. Implement a personalized recommendation mechanism that matches learning resources to users' selected topics, experience levels, and learning objectives.
3. Evaluate the system's recommendation relevance, matching accuracy, and reliability of AI-generated explanations based on retrieved information.

## Target Users

Beginner to intermediate university students learning programming and data skills outside class.

## Data Sources

- [Automate the Boring Stuff with Python](https://automatetheboringstuff.com/)
- [Python Data Science Handbook](https://github.com/jakevdp/PythonDataScienceHandbook)
- [scikit-learn documentation](https://scikit-learn.org/)

## Repository Structure

| Folder | Purpose |
|--------|---------|
| `docs/` | Project scope, requirements, decisions, and reports |
| `data/` | Prepared catalogue data and pipeline manifests |
| `src/` | Application code |
| `notebooks/` | Data pipeline and model experiments |
| `evaluation/` | Private test sets and evaluation results |
| `prompts/` | Prompt versions |

## Weekly Progress

| Week | Focus | Deliverable | Status |
| --- | --- | --- | --- |
| W1 | System map and project scope | README and project scope documents | ✅ Complete |
| W2 | Requirements, evaluation criteria, and V1 system architecture | `docs/week2_requirements.md`, `docs/week2_evaluation_criteria.md`, `docs/week2_architecture_decisions.md`, `docs/week2_architecture_v1.png` | ✅ Complete |
| W3 | Tabular data engineering and repeatable preparation | `notebooks/week_3_pipeline.ipynb`, `docs/week3_data_inventory.md`, `docs/week3_pipeline_decisions.md`, prepared CSV, `data/week3_manifest.json`, pipeline architecture diagram | ✅ Complete |
| W4 | Data quality assessment, coverage/bias review, and quality gate | [Topic 4 Lab Report](docs/Topic_4_Lab_Report.md) | ✅ Complete — GO WITH CONDITIONS |
| W5 | Model selection: build, buy, adopt, or adapt | [Model Selection Decision Record](docs/week5_model_selection_decision_record.md), [10-item private evaluation set](evaluation/week5_private_eval.json), [actual evaluation results](evaluation/week5_evaluation_results_actual.csv), [model selection notebook](notebooks/week5_model_selection.ipynb) | 🟡 Evaluation run completed; decision remains provisional |

## Week 5 Model Evaluation — Preliminary Results

Two pretrained instruction models were tested against the same 10-item synthetic evaluation set in a Google Colab environment using a Tesla T4 GPU. The recorded results are:

| Candidate | Model | Task-success score | Mean latency |
|---|---|---:|---:|
| A | `Qwen/Qwen2.5-1.5B-Instruct` | 7/10 (70%) | 2.48 s |
| B | `HuggingFaceTB/SmolLM2-1.7B-Instruct` | 6/10 (60%) | 0.84 s |

These are preliminary scores from a small, manually scored evaluation set. They are not a full-system Relevant@K result and should not be treated as proof that either model meets the project's overall quality targets. The actual 20 model responses were reviewed against their synthetic evidence. No critical fabricated resource details were found (0/10 for each model); the audited CSV records `NO` for all 20 outputs. This result is limited to the small synthetic test and is not a general guarantee. Unsupported generalisations and task-quality failures remain, so the model-selection decision is still provisional.

The Week 5 experiment uses synthetic excerpts only. The catalogue records prepared in Week 3 remain marked `needs_review`; provider metadata, live availability, and licence terms require verification before the catalogue is used for external recommendations or production.

## Current Project Boundaries

- Recommendations must be traceable to records in the approved catalogue.
- Retrieval, ranking, and source-field validation should remain deterministic application components; the language model generates explanations from supplied evidence.
- If the catalogue does not contain sufficient evidence, the system should return a no-match or limited-results response rather than inventing details.
- The current 20-record catalogue is a prototype dataset, not a complete or fully verified resource catalogue.
