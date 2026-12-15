"""CLI: python -m bountybrief <listing-file> [--config PATH] [--session ID]
[--no-agent] [--out FILE]

Default: deterministic brief + one OpenMinion Agent turn (model mode when a
real provider is configured; echo mode is labelled honestly in the output).
"""
from __future__ import annotations

import argparse
import json
import os
import sys

from .agent import deterministic_brief, run_agent
from .tools import read_listing


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="bountybrief")
    ap.add_argument("listing", help="path to listing text/markdown file")
    ap.add_argument("--config", default=os.environ.get("OPENMINION_CONFIG"),
                    help="OpenMinion config path (agents.json)")
    ap.add_argument("--session", default="bountybrief-demo")
    ap.add_argument("--no-agent", action="store_true",
                    help="deterministic brief only, no Agent turn")
    ap.add_argument("--out", help="also write output to this file")
    args = ap.parse_args(argv)

    loaded = json.loads(read_listing(args.listing))
    if "error" in loaded:
        print(loaded["error"], file=sys.stderr)
        return 2
    text = loaded["text"]

    out = [deterministic_brief(text, args.listing)]
    if not args.no_agent:
        agent_text, stats = run_agent(text, args.listing, args.config, args.session)
        out.append("\n---\n## OpenMinion agent turn\n")
        out.append(agent_text)
        out.append(f"\n[run stats: {json.dumps(stats)}]")
        if stats.get("tool_calls", 0) == 0:
            out.append("[note: 0 tool calls — this provider (echo) does not call "
                       "tools or act as a model; configure Ollama or a free-tier "
                       "provider for the model-backed run. See README.]")
    rendered = "\n".join(out)
    print(rendered)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(rendered + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
