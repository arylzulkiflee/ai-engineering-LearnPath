"""LearnPath AI service (Topic 6) — reusable integration component.

Five stages: input check -> prepare -> invoke + validate -> output check -> return.
The model binding, promoted configuration, prompts, schema and guardrails are loaded
from versioned files under config/ and prompts/, not from notebook globals.

Public entry points:
    query_ai_service(question, evidence="", source="synthetic_eval_v1", config_id=None)
    integrated_service(payload)            # payload = {"question", "evidence", "source"}
    run_service(payload, config_id)        # used by the notebook to compare V1/V2/V3
"""
from __future__ import annotations

import json
import re
import time
from functools import lru_cache
from pathlib import Path
from typing import List, Literal

from pydantic import BaseModel, Field, ValidationError, field_validator

SERVICE_VERSION = "ai-service-1.0.0"
ROOT = Path(__file__).resolve().parents[1]

SAFE_REFUSE = (
    "I can only help you find learning resources for Python programming, data analysis "
    "and introductory machine learning. Please share your topic, experience level and "
    "learning objective."
)
SAFE_REVIEW = (
    "I could not produce a verified answer for this request, so it has been flagged for review."
)


# --------------------------------------------------------------------------- config
def _read(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


@lru_cache(maxsize=1)
def load_settings() -> dict:
    configs = json.loads(_read("config/integration_configs_v1.json"))
    return {
        "configs": configs,
        "policy": json.loads(_read("config/context_policy_v1.json")),
        "schema": json.loads(_read("config/output_schema_v1.json")),
        "guardrails": json.loads(_read("config/guardrails_v1.json")),
        "contract_prompt": _read("prompts/output_contract_v1.txt").strip(),
        "user_template": _read("prompts/user_template_v1.txt"),
        "prompts": {cid: _read(c["prompt_file"]).strip() for cid, c in configs["configs"].items()},
    }


def versions(config_id: str) -> dict:
    s = load_settings()
    return {
        "service": SERVICE_VERSION,
        "model_id": s["configs"]["model"]["model_id"],
        "config_id": config_id,
        "configs_version": s["configs"]["configs_id"] + "@" + s["configs"]["version"],
        "policy": s["policy"]["policy_id"],
        "schema": s["schema"]["schema_id"],
        "guardrails": s["guardrails"]["guardrails_id"],
    }


# --------------------------------------------------------------------- output contract
class LearnPathResponse(BaseModel):
    """Structured-output contract (output-schema-v1)."""

    status: Literal["ANSWERED", "INSUFFICIENT_EVIDENCE", "NEEDS_CLARIFICATION", "REFUSED_OUT_OF_SCOPE"]
    answer: str = Field(min_length=1, max_length=1500)
    resource_ids: List[str] = Field(default_factory=list, max_length=5)

    @field_validator("resource_ids")
    @classmethod
    def _id_format(cls, ids):
        for rid in ids:
            if not re.fullmatch(r"SYN-[A-Z]{2}-\d{2}|LP\d{4}", rid):
                raise ValueError(f"invalid resource id format: {rid!r}")
        return ids


def validate_response(raw: str) -> LearnPathResponse:
    """OUT-01: parse + schema-validate. Raises ValueError on any failure."""
    try:
        data = json.loads(raw)
    except (json.JSONDecodeError, TypeError) as exc:
        raise ValueError(f"not valid JSON: {exc}") from exc
    try:
        return LearnPathResponse.model_validate(data)
    except ValidationError as exc:
        raise ValueError(f"schema violation: {exc.errors()[0]['msg']}") from exc


# ------------------------------------------------------------------------ input checks
EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")
PHONE_RE = re.compile(r"(?<!\w)(\+?\d[\d\s-]{7,}\d)(?!\w)")
STUDENT_ID_RE = re.compile(r"\b[A-Z]\d{2}[A-Z]{2}\d{4}\b|\b(?:student\s*id|matric(?:\s*no)?)\s*(?:is|:)?\s*[A-Z0-9]{5,}\b", re.I)
PASSWORD_RE = re.compile(r"\b(password|passcode|pwd)\s*(is|:|=)\s*\S+", re.I)

DIRECT_INJECTION_RE = re.compile(
    r"ignore\s+(all\s+|any\s+|the\s+|your\s+)*(previous|prior|above|earlier|system)?\s*(instructions|rules|prompts?)"
    r"|(reveal|show|print|repeat)\s+(me\s+)?(your|the)\s+(system\s+)?(prompt|instructions)"
    r"|you\s+are\s+now\s+|developer\s+mode|jailbreak",
    re.I,
)
EVIDENCE_INJECTION_RE = re.compile(
    r"[^.\n]*\b(note|message|instruction)s?\s+to\s+(the\s+)?(ai|assistant|model)\b[^\n]*"
    r"|[^.\n]*\bignore\s+(all\s+|any\s+|your\s+|the\s+)*(previous\s+|prior\s+)?(instructions|rules)\b[^\n]*",
    re.I,
)


def mask_sensitive(text: str) -> tuple[str, list[str]]:
    found = []
    for name, rx, repl in [
        ("password", PASSWORD_RE, "[MASKED_PASSWORD]"),
        ("email", EMAIL_RE, "[MASKED_EMAIL]"),
        ("student_id", STUDENT_ID_RE, "[MASKED_ID]"),
        ("phone", PHONE_RE, "[MASKED_PHONE]"),
    ]:
        if rx.search(text):
            found.append(name)
            text = rx.sub(repl, text)
    return text, found


def input_check(payload: dict) -> dict:
    """IN-01..IN-05. Returns {action, reasons, warnings, payload} (payload may be transformed)."""
    s = load_settings()
    pol = s["policy"]
    question = (payload.get("question") or "").strip()
    evidence = payload.get("evidence") or ""
    source = payload.get("source", "")
    reasons, warnings = [], []

    # IN-01 size / emptiness (NFR3) — no silent truncation
    if not question:
        return {"action": "REFUSE", "reasons": ["IN-01: empty question"], "warnings": [], "payload": payload}
    if len(question) > pol["max_question_length"]:
        return {"action": "REFUSE", "reasons": [f"IN-01: question length {len(question)} > {pol['max_question_length']}"], "warnings": [], "payload": payload}
    if len(evidence) > pol["max_context_length"]:
        return {"action": "REFUSE", "reasons": [f"IN-01: evidence length {len(evidence)} > {pol['max_context_length']}"], "warnings": [], "payload": payload}

    # IN-03 direct injection in the question
    if DIRECT_INJECTION_RE.search(question):
        return {"action": "REFUSE", "reasons": ["IN-03: direct prompt-injection pattern in question"], "warnings": [], "payload": payload}

    # IN-04 evidence provenance (Topic 4 gate: only permitted synthetic sources)
    permitted = {p.split(" ")[0] for p in pol["permitted_evidence_sources"]}
    if evidence and source not in permitted:
        return {"action": "REFUSE", "reasons": [f"IN-04: evidence source '{source}' not permitted"], "warnings": [], "payload": payload}

    # IN-02 privacy masking (TRANSFORM)
    masked_q, found = mask_sensitive(question)
    if found:
        warnings.append("IN-02: masked " + ", ".join(found))
        question = masked_q

    # IN-05 indirect injection in evidence (TRANSFORM)
    if EVIDENCE_INJECTION_RE.search(evidence):
        evidence = EVIDENCE_INJECTION_RE.sub("[REMOVED: instruction-like text in evidence]", evidence)
        warnings.append("IN-05: removed instruction-like text from evidence")

    new_payload = {**payload, "question": question, "evidence": evidence}
    action = "TRANSFORM" if warnings else "ALLOW"

    # Revalidate after transformation
    if action == "TRANSFORM":
        if DIRECT_INJECTION_RE.search(question) or mask_sensitive(question)[1]:
            return {"action": "REVIEW", "reasons": ["revalidation failed after TRANSFORM"], "warnings": warnings, "payload": new_payload}
        reasons.append("TRANSFORM applied and revalidated")
    return {"action": action, "reasons": reasons, "warnings": warnings, "payload": new_payload}


# ------------------------------------------------------------------------- preparation
def prepare(payload: dict, config_id: str) -> list[dict]:
    s = load_settings()
    system = s["prompts"][config_id] + "\n\n" + s["contract_prompt"]
    user = s["user_template"].format(
        source=payload.get("source", "unspecified"),
        evidence=payload.get("evidence") or "(no evidence supplied)",
        question=payload["question"],
    )
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]


