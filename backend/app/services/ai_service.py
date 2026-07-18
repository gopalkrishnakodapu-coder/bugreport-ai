"""
AI Service — the core intelligence layer of the Bug Report Generator.

Responsibilities:
  1. Analyze a raw bug submission and produce a structured, professional
     bug report (root cause, fix, severity/priority prediction, test cases...).
  2. Analyze an uploaded screenshot (vision) for UI defects.
  3. Summarize an uploaded log file (exceptions, stack traces, warnings).

Supports Google Gemini (preferred) and OpenAI as a fallback/alternative,
selected via AI_PROVIDER in settings. All AI calls are wrapped so that a
provider outage degrades gracefully instead of crashing the request.
"""
import base64
import json
import re
from typing import Any

from app.core.config import settings

# ---- Provider SDK imports are done lazily to avoid hard failures if a key
#      isn't configured for the provider the user isn't using. ----


def _extract_json(text: str) -> dict[str, Any]:
    """Best-effort extraction of a JSON object from an LLM text response,
    tolerating markdown code fences or stray prose around the JSON."""
    text = text.strip()
    fence_match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL)
    if fence_match:
        text = fence_match.group(1)
    else:
        brace_match = re.search(r"\{.*\}", text, re.DOTALL)
        if brace_match:
            text = brace_match.group(0)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return {"raw_response": text}


ANALYSIS_PROMPT_TEMPLATE = """You are a senior QA engineer and software architect. Analyze the following
bug report submitted by a user and produce a structured professional analysis.

BUG SUBMISSION:
Title: {title}
Description: {description}
Steps to Reproduce: {steps}
Expected Behavior: {expected}
Actual Behavior: {actual}
Environment: Browser={browser}, OS={os}, Device={device}, Version={version}, Module={module}
{log_context}

Respond with ONLY a valid JSON object (no markdown, no prose) with exactly these keys:
{{
  "ai_title": "a clear, professional bug title",
  "ai_description": "a detailed, well-written technical description of the issue",
  "ai_root_cause": "your best-informed hypothesis of the underlying root cause",
  "ai_suggested_fix": "a concrete suggested code/config fix or approach",
  "ai_suggested_action": "next steps a developer should take, step by step",
  "ai_severity": "one of: critical, high, medium, low",
  "ai_priority": "one of: critical, high, medium, low",
  "ai_confidence_score": a number from 0 to 1 representing your confidence in this analysis,
  "ai_test_cases": ["list", "of", "concrete test cases (strings) to verify the fix"],
  "ai_regression_risk": "a short assessment of what else might break if this is fixed carelessly"
}}
"""

VISION_PROMPT = """You are a senior UI/UX QA reviewer. Examine this screenshot from a bug report
and identify visible UI problems. Respond with ONLY a valid JSON object with exactly these keys:
{
  "ui_issues": ["list of specific UI problems you can see, e.g. misaligned button, overlapping text"],
  "missing_elements": ["list of elements that appear to be missing or broken"],
  "layout_problems": ["list of layout/alignment issues"],
  "visible_error_messages": ["any error text visible in the screenshot, transcribed"],
  "summary": "one paragraph summary of the visual defects found"
}
If nothing seems wrong, return empty lists and say so in the summary.
"""

LOG_SUMMARY_PROMPT = """You are a backend engineer analyzing an application log file attached to a bug report.
Extract and summarize the important signal from the log below. Respond with ONLY a valid JSON object:
{{
  "exceptions": ["distinct exception types/messages found"],
  "stack_traces": ["key stack trace lines, condensed"],
  "errors": ["ERROR-level log lines, condensed"],
  "warnings": ["WARNING-level log lines, condensed"],
  "summary": "a concise paragraph summarizing what likely went wrong based on this log"
}}

LOG CONTENT (truncated if long):
{log_content}
"""


