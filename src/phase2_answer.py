import json
import os
import re
import time
import urllib.request

from phase2_auth import verify_token
from phase2_evidence import build_evidence
from phase2_policy import inspect_text
from phase2_tools import _audit

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
CHEAP_MODEL = os.getenv("PHASE2_CHEAP_MODEL", "llama3.2:1b")
QUALITY_MODEL = os.getenv("PHASE2_QUALITY_MODEL", "llama3.2:3b")
HIGH_RISK = {"legal", "security", "incident", "finance", "payment", "compliance", "critical", "production"}

def choose_model(query: str) -> tuple[str, str]:
    words = set(re.findall(r"[a-z]+", query.lower()))
    if words & HIGH_RISK:
        return QUALITY_MODEL, "high_risk"
    if len(query) > 180 or query.count("?") > 1:
        return QUALITY_MODEL, "complex"
    return CHEAP_MODEL, "simple"

def _call_ollama(model: str, query: str, results: list[dict]) -> dict:
    evidence = "\n".join(f"[{x['chunk_id']}] {x['text']}" for x in results[:5])
    prompt = f"""Answer using only the evidence below.
Rules:
- Answer in 1 or 2 short sentences.
- Return JSON with fields "answer" and "citations".
- Put exact evidence IDs in "citations". Do not invent IDs.
- Do not add facts not present in the evidence.
- If evidence does not answer, answer: I do not have permitted evidence to answer that. Use empty citations.

Question: {query}

Evidence:
{evidence}
"""
    allowed_ids = [x["chunk_id"] for x in results[:5]]
    payload = {
        "model": model,
        "stream": False,
        "messages": [{"role": "user", "content": prompt}],
        "format": {
            "type": "object",
            "properties": {
                "answer": {"type": "string"},
                "citations": {
                    "type": "array",
                    "items": {"type": "string", "enum": allowed_ids},
                    "minItems": 1,
                    "maxItems": 3,
                },
            },
            "required": ["answer", "citations"],
            "additionalProperties": False,
        },
        "options": {"temperature": 0, "num_predict": 180},
    }
    req = urllib.request.Request(
        f"{OLLAMA_URL}/api/chat",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
    )
    started = time.perf_counter()
    with urllib.request.urlopen(req, timeout=60) as response:
        data = json.loads(response.read())
    raw = data["message"]["content"].strip()
    try:
        parsed = json.loads(raw)
        citations = parsed.get("citations", [])
        text = parsed.get("answer", "").strip()
        if citations:
            text += " " + " ".join(f"[{x}]" for x in citations)
    except Exception:
        citations, text = [], raw
    return {
        "text": text,
        "citations": citations,
        "prompt_tokens": data.get("prompt_eval_count", 0),
        "output_tokens": data.get("eval_count", 0),
        "latency_ms": round((time.perf_counter() - started) * 1000),
    }

def _valid_citations(text: str, allowed: set[str]) -> list[str]:
    found = re.findall(r"\[([A-Z]{2}-\d{3}-C\d+)\]", text)
    return found if found and set(found) <= allowed else []

def answer_question(token: str, query: str) -> dict:
    user = verify_token(token)
    policy = inspect_text(query)
    if not policy["allowed"]:
        _audit(user["sub"], user["role"], "answer_question", "policy_blocked", policy["redacted_text"])
        return {
            "subject": user["sub"], "role": user["role"], "status": "refuse",
            "reason": "policy_blocked", "citations": [], "model": None,
            "route_reason": "policy_blocked", "prompt_tokens": 0,
            "output_tokens": 0, "latency_ms": 0, "estimated_cost_usd": 0.0,
            "escalated": False, "fallback": False,
            "answer": "I do not have permitted evidence to answer that.",
        }
    query = policy["redacted_text"]
    evidence = build_evidence(query, role=user["role"], limit=10)
    base = {
        "subject": user["sub"],
        "role": user["role"],
        "status": evidence["status"],
        "citations": evidence["citations"][:5],
        "model": None,
        "route_reason": evidence["status"],
        "prompt_tokens": 0,
        "output_tokens": 0,
        "latency_ms": 0,
        "estimated_cost_usd": 0.0,
        "escalated": False,
        "fallback": False,
    }

    if evidence["status"] == "refuse":
        base["answer"] = "I do not have permitted evidence to answer that."
        base["citations"] = []
        _audit(user["sub"], user["role"], "answer_question", "refuse", query)
        return base

    if evidence["status"] == "conflict":
        seen, lines = set(), []
        for item in evidence["results"]:
            if item.get("conflict_group") in evidence["conflict_groups"] and item["doc_id"] not in seen:
                seen.add(item["doc_id"])
                lines.append(f"- {item['text']} [{item['chunk_id']}]")
        base["answer"] = "Active documents conflict. Both rules need owner review:\n" + "\n".join(lines)
        base["citations"] = re.findall(r"\[([A-Z]{2}-\d{3}-C\d+)\]", base["answer"])
        _audit(user["sub"], user["role"], "answer_question", "conflict", query)
        return base

    model, reason = choose_model(query)
    allowed = {x["chunk_id"] for x in evidence["results"][:5]}
    result = _call_ollama(model, query, evidence["results"])
    citations = _valid_citations(result["text"], allowed)

    if not citations and model == CHEAP_MODEL:
        model, reason = QUALITY_MODEL, "citation_check_failed"
        escalated = _call_ollama(model, query, evidence["results"])
        result = {
            "text": escalated["text"],
            "prompt_tokens": result["prompt_tokens"] + escalated["prompt_tokens"],
            "output_tokens": result["output_tokens"] + escalated["output_tokens"],
            "latency_ms": result["latency_ms"] + escalated["latency_ms"],
        }
        citations = _valid_citations(result["text"], allowed)
        base["escalated"] = True

    if citations:
        base.update({
            "answer": result["text"],
            "citations": citations,
            "model": model,
            "route_reason": reason,
            "prompt_tokens": result["prompt_tokens"],
            "output_tokens": result["output_tokens"],
            "latency_ms": result["latency_ms"],
        })
    else:
        top = evidence["results"][0]
        base.update({
            "answer": f"{top['text']} [{top['chunk_id']}]",
            "citations": [top["chunk_id"]],
            "model": model,
            "route_reason": "extractive_fallback",
            "prompt_tokens": result["prompt_tokens"],
            "output_tokens": result["output_tokens"],
            "latency_ms": result["latency_ms"],
            "fallback": True,
        })

    _audit(user["sub"], user["role"], "answer_question", "answer_ready", query)
    return base
