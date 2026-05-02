"""Gemini client wrapper with a stable interface."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class GeminiClient:
    """Thin Gemini wrapper used via the provider router."""

    model: str
    api_key: str

    def generate(
        self, prompt: str, *, max_tokens: int = 512, temperature: float = 0.2
    ) -> str:
        """Generate output from Google Gemini using google.genai SDK."""
        if not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        try:
            from google import genai
            from google.genai import types
        except ImportError as error:
            raise RuntimeError("google-genai SDK is not installed.") from error

        client = genai.Client(api_key=self.api_key)
        response = client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=temperature,
                max_output_tokens=max_tokens,
                response_mime_type="application/json",
                thinking_config=types.ThinkingConfig(thinking_budget=0),
            ),
        )
        text = getattr(response, "text", "")
        if not text:
            parts: list[str] = []
            for candidate in getattr(response, "candidates", []) or []:
                content = getattr(candidate, "content", None)
                for part in getattr(content, "parts", []) or []:
                    part_text = getattr(part, "text", "")
                    if part_text:
                        parts.append(part_text)
            text = "".join(parts)
        if not text:
            raise RuntimeError("Gemini returned an empty response.")
        return text.strip()
