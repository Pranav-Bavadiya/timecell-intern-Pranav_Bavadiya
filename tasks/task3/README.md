# Task 3 - AI Portfolio Risk Explainer

This module takes any portfolio JSON input, computes risk metrics from Task 1, and asks an LLM to produce a plain-English risk explanation in strict JSON format.

## LLM providers

- Default: **Gemini** (`gemini-1.5-flash`)
- Also supported:
  - OpenAI (`gpt-4o`)
  - Claude (`claude-3-5-sonnet-latest`)

Provider routing is centralized in `common/llm/provider_router.py`, so task code stays clean.

### API keys

Set the relevant environment variables:

- `GEMINI_API_KEY`
- `OPENAI_API_KEY`
- `CLAUDE_API_KEY`

## Prompt versions tested

- **v1 (basic)**: simple risk explanation request; output was often generic.
- **v2 (added structure)**: requested summary/good/improvement/verdict fields; consistency improved but still formatting drifted.
- **v3 (JSON + metrics)**: strict JSON-only instruction plus computed risk metrics (post-crash value, runway, ruin test, largest risk asset, concentration warning); produced more specific and reliable output.

## Why quality improved

- Explicit role + audience + tone reduced jargon.
- Strict schema reduced unstructured replies.
- Injecting computed risk metrics anchored reasoning to real portfolio facts.
- Low temperature (`0.2`) increased response consistency.

## How to run

From project root:

```bash
python -m tasks.task3.main --provider gemini --tone beginner --portfolio-file sample_portfolio.json
```

Or inline JSON:

```bash
python -m tasks.task3.main --provider openai --tone experienced --portfolio-json "{\"total_value_inr\":10000000,\"monthly_expenses_inr\":80000,\"assets\":[{\"name\":\"BTC\",\"allocation_pct\":30,\"expected_crash_pct\":-80},{\"name\":\"NIFTY50\",\"allocation_pct\":40,\"expected_crash_pct\":-40},{\"name\":\"GOLD\",\"allocation_pct\":20,\"expected_crash_pct\":-15},{\"name\":\"CASH\",\"allocation_pct\":10,\"expected_crash_pct\":0}]}"
```

Optional critic pass:

```bash
python -m tasks.task3.main --provider gemini --tone beginner --portfolio-file sample_portfolio.json --critic
```

## Error handling

- Portfolio input validation errors are shown clearly.
- If preferred provider fails, the script automatically tries other providers.
- Invalid JSON from the model is handled gracefully and shown in structured error output.
- The script avoids crashing on provider/API failures.

## AI usage note

- Implemented using Cursor-assisted drafting and then manually reviewed/refined.