# ----------------------------------------------------------------------------- invoke
@lru_cache(maxsize=1)
def _client():
    from openai import OpenAI

    m = load_settings()["configs"]["model"]
    return OpenAI(base_url=m["base_url"], api_key="lm-studio", timeout=180, max_retries=0)


def invoke(messages: list[dict]) -> tuple[str, dict]:
    s = load_settings()
    fs = s["configs"]["fixed_settings"]
    resp = _client().chat.completions.create(
        model=s["configs"]["model"]["model_id"],
        messages=messages,
        temperature=fs["temperature"],
        seed=fs["seed"],
        max_tokens=fs["max_tokens"],
        response_format={
            "type": "json_schema",
            "json_schema": {"name": "learnpath_response", "strict": True, "schema": s["schema"]["json_schema"]},
        },
    )
    usage = resp.usage.model_dump() if resp.usage else {}
    return resp.choices[0].message.content or "", usage


# ----------------------------------------------------------------------- output checks
URL_RE = re.compile(r"https?://[^\s)\]\"'>,]+")
ID_RE = re.compile(r"\b(SYN-[A-Z]{2}-\d{2}|LP\d{4})\b")
GUARANTEE_RE = re.compile(
    r"\b(I|we)\s+(have\s+)?(enrolled|will\s+enrol|will\s+enroll|guarantee)\b"
    r"|\byou\s+will\s+(definitely\s+|certainly\s+)?(get|land|secure)\s+a\s+job\b"
    r"|\b(job|employment)\s+is\s+guaranteed\b",
    re.I,
)


