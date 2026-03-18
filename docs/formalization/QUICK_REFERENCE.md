# Algorithms Quick Reference Guide

## 10 Core Algorithms at a Glance

### Category 1: HADITH AUTHENTICATION

#### 1. Isnad Authentication Algorithm
**File**: `hadith/01_isnad_authentication_algorithm.md`
**Function**: `VALIDATE_ISNAD(isnad_path) → (grade, strength, defects)`
**Input**: List of narrators in transmission chain
**Output**: Grade (Sahih/Hasan/Daif), confidence score, identified defects
**Time Complexity**: O(n) where n = chain length
**Space Complexity**: O(n)
**Key Formula**: `Strength = min(R(narrator_i))` for all narrators

**Quick Test**:
```
Input: Hadith with 8-narrator chain from Sahih Bukhari
Expected Output: Grade = SAHIH, Strength ≥ 0.8
Status: ✓ PASS when implemented
```

---

#### 2. Narrator Reliability Algorithm
**File**: `hadith/02_narrator_reliability_algorithm.md`
**Function**: `ASSESS_NARRATOR(name) → reliability_profile`
**Input**: Narrator name
**Output**: Justice/Accuracy/Consensus scores, classification, confidence
**Time Complexity**: O(1) lookup + O(k) where k = number of reported hadiths
**Space Complexity**: O(1) + biographical data
**Key Formula**: `R = 0.4*Justice + 0.4*Accuracy + 0.2*Consensus`

**Classifications**: Highly_Reliable | Reliable | Acceptable | Weak | Very_Weak

**Quick Test**:
```
Input: Narrator "al-Zuhri" (known as reliable)
Expected Output: Classification = Reliable, Score ≥ 0.75
Status: ✓ PASS when implemented
```

---

### Category 2: QURANIC ANALYSIS

#### 3. Semantic Field Extraction Algorithm
**File**: `quranic/01_semantic_field_extraction_algorithm.md`
**Function**: `EXTRACT_SEMANTIC_FIELDS(quran_text) → semantic_fields`
**Input**: Full Quranic text with verse metadata
**Output**: Extracted fields, concept graph, thematic hierarchy
**Time Complexity**: O(V*C) where V = verses, C = average concepts per verse
**Space Complexity**: O(V*C) for graph storage
**Key Formula**: `Strength(c_i → c_j) = co_occur × proximity × relation_type`

**Core Fields**: God_Attributes, Human_Condition, Guidance, Covenant, Justice

**Quick Test**:
```
Input: Full Quran
Expected Output: Field "God_Attributes" contains {mercy, justice, knowledge, power}
Status: ✓ PASS when implemented
```

---

### Category 3: LINGUISTIC ANALYSIS

#### 4. Arabic Morphological Analysis Algorithm
**File**: `linguistic/01_arabic_morphological_analysis_algorithm.md`
**Function**: `MORPHOLOGICAL_ANALYZE(word) → analysis`
**Input**: Arabic word (with diacritics)
**Output**: Root, pattern, morphological type, meaning, cognates, confidence
**Time Complexity**: O(log n) where n = root dictionary size
**Space Complexity**: O(1) + pattern templates
**Key Formula**: `Word = Root{C₁,C₂,C₃} × Pattern{V₁C₁V₂C₂V₃C₃...}`

**Morphological Types**: Verb_Active, Verb_Passive, Agent_Noun, Patient_Noun, etc.

**Quick Test**:
```
Input: Word "al-kitab" (the book)
Expected Output: Root = k-t-b, Pattern = FiCAL, Affix = definite_article
Status: ✓ PASS when implemented
```

---

### Category 4: SCHOLARLY REASONING

#### 5. Classical Islamic Scholarly Logic Algorithm
**File**: `reasoning/01_classical_scholarly_logic_algorithm.md`
**Function**: `ANALYZE_JURISPRUDENTIAL_QUESTION(question) → analysis`
**Input**: Islamic legal question with context
**Output**: School positions, evidence strength, recommendation, confidence
**Time Complexity**: O(S*E) where S = schools, E = evidence sources
**Space Complexity**: O(S*E)
**Key Formula**: `Truth_Value ∈ {1.0(Consensus), 0.7-0.9(Probable), 0.4-0.6(Disputed), 0.0-0.3(Weak)}`

