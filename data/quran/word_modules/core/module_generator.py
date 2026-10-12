#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Module Generator - Generate individual Python modules for each Quranic word.

This module creates:
- Individual Python files for each unique word (~15,000 files)
- Module templates with word data
- Importable word modules
- Master index file
"""

import json
import re
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class WordModuleData:
    """Data structure for word module generation."""
    word: str
    normalized: str
    transliteration: str
    root: Optional[str]
    pattern: Optional[str]
    pos: str
    gender: Optional[str]
    number: Optional[str]
    count: int
    occurrences: List[Dict]
    contexts: Dict[str, Dict]
    embeddings: Optional[Dict] = None
    semantic_field: Optional[Dict] = None
    tafsir_refs: Optional[Dict] = None
    cooccurrences: Optional[Dict] = None


class ModuleGenerator:
    """
    Generate individual Python modules for each Quranic word.
    
    Creates ~15,000 Python files, each containing:
    - Word metadata
    - Occurrence data
    - Morphological analysis
    - Helper functions
    """
    
    MODULE_TEMPLATE = '''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Quranic Word Module: {word}
Generated: {timestamp}

Statistics:
- Occurrences: {count}
- Root: {{root}}
- Pattern: {{pattern}}
- POS: {{pos}}

This module is auto-generated from Quranic corpus analysis.
"""

from typing import Dict, List, Optional, Any

# Word metadata
WORD = "{word}"
NORMALIZED = "{normalized}"
TRANSLITERATION = "{transliteration}"

# Morphological features
ROOT = {root_repr}
PATTERN = {pattern_repr}
POS = "{pos}"
GENDER = {gender_repr}
NUMBER = {number_repr}

# Statistics
OCCURRENCE_COUNT = {count}

# Verse occurrences (verse_key: position)
VERSE_OCCURRENCES = {verse_occurrences}

# Context data for each occurrence
CONTEXTS = {contexts}

# Semantic embeddings (populated by embedding agent)
EMBEDDINGS = {embeddings}

# Semantic field relationships
SEMANTIC_FIELD = {semantic_field}

# Tafsir references
TAFSIR_REFS = {tafsir_refs}

# Co-occurrence with other words (word -> frequency)
COOCCURRENCES = {cooccurrences}

# Complete word data
WORD_DATA = {{
    "word": WORD,
    "normalized": NORMALIZED,
    "transliteration": TRANSLITERATION,
    "root": ROOT,
    "pattern": PATTERN,
    "pos": POS,
    "gender": GENDER,
    "number": NUMBER,
    "occurrence_count": OCCURRENCE_COUNT,
    "verse_occurrences": VERSE_OCCURRENCES,
    "contexts": CONTEXTS,
    "embeddings": EMBEDDINGS,
    "semantic_field": SEMANTIC_FIELD,
    "tafsir_refs": TAFSIR_REFS,
    "cooccurrences": COOCCURRENCES
}}


def get_word_info() -> Dict[str, Any]:
    """Return complete word information."""
    return WORD_DATA


def get_verses() -> List[str]:
    """Return list of verse keys where this word appears."""
    return list(VERSE_OCCURRENCES.keys())


def get_context(verse_key: str) -> Optional[Dict]:
    """Get context for a specific verse occurrence."""
    return CONTEXTS.get(verse_key)


def get_occurrence_count() -> int:
    """Return total number of occurrences."""
    return OCCURRENCE_COUNT


def get_root() -> Optional[str]:
    """Return triliteral root."""
    return ROOT


def get_pattern() -> Optional[str]:
    """Return morphological pattern."""
    return PATTERN


def get_similar_words(threshold: float = 0.8) -> List[str]:
    """
    Get semantically similar words based on co-occurrence.
    
    Args:
        threshold: Minimum co-occurrence score (0.0-1.0)
        
    Returns:
        List of similar words
    """
    if not COOCCURRENCES:
        return []
    return [w for w, score in COOCCURRENCES.items() if score >= threshold]


def search_in_verses(query: str) -> List[str]:
    """
    Search for this word in verses containing query text.
    
    Args:
        query: Search query
        
    Returns:
        List of matching verse keys
    """
    results = []
    for verse_key, context in CONTEXTS.items():
        full_verse = context.get("full_verse", "")
        if query in full_verse:
            results.append(verse_key)
    return results


