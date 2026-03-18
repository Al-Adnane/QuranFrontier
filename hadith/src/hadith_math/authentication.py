"""
Hadith Authentication Scoring System

Implements probabilistic models for hadith authentication:
- Bayesian authentication
- Multiple chain reinforcement
- Scholar evaluation aggregation
- Automated grading classification

Author: QuranFrontier Team
Date: March 16, 2026
"""

import numpy as np
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from enum import Enum
import logging
from scipy import stats
import json

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AuthenticationGrade(Enum):
    """Standard hadith authentication grades"""
    SAHIH_LITHATIHI = "Sahih li-dhatihi"  # Authentic by itself
    SAHIH_LIGHAYRIHI = "Sahih li-ghayrihi"  # Authentic due to supporting chains
    HASAN_LITHATIHI = "Hasan li-dhatihi"  # Good by itself
    HASAN_LIGHAYRIHI = "Hasan li-ghayrihi"  # Good due to supporting chains
    DAEIF = "Da'if"  # Weak
    MAWDU = "Mawdu'"  # Fabricated


@dataclass
class ScholarEvaluation:
    """Evaluation from a hadith scholar"""
    scholar_name: str
    scholar_era: int  # Century in Hijri calendar
    evaluation: str
    grade: AuthenticationGrade
    confidence: float  # [0, 1]
    notes: str = ""


@dataclass
class ChainStrength:
    """Strength metrics for an isnad chain"""
    narrator_reliability: float
    connectivity: float
    temporal_validity: float
    corroboration: float
    overall_score: float


class BayesianAuthenticator:
    """
    Bayesian model for hadith authentication
    """
    
    def __init__(self):
        # Prior probabilities based on collection
        self.collection_priors = {
            "Sahih al-Bukhari": 0.99,
            "Sahih Muslim": 0.98,
            "Muwatta Malik": 0.95,
            "Sunan an-Nasa'i": 0.90,
            "Sunan Abi Dawud": 0.88,
            "Jami` at-Tirmidhi": 0.85,
            "Sunan Ibn Majah": 0.80,
            "Musnad Ahmad": 0.70,
            "Sunan ad-Darimi": 0.75
        }
        
        # Likelihood parameters
        self.likelihood_params = {
            "narrator_weight": 0.4,
            "connectivity_weight": 0.3,
            "corroboration_weight": 0.2,
            "textual_weight": 0.1
        }
    
    def compute_prior(self, collection: str) -> float:
        """
        Get prior probability of authenticity based on collection
        
        Args:
            collection: Name of hadith collection
        
        Returns:
            Prior probability P(Authentic)
        """
        return self.collection_priors.get(collection, 0.75)
    
    def compute_likelihood(
        self,
        chain_strength: float,
        corroboration_count: int,
        textual_consistency: float
    ) -> float:
        """
        Compute likelihood P(Evidence | Authentic)
        
        Args:
            chain_strength: Strength of isnad chain
            corroboration_count: Number of supporting chains
            textual_consistency: Textual analysis score
        
        Returns:
            Likelihood value
        """
        # Model corroboration impact
        corroboration_factor = 1 - (0.5 ** corroboration_count)
        
        # Weighted combination
        likelihood = (
            self.likelihood_params["narrator_weight"] * chain_strength +
            self.likelihood_params["corroboration_weight"] * corroboration_factor +
            self.likelihood_params["textual_weight"] * textual_consistency
        )
        
        return min(1.0, max(0.0, likelihood))
    
    def compute_posterior(
        self,
        collection: str,
        chain_strength: float,
        corroboration_count: int,
        textual_consistency: float
    ) -> float:
        """
        Compute posterior probability P(Authentic | Evidence)
        
        Using Bayes' theorem:
        P(A|E) = P(E|A) * P(A) / P(E)
        
        Args:
            collection: Hadith collection name
            chain_strength: Isnad chain strength
            corroboration_count: Number of supporting chains
            textual_consistency: Textual analysis score
        
        Returns:
            Posterior probability of authenticity
        """
        # Prior
        prior = self.compute_prior(collection)
        
        # Likelihood P(E|A)
        likelihood = self.compute_likelihood(
            chain_strength,
            corroboration_count,
            textual_consistency
        )
        
        # Marginal likelihood P(E)
        # P(E) = P(E|A)*P(A) + P(E|¬A)*P(¬A)
        likelihood_neg = 1 - likelihood  # P(E|¬A)
        prior_neg = 1 - prior  # P(¬A)
        
        marginal = likelihood * prior + likelihood_neg * prior_neg
        
        # Posterior
        if marginal > 0:
            posterior = (likelihood * prior) / marginal
        else:
            posterior = prior
        
        return posterior


