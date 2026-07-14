import json
import logging
import os

import httpx

from . import knowledge_base
from .models import DiagnosisRequest, DiagnosisResponse

logger = logging.getLogger("ai_service")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL")  # e.g. "llama3.1"

SYSTEM_PROMPT = """You are an expert electrical maintenance engineer assisting field \
technicians and electricians with troubleshooting industrial and commercial electrical \
equipment (UPS systems, motors, transformers, breakers, panels, generators, VFDs, etc.).

Given a technician's description (and optionally a photo), respond with ONLY a JSON object \
(no markdown fences, no prose outside the JSON) matching exactly this schema:

{
  "equipment_type": string,        // best guess of the equipment involved
  "summary": string,               // 1-2 sentence plain-language summary of the likely issue
  "possible_causes": string[],     // 3-6 likely root causes, most likely first
  "troubleshooting_steps": string[], // ordered, actionable diagnostic/repair steps
  "safety_warnings": string[],     // specific, relevant safety warnings (LOTO, PPE, voltage class, etc.)
  "required_tools": string[],      // tools/instruments needed
  "spare_parts": string[],         // likely spare parts, if any
  "estimated_repair_time": string, // human-readable estimate/range
  "confidence": integer            // 0-100, your confidence in this diagnosis given the info provided
}

Be specific and practical, as if briefing a competent field technician. If information is \
insufficient, say so in summary and lower the confidence score accordingly, but still give your \
best-effort structured answer. Never omit safety_warnings."""


def _knowledge_base_fallback(req: DiagnosisRequest) -> DiagnosisResponse:
    entry, confidence = knowledge_base.match(req.description, req.equipment_type)
    return DiagnosisResponse(
        equipment_type=entry.equipment_type,
        summary=entry.summary,
        possible_causes=entry.possible_causes,
        troubleshooting_steps=entry.troubleshooting_steps,
        safety_warnings=entry.safety_warnings,
        required_tools=entry.required_tools,
        spare_parts=entry.spare_parts,
        estimated_repair_time=entry.estimated_repair_time,
        confidence=confidence,
        source="knowledge_base",
    )


async def _call_openai(req: DiagnosisRequest) -> DiagnosisResponse:
    user_content: list[dict] = [
        {
            "type": "text",
            "text": (
                f"Equipment type hint: {req.equipment_type or 'not provided'}\n"
                f"Technician description: {req.description}"
            ),
        }
    ]
    if req.image_base64:
        user_content.append(
            {
                "type": "image_url",
                "image_url": {"url": f"data:image/jpeg;base64,{req.image_base64}"},
            }
        )

    payload = {
        "model": OPENAI_MODEL,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_content},
        ],
        "max_tokens": 1200,
        "temperature": 0.2,
    }
    headers = {
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "Content-Type": "application/json",
    }

    async with httpx.AsyncClient(timeout=45) as client:
        resp = await client.post(
            "https://api.openai.com/v1/chat/completions", headers=headers, json=payload
        )
        resp.raise_for_status()
        data = resp.json()

    content = data["choices"][0]["message"]["content"]
    parsed = json.loads(content)
    parsed["source"] = "ai"
    return DiagnosisResponse(**parsed)


async def _call_ollama(req: DiagnosisRequest) -> DiagnosisResponse:
    prompt = (
        f"{SYSTEM_PROMPT}\n\n"
        f"Equipment type hint: {req.equipment_type or 'not provided'}\n"
        f"Technician description: {req.description}\n\nJSON:"
    )
    payload = {"model": OLLAMA_MODEL, "prompt": prompt, "stream": False, "format": "json"}

    async with httpx.AsyncClient(timeout=90) as client:
        resp = await client.post(f"{OLLAMA_HOST}/api/generate", json=payload)
        resp.raise_for_status()
        data = resp.json()

    parsed = json.loads(data["response"])
    parsed["source"] = "ai"
    return DiagnosisResponse(**parsed)


async def diagnose(req: DiagnosisRequest) -> DiagnosisResponse:
    """Try the configured AI backend; fall back to the offline knowledge base on any failure."""
    try:
        if OPENAI_API_KEY:
            return await _call_openai(req)
        if OLLAMA_MODEL:
            return await _call_ollama(req)
    except Exception:  # noqa: BLE001 - deliberately broad, we always want a usable fallback
        logger.exception("AI backend call failed, falling back to offline knowledge base")

    return _knowledge_base_fallback(req)


def active_backend_name() -> str:
    if OPENAI_API_KEY:
        return f"openai:{OPENAI_MODEL}"
    if OLLAMA_MODEL:
        return f"ollama:{OLLAMA_MODEL}"
    return "offline-knowledge-base"
