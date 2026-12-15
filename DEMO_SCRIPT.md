# Demo video script (target 2-3 minutes, limit 1-5)

Before recording: Ollama running with a pulled model OR a free-tier key
exported (Groq/Cerebras/Cortensor Portal). Terminal font large. Repo open.

1. **Hook (0:00-0:15)** — Narration: "I'm a zero-budget hackathon hunter.
   BountyBrief is an OpenMinion agent that reads a listing and tells me
   prize, deadline, red flags, and go or no-go — before I waste a day."
   Show: repo file tree (bountybrief/, examples/, tests/).
2. **Setup (0:15-0:40)** — Run:
   `pip install openminion` (already installed; show `openminion --version`)
   `openminion setup --list-providers --json | head` — "20 providers,
   Ollama needs no key; I'm using <provider/model>."
   `openminion doctor` — scroll OK lines.
3. **Model-backed run (0:40-1:40)** — Run:
   `python -m bountybrief examples/cortensor-hackathon-5.md --config .om-home/.openminion/agents.json --session bountybrief-demo`
   Narrate the brief as it prints: $1,150 pool, Dec 19 deadline, checklist,
   red flag = half the prize locked in staking, verdict GO 80/100.
   Point at run stats line: tool_calls > 0, tokens, duration.
4. **Scam check (1:40-2:10)** — Run:
   `python -m bountybrief examples/scammy-bounty.md --no-agent`
   "Entry fee, seed-phrase request, guaranteed returns — NO-GO, 20/100.
   This is the money-saving part."
5. **Sessions + tests (2:10-2:35)** — Run `openminion sessions list`
   (persisted session) and `python -m unittest discover -s tests` (5 tests OK).
6. **Feedback close (2:35-3:00)** — Show BUILDING_BLOCKS.md /
   WHAT_WE_LEARNED.md headlines. "What broke: echo never calls tools and
   forced_tools is silently ignored — full repro in the repo. What worked:
   Agent + @tool embed API, read-only scopes, doctor, sessions."

Upload unlisted/public, paste link in README + DoraHacks BUIDL + PR.
