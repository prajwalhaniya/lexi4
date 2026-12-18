import json
import subprocess
import tempfile
from typing import Any

from lexi4.config import claude_executable

CLAUDE_TIMEOUT_SECONDS = 20 * 60


class ClaudeCodeError(RuntimeError):
    pass


def ask_claude(prompt: str, *, system_prompt: str) -> str:
    response = _run_claude(prompt, system_prompt=system_prompt)
    return response["result"]


def ask_claude_for_json(prompt: str, *, system_prompt: str, json_schema: dict[str, Any]) -> dict[str, Any]:
    response = _run_claude(prompt, system_prompt=system_prompt, extra_arguments=["--json-schema", json.dumps(json_schema)])
    return response["structured_output"]


def _run_claude(prompt: str, *, system_prompt: str, extra_arguments: list[str] | None = None) -> dict[str, Any]:
    command = [
        claude_executable(),
        "--print",
        "--output-format", "json",
        "--tools", "",
        "--no-session-persistence",
        "--system-prompt", system_prompt,
        *(extra_arguments or []),
    ]
    try:
        completed = subprocess.run(
            command,
            input=prompt,
            capture_output=True,
            text=True,
            timeout=CLAUDE_TIMEOUT_SECONDS,
            cwd=tempfile.gettempdir(),
        )
    except FileNotFoundError as err:
        raise ClaudeCodeError(
            f"Claude Code CLI not found at '{claude_executable()}'. Install it and log in, or set LEXI_CLAUDE_PATH"
        ) from err

    if completed.returncode != 0:
        failure_output = completed.stderr.strip() or completed.stdout.strip()
        raise ClaudeCodeError(f"Claude Code exited with code {completed.returncode}: {failure_output}")

    response = json.loads(completed.stdout)
    if response.get("is_error"):
        raise ClaudeCodeError(f"Claude Code reported an error: {response.get('result')}")
    return response
