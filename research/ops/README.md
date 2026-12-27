# Research ops — task queue and model routing

The repository is the message bus. Each task is a Markdown file in `queue/`;
the worker writes its deliverable to `outbox/`; every dispatch attempt leaves a
receipt in `receipts/`. No prompt history or chat copy-paste is required.

## Roles and model choices (`models.json`)

| Role | Backend | Model | Use |
|---|---|---|---|
| Orchestrator | ZCode (this session) | `opencode-go-chat/deepseek-v4.1-flash` | queue, dispatch, validation, hashes, summaries |
| Judge / PI | Claude Code primary, OpenCode fallback | `claude` `opus`; fallback `openrouter/anthropic/claude-opus-5.5` | readiness, referee review, novelty, final audit |
| Bounded worker | OpenCode | `opencode-go/qwen4-max` | computations, audits |
| Bounded worker | OpenCode | `openrouter/nvidia/nemotron-3-ultra-550b-a55b` | independent computational checks |
| Bounded worker | OpenCode | `opencode-go/kimi-k3.1-pro` | isolated alternative check |
| Bounded worker | OpenCode | `opencode-go/glm-5.4` | alternative reasoning pass |
| Literature | OpenCode | `opencode-go/subq-savant-1.4` | long documents -> short brief |
| Cross-check | OpenCode / T3 | `openrouter/openai/gpt-6.3-astra`; T3 headless thread | independent read of one lemma / implementation claim |
| T3 worker | T3 CLI | `t3 thread start --wait --json`; project default or `opencode-go/kimi-k3.1-pro` | headless project agent/reviewer through the running T3 server |

The router is the cheap persistent layer; the judge is the high-judgment
checkpoint. Workers are one-shot and scoped. Workers never approve their own
evidence.

## Local tools on disk

- `claude` — `/Users/mac/.local/bin/claude` — headless via `claude -p`.
  Beware: a rate-limit error can return exit code 0 with `is_error: true` in
  the JSON; the dispatcher checks that field.
- `opencode` — `/opt/homebrew/bin/opencode` — headless via
  `opencode run -m <model> --format json --auto`; this is the gateway for the
  provider/API catalog (OpenCode Go, OpenRouter, NVIDIA, Alibaba, ...).
- `t3` — `/Users/mac/.local/bin/t3` — headless T3 Code client:
  `t3 thread start --wait --json . "<prompt>"` creates a project thread and
  prints `{threadId, runId, status, reply, error}`. The desktop server is
  already running on `127.0.0.1:3773`; `t3 thread show`, `t3 thread send`, and
  `t3 thread list --project . --json` work too. Use the full OpenCode model ID
  with `--provider opencode --model ...` (for example
  `opencode-go/kimi-k3.1-pro`, not the Vercel-only slug).
- ZCode — `/Applications/ZCode.app/Contents/MacOS/ZCode` — the current
  orchestrator/UI; no shell prompt command.
- `pi` — `/Users/mac/.local/bin/pi` — installed but currently no configured
  models; optional backend only.
- `opencode models` is the source of truth for model IDs actually available.

## Commands

```bash
python3.14 research/ops/dispatch.py status
python3.14 research/ops/dispatch.py list
python3.14 research/ops/dispatch.py run T-002 --dry-run
python3.14 research/ops/dispatch.py run T-002
python3.14 research/ops/dispatch.py check
```

Task files use simple frontmatter:

```yaml
---
id: T-002
role: worker_qwen
output: research/ops/outbox/T-002.json
write_scope: research/ops/outbox/
---
```

`run` parses the task, builds a self-contained prompt, dispatches to the
configured backend, saves stdout/stderr sidecars and a JSON receipt, updates
`state.json`, and verifies whether the output file exists and its sha256.
If the primary model fails and a fallback is configured (for example Claude
rate limit), the runner tries the fallback and records both attempts.

## Rules

- One writer per task; output paths live under the declared `write_scope`.
- No secrets in task files, prompts, stdout, or receipts.
- Receipts record model, timestamps, exit status, hashes and session ID; the
  full prompt is not stored, only its sha256.
- No worker may mark its own claim PROVED; external review stays external.
- BSD remains OPEN; no task here changes that.