# Export main data
__all__ = [
    "WORD",
    "WORD_DATA", 
    "get_word_info",
    "get_verses",
    "get_context",
    "get_occurrence_count",
    "get_root",
    "get_pattern",
    "get_similar_words",
    "search_in_verses"
]
'''

    def __init__(self, output_dir: str = str(Path(__file__).resolve().parents[3]) + '/quran/word_modules/modules'):
        """
        Initialize module generator.
        
        Args:
            output_dir: Directory to output generated modules
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.generated_count = 0
        
    def transliterate(self, word: str) -> str:
        """
        Simple Arabic to Latin transliteration.
        
        Args:
            word: Arabic word
            
        Returns:
            Transliterated string
        """
        # Basic transliteration map
        trans_map = {
            'ا': 'a', 'أ': 'a', 'إ': 'i', 'آ': 'aa',
            'ب': 'b', 'ت': 't', 'ث': 'th', 'ج': 'j',
            'ح': 'h', 'خ': 'kh', 'د': 'd', 'ذ': 'dh',
            'ر': 'r', 'ز': 'z', 'س': 's', 'ش': 'sh',
            'ص': 's', 'ض': 'd', 'ط': 't', 'ظ': 'z',
            'ع': 'a', 'غ': 'gh', 'ف': 'f', 'ق': 'q',
            'ك': 'k', 'ل': 'l', 'م': 'm', 'ن': 'n',
            'ه': 'h', 'و': 'w', 'ي': 'y', 'ة': 'h',
            'ى': 'a', 'ؤ': 'u', 'ئ': 'i'
        }
        
        result = []
        for char in word:
            result.append(trans_map.get(char, char))
        
        return ''.join(result)
    
    def sanitize_filename(self, word: str) -> str:
        """
        Create safe filename from Arabic word.
        
        Args:
            word: Arabic word
            
        Returns:
            Safe filename
        """
        # For Arabic words, use Unicode representation
        # or transliteration
        safe = self.transliterate(word)
        safe = re.sub(r'[^\w]', '_', safe)
        return safe[:50]  # Limit length
    
    def format_dict(self, data: Any, indent: int = 4) -> str:
        """Format dictionary for Python code."""
        if data is None:
            return "None"
        if isinstance(data, dict):
            if not data:
                return "{}"
            items = []
            for k, v in data.items():
                key = repr(k)
                val = self.format_dict(v, indent + 4)
                items.append(f"{' ' * indent}{key}: {val}")
            return "{\n" + ",\n".join(items) + f"\n{' ' * (indent - 4)}}}"
        if isinstance(data, list):
            if not data:
                return "[]"
            if len(data) > 10:
                # Truncate long lists
                items = [repr(x) for x in data[:5]]
                return "[" + ", ".join(items) + f", ... ({len(data)-5} more)]"
            return repr(data)
        return repr(data)
    
    def generate_module(self, word_data: WordModuleData) -> str:
        """
        Generate Python module content for a word.
        
        Args:
            word_data: Word data structure
            
        Returns:
            Python module content
        """
        timestamp = datetime.now().isoformat()
        
        # Format verse occurrences
        verse_occurrences = {}
        for occ in word_data.occurrences:
            verse_occurrences[occ['verse_key']] = occ['position']
        
        # Format contexts
        contexts = {}
        for verse_key, ctx in word_data.contexts.items():
            contexts[verse_key] = {
                "before": ctx.get("context_before"),
                "after": ctx.get("context_after"),
                "full_verse": ctx.get("full_verse", "")[:200]  # Truncate
            }
        
        return self.MODULE_TEMPLATE.format(
            word=word_data.word,
            normalized=word_data.normalized,
            transliteration=word_data.transliteration,
            root_repr=repr(word_data.root),
            pattern_repr=repr(word_data.pattern),
            pos=word_data.pos,
            gender_repr=repr(word_data.gender),
            number_repr=repr(word_data.number),
            count=word_data.count,
            verse_occurrences=self.format_dict(verse_occurrences),
            contexts=self.format_dict(contexts),
            embeddings=self.format_dict(word_data.embeddings or {}),
            semantic_field=self.format_dict(word_data.semantic_field or {}),
            tafsir_refs=self.format_dict(word_data.tafsir_refs or {}),
            cooccurrences=self.format_dict(word_data.cooccurrences or {}),
            timestamp=timestamp
        )
    
    def generate_modules_batch(
        self,
        words_data: List[WordModuleData],
        batch_size: int = 100
    ) -> List[str]:
        """
        Generate modules for multiple words.
        
        Args:
            words_data: List of word data structures
            batch_size: Number of modules per batch
            
        Returns:
            List of generated file paths
        """
        generated_files = []
        
        for i, word_data in enumerate(words_data):
            # Generate module content
            content = self.generate_module(word_data)
            
            # Create filename
            filename = f"{self.sanitize_filename(word_data.word)}.py"
            filepath = self.output_dir / filename
            
            # Write file
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            
            generated_files.append(str(filepath))
            self.generated_count += 1
            
            # Log progress
            if (i + 1) % batch_size == 0:
                logger.info(f"Generated {i + 1} modules...")
        
        return generated_files
    
    def generate_index_file(self, words_data: List[WordModuleData]):
        """Generate master index file for all words."""
        index = {
            "metadata": {
                "generated_at": datetime.now().isoformat(),
                "total_words": len(words_data),
                "module_directory": str(self.output_dir)
            },
            "words": {}
        }
        
        for word_data in words_data:
            filename = f"{self.sanitize_filename(word_data.word)}.py"
            index["words"][word_data.normalized] = {
                "word": word_data.word,
                "filename": filename,
                "occurrences": word_data.count,
                "root": word_data.root,
                "pos": word_data.pos
            }
        
        # Write index
        index_path = self.output_dir / "index.json"
        with open(index_path, 'w', encoding='utf-8') as f:
            json.dump(index, f, ensure_ascii=False, indent=2)
        
        logger.info(f"Generated index file: {index_path}")
        
        # Generate Python index module
        py_index = self._generate_python_index(index)
        py_index_path = self.output_dir / "__init__.py"
        with open(py_index_path, 'w', encoding='utf-8') as f:
            f.write(py_index)
        
        logger.info(f"Generated Python index: {py_index_path}")
    
    def _generate_python_index(self, index: Dict) -> str:
        """Generate Python __init__.py for word modules."""
        lines = [
            "# -*- coding: utf-8 -*-",
            '"""',
            'Quranic Word Modules - Auto-generated index',
            f'Total words: {index["metadata"]["total_words"]}',
            '"""',
            '',
            'import json',
            'from pathlib import Path',
            'from typing import Dict, Optional, Any',
            '',
            '# Module directory',
            '_MODULE_DIR = Path(__file__).parent',
            '',
            '# Load word index',
            '_WORD_INDEX = {}',
            '_INDEX_PATH = _MODULE_DIR / "index.json"',
            'if _INDEX_PATH.exists():',
            '    with open(_INDEX_PATH, "r", encoding="utf-8") as f:',
            '        _data = json.load(f)',
            '        _WORD_INDEX = _data.get("words", {})',
            '',
            'def get_word(word: str) -> Optional[Any]:',
            '    """Get word module by Arabic word."""',
            '    normalized = word.strip()',
            '    if normalized in _WORD_INDEX:',
            '        info = _WORD_INDEX[normalized]',
            '        filename = info.get("filename", "")',
            '        if filename:',
            '            module_path = _MODULE_DIR / filename',
            '            if module_path.exists():',
            '                import importlib.util',
            '                spec = importlib.util.spec_from_file_location(',
            '                    filename[:-3], module_path',
            '                )',
            '                module = importlib.util.module_from_spec(spec)',
            '                spec.loader.exec_module(module)',
            '                return module',
            '    return None',
            '',
            'def search_words(root: str = None, pos: str = None) -> list:',
            '    """Search words by criteria."""',
            '    results = []',
            '    for word, info in _WORD_INDEX.items():',
            '        if root and info.get("root") != root:',
            '            continue',
            '        if pos and info.get("pos") != pos:',
            '            continue',
            '        results.append(word)',
            '    return results',
            '',
            'def get_all_words() -> Dict:',
            '    """Return all word index data."""',
            '    return _WORD_INDEX.copy()',
            '',
            'def get_word_count() -> int:',
            '    """Return total number of unique words."""',
            '    return len(_WORD_INDEX)',
            '',
            '__all__ = ["get_word", "search_words", "get_all_words", "get_word_count"]',
            ''
        ]
        return '\n'.join(lines)


def main():
    """Test module generation."""
    generator = ModuleGenerator()
    
    # Create sample word data
    sample_data = WordModuleData(
        word="الله",
        normalized="الله",
        transliteration="Allah",
        root="اله",
        pattern="فعل",
        pos="noun_proper",
        gender="masculine",
        number="singular",
        count=2698,
        occurrences=[
            {"verse_key": "1:1", "position": 1, "surah": 1, "ayah": 1},
            {"verse_key": "1:2", "position": 0, "surah": 1, "ayah": 2}
        ],
        contexts={
            "1:1": {"context_before": None, "context_after": "الرحمن", "full_verse": "بسم الله الرحمن الرحيم"},
            "1:2": {"context_before": "الحمد", "context_after": "رب", "full_verse": "الحمد لله رب العالمين"}
        }
    )
    
    # Generate module
    content = generator.generate_module(sample_data)
    print(content[:2000])
    print("\n... [truncated]")


if __name__ == "__main__":
    main()