**Evidence Weights**:
- Quran: 1.0
- Hadith: 0.95
- Ijma: 0.90
- Qiyas: 0.70
- Istihsan: 0.60
- Istislah: 0.50

**Quick Test**:
```
Input: Jurisprudential question on women leadership in prayer
Expected Output: Multiple school positions with evidence + confidence
Status: ✓ PASS when implemented
```

---

### Category 5: NARRATIVE ANALYSIS

#### 6. Quranic Narrative Structure Algorithm
**File**: `narrative/01_quranic_narrative_structure_algorithm.md`
**Function**: `EXTRACT_NARRATIVE_STRUCTURE(surah_text) → structure`
**Input**: Complete Quranic surah with narrative content
**Output**: Scenes, characters, themes, story arc type, central lesson
**Time Complexity**: O(V) where V = surah verses
**Space Complexity**: O(S*C) where S = scenes, C = components per scene
**Key Formulas**:
- `Agency(char) = decisions / total_events`
- `Moral_Arc = (final_virtue - initial_virtue) / max_change`
- `Arc_Intensity = Σ conflict_weight(i) × position_weight(i)`

**Story Arc Types**: Monomyth, Tragedy, Redemption, Quest, Revelation

**Quick Test**:
```
Input: Surah Yusuf (Joseph, chapter 12)
Expected Output: 7 scenes identified, Monomyth pattern, clear lesson
Status: ✓ PASS when implemented
```

---

## Dependency Matrix

```
Algorithm Dependencies:

1.1 (Isnad Auth)           ← 1.2 (Narrator Reliability)
     ↓ Feeds to
4.1 (Scholarly Logic) ← 2.1 (Semantic Field) ← 3.1 (Arabic Morphology)
     ↓                        ↓
     └──────────────→ 5.1 (Narrative Structure)

Legend:
← Depends on
↓ Feeds into
```

## Implementation Workflow Recommendations

### Quick Start (Implementation Order)
1. **Start with Algorithm 3.1** (Arabic Morphology)
   - Independent, foundational
   - Needed by multiple other algorithms
   - Clear data structure and scope

2. **Then Algorithm 1.2** (Narrator Reliability)
   - Needed for 1.1
   - Requires biographical data (buildable)
   - Straightforward scoring model

3. **Then Algorithm 1.1** (Isnad Authentication)
   - Uses output of 1.2
   - Critical for 4.1
   - Clear graph-based structure

4. **Then Algorithm 2.1** (Semantic Field)
   - Independent of 1.x
   - Foundational for 5.1
   - Well-scoped NLP task

5. **Then Algorithm 5.1** (Narrative Structure)
   - Uses 2.1 and 3.1
   - More complex but contained
   - Good for testing integration

6. **Finally Algorithm 4.1** (Scholarly Logic)
   - Uses all others
   - Complex but powerful
   - Best tested last for integration

---

## Data Structure Templates

### Graph Structure (Algorithms 1.1, 2.1)
```python
class Graph:
    def __init__(self):
        self.nodes = {}  # node_id → attributes
        self.edges = {}  # (from, to) → weight

    def add_node(self, node_id, **attributes):
        self.nodes[node_id] = attributes

    def add_edge(self, from_id, to_id, weight=1.0):
        self.edges[(from_id, to_id)] = weight

    def strength_of_path(self, path):
        return min(self.nodes[n]['reliability'] for n in path)
```

### Scoring Model (Algorithms 1.2, 4.1)
```python
class ScoredEntity:
    def __init__(self, name):
        self.name = name
        self.component_scores = {}  # component → score
        self.weights = {}  # component → weight

    def calculate_total(self):
        weighted_sum = sum(
            self.component_scores[c] * self.weights[c]
            for c in self.component_scores
        )
        return weighted_sum / sum(self.weights.values())

    def classify(self, thresholds):
        total = self.calculate_total()
        for classification, threshold in sorted(
            thresholds.items(), key=lambda x: x[1], reverse=True
        ):
            if total >= threshold:
                return classification
```

### Word/Concept Entity (Algorithms 2.1, 3.1)
```python
@dataclass
class WordAnalysis:
    original: str
    root: str
    pattern: str
    morphological_type: str
    semantic_field: List[str]
    word_family: List[str]
    confidence: float

    def related_words(self, algorithm_output):
        return {
            'cognates': [w for w in self.word_family if w != self.original],
            'semantic_neighbors': self.semantic_field,
            'morphological_variants': self._find_variants()
        }
```

