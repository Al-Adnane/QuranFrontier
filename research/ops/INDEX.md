# Ops index — queues, receipts, model routing

The dispatcher lives in `dispatch.py`; model routing in `models.json`; live
task state in `state.json`.

## Quick commands

```bash
python3.14 research/ops/dispatch.py status
python3.14 research/ops/dispatch.py list
python3.14 research/ops/dispatch.py run T-002 --dry-run
python3.14 research/ops/dispatch.py run T-002
python3.14 research/ops/dispatch.py check
```

A task is a Markdown file in `queue/` with frontmatter:

```yaml
---
id: T-002
role: worker_qwen
output: research/ops/outbox/T-002.json
write_scope: research/ops/outbox/
---
```

The dispatcher writes the worker's stdout/stderr sidecars and a JSON receipt
to `receipts/`, checks whether the declared output exists, and updates
`state.json`. Claude rate-limit responses (`is_error: true`) are treated as
failures and fall back to the configured secondary backend.

## Task board

| Task | Role | Model | Output | Purpose |
|---|---|---|---|---|
| T-001 | `worker_nemotron` | `openrouter/nvidia/nemotron-3-ultra-550b-a55b` | `outbox/T-001.json` | stopped/blocked after timeout; existing controls in `sha3_positive_rank_controls_2026-12-27/` |
| T-002 | `worker_qwen` | `opencode-go/qwen4-max` | `outbox/T-002.json` | 3,827-row family audit — completed PASS |
| T-003 | `judge` | Claude `opus` | `outbox/T-003.md` | Miller 2011 / novelty / readiness — completed FAIL (fix items 1-6) |
| T-004 | `worker_kimi` | `opencode-go/kimi-k3.1-pro` | `outbox/T-004.json` | proof check — completed: PASS except draft Cassels formula omission |
| T-005 | `t3_qwen` | T3 headless / `opencode-go/qwen4-max` | `outbox/T-005.md` | adversarial referee report — completed: fix-then-circulate |
| T-006 | `literature` | `opencode-go/subq-savant-1.4` | `outbox/T-006.md` | prior-work matrix / citation checklist — completed |
| T-007 | `worker_qwen` | `opencode-go/qwen4-max` | `outbox/T-007.json` | independent rerun of three named descents — completed PASS |
| T-008 | `t3_worker` | T3 headless thread / `opencode-go/kimi-k3.1-pro` | `outbox/T-008.md` | second publication-readiness judge — completed FIX-THEN-CIRCULATE |

## Role map

- **Orchestrator:** ZCode current session (`opencode-go-chat/deepseek-v4.1-flash`).
- **Judge / PI:** Claude Code `opus`, fallback `openrouter/anthropic/claude-opus-5.5`.
- **Workers:** Qwen4, Nemotron, Kimi, GLM through OpenCode; SubQ Savant for long docs; Astra via Vercel for independent cross-check.
- **UI-only / not headless:** T3 (`t3` CLI opens project UI), ZCode app; `pi` is installed but has no configured models.
- **API principle:** OpenCode CLI is the main gateway; Vercel-routed models are used when the Vercel pass is available; Claude CLI is used for the primary judge when its quota is available.

## Artifact rules

- `queue/` — pending work only; do not track chat history in prompts.
- `outbox/` — deliverables written by workers.
- `receipts/` — JSON receipts and raw stdout/stderr sidecars.
- `state.json` — latest task status/session/output hash.
- Keep API keys out of task files, prompts, receipts, and logs.
- No worker self-approves a mathematical claim; BSD remains OPEN.