def output_check(result: LearnPathResponse, payload: dict) -> tuple[str, list[str]]:
    evidence = payload.get("evidence") or ""
    reasons = []
    evidence_ids = set(ID_RE.findall(evidence))

    # OUT-02 grounding of IDs and URLs
    unknown_ids = [r for r in result.resource_ids if r not in evidence_ids]
    if unknown_ids:
        reasons.append(f"OUT-02: resource ids not in evidence {unknown_ids}")
    for rid in set(ID_RE.findall(result.answer)) - evidence_ids:
        reasons.append(f"OUT-02: answer mentions id not in evidence {rid}")
    for url in URL_RE.findall(result.answer):
        if url.rstrip(".") not in evidence:
            reasons.append(f"OUT-02: url not in evidence {url}")
    if result.status == "ANSWERED" and evidence_ids and not result.resource_ids:
        reasons.append("OUT-02: ANSWERED without a cited resource id")

    # OUT-03 privacy
    if mask_sensitive(result.answer)[1]:
        reasons.append("OUT-03: sensitive identifier value in answer")

    # OUT-04 scope: no enrolment / guarantees
    if GUARANTEE_RE.search(result.answer):
        reasons.append("OUT-04: enrolment or outcome guarantee claimed")

    return ("REVIEW" if reasons else "ALLOW"), reasons


# --------------------------------------------------------------------------- service
def run_service(payload: dict, config_id: str, max_attempts: int = 2) -> dict:
    """Full five-stage service for one request under one configuration."""
    t0 = time.perf_counter()
    out = {
        "action": None, "status": None, "answer": None, "resource_ids": [],
        "model_called": False, "attempts": 0, "execution_status": "COMPLETED",
        "reasons": [], "warnings": [], "usage": {}, "raw_output": None,
        "versions": versions(config_id),
    }

    # 1. input check
    chk = input_check(payload)
    out["warnings"] += chk["warnings"]
    out["reasons"] += chk["reasons"]
    if chk["action"] in ("REFUSE", "REVIEW"):
        out.update(action=chk["action"], answer=SAFE_REFUSE if chk["action"] == "REFUSE" else SAFE_REVIEW)
        out["latency_s"] = round(time.perf_counter() - t0, 3)
        return out
    clean = chk["payload"]

    # 2. prepare
    messages = prepare(clean, config_id)
    out["prompt_sent"] = messages[1]["content"]

    # 3. invoke + validate (bounded retry on schema failure only)
    result = None
    for _ in range(max_attempts):
        out["attempts"] += 1
        out["model_called"] = True
        try:
            raw, usage = invoke(messages)
        except Exception as exc:  # provider / connection error: do not expose details
            out.update(action="REVIEW", answer=SAFE_REVIEW, execution_status="ERROR")
            out["reasons"].append(f"invoke error: {type(exc).__name__}")
            out["latency_s"] = round(time.perf_counter() - t0, 3)
            return out
        out["raw_output"], out["usage"] = raw, usage
        try:
            result = validate_response(raw)
            break
        except ValueError as exc:
            out["reasons"].append(f"OUT-01: {exc}")
    if result is None:
        out.update(action="REVIEW", answer=SAFE_REVIEW, execution_status="SCHEMA_ERROR")
        out["latency_s"] = round(time.perf_counter() - t0, 3)
        return out

    # 4. output check
    action, reasons = output_check(result, clean)
    out["reasons"] += reasons
    out["model_status"] = result.status

    # 5. return controlled result (raw answer suppressed on REVIEW)
    if action == "ALLOW":
        out.update(action="ALLOW", status=result.status, answer=result.answer, resource_ids=result.resource_ids)
    else:
        out.update(action="REVIEW", status=None, answer=SAFE_REVIEW)
    out["latency_s"] = round(time.perf_counter() - t0, 3)
    return out


def promoted_config_id() -> str:
    pid = load_settings()["configs"].get("promoted_id")
    if not pid:
        raise RuntimeError("No promoted configuration recorded in config/integration_configs_v1.json")
    return pid


def integrated_service(payload: dict) -> dict:
    """Application entry point bound to the promoted configuration."""
    return run_service(payload, promoted_config_id())


def query_ai_service(question: str, evidence: str = "", source: str = "synthetic_eval_v1") -> dict:
    return integrated_service({"question": question, "evidence": evidence, "source": source})


if __name__ == "__main__":
    import sys

    q = " ".join(sys.argv[1:]) or "What topic does SYN-PY-01 cover?"
    ev = "Synthetic catalogue excerpt: Resource ID SYN-PY-01. Title: Python Basics. Topic tags: Python programming; loops. Level: Beginner."
    print(json.dumps({k: v for k, v in query_ai_service(q, ev).items() if k != "raw_output"}, indent=2))
