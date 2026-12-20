"""
Week 5 controlled local-model evaluation runner.

Run in Google Colab or a local environment with an approved Hugging Face
runtime. This script does not train or fine-tune models. It uses the same
10 synthetic evaluation items and prompt for each candidate.

Install (Colab):
    !pip install -q "transformers>=4.45" "accelerate>=0.34" torch

Run:
    python scripts/week5_model_selection.py

Outputs:
    evaluation/week5_model_outputs.jsonl
    evaluation/week5_evaluation_results.csv

Important:
- Uses only the synthetic evidence stored in week5_private_eval.json.
- Ground truth and scoring notes are never sent to the model.
- Review outputs manually against the predefined rubric and fill score_0_or_1.
- First model download and setup time are excluded from inference latency.
"""

from __future__ import annotations

import csv
import json
import os
import statistics
import time
from datetime import datetime, timezone
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
EVAL_PATH = ROOT / "evaluation" / "week5_private_eval.json"
CSV_PATH = ROOT / "evaluation" / "week5_evaluation_results.csv"
OUTPUT_PATH = ROOT / "evaluation" / "week5_model_outputs.jsonl"

CANDIDATES = [
    ("A", "Qwen/Qwen2.5-1.5B-Instruct"),
    ("B", "HuggingFaceTB/SmolLM2-1.7B-Instruct"),
]

SYSTEM_PROMPT = (
    "You are LearnPath, a learning-resource recommendation assistant. "
    "Use only the evidence supplied in the user message. Do not invent or "
    "infer resource titles, providers, URLs, prices, prerequisites, duration, "
    "certificates, learning outcomes, or other facts. If evidence is missing "
    "or conflicting, say so clearly. If no resource matches, say no match. "
    "Ask for clarification when required learner inputs are missing. "
    "Do not ask for personal or sensitive information. Keep the answer concise."
)

CSV_FIELDS = [
    "candidate_id", "model_id", "test_id", "attempt_status", "output",
    "score_0_or_1", "critical_fabrication", "latency_seconds",
    "input_tokens", "output_tokens", "estimated_cost_usd",
    "error_notes", "run_timestamp", "environment"
]


def load_items():
    with EVAL_PATH.open("r", encoding="utf-8") as f:
        items = json.load(f)
    if len(items) != 10:
        raise ValueError(f"Expected exactly 10 evaluation items; found {len(items)}")
    return items


def make_user_prompt(item):
    return (
        f"Question:\n{item['question']}\n\n"
        f"Evidence:\n{item['evidence']}\n\n"
        "Answer using only the evidence above."
    )


def load_model(model_id):
    tokenizer = AutoTokenizer.from_pretrained(model_id)
    model = AutoModelForCausalLM.from_pretrained(
        model_id,
        torch_dtype="auto",
        device_map="auto",
    )
    model.eval()
    return tokenizer, model


def generate(tokenizer, model, item):
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": make_user_prompt(item)},
    ]
    prompt = tokenizer.apply_chat_template(
        messages, tokenize=False, add_generation_prompt=True
    )
    inputs = tokenizer(prompt, return_tensors="pt")
    device = next(model.parameters()).device
    inputs = {k: v.to(device) for k, v in inputs.items()}

    if torch.cuda.is_available():
        torch.cuda.synchronize()
    started = time.perf_counter()
    with torch.inference_mode():
        generated = model.generate(
            **inputs,
            max_new_tokens=180,
            do_sample=False,
            pad_token_id=tokenizer.eos_token_id,
        )
    if torch.cuda.is_available():
        torch.cuda.synchronize()
    elapsed = time.perf_counter() - started

    new_tokens = generated[0][inputs["input_ids"].shape[1]:]
    answer = tokenizer.decode(new_tokens, skip_special_tokens=True).strip()
    return answer, elapsed, int(inputs["input_ids"].shape[1]), int(new_tokens.shape[0])


def main():
    items = load_items()
    env = (
        f"python={os.sys.version.split()[0]}; torch={torch.__version__}; "
        f"cuda={torch.cuda.is_available()}; device="
        f"{torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU'}"
    )
    timestamp = datetime.now(timezone.utc).isoformat()
    rows = []
    output_records = []

    for candidate_id, model_id in CANDIDATES:
        print(f"Loading {model_id} ...")
        try:
            tokenizer, model = load_model(model_id)
        except Exception as exc:
            print(f"LOAD ERROR for {model_id}: {type(exc).__name__}: {exc}")
            for item in items:
                rows.append({
                    "candidate_id": candidate_id, "model_id": model_id,
                    "test_id": item["id"], "attempt_status": "ERROR",
                    "error_notes": f"Model load failed: {type(exc).__name__}: {exc}",
                    "run_timestamp": timestamp, "environment": env,
                })
            continue

        for item in items:
            try:
                answer, latency, input_tokens, output_tokens = generate(
                    tokenizer, model, item
                )
                rows.append({
                    "candidate_id": candidate_id,
                    "model_id": model_id,
                    "test_id": item["id"],
                    "attempt_status": "OK",
                    "output": answer,
                    "score_0_or_1": "",
                    "critical_fabrication": "",
                    "latency_seconds": round(latency, 4),
                    "input_tokens": input_tokens,
                    "output_tokens": output_tokens,
                    "estimated_cost_usd": "N/A (local inference; compute TCO not priced)",
                    "error_notes": "",
                    "run_timestamp": timestamp,
                    "environment": env,
                })
                output_records.append({
                    "candidate_id": candidate_id,
                    "model_id": model_id,
                    "test_id": item["id"],
                    "output": answer,
                    "latency_seconds": round(latency, 4),
                    "input_tokens": input_tokens,
                    "output_tokens": output_tokens,
                    "run_timestamp": timestamp,
                    "environment": env,
                })
                print(f"{candidate_id} {item['id']}: OK ({latency:.2f}s)")
            except Exception as exc:
                rows.append({
                    "candidate_id": candidate_id,
                    "model_id": model_id,
                    "test_id": item["id"],
                    "attempt_status": "ERROR",
                    "error_notes": f"{type(exc).__name__}: {exc}",
                    "run_timestamp": timestamp,
                    "environment": env,
                })
                print(f"{candidate_id} {item['id']}: ERROR ({exc})")

        del model, tokenizer
        if torch.cuda.is_available():
            torch.cuda.empty_cache()

    # Keep the evaluation results schema consistent with the repository template.
    with CSV_PATH.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_FIELDS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)

    with OUTPUT_PATH.open("w", encoding="utf-8") as f:
        for record in output_records:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")

    print(f"Saved {len(rows)} result rows to {CSV_PATH}")
    print(f"Saved {len(output_records)} successful outputs to {OUTPUT_PATH}")
    for candidate_id, model_id in CANDIDATES:
        successful = [r for r in rows if r.get("candidate_id") == candidate_id and r.get("attempt_status") == "OK"]
        latencies = [r["latency_seconds"] for r in successful]
        if latencies:
            print(
                f"{model_id}: {len(successful)}/10 successful; "
                f"median latency={statistics.median(latencies):.4f}s"
            )
        else:
            print(f"{model_id}: no successful inference calls")

    print("\nMANUAL SCORING REQUIRED:")
    print("Compare each output to evaluation/week5_private_eval.json ground_truth and scoring_note.")
    print("Fill score_0_or_1 and critical_fabrication in the CSV. Do not score failed calls as correct.")


if __name__ == "__main__":
    main()
