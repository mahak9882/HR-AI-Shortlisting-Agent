"""
LLM client factory.
Supports OpenAI GPT-4o, Google Gemini, and Mistral. Swap via LLM_PROVIDER env var.
All calls use structured JSON mode to reduce hallucination risk.
"""

import json
import logging
import re
from typing import Any

logger = logging.getLogger(__name__)


def _clean_json(text: str) -> str:
    """Strip markdown code fences that some LLMs add despite instructions."""
    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    return text.strip()


class LLMClient:
    """Unified LLM client wrapping OpenAI, Gemini, and Mistral."""

    def __init__(self, provider: str, model: str, api_key: str):
        self.provider = provider.lower()
        self.model = model
        self.api_key = api_key
        self._client = self._build_client()

    def _build_client(self):
        if self.provider == "openai":
            from openai import AsyncOpenAI
            return AsyncOpenAI(api_key=self.api_key)
        elif self.provider == "gemini":
            import google.generativeai as genai
            genai.configure(api_key=self.api_key)
            return genai.GenerativeModel(self.model)
        elif self.provider == "mistral":
            from mistralai.client import MistralClient
            return MistralClient(api_key=self.api_key)
        else:
            raise ValueError(f"Unknown LLM provider: {self.provider}")

    async def chat(self, system: str, user: str, temperature: float = 0.1) -> dict[str, Any]:
        """
        Send a chat completion and parse JSON response.
        Low temperature (0.1) reduces hallucination in scoring tasks.
        """
        raw = await self._raw_call(system, user, temperature)
        cleaned = _clean_json(raw)
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError as e:
            logger.error(f"JSON parse error. Raw output: {cleaned[:500]}")
            raise ValueError(f"LLM returned non-JSON response: {e}") from e

    async def _raw_call(self, system: str, user: str, temperature: float) -> str:
        if self.provider == "openai":
            response = await self._client.chat.completions.create(
                model=self.model,
                temperature=temperature,
                response_format={"type": "json_object"},  # enforces JSON mode
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user",   "content": user},
                ],
            )
            return response.choices[0].message.content

        elif self.provider == "gemini":
            # Gemini uses combined prompt
            prompt = f"SYSTEM: {system}\n\nUSER: {user}"
            response = await self._client.generate_content_async(
                prompt,
                generation_config={"temperature": temperature, "response_mime_type": "application/json"},
            )
            return response.text

        elif self.provider == "mistral":
            # Mistral API call (synchronous)
            response = self._client.chat(
                model=self.model,
                temperature=temperature,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user",   "content": user},
                ],
                response_format={"type": "json_object"},
            )
            return response.choices[0].message.content

        raise ValueError("No provider matched")


def get_llm_client() -> LLMClient:
    """Dependency-injection-friendly factory reading from settings."""
    from config import get_settings
    s = get_settings()
    provider = s.llm_provider.lower().strip()
    logger.info(f"Resolved LLM provider: {provider}")
    if provider == "gemini":
        return LLMClient("gemini", s.gemini_model, s.gemini_api_key)
    elif provider == "mistral":
        return LLMClient("mistral", s.mistral_model, s.mistral_api_key)
    return LLMClient("openai", s.openai_model, s.openai_api_key)
