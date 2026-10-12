# Hadith Isnad Authentication Algorithm

## Source
- **Source Material**: Alalbany Library (Series of Authentic and Weak Ahadiths)
- **Collections**: Sahih Sunnah al-Tirmidhi, Sahih Sunnah Abu Dawood, Sahih Sunnah Ibn Majah, Sahih Sunnah al-Nasai
- **Methodology**: Classical Hadith Science (Ilm al-Hadith), particularly isnad (chain of transmission) analysis

## Principle
The Isnad Authentication Algorithm validates hadith (prophetic traditions) through analysis of the chain of narrators, their reliability, and historical consistency. This is the foundational principle of Quranic scholarship where textual authenticity depends on verifying the transmission chain.

## Mathematical Formulation

### 1. Isnad Graph Structure
```
Isnad = {N, E, A}
where:
  N = Set of narrators {n₁, n₂, ..., nₖ}
  E = Set of transmission edges {(nᵢ, nⱼ) | nᵢ transmitted to nⱼ}
  A = Set of narrator attributes (reliability scores, dates, regions)

Graph Path: M (Messenger) ← n₁ ← n₂ ← ... ← nₖ ← Reporter
```

### 2. Narrator Reliability Score
```
R(nᵢ) = w₁·J(nᵢ) + w₂·A(nᵢ) + w₃·C(nᵢ) + w₄·M(nᵢ) + w₅·F(nᵢ)

where:
  J(nᵢ) = Justice/Integrity score (truthfulness) ∈ [0,1]
  A(nᵢ) = Accuracy/Precision score (memory reliability) ∈ [0,1]
  C(nᵢ) = Consistency score (matches other reports) ∈ [0,1]
  M(nᵢ) = Meeting condition (proved contemporary with predecessor) ∈ {0,1}
  F(nᵢ) = Frequency score (number of reliable corroborators) ∈ [0,1]
  w₁, w₂, w₃, w₄, w₅ = weights (Σwᵢ = 1)
```

### 3. Isnad Strength Function
```
Strength(Isnad) = min(R(nᵢ)) | ∀nᵢ ∈ path

where the chain is only as strong as its weakest narrator
```

### 4. Defect Detection Matrix
```
Defects(Isnad) = {
  D_break: Chain discontinuity (dropped narrator)
  D_obscure: Unknown/unverified narrator
  D_liar: Known fabricator or major liar
  D_weak: Weak memory or accuracy
  D_conflict: Contradicts authentic reports
  D_isolated: Lacks corroboration
}

Classification:
  Sahih (Authentic): No major defects, R(chain) ≥ 0.8
  Hasan (Good): Minor weakness, R(chain) ∈ [0.6, 0.8)
  Daif (Weak): Multiple defects, R(chain) < 0.6
```

## Algorithm: Isnad Validation

### Pseudocode
```
function VALIDATE_ISNAD(isnad_path):
  INPUT: isnad_path = [reporter, n₁, n₂, ..., nₖ, Prophet_Muhammad]
  OUTPUT: (is_authentic: boolean, strength: float, defects: list)

  defects = []
  narrator_scores = []

  // Step 1: Validate each narrator
  for each narrator nᵢ in isnad_path:
    integrity_score = CHECK_INTEGRITY(nᵢ)
    if integrity_score < 0.3:
      defects.append("KNOWN_LIAR", nᵢ)
      continue

    accuracy_score = CHECK_ACCURACY(nᵢ)
    consistency = CROSS_CHECK_REPORTS(nᵢ)
    reliability = COMPUTE_RELIABILITY(integrity_score, accuracy_score, consistency)
    narrator_scores.append((nᵢ, reliability))

  // Step 2: Validate transmission chain (meeting conditions)
  for i = 0 to length(isnad_path)-2:
    curr_narrator = isnad_path[i]
    next_narrator = isnad_path[i+1]

    if NOT MET_IN_LIFETIME(curr_narrator, next_narrator):
      defects.append("CHAIN_BREAK", (curr_narrator, next_narrator))

    if HAS_CONFIRMED_TRANSMISSION(curr_narrator, next_narrator) == false:
      defects.append("UNCONFIRMED_LINK", (curr_narrator, next_narrator))

  // Step 3: Calculate chain strength
  min_reliability = MIN(all narrator_scores)
  chain_strength = min_reliability

  // Step 4: Check for conflicts
  contradicting_reports = FIND_CONTRADICTIONS(isnad_path)
  if contradicting_reports > 3:
    defects.append("MAJOR_CONFLICT")

  // Step 5: Classify
  if len(defects) == 0 and chain_strength >= 0.8:
    classification = "SAHIH"
  elif len(defects) <= 1 and chain_strength >= 0.6:
    classification = "HASAN"
  else:
    classification = "DAIF"

  return (classification, chain_strength, defects)
```

