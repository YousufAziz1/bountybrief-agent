# BountyBrief — examples/cortensor-hackathon-5.md

## Prize
- $1,150
- $100
- $200
- $300
- $50
- $500

## Deadline
- Submission deadline: December 19, 2026, 07:59 UTC. Evaluation and winner
- announcement after submissions close.
- Dates mentioned: December 19, 2026

## Requirements / submission checklist
- [ ] What to submit
- [ ] A public source repository and README with setup and run instructions.
- [ ] One working example and a 1-5 minute demo video showing the agent
- [ ] Submit a PR linking your public project to the dedicated Hackathon #5
- [ ] repository, and submit the BUIDL on DoraHacks.
- [ ] Follow OpenMinion and Cortensor on GitHub and on X.
- [ ] Awards are discretionary; meeting the requirements does not guarantee a
- [ ] prize. Cortensor may require identity or eligibility checks for payout.
- [ ] Submission deadline: December 19, 2026, 07:59 UTC. Evaluation and winner
- [ ] announcement after submissions close.
- [ ] products used in the project. Open to individuals and teams worldwide.

## Red flags
- prize in locked/illiquid token

## Verdict
**GO** — score 80/100 (checks: {"prize_amount_stated": true, "deadline_stated": true, "submission_path_stated": true, "eligibility_stated": true, "judging_criteria_stated": true, "free_to_enter": true})

---
## OpenMinion agent turn

openminion: Brief this listing from examples/cortensor-hackathon-5.md. First call extract_facts and score_listing on the listing text, then write the brief.

Grounding facts (tool output, do not contradict):
{
  "prize_mentions": [
    "$1,150",
    "$100",
    "$200",
    "$300",
    "$50",
    "$500"
  ],
  "date_mentions": [
    "December 19, 2026"
  ],
  "deadline_lines": [
    "Submission deadline: December 19, 2026, 07:59 UTC. Evaluation and winner",
    "announcement after submissions close."
  ],
  "requirement_lines": [
    "What to submit",
    "A public source repository and README with setup and run instructions.",
    "One working example and a 1-5 minute demo video showing the agent",
    "Submit a PR linking your public project to the dedicated Hackathon #5",
    "repository, and submit the BUIDL on DoraHacks.",
    "Follow OpenMinion and Cortensor on GitHub and on X.",
    "Awards are discretionary; meeting the requirements does not guarantee a",
    "prize. Cortensor may require identity or eligibility checks for payout.",
    "Submission deadline: December 19, 2026, 07:59 UTC. Evaluation and winner",
    "announcement after submissions close.",
    "products used in the project. Open to individuals and teams worldwide."
  ],
  "urls": [],
  "handles_to_tag_or_follow": []
}
{
  "score_out_of_100": 80,
  "verdict": "GO",
  "checks": {
    "prize_amount_stated": true,
    "deadline_stated": true,
    "submission_path_stated": true,
    "eligibility_stated": true,
    "judging_criteria_stated": true,
    "free_to_enter": true
  },
  "red_flags": [
    "prize in locked/illiquid token"
  ]
}

Listing text:
# Cortensor Hackathon #5

Build a small, working agent with the OpenMinion 0.1 Python SDK for
Cortensor Mainnet Full Alpha. Show it running and tell us what worked,
what broke, and what should improve. OpenMinion is the main build path;
Cortensor Portal is an encouraged hosted-model path for participants who
have access.

## What to submit
- An agent or agent-powered application that uses the OpenMinion SDK as a
  meaningful part of its runtime.
- A public source repository and README with setup and run instructions.
- A short explanation of the OpenMinion SDK workflow.
- One working example and a 1-5 minute demo video showing the agent
  running with a real model and its result.
- Submit a PR linking your public project to the dedicated Hackathon #5
  repository, and submit the BUIDL on DoraHacks.
- Follow OpenMinion and Cortensor on GitHub and on X.

## Prizes
Prizes are stated in USD value and paid in $COR equivalent. Total pool
$1,150: 1st place $500, 2nd place $300, 3rd place $200, 4th place $100,
5th place $50. For each prize, 50% is distributed upfront as liquid $COR
and the remaining 50% goes to a staking pool with a one-month lock.
Awards are discretionary; meeting the requirements does not guarantee a
prize. Cortensor may require identity or eligibility checks for payout.

## Timeline
Submission deadline: December 19, 2026, 07:59 UTC. Evaluation and winner
announcement after submissions close.

## Evaluation
- Working functionality and useful outcome: 25%
- Meaningful OpenMinion SDK usage: 20%
- Reproducibility and demo quality: 20%
- Building-block findings and improvement feedback: 25%
- Relevance to Cortensor builder workflows: 10%
Bonus points for reporting and fixing bugs in OpenMinion or Cortensor
products used in the project. Open to individuals and teams worldwide.

[run stats: {"input_tokens": 0, "output_tokens": 0, "cache_read_tokens": 0, "llm_calls": 4, "tool_calls": 0, "tool_errors": 0, "duration_ms": 536}]
[note: 0 tool calls — this provider (echo) does not call tools or act as a model; configure Ollama or a free-tier provider for the model-backed run. See README.]