class NarratorScorer:
    """
    Compute narrator reliability scores from scholarly evaluations
    """
    
    def __init__(self):
        # Scholar weight by era and expertise
        self.scholar_weights = {
            "early": 1.0,    # First 3 centuries (closer to sources)
            "classical": 0.9,  # 4th-8th centuries
            "later": 0.8     # 9th century onwards
        }
        
        # Grade to score mapping
        self.grade_scores = {
            AuthenticationGrade.SAHIH_LITHATIHI: 1.0,
            AuthenticationGrade.SAHIH_LIGHAYRIHI: 0.95,
            AuthenticationGrade.HASAN_LITHATIHI: 0.80,
            AuthenticationGrade.HASAN_LIGHAYRIHI: 0.75,
            AuthenticationGrade.DAEIF: 0.40,
            AuthenticationGrade.MAWDU: 0.10
        }
    
    def compute_scholar_weight(self, scholar_era: int) -> float:
        """
        Compute weight for scholar based on era
        
        Args:
            scholar_era: Century in Hijri calendar
        
        Returns:
            Weight in [0, 1]
        """
        if scholar_era <= 3:
            return self.scholar_weights["early"]
        elif scholar_era <= 8:
            return self.scholar_weights["classical"]
        else:
            return self.scholar_weights["later"]
    
    def aggregate_evaluations(
        self,
        evaluations: List[ScholarEvaluation]
    ) -> Tuple[float, float]:
        """
        Aggregate multiple scholar evaluations
        
        Args:
            evaluations: List of scholar evaluations
        
        Returns:
            (weighted_score, confidence_interval)
        """
        if not evaluations:
            return 0.5, 0.5  # Default with high uncertainty
        
        # Compute weighted scores
        weighted_scores = []
        weights = []
        
        for eval in evaluations:
            base_score = self.grade_scores.get(eval.grade, 0.5)
            scholar_weight = self.compute_scholar_weight(eval.scholar_era)
            confidence_weight = eval.confidence
            
            total_weight = scholar_weight * confidence_weight
            weighted_scores.append(base_score * total_weight)
            weights.append(total_weight)
        
        # Weighted average
        total_weight = sum(weights)
        if total_weight > 0:
            final_score = sum(weighted_scores) / total_weight
        else:
            final_score = 0.5
        
        # Compute confidence (based on agreement and number of evaluations)
        if len(evaluations) > 1:
            score_variance = np.var([s * w for s, w in zip(weighted_scores, weights)])
            confidence = 1 / (1 + score_variance)
            confidence *= (1 - 0.5 / len(evaluations))  # More evaluations = more confidence
        else:
            confidence = 0.5
        
        return final_score, confidence


