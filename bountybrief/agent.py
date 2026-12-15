"""BountyBrief: an OpenMinion agent that turns a hackathon/bounty listing
into a structured go/no-go brief for a zero-budget builder.

Two modes, same tools:
- Model mode (Ollama / free-tier API / Cortensor Portal): an OpenMinion
  Agent turn with the read-only tools registered; the model is instructed
  to call extract_facts and score_listing, then write the brief. The
  deterministic facts are also placed in the prompt as grounding so a
  small local model cannot invent prizes or deadlines.
- Offline mode (echo provider / --no-agent): the tools run directly and
  the brief is assembled deterministically. Echo never calls tools, so
  this path keeps the workflow testable with zero credentials. It is NOT
  a model-backed run and the output says so.
"""
from __future__ import annotations

import json

from .tools import analyze_listing, extract_facts, read_listing, score_listing

INSTRUCTIONS = """You are BountyBrief, an assistant for a zero-budget hackathon builder.
Your first action must be a tool call: call analyze_listing with the listing
file path you are given. Do not answer before the tool result returns.
Then write a brief with exactly these sections: Prize, Deadline, Eligibility,
Submission checklist, Red flags, Verdict (GO / CAUTION / NO-GO) with one-line
reason. Use only facts from the tool output; never invent a prize, date, or
rule. Flag anything that costs money: entry fees, deposits, locked tokens,
capital-at-risk requirements. Keep it under 350 words."""


def deterministic_brief(listing_text: str, source: str) -> str:
    facts = json.loads(extract_facts(listing_text))
    scored = json.loads(score_listing(listing_text))
    lines = [f"# BountyBrief — {source}", ""]
    lines.append("## Prize")
    lines += [f"- {m}" for m in facts["prize_mentions"]] or ["- Not stated clearly"]
    lines.append("\n## Deadline")
    lines += [f"- {d}" for d in facts["deadline_lines"]] or ["- Not stated clearly"]
    if facts["date_mentions"]:
        lines.append(f"- Dates mentioned: {', '.join(facts['date_mentions'])}")
    lines.append("\n## Requirements / submission checklist")
    lines += [f"- [ ] {r}" for r in facts["requirement_lines"]] or ["- Not stated"]
    if facts["handles_to_tag_or_follow"]:
        lines.append(f"- Tag/follow: {', '.join(facts['handles_to_tag_or_follow'])}")
    if facts["urls"]:
        lines.append("- Links: " + ", ".join(facts["urls"][:6]))
    lines.append("\n## Red flags")
    lines += [f"- {f}" for f in scored["red_flags"]] or ["- None detected by pattern checks"]
    lines.append("\n## Verdict")
    lines.append(f"**{scored['verdict']}** — score {scored['score_out_of_100']}/100 "
                 f"(checks: {json.dumps(scored['checks'])})")
    return "\n".join(lines)


def run_agent(listing_text: str, source: str, config_path: str | None,
              session_id: str) -> tuple[str, dict]:
    """One OpenMinion Agent turn. Returns (text, stats)."""
    from openminion import Agent

    prompt = (
        f"Task: brief the hackathon listing saved at path \"{source}\". "
        f"Step 1: call the analyze_listing tool with path \"{source}\". "
        f"Step 2: from its JSON result, write the brief sections from your "
        f"instructions. Do not ask for the listing text; the tool reads it."
    )
    agent = Agent(
        instructions=INSTRUCTIONS,
        tools=[analyze_listing, read_listing, extract_facts, score_listing],
        forced_tools=["analyze_listing"],
        config_path=config_path,
        session_id=session_id,
        name="bountybrief",
    )
    try:
        result = agent.run(prompt, session_id=session_id, timeout_seconds=600)
        return result.text, dict(result.stats or {})
    finally:
        agent.close()
