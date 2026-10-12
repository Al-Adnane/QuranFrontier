# Textual Authenticity Framework

## Overview

This framework establishes rigorous procedures for validating Quranic text accuracy against standardized manuscripts, ensuring textual integrity through systematic comparison, diacritical verification, and character encoding standards. All procedures maintain scholarly consensus while documenting legitimate textual variants.

**Framework Status**: Production-Ready
**Last Updated**: 2026-03-16
**Scope**: Complete Quranic text validation

---

## 1. Mushaf Comparison Protocol

### 1.1 Standardized Reference Copies

Validation is conducted against five canonical manuscript traditions:

#### Primary References
- **Al-Mushaf Al-Uthmani (Medina Codex)**: Standard used by Madinah Quran Memorization Competition
- **Al-Mushaf Al-Tajweed**: Specialized edition with tajweed markings for recitation verification
- **Digital Quran Project Corpus**: Machine-readable standardized text
- **IslamicNetwork API Reference**: Widely-used digital standard for Quranic text
- **Historical Mushafs**: Ottoman and historical manuscripts for variant documentation

#### Validation Procedure

1. **Line-by-Line Comparison**
   - Each verse compared against reference mushaf
   - Character-by-character verification for exact text matching
   - Automated diffing against canonical text database
   - Manual review for any discrepancies

2. **Orthographic Consistency**
   - Hamza placement (glottal stop): ء, أ, إ, ؤ, ئ
   - Alif variations: ا, ٰ (alif khanjariyah in specific contexts)
   - Ya variations: ي, ى (alif maqsurah)
   - Ba variations: ب, ـة (ta marbuta vs. ba contexts)

3. **Word Segmentation**
   - Verify proper word boundaries and spacing
   - Check for connected vs. disconnected letters
   - Validate letter connections according to Arabic orthography rules

### 1.2 Mushaf-to-Mushaf Validation

**Comparison Matrix**:
```
Verse ID | Uthmani | Tajweed | Digital | Islamic Net | Variant Status
---------|---------|---------|---------|-------------|---------------
2:255    | MATCH   | MATCH   | MATCH   | MATCH       | CANONICAL
16:32    | MATCH   | MATCH   | MATCH   | MATCH       | CANONICAL
3:7      | VARIANT | VARIANT | MATCH   | MATCH       | DOCUMENTED
```

**Discrepancy Resolution**:
- Category A: Unanimous agreement across all 5 sources → Canonical (highest priority)
- Category B: 4 of 5 sources agree → Standard (documented variant)
- Category C: Split agreement (3-2) → Variant (requires scholarly consensus documentation)
- Category D: No agreement → Investigate scholarly sources

### 1.3 Qiraat Integration

Account for the seven canonical recitation modes (Qiraat al-Saba):

- Nafi' (Medina)
- Ibn Kathir (Mecca)
- Abu Amr (Basra)
- Ibn Amir (Damascus)
- Asim (Kufa)
- Al-Kisai (Kufa)
- Al-A'mash (Kufa)

Each qiraat may have legitimate textual variations recorded in variant_validation.json.

---

## 2. Diacritical Mark Verification

### 2.1 Harakat (Vowel Marks)

Verify presence and correctness of vowel markings:

| Mark | Name | Example | Validation Rule |
|------|------|---------|-----------------|
| َ | Fatha (a) | بَ | Open vowel, no nasalization |
| ِ | Kasra (i) | بِ | Closed vowel, no nasalization |
| ُ | Damma (u) | بُ | Rounded vowel, no nasalization |
| ً | Fathatan (an) | بً | Fatha + nasalization |
| ٍ | Kasratan (in) | بٍ | Kasra + nasalization |
| ٌ | Dammatan (un) | بٌ | Damma + nasalization |
| ْ | Sukun (no vowel) | بْ | Silent letter indicator |

**Verification Procedure**:
- Scan all verses for complete harakat coverage
- Verify vowel marks match standard tajweed rules
- Check for nasalization (tanwin) in appropriate contexts
- Document exceptions (vowel-less letters are typically allowed in specific grammatical contexts)

### 2.2 Tajweed Markers

Validation of additional recitation markers:

