"""Task 3 entrypoint: LLM-driven analysis workflow."""

from __future__ import annotations

import argparse
import json
import textwrap
from typing import Any

from common.llm.provider_router import generate_explanation
from common.risk.risk_engine import compute_risk_metrics
from common.utils.logger import get_logger
from tasks.task3.prompt_builder import (
    build_analysis_prompt,
    build_critic_prompt,
    build_refinement_prompt,
)
from tasks.task3.response_parser import parse_json_object, parse_llm_response


def parse_args() -> argparse.Namespace:
    """Parse CLI args for provider, tone, and portfolio source."""
    parser = argparse.ArgumentParser(description="Run Task 3 portfolio risk explanation.")
    parser.add_argument(
        "--provider",
        choices=["openai", "gemini", "claude"],
        default="gemini",
        help="Preferred provider. Others are used as failover.",
    )
    parser.add_argument(
        "--model",
        default=None,
        help="Optional model override for the selected provider.",
    )
    parser.add_argument(
        "--tone",
        choices=["beginner", "experienced", "expert"],
        default="beginner",
        help="Explanation depth style.",
    )
    parser.add_argument(
        "--portfolio-file",
        default=None,
        help="Path to JSON file containing the portfolio dictionary.",
    )
    parser.add_argument(
        "--portfolio-json",
        default=None,
        help="Inline JSON string for the portfolio dictionary.",
    )
    parser.add_argument(
        "--debug-critic",
        action="store_true",
        help="Print critic payload for debugging (hidden in normal output).",
    )
    return parser.parse_args()


def _load_portfolio_from_args(args: argparse.Namespace) -> dict[str, Any]:
    """Load portfolio JSON from CLI string, file, or interactive input."""
    if args.portfolio_json:
        try:
            payload = json.loads(args.portfolio_json)
        except json.JSONDecodeError as error:
            raise ValueError(f"Invalid --portfolio-json payload: {error}") from error
    elif args.portfolio_file:
        try:
            with open(args.portfolio_file, "r", encoding="utf-8") as file:
                payload = json.load(file)
        except FileNotFoundError as error:
            raise ValueError(f"Portfolio file not found: {args.portfolio_file}") from error
        except json.JSONDecodeError as error:
            raise ValueError(f"Invalid JSON in file '{args.portfolio_file}': {error}") from error
    else:
        payload = _build_portfolio_from_input()

    if not isinstance(payload, dict):
        raise ValueError("Portfolio payload must be a JSON object.")
    return payload


def _read_float(prompt: str) -> float:
    """Read a float value from stdin with retry on invalid input."""
    while True:
        raw_value = input(prompt).strip()
        try:
            return float(raw_value)
        except ValueError:
            print("Please enter a valid number.")


def _read_int(prompt: str) -> int:
    """Read a non-negative integer from stdin with retry logic."""
    while True:
        raw_value = input(prompt).strip()
        try:
            value = int(raw_value)
            if value < 0:
                print("Please enter a non-negative integer.")
                continue
            return value
        except ValueError:
            print("Please enter a valid integer.")


def _build_portfolio_from_input() -> dict[str, Any]:
    """Collect portfolio details interactively from the user."""
    total_value_inr = _read_float("Total portfolio value (INR): ")
    monthly_expenses_inr = _read_float("Monthly expenses (INR): ")
    asset_count = _read_int("Number of assets: ")

    assets: list[dict[str, float | str]] = []
    for index in range(asset_count):
        print(f"\nAsset {index + 1}")
        name = input("  Name: ").strip()
        while not name:
            print("  Name cannot be empty.")
            name = input("  Name: ").strip()

        allocation_pct = _read_float("  Allocation %: ")
        expected_crash_pct = _read_float("  Expected crash % (<= 0): ")
        assets.append(
            {
                "name": name,
                "allocation_pct": allocation_pct,
                "expected_crash_pct": expected_crash_pct,
            }
        )

    return {
        "total_value_inr": total_value_inr,
        "monthly_expenses_inr": monthly_expenses_inr,
        "assets": assets,
    }


def _provider_order(preferred: str) -> list[str]:
    """Return provider failover order with preferred provider first."""
    providers = ["gemini", "openai", "claude"]
    return [preferred, *[provider for provider in providers if provider != preferred]]


def _generate_with_failover(
    *, prompt: str, preferred_provider: str, model: str | None, logger_name: str
) -> tuple[str, str]:
    """Try preferred provider first, then fallback providers on failure."""
    logger = get_logger(logger_name)
    errors: list[str] = []
    for provider in _provider_order(preferred_provider):
        try:
            selected_model = model if provider == preferred_provider else None
            response = generate_explanation(
                prompt,
                provider=provider,
                model=selected_model,
                temperature=0.2,
            )
            return provider, response
        except Exception as error:  # noqa: BLE001
            message = f"{provider}: {error}"
            errors.append(message)
            logger.error("LLM call failed for provider '%s': %s", provider, error)
    details = " | ".join(errors)
    raise RuntimeError(f"All providers failed. Details: {details}")


def _build_json_retry_prompt(original_prompt: str, raw_response: str, error: str) -> str:
    """Build a strict retry prompt when first output is invalid JSON."""
    return (
        f"{original_prompt}\n\n"
        "Previous output was invalid. Fix it now.\n"
        "Requirements reminder:\n"
        "- Return ONLY valid JSON\n"
        "- Do not use markdown fences\n"
        "- Include all required keys exactly once\n\n"
        f"Previous parsing error: {error}\n\n"
        f"Previous raw output:\n{raw_response}"
    )


