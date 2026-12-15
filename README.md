# BountyBrief Agent — Cortensor Hackathon #5 entry

A small OpenMinion agent for zero-budget hackathon/bounty hunters. Paste a
listing into a text file; BountyBrief returns a structured brief — prize,
deadline, eligibility, submission checklist, red flags (entry fees, seed
phrase requests, locked tokens, capital-at-risk), and a transparent
GO / CAUTION / NO-GO verdict. It is the workflow its author actually uses
to decide which hackathons are worth entering with no money to spend.

Built with the **OpenMinion 0.1 Python SDK** (tested with openminion
0.1.27, Python 3.12). See `BUILDING_BLOCKS.md` for what was exercised and
`WHAT_WE_LEARNED.md` for feedback.

## How it uses OpenMinion

- `from openminion import Agent, tool` — the agent is an OpenMinion
  `Agent` with instructions and three custom tools registered via
  `@tool(min_scope="READ_ONLY", idempotent=True)`:
  `read_listing`, `extract_facts` (deterministic prize/date/requirement
  extraction), `score_listing` (transparent checklist + red-flag scan).
- Sessions: every run uses a named `session_id`, persisted by OpenMinion
  (`openminion sessions list` shows the turns).
- Permissions: all custom tools are read-only and idempotent; the agent
  cannot write files, spend money, or submit anything.
- Diagnostics: `openminion doctor`, `openminion tools list` (106 built-in
  tools), and per-run stats (`tool_calls`, tokens, duration) are surfaced
  in the output.
- Grounding: deterministic tool output is placed in the prompt so a small
  local model cannot invent prizes or deadlines.

## Setup (zero cost)

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install openminion          # 0.1.27 at time of writing
```

### Option A — offline smoke test (no credentials, NOT model-backed)

```bash
export OPENMINION_HOME=$PWD/.om-home
openminion config init --provider echo
python -m bountybrief examples/cortensor-hackathon-5.md \
  --config .om-home/.openminion/agents.json
```

The echo provider only echoes the prompt and never calls tools; the
deterministic brief still prints and the output labels the run honestly.

### Option B — real model, free, local (recommended for the demo)

```bash
# Install Ollama from ollama.com, then:
ollama pull llama3.1            # or a smaller model, e.g. qwen2.5:3b
export OPENMINION_HOME=$PWD/.om-home
openminion setup --provider ollama --model llama3.1 --no-chat
python -m bountybrief examples/cortensor-hackathon-5.md \
  --config .om-home/.openminion/agents.json --session bountybrief-demo
```

### Option C — real model, free-tier API key (get your own key)

Groq and Cerebras offer free tiers; OpenMinion ships presets for both:

```bash
export GROQ_API_KEY=...         # your own key, never commit it
openminion setup --provider groq --model openai/gpt-oss-120b --no-chat
# or: export CEREBRAS_API_KEY=... ; openminion setup --provider cerebras --no-chat
# or Cortensor Portal if you have access:
# export CORTENSOR_API_KEY=... ; openminion setup --provider cortensor-portal --no-chat
python -m bountybrief examples/cortensor-hackathon-5.md \
  --config .om-home/.openminion/agents.json
```

## Run

```bash
python -m bountybrief <listing.md> [--config PATH] [--session ID]
                      [--no-agent] [--out FILE]
python -m unittest discover -s tests -v
```

Try the scam detector: `python -m bountybrief examples/scammy-bounty.md --no-agent`
→ **NO-GO** (entry fee, seed-phrase request, guaranteed returns).

## Demo video

https://youtu.be/ND9_CwSbT4g (72 seconds)

## Honest status

Developed and tested in a sandbox VM with only the echo provider: the
deterministic brief, tools, sessions, doctor, and provider setup are
verified end-to-end (see `output/`). A real model-backed run was done
on 2026-12-15 with a free Groq key (`openai/gpt-oss-120b`): the agent
called its tool (`tool_calls: 1`, 11,439 input / 2,397 output tokens,
6 LLM calls) and wrote the full brief — transcript in
`output/model-run-groq.md`. Earlier attempts hit OpenMinion's entry
task-context check (`tool_calls: 0`); that rough edge is documented
with repro in BUILDING_BLOCKS.md. No paid API, server, or capital is
used anywhere.