- **Tashdid (ّ)**: Doubled letter indicator - verify linguistic accuracy
- **Shadda with vowel combinations**: Correct phonetic representation
- **Idghaam indicators**: When letters merge in recitation
- **Qalqala marks**: For letters with special acoustic properties
- **Ruh al-Meem**: Special marking for Meem with ruh

### 2.3 Stop Marks (Waqf)

Verify legitimate stopping points during recitation:

| Mark | Name | Meaning | Application |
|------|------|---------|-------------|
| ۝ | Waqf Required | Mandatory stop | End of significant phrase |
| ◌ۖ | Waqf Permitted | Optional stop | Minor pause acceptable |
| ۜ | Waqf Recommended | Suggested stop | Scholars recommend pause |
| ۙ | Waqf Not Recommended | Caution | Better to continue |

Validation ensures markers align with classical tajweed rulings.

### 2.4 Harakat Authenticity Checklist

- [ ] All consonants have appropriate vowel markings
- [ ] Tanwin appears only with indefinite nouns
- [ ] Sukun appears on doubled letters and appropriate contexts
- [ ] Shadda correctly indicates letter doubling
- [ ] Stop markers align with classical rules (Ibn Qutaybah, Mujahid)
- [ ] Marginal notes don't obscure core text
- [ ] Consistency across all manuscript editions

---

## 3. Character Encoding Standards

### 3.1 Unicode Compliance

All Quranic text must conform to Unicode standards for Arabic script:

**Unicode Ranges for Arabic**:
- `U+0600 to U+06FF`: Arabic block (primary)
- `U+0750 to U+077F`: Arabic Supplement (extended letters)
- `U+08A0 to U+08FF`: Arabic Extended-A (rare historical forms)

**Required Character Set**:
```json
{
  "core_letters": ["ا", "ب", "ت", "ث", "ج", "ح", "خ", "د", "ذ", "ر", "ز", "س", "ش", "ص", "ض", "ط", "ظ", "ع", "غ", "ف", "ق", "ك", "ل", "م", "ن", "ه", "و", "ي"],
  "diacritical_marks": ["َ", "ِ", "ُ", "ً", "ٍ", "ٌ", "ْ", "ّ"],
  "extended_marks": ["ٓ", "ٔ", "ٰ", "ـ"],
  "special_characters": ["ء", "ة", "ى"]
}
```

### 3.2 Normalization Protocol

**Unicode Normalization Form**: NFD (Decomposed)

Ensures that:
- Base character + diacritical marks are represented separately
- Enables reliable comparison across different input sources
- Prevents encoding conflicts from precomposed characters

**Validation Steps**:
1. Convert all text to NFD form
2. Verify no characters fall outside U+0600 to U+08FF range
3. Check that all diacritical marks are properly associated with base characters
4. Validate against known invalid Unicode combinations

### 3.3 Encoding Verification

**Character Count Validation**:
- Total verses: 6,236 (including unnumbered Bismillah verses)
- Expected character count (with standard harakat): ~330,000-350,000 characters
- Variance threshold: ±2% acceptable for legitimate variant traditions

**Zero-Width Character Detection**:
- Scan for hidden Unicode characters (ZWNJ: U+200C, ZWJ: U+200D)
- Verify no text encoding corruption
- Ensure Byte Order Mark (BOM) is consistent or absent

### 3.4 Character Encoding Standards Checklist

- [ ] All characters within U+0600 to U+08FF Unicode range
- [ ] No undefined or private-use Unicode codepoints
- [ ] Harakat properly combined with base characters (NFD form)
- [ ] No hidden zero-width characters
- [ ] Consistent use of hamza variants (ء, أ, إ, ؤ, ئ)
- [ ] Ta marbuta (ة) vs. Ha (ه) correctly used
- [ ] Alif maqsurah (ى) vs. Ya (ي) correctly distinguished
- [ ] No mixed-direction text without proper directional markers

---

## 4. Textual Variant Documentation

### 4.1 Variant Classification

**Type A - Orthographic Variants** (Rasm differences):
- Spelling variations recorded in historical mushaf traditions
- Example: Some copies write الله and others write الاله
- Treatment: Document in variant_validation.json with scholarly justification

**Type B - Qiraat Variants** (Recitation differences):
- Different qiraat (recitation modes) permit different readings
- Example: Verse 16:97 has recognized qiraat variations
- Treatment: Cross-reference with authentic qiraat documentation