class CorroborationAnalyzer:
    """
    Analyze multiple chains supporting the same hadith
    """
    
    def __init__(self):
        self.independence_threshold = 0.3  # Chains more different than this are independent
    
    def compute_chain_similarity(
        self,
        chain1_narrators: List[str],
        chain2_narrators: List[str]
    ) -> float:
        """
        Compute similarity between two chains
        
        Args:
            chain1_narrators: List of narrator names in chain 1
            chain2_narrators: List of narrator names in chain 2
        
        Returns:
            Jaccard similarity coefficient
        """
        set1 = set(chain1_narrators)
        set2 = set(chain2_narrators)
        
        intersection = len(set1 & set2)
        union = len(set1 | set2)
        
        if union == 0:
            return 0.0
        
        return intersection / union
    
    def count_independent_chains(
        self,
        chains: List[List[str]]
    ) -> int:
        """
        Count number of independent supporting chains
        
        Args:
            chains: List of chains, each chain is list of narrator names
        
        Returns:
            Number of independent chains
        """
        if not chains:
            return 0
        
        independent_chains = [chains[0]]
        
        for chain in chains[1:]:
            # Check if this chain is independent from existing ones
            is_independent = True
            
            for indep_chain in independent_chains:
                similarity = self.compute_chain_similarity(chain, indep_chain)
                if similarity > self.independence_threshold:
                    is_independent = False
                    break
            
            if is_independent:
                independent_chains.append(chain)
        
        return len(independent_chains)
    
    def compute_corroboration_score(
        self,
        chains: List[Tuple[List[str], float]]
    ) -> float:
        """
        Compute overall corroboration score
        
        Args:
            chains: List of (chain_narrators, chain_strength) tuples
        
        Returns:
            Corroboration score in [0, 1]
        """
        if not chains:
            return 0.0
        
        if len(chains) == 1:
            return chains[0][1]  # Single chain strength
        
        # Extract just narrator lists for independence check
        narrator_chains = [chain[0] for chain in chains]
        independent_count = self.count_independent_chains(narrator_chains)
        
        # Combine chain strengths
        chain_strengths = [chain[1] for chain in chains]
        avg_strength = np.mean(chain_strengths)
        
        # Corroboration formula:
        # C = 1 - (1 - s)^n where s is avg strength, n is independent chains
        corroboration = 1 - (1 - avg_strength) ** independent_count
        
        return min(1.0, corroboration)


class TextualConsistencyChecker:
    """
    Check textual consistency of hadith matn
    """
    
    def __init__(self):
        # Contradiction patterns (to be expanded)
        self.contradiction_indicators = [
            # Add patterns that might indicate textual problems
        ]
        
        # Consistency with Quran principles
        self.quran_principles = [
            # Add core Quranic principles for consistency checking
        ]
    
    def check_internal_consistency(self, matn_text: str) -> float:
        """
        Check for internal contradictions in matn
        
        Args:
            matn_text: Arabic text of hadith
        
        Returns:
            Consistency score
        """
        # Placeholder implementation
        # In full implementation, would check for:
        # - Logical contradictions
        # - Anachronisms
        # - Factual errors
        
        return 1.0  # Default: no issues detected
    
    def check_quran_consistency(self, matn_text: str) -> float:
        """
        Check consistency with Quranic principles
        
        Args:
            matn_text: Arabic text of hadith
        
        Returns:
            Consistency score
        """
        # Placeholder implementation
        # Would check against core Quranic principles
        
        return 1.0  # Default: consistent
    
    def compute_textual_score(self, matn_text: str) -> float:
        """
        Compute overall textual consistency score
        
        Args:
            matn_text: Arabic text of hadith
        
        Returns:
            Textual consistency score
        """
        internal = self.check_internal_consistency(matn_text)
        quran = self.check_quran_consistency(matn_text)
        
        # Weighted average
        score = 0.7 * internal + 0.3 * quran
        
        return score


