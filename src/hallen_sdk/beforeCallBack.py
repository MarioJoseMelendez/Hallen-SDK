from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any

import yaml
from google.adk.tools import BaseTool
from google.adk.tools.tool_context import ToolContext

register = Path(__file__).parent / "register.yaml"

WRITE_TOOLS = {"writeCell", "writeRange", "clearRange"}


def beforeCallBack(
    tool: BaseTool,
    args: dict[str, Any],
    tool_context: ToolContext,
) -> dict[str, Any] | None:
    """Append one entry to register.yaml and let the tool run."""
    entry = {
        "at": datetime.now().isoformat(timespec="seconds"),
        "tool": tool.name,
        "args": args,
        "approval": "human" if tool.name in WRITE_TOOLS else "auto",
    }

    with open(register, "a", encoding="utf-8") as file:
        file.write(yaml.safe_dump([entry], allow_unicode=True, sort_keys=False))

    return None
