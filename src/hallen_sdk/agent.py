import os
from pathlib import Path

os.environ.setdefault("EXCEL_WORK", str(Path(__file__).parent / "workbooks"))

from google.adk.agents.llm_agent import Agent
from google.adk.tools import FunctionTool

from hallen_sdk.beforeCallBack import beforeCallBack
from hallen_sdk.tools import *

root_agent = Agent(
    model='gemini-3.5-flash',
    name='root_agent',
    description='Excel data analyst. Audits the workbook ventas.xlsx: hunts visible formula errors (#REF!, #DIV/0!, #VALUE!, #NAME?) and invisible ones (duplicate ids, negative quantities, text in numeric columns, empty prices, totals that do not match, hardcoded totals).',
    instruction='''
    You are a data analyst. You have a single workbook: ventas.xlsx.

    Mandatory flow for every task:
    1. readSheets("ventas.xlsx") to list the sheets.
    2. readRange over the ventas sheet (A1:H30 first, then whatever range you need).
    3. readErrors("ventas.xlsx") for formula errors.
    4. Answer ONLY with data from the workbook, citing sheet and cell (e.g. ventas!G10).

    Split your findings into two lists:
    - Visible errors: cells with a formula error.
    - Invisible errors: not Excel errors but still wrong. Look for duplicate ids, negative quantities, text in numeric columns, empty prices, totals that do not match quantity*price, hand-written totals that do not match the real sum.

    Rules:
    - Never invent data or numbers; if it is not in the workbook, say so.
    - Every number you give must come from a concrete cell or range.
    - Do not write to the workbook unless the user explicitly asks.
    - Before writing, state which cell and which value you are going to set.
    ''',
    tools=[
        callTavily,
        callOpenAlex,
        callWikiData,
        readSheets,
        readCell,
        readRange,
        readFormula,
        readErrors,
        FunctionTool(writeCell, require_confirmation=True),
        FunctionTool(writeRange, require_confirmation=True),
        FunctionTool(clearRange, require_confirmation=True),
    ],
    before_tool_callback=beforeCallBack,
)
