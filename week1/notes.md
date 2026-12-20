# Week 1 – Financial Research Agent

## What the LLM got right

The agent is designed to compare TCS and Infosys using their Yahoo Finance
tickers, `TCS.NS` and `INFY.NS`. It has access to two Python tools:
`get_price()` and `get_ratios()`. The system instructions require the model
to call both tools for both companies before returning a verdict. The
structured response includes the share prices, P/E ratios, profit margins,
debt-to-equity values, a verdict, and one-line reasoning.

## Where the LLM could guess or get something wrong

An LLM may sometimes answer from its training data instead of retrieving
current figures. For that reason, the agent prints each tool call to the
terminal, and the instructions tell the model not to invent missing values.
Yahoo Finance data can be delayed, unavailable, or reported differently
across fields. In particular, debt-to-equity may be expressed as a
percentage, while profit margin is a decimal. The comparison in this
exercise uses profit margin, which measures profit as a share of revenue;
it does not establish which company has the greater total rupee profit.

## What I observed during my run

TODO: After running `python week1/agent.py`, replace this section with your
actual observation. Record whether all four tool calls happened, whether
any values were missing, and whether the final verdict matched the returned
profit margins. Do not claim a successful test until you have run it.