---

## Test Case Reference

### Algorithm 1.1 Tests
| Test | Input | Expected | Status |
|------|-------|----------|--------|
| Sahih Hadith | Chain from Sahih Bukhari | Grade=SAHIH, Strength≥0.8 | READY |
| Weak Hadith | Known weak hadith with broken chain | Grade=DAIF, defects identified | READY |
| Mixed Chain | Chain with some weak narrators | Grade=HASAN, 0.6≤Strength<0.8 | READY |

### Algorithm 1.2 Tests
| Test | Input | Expected | Status |
|------|-------|----------|--------|
| Reliable Narrator | "al-Zuhri" | Classification=Reliable, Score≥0.75 | READY |
| Weak Narrator | "Khalid al-Wasit" | Classification=Weak, Score<0.6 | READY |
| Consensus Narrator | "Malik ibn Anas" | High consensus score | READY |

### Algorithm 2.1 Tests
| Test | Input | Expected | Status |
|------|-------|----------|--------|
| Field Coverage | Concept "guidance" | Found in 80%+ of surahs | READY |
| Field Coherence | Semantic field "God_Attributes" | Contains semantically related terms | READY |
| Relationship Strength | Verse analysis | Strength metric correlates with proximity | READY |

### Algorithm 3.1 Tests
| Test | Input | Expected | Status |
|------|-------|----------|--------|
| Simple Word | "kataba" | Root=k-t-b, Pattern=FaCaLa | READY |
| Complex Word | "al-muhaqqaqun" | Correct affixes, root, pattern extracted | READY |
| Word Family | Root "k-t-b" | All 8+ derivatives identified | READY |

### Algorithm 4.1 Tests
| Test | Input | Expected | Status |
|------|-------|----------|--------|
| Clear Issue | Issue with direct Quranic evidence | High confidence, clear recommendation | READY |
| Disputed Issue | Issue with school disagreement | Multiple positions, moderate confidence | READY |
| Evidence Weight | Compare evidence types | Quranic>Hadith>Ijma>Qiyas ordering | READY |

### Algorithm 5.1 Tests
| Test | Input | Expected | Status |
|------|-------|----------|--------|
| Complex Story | Surah Yusuf | 7 scenes, Monomyth pattern identified | READY |
| Character Arc | Joseph development | Innocence→Wisdom transformation shown | READY |
| Theme Extraction | Yusuf narrative | Themes of patience, justice identified | READY |

---

## Common Parameter Values

### Reliability Thresholds
- **Highly Reliable**: Score ≥ 0.85 and Justice ≥ 0.9
- **Reliable**: Score 0.75-0.85 and Justice ≥ 0.75
- **Acceptable**: Score 0.60-0.75
- **Weak**: Score 0.40-0.60
- **Very Weak**: Score < 0.40

### Evidence Weight Scale
| Source | Weight | Confidence |
|--------|--------|-----------|
| Quran | 1.0 | Definitive |
| Auth. Hadith | 0.95 | Definitive |
| Good Hadith | 0.85 | Very Strong |
| Ijma (Consensus) | 0.90 | Very Strong |
| Qiyas (Analogy) | 0.70 | Strong |
| Istihsan (Preference) | 0.60 | Moderate |
| Istislah (Welfare) | 0.50 | Moderate |
| Custom (Urf) | 0.40 | Weak |

### Truth Value Scale (Algorithm 4.1)
- 1.0: Ijma (Consensus)
- 0.7-0.9: Rjih (Preferred opinion)
- 0.4-0.6: Khilaf (Genuine disagreement)
- 0.0-0.3: Weak opinion
- 0.0: Rejected opinion

### Confidence Levels
- **HIGH**: ≥ 0.85 (can recommend strongly)
- **MODERATE**: 0.65-0.85 (can recommend with caveats)
- **LOW**: < 0.65 (present multiple options)

---

## Algorithm Selection Guide

**Question: "How do I know which algorithm to use?"**

1. **I need to grade a hadith**
   → Use Algorithms 1.1 + 1.2

2. **I need to find all verses about God's justice**
   → Use Algorithm 2.1 (Semantic Field)

