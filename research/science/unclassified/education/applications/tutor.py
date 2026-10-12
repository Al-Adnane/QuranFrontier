"""Personalized Tutor System."""
import torch
import torch.nn as nn
from typing import Dict

class PersonalizedTutor(nn.Module):
    """AI-powered personalized learning tutor."""
    def __init__(self, student_dim: int = 64, content_dim: int = 128):
        super().__init__()
        self.student_encoder = nn.Linear(student_dim, 256)
        self.recommender = nn.Linear(256, 10)
    
    def forward(self, student_state: torch.Tensor, content: torch.Tensor) -> Dict:
        student_emb = self.student_encoder(student_state)
        return {'recommendations': torch.softmax(self.recommender(student_emb), dim=-1)}

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os
            sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            return cc.corpus_stats()
        except Exception:
            return {}
