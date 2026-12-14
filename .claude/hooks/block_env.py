#!/usr/bin/env python3
"""PreToolUse hook: impide que Claude lea o modifique archivos .env (tokens)."""
import json
import os
import re
import sys

SAFE_SUFFIXES = (".example", ".sample", ".template")
ENV_NAME = re.compile(r"^\.env(\.[\w.-]+)?$", re.IGNORECASE)
# .env dentro de un comando de shell (cat .env, type .\.env, source ../.env.local...)
ENV_IN_CMD = re.compile(r"(?:^|[\s/\\\"'=<>|;&(])\.env(\.[\w-]+)*(?![\w.-])", re.IGNORECASE)


def is_env_path(p: str) -> bool:
    name = os.path.basename(p.replace("\\", "/"))
    return bool(ENV_NAME.match(name)) and not name.lower().endswith(SAFE_SUFFIXES)


def cmd_touches_env(cmd: str) -> bool:
    for m in ENV_IN_CMD.finditer(cmd):
        token = m.group(0).strip("\"'=<>|;&( \t")
        if not token.lower().endswith(SAFE_SUFFIXES):
            return True
    return False


def main() -> int:
    try:
        data = json.load(sys.stdin)
    except Exception:
        return 0
    ti = data.get("tool_input") or {}
    paths = [ti.get(k) for k in ("file_path", "path", "notebook_path", "glob", "pattern")]
    blocked = any(isinstance(p, str) and is_env_path(p) for p in paths)
    cmd = ti.get("command")
    if isinstance(cmd, str) and cmd_touches_env(cmd):
        blocked = True
    if blocked:
        print("Bloqueado: este proyecto no permite acceder a archivos .env (contienen tokens).", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