## Implementation Approach

### Python Skeleton
```python
from dataclasses import dataclass
from typing import List, Tuple, Dict
from enum import Enum

class HadithGrade(Enum):
    SAHIH = "Authentic"
    HASAN = "Good"
    DAIF = "Weak"

@dataclass
class Narrator:
    name: str
    birth_year: int
    death_year: int
    region: str
    integrity_score: float  # 0-1
    accuracy_score: float   # 0-1
    known_defects: List[str]

@dataclass
class IsnadLink:
    from_narrator: Narrator
    to_narrator: Narrator
    confirmed: bool
    method: str  # direct, via intermediary, etc

class IsnadValidator:
    def __init__(self):
        self.narrator_database = {}  # Load from hadith corpus
        self.transmission_records = {}

    def compute_narrator_reliability(self, narrator: Narrator) -> float:
        """Calculate R(n) using weighted formula"""
        weights = {
            'justice': 0.3,
            'accuracy': 0.3,
            'consistency': 0.2,
            'meeting': 0.1,
            'frequency': 0.1
        }
        # Implementation details...
        pass

    def validate_chain_continuity(self, isnad: List[Narrator]) -> Tuple[bool, List[str]]:
        """Verify no gaps in transmission chain"""
        # Implementation details...
        pass

    def compute_isnad_strength(self, isnad: List[Narrator]) -> float:
        """Chain strength = minimum narrator reliability"""
        reliabilities = [self.compute_narrator_reliability(n) for n in isnad]
        return min(reliabilities)

    def classify_hadith(self, strength: float, defects: List[str]) -> HadithGrade:
        """Classify based on strength and defects"""
        if len(defects) == 0 and strength >= 0.8:
            return HadithGrade.SAHIH
        elif len(defects) <= 1 and strength >= 0.6:
            return HadithGrade.HASAN
        else:
            return HadithGrade.DAIF

    def validate_isnad(self, isnad: List[Narrator]) -> Dict:
        """Complete isnad validation pipeline"""
        defects = []

        # Validate each narrator
        narrator_scores = [(n, self.compute_narrator_reliability(n))
                          for n in isnad]

        # Validate chain continuity
        chain_valid, chain_defects = self.validate_chain_continuity(isnad)
        defects.extend(chain_defects)

        # Compute strength
        strength = self.compute_isnad_strength(isnad)

        # Classify
        grade = self.classify_hadith(strength, defects)

        return {
            'grade': grade,
            'strength_score': strength,
            'narrator_details': narrator_scores,
            'defects': defects,
            'confidence': 1.0 - (len(defects) * 0.1)
        }
```

## Validation Method

### Test Cases
1. **Authentic Hadith Test**: Validate against known sahih (authentic) hadiths from Sahih Bukhari and Sahih Muslim
   - Expected: Grade = SAHIH, Strength ≥ 0.8

2. **Weak Hadith Test**: Validate against known daif (weak) hadiths from Daif collections
   - Expected: Grade = DAIF, Strength < 0.6

3. **Chain Break Detection**: Test with fabricated chain containing gap
   - Expected: Defects include CHAIN_BREAK

4. **Cross-Validation**: Compare results with known hadith grading by scholars (Al-Tirmidhi, Ibn Hajar, etc.)

### Quality Metrics
```
Precision = True_Positives / (True_Positives + False_Positives)
Recall = True_Positives / (True_Positives + False_Negatives)
F1 = 2 * (Precision * Recall) / (Precision + Recall)
```

## Applications

1. **Hadith Authentication**: Automatic classification of hadith collections
2. **Scholarly Consensus Building**: Identifying widely-authenticated ahadiths across sources
3. **Jurisprudential Analysis**: Using only authenticated hadiths as evidence
4. **Textual Criticism**: Identifying interpolations or fabrications
5. **Knowledge Graph Construction**: Building networks of authenticated Islamic knowledge
6. **Comparative Hadith Studies**: Analyzing variations in transmission across traditions
7. **Tafsir Support**: Verifying hadith cited in Quranic commentary

## Related Algorithms
- Narrator Reputation Algorithm (sequel)
- Hadith Matn (text) Analysis Algorithm
- Cross-Collection Hadith Matching Algorithm
- Temporal Consistency Verification Algorithm
