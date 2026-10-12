"""
Wikidata SPARQL Entity Linking Integration for the Quran Corpus.

Queries the Wikidata SPARQL endpoint for Quranic entities (prophets, places,
tribes/groups), saves resolved entities to wikidata_entities.json, and
cross-references with asbab_corpus.json by injecting Wikidata QIDs into
matching asbab entries.
"""

import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

REPO_ROOT = Path(str(Path(__file__).resolve().parents[2]))
CORPUS_DIR = REPO_ROOT / "corpus"
INTEGRATIONS_DIR = CORPUS_DIR / "integrations"
ASBAB_PATH = CORPUS_DIR / "asbab_corpus.json"
OUTPUT_PATH = INTEGRATIONS_DIR / "wikidata_entities.json"
ASBAB_ENRICHED_PATH = INTEGRATIONS_DIR / "asbab_corpus_enriched.json"

SPARQL_ENDPOINT = "https://query.wikidata.org/sparql"
USER_AGENT = "QuranFrontier/1.0 (Quranic corpus research; https://github.com/quranfrontier)"
REQUEST_DELAY = 1.2  # seconds between requests to respect rate limits

# ---------------------------------------------------------------------------
# Entity definitions
# ---------------------------------------------------------------------------

PROPHETS = {
    "موسى":    {"english": "Moses",            "search_label": "Moses"},
    "عيسى":    {"english": "Jesus",            "search_label": "Jesus"},
    "إبراهيم": {"english": "Abraham",          "search_label": "Abraham"},
    "نوح":     {"english": "Noah",             "search_label": "Noah"},
    "آدم":     {"english": "Adam",             "search_label": "Adam"},
    "يوسف":    {"english": "Joseph",           "search_label": "Joseph"},
    "داود":    {"english": "David",            "search_label": "David"},
    "سليمان":  {"english": "Solomon",          "search_label": "Solomon"},
    "محمد":    {"english": "Muhammad",         "search_label": "Muhammad"},
    "يحيى":    {"english": "John the Baptist", "search_label": "John the Baptist"},
    "إسماعيل": {"english": "Ishmael",          "search_label": "Ishmael"},
    "إسحاق":  {"english": "Isaac",            "search_label": "Isaac"},
    "يعقوب":   {"english": "Jacob",            "search_label": "Jacob"},
    "أيوب":    {"english": "Job",              "search_label": "Job"},
    "يونس":    {"english": "Jonah",            "search_label": "Jonah"},
    "لوط":     {"english": "Lot",              "search_label": "Lot"},
    "هود":     {"english": "Hud",              "search_label": "Hud"},
    "صالح":    {"english": "Salih",            "search_label": "Salih"},
    "شعيب":    {"english": "Shuaib",           "search_label": "Shuaib"},
}

PLACES = {
    "مكة":          {"english": "Mecca",             "search_label": "Mecca"},
    "المدينة":      {"english": "Medina",            "search_label": "Medina"},
    "بيت المقدس":   {"english": "Jerusalem",         "search_label": "Jerusalem"},
    "مصر":          {"english": "Egypt",             "search_label": "Egypt"},
    "الشام":        {"english": "Levant",            "search_label": "Levant"},
    "بدر":          {"english": "Battle of Badr",    "search_label": "Battle of Badr"},
    "أحد":          {"english": "Battle of Uhud",    "search_label": "Battle of Uhud"},
    "سيناء":        {"english": "Sinai Peninsula",   "search_label": "Sinai Peninsula"},
    "بابل":         {"english": "Babylon",           "search_label": "Babylon"},
    "نينوى":        {"english": "Nineveh",           "search_label": "Nineveh"},
}

TRIBES = {
    "قريش":        {"english": "Quraysh",         "search_label": "Quraysh"},
    "بني إسرائيل": {"english": "Israelites",      "search_label": "Israelites"},
    "عاد":         {"english": "ʿĀd",             "search_label": "Ad (people)"},
    "ثمود":        {"english": "Thamud",          "search_label": "Thamud"},
    "فرعون":       {"english": "Pharaoh (Exodus)", "search_label": "Pharaoh of the Exodus"},
}

