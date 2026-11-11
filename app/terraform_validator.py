"""Guardrail for generated Terraform: never trust LLM code blindly.

If the terraform CLI is available, run fmt + validate on the generated code
and return the result, so the user sees whether it is syntactically valid.
"""
from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path


def strip_code_fences(text: str) -> str:
    lines = [l for l in text.strip().splitlines() if not l.strip().startswith("```")]
    return "\n".join(lines).strip() + "\n"


def validate_terraform(code: str) -> dict:
    if not shutil.which("terraform"):
        return {"validated": False, "reason": "terraform CLI not installed"}
    with tempfile.TemporaryDirectory() as tmp:
        Path(tmp, "main.tf").write_text(code)
        steps = [
            ["terraform", "fmt", "-check=false"],
            ["terraform", "init", "-backend=false", "-input=false"],
            ["terraform", "validate", "-no-color"],
        ]
        for cmd in steps:
            proc = subprocess.run(cmd, cwd=tmp, capture_output=True, text=True, timeout=180)
            if proc.returncode != 0:
                return {"validated": False, "step": cmd[1], "output": (proc.stdout + proc.stderr)[-2000:]}
        formatted = Path(tmp, "main.tf").read_text()
    return {"validated": True, "formatted_code": formatted}
