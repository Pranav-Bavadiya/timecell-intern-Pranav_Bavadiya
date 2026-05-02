"""OpenAI client wrapper with a stable interface."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class OpenAIClient:
    """Thin OpenAI wrapper used via the provider router."""

    model: str
    api_key: str

    def generate(
        self, prompt: str, *, max_tokens: int = 512, temperature: float = 0.2
    ) -> str:
        """Generate output from OpenAI Responses API."""
        if not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        try:
            from openai import OpenAI
        except ImportError as error:
            raise RuntimeError("OpenAI SDK is not installed.") from error

        client = OpenAI(api_key=self.api_key)
        response = client.responses.create(
            model=self.model,
            input=prompt,
            max_output_tokens=max_tokens,
            temperature=temperature,
        )
        output = getattr(response, "output_text", "")
        if not output:
            raise RuntimeError("OpenAI returned an empty response.")
        return output.strip()
