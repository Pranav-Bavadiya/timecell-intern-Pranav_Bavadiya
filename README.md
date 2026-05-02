# TimeCell AI Internship Assessment

A unified, modular Python project implementing multiple fintech-focused systems — including risk analytics, live market data fetching, and AI-powered portfolio explanations — designed with production-quality structure and strong emphasis on reusability and prompt engineering.

**Version:** 1.0.0 | **Python:** 3.10+ | **Last Updated:** May 2, 2026

## 📋 Table of Contents

- [Quick Start](#-quick-start)
- [Project Overview](#-project-overview)
- [Design Philosophy](#-key-design-philosophy)
- [Project Structure](#-project-structure)
- [Setup & Installation](#-setup--installation)
- [Running Tasks](#-running-the-tasks)
- [Task Descriptions](#-tasks-summary)
- [Development Approach](#-development-approach-prompt-engineering-workflow)

---

## ⚡ Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Setup environment
cp .env.example .env
# Edit .env with your API keys (OpenAI, Gemini, Claude)

# 3. Run any task
python -m tasks.task1.main
python -m tasks.task2.main
python -m tasks.task3.main --provider gemini --tone expert 
(you can give tone -> 'beginner', 'experienced', 'expert' and provider -> 'gemini','openai','claude' (only gemini api is tested so it is adviced to use gemini))
python -m tasks.task4.main
```

---

## 🚀 Project Overview

This project solves all four tasks of the Timecell AI Internship Assessment within a **single cohesive architecture**, rather than treating them as isolated scripts.

The goal was not just to “complete tasks”, but to design a system that reflects how **real-world fintech platforms are built**:
- Shared infrastructure
- Reusable modules
- Clean separation of concerns
- AI integrated as a core layer

---

## 🧠 Key Design Philosophy

> “Build systems, not scripts.”

Instead of implementing each task independently, I designed a **modular architecture** that enables reuse across:

- Risk computation (Task 1 → Task 3)
- Market data fetching (Task 2 → Task 4)
- LLM interaction layer (Task 3 → Task 4)

This approach mirrors production systems where components are shared across multiple features.

---

## 🏗️ Project Structure

```text
.
├── .env.example              # Environment variables template
├── .gitignore                # Git ignore rules
├── README.md                 # Project documentation
├── requirements.txt          # Python dependencies
├── common/                   # Shared reusable modules
│   ├── __init__.py
│   ├── llm/                  # Multi-provider LLM interface
│   │   ├── __init__.py
│   │   ├── claude_client.py
│   │   ├── gemini_client.py
│   │   ├── openai_client.py
│   │   └── provider_router.py
│   ├── risk/                 # Risk computation engine
│   │   ├── __init__.py
│   │   └── risk_engine.py
│   └── utils/                # Utility functions
│       ├── __init__.py
│       └── logger.py
└── tasks/                    # Individual task implementations
    ├── __init__.py
    ├── task1/                # Portfolio Risk Calculator
    │   ├── __init__.py
    │   ├── main.py
    │   └── README.md
    ├── task2/                # Market Data Fetcher
    │   ├── __init__.py
    │   ├── main.py
    │   └── README.md
    ├── task3/                # AI Portfolio Explainer
    │   ├── __init__.py
    │   ├── main.py
    │   ├── prompt_builder.py
    │   ├── response_parser.py
    │   ├── sample_portfolio.json
    │   └── README.md
    └── task4/                # Market Shock Detector
        ├── __init__.py
        ├── main.py
        ├── ai_explainer.py
        ├── alert_engine.py
        ├── data_fetcher.py
        ├── risk_engine.py
        └── README.md
```

### 🔹 common/

Reusable core modules:

- llm/ → Multi-provider LLM interface (Gemini, OpenAI, Claude)
- risk/ → Portfolio risk engine
- utils/ → Logging and shared helpers

### 🔹 tasks/

Each task has:

- Its own main.py
- A focused README.md
- Minimal logic (delegates to shared modules)

---

## 📦 Tasks Summary

### Task 1 — Portfolio Risk Calculator
- Computes crash scenarios, runway, and risk signals
- Handles edge cases robustly
- Includes CLI visualization

### Task 2 — Live Market Data Fetch
- Fetches BTC, NIFTY50, and GOLD prices
- Implements fallback system for reliability
- Clean CLI table output

### Task 3 — AI Portfolio Explainer
- Uses LLMs to generate human-friendly explanations
- Multi-provider support (Gemini, OpenAI, Claude)
- Structured JSON output with parsing
- Integrates risk metrics from Task 1

### Task 4 — Market Shock Detector (Open Problem)
- Detects risk/opportunity signals from live data
- Prioritizes downside risk
- Uses AI for explanation
- Demonstrates product thinking

---

## 🔁 Reusability Across Tasks

| Component        | Used In          |
|----------------|------------------|
| Risk Engine     | Task 1, Task 3   |
| Data Fetcher    | Task 2, Task 4   |
| LLM Layer       | Task 3, Task 4   |
| Logger / Utils  | All tasks        |

---

## ⚙️ Setup & Installation

### Prerequisites

- Python 3.10 or higher
- pip package manager
- Virtual environment (recommended)

### Installation Steps

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Setup environment variables:**
   ```bash
   cp .env.example .env
   ```

3. **Configure API keys in `.env`:**
   ```
   OPENAI_API_KEY=your_openai_key_here
   GEMINI_API_KEY=your_gemini_key_here
   CLAUDE_API_KEY=your_claude_key_here
   LLM_PROVIDER=openai
   ```

---

## ▶️ Running the Tasks

### Task 1
```bash
python -m tasks.task1.main
```

### Task 2
```bash
python -m tasks.task2.main
```

### Task 3
```bash
python -m tasks.task3.main --provider gemini --tone expert
```

### Task 4
```bash
python -m tasks.task4.main
```

---

## 🧠 Development Approach (Prompt Engineering Workflow)

A key part of this project was leveraging AI tools effectively, not just writing code.

### My Workflow

I followed a structured approach:

#### 1. Concept Understanding
Used ChatGPT to deeply understand:
Link of chat -> https://chatgpt.com/g/g-p-69f200abb9888191ac9c18955cf134d8-timecell-assessment/project
- Each task requirement
- Edge cases
- Expected output quality
- Evaluation criteria

#### 2. Prompt Engineering
Designed high-quality, structured prompts for each task, focusing on:
- Clear instructions
- Output constraints
- Code quality requirements
- Edge case handling

#### 3. AI-Assisted Implementation
Used Cursor AI to generate code from prompts  
Iteratively refined prompts to improve:
- Code structure
- Output correctness
- Readability

#### 4. Manual Refinement
Reviewed and improved generated code  
Ensured:
- Clean architecture
- No duplication
- Proper modularity

---

## 🧾 Task Prompts (Placeholders)

Below are the structured prompts used to generate each task:

### Task 1 Prompt
You are a senior Python engineer. Write clean, production-quality code with strong readability, proper structure, and edge case handling.

Task:
Implement a function:

    compute_risk_metrics(portfolio: dict) -> dict

The input is a portfolio dictionary with:
- total_value_inr (int or float)
- monthly_expenses_inr (int or float)
- assets: list of dictionaries, each containing:
    - name (str)
    - allocation_pct (float)
    - expected_crash_pct (float, negative or zero)

---

1. CORE CALCULATIONS

Compute the following:

A. post_crash_value
- For each asset:
    asset_value = total_value_inr * (allocation_pct / 100)
    post_crash_asset_value = asset_value * (1 + expected_crash_pct / 100)
- Sum all post_crash_asset_value

B. runway_months
- runway_months = post_crash_value / monthly_expenses_inr
- If monthly_expenses_inr == 0 → return float('inf')

C. ruin_test
- "PASS" if runway_months > 12
- otherwise "FAIL"

D. largest_risk_asset
- risk score = allocation_pct * abs(expected_crash_pct)
- return asset name with highest risk score
- if assets list is empty → return None

E. concentration_warning
- True if any allocation_pct > 40
- else False

---

2. BONUS: MODERATE CRASH SCENARIO

Also compute a second scenario where:
- crash is reduced to 50% of expected crash
  (e.g. -80% → -40%)

Return both scenarios in output:

{
  "severe_crash": {...},
  "moderate_crash": {...}
}

Each scenario should contain:
- post_crash_value
- runway_months
- ruin_test

(shared metrics like largest_risk_asset and concentration_warning can be outside or repeated — choose clean design)

---

3. CLI BAR CHART (NO EXTERNAL LIBRARIES)

Create a helper function:

    print_allocation_chart(portfolio: dict) -> None

Print a simple horizontal bar chart using characters like "█":

Example:
BTC      ██████████████████ (30%)
NIFTY    ██████████████████████████ (40%)

Rules:
- scale bars proportionally (e.g., 1 block per 2%)
- align text nicely
- handle empty assets safely

---

4. EDGE CASE HANDLING (VERY IMPORTANT)

Handle all of the following gracefully:

- allocations not summing to 100%
- empty asset list
- negative or zero total_value_inr
- zero monthly_expenses_inr
- assets with 0 allocation
- all cash portfolio
- invalid or missing keys (raise ValueError with clear message)

---

5. CODE QUALITY REQUIREMENTS

- Use type hints everywhere
- Break logic into small helper functions
- Use descriptive variable names
- Avoid repeated code (DRY principle)
- Add docstrings for all functions
- Keep functions pure (no side effects except print function)
- Use Pythonic constructs (list comprehensions, etc.)

---

6. OUTPUT FORMAT

Return a dictionary like:

{
  "severe_crash": {
    "post_crash_value": float,
    "runway_months": float,
    "ruin_test": str
  },
  "moderate_crash": {
    "post_crash_value": float,
    "runway_months": float,
    "ruin_test": str
  },
  "largest_risk_asset": str or None,
  "concentration_warning": bool
}

---

7. TESTING

At the bottom, include:
- A sample portfolio (same as given)
- Print the computed result
- Print the allocation chart

---

8. README.md GENERATION (VERY IMPORTANT)

Also generate a README.md file with:

- Clear explanation of what the project does
- Explanation of each metric (post crash value, runway, etc.)
- Instructions on how to run the script
- Mention of assumptions and edge case handling

Include this exact section:

AI Usage:
- Implemented risk metrics calculation
- Includes severe and moderate crash scenarios
- Handles edge cases (zero expenses, empty assets, etc.)
- Includes CLI visualization
- AI tools used: Cursor AI for initial draft, manually refined

Keep README concise, professional, and well formatted (Markdown).

---

9. STYLE

- Follow PEP8
- No unnecessary comments, only meaningful ones
- Clean formatting
- Looks like code written by an experienced engineer

---

IMPORTANT:
Do not overcomplicate. Keep it elegant, readable, and correct.

### Task 2 Prompt
Build a production-quality Python CLI script that fetches live market data.

---

## 🎯 Objective

Create a Python script that fetches real-time prices for:

* BTC (cryptocurrency)
* NIFTY50 (stock index)
* GOLD

The script must print a clean, formatted table in the terminal with:

* Asset name
* Current price
* Currency
* Timestamp of fetch (in IST)

---

## 📡 Data Sources (FREE APIs ONLY)

Use only free public APIs (no API keys):

* BTC:

  * Primary → CoinGecko API
  * Fallback → yfinance (BTC-USD)

* NIFTY50:

  * Primary → yfinance (^NSEI)
  * Fallback → alternative Yahoo ticker or secondary fetch retry

* GOLD:

  * Primary → yfinance (GC=F or GLD)
  * Fallback → alternate symbol or retry logic

---

## 🔁 Fallback System (VERY IMPORTANT)

Implement fallback logic for **ALL assets**:

For each asset:

1. Try primary API
2. If it fails:

   * Log the error using logging module
   * Try fallback API
3. If fallback also fails:

   * Log error clearly
   * Skip that asset (DO NOT crash)

Example flow:

Try BTC from CoinGecko → fail
→ Try BTC from yfinance → success

---

## ⚙️ Functional Structure

Write clean modular functions:

* get_btc_price()
* get_nifty_price()
* get_gold_price()

Each function must:

* Attempt primary + fallback
* Return:

{
"asset": str,
"price": float,
"currency": str
}

---

## ❗ Error Handling (CRITICAL)

* Use try-except in each fetch
* Use logging module (not print) for errors
* Example log:

"Failed to fetch BTC from CoinGecko: "

* Program must NEVER crash due to API failure

---

## 🧾 OUTPUT FORMAT (STRICT — MUST MATCH)

Print EXACTLY in this structure:

Asset Prices — fetched at 2025-06-01 10:32:15 IST
┌─────────┬───── ┬
│ Asset │ Price │ Currency │
├─────────┼─────┼
│ BTC │ 62,341.20 │ USD │
│ NIFTY │ 22,541.80 │ INR │
│ GOLD │ 7,312.00 │ INR/g │
└─────────┴───────┴

---

## 💡 Formatting Rules

* Numbers must be formatted with commas (e.g., 62,341.20)
* Round to 2 decimal places
* Align columns properly
* Do NOT print missing assets
* Maintain exact box-drawing structure
* Timestamp must be in IST timezone

---

## 📦 Implementation Details

* Use Python 3.10+
* Use datetime for timestamp
* Convert time to IST (Asia/Kolkata)
* Maintain a list of successful results
* Print table only after all fetch attempts

---

## 🪵 Logging

* Use Python logging module
* Keep logs clean and readable
* Do NOT mix logs with table output

---

## 🧠 Professional Enhancements

* Retry once before fallback (optional but preferred)
* Clean separation of logic and display
* Avoid duplicate code
* Use helper functions if needed
* Ensure script runs via:

if **name** == "**main**":

---

## 🚫 Strict Rules

* Do NOT use paid APIs
* Do NOT hardcode prices
* Do NOT crash on failures
* Do NOT print messy output

---

## ✅ Expected Outcome

A clean CLI tool that:

* Fetches real-time BTC, NIFTY50, GOLD prices
* Uses fallback for ALL assets
* Handles failures gracefully
* Prints EXACT formatted table
* Has production-level clean code

---

## 📁 README.md (REQUIRED)

Also generate a README.md with:

* APIs used (CoinGecko, yfinance)
* Explanation of fallback system
* Error handling approach
* How to run the script
* Mention AI tools (Cursor) used, but code reviewed manually


### Task 3 Prompt
You are a senior Python engineer building an AI-powered financial feature.

Build a clean, production-quality Python project for the following requirement:

We are given a portfolio dictionary (same structure as below), and we need to generate a plain-English explanation of its risk using an LLM API.

Example input:

```python
portfolio = {
 "total_value_inr": 10000000,
 "monthly_expenses_inr": 80000,
 "assets": [
  {"name": "BTC", "allocation_pct": 30, "expected_crash_pct": -80},
  {"name": "NIFTY50", "allocation_pct": 40, "expected_crash_pct": -40},
  {"name": "GOLD", "allocation_pct": 20, "expected_crash_pct": -15},
  {"name": "CASH", "allocation_pct": 10, "expected_crash_pct": 0}
 ]
}
```

The script must:

1. Accept ANY portfolio input (not hardcoded)

2. Generate an explanation using an LLM in the tone of:
   → Friendly but honest financial advisor
   → Talking to a non-expert

3. Output MUST include:
   → 3–4 sentence summary of risk
   → One specific thing done well
   → One specific improvement with reason
   → One-line verdict: Aggressive / Balanced / Conservative

4. Print:
   → RAW LLM response
   → Parsed structured output separately

1) MULTI-LLM SUPPORT (VERY IMPORTANT)

Design a flexible LLM layer:

* Default provider: Google Gemini
* Also support:
  → OpenAI (GPT-4o)
  → Anthropic Claude

Use a unified interface like:

```
generate_explanation(prompt, provider="gemini")
```

Internally route to:

* gemini client
* openai client
* claude client

NO hardcoding provider logic in main code.

Use environment variables:

* GEMINI_API_KEY
* OPENAI_API_KEY
* CLAUDE_API_KEY

Allow switching via:

* config variable OR CLI argument (--provider)

========================

2. CLEAN CODE STRUCTURE

Organize code clearly:

* main.py → entry point
* llm/

  * provider_router.py
  * gemini_client.py
  * openai_client.py
  * claude_client.py
* prompt/

  * prompt_builder.py
* parser/

  * response_parser.py

Ensure:

* No spaghetti code
* Separation of concerns

========================

3. PROMPT ENGINEERING (VERY IMPORTANT)

The prompt must be explicitly written in code.

It should include:

* Role definition (financial advisor)

* Audience (non-expert)

* Tone (friendly but honest)

* Structured instructions

* STRICT OUTPUT FORMAT:

Return ONLY valid JSON:
{
"summary": "...",
"good": "...",
"improvement": "...",
"verdict": "Aggressive | Balanced | Conservative"
}

Add guardrails:

* Avoid vague statements
* Be specific and actionable
* Base reasoning on portfolio data

========================

4. USE RISK METRICS (ADVANCED FEATURE)

Compute and include in prompt:

* Post-crash portfolio value
* Runway months (value / monthly expenses)
* Ruin test (PASS if > 12 months, else FAIL)
* Largest risk asset (allocation × crash)
* Concentration warning (>40%)

Note: Call the existing functions from Task 1 to retrieve these values instead of recalculating them.

Pass these into LLM prompt to improve quality.

========================

5. STRUCTURED OUTPUT PARSING

* Parse JSON safely
* Handle invalid JSON gracefully
* Print:

=== RAW RESPONSE ===
...

=== STRUCTURED OUTPUT ===
...

========================

6. CONFIGURABLE TONE (BONUS)

Support:

* beginner
* experienced
* expert

Modify prompt wording accordingly.

========================

7. OPTIONAL: SECOND LLM CRITIC (BONUS)

Make a second LLM call that:

* Reviews the generated explanation
* Flags inaccuracies or weak reasoning

========================

8. DETERMINISTIC OUTPUT

Use:

* low temperature (e.g., 0.2–0.3)

========================

9. CLI SUPPORT (BONUS)

Allow:
python main.py --provider gemini --tone beginner

========================

10. ERROR HANDLING

* Handle API failures gracefully
* Do not crash if one provider fails
* Show meaningful errors

========================

README REQUIREMENTS (GENERATE THIS TOO)

Include:

* Which LLM API used (default Gemini) and why
* Prompt versions you tried:
  → v1 (basic)
  → v2 (added structure)
  → v3 (added JSON + metrics)
* What improved output quality and why
* How to switch providers
* How to run the project

========================

OUTPUT QUALITY EXPECTATION

The generated explanation must:

* Sound natural and human
* Be specific (not generic)
* Reflect actual portfolio risk
* Be understandable to a beginner

Example GOOD tone:

"Your portfolio carries a relatively high level of risk due to significant exposure to Bitcoin, which can experience sharp declines..."

========================

IMPORTANT

* Do NOT hardcode portfolio
* Do NOT return plain text (must be structured JSON)
* Do NOT mix provider logic everywhere
* Keep code clean and modular
* Focus heavily on prompt quality

========================

Now generate full Python project code with all files.


### Task 4 Prompt
## 🔥 The Big Idea (Full Pipeline Explanation)

The long-term vision behind this project is to build a **continuous financial intelligence system** that not only tracks markets, but actively helps investors **anticipate risk, understand events, and take action early**.

Instead of treating data, models, and alerts as separate pieces, the system is designed as a **pipeline where each layer adds meaning and reduces noise**.

---

### 1. Data Ingestion Layer — *“What is happening?”*

The system continuously collects multiple types of data:

- **Market Data**
  - Equities (NIFTY50, individual stocks)
  - Crypto (BTC, ETH)
  - Commodities (Gold)
- **Macro Signals**
  - Interest rates, inflation indicators (future scope)
- **News Streams**
  - Financial headlines
  - Event-driven updates (policy changes, earnings, crises)

💡 *Why this matters:*  
Raw price alone is not enough. Markets move due to **context**, and capturing multiple data sources allows the system to understand *why* something is happening.

---

### 2. Feature Engineering Layer — *“What does this mean?”*

Raw data is transformed into meaningful signals:

- **Price-based features**
  - Returns (% change)
  - Rolling volatility
  - Drawdowns (peak → current drop)
- **Trend indicators**
  - Moving averages (short vs long term)
  - Momentum signals
- **Cross-asset signals**
  - Correlation shifts (e.g., gold rising when equities fall)
- **News features**
  - Sentiment scoring (positive / negative / neutral)
  - Event strength (minor vs major news)

💡 *Why this matters:*  
This step converts noisy data into **structured signals** that models and rules can actually use.

---

### 3. Forecasting Layer (ML/DL) — *“What might happen next?”*

This layer attempts to estimate future behavior:

- **Classical models (baseline, interpretable)**
  - ARIMA / Prophet
  - Useful for trend + seasonality understanding
- **Deep learning models**
  - LSTM / sequence models
  - Capture nonlinear and long-term dependencies
- **Ensemble approach**
  - Combine multiple models
  - Output confidence scores instead of single predictions

💡 *Why this matters:*  
Predictions are inherently uncertain, so the goal is not perfect accuracy, but **probabilistic insight**.

---

### 4. Risk & Opportunity Intelligence — *“What should I care about?”*

This is the most important layer.

Instead of showing raw predictions, the system translates signals into:

- **Crash Risk Detection**
  - Sudden drops
  - Volatility spikes
  - Negative sentiment alignment
- **Opportunity Detection**
  - Strong upward momentum
  - Positive macro/news alignment

Each signal is converted into:

- `risk_score`
- `opportunity_score`

With **intentional asymmetry**:
- Risk signals are weighted more heavily than opportunity

💡 *Why this matters:*  
In wealth management, avoiding losses is more important than chasing gains.

---

### 5. Decision & Alert Layer — *“What should I do now?”*

Once signals are identified, the system generates:

- **Priority alerts**
  - 🚨 High risk → immediate notification (SMS/email)
  - 📈 Opportunity → lower priority alert
- **Actionable suggestions**
  - Reduce exposure
  - Wait for stability
  - Rebalance portfolio

💡 *Why this matters:*  
Users don’t want dashboards — they want **clear decisions at the right time**.

---

### 6. AI Explanation Layer — *“Explain it like a human”*

Even correct signals are useless if users don’t understand them.

This layer uses LLMs to convert structured data into:

- Plain-English explanations
- Context-aware reasoning
- Suggested actions

Example:

> “HDFC Bank dropped 6% today amid negative macro sentiment. This indicates elevated short-term risk. You may consider reducing exposure or waiting for volatility to stabilize.”

💡 *Why this matters:*  
Bridges the gap between **quantitative signals and human decision-making**.

---

### 🧠 System Philosophy

This pipeline follows a clear principle:

> **Data → Signals → Intelligence → Action → Explanation**

Each step reduces complexity and increases usefulness.

---

### ⚠️ Why This Full System Was Not Built

While the above system is realistic and valuable, it was intentionally not implemented fully because:

- It requires **large-scale data infrastructure** (streaming, storage, pipelines)
- ML models need **extensive training, validation, and monitoring**
- Reliable alerting requires **production-grade systems**

Instead of building a shallow version of everything, I chose to implement a **high-quality, focused subset** that demonstrates the same thinking.

---

### 💡 Prior Experience Note

I have previously built systems in a similar direction (see resume), and this design builds on that experience — adapted here for clarity, scope, and strong signal delivery.

---

## 💡 Why This Approach Works

This method allowed me to:

- Treat AI as a collaborative engineering tool
- Rapidly iterate on solutions
- Focus more on:
  - System design
  - Prompt quality
  - Output correctness

Rather than just writing code line-by-line.

---

## 🧠 Key Engineering Decisions

- Built a shared LLM interface instead of hardcoding providers
- Reused risk logic instead of duplicating calculations
- Designed fallback systems for reliability (Task 2)
- Focused on CLI-first design (aligned with Timecell philosophy)
- Avoided overengineering while maintaining scalability

---

## ⚠️ Notes

- Code is designed to be clean, modular, and extendable
- Tasks are interconnected but independently runnable
- Emphasis was placed on clarity and correctness over unnecessary complexity

---

## 🤖 AI Usage

- Used ChatGPT for:
  - Concept understanding
  - Prompt design refinement

- Used Cursor AI for:
  - Initial code generation
  - Iterative improvements

- All generated code was:
  - Reviewed manually
  - Refactored for structure and clarity

---

## 🏁 Final Thought

This project is not just a collection of solutions, but a demonstration of:

- System design thinking
- Effective AI usage
- Clean engineering practices