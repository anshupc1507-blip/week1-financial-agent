"""Tool-calling financial research agent using Groq."""

import json
import os
import sys
from typing import Any

from dotenv import load_dotenv
from groq import Groq

from week1.tools import get_price, get_ratios

load_dotenv()

MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_price",
            "description": "Get the latest available share price for an Indian listed company.",
            "parameters": {
                "type": "object",
                "properties": {
                    "ticker": {"type": "string", "description": "Yahoo Finance ticker, e.g. TCS.NS"}
                },
                "required": ["ticker"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_ratios",
            "description": "Get P/E ratio, profit margin, and debt-to-equity for a company.",
            "parameters": {
                "type": "object",
                "properties": {
                    "ticker": {"type": "string", "description": "Yahoo Finance ticker, e.g. INFY.NS"}
                },
                "required": ["ticker"],
            },
        },
    },
]

TOOL_FUNCTIONS = {
    "get_price": get_price,
    "get_ratios": get_ratios,
}

SYSTEM_PROMPT = """
You are a careful financial research assistant.
For a comparison of TCS and Infosys, you MUST call both get_price and
get_ratios for BOTH companies before giving a verdict:
- TCS.NS
- INFY.NS

Use only tool results for numerical claims. Never invent, estimate, or
fill missing values. If a required profit margin is missing for either
company, say that a reliable comparison cannot be made.

Interpret profit margin as a proportion: 0.25 means 25%.
The company with the higher profit margin is more profitable as a
percentage of revenue. Do not confuse this with having higher total
rupee profit.

Return valid JSON only, with exactly these top-level keys:
{
  "verdict": "one concise sentence",
  "numbers_used": {
    "TCS": {
      "price": number_or_null,
      "currency": "string_or_null",
      "pe_ratio": number_or_null,
      "profit_margin": number_or_null,
      "debt_to_equity": number_or_null
    },
    "Infosys": {
      "price": number_or_null,
      "currency": "string_or_null",
      "pe_ratio": number_or_null,
      "profit_margin": number_or_null,
      "debt_to_equity": number_or_null
    }
  },
  "reasoning": "one sentence explaining the comparison"
}
Do not add markdown fences or extra keys.
"""


def _execute_tool(name: str, arguments: str) -> dict[str, Any]:
    """Validate and execute one of the explicitly allowed local tools."""
    if name not in TOOL_FUNCTIONS:
        raise ValueError(f"Unknown tool requested: {name}")

    parsed = json.loads(arguments or "{}")
    ticker = parsed.get("ticker")
    if not isinstance(ticker, str) or not ticker.strip():
        raise ValueError("Tool requires a non-empty ticker string.")

    return TOOL_FUNCTIONS[name](ticker.strip().upper())


def ask_agent(question: str) -> str:
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError(
            "GROQ_API_KEY is missing. Copy .env.example to .env and add your Groq API key."
        )

    client = Groq(api_key=api_key)
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": question},
    ]

    # Multiple rounds allow the model to request all four tool operations.
    for _ in range(6):
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
            temperature=0,
        )
        message = response.choices[0].message
        tool_calls = message.tool_calls or []

        if not tool_calls:
            if not message.content:
                raise RuntimeError("The model returned neither tool calls nor an answer.")
            return message.content

        messages.append(message.model_dump(exclude_none=True))

        for tool_call in tool_calls:
            name = tool_call.function.name
            arguments = tool_call.function.arguments
            try:
                result = _execute_tool(name, arguments)
            except Exception as exc:
                result = {"error": str(exc)}

            print(f"[tool called] {name}({arguments})", file=sys.stderr)
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "name": name,
                    "content": json.dumps(result, default=str),
                }
            )

    raise RuntimeError("The model exceeded the maximum number of tool-call rounds.")


if __name__ == "__main__":
    prompt = " ".join(sys.argv[1:]).strip()
    if not prompt:
        prompt = input("Ask a financial question: ").strip()

    try:
        print(ask_agent(prompt))
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        raise SystemExit(1)
