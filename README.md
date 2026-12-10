<div align="center">

<img src="docs/assets/falen-logo.svg" alt="Falen" width="96" />

# Hallen SDK

**A public reference implementation of the Hallen architecture.**\
One agent. Eleven tools. Governance at the tool boundary.

[![Python](https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![PydanticAI](https://img.shields.io/badge/PydanticAI-2.80.0-E92063?logo=pydantic&logoColor=white)](https://ai.pydantic.dev/)
[![License](https://img.shields.io/badge/license-none%20yet-lightgrey)]()

</div>

---

## What this is

A small, readable repo that shows how a Hallen agent is put together: **a single `root_agent`**, a handful of tools that always return something the chat can carry, and a callback that decides what the agent is allowed to do before it does it.

This is the public version of Hallen.

> **Disclaimer:** Hallen is still advancing, and this public version will advance with it. Later releases will be better, and will include a downloadable TUI or app.

No sub-agents, no orchestration framework, no clever abstractions. If you want to see the whole architecture, read `src/hallen_sdk/agent.py` — it fits on one screen.

## The agent

There is exactly **one** agent: `root_agent`, an Excel data analyst. It audits a single workbook (`ventas.xlsx`) and reports:

- **Visible errors** — cells whose formula fails (`#REF!`, `#DIV/0!`, `#VALUE!`, `#NAME?`).
- **Invisible errors** — nothing Excel complains about, but wrong anyway: duplicate ids, negative quantities, text in numeric columns, empty prices, totals that do not match `quantity * price`, hand-written totals that do not add up.

## Tools

<table>
<tr><th colspan="2">Web research</th></tr>
<tr><td><code>callTavily</code></td><td>Web search with Tavily.</td></tr>
<tr><td><code>callOpenAlex</code></td><td>Scholarly works, citations and authors.</td></tr>
<tr><td><code>callWikiData</code></td><td>Structured entities: people, places, organizations.</td></tr>

<tr><th colspan="2">Excel — read</th></tr>
<tr><td><code>readSheets</code></td><td>Sheet names and their used range.</td></tr>
<tr><td><code>readCell</code></td><td>One recalculated cell, e.g. <code>ventas!G10</code>.</td></tr>
<tr><td><code>readRange</code></td><td>A recalculated range, as rows of values.</td></tr>
<tr><td><code>readFormula</code></td><td>What a cell holds: the formula text, a literal, or nothing.</td></tr>
<tr><td><code>readErrors</code></td><td>Every cell whose formula fails.</td></tr>

<tr><th colspan="2">Excel — write</th></tr>
<tr><td><code>writeCell</code></td><td>One cell. A value starting with <code>=</code> is stored as a formula.</td></tr>
<tr><td><code>writeRange</code></td><td>The same value across a range.</td></tr>
<tr><td><code>clearRange</code></td><td>Empty a range.</td></tr>
</table>

Reads go through [formualizer](https://pypi.org/project/formualizer/) so you get the **calculated number**, not the formula; writes go through [openpyxl](https://openpyxl.readthedocs.io/) so the rest of the workbook keeps its formatting.

## Governance

Two layers, both at the tool boundary:

<details>
<summary><b>1. Audit — <code>register()</code></b></summary>

Every call is appended to `src/hallen_sdk/register.yaml` before it runs: the tool, its arguments (which cells it will read, which it will touch, which search it will run) and whether it needs a human.

```yaml
- at: '2026-12-06T22:27:07'
  tool: writeCell
  args: {workbook: ventas.xlsx, reference: ventas!B2, value: '1'}
  approval: human
```

</details>

<details>
<summary><b>2. Human approval — <code>requires_approval</code></b></summary>

The three write tools are wrapped in `Tool(..., requires_approval=True)`. PydanticAI asks the user before running them; a rejection means the tool never executes and the model is told so.

```python
Tool(writeCell, requires_approval=True),
```

</details>

Reads pass without friction. Writes do not.

## Quickstart

```powershell
pip install -r requirements.txt

cd src
..\.venv\Scripts\python -m hallen_sdk.agent
```

Then ask:

> Audit ventas.xlsx and tell me what is wrong with it.

The workbook lives in `src/hallen_sdk/workbooks/ventas.xlsx` — 2,000 rows, a few planted formula errors, and a handful of mistakes Excel will never flag.

## Layout

```text
src/hallen_sdk/
├── agent.py           # the only agent: root_agent
├── beforeCallBack.py  # audit hook -> register.yaml
├── tools/
│   ├── webTools.py    # Tavily, OpenAlex, Wikidata
│   └── excelTools.py  # 5 read + 3 write
└── workbooks/
    └── ventas.xlsx    # demo data
```

## License

None yet.
