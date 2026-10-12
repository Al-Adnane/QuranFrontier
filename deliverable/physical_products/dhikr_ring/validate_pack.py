#!/usr/bin/env python3
"""
Validates adhkar_content_pack.json against schema.json, and enforces the
release gate: every entry must have scholar_reviewed=true and
consensus_level='universal' before the pack is allowed to build for
production. Run with --production to apply the gate; without it, just
checks schema conformance (useful in dev while content is still draft).
"""
import argparse
import json
import os
import sys

try:
    import jsonschema
except ImportError:
    jsonschema = None

HERE = os.path.dirname(os.path.abspath(__file__))
PACK = os.path.join(HERE, "adhkar_content_pack.json")
SCHEMA = os.path.join(HERE, "schema.json")


def load():
    return json.load(open(PACK, encoding="utf-8")), json.load(open(SCHEMA, encoding="utf-8"))


def check_schema(pack, schema):
    if jsonschema is None:
        print("WARNING: jsonschema package not installed — skipping formal schema validation "
              "(pip install jsonschema to enable it). Falling back to required-field checks.")
        for s in pack["sets"]:
            for field in schema["properties"]["sets"]["items"]["required"]:
                assert field in s, f"{s.get('id', '?')}: missing required field '{field}'"
        return
    jsonschema.validate(instance=pack, schema=schema)


def check_release_gate(pack):
    blockers = []
    for s in pack["sets"]:
        if not s.get("scholar_reviewed", False):
            blockers.append(f"{s['id']}: scholar_reviewed is false")
        if s.get("consensus_level") != "universal":
            blockers.append(f"{s['id']}: consensus_level is '{s.get('consensus_level')}', not 'universal'")
    return blockers


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--production", action="store_true",
                     help="Enforce the scholar-review release gate; fails the build if unmet.")
    args = ap.parse_args()

    pack, schema = load()
    check_schema(pack, schema)
    print(f"Schema OK — {len(pack['sets'])} entries.")

    if args.production:
        blockers = check_release_gate(pack)
        if blockers:
            print("PRODUCTION BUILD BLOCKED — release gate not satisfied:")
            for b in blockers:
                print(f"  - {b}")
            sys.exit(1)
        print("Release gate satisfied — all entries scholar-reviewed and universal-consensus.")
    else:
        pending = sum(1 for s in pack["sets"] if not s.get("scholar_reviewed"))
        print(f"Dev mode: {pending}/{len(pack['sets'])} entries still pending scholar review "
              f"(see REVIEW_NEEDED.md). Run with --production to enforce the gate.")