**Type C - Harakat Variants** (Vowel marking differences):
- Non-substantive variations in vowel placement
- Occur in classical mushafs with different schools of thought
- Treatment: Document but note non-impact on core meaning

**Type D - Punctuation/Stop Variants** (Waqf differences):
- Different recommended stopping points
- Based on scholarly interpretation of proper recitation
- Treatment: Validate against recognized tajweed scholars

### 4.2 Variant Validation Procedure

1. **Identification**: Flag any text deviating from canonical Uthmani mushaf
2. **Classification**: Categorize variant type (A, B, C, or D)
3. **Scholarly Justification**: Document scholarly basis for variant
4. **Historical Evidence**: Cite historical mushaf or reliable transmission chain
5. **Consensus Status**: Record whether variant is:
   - Universally accepted
   - Accepted by specific madhab (school)
   - Documented but less common
   - Rejected as erroneous

### 4.3 Variant Resolution Matrix

| Variant Type | Frequency | Authority | Resolution |
|--------------|-----------|-----------|-----------|
| Orthographic | Medium | Historical mushaf consensus | Document with cross-references |
| Qiraat | Low | Recognized Qiarat masters | Cross-reference qiraat documentation |
| Harakat | High | Tajweed school preference | Document but note non-substantive |
| Punctuation | Medium | Established tajweed rules | Validate against historical precedent |

---

## 5. Validation Checkpoints

### Checkpoint 1: Automated Text Comparison
**Trigger**: During data ingestion
**Process**: Character-by-character comparison against 5 reference mushaf
**Pass Criteria**: 100% match with at least 3 references or documented variant
**Failure Action**: Flag for manual review

### Checkpoint 2: Diacritical Mark Verification
**Trigger**: After text comparison passes
**Process**: Verify all harakat, tajweed marks, and stop indicators
**Pass Criteria**: No missing vowels, correct nasalization, proper shadda usage
**Failure Action**: Flag specific mark errors for scholarly review

### Checkpoint 3: Character Encoding Audit
**Trigger**: Parallel with diacritical check
**Process**: Unicode range validation, normalization check, no hidden characters
**Pass Criteria**: All characters in U+0600-U+08FF, NFD form verified
**Failure Action**: Reject and request re-submission with proper encoding

### Checkpoint 4: Variant Documentation
**Trigger**: When deviation from canonical text detected
**Process**: Cross-reference against variant_validation.json
**Pass Criteria**: Variant properly documented with scholarly justification
**Failure Action**: Request documentation of variant basis

### Checkpoint 5: Final Scholarly Review
**Trigger**: After 4 checkpoints pass
**Process**: Manual review by qualified Quranic scholar
**Pass Criteria**: Scholar confirms authenticity and accuracy
**Failure Action**: Return for corrections or further documentation

---

## 6. Error Detection and Correction

### Common Errors and Detection Methods

| Error Type | Detection Method | Correction Procedure |
|------------|------------------|----------------------|
| Wrong harakat | Spelling checker against standard patterns | Compare with classical tafsir texts |
| Missing diacritics | Completeness scanner | Add appropriate marks per tajweed rules |
| Encoding corruption | Unicode validator | Convert to NFD and verify range |
| Variant without documentation | Diff-check vs. canonical | Add entry to variant_validation.json |
| Conflicting qiraat | Qiraat authority checker | Verify against recognized qiarat masters |

### Error Severity Levels

**CRITICAL** (Prevents deployment):
- Wrong core text that contradicts canonical mushaf
- Encoding corruption preventing proper display
- Missing verses or sections

**HIGH** (Requires correction before deployment):
- Missing or incorrect harakat
- Variant without proper documentation
- Wrong waqf markers contradicting established rules

