#!/usr/bin/env python3.14
"""Task dispatcher for the BSD workspace.

The repository is the message bus: one queue file per task, one receipt per
attempt, one outbox file per deliverable.  Workers are CLI subprocesses; no
credentials are stored or printed by this script.

Backends actually wired on this machine:
  claude    /Users/mac/.local/bin/claude   (Claude Code, non-interactive)
  opencode  /opt/homebrew/bin/opencode    (Qwen4, Nemotron, Kimi, GLM, ...)
  pi        /Users/mac/.local/bin/pi      (optional; currently unconfigured)

T3 and ZCode are UI/orchestrator surfaces here; neither exposes a headless
prompt command in this install, so they are status-only entries.

Usage:
  python3.14 research/ops/dispatch.py status
  python3.14 research/ops/dispatch.py list
  python3.14 research/ops/dispatch.py run T-001 [--dry-run] [--timeout 1800]
  python3.14 research/ops/dispatch.py check
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1] if HERE.name == "ops" and HERE.parent.name == "research" else Path.cwd()
# For /repo/research/ops/dispatch.py: HERE.parents[0]=research, [1]=repo.
if not (ROOT / "research").is_dir():
    ROOT = Path(__file__).resolve().parents[2]

CONFIG = HERE / "models.json"
QUEUE = HERE / "queue"
OUTBOX = HERE / "outbox"
RECEIPTS = HERE / "receipts"
STATE = HERE / "state.json"


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def sha256_text(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def sha256_file(p: Path) -> str | None:
    if not p.is_file():
        return None
    return hashlib.sha256(p.read_bytes()).hexdigest()


def load_json(p: Path, default: Any) -> Any:
    if not p.is_file():
        return default
    return json.loads(p.read_text(encoding="utf-8"))


def save_json(p: Path, obj: Any) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, indent=1, sort_keys=True) + "\n", encoding="utf-8")


def parse_task(path: Path) -> tuple[dict[str, str], str]:
    lines = path.read_text(encoding="utf-8").splitlines()
    if lines and lines[0].strip() == "---":
        end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
        if end is not None:
            meta: dict[str, str] = {}
            for line in lines[1:end]:
                if ":" in line:
                    k, v = line.split(":", 1)
                    meta[k.strip()] = v.strip()
            return meta, "\n".join(lines[end + 1:]).strip()
    return {}, "\n".join(lines).strip()


def task_files() -> list[Path]:
    return sorted(QUEUE.glob("*.md")) if QUEUE.is_dir() else []


def resolve_tool(name: str) -> str | None:
    cfg = load_json(CONFIG, {})
    configured = cfg.get("tools", {}).get(name, {}).get("path")
    if configured and Path(configured).exists():
        return configured
    return shutil.which(name)


def probe_version(exe: str | None) -> str | None:
    if not exe:
        return None
    try:
        r = subprocess.run([exe, "--version"], capture_output=True, text=True, timeout=10)
        out = (r.stdout or r.stderr).strip().splitlines()
        return out[0][:160] if out else None
    except Exception as e:
        return f"ERROR: {type(e).__name__}: {e}"


def status() -> dict[str, Any]:
    cfg = load_json(CONFIG, {})
    tools = {}
    for name, meta in cfg.get("tools", {}).items():
        exe = resolve_tool(name)
        tools[name] = {
            "kind": meta.get("kind"),
            "path": exe,
            "version": probe_version(exe) if exe and meta.get("kind") in ("cli", "cli_optional") else None,
            "note": meta.get("note"),
        }
    # Verify the requested OpenCode model IDs actually appear in the local catalog.
    oc = resolve_tool("opencode")
    catalog = set()
    if oc:
        try:
            r = subprocess.run([oc, "models"], capture_output=True, text=True, timeout=30)
            catalog = {line.strip() for line in r.stdout.splitlines() if line.strip()}
        except Exception:
            pass
    roles = {}
    for role, spec in cfg.get("roles", {}).items():
        backend = spec.get("backend")
        exe = resolve_tool(backend if backend != "zcode" else "zcode")
        model_ok = True
        if backend == "opencode" and catalog:
            model_ok = spec.get("model") in catalog
        roles[role] = {
            "backend": backend,
            "model": spec.get("model"),
            "fallback": spec.get("fallback", []),
            "purpose": spec.get("purpose"),
            "executable": exe,
            "model_in_opencode_catalog": model_ok if backend == "opencode" else None,
        }
    return {
        "root": str(ROOT),
        "config": str(CONFIG),
        "tools": tools,
        "roles": roles,
        "queue": [p.stem for p in task_files()],
        "note": "zcode and t3 are UI/orchestrator surfaces; they are not headless workers in this setup.",
    }


def build_prompt(task_path: Path, meta: dict[str, str], body: str) -> str:
    rel = task_path.relative_to(ROOT)
    output = meta.get("output", f"research/ops/outbox/{task_path.stem}.json")
    scope = meta.get("write_scope", "research/ops/outbox/")
    return (
        "You are a scoped worker in a repository task system. "
        "Do not use prior chat history. Read the task below, do the work, and write the "
        f"required deliverable to `{output}`. Do not modify files outside `{scope}`. "
        "Use absolute paths under the repository root. Be explicit about uncertainty and "
        "do not claim verification you did not perform.\n\n"
        f"Repository root: {ROOT}\nTask file: {rel}\nOutput: {output}\nWrite scope: {scope}\n\n"
        "--- TASK ---\n" + body + "\n--- END TASK ---"
    )


def claude_command(exe: str, model: str, prompt: str) -> list[str]:
    return [
        exe, "-p", "--model", model, "--output-format", "json",
        "--permission-mode", "acceptEdits",
        "--allowedTools", "Read,Write,Edit,Bash",
        "--", prompt,
    ]


def opencode_command(exe: str, model: str, prompt: str, session: str | None) -> list[str]:
    cmd = [exe, "run", "-m", model, "--format", "json", "--auto"]
    if session:
        cmd += ["--session", session]
    cmd.append(prompt)
    return cmd


def pi_command(exe: str, model: str, prompt: str, provider: str | None) -> list[str]:
    cmd = [exe, "--print", "--mode", "json"]
    if provider:
        cmd += ["--provider", provider]
    if model:
        cmd += ["--model", model]
    cmd.append(prompt)
    return cmd


def t3_command(exe: str, prompt: str, title: str, provider: str | None,
               model: str | None) -> list[str]:
    cmd = [exe, "thread", "start", "--title", title, "--wait", "--json"]
    if provider:
        cmd += ["--provider", provider]
    if model:
        cmd += ["--model", model]
    cmd += [str(ROOT), prompt]
    return cmd


def parse_t3(stdout: str) -> tuple[str, str | None, dict[str, Any]]:
    lines = [ln.strip() for ln in stdout.splitlines() if ln.strip()]
    if not lines:
        return "", None, {"parse_error": True}
    try:
        obj = json.loads(lines[-1])
    except Exception:
        return stdout.strip(), None, {"parse_error": True}
    return (obj.get("reply") or ""), obj.get("threadId"), obj


def parse_opencode(stdout: str) -> tuple[str, str | None, list[dict[str, Any]]]:
    texts: list[str] = []
    session = None
    events: list[dict[str, Any]] = []
    for line in stdout.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
        except Exception:
            continue
        events.append(obj)
        if obj.get("sessionID"):
            session = obj["sessionID"]
        if obj.get("type") == "text":
            part = obj.get("part") or {}
            if part.get("text"):
                texts.append(part["text"])
    return "\n".join(texts).strip(), session, events


def parse_claude(stdout: str) -> tuple[str, str | None, dict[str, Any]]:
    try:
        obj = json.loads(stdout.strip())
    except Exception:
        return stdout.strip(), None, {"parse_error": True}
    session = obj.get("session_id")
    error = bool(obj.get("is_error")) or obj.get("terminal_reason") == "api_error"
    text = obj.get("result") if isinstance(obj.get("result"), str) else ""
    if error:
        return text or str(obj.get("api_error") or "Claude API error"), session, {"is_error": True, "raw": obj}
    return text, session, obj


def run_one(role: str, backend: str, model: str, prompt: str, session: str | None,
            timeout: int, provider: str | None = None) -> dict[str, Any]:
    name = "zcode" if backend == "zcode" else backend
    exe = resolve_tool(name)
    if not exe:
        return {"ok": False, "error": f"executable not found for backend {backend}", "model": model}
    if backend == "zcode":
        return {"ok": False, "error": "zcode is the orchestrator UI; no shell worker adapter", "model": model}
    if backend == "claude":
        cmd = claude_command(exe, model, prompt)
    elif backend == "opencode":
        cmd = opencode_command(exe, model, prompt, session)
    elif backend == "pi":
        cmd = pi_command(exe, model, prompt, provider)
    elif backend == "t3":
        cmd = t3_command(exe, prompt, f"ops {role}", provider, model)
    else:
        return {"ok": False, "error": f"unknown backend {backend}", "model": model}
    started = now()
    t0 = time.time()
    try:
        r = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": f"timeout after {timeout}s", "model": model,
                "backend": backend, "started_at": started}
    except Exception as e:
        return {"ok": False, "error": f"{type(e).__name__}: {e}", "model": model,
                "backend": backend, "started_at": started}
    wall = round(time.time() - t0, 2)
    backend_session = None
    if backend == "claude":
        text, backend_session, info = parse_claude(r.stdout)
        ok = (r.returncode == 0 and not info.get("is_error"))
        err = None if ok else (text or f"claude exit {r.returncode}")
    elif backend == "opencode":
        text, backend_session, events = parse_opencode(r.stdout)
        ok = (r.returncode == 0 and bool(text))
        err = None if ok else f"opencode exit {r.returncode}; text={'yes' if text else 'no'}"
        info = {"events": len(events)}
    elif backend == "t3":
        text, backend_session, info = parse_t3(r.stdout)
        t3_err = info.get("error") if isinstance(info, dict) else None
        ok = (r.returncode == 0 and not t3_err and bool(text))
        err = None if ok else (str(t3_err) if t3_err else f"t3 exit {r.returncode}; reply={'yes' if text else 'no'}")
    else:
        text, backend_session, info = r.stdout.strip(), None, {}
        ok = (r.returncode == 0)
        err = None if ok else f"exit {r.returncode}"
    return {
        "ok": ok, "backend": backend, "model": model, "session_id": backend_session,
        "text": text, "error": err, "returncode": r.returncode, "wall_seconds": wall,
        "started_at": started, "ended_at": now(), "info": info,
        "stdout_sha256": sha256_text(r.stdout or ""), "stderr_sha256": sha256_text(r.stderr or ""),
        "stdout": r.stdout or "", "stderr": r.stderr or "",
    }


def run_task(task_id: str, dry_run: bool = False, timeout: int = 1800,
             role_override: str | None = None) -> dict[str, Any]:
    path = QUEUE / (task_id if task_id.endswith(".md") else task_id + ".md")
    if not path.is_file():
        raise SystemExit(f"task not found: {path}")
    meta, body = parse_task(path)
    task_id = meta.get("id", path.stem)
    role = role_override or meta.get("role")
    if not role:
        raise SystemExit(f"{path}: missing role (frontmatter or --role)")
    cfg = load_json(CONFIG, {})
    spec = cfg.get("roles", {}).get(role)
    if not spec:
        raise SystemExit(f"unknown role {role!r}; known: {sorted(cfg.get('roles', {}))}")
    output_rel = meta.get("output")
    output_path = (ROOT / output_rel) if output_rel else OUTBOX / f"{task_id}.json"
    prompt = build_prompt(path, meta, body)
    attempts_spec = [spec] + list(spec.get("fallback", []))
    state = load_json(STATE, {"tasks": {}})
    if dry_run:
        preview = []
        for a in attempts_spec:
            preview.append({"backend": a.get("backend"), "model": a.get("model"),
                            "would_run": True})
        return {"task_id": task_id, "role": role, "dry_run": True,
                "prompt_sha256": sha256_text(prompt), "output": str(output_path),
                "attempts": preview}

    attempts: list[dict[str, Any]] = []
    final: dict[str, Any] | None = None
    for idx, a in enumerate(attempts_spec):
        prev = state.get("tasks", {}).get(task_id, {})
        session = prev.get("session_id") if a == spec else None
        res = run_one(role, a.get("backend"), a.get("model", ""), prompt, session,
                      timeout, a.get("provider"))
        # Do not persist full stdout in the receipt; keep it in a sidecar.
        proof = {k: v for k, v in res.items() if k not in ("stdout", "stderr")}
        if res.get("stdout") or res.get("stderr"):
            RECEIPTS.mkdir(parents=True, exist_ok=True)
            if res.get("stdout"):
                (RECEIPTS / f"{task_id}.attempt{idx}.stdout").write_text(res["stdout"], encoding="utf-8")
            if res.get("stderr"):
                (RECEIPTS / f"{task_id}.attempt{idx}.stderr").write_text(res["stderr"], encoding="utf-8")
        attempts.append(proof)
        final = res
        if res.get("ok"):
            break
    assert final is not None
    receipt = {
        "task_id": task_id, "role": role, "task_file": str(path),
        "output": str(output_path), "attempts": attempts,
        "output_exists": output_path.is_file(),
        "output_sha256": sha256_file(output_path),
        "finished_at": now(),
    }
    RECEIPTS.mkdir(parents=True, exist_ok=True)
    save_json(RECEIPTS / f"{task_id}.json", receipt)
    state.setdefault("tasks", {})[task_id] = {
        "status": "done" if final.get("ok") else "error",
        "role": role, "model": final.get("model"), "backend": final.get("backend"),
        "session_id": final.get("session_id"),
        "output": str(output_path), "output_exists": output_path.is_file(),
        "output_sha256": sha256_file(output_path),
        "receipt": str(RECEIPTS / f"{task_id}.json"),
        "updated_at": now(),
    }
    STATE.parent.mkdir(parents=True, exist_ok=True)
    save_json(STATE, state)
    return receipt


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status")
    sub.add_parser("list")
    sub.add_parser("check")
    r = sub.add_parser("run")
    r.add_argument("task_id")
    r.add_argument("--dry-run", action="store_true")
    r.add_argument("--timeout", type=int, default=1800)
    r.add_argument("--role")
    a = ap.parse_args()
    if a.cmd == "status":
        print(json.dumps(status(), indent=1, sort_keys=True))
        return 0
    if a.cmd == "list":
        st = load_json(STATE, {"tasks": {}})
        rows = []
        for p in task_files():
            meta, _ = parse_task(p)
            rows.append({"id": meta.get("id", p.stem), "role": meta.get("role"),
                         "output": meta.get("output"), "write_scope": meta.get("write_scope"),
                         "state": st.get("tasks", {}).get(meta.get("id", p.stem))})
        print(json.dumps(rows, indent=1, sort_keys=True))
        return 0
    if a.cmd == "check":
        st = load_json(STATE, {"tasks": {}})
        bad = [k for k, v in st.get("tasks", {}).items() if v.get("status") == "error"]
        print(json.dumps({"tasks": len(st.get("tasks", {})), "errors": bad}))
        return 1 if bad else 0
    if a.cmd == "run":
        res = run_task(a.task_id, a.dry_run, a.timeout, a.role)
        print(json.dumps({k: v for k, v in res.items() if k not in ("attempts", "text")}, indent=1))
        if res.get("dry_run"):
            print(json.dumps(res["attempts"], indent=1))
        return 0 if (res.get("dry_run") or any(x.get("ok") for x in res.get("attempts", []))) else 1
    return 2


if __name__ == "__main__":
    sys.exit(main())
