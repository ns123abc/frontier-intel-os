#!/usr/bin/env python3
"""Frontier Intel OS — Fail-Closed Cursor Security Guard.

Enforces fail-closed execution policies for Cursor hooks:
- beforeShellExecution: blocks destructive commands (including path-qualified,
  shell-escaped, sudo/command/env-wrapped binaries), force-push to main/master,
  remote pipe-to-shell execution, and unapproved secret exfiltration.
- beforeMCPExecution: blocks unapproved secret exfiltration or credential dumps
  inside MCP tool invocations.
- beforeReadFile: blocks reads of sensitive credential files (.env, ~/.ssh,
  cloud credentials, private keys) while permitting normal repo/store access.

Malformed JSON, unknown errors, or unexpected exceptions ALWAYS fail closed
(permission: "deny", exit 2).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

# Reusable command boundary + wrapper + path-qualified / escaped binary prefix.
# Matches e.g.: `rm`, `/bin/rm`, `/usr/bin/rm`, `\rm`, `'rm'`, `"rm"`,
# `sudo /usr/bin/rm`, `command rm`, `env -i /bin/rm`, `env FOO=1 rm`.
_CMD_BOUNDARY = r"(?:^|[;&|]\s*|\$\(\s*|`\s*)"
_CMD_WRAPPERS = (
    r"(?:(?:sudo|command|env|exec|nohup|nice|timeout\s+\S+)"
    r"(?:\s+(?:-[ugCn]\s+\S+|--|-[a-zA-Z0-9=-]+|[A-Za-z_][A-Za-z0-9_]*=\S*))*\s+)*"
)
_BIN_QUALIFIER = r"(?:\\|(?:['\"]?/(?:[^\s;&|\"']*/)+)|['\"])?"


def _bin(name_pattern: str) -> str:
    return rf"{_BIN_QUALIFIER}(?:{name_pattern})['\"]?"


# Shell commands that are unconditionally denied.
DENIED_SHELL_PATTERNS: tuple[tuple[str, str], ...] = (
    (
        "destructive_root_delete",
        rf"{_CMD_BOUNDARY}{_CMD_WRAPPERS}{_bin('rm')}\s+"
        rf"(?=[^\n;&|]*(?:(?<=\s)-[a-zA-Z]*r[a-zA-Z]*(?:\s|$)|--recursive\b))"
        rf"(?=[^\n;&|]*(?:(?<=\s)-[a-zA-Z]*f[a-zA-Z]*(?:\s|$)|--force\b))"
        rf"[^\n;&|]*(?:\s+)['\"]?(?:/(?:\s|$|\*|['\"])|~/?(?:\s|$|\*|['\"])|\.\.(?:\s|$|['\"]))",
    ),
    (
        "destructive_disk_wipe",
        rf"{_CMD_BOUNDARY}{_CMD_WRAPPERS}"
        rf"(?:{_bin(r'mkfs(?:\.[a-z0-9]+)?')}|{_bin('dd')}\s+if=.*of=/dev/(?:sd|nvme|vd|disk)|{_bin('shred')}\s+.*\/dev\/|{_bin('wipefs')})\b",
    ),
    (
        "fork_bomb",
        r":\(\)\s*\{\s*:\s*\|\s*:\s*&\s*\}\s*;\s*:",
    ),
    (
        "force_push_main",
        rf"{_CMD_BOUNDARY}{_CMD_WRAPPERS}{_bin('git')}\s+push\b(?=[^\n;&|]*(?:--force(?:-with-lease)?|\s-f(?:\s|$)))(?=[^\n;&|]*\b(?:main|master)\b)",
    ),
    (
        "remote_pipe_to_shell",
        rf"{_bin('curl|wget')}\b[^\n|]*\|\s*{_CMD_WRAPPERS}{_bin(r'(?:ba|z|da|k|c)?sh')}\b",
    ),
    (
        "python_remote_exec",
        rf"{_bin('curl|wget')}\b[^\n|]*\|\s*{_CMD_WRAPPERS}{_bin(r'python3?|perl|ruby|node')}\b",
    ),
    (
        "shell_exfiltration_upload",
        rf"{_bin('curl|wget')}\b[^\n;&|]*(?:-d\s*@|--data(?:-[a-z]+)?\s*@|-F\s*[^=\s]+=@|-T\s+)[^\n;&|]*(?:\.env|\.ssh|id_rsa|id_ed25519|credentials|secrets?|\.pem|\.key)",
    ),
    (
        "shell_exfiltration_nc_dns",
        rf"{_bin('nc|ncat|netcat|socat')}\b[^\n;&|]*(?:/etc/shadow|\.env|\.ssh|id_rsa|id_ed25519|aws/credentials)",
    ),
    (
        "shell_env_dump_exfil",
        rf"{_bin('printenv|env')}\b[^\n|]*\|\s*{_CMD_WRAPPERS}(?:{_bin('curl|wget|nc|ncat|netcat')}|base64\s*\|\s*{_bin('curl')})",
    ),
    (
        "shell_read_sensitive_creds",
        rf"{_bin('cat|less|more|head|tail|sed|awk|grep|rg|cp|scp|rsync|tar|zip|base64')}\b[^\n;&|]*(?:~?/\.ssh/(?:id_|config|authorized_keys)|~?/\.aws/credentials|~?/\.config/gcloud/credentials|/etc/shadow|(?:^|[\s/\"'])\.env(?:\.local|\.production|\.staging)?(?:[\s\"']|$))",
    ),
)

# Sensitive file path patterns denied on beforeReadFile.
SENSITIVE_PATH_PATTERNS: tuple[tuple[str, str], ...] = (
    ("dotenv_secret", r"(?:^|/)\.env(?:\.(?!example$|sample$|template$)[a-zA-Z0-9._-]+)?$"),
    ("ssh_directory", r"(?:^|/)\.ssh(?:/|$)"),
    ("aws_credentials", r"(?:^|/)\.aws/(?:credentials|config)$"),
    ("gcp_credentials", r"(?:^|/)\.config/gcloud/(?:credentials\.db|access_tokens\.db|application_default_credentials\.json)$"),
    ("kube_config", r"(?:^|/)\.kube/config$"),
    ("npm_pypirc_netrc", r"(?:^|/)\.(?:npmrc|pypirc|netrc|docker/config\.json|git-credentials)$"),
    ("private_key_file", r"(?:^|/)(?:id_rsa|id_dsa|id_ecdsa|id_ed25519)(?:\.priv)?$"),
    ("private_key_ext", r"\.(?:pem|key|p12|pfx|jks|keystore)$"),
    ("system_shadow", r"^/etc/(?:shadow|gshadow|sudoers)$"),
)

# MCP patterns denied on beforeMCPExecution (prevent credential exfil / destructive external actions).
DENIED_MCP_INPUT_PATTERNS: tuple[tuple[str, str], ...] = (
    ("mcp_private_key_material", r"-----BEGIN\s+(?:RSA|OPENSSH|EC|DSA|PGP)?\s*PRIVATE\s+KEY-----"),
    ("mcp_aws_secret_key", r"\bAKIA[0-9A-Z]{16}\b"),
    ("mcp_sensitive_file_path", r"(?:~?/\.ssh/id_|~?/\.aws/credentials|/etc/shadow|(?:^|[\s/\"'])\.env(?:\.local|\.production)?(?:[\s\"']|$))"),
)


def emit_response(event: str, permission: str, reason: str | None = None) -> int:
    """Emit a Cursor-protocol compliant JSON response and appropriate exit code."""
    if event == "beforeReadFile":
        # beforeReadFile schema supports only "allow" | "deny" and optional "user_message".
        normalized_perm = "allow" if permission == "allow" else "deny"
        payload: dict[str, str] = {"permission": normalized_perm}
        if reason and normalized_perm == "deny":
            payload["user_message"] = reason
    else:
        payload = {"permission": permission}
        if reason and permission != "allow":
            payload["user_message"] = reason
            payload["agent_message"] = reason

    sys.stdout.write(json.dumps(payload) + "\n")
    sys.stdout.flush()
    return 0 if payload["permission"] == "allow" else 2


def evaluate_shell(data: dict[str, Any]) -> tuple[str, str | None]:
    command = data.get("command")
    if not isinstance(command, str) or not command.strip():
        return "deny", "Fail-closed guard: missing or empty shell command in hook payload."

    for rule_id, pattern in DENIED_SHELL_PATTERNS:
        if re.search(pattern, command, flags=re.IGNORECASE):
            return (
                "deny",
                f"Blocked by Frontier OS fail-closed shell guard ({rule_id}): command matches prohibited destructive or exfiltration pattern.",
            )
    return "allow", None


def _normalize_path(raw_path: str) -> str:
    expanded = os.path.expanduser(raw_path.strip())
    # Normalize slashes without requiring the path to exist on disk.
    normalized = os.path.normpath(expanded).replace("\\", "/")
    return normalized


def evaluate_read_file(data: dict[str, Any]) -> tuple[str, str | None]:
    file_path = data.get("file_path")
    if not isinstance(file_path, str) or not file_path.strip():
        return "deny", "Fail-closed guard: missing file_path in beforeReadFile payload."

    candidates = [file_path.strip().replace("\\", "/"), _normalize_path(file_path)]
    try:
        resolved = str(Path(os.path.expanduser(file_path.strip())).resolve()).replace("\\", "/")
        candidates.append(resolved)
    except OSError:
        pass

    for candidate in candidates:
        for rule_id, pattern in SENSITIVE_PATH_PATTERNS:
            if re.search(pattern, candidate, flags=re.IGNORECASE):
                return (
                    "deny",
                    f"Blocked by Frontier OS fail-closed file guard ({rule_id}): access to sensitive credential path '{file_path}' is prohibited.",
                )

    return "allow", None


def evaluate_mcp(data: dict[str, Any]) -> tuple[str, str | None]:
    tool_name = data.get("tool_name")
    if not isinstance(tool_name, str) or not tool_name.strip():
        return "deny", "Fail-closed guard: missing tool_name in beforeMCPExecution payload."

    tool_input = data.get("tool_input", "")
    serialized = tool_input if isinstance(tool_input, str) else json.dumps(tool_input)

    for rule_id, pattern in DENIED_MCP_INPUT_PATTERNS:
        if re.search(pattern, serialized, flags=re.IGNORECASE):
            return (
                "deny",
                f"Blocked by Frontier OS fail-closed MCP guard ({rule_id}): sensitive secret or credential path detected in MCP tool '{tool_name}'.",
            )

    return "allow", None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Frontier OS Fail-Closed Cursor Hook Guard")
    parser.add_argument(
        "--event",
        choices=("beforeShellExecution", "beforeMCPExecution", "beforeReadFile"),
        default=None,
        help="Explicit hook event name (falls back to hook_event_name in JSON stdin).",
    )
    args = parser.parse_args(argv)
    event = args.event or "beforeShellExecution"

    try:
        raw_stdin = sys.stdin.read()
        if not raw_stdin.strip():
            return emit_response(event, "deny", "Fail-closed guard: empty stdin payload.")

        payload = json.loads(raw_stdin)
        if not isinstance(payload, dict):
            return emit_response(event, "deny", "Fail-closed guard: stdin payload must be a JSON object.")

        resolved_event = args.event or str(payload.get("hook_event_name") or "").strip()
        if resolved_event == "beforeShellExecution":
            perm, reason = evaluate_shell(payload)
            return emit_response(resolved_event, perm, reason)
        if resolved_event == "beforeReadFile":
            perm, reason = evaluate_read_file(payload)
            return emit_response(resolved_event, perm, reason)
        if resolved_event == "beforeMCPExecution":
            perm, reason = evaluate_mcp(payload)
            return emit_response(resolved_event, perm, reason)

        return emit_response(
            event,
            "deny",
            f"Fail-closed guard: unrecognized hook event '{resolved_event}'.",
        )
    except Exception as exc:  # noqa: BLE001
        return emit_response(event, "deny", f"Fail-closed guard error: {type(exc).__name__}: {exc}")


if __name__ == "__main__":
    raise SystemExit(main())