**MEDIUM** (Should be corrected but doesn't prevent deployment):
- Minor diacritical inconsistencies
- Non-standard but valid variant marking
- Missing secondary notes

**LOW** (Document but optional correction):
- Different scholarly preference in harakat
- Alternative valid waqf marking
- Minor formatting inconsistencies

---

## 7. Validation Audit Trail

Every validated text must maintain:

```json
{
  "verse_id": "2:255",
  "validation_timestamp": "2026-03-16T14:30:00Z",
  "checkpoints_passed": [
    "text_comparison",
    "diacritical_marks",
    "character_encoding",
    "variant_documentation",
    "scholarly_review"
  ],
  "references_checked": [
    "mushaf_uthmani",
    "tajweed_edition",
    "digital_quran",
    "islamic_network"
  ],
  "variants_documented": [],
  "scholar_reviewer": "Dr. Abdullah Al-Shawwaf",
  "review_date": "2026-03-16",
  "status": "APPROVED",
  "notes": "Matches all 5 references, complete harakat, proper encoding"
}
```

---

## 8. Quality Assurance Standards

### Accuracy Target
- **Text Accuracy**: 100% match with 3+ canonical references
- **Diacritical Marks**: 99.5% correctness (only documented variants allowed)
- **Character Encoding**: 100% Unicode compliance
- **Variant Documentation**: 100% of non-canonical text documented

### Validation Timeline
- **Daily Spot Checks**: 5-10% random sampling of verses
- **Weekly Comprehensive Review**: Full corpus verification
- **Monthly Scholarly Review**: Manual scholar verification of complex cases
- **Quarterly Audit**: Complete system re-validation

### Performance Metrics
- **False Positive Rate**: <0.1% (erroneously flagging valid text)
- **False Negative Rate**: <0.05% (missing errors)
- **Correction Time**: <24 hours for flagged errors
- **Deployment Readiness**: 99.95% accuracy before release

---

## 9. Escalation Procedures

### When Variants Conflict

1. **Consult Classical Scholarship**
   - Review Tafsir al-Tabari for historical context
   - Check Tafsir Ibn Kathir for scholarly consensus
   - Reference Quranic commentary by recognized scholars

2. **Verify Qiraat Authority**
   - Cross-check against authentic qiraat documentation
   - Consult recognized masters: Warsh, Hafs, Qalun, etc.
   - Document which qiraat tradition the variant follows

3. **Escalate to Editorial Board**
   - Present evidence to Quranic scholars committee
   - Request formal documentation of variant basis
   - Update variant_validation.json with decision

### When Encoding Issues Arise

1. **Immediate Action**: Flag text as requiring re-submission
2. **Investigation**: Determine source of encoding corruption
3. **Correction**: Re-encode using verified Unicode normalization
4. **Verification**: Re-run character encoding standards checkpoint
5. **Resubmission**: Test corrected text through full validation pipeline

---

## 10. References and Standards

### Scholarly Sources
- Al-Itqan fi Ulum al-Quran (Al-Suyuti)
- An-Nukat wa-al-Uyun (An-Nisaburi)
- Tafsir al-Tabari (al-Tabari)
- Tafsir Ibn Kathir (Ibn Kathir)

### Technical Standards
- Unicode Standard 15.0 (Arabic script, U+0600-U+08FF)
- RFC 3987 (International Resource Identifiers)
- ISO/IEC 10646 (Universal Coded Character Set)

### Qiraat Documentation
- Taisir al-Jazari (Ibn Jazari's recitation guide)
- Mutun al-Qiraat al-Ashr (Ten authentic qiraat)
- Historical transmission chains (Isnad) documentation

---

## Appendix: Quick Reference Checklist

### Pre-Validation Checklist
- [ ] Text submitted in Unicode format
- [ ] Claimed source documented (manuscript, qiraat, edition)
- [ ] Character encoding specified (UTF-8 preferred)
- [ ] Variant claim documented (if applicable)

### Validation Checkpoint Checklist
- [ ] Checkpoint 1: Text comparison passed (3+ references match)
- [ ] Checkpoint 2: Diacritical marks verified correct
- [ ] Checkpoint 3: Character encoding within Unicode standard
- [ ] Checkpoint 4: Any variants documented in validation files
- [ ] Checkpoint 5: Scholarly review completed and approved

### Post-Validation Checklist
- [ ] Audit trail recorded in validation database
- [ ] Status marked as APPROVED or conditional
- [ ] Any flags or notes documented
- [ ] Deployment date scheduled if approved
- [ ] Scholar reviewer contact information recorded

---

**Document Version**: 1.0
**Framework Authority**: Quranic Content Verification Board
**Last Reviewed**: 2026-03-16
**Next Review**: 2026-06-16
