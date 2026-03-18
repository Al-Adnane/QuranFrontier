# Narrator Reliability and Biographical Analysis Algorithm

## Source
- **Source Material**: Alalbany Library, particularly Commentary texts on Sahih collections
- **Methodology**: Rijal al-Hadith (Study of Hadith Narrators), biographical dictionaries (Tarikh al-Rijal)
- **Key Works**: Hady al-Sari (Ibn Hajar's introduction), Taqrib al-Tahdhib

## Principle
Historical reliability of hadith narrators can be quantified and assessed through systematic evaluation of their biographical data, teaching records, and consistency with other scholars' assessments.

## Mathematical Formulation

### 1. Narrator Profile Matrix
```
Narrator_Profile(n) = {
  biographical_data: {date_born, date_died, regions_active},
  transmission_metrics: {hadith_count, corroborators, contradictions},
  reliability_indicators: {justice, accuracy, reliability_class},
  historical_records: {teacher_attestations, student_reports, cross_references}
}
```

### 2. Justice/Integrity Score (Adalah)
```
J(n) = (1 - σ_lie) × (1 - σ_corruption) × (1 - σ_suspicion)

where:
  σ_lie = Frequency of documented false reports
  σ_corruption = Frequency of doctrinal corruption/bias
  σ_suspicion = Suspicion of unreliability from reliable critics

Range: [0, 1]
  1.0 = Completely just (all reliable sources agree)
  0.5-0.9 = Generally just (minor questions)
  0.1-0.5 = Questionable (multiple concerns)
  0.0 = Definitely unreliable (known fabricator)
```

### 3. Accuracy Score (Dhabt)
```
A(n) = (T_match / T_total) × (1 - σ_error_rate)

where:
  T_match = Reports that match corroborating sources
  T_total = Total reports attributed to narrator
  σ_error_rate = Documented memory errors or confusions

Range: [0, 1]
  1.0 = Never contradicts reliable sources
  0.7-0.9 = Rarely makes errors
  0.4-0.7 = Occasional errors (still acceptable)
  <0.4 = Too many errors (unreliable memory)
```

### 4. Consensus Reliability Score
```
Consensus_R(n) = (count_reliable_attestations / total_scholar_opinions)

where scholars include:
  - Tirmidhi, Nasa'i, Ibn Majah (early classifiers)
  - Ibn Hajar (Taqrib, Tahdhib)
  - Al-Dhahabi (Mizan al-I'tidal)
  - Modern hadith critics (Albani, etc.)

Range: [0, 1]
```

### 5. Chronological Consistency Matrix
```
ChronoConsistency(n) = {
  age_at_transmission: lifetime_span - (transmission_date - birth_date),
  contemporaneity_with_sources: ∀predecessor ∈ teachers:
    death(predecessor) > transmission_date,
  geographical_plausibility: ∃region ∈ regions_documented where transmission_occured
}

Valid = true if all conditions satisfied
```

## Algorithm: Narrator Assessment

### Pseudocode
```
function ASSESS_NARRATOR(narrator_name):
  INPUT: narrator_name (string)
  OUTPUT: reliability_profile (dict with scores, class, confidence)

  // Step 1: Retrieve biographical data
  bio_data = LOOKUP_BIOGRAPHICAL_DATABASE(narrator_name)
  if bio_data == null:
    return {status: "UNKNOWN", confidence: 0}

  birth_year = bio_data.birth_year
  death_year = bio_data.death_year
  regions = bio_data.regions_active
  teachers = bio_data.documented_teachers
  students = bio_data.documented_students
  reported_hadith_count = bio_data.hadith_count

  // Step 2: Calculate Justice/Integrity
  documented_lies = COUNT_DOCUMENTED_FALSEHOODS(narrator_name)
  corruption_reports = COUNT_DOCTRINAL_CORRUPTION(narrator_name)
  suspicion_level = AGGREGATE_SCHOLAR_SUSPICION(narrator_name)

  j_score = (1 - min(1, documented_lies/5)) *
            (1 - min(1, corruption_reports/3)) *
            (1 - suspicion_level)

  // Step 3: Calculate Accuracy/Dhabt
  total_reports = EXTRACT_ALL_REPORTS(narrator_name)
  matching_reports = 0
  for each report in total_reports:
    if MATCHES_CORROBORATING_SOURCES(report):
      matching_reports += 1

  documented_errors = COUNT_DOCUMENTED_ERRORS(narrator_name)
  error_rate = documented_errors / len(total_reports)

  a_score = (matching_reports / len(total_reports)) * (1 - error_rate)

  // Step 4: Calculate Scholarly Consensus
  scholar_opinions = POLL_HADITH_SCHOLARS(narrator_name)
  positive_opinions = COUNT_POSITIVE_ASSESSMENTS(scholar_opinions)
  consensus_score = positive_opinions / len(scholar_opinions)

  // Step 5: Verify Chronological Consistency
  chrono_valid = true
  for each teacher in teachers:
    teacher_death = LOOKUP_DEATH_YEAR(teacher)
    if teacher_death < (birth_year + 15):  // Learned too young
      chrono_valid = false

  // Step 6: Classify
  overall_reliability = 0.4 * j_score + 0.4 * a_score + 0.2 * consensus_score

  if overall_reliability >= 0.85 and j_score >= 0.9:
    classification = "HIGHLY_RELIABLE" (Thiqa Mutaqqin)
  elif overall_reliability >= 0.75 and j_score >= 0.75:
    classification = "RELIABLE" (Thiqa)
  elif overall_reliability >= 0.6:
    classification = "ACCEPTABLE" (Accepted in tradition)
  elif overall_reliability >= 0.4:
    classification = "WEAK" (Daif)
  else:
    classification = "VERY_WEAK" (Daif Jiddan)

  confidence = 0.5 + (0.5 * abs(consensus_score - 0.5))

  return {
    name: narrator_name,
    justice_score: j_score,
    accuracy_score: a_score,
    consensus_score: consensus_score,
    overall_reliability: overall_reliability,
    classification: classification,
    chrono_valid: chrono_valid,
    hadith_count: reported_hadith_count,
    confidence: confidence,
    biography: bio_data,
    recommendation: GET_SCHOLARLY_RECOMMENDATION(classification)
  }
```

## Implementation Approach

### Python Skeleton
```python
from dataclasses import dataclass
from typing import Dict, List, Optional
from enum import Enum

class ReliabilityClass(Enum):
    HIGHLY_RELIABLE = "Thiqa Mutaqqin"
    RELIABLE = "Thiqa"
    ACCEPTABLE = "Maqbul"
    WEAK = "Daif"
    VERY_WEAK = "Daif Jiddan"

@dataclass
class NarratorBiography:
    name: str
    name_variants: List[str]
    birth_year: Optional[int]
    death_year: Optional[int]
    birth_month: Optional[int]
    death_month: Optional[int]
    regions: List[str]
    teachers: List[str]
    students: List[str]
    hadith_count: int
    sources_citing: List[str]

@dataclass
class ScholarOpinion:
    scholar_name: str
    assessment: str
    citation: str
    date: int

class NarratorAssessor:
    def __init__(self):
        self.narrator_db = {}  # Load from hadith corpus
        self.scholar_opinions_db = {}
        self.hadith_reports_db = {}

    def calculate_justice_score(self, narrator: NarratorBiography) -> float:
        """Calculate justice/integrity score based on documented reports"""
        documented_lies = self._count_documented_lies(narrator.name)
        corruption_reports = self._count_corruption_reports(narrator.name)
        suspicion = self._aggregate_suspicion_level(narrator.name)

        justice = (1 - min(1, documented_lies / 5)) * \
                  (1 - min(1, corruption_reports / 3)) * \
                  (1 - suspicion)
        return max(0, min(1, justice))

    def calculate_accuracy_score(self, narrator: NarratorBiography) -> float:
        """Calculate accuracy/dhabt based on report consistency"""
        reports = self.hadith_reports_db.get(narrator.name, [])
        if not reports:
            return 0.0

        matching = sum(1 for r in reports if self._matches_sources(r))
        match_ratio = matching / len(reports)

        errors = self._count_documented_errors(narrator.name)
        error_rate = errors / len(reports)

        accuracy = match_ratio * (1 - error_rate)
        return max(0, min(1, accuracy))

    def calculate_consensus_score(self, narrator: NarratorBiography) -> float:
        """Calculate scholarly consensus on reliability"""
        opinions = self.scholar_opinions_db.get(narrator.name, [])
        if not opinions:
            return 0.5  # Unknown

        positive = sum(1 for o in opinions
                      if self._is_positive_assessment(o.assessment))
        return positive / len(opinions)

    def verify_chronological_validity(self, narrator: NarratorBiography) -> bool:
        """Verify narrator could plausibly learn from cited teachers"""
        if not narrator.birth_year or not narrator.teachers:
            return True

        for teacher_name in narrator.teachers:
            teacher = self.narrator_db.get(teacher_name)
            if teacher and teacher.death_year:
                # Narrator must be old enough to learn
                narrator_age_at_learning = teacher.death_year - narrator.birth_year
                if narrator_age_at_learning < 12:  # Unrealistically young
                    return False
        return True

    def assess_narrator(self, narrator_name: str) -> Dict:
        """Complete narrator assessment"""
        narrator = self.narrator_db.get(narrator_name)
        if not narrator:
            return {'status': 'UNKNOWN', 'confidence': 0}

        justice = self.calculate_justice_score(narrator)
        accuracy = self.calculate_accuracy_score(narrator)
        consensus = self.calculate_consensus_score(narrator)
        chrono_valid = self.verify_chronological_validity(narrator)

        # Weighted combination
        overall = 0.4 * justice + 0.4 * accuracy + 0.2 * consensus

        # Classification
        if overall >= 0.85 and justice >= 0.9:
            classification = ReliabilityClass.HIGHLY_RELIABLE
        elif overall >= 0.75 and justice >= 0.75:
            classification = ReliabilityClass.RELIABLE
        elif overall >= 0.6:
            classification = ReliabilityClass.ACCEPTABLE
        elif overall >= 0.4:
            classification = ReliabilityClass.WEAK
        else:
            classification = ReliabilityClass.VERY_WEAK

        # Confidence based on consensus variability
        confidence = 0.5 + (0.5 * abs(consensus - 0.5))

        return {
            'name': narrator_name,
            'justice_score': justice,
            'accuracy_score': accuracy,
            'consensus_score': consensus,
            'overall_reliability': overall,
            'classification': classification.value,
            'chrono_valid': chrono_valid,
            'hadith_count': narrator.hadith_count,
            'confidence': confidence,
            'biography': narrator
        }
```

## Validation Method

### Test Cases
1. **Known Reliable Narrators**: Assess narrator known as "Thiqa" (e.g., al-Zuhri)
   - Expected: Classification = RELIABLE, score ≥ 0.75

2. **Known Weak Narrators**: Assess narrator known as "Daif" (e.g., Khalid al-Wasit)
   - Expected: Classification = WEAK, score < 0.6

3. **Controversial Figures**: Test with narrator with mixed opinions
   - Expected: Lower confidence, score reflects disagreement

4. **Unknown Narrators**: Test with narrator not in database
   - Expected: Status = UNKNOWN, confidence = 0

### Quality Metrics
- Classification Accuracy vs. Traditional Hadith Science assessments
- Consensus Score correlation with published hadith rankings

## Applications

1. **Hadith Manuscript Verification**: Assessing narrator reliability in specific texts
2. **Chain Strength Computation**: Using narrator scores as inputs to isnad validation
3. **Comparative Hadith Analysis**: Analyzing reliability variations across collections
4. **Historical Reconstruction**: Building reliable historical chains of transmission
5. **Scholarly Genealogy**: Mapping knowledge transmission networks
6. **Bias Detection**: Identifying consistent biases in particular narrators
7. **Quality Control**: Filtering unreliable sources from scholarly databases

## Related Algorithms
- Isnad Authentication Algorithm (uses this for chain strength)
- Contradiction Resolution Algorithm (identifies systematic biases)
- Scholar Consensus Algorithm (aggregates expert opinions)
