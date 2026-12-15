"""Read-only tools for the BountyBrief agent.

Each tool is registered with OpenMinion via @tool(min_scope="READ_ONLY",
idempotent=True). OpenMinion keeps the decorated function directly callable,
so the same tools power both the model-driven agent turn and the deterministic
offline brief (used when only the echo provider is configured).
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from openminion import tool

MAX_LISTING_CHARS = 60_000

_MONEY_RE = re.compile(
    r"(?:\$|US\$)\s?[\d,]+(?:\.\d+)?(?:\s?(?:k|K|million|M))?"
    r"|[\d,]+(?:\.\d+)?\s?(?:USDC|USDT|USD|dollars)\b"
    r"|[\d,]+(?:\.\d+)?\s?\$[A-Z]{2,10}\b"
)
_DATE_RE = re.compile(
    r"\b(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|"
    r"Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|"
    r"Dec(?:ember)?)\s+\d{1,2}(?:st|nd|rd|th)?(?:,?\s+\d{4})?"
    r"|\b\d{4}-\d{2}-\d{2}\b|\b\d{1,2}/\d{1,2}/\d{4}\b"
)
_URL_RE = re.compile(r"https?://[^\s)\]>\"']+")
_HANDLE_RE = re.compile(r"(?<![\w.])@[A-Za-z0-9_]{2,30}\b")
_DEADLINE_HINTS = ("deadline", "closes", "closing", "due", "ends", "submit by", "submission")
_REQUIREMENT_HINTS = (
    "must", "required", "requirement", "submit", "submission", "demo video",
    "public repo", "repository", "readme", "follow", "tag ", "register",
    "eligib", "open to", "teams of", "solo",
)
_RED_FLAGS = {
    "entry fee / pay to enter": r"entry fee|pay(?:ment)? to (?:enter|participate|register)",
    "seed phrase / private key request": r"seed phrase|private key|recovery phrase",
    "guaranteed returns": r"guaranteed (?:return|profit|income|win)",
    "upfront deposit": r"upfront (?:deposit|payment)|deposit (?:required|to qualify)",
    "capital at risk / fund a wallet": r"fund (?:your|the|an?) (?:wallet|account)|minimum (?:deposit|balance|volume)",
    "prize in locked/illiquid token": r"staking (?:lock|pool)|one-month lock|vesting|locked for|lock-?up",
    "fake engagement encouraged": r"buy (?:likes|views|followers)|engagement (?:farm|pod)",
}


@tool(min_scope="READ_ONLY", idempotent=True)
def read_listing(path: str) -> str:
    """Read a hackathon/bounty listing from a local text or markdown file."""
    p = Path(path).expanduser()
    if not p.is_file():
        return json.dumps({"error": f"listing file not found: {path}"})
    text = p.read_text(encoding="utf-8", errors="replace")
    truncated = len(text) > MAX_LISTING_CHARS
    return json.dumps(
        {"path": str(p), "chars": len(text), "truncated": truncated,
         "text": text[:MAX_LISTING_CHARS]}
    )


def _lines_with(text: str, hints: tuple[str, ...], limit: int = 12) -> list[str]:
    out: list[str] = []
    for raw in text.splitlines():
        line = raw.strip(" -*#\t")
        if line and any(h in line.lower() for h in hints) and line not in out:
            out.append(line[:240])
        if len(out) >= limit:
            break
    return out


@tool(min_scope="READ_ONLY", idempotent=True)
def analyze_listing(path: str) -> str:
    """Analyze a listing file by path: extract facts and score it in one
    call. Returns JSON with facts, score, verdict and red flags. Prefer
    this over passing the full listing text as a tool argument."""
    loaded = json.loads(read_listing(path))
    if "error" in loaded:
        return json.dumps(loaded)
    text = loaded["text"]
    return json.dumps(
        {"facts": json.loads(extract_facts(text)),
         "score": json.loads(score_listing(text))},
        indent=2,
    )


@tool(min_scope="READ_ONLY", idempotent=True)
def extract_facts(listing_text: str) -> str:
    """Extract prizes, dates, deadlines, links, handles and requirements
    from listing text using deterministic patterns. Returns JSON."""
    money = sorted(set(m.group(0).strip().rstrip(",.") for m in _MONEY_RE.finditer(listing_text)))
    dates = sorted(set(m.group(0).strip() for m in _DATE_RE.finditer(listing_text)))
    urls = sorted(set(_URL_RE.findall(listing_text)))[:20]
    handles = sorted(set(_HANDLE_RE.findall(listing_text)))
    return json.dumps(
        {
            "prize_mentions": money[:20],
            "date_mentions": dates[:20],
            "deadline_lines": _lines_with(listing_text, _DEADLINE_HINTS),
            "requirement_lines": _lines_with(listing_text, _REQUIREMENT_HINTS),
            "urls": urls,
            "handles_to_tag_or_follow": handles,
        },
        indent=2,
    )


@tool(min_scope="READ_ONLY", idempotent=True)
def score_listing(listing_text: str) -> str:
    """Score a listing for a zero-budget builder: prize clarity, deadline
    clarity, submission path, eligibility, and red flags. Returns JSON with
    a transparent go / caution / no-go verdict."""
    low = listing_text.lower()
    facts = json.loads(extract_facts(listing_text))
    checks = {
        "prize_amount_stated": bool(facts["prize_mentions"]),
        "deadline_stated": bool(facts["deadline_lines"] and facts["date_mentions"]),
        "submission_path_stated": any(
            w in low for w in ("submit", "submission", "pull request", "pr to", "form")
        ),
        "eligibility_stated": any(
            w in low for w in ("eligib", "open to", "worldwide", "anyone", "teams", "solo")
        ),
        "judging_criteria_stated": any(
            w in low for w in ("judging", "criteria", "evaluation", "scored", "weight")
        ),
        "free_to_enter": not re.search(
            r"entry fee|pay(?:ment)? to (?:enter|participate|register)", low
        ),
    }
    red_flags = [name for name, pat in _RED_FLAGS.items() if re.search(pat, low)]
    hard_stop = [f for f in red_flags if "seed phrase" in f or "entry fee" in f
                 or "upfront" in f or "guaranteed" in f]
    score = sum(checks.values()) * 15 + (10 if not red_flags else 0)
    score = max(0, min(100, score - 10 * len(red_flags)))
    verdict = "NO-GO" if hard_stop else ("GO" if score >= 70 else "CAUTION")
    return json.dumps(
        {"score_out_of_100": score, "verdict": verdict, "checks": checks,
         "red_flags": red_flags},
        indent=2,
    )
