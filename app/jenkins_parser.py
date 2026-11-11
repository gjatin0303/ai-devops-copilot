"""Pre-processing for Jenkins console logs.

Jenkins logs are long and noisy (downloads, test output, [Pipeline] markers).
Before asking the LLM, we find WHICH stage failed and pull only the lines
around the errors. This makes the explanation accurate and cheap.
"""
from __future__ import annotations

import re

STAGE_RE = re.compile(r"\[Pipeline\] \{ \((.+?)\)")
ERROR_RE = re.compile(
    r"(ERROR|FAILED|FAILURE|Exception|error:|fatal:|exit code [1-9]|"
    r"script returned exit code|No such file|Permission denied|denied:)",
    re.IGNORECASE,
)


def parse_console_log(log: str, context_lines: int = 4, max_snippets: int = 5) -> dict:
    lines = log.splitlines()
    current_stage: str | None = None
    failed_stage: str | None = None
    snippets: list[str] = []
    last_end = -1

    for i, line in enumerate(lines):
        m = STAGE_RE.search(line)
        if m:
            current_stage = m.group(1)
        if ERROR_RE.search(line) and "Finished:" not in line:
            failed_stage = failed_stage or current_stage  # first failing stage = usual root cause
            start, end = max(0, i - context_lines), min(len(lines), i + context_lines + 1)
            if start <= last_end:  # merge overlapping windows
                start = last_end + 1
            if start < end:
                snippets.append("\n".join(lines[start:end]))
                last_end = end - 1

    result = "UNKNOWN"
    for status in ("FAILURE", "SUCCESS", "UNSTABLE", "ABORTED"):
        if f"Finished: {status}" in log:
            result = status
    return {
        "result": result,
        "failed_stage": failed_stage,
        "error_snippets": snippets[:max_snippets],
        "total_lines": len(lines),
    }