ALL_ENTITIES = {
    "PROPHET": PROPHETS,
    "PLACE": PLACES,
    "TRIBE": TRIBES,
}

# ---------------------------------------------------------------------------
# SPARQL helpers
# ---------------------------------------------------------------------------

def _sparql_query(sparql: str) -> dict:
    """Execute a SPARQL query against the Wikidata endpoint and return parsed JSON."""
    params = urllib.parse.urlencode({"query": sparql, "format": "json"})
    url = f"{SPARQL_ENDPOINT}?{params}"
    req = urllib.request.Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": USER_AGENT,
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception as exc:
        print(f"  [WARN] SPARQL request failed: {exc}")
        return {"results": {"bindings": []}}


def _first_binding(data: dict) -> dict | None:
    bindings = data.get("results", {}).get("bindings", [])
    # Skip disambiguation pages (description contains "disambiguation")
    for b in bindings:
        desc = b.get("itemDescription", {}).get("value", "")
        if "disambiguation" not in desc.lower():
            return b
    return bindings[0] if bindings else None


def _extract_qid(uri: str) -> str | None:
    """Extract Q-identifier from a Wikidata entity URI."""
    m = re.search(r"(Q\d+)$", uri)
    return m.group(1) if m else None


def _parse_coord(wkt: str) -> dict | None:
    """Parse a WKT Point literal like 'Point(39.826 21.4225)' into lat/lon."""
    m = re.match(r"Point\(([+-]?\d+\.?\d*)\s+([+-]?\d+\.?\d*)\)", wkt)
    if m:
        lon, lat = float(m.group(1)), float(m.group(2))
        return {"lat": lat, "lon": lon}
    return None


def _parse_year(dt: str) -> int | None:
    """Extract year from an xsd:dateTime string like '-1300-01-01T00:00:00Z'."""
    m = re.match(r"(-?\d+)-\d{2}-\d{2}T", dt)
    return int(m.group(1)) if m else None


def _format_period(birth_year: int | None, death_year: int | None) -> str | None:
    if birth_year is None and death_year is None:
        return None
    parts = []
    if birth_year is not None:
        parts.append(str(birth_year))
    if death_year is not None:
        parts.append(str(death_year))
    return "/".join(parts)

# ---------------------------------------------------------------------------
# Core lookup
# ---------------------------------------------------------------------------

BASE_SPARQL = """
SELECT ?item ?itemLabel ?itemDescription ?coord ?birth ?death WHERE {{
  ?item rdfs:label "{label}"@en .
  OPTIONAL {{ ?item wdt:P625 ?coord. }}
  OPTIONAL {{ ?item wdt:P569 ?birth. }}
  OPTIONAL {{ ?item wdt:P570 ?death. }}
  SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }}
}}
LIMIT 5
"""

# Fallback: search by alt label for entities whose canonical English label differs
ALT_LABEL_SPARQL = """
SELECT ?item ?itemLabel ?itemDescription ?coord ?birth ?death WHERE {{
  ?item skos:altLabel "{label}"@en .
  OPTIONAL {{ ?item wdt:P625 ?coord. }}
  OPTIONAL {{ ?item wdt:P569 ?birth. }}
  OPTIONAL {{ ?item wdt:P570 ?death. }}
  SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }}
}}
LIMIT 5
"""

