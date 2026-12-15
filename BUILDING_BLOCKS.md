# Building Blocks Tested — BountyBrief (OpenMinion 0.1.27)

Environment: Python 3.12.3, Linux VM, `pip install openminion` → 0.1.27.
All commands below were actually run; outputs saved under `output/`.

## Used and working

- **Install / version**: clean venv install (~40 deps); `openminion --version` → `0.1.27`; import is fast (0.28s, lazy facade).
- **Provider discovery**: `openminion setup --list-providers --json` — 20 presets incl. `ollama` (no credential), `groq`, `cerebras`, `cortensor-portal`, `cortensor-router`, with base URLs, credential env names, recommended models. Excellent for zero-budget planning.
- **Config init (echo)**: `openminion config init --provider echo` with `OPENMINION_HOME` isolation → config + SQLite storage created; `openminion run "hello"` works credential-free.
- **Python embed API**: `from openminion import Agent, tool`; `Agent(instructions=, tools=, config_path=, session_id=, name=)`, `agent.run(prompt, session_id=, timeout_seconds=)` → `AgentRunResult` with `.text`, `.stats` (tokens, llm_calls, tool_calls, duration_ms), `.session_id`, `.run_id`.
- **Custom tools**: `@tool(min_scope="READ_ONLY", idempotent=True)` registers the tool and — importantly — leaves the function directly callable, so the same code powers unit tests and a deterministic fallback.
- **Sessions / memory**: named sessions persist across runs; `openminion sessions list` shows turns/status; run metadata reports memory envelope health.
- **Tool catalog**: `openminion tools list` → 106 built-in tools with JSON schemas (file, git, memory, web, exec, …).
- **Diagnostics**: `openminion doctor` — clear OK/WARN lines with remediation text (config, storage, provider, security posture).
- **Non-interactive setup**: `openminion setup --provider ollama --model llama3.1 --no-chat` writes a sane config and honestly prints "Connection not tested; no provider request was made."

## Broke / rough edges (exact repro)

1. **Echo provider never calls tools, and `forced_tools` is silently ignored.**
   Repro: config init echo; `Agent(tools=[add_numbers], forced_tools=["add_numbers"]).run("What is 2+3?")`
   → output is the echoed prompt, `stats.tool_calls == 0`, no warning.
   Impact: a new builder cannot smoke-test their tool wiring without a real
   model, and gets no signal that forced_tools did nothing.
2. **Echo is invisible in provider discovery.** `setup --list-providers --json`
   lists 20 providers but not `echo`, while `config init --provider` accepts
   it. A first-time user following setup docs never learns the credential-free
   path exists.
3. **`AgentRunResult` repr is enormous.** Printing the result dumps ~8KB of
   nested metadata (telemetry, coverage JSON strings, capture receipts).
   First-run debugging is noisy; a compact repr + `.debug()` would help.
4. **Metadata values are stringly-typed.** Counts/durations/coverage arrive as
   strings containing JSON (`'llm_calls_count': '4'`, `'run_stats_json': '{...}'`)
   while `.stats` is properly typed. Two sources of truth, one awkward.
5. **Doctor WARNs on a fresh echo config** (identity bundle missing, untrusted
   content boundary) with remediation aimed at operators, not hackathon
   beginners; unclear which warnings matter for a local demo.
6. **No `openminion run --json`** obvious path for scripting one-shot turns
   (tools list is JSON, run output is plain text with `openminion:` prefix).

## Not tested (honest)

- Model-backed turn (tested 2026-12-15 on Windows, Groq free tier):
  `openai/gpt-oss-120b` and `qwen/qwen3.8-27b` both run (thousands of
  tokens, 2-3 LLM calls) but every turn ends with `tool_calls: 0` and
  "I could not safely update the task conditions. Please restate the
  current task and its required conditions." Reproduced across fresh
  sessions, a path-only tool, `forced_tools=["analyze_listing"]`, and
  natural-language prompts. Root cause from SDK source: entry turns
  require the model to attach a complex `task_update` object (verbatim
  user_quote, expected_revision, condition keys) to exactly one tool
  call; these models do not emit it validly, so the whole turn is
  rejected with a clarify message and no tool executes. There is no
  documented opt-out or simpler mode for one-shot SDK agents, and the
  error does not say which field failed. Suggestion: a
  `task_context="off"`/simple mode for SDK agents, or field-level
  validation errors + one automatic repair retry. Update: a later run
  with the same setup succeeded (`tool_calls: 1`, full brief written,
  see output/model-run-groq.md), so the check is flaky rather than a
  hard block — success seems to depend on the model emitting a valid
  task_update on that particular turn, with no retry guidance.
- Sandbox VM had no Ollama and ~0.6 MB/s download
  bandwidth (1.68 GB Ollama tarball ≈ 47 min) and no API keys by design.
  Provider config for Ollama/Groq/Cerebras/Cortensor Portal is prepared and
  documented in README; the demo recording runs Option B/C.
- Cortensor Portal hosted model (no access key), MCP, A2A, channels, daemon.
- Pollinations anonymous free tier (no account/key) was tried as a
  zero-cost model path on 2026-12-15 via a custom OpenAI-compatible
  base_url (`https://text.pollinations.ai/openai`, model `openai-fast`).
  Tiny prompts succeed, but agent-size requests fail upstream: HTTP 413
  over its 16,000-char cap (an OpenMinion decide turn is ~23 KB with
  tool catalog), and HTTP 400 `Invalid model or alias:
  "openai/gpt-6-luna:classic"` for system messages, native tool
  definitions, and even ~900-char user prompts. A local shim that
  stripped tools, folded system text into the user message, truncated
  to <9 KB and retried the 45s free limit still hit the same 400.
  Conclusion: that free tier cannot currently carry an OpenMinion turn;
  use Ollama or a free Groq/Cerebras key for the model-backed run.
  Finding for OpenMinion: a documented way to shrink the decide-phase
  prompt (tool catalog + state dump) would make small/free models viable.
