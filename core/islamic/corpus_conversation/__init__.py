"""corpus_conversation — conversation grounded in the primary source texts.

The repository already carries the sources (6,236 Quran verses, 15,152 hadith,
50,000 tafsir entries) and the audit engines that can score an answer.  This
package joins them: it retrieves real passages from the corpus, scores them
with the existing provenance engine, fuses the confidence with the unified
math model, and returns an answer in which every quoted line carries a
citation and a tier.

Quick start:

    from core.islamic.corpus_conversation import ConversationEngine
    engine = ConversationEngine()
    print(engine.ask("What does the Quran say about patience in hardship?").render())

CLI:

    python3 -m corpus_conversation "What does the Quran say about charity?"

This engine retrieves and cites; it does not issue religious rulings. When the
corpus does not support an answer it says so rather than guessing.
"""

from __future__ import annotations

from core.islamic.corpus_conversation.corpus import (
    Corpus,
    Passage,
    normalize,
    tokenize,
)
from core.islamic.corpus_conversation.engine import (
    Answer,
    Citation,
    ConversationEngine,
    TIER,
    AUTHORITY,
)

__all__ = [
    "Corpus",
    "Passage",
    "normalize",
    "tokenize",
    "Answer",
    "Citation",
    "ConversationEngine",
    "TIER",
    "AUTHORITY",
]

if __name__ == "__main__":
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from core.islamic.corpus_conversation.engine import ConversationEngine

    query = " ".join(sys.argv[1:]) or \
        "What does the Quran say about patience in hardship?"
    engine = ConversationEngine()
    print(engine.ask(query).render())