# Direct QID lookup — verified correct Wikidata entity IDs
KNOWN_QIDS: dict[str, str] = {
    # Prophets (verified via SPARQL)
    "Moses":              "Q9077",    # Abrahamic prophet said to have led the Israelites out of Egypt
    "Jesus":              "Q302",     # central figure of Christianity
    "Abraham":            "Q9181",    # patriarch of the Abrahamic religions
    "Noah":               "Q80228",   # figure in Abrahamic religions
    "Adam":               "Q70899",   # first human in Abrahamic religions
    "Joseph":             "Q190549",  # Joseph (patriarch), son of Jacob
    "David":              "Q41370",   # king of Israel
    "Solomon":            "Q102272",  # king of Israel, son of David
    "Muhammad":           "Q9458",    # prophet of Islam
    "John the Baptist":   "Q40662",   # Jewish itinerant preacher
    "Ishmael":            "Q181408",  # son of Abraham and Hagar
    "Isaac":              "Q671872",  # son of Abraham; patriarch (Biblical character)
    "Jacob":              "Q289957",  # son of Isaac, patriarch of the Israelites
    "Job":                "Q131634",  # figure in Abrahamic religions
    "Jonah":              "Q35106",   # figure in Abrahamic religions
    "Lot":                "Q103517",  # nephew of Abraham
    "Hud":                "Q3151478", # prophet mentioned in the Quran
    "Salih":              "Q3237030", # prophet mentioned in the Quran
    "Shuaib":             "Q344195",  # prophet mentioned in the Quran
    # Places (verified via SPARQL)
    "Mecca":              "Q5806",    # Saudi Arabian city, capital of Makkah province
    "Medina":             "Q35484",   # city in Medina Province, Saudi Arabia
    "Jerusalem":          "Q1218",    # city in the Middle East
    "Egypt":              "Q79",      # country in North Africa
    "Levant":             "Q81483",   # geographic region, eastern Mediterranean
    "Battle of Badr":     "Q486124",  # 624 CE battle near Badr, Saudi Arabia
    "Battle of Uhud":     "Q193628",  # 625 CE battle near Medina
    "Sinai Peninsula":    "Q36755",   # peninsula in the Red Sea
    "Babylon":            "Q5684",    # ancient city of Babylonia, Iraq
    "Nineveh":            "Q46649",   # ancient Assyrian city
    # Tribes / groups (verified via SPARQL)
    "Quraysh":            "Q485732",  # Arab tribal confederation of Mecca
    "Israelites":         "Q51669",   # Iron Age Hebrew tribal people in Canaan
    "Ad (people)":        "Q345427",  # ancient people mentioned in the Quran
    "Thamud":             "Q1132376", # ancient tribal confederation in pre-Islamic Arabia
    # Pharaoh of Exodus: Ramesses II is the most commonly identified candidate
    # (Q1523). The Quran refers to Fir'awn as the antagonist of Moses.
    "Pharaoh of the Exodus": "Q1523",
}


def lookup_entity(search_label: str) -> dict:
    """
    Return a dict with keys: qid, english_label, description, coord, birth, death.
    Tries KNOWN_QIDS shortcut first (bypasses SPARQL rate limits for stable IDs),
    then falls back to SPARQL label search.
    """
    result = {
        "qid": None,
        "english_label": None,
        "description": None,
        "coord": None,
        "birth_year": None,
        "death_year": None,
    }

    qid = KNOWN_QIDS.get(search_label)

    if qid:
        # Fetch entity details directly by QID
        detail_sparql = f"""
SELECT ?itemLabel ?itemDescription ?coord ?birth ?death WHERE {{
  BIND(wd:{qid} AS ?item)
  OPTIONAL {{ ?item wdt:P625 ?coord. }}
  OPTIONAL {{ ?item wdt:P569 ?birth. }}
  OPTIONAL {{ ?item wdt:P570 ?death. }}
  SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }}
}}
LIMIT 1
"""
        data = _sparql_query(detail_sparql)
        bindings = data.get("results", {}).get("bindings", [])
        b = bindings[0] if bindings else {}
        result["qid"] = qid
        result["english_label"] = b.get("itemLabel", {}).get("value")
        result["description"] = b.get("itemDescription", {}).get("value")
        if "coord" in b:
            result["coord"] = _parse_coord(b["coord"]["value"])
        if "birth" in b:
            result["birth_year"] = _parse_year(b["birth"]["value"])
        if "death" in b:
            result["death_year"] = _parse_year(b["death"]["value"])
    else:
        # SPARQL label search
        data = _sparql_query(BASE_SPARQL.format(label=search_label.replace('"', '\\"')))
        b = _first_binding(data)
        if b is None:
            # Try alt label
            data2 = _sparql_query(ALT_LABEL_SPARQL.format(label=search_label.replace('"', '\\"')))
            b = _first_binding(data2)
        if b:
            uri = b.get("item", {}).get("value", "")
            result["qid"] = _extract_qid(uri)
            result["english_label"] = b.get("itemLabel", {}).get("value")
            result["description"] = b.get("itemDescription", {}).get("value")
            if "coord" in b:
                result["coord"] = _parse_coord(b["coord"]["value"])
            if "birth" in b:
                result["birth_year"] = _parse_year(b["birth"]["value"])
            if "death" in b:
                result["death_year"] = _parse_year(b["death"]["value"])

    return result


