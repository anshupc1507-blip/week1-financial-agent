# Week 1 – Financial Research Agent

A small tool-calling financial research agent that compares TCS and Infosys
using Yahoo Finance data and a Groq-hosted LLM.

## Requirements

- Python 3.10+
- A Groq API key (check the Groq console for current free-tier availability)
- Internet connection

## Setup

### Windows (PowerShell)

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Open `.env` and replace the placeholder with your Groq API key.
Never commit `.env` or share your API key.

## Run

From the repository root:

```bash
python -m week1.agent
```

Then ask:

```text
Is TCS more profitable than Infosys right now?
```

You can also pass the question directly:

```bash
python -m week1.agent "Is TCS more profitable than Infosys right now?"
```

The terminal prints `[tool called]` lines when tools execute. For the
comparison, the agent should call `get_price` and `get_ratios` for both
`TCS.NS` and `INFY.NS`.

## Financial interpretation

The verdict is based on profit margin, which measures profit as a
percentage of revenue. A higher margin means greater profitability per
unit of revenue; it does not necessarily mean higher total net profit.
Yahoo Finance values may be delayed or missing.

## Files

- `week1/tools.py`: Yahoo Finance tools.
- `week1/agent.py`: Groq tool-calling agent.
- `week1/notes.md`: experiment notes; complete the final observation
  section after running the program.

## GitHub submission

```bash
git add .
git commit -m "Complete Week 1 financial research agent"
git push
```

Make sure `.env` is not staged or committed.