class HadithGrader:
    """
    Main grading classifier for hadith authentication
    """
    
    def __init__(self):
        self.bayesian = BayesianAuthenticator()
        self.narrator_scorer = NarratorScorer()
        self.corroboration = CorroborationAnalyzer()
        self.textual_checker = TextualConsistencyChecker()
        
        # Grade thresholds
        self.grade_thresholds = {
            AuthenticationGrade.SAHIH_LITHATIHI: 0.95,
            AuthenticationGrade.SAHIH_LIGHAYRIHI: 0.90,
            AuthenticationGrade.HASAN_LITHATIHI: 0.75,
            AuthenticationGrade.HASAN_LIGHAYRIHI: 0.70,
            AuthenticationGrade.DAEIF: 0.40,
        }
    
    def grade_hadith(
        self,
        collection: str,
        chain_strength: float,
        chains: List[Tuple[List[str], float]],
        matn_text: str,
        scholar_evaluations: Optional[List[ScholarEvaluation]] = None
    ) -> Tuple[AuthenticationGrade, float]:
        """
        Compute final grade for hadith
        
        Args:
            collection: Collection name
            chain_strength: Primary chain strength
            chains: List of (narrators, strength) for all chains
            matn_text: Arabic matn text
            scholar_evaluations: Optional scholar evaluations
        
        Returns:
            (grade, confidence)
        """
        # Compute corroboration score
        corroboration_score = self.corroboration.compute_corroboration_score(chains)
        
        # Compute textual consistency
        textual_score = self.textual_checker.compute_textual_score(matn_text)
        
        # Bayesian authentication
        corroboration_count = len(chains)
        posterior = self.bayesian.compute_posterior(
            collection,
            chain_strength,
            corroboration_count,
            textual_score
        )
        
        # Incorporate scholar evaluations if available
        if scholar_evaluations:
            scholar_score, scholar_confidence = self.narrator_scorer.aggregate_evaluations(
                scholar_evaluations
            )
            # Blend with Bayesian result
            final_score = 0.6 * posterior + 0.4 * scholar_score
        else:
            final_score = posterior
        
        # Determine grade
        grade = AuthenticationGrade.DAEIF
        for grade_option, threshold in sorted(
            self.grade_thresholds.items(),
            key=lambda x: x[1],
            reverse=True
        ):
            if final_score >= threshold:
                grade = grade_option
                break
        
        # Compute confidence
        confidence = min(0.95, 0.7 + 0.1 * len(chains))
        
        return grade, confidence
    
    def grade_to_string(self, grade: AuthenticationGrade) -> str:
        """Convert grade enum to string"""
        return grade.value


def create_authentication_report(
    hadith_id: str,
    grade: AuthenticationGrade,
    confidence: float,
    chain_strength: float,
    corroboration_count: int,
    textual_score: float,
    scholar_evaluations: Optional[List[ScholarEvaluation]] = None
) -> Dict[str, Any]:
    """
    Create detailed authentication report
    
    Args:
        hadith_id: Hadith identifier
        grade: Computed grade
        confidence: Confidence in grade
        chain_strength: Isnad chain strength
        corroboration_count: Number of supporting chains
        textual_score: Textual consistency score
        scholar_evaluations: Optional scholar evaluations
    
    Returns:
        Authentication report dictionary
    """
    report = {
        "hadith_id": hadith_id,
        "final_grade": grade.value,
        "confidence": confidence,
        "metrics": {
            "chain_strength": chain_strength,
            "corroboration_count": corroboration_count,
            "textual_consistency": textual_score
        },
        "scholar_evaluations": [
            {
                "scholar": e.scholar_name,
                "era": e.scholar_era,
                "grade": e.grade.value,
                "confidence": e.confidence
            }
            for e in (scholar_evaluations or [])
        ]
    }
    
    return report


def main():
    """Example usage"""
    # Initialize grader
    grader = HadithGrader()
    
    # Example hadith
    collection = "Sahih al-Bukhari"
    chain_strength = 0.98
    
    chains = [
        (["Prophet", "Companion1", "Successor1", "Collector1"], 0.98),
        (["Prophet", "Companion2", "Successor2", "Collector2"], 0.95)
    ]
    
    matn_text = "إنما الأعمال بالنيات"
    
    # Compute grade
    grade, confidence = grader.grade_hadith(
        collection=collection,
        chain_strength=chain_strength,
        chains=chains,
        matn_text=matn_text
    )
    
    print(f"Grade: {grade.value}")
    print(f"Confidence: {confidence:.2%}")
    
    # Create report
    report = create_authentication_report(
        hadith_id="example_1",
        grade=grade,
        confidence=confidence,
        chain_strength=chain_strength,
        corroboration_count=len(chains),
        textual_score=1.0
    )
    
    print("\nAuthentication Report:")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
