# What We Learned — OpenMinion 0.1 feedback from a zero-budget builder

Context: built BountyBrief in one evening, no paid API, no server. The
embed API (`Agent` + `@tool`) is genuinely pleasant — instructions, tools,
session, run, stats in ~15 lines. Provider presets with credential env
names and recommended models made free-tier planning trivial. Doctor and
sessions list gave confidence fast. The friction below is ordered by how
much it cost a first-time builder.

## Actionable feedback

1. **Give echo a scripted tool-calling mode.** The single biggest gap:
   with echo, tools never fire and `forced_tools` silently does nothing,
   so tool wiring, permissions, and result formatting can't be tested
   without a model. Even a deterministic "call forced_tools with
   schema-derived dummy args, then echo" mode would unblock CI and
   hackathon smoke tests. At minimum, warn when forced_tools is set but
   the provider cannot call tools.
2. **List echo in `setup --list-providers`** (marked credential-free,
   not model-backed). Discoverability of the zero-cost path matters for
   exactly the builders Cortensor wants to onboard.
3. **Compact `AgentRunResult` repr.** Default repr should show text,
   stats, session/run ids; full metadata behind `.raw` / a debug method.
   Typed metadata (ints/objects, not JSON-in-strings) would remove a
   whole class of parsing code.
4. **A 20-line "first agent" example in the package** (`openminion
   scaffold` exists — point to it from `--help` and from config init
   output). We reverse-engineered signatures with `inspect`; docs may
   exist, but the CLI never told us where.
5. **Doctor: separate "demo blockers" from operator hardening.** Fresh
   local config WARNs (identity bundle, untrusted-content boundary) read
   as failures to a beginner. A `--profile local-demo` or severity split
   ("blocks your run" vs "production advice") would help.
6. **`openminion run --json`** for scripting/CI parity with `tools list`.
7. **Small-model guidance.** Recommended Ollama model is llama3.1 (8B) —
   heavy for low-end laptops. Documenting a tested small model
   (e.g. qwen2.5:3b) and its tool-calling reliability would help
   zero-budget builders choose.
8. **What worked and should be kept:** `@tool` leaving functions directly
   callable (tests + deterministic fallback for free), read-only scope
   vocabulary, honest "connection not tested" setup messaging, session
   persistence with a readable CLI, fast lazy import.

## Product idea from our workflow

Hackathon builders repeatedly evaluate listings under time pressure.
A first-party "listing brief" skill/example (prize, deadline, red flags,
go/no-go) would be a natural OpenMinion showcase — BountyBrief is a
starting point, MIT-style reuse welcome.
