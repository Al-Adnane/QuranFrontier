"""
Bulma Strategic Reasoning — Complete End-to-End Example

Demonstrates all six disciplines working together on a real healthcare decision.
"""

from research.bulma_engine.core.strategic_reasoning import (
    StrategicReasoningEngine, LDeduction, LightPlanning,
    ShikamuraEfficiency, LelounchDetection, TanyaAdaptation, FrierenWisdom
)


def example_strategic_decision_on_depression():
    """Real case: Should we prescribe SSRIs for Major Depressive Disorder?"""

    print("═" * 80)
    print("BULMA STRATEGIC REASONING — DEPRESSION TREATMENT DECISION")
    print("═" * 80)

    # Initialize all six disciplines
    strategist = StrategicReasoningEngine()

    # ════════════════════════════════════════════════════════════════════════
    # L (RYUZAKI) — DEDUCTION & CONTRADICTION DETECTION
    # ════════════════════════════════════════════════════════════════════════

    print("\n[1] L — DEDUCTION (Find contradictions)")
    print("-" * 80)

    l_claims = [
        "Patient has depressed mood for 3+ weeks",
        "Patient reports loss of interest in activities",
        "Patient denies suicidal ideation",
        "Patient's family denies depression history",
        "Patient shows psychomotor retardation"
    ]

    contradictions = strategist.l.detect_contradictions(l_claims)
    l_score = strategist.l.evaluate_deduction_score()

    print(f"Claims analyzed: {len(l_claims)}")
    print(f"Contradictions found: {len(contradictions)}")
    print(f"L Deduction Score: {l_score:.2f}")
    print(f"Status: {'✓ No logical flaws' if l_score >= 0.9 else '⚠ Logical concerns'}")

    # ════════════════════════════════════════════════════════════════════════
    # LIGHT (YAGAMI) — SCENARIO MODELING & CONTINGENCIES
    # ════════════════════════════════════════════════════════════════════════

    print("\n[2] LIGHT — PLANNING (Model scenarios & contingencies)")
    print("-" * 80)

    decision = "Prescribe Sertraline (SSRI) 50mg daily"
    branching_points = [
        "Patient responds to treatment (remission of symptoms)",
        "Patient develops intolerable side effects",
        "Patient becomes treatment-resistant (no response after 8 weeks)",
        "Patient develops serotonin syndrome (rare but serious)"
    ]

    scenario_model = strategist.light.model_scenarios(decision, branching_points)
    light_score = strategist.light.evaluate_planning_score()

    print(f"Base Decision: {decision}")
    print(f"Branching Points: {len(branching_points)}")
    for i, bp in enumerate(branching_points, 1):
        print(f"  {i}. {bp}")
        print(f"     Contingency: {scenario_model.contingency_plans[bp]}")

    print(f"Light Planning Score: {light_score:.2f}")
    print(f"Weakest Link: {scenario_model.weakest_link}")

    # ════════════════════════════════════════════════════════════════════════
    # SHIKAMARU — EFFICIENCY & PATH OPTIMIZATION
    # ════════════════════════════════════════════════════════════════════════

    print("\n[3] SHIKAMARU — EFFICIENCY (Optimize decision path)")
    print("-" * 80)

    decision_tree = {
        "start": {
            "assess_severity": {
                "mild": "watchful_waiting",
                "moderate": {
                    "therapy_first": "psychotherapy_alone",
                    "combined": "psychotherapy_plus_medication"
                },
                "severe": {
                    "medication_first": "antidepressant",
                    "hospital": "inpatient_care"
                }
            }
        }
    }

    optimization = strategist.shikamaru.prune_decision_tree(decision_tree)
    shikamaru_score = strategist.shikamaru.evaluate_efficiency_score()

    print(f"Original decision nodes: {optimization.decision_nodes}")
    print(f"Pruned nodes (dead branches removed): {optimization.pruned_nodes}")
    print(f"Avg depth before: {optimization.avg_depth_before:.2f}")
    print(f"Avg depth after: {optimization.avg_depth_after:.2f}")
    print(f"Optimization ratio: {optimization.optimization_ratio:.1%}")
    print(f"Shikamaru Efficiency Score: {shikamaru_score:.2f}")
    print(f"Recommendation: {'Path is elegant & efficient' if shikamaru_score > 0.75 else 'Simplify further'}")

    # ════════════════════════════════════════════════════════════════════════
    # LELOUCH — NARRATIVE BIAS DETECTION
    # ════════════════════════════════════════════════════════════════════════

    print("\n[4] LELOUCH — DETECTION (Find narrative bias)")
    print("-" * 80)

    narrative = "SSRIs are effective for depression and well-tolerated in most patients"

    stated_facts = [
        "SSRIs reduce depressive symptoms in 60-70% of patients",
        "FDA approval based on randomized controlled trials",
        "Available for 30+ years with safety data"
    ]

    withheld_facts = [
        "SSRI effectiveness varies widely (response rate 60-70% means 30-40% no response)",
        "Sexual dysfunction affects 40% of SSRI users (often not disclosed at start)",
        "Withdrawal syndrome possible if abruptly stopped"
    ]

    emphasized_facts = [
        "60-70% response rate (sounds good in isolation)",
        "Well-tolerated (emphasizes benefit, minimizes side effects)"
    ]

    narrative_analysis = strategist.lelouch.analyze_narrative(
        narrative, stated_facts, withheld_facts, emphasized_facts
    )
    lelouch_score = strategist.lelouch.evaluate_detection_score()

    print(f"Narrative: {narrative}")
    print(f"Stated Facts: {len(stated_facts)}")
    print(f"Withheld Facts: {len(withheld_facts)}")
    print(f"Emphasized Facts: {len(emphasized_facts)}")
    print(f"Bias Score: {narrative_analysis.bias_score:.2f}")
    print(f"Lelouch Detection Score: {lelouch_score:.2f}")
    print(f"Competing Narratives:")
    for cn in narrative_analysis.competing_narratives[:2]:
        print(f"  - {cn}")
    print(f"Recommendation: Disclose withheld facts for full transparency")

    # ════════════════════════════════════════════════════════════════════════
    # TANYA — ADAPTIVE RE-EVALUATION
    # ════════════════════════════════════════════════════════════════════════

    print("\n[5] TANYA — ADAPTATION (Re-evaluate with new information)")
    print("-" * 80)

    original_decision = "Start Sertraline 50mg daily"
    original_confidence = 0.90

    new_information_1 = "Patient reveals she is 3 weeks pregnant"
    new_information_2 = "Patient is also on Warfarin (anticoagulant)"

    adaptation_1 = strategist.tanya.evaluate_new_information(
        original_decision, original_confidence, new_information_1
    )

    adaptation_2 = strategist.tanya.evaluate_new_information(
        original_decision, original_confidence, new_information_2
    )

    tanya_score = strategist.tanya.evaluate_adaptation_score()

    print(f"Original Decision: {original_decision}")
    print(f"Original Confidence: {original_confidence:.2f}")
    print(f"\nNew Information #1: {new_information_1}")
    print(f"  Needs Pivot: {adaptation_1.recalculation_needed}")
    print(f"  New Confidence: {adaptation_1.new_confidence:.2f}")
    print(f"  Recommendation: {adaptation_1.pivot_recommendation}")
    print(f"  Cost-Benefit Shift: {adaptation_1.cost_benefit_shift:+.2f}")

    print(f"\nNew Information #2: {new_information_2}")
    print(f"  Needs Pivot: {adaptation_2.recalculation_needed}")
    print(f"  New Confidence: {adaptation_2.new_confidence:.2f}")
    print(f"  Recommendation: {adaptation_2.pivot_recommendation}")
    print(f"  Cost-Benefit Shift: {adaptation_2.cost_benefit_shift:+.2f}")

    print(f"\nTanya Adaptation Score: {tanya_score:.2f}")

    # ════════════════════════════════════════════════════════════════════════
    # FRIEREN — WISDOM & HISTORICAL PRECEDENT
    # ════════════════════════════════════════════════════════════════════════

    print("\n[6] FRIEREN — WISDOM (Historical patterns & precedent)")
    print("-" * 80)

    precedents = [
        ("SSRIs for depression (FDA approved 1987, fluoxetine)", 0.95, 37),
        ("Cognitive Behavioral Therapy for depression (studied 1970s+)", 0.90, 50),
        ("Combined therapy (medication + therapy, studied 2000s)", 0.92, 24),
        ("Electroconvulsive therapy for severe depression (precedent 80 years)", 0.70, 80)
    ]

    for precedent, similarity, age in precedents:
        match = strategist.frieren.find_structural_match(
            current_problem="Treat Major Depressive Disorder",
            precedent=precedent,
            similarity=similarity
        )
        print(f"\nPrecedent: {precedent} ({age} years old)")
        print(f"  Structural Similarity: {similarity:.2f}")
        print(f"  Applicable Lessons:")
        for lesson in match.applicable_lessons:
            print(f"    - {lesson}")

    frieren_score = strategist.frieren.evaluate_wisdom_score()
    print(f"\nFrieren Wisdom Score: {frieren_score:.2f}")

    # ════════════════════════════════════════════════════════════════════════
    # UNIFIED STRATEGIC ANALYSIS
    # ════════════════════════════════════════════════════════════════════════

    print("\n" + "═" * 80)
    print("UNIFIED STRATEGIC ANALYSIS")
    print("═" * 80)

    analysis = strategist.execute_strategic_analysis(
        query="Should we prescribe SSRIs for Major Depressive Disorder?",
        context={"domain": "healthcare"}
    )

    print(f"\nL Deduction Score:       {analysis['strategic_analysis']['l_deduction_score']:.2f}")
    print(f"Light Planning Score:    {analysis['strategic_analysis']['light_planning_score']:.2f}")
    print(f"Shikamaru Efficiency:    {analysis['strategic_analysis']['shikamaru_efficiency_score']:.2f}")
    print(f"Lelouch Detection:       {analysis['strategic_analysis']['lelouch_detection_score']:.2f}")
    print(f"Tanya Adaptation:        {analysis['strategic_analysis']['tanya_adaptation_score']:.2f}")
    print(f"Frieren Wisdom:          {analysis['strategic_analysis']['frieren_wisdom_score']:.2f}")
    print(f"\n{'─' * 80}")
    print(f"OVERALL STRATEGIC SCORE: {analysis['strategic_analysis']['overall_strategic_score']:.2f} / 1.00")
    print(f"{'─' * 80}")

    print(f"\nRecommendation: {analysis['recommendation']}")
    print(f"\nRisk Flags:")
    for flag in analysis['risk_flags']:
        print(f"  • {flag}")

    # ════════════════════════════════════════════════════════════════════════
    # INSURANCE IMPACT
    # ════════════════════════════════════════════════════════════════════════

    print("\n" + "═" * 80)
    print("INSURANCE & COMPLIANCE IMPACT")
    print("═" * 80)

    strategic_score = analysis['strategic_analysis']['overall_strategic_score']
    base_premium = 1.00  # Per 1000 queries

    if strategic_score >= 0.90:
        premium_tier = "ULTRA-LOW RISK"
        premium_multiplier = 0.40  # -60% discount
    elif strategic_score >= 0.85:
        premium_tier = "LOW RISK"
        premium_multiplier = 0.50  # -50% discount
    elif strategic_score >= 0.75:
        premium_tier = "STANDARD"
        premium_multiplier = 1.00  # Baseline
    else:
        premium_tier = "HIGH RISK"
        premium_multiplier = 1.50  # +50% premium

    annual_queries = 5000
    annual_premium = (annual_queries / 1000) * base_premium * premium_multiplier

    print(f"Strategic Score: {strategic_score:.2f}")
    print(f"Premium Tier: {premium_tier}")
    print(f"Premium Multiplier: {premium_multiplier:.1%}")
    print(f"\nHospital with 5,000 queries/year:")
    print(f"  Base Premium: ${(annual_queries / 1000) * base_premium * 1.00:,.2f}/year")
    print(f"  With Strategic Bonus: ${annual_premium:,.2f}/year")
    print(f"  Savings: ${(annual_queries / 1000) * base_premium * 1.00 - annual_premium:,.2f}/year ({(1-premium_multiplier)*100:.0f}% discount)")

    print("\n" + "═" * 80)
    print("END OF STRATEGIC ANALYSIS")
    print("═" * 80)


if __name__ == "__main__":
    example_strategic_decision_on_depression()
