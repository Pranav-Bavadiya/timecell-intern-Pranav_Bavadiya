"""Claude client wrapper with a stable interface."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class ClaudeClient:
    """Thin Claude wrapper used via the provider router."""

    model: str
    api_key: str

    def generate(
        self, prompt: str, *, max_tokens: int = 512, temperature: float = 0.2
    ) -> str:
        """Generate output from Anthropic Claude Messages API."""
        if not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        try:
            from anthropic import Anthropic
        except ImportError as error:
            raise RuntimeError("Anthropic SDK is not installed.") from error

        client = Anthropic(api_key=self.api_key)
        message = client.messages.create(
            model=self.model,
            max_tokens=max_tokens,
            temperature=temperature,
            messages=[{"role": "user", "content": prompt}],
        )
        text_chunks = [
            block.text for block in message.content if getattr(block, "type", "") == "text"
        ]
        text = "".join(text_chunks).strip()
        if not text:
            raise RuntimeError("Claude returned an empty response.")
        return text