# ---------------------------------------------------------------------------
# Main resolution loop
# ---------------------------------------------------------------------------

def resolve_all_entities() -> dict:
    """Query Wikidata for every entity and return the resolved JSON structure."""
    resolved: dict[str, dict] = {}

    for category, entities in ALL_ENTITIES.items():
        print(f"\n{'='*60}")
        print(f"Category: {category}")
        print(f"{'='*60}")

        for arabic, meta in entities.items():
            search_label = meta["search_label"]
            english = meta["english"]
            print(f"  Querying: {english} ({arabic}) → '{search_label}'", end=" ", flush=True)

            info = lookup_entity(search_label)
            time.sleep(REQUEST_DELAY)

            entry: dict = {
                "arabic": arabic,
                "english": english,
                "wikidata_qid": info["qid"],
                "description": info["description"],
                "category": category,
            }

            if info["qid"]:
                entry["wikidata_url"] = f"https://www.wikidata.org/wiki/{info['qid']}"
                print(f"→ {info['qid']} ✓")
            else:
                entry["wikidata_url"] = None
                print("→ NOT FOUND")

            if info["coord"] is not None:
                entry["coordinates"] = info["coord"]
            else:
                entry["coordinates"] = None

            if info["birth_year"] is not None or info["death_year"] is not None:
                entry["time_period"] = _format_period(info["birth_year"], info["death_year"])
            else:
                entry["time_period"] = None

            resolved[arabic] = entry

    return resolved


# ---------------------------------------------------------------------------
# Cross-reference with asbab_corpus.json
# ---------------------------------------------------------------------------

