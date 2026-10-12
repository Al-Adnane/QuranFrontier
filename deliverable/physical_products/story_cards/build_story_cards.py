#!/usr/bin/env python3
"""
Kids' Asbab al-Nuzul Story Cards — content pipeline.
Pulls every verse with a documented occasion of revelation (has_specific_sabab=true)
from the verified asbab corpus, and turns it into a short narrated-card script.
Each card maps to one NFC tag; a reader device plays back the script on tap.

Only includes entries graded sahih/hasan by default — skip weak narrations for a kids' product.

Two age tiers:
  - "gentle" (~4-7yo): filtered to exclude any conflict/interfaith-tension content.
    We do NOT auto-rewrite historical facts to sound softer — that risks distorting
    sourced content. Instead we simply hold those entries back from this tier.
  - "standard" (~8-12yo): full eligible set, but restructured into a calmer
    three-beat template (Setting / What Happened / Why This Verse Came) instead
    of pasting the raw scholarly summary as one dense paragraph.

Usage: python3 build_story_cards.py --tier gentle
       python3 build_story_cards.py --tier standard --surah Al-Baqarah
       python3 build_story_cards.py --tier standard --limit 20 --min-grade sahih
"""
import argparse
import json
import os
import re

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ASBAB = os.path.join(BASE, "corpus/asbab_corpus.json")

GRADE_RANK = {"daif": 0, "hasan": 1, "sahih": 2}

# Content-tension signal words. Presence doesn't mean the entry is wrong or
# unusable — it means "this touches on conflict/interfaith friction" and is
# held back from the youngest tier by policy, not rewritten.
TENSION_KEYWORDS = [
    "jew", "christian", "polytheist", "hypocrit", "mock", "ridicule", "curse",
    "war", "kill", "fight", "tribe", "insult", "enemy", "battle", "persecut",
    "slander", "accus", "conspir", "disbeliev",
]


def _has_tension(text):
    t = text.lower()
    return any(k in t for k in TENSION_KEYWORDS)


def load_entries(min_grade="hasan"):
    data = json.load(open(ASBAB, encoding="utf-8"))["entries"]
    min_rank = GRADE_RANK.get(min_grade, 1)
    out = []
    for v in data.values():
        if not v.get("has_specific_sabab"):
            continue
        grade = v.get("authenticity", "").lower()
        if GRADE_RANK.get(grade, -1) < min_rank:
            continue
        out.append(v)
    return out


def _split_setting_event(summary):
    """Best-effort split of the scholarly summary into a 'setting' clause and
    an 'event' clause, so the standard-tier template reads as two calm beats
    instead of one dense paragraph. Falls back to the whole summary as the
    event if no clean split point is found."""
    parts = re.split(r"(?<=[.!?])\s+", summary.strip())
    if len(parts) >= 2:
        return parts[0], " ".join(parts[1:])
    return None, summary.strip()


def to_card_script(entry, card_id, tier):
    setting, event = _split_setting_event(entry["sabab_summary"])
    title = f"The Story Behind {entry['surah_name']} {entry['verse_key']}"

    if tier == "gentle":
        narration = (
            f"Here is the story behind a verse from {entry['surah_name']}. "
            f"{entry['sabab_summary']} "
            f"And so, Allah sent down this verse."
        )
    else:  # standard
        narration = " ".join(filter(None, [
            f"The Setting: {setting}" if setting else None,
            f"What Happened: {event}",
            "Why This Verse Came: Allah sent down this verse in response to what you just heard.",
        ]))

    return {
        "card_id": card_id,
        "tier": tier,
        "verse_key": entry["verse_key"],
        "surah_name": entry["surah_name"],
        "title": title,
        "narration_script": narration,
        "source_note": f"Source: {entry.get('hadith_source', 'classical tafsir')} "
                        f"(narrated by {entry.get('narrator', 'unknown')}, "
                        f"grade: {entry.get('authenticity', 'unrated')})",
        "period": entry.get("period"),
        "contains_tension_content": _has_tension(entry["sabab_summary"]),
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--surah", type=str, default=None, help="surah name filter, e.g. Al-Baqarah")
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--min-grade", default="hasan", choices=["daif", "hasan", "sahih"])
    ap.add_argument("--tier", default="standard", choices=["gentle", "standard"])
    args = ap.parse_args()

    entries = load_entries(args.min_grade)
    if args.surah:
        entries = [e for e in entries if e["surah_name"] == args.surah]

    if args.tier == "gentle":
        entries = [e for e in entries if not _has_tension(e["sabab_summary"])]

    if args.limit:
        entries = entries[: args.limit]

    cards = [to_card_script(e, f"card_{i+1:04d}", args.tier) for i, e in enumerate(entries)]
    print(json.dumps({"tier": args.tier, "total_cards": len(cards), "cards": cards},
                      ensure_ascii=False, indent=2))