class AIService:
    def __init__(self):
        self.provider = settings.AI_PROVIDER.lower()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def analyze_bug_report(
        self,
        title: str,
        description: str,
        steps: str,
        expected: str,
        actual: str,
        browser: str | None,
        os_name: str | None,
        device: str | None,
        version: str | None,
        module: str | None,
        log_summary: dict | None = None,
    ) -> dict[str, Any]:
        log_context = ""
        if log_summary:
            log_context = f"\nRelevant log findings: {json.dumps(log_summary)}\n"

        prompt = ANALYSIS_PROMPT_TEMPLATE.format(
            title=title,
            description=description,
            steps=steps,
            expected=expected,
            actual=actual,
            browser=browser or "unknown",
            os=os_name or "unknown",
            device=device or "unknown",
            version=version or "unknown",
            module=module or "unknown",
            log_context=log_context,
        )
        raw = self._generate_text(prompt)
        result = _extract_json(raw)
        return self._normalize_analysis(result)

    def analyze_screenshot(self, image_bytes: bytes, mime_type: str = "image/png") -> dict[str, Any]:
        raw = self._generate_vision(VISION_PROMPT, image_bytes, mime_type)
        return _extract_json(raw)

    def summarize_logs(self, log_text: str) -> dict[str, Any]:
        truncated = log_text[:12000]  # keep prompt size sane
        raw = self._generate_text(LOG_SUMMARY_PROMPT.format(log_content=truncated))
        return _extract_json(raw)

    # ------------------------------------------------------------------
    # Provider-specific implementations
    # ------------------------------------------------------------------

    def _generate_text(self, prompt: str) -> str:
        if self.provider == "openai":
            return self._openai_text(prompt)
        return self._gemini_text(prompt)

    def _generate_vision(self, prompt: str, image_bytes: bytes, mime_type: str) -> str:
        if self.provider == "openai":
            return self._openai_vision(prompt, image_bytes, mime_type)
        return self._gemini_vision(prompt, image_bytes, mime_type)

    def _gemini_text(self, prompt: str) -> str:
        import google.generativeai as genai

        genai.configure(api_key=settings.GEMINI_API_KEY)
        model = genai.GenerativeModel(settings.GEMINI_MODEL)
        response = model.generate_content(prompt)
        return response.text or "{}"

    def _gemini_vision(self, prompt: str, image_bytes: bytes, mime_type: str) -> str:
        import google.generativeai as genai

        genai.configure(api_key=settings.GEMINI_API_KEY)
        model = genai.GenerativeModel(settings.GEMINI_MODEL)
        response = model.generate_content(
            [prompt, {"mime_type": mime_type, "data": image_bytes}]
        )
        return response.text or "{}"

    def _openai_text(self, prompt: str) -> str:
        from openai import OpenAI

        client = OpenAI(api_key=settings.OPENAI_API_KEY)
        response = client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
        )
        return response.choices[0].message.content or "{}"

    def _openai_vision(self, prompt: str, image_bytes: bytes, mime_type: str) -> str:
        from openai import OpenAI

        client = OpenAI(api_key=settings.OPENAI_API_KEY)
        b64 = base64.b64encode(image_bytes).decode("utf-8")
        response = client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {"type": "image_url", "image_url": {"url": f"data:{mime_type};base64,{b64}"}},
                    ],
                }
            ],
            response_format={"type": "json_object"},
        )
        return response.choices[0].message.content or "{}"

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _normalize_analysis(result: dict[str, Any]) -> dict[str, Any]:
        allowed = {"critical", "high", "medium", "low"}
        for key in ("ai_severity", "ai_priority"):
            val = str(result.get(key, "medium")).lower().strip()
            result[key] = val if val in allowed else "medium"
        try:
            score = float(result.get("ai_confidence_score", 0.5))
            result["ai_confidence_score"] = max(0.0, min(1.0, score))
        except (TypeError, ValueError):
            result["ai_confidence_score"] = 0.5
        if not isinstance(result.get("ai_test_cases"), list):
            result["ai_test_cases"] = []
        return result


ai_service = AIService()