def crossref_asbab(entities: dict) -> tuple[dict, int]:
    """
    Load asbab_corpus.json and inject wikidata_entities into matching entries.
    Returns (enriched_corpus, match_count).
    """
    with open(ASBAB_PATH, encoding="utf-8") as f:
        asbab = json.load(f)

    # Build lookup: arabic_name → qid (skip entities without QIDs)
    name_to_qid: dict[str, str] = {
        arabic: meta["wikidata_qid"]
        for arabic, meta in entities.items()
        if meta.get("wikidata_qid")
    }
    # Build English name → (arabic_key, qid) mapping for text search
    # Only include pure ASCII English names (not Arabic keys accidentally stored)
    english_name_map: dict[str, tuple[str, str]] = {}
    for arabic, meta in entities.items():
        if meta.get("wikidata_qid"):
            en = meta["english"].lower()
            # Only use keys that are pure ASCII (English names)
            if en.isascii():
                english_name_map[en] = (arabic, meta["wikidata_qid"])

    match_count = 0
    entries = asbab.get("entries", {})

    for verse_key, entry in entries.items():
        # Gather text fields to search
        text_fields = " ".join(filter(None, [
            entry.get("sabab_summary", ""),
            entry.get("historical_context", ""),
            entry.get("theme", ""),
        ]))
        if not text_fields:
            continue

        matched_qids: list[dict] = []
        seen_qids: set[str] = set()

        # 1. Match Arabic names directly in text
        for arabic, qid in name_to_qid.items():
            if arabic in text_fields:
                en_label = entities[arabic]["english"]
                matched_qids.append({
                    "arabic": arabic,
                    "english": en_label,
                    "qid": qid,
                    "wikidata_url": f"https://www.wikidata.org/wiki/{qid}",
                    "category": entities[arabic]["category"],
                })
                seen_qids.add(qid)

        # 2. Match English names (case-insensitive whole-word) in text
        text_lower = text_fields.lower()
        for en_name, (arabic_key, qid) in english_name_map.items():
            if qid in seen_qids:
                continue
            # Require word-boundary match to avoid substring false positives
            # e.g. "Job" should not match "Joseph"
            pattern_found = False
            idx = text_lower.find(en_name)
            while idx != -1:
                before = text_lower[idx - 1] if idx > 0 else " "
                after = text_lower[idx + len(en_name)] if idx + len(en_name) < len(text_lower) else " "
                if not before.isalpha() and not after.isalpha():
                    pattern_found = True
                    break
                idx = text_lower.find(en_name, idx + 1)
            if pattern_found:
                matched_qids.append({
                    "arabic": arabic_key,
                    "english": entities[arabic_key]["english"],
                    "qid": qid,
                    "wikidata_url": f"https://www.wikidata.org/wiki/{qid}",
                    "category": entities[arabic_key]["category"],
                })
                seen_qids.add(qid)

        if matched_qids:
            entry["wikidata_entities"] = matched_qids
            match_count += 1

    return asbab, match_count


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> None:
    INTEGRATIONS_DIR.mkdir(parents=True, exist_ok=True)

    print("Quran Corpus — Wikidata Entity Linking")
    print("=" * 60)
    print(f"SPARQL endpoint : {SPARQL_ENDPOINT}")
    print(f"Output          : {OUTPUT_PATH}")
    print(f"Request delay   : {REQUEST_DELAY}s")

    # 1. Resolve all entities
    entities = resolve_all_entities()

    # 2. Save entities JSON
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(entities, f, ensure_ascii=False, indent=2)
    print(f"\nSaved {len(entities)} entity records to:\n  {OUTPUT_PATH}")

    # 3. Cross-reference asbab corpus
    print("\nCross-referencing with asbab_corpus.json …")
    enriched_asbab, match_count = crossref_asbab(entities)
    with open(ASBAB_ENRICHED_PATH, "w", encoding="utf-8") as f:
        json.dump(enriched_asbab, f, ensure_ascii=False, indent=2)
    print(f"Saved enriched asbab corpus to:\n  {ASBAB_ENRICHED_PATH}")

    # 4. Summary
    resolved = [v for v in entities.values() if v.get("wikidata_qid")]
    unresolved = [v for v in entities.values() if not v.get("wikidata_qid")]

    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    print(f"Total entities queried : {len(entities)}")
    print(f"Resolved with QID      : {len(resolved)}")
    print(f"Unresolved             : {len(unresolved)}")
    print(f"Asbab verses enriched  : {match_count}")

    print("\nResolved entities:")
    for v in sorted(resolved, key=lambda x: x["category"]):
        coord_str = f"  coords={v['coordinates']}" if v.get("coordinates") else ""
        period_str = f"  period={v['time_period']}" if v.get("time_period") else ""
        print(f"  [{v['category']:7}] {v['english']:25} → {v['wikidata_qid']}{coord_str}{period_str}")

    if unresolved:
        print("\nUnresolved entities:")
        for v in unresolved:
            print(f"  [{v['category']:7}] {v['english']}")

    print("\nDone.")


if __name__ == "__main__":
    main()