def _generate_valid_explanation(
    *,
    prompt: str,
    preferred_provider: str,
    model: str | None,
    logger_name: str,
    logger: Any,
) -> tuple[str, str, dict[str, Any]]:
    """Generate explanation JSON with one structured-retry safeguard."""
    provider_used, raw_response = _generate_with_failover(
        prompt=prompt,
        preferred_provider=preferred_provider,
        model=model,
        logger_name=logger_name,
    )
    parsed = parse_llm_response(raw_response)
    if parsed.get("ok"):
        return provider_used, raw_response, parsed

    logger.warning("Response parse failed. Retrying once for strict JSON output.")
    retry_prompt = _build_json_retry_prompt(
        original_prompt=prompt,
        raw_response=raw_response,
        error=str(parsed.get("error")),
    )
    provider_used, raw_response = _generate_with_failover(
        prompt=retry_prompt,
        preferred_provider=preferred_provider,
        model=model,
        logger_name=f"{logger_name}.retry",
    )
    parsed = parse_llm_response(raw_response)
    return provider_used, raw_response, parsed


def _should_refine(critic_payload: dict[str, Any]) -> bool:
    """Return True when critic indicates inaccuracies or issues."""
    accurate = critic_payload.get("accurate")
    issues = critic_payload.get("issues")
    has_issues = isinstance(issues, list) and len(issues) > 0
    return accurate is False or has_issues


def _print_section(title: str) -> None:
    """Print a visually clear output section heading."""
    border = "=" * 72
    print(f"\n{border}\n{title}\n{border}")


def _print_aligned_item(label: str, value: str, *, label_width: int = 12) -> None:
    """Print one label-value pair with wrapped, aligned continuation lines."""
    cleaned_value = " ".join(value.split())
    prefix = f"{label}:".ljust(label_width)
    wrapper = textwrap.TextWrapper(width=96, subsequent_indent=" " * label_width)
    wrapped_lines = wrapper.wrap(f"{prefix}{cleaned_value}")
    if not wrapped_lines:
        print(prefix)
        return
    for line in wrapped_lines:
        print(line)


def _print_raw_view(raw_response: str, title: str = "RAW LLM RESPONSE") -> None:
    """Print raw LLM response with aligned wrapped structure."""
    _print_section(title)
    _print_aligned_item("Content", raw_response, label_width=12)


def _print_structured_view(
    parsed: dict[str, Any], title: str = "STRUCTURED OUTPUT"
) -> None:
    """Print structured parser output with aligned wrapped structure."""
    _print_section(title)
    _print_aligned_item("ok", str(parsed.get("ok")), label_width=12)
    _print_aligned_item("error", str(parsed.get("error")), label_width=12)

    data = parsed.get("data")
    if isinstance(data, dict):
        for key, value in data.items():
            value_text = (
                json.dumps(value, ensure_ascii=True)
                if isinstance(value, (dict, list))
                else str(value)
            )
            _print_aligned_item(str(key), value_text, label_width=12)
    else:
        _print_aligned_item("data", "None", label_width=12)

    raw_fallback = parsed.get("raw_response")
    if raw_fallback:
        _print_aligned_item("raw", str(raw_fallback), label_width=12)


def run() -> None:
    """Run Task 3 portfolio-risk explainer with multi-provider support."""
    logger = get_logger("tasks.task3")
    args = parse_args()

    try:
        portfolio = _load_portfolio_from_args(args)
        risk_metrics = compute_risk_metrics(portfolio)
    except ValueError as error:
        logger.error("Input validation failed: %s", error)
        return

    prompt = build_analysis_prompt(
        portfolio=portfolio,
        risk_metrics=risk_metrics,
        tone=args.tone,
    )

    try:
        provider_used, raw_response, parsed = _generate_valid_explanation(
            prompt=prompt,
            preferred_provider=args.provider,
            model=args.model,
            logger_name="tasks.task3.primary",
            logger=logger,
        )
    except RuntimeError as error:
        logger.error("Unable to generate explanation: %s", error)
        return

    final_provider = provider_used
    final_raw_response = raw_response
    final_parsed = parsed

    critic_prompt = build_critic_prompt(
        portfolio=portfolio,
        risk_metrics=risk_metrics,
        explanation_json=raw_response,
    )
    try:
        critic_provider, critic_raw = _generate_with_failover(
            prompt=critic_prompt,
            preferred_provider=args.provider,
            model=args.model,
            logger_name="tasks.task3.critic",
        )
        critic_parsed = parse_json_object(critic_raw)
        critic_data = critic_parsed.get("data")
        if args.debug_critic:
            _print_raw_view(critic_raw, title="CRITIC RAW RESPONSE")
            _print_structured_view(critic_parsed, title="CRITIC STRUCTURED OUTPUT")
            print(f"\nCritic provider used: {critic_provider}")

        if isinstance(critic_data, dict) and _should_refine(critic_data):
            refinement_prompt = build_refinement_prompt(
                portfolio=portfolio,
                risk_metrics=risk_metrics,
                previous_explanation_json=raw_response,
                critic_json=critic_data,
                tone=args.tone,
            )
            try:
                ref_provider, ref_raw, ref_parsed = _generate_valid_explanation(
                    prompt=refinement_prompt,
                    preferred_provider=args.provider,
                    model=args.model,
                    logger_name="tasks.task3.refinement",
                    logger=logger,
                )
                final_provider = ref_provider
                final_raw_response = ref_raw
                final_parsed = ref_parsed
            except RuntimeError as error:
                logger.error("Refinement failed; using original explanation: %s", error)
    except RuntimeError as error:
        logger.error("Critic failed; using original explanation: %s", error)

    _print_raw_view(final_raw_response)
    _print_structured_view(final_parsed)
    print(f"\nProvider used: {final_provider}")


if __name__ == "__main__":
    run()
