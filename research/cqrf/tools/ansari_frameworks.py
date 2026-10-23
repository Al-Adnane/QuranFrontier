"""Ask ansari.chat for the classical frameworks the model must map itself onto.

    python3 -m research.cqrf.tools.ansari_frameworks

Questions are in `data/ansari_frameworks.json`; answers are stored verbatim, with time, in
`data/ansari_frameworks_answers.json`. `core/frameworks.py` parses them into the Arabic-first
catalogue. The lists came from ansari.chat and are attributed to it.
"""
from __future__ import annotations

import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from research.cqrf.tools.ansari_review import ask

HERE = Path(__file__).resolve().parents[1] / "data"
Q = HERE / "ansari_frameworks.json"
A = HERE / "ansari_frameworks_answers.json"


def main() -> int:
    qs = json.loads(Q.read_text("utf-8"))["questions"]
    out = json.loads(A.read_text("utf-8")) if A.is_file() else {"source": "ansari.chat", "answers": {}}
    todo = [q for q in qs if q["id"] not in out["answers"]]

    def one(q):
        for attempt in range(3):
            try:
                return q["id"], {"question": q["q"], "answer": ask(q["q"]),
                                 "askedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
            except Exception as exc:  # network: retried
                err = str(exc)
                time.sleep(5 * (attempt + 1))
        return q["id"], None

    with ThreadPoolExecutor(max_workers=3) as ex:
        for f in as_completed([ex.submit(one, q) for q in todo]):
            qid, rec = f.result()
            if rec:
                out["answers"][qid] = rec
                A.write_text(json.dumps(out, ensure_ascii=False, indent=1), "utf-8")
            print(qid, "ok" if rec else "FAILED", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