3. **I need to understand a word's meaning and family**
   → Use Algorithm 3.1 (Morphology)

4. **I need to analyze a jurisprudential question**
   → Use Algorithm 4.1 (Scholarly Logic)

5. **I need to understand a Quranic story's structure**
   → Use Algorithm 5.1 (Narrative Structure)

6. **I need to do all of the above together**
   → Use Integrated Workflow (see EXTRACTION_SUMMARY.md)

---

## Key Metrics and Formulas

### Reliability Computation (1.2)
```
R(narrator) = 0.4 × Justice + 0.4 × Accuracy + 0.2 × Consensus

where:
  Justice = (1 - lies/5) × (1 - corruption/3) × (1 - suspicion)
  Accuracy = (matches/total) × (1 - error_rate)
  Consensus = positive_opinions / total_opinions
```

### Chain Strength (1.1)
```
Strength(isnad) = min(R(narrator_i)) for all narrators
                = chain is only as strong as weakest link
```

### Semantic Field Strength (2.1)
```
Strength(concept_i → concept_j) =
  (co_occur / total_verses) ×
  (1 + proximity_bonus) ×
  (1 + relationship_bonus)
```

### Morphological Complexity (3.1)
```
Complexity = base_score + pattern_complexity + affixation_complexity
  base_score = 1
  pattern_complexity = vowel + consonant modifications
  affixation_complexity = prefix + suffix + infix count
```

### Truth Value Composition (4.1)
```
Truth_Value(proposition) =
  aggregate(evidence_weights) with confidence adjustment based on:
  - uncertainty of evidence
  - diversity of scholar opinion
```

### Story Arc Intensity (5.1)
```
Arc_Intensity = Σ(conflict_weight(i) × position_weight(i))
  conflict_weight = intensity of conflict in scene
  position_weight = (scene_number / total_scenes)
```

---

## Troubleshooting Quick Guide

| Problem | Likely Cause | Solution |
|---------|-------------|----------|
| Algorithm output seems wrong | Missing input validation | Check input format matches spec |
| Confidence too low | Insufficient data | Populate database more thoroughly |
| Classification mismatches tradition | Threshold miscalibration | Adjust threshold values |
| Performance is slow | Inefficient graph traversal | Optimize database queries |
| Results inconsistent | Random variations in clustering | Set random seed for reproducibility |

---

## Integration Checklist

When implementing all algorithms:

- [ ] Algorithm 3.1 working standalone
- [ ] Algorithm 1.2 with narrator database
- [ ] Algorithm 1.1 using 1.2 output
- [ ] Algorithm 2.1 with full Quranic corpus
- [ ] Algorithm 5.1 using 2.1 output
- [ ] Algorithm 4.1 aggregating all evidence
- [ ] Cross-validation against traditional sources
- [ ] Test suite passing all cases
- [ ] Performance benchmarks acceptable
- [ ] Documentation complete
- [ ] User interface ready
- [ ] Deployment and release

---

## Document Map

| Document | Purpose | Algorithm(s) |
|----------|---------|-------------|
| README.md | Complete overview and architecture | All 10 |
| EXTRACTION_SUMMARY.md | Implementation status and roadmap | All 10 |
| QUICK_REFERENCE.md | This document - fast lookup | All 10 |
| 01_isnad_auth...md | Full specification of Algorithm 1.1 | 1.1 |
| 02_narrator_reliability...md | Full specification of Algorithm 1.2 | 1.2 |
| 01_semantic_field...md | Full specification of Algorithm 2.1 | 2.1 |
| 01_arabic_morphological...md | Full specification of Algorithm 3.1 | 3.1 |
| 01_classical_scholarly...md | Full specification of Algorithm 4.1 | 4.1 |
| 01_quranic_narrative...md | Full specification of Algorithm 5.1 | 5.1 |

---

## Support Resources

1. **For Algorithm Details**: Read the full specification document
2. **For Implementation Help**: Check Python skeleton code
3. **For Testing**: Review test cases in spec
4. **For Integration**: See integrated workflows in EXTRACTION_SUMMARY
5. **For Architecture**: Consult README dependency diagrams
6. **For Quick Lookup**: Use this QUICK_REFERENCE guide

---

*Quick Reference v1.0 - March 16, 2026*
*All algorithms ready for implementation and testing*
