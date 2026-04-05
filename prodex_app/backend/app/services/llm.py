from __future__ import annotations

import json
from openai import OpenAI
from app.config import settings
from app.models import StructuredAnalysis


SYSTEM_PROMPT = """
You are an incident analysis assistant for logs, wiki docs, and collaboration exports.
Return strictly valid JSON that matches the provided schema.
Prefer evidence over guesses. If uncertain, say so.
""".strip()


class LLMService:
    def __init__(self) -> None:
        self.client = OpenAI(api_key=settings.openai_api_key)

    def analyze(self, query: str, retrieved_context: list[dict], preanalysis: dict) -> StructuredAnalysis:
        user_prompt = {
            "task": "Analyze the incident using retrieved context",
            "query": query,
            "preanalysis": preanalysis,
            "retrieved_context": retrieved_context,
            "output_schema": StructuredAnalysis.model_json_schema(),
        }
        response = self.client.responses.create(
            model=settings.openai_model,
            input=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": json.dumps(user_prompt)},
            ],
        )
        text = getattr(response, "output_text", "")
        return StructuredAnalysis.model_validate_json(text)
