"""
QA Sampler - 3% random sampling of all extractions for validation.

Samples a representative 3% of all verses from the complete corpus,
ensuring reproducibility with random seeds for consistent validation testing.
"""

import json
import os
import random
from typing import List, Dict, Any


class QASampler:
    """Sample 3% of extractions for QA validation"""

    def __init__(self, corpus_file: str):
        """
        Initialize sampler with corpus file.

        Args:
            corpus_file: Path to complete_corpus.json

        Raises:
            FileNotFoundError: If corpus file doesn't exist
        """
        if not os.path.exists(corpus_file):
            raise FileNotFoundError(f"Corpus file not found: {corpus_file}")

        self.corpus_file = corpus_file
        self.corpus_data = None
        self.verses = None

        self._load_corpus()

    def _load_corpus(self):
        """Load corpus from JSON file"""
        with open(self.corpus_file, 'r') as f:
            self.corpus_data = json.load(f)

        self.verses = self.corpus_data.get('verses', [])

    def sample(self, sample_rate: float = 0.03, random_seed: int = None) -> List[Dict[str, Any]]:
        """
        Sample a percentage of verses from the corpus.

        Args:
            sample_rate: Percentage to sample (default 0.03 = 3%)
            random_seed: Random seed for reproducibility (optional)

        Returns:
            List of sampled verse extractions
        """
        if random_seed is not None:
            random.seed(random_seed)

        # Calculate sample size
        sample_size = int(len(self.verses) * sample_rate)

        # Random sample of verse indices
        sample_indices = random.sample(range(len(self.verses)), sample_size)

        # Sort indices to maintain order
        sample_indices.sort()

        # Extract sampled verses
        samples = [self.verses[i] for i in sample_indices]

        return samples
