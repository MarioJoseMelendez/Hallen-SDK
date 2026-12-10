from __future__ import annotations

from datetime import datetime
from pathlib import Path

import yaml

registerPath = Path(__file__).parent / "register.yaml"

WRITE_TOOLS = {"writeCell", "writeRange", "clearRange"}


def register(tool: str, args: dict) -> None:
    """Append one entry to register.yaml and let the tool run."""
    entry = {
        "at": datetime.now().isoformat(timespec="seconds"),
        "tool": tool,
        "args": args,
        "approval": "human" if tool in WRITE_TOOLS else "auto",
    }

    with open(registerPath, "a", encoding="utf-8") as file:
        file.write(yaml.safe_dump([entry], allow_unicode=True, sort_keys=False))
