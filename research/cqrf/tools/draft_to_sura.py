"""Turn a machine-written draft (qmath/drafts/sura_NNN.txt) into qmath/data/sura_NNN.json.

    .venv/bin/python -m research.cqrf.tools.draft_to_sura 103 --saadi CACHE.json

Draft lines (`#` starts a comment):

    sura 103
    sort O                                   a new sort (its symbol must be in formula._SORT)
    const t1 O | al-ʿaṣr                     a new constant: name, sort | what it stands for
    pred ls B | is in loss                   a new predicate: name, argument sorts | meaning
    oath 103:1                               the wording swears here (an utterance, not a claim)
    utter command 106:3                      the wording asks or commands here; never a fact
    claim 103:2 [@103:3] | FORMULA | meaning | quotation
    theorem T1 | FORMULA | meaning
    claim 108:1 @tabari/108:1 | FORMULA | meaning | quotation      another commentary
    theorem T2 | FORMULA | meaning | tabari baghawi       the commentaries that each prove it, `-` refuted
    dispute D1 108:1 C1 C2                   two claims that rebut each other; neither is preferred
    dispute D2 104:1 {a = b} {a = c}         the same, naming each claim by its first conjunct

FORMULA: `A u:B, v:D. F`, `E u:B. F`, `F -> G`, `F <-> G`, `F & G`, `F | G`, `~F`, `p(a,b)`,
`a = b`, `a != b`. Every claim is `inferred` from al-Saʿdī; the quotation is from the passage of
the verse named after `@` (default: the claim's own verse) and is checked word for word on load.
The draft is the record of what the machine wrote; the JSON is derived from it.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(_ROOT.parent))

from research.cqrf.qmath import store  # noqa: E402
from research.cqrf.qmath.formula import _SORT  # noqa: E402

DRAFTS = store.HERE / "drafts"
LAYER = "Tafsīr bi-l-Dirāyah / al-Raʾy"
READING = "asim.hafs"
#: the default layer follows the commentary's kind; `#tag` overrides it
LAYERS = {"saadi": LAYER, "tabari": "Tafsīr bi-l-Maʾthūr", "kathir": "Tafsīr bi-l-Maʾthūr",
          "baghawi": "Tafsīr bi-l-Maʾthūr", "asbab": "Asbāb al-Nuzūl"}
OTHERS = {"tabari": {"author": "al-Ṭabarī (d. 310 AH)", "work": "Jāmiʿ al-Bayān"},
          "kathir": {"author": "Ibn Kathīr (d. 774 AH)", "work": "Tafsīr al-Qurʾān al-ʿAẓīm"},
          "baghawi": {"author": "al-Baghawī (d. 510 AH)", "work": "Maʿālim al-Tanzīl"}}
SAADI = {"author": "al-Saʿdī (d. 1376 AH)", "work": "Taysīr al-Karīm al-Raḥmān"}
REVIEW = {
    "writtenBy": "machine (Claude), from al-Saʿdī's commentary",
    "checked": "every quotation word for word against the stored passage; every formula "
               "well-typed; the claims of each source consistent; every theorem proved by Z3 and Lean",
    "notChecked": "whether each formula says what al-Saʿdī meant; no person has reviewed it",
    "readings": "Ḥafs ʿan ʿĀṣim only",
}
_SUB = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")


class DraftError(ValueError):
    pass


# ------------------------------------------------------------------ formulas
_TOK = re.compile(r"\s*(<->|->|!=|[A-Za-z_][A-Za-z0-9_]*|[(),.:&|~=])")


def _tokens(s: str) -> List[str]:
    out, at = [], 0
    s = s.rstrip()
    while at < len(s):
        m = _TOK.match(s, at)
        if not m:
            raise DraftError(f"cannot read formula at: {s[at:]!r}")
        out.append(m.group(1))
        at = m.end()
    return out


class _Parser:
    def __init__(self, s: str):
        self.t, self.i = _tokens(s), 0

    def peek(self) -> str:
        return self.t[self.i] if self.i < len(self.t) else ""

    def take(self, want: str = "") -> str:
        tok = self.peek()
        if want and tok != want:
            raise DraftError(f"expected {want!r}, got {tok!r}")
        self.i += 1
        return tok

    def formula(self) -> Any:
        f = self.iff()
        if self.peek():
            raise DraftError(f"unexpected {self.peek()!r}")
        return f

    def iff(self) -> Any:
        if self.peek() in ("A", "E"):
            q = "all" if self.take() == "A" else "ex"
            vs = []
            while True:
                n = self.take()
                self.take(":")
                vs.append([n, self.take()])
                if self.peek() != ",":
                    break
                self.take(",")
            self.take(".")
            return [q, vs, self.iff()]
        left = self.imp()
        if self.peek() == "<->":
            self.take()
            return ["<->", left, self.iff()]
        return left

    def imp(self) -> Any:
        left = self.disj()
        if self.peek() == "->":
            self.take()
            return ["->", left, self.iff()]
        return left

    def _chain(self, op: str, sub) -> Any:
        parts = [sub()]
        while self.peek() == op:
            self.take()
            parts.append(sub())
        return parts[0] if len(parts) == 1 else [op, *parts]

    def disj(self) -> Any:
        return self._chain("|", self.conj)

    def conj(self) -> Any:
        return self._chain("&", self.unary)

    def unary(self) -> Any:
        if self.peek() == "~":
            self.take()
            return ["~", self.unary()]
        if self.peek() == "(":
            self.take()
            f = self.iff()
            self.take(")")
            return f
        if self.peek() in ("A", "E"):
            return self.iff()
        name = self.take()
        if self.peek() == "(":
            self.take()
            args = [self.take()]
            while self.peek() == ",":
                self.take()
                args.append(self.take())
            self.take(")")
            return [name, *args]
        op = self.take()
        if op not in ("=", "!="):
            raise DraftError(f"expected a predicate or an equation near {name!r}")
        return [op, name, self.take()]


def parse(s: str) -> Any:
    return _Parser(s).formula()


# ------------------------------------------------------------------ drafts
def _glyph(base: str, taken: set) -> str:
    i = 1
    while f"{base}{str(i).translate(_SUB)}" in taken:
        i += 1
    return f"{base}{str(i).translate(_SUB)}"


def build(n: int, saadi_cache: Dict[str, str], local_db: bool = False) -> Tuple[Dict[str, Any], int]:
    """`local_db`: the al-Saʿdī text is the local Tafsir Center database's, and Lean was not run."""
    path = DRAFTS / f"sura_{n:03d}.txt"
    lines = [ln.split("  #")[0].rstrip() for ln in path.read_text(encoding="utf-8").splitlines()]
    lines = [ln for ln in lines if ln.strip() and not ln.lstrip().startswith("#")]
    sig_path, pas_path = store.DATA / "signature.json", store.DATA / "passages.json"
    sig, pas = store.load_json(sig_path), store.load_json(pas_path)
    taken = {v["glyph"] for part in ("consts", "preds") for v in sig[part].values()}
    taken |= {g["glyph"] for g in sig.get("grammar", {}).values()}
    sura: Dict[str, Any] = {"sura": n, "review": REVIEW, "readingGroups": {}, "variants": [],
                            "utterances": [], "claims": [], "theorems": [], "disputes": [],
                            "theoryContexts": [{"reading": READING, "sources": ["saadi"]}]}
    added = 0
    for ln in lines:
        head, _, rest = ln.partition(" ")
        if head == "sura":
            if int(rest) != n:
                raise DraftError(f"draft says sura {rest}")
        elif head == "sort":
            s = rest.strip()
            if s not in _SORT:
                raise DraftError(f"sort {s} has no symbol in formula._SORT")
            if s not in sig["sorts"]:
                sig["sorts"].append(s)
        elif head in ("const", "pred"):
            decl, _, means = rest.partition("|")
            name, kinds = decl.split()
            part = "consts" if head == "const" else "preds"
            entry = ({"sort": kinds} if head == "const" else {"args": kinds.split(",")})
            if name in sig["consts"] or name in sig["preds"]:
                old = sig["consts"].get(name) or sig["preds"].get(name)
                if {k: old[k] for k in entry} != entry or old["means"] != means.strip():
                    raise DraftError(f"{name} already means something else: {old}")
                continue
            g = _glyph("q" if head == "const" else "λ", taken)
            taken.add(g)
            sig[part][name] = {**entry, "glyph": g, "means": means.strip()}
            added += 1
        elif head == "oath":
            v = rest.strip()
            sura["utterances"].append({"id": f"U{len(sura['utterances']) + 1}", "locus": v,
                                       "readings": [READING], "force": "swear", "evidence": "",
                                       "basis": "modelling assumption", "content": None})
        elif head == "utter":
            force, v = rest.split()
            sura["utterances"].append({"id": f"U{len(sura['utterances']) + 1}", "locus": v,
                                       "readings": [READING], "force": force, "evidence": "",
                                       "basis": "modelling assumption", "content": None})
        elif head == "claim":
            # the formula may itself use `|` (or), so read the meaning and quotation from the right
            where, body = rest.split("|", 1)
            formula, meaning, quote = [x.strip() for x in body.rsplit("|", 2)]
            where = where.strip()
            where, _, tag = where.partition(" #")
            locus, _, at = where.partition("@")
            locus, at = locus.strip(), (at.strip() or locus.strip().partition("#")[0])
            src, _, at = at.rpartition("/")
            src = src or "saadi"
            pid = f"{src}/{at}"
            if pid not in pas and src != "saadi":
                text = saadi_cache.get(pid)
                if not text:
                    raise DraftError(f"no text for {pid}")
                pas[pid] = {**OTHERS[src], "url": "Tafsir Center database (local store)",
                            "text": text, "sha256": store.sha(text)}
            if pid not in pas:
                text = saadi_cache.get(at)
                if not text:
                    raise DraftError(f"no al-Saʿdī text for {at}")
                pas[pid] = {**SAADI, "url": "Tafsir Center database (local store)" if local_db
                            else f"https://quran.com/{at}/tafsirs/91",
                            "text": text, "sha256": store.sha(text)}
            sura["claims"].append({
                "id": f"C{len(sura['claims']) + 1}", "locus": locus, "readings": [READING],
                "layer": LAYERS[tag.strip() or src], "formula": parse(formula), "meaning": meaning, "source": src,
                "passage": pid, "quotation": quote, "basis": "inferred", "school": None,
                "transmission": None, "indication": None})
        elif head == "theorem":
            tid, formula, meaning, *who = [x.strip() for x in rest.split("|")]
            who = who[0].split() if who else ["saadi"]
            sura["theorems"].append({"id": tid, "formula": parse(formula), "meaning": meaning,
                                     "contexts": [{"reading": READING, "sources": [w], "expect": "proved"}
                                                  for w in who]})
        elif head == "dispute":
            did, locus, ends = rest.split(" ", 2)
            x, y = [next((c["id"] for c in sura["claims"]
                          if parse(e) in (c["formula"], c["formula"][1])), e)
                    for e in re.findall(r"\{(.*?)\}|(\S+)", ends) for e in [e[0] or e[1]]]
            sura["disputes"].append({"id": did, "locus": locus, "arguments": [x, y], "preferences": [],
                                     "attacks": [{"source": a, "target": b, "kind": "rebut",
                                                  "status": "admitted"} for a, b in ((x, y), (y, x))]})
        else:
            raise DraftError(f"unknown line: {ln}")
    used = sorted({c["source"] for c in sura["claims"]})
    sura["theoryContexts"] = [{"reading": READING, "sources": [u]} for u in used]
    sura["review"] = {**REVIEW, "writtenBy": "machine (Claude), from " + ", ".join(
        {**OTHERS, "saadi": SAADI}[u]["author"].split(" (")[0] for u in used)}
    if local_db:
        sura["review"]["checked"] = sura["review"]["checked"].replace("proved by Z3 and Lean", "proved by Z3; Lean not run")
    sig_path.write_text(json.dumps(sig, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    pas_path.write_text(json.dumps(pas, ensure_ascii=False, indent=1), encoding="utf-8")
    (store.DATA / f"sura_{n:03d}.json").write_text(
        json.dumps(sura, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return sura, added


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("suras", type=int, nargs="+")
    ap.add_argument("--saadi", required=True, help="JSON cache: verse key -> al-Saʿdī text")
    ap.add_argument("--local-db", action="store_true", help="al-Saʿdī text is from the local database; Lean not run")
    a = ap.parse_args()
    cache = json.loads(Path(a.saadi).read_text(encoding="utf-8"))
    for n in a.suras:
        s, added = build(n, cache, a.local_db)
        print(f"sura {n}: {len(s['claims'])} claims, {len(s['theorems'])} theorems, "
              f"{len(s['utterances'])} oaths, {added} new symbols")
    return 0


if __name__ == "__main__":
    sys.exit(main())
