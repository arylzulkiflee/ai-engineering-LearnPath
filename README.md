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
| W5 | Model selection: build, buy, adopt, or adapt | [Model Selection Decision Record](docs/week5_model_selection_decision_record.md), [10-item private evaluation set](evaluation/week5_private_eval.json), [actual evaluation results](evaluation/week5_evaluation_results_actual.csv), [model selection notebook](notebooks/week5_model_selection.ipynb) | ✅ Complete |

| W6 | AI integration: prompt engineering, structured outputs and guardrails | [Integration report](docs/week6_integration_report.md), [AI service](src/ai_service.py), [integration bundle](config/integration_bundle_v1.json) | ⚠️ Prototype evaluation — provisional; detailed results and private test data are retained locally |

## Current model selection (Week 5 v0.5)

The provisionally selected model is `qwen/qwen3.5-9b` (GGUF Q4_K_M), running locally in LM Studio with JSON-schema constrained output. It supersedes Qwen2.5-1.5B-Instruct for Topic 6 onward. Candidate C scored 10/10 on the ten-item synthetic Topic 5 protocol, with draft scores pending author review. Different hardware and output format mean this is not a like-for-like comparison. Production approval still requires a larger evaluation, revision pinning, and licence review.
