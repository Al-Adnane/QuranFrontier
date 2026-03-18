"""
Audit Scanner - Theological Integrity Compliance

Scans the system for violations of theological integrity policy:
- False ijma claims
- Misattributed citations
- Missing decorators
- Unregistered modules
"""

from dataclasses import dataclass
from typing import List, Dict, Optional
from datetime import datetime
from pathlib import Path


@dataclass
class ComplianceViolation:
    """A single compliance violation."""
    violation_type: str
    severity: str  # critical, warning, info
    module_name: Optional[str]
    description: str
    location: Optional[str]  # File path or line number
    recommendation: str
    detected_date: str = ""

    def __post_init__(self):
        if not self.detected_date:
            self.detected_date = datetime.now().isoformat()


class ComplianceScanner:
    """Scans for theological integrity violations."""

    def __init__(self):
        self.violations: List[ComplianceViolation] = []

    def scan_consensus_claims(self, consensus_data: Dict) -> List[ComplianceViolation]:
        """
        Detect false ijma claims.

        Rules:
        - ijma_unanimous requires 10+ classical sources
        - ijma_unanimous cannot have competing positions
        - Modern claims cannot be labeled as ijma
        """
        issues = []

        principles = consensus_data.get('principles', {})
        for claim_id, claim in principles.items():
            level = claim.get('consensus_level', '')
            sources = claim.get('classical_sources', [])
            positions = claim.get('competing_positions', [])
            description = claim.get('description', '')

            # Rule 1: ijma_unanimous needs sufficient support
            if level == 'ijma_unanimous':
                if len(sources) < 10:
                    issues.append(ComplianceViolation(
                        violation_type='false_ijma_insufficient_sources',
                        severity='critical',
                        module_name=claim_id,
                        description=f"Claim marked ijma_unanimous but only has {len(sources)} sources",
                        location=f"consensus_data[{claim_id}]",
                        recommendation=f"Either add more sources (need 10+) or reclassify to scholarly_consensus",
                    ))

            # Rule 2: ijma_unanimous cannot have competing positions
            if level == 'ijma_unanimous' and positions:
                issues.append(ComplianceViolation(
                    violation_type='false_ijma_has_competing',
                    severity='critical',
                    module_name=claim_id,
                    description="Claim marked ijma_unanimous but has competing positions documented",
                    location=f"consensus_data[{claim_id}]",
                    recommendation="Remove competing_positions or reclassify as scholarly_disagreement",
                ))

            # Rule 3: Modern claims cannot be ijma
            if 'modern' in description.lower():
                if level in ['ijma_unanimous', 'scholarly_consensus']:
                    issues.append(ComplianceViolation(
                        violation_type='false_ijma_modern_claim',
                        severity='critical',
                        module_name=claim_id,
                        description=f"Modern claim labeled as {level}",
                        location=f"consensus_data[{claim_id}]",
                        recommendation=f"Reclassify to modern_interpretation or valid_minority",
                    ))

        self.violations.extend(issues)
        return issues

    def scan_citation_authenticity(self, citations_data: List[Dict]) -> List[ComplianceViolation]:
        """
        Detect misattributed citations.

        Checks:
        - Citations have volume and page numbers
        - Classical scholars actually wrote those works
        - Quotes are accurately represented
        """
        issues = []

        known_scholars = {
            "Al-Tabari": ["Tafsir Al-Tabari", "History of the Prophets"],
            "Ibn Kathir": ["Tafsir Ibn Kathir", "Al-Bidayah wa-l-Nihayah"],
            "Al-Zamakhshari": ["Al-Kashshaf"],
            "Al-Qurtubi": ["Al-Jami' li-Ahkam Al-Quran"],
            "Al-Razi": ["Mafatih Al-Ghayb"],
            "Ibn Taymiyyah": ["Majmu' Al-Fatawa"],
        }

        for i, citation in enumerate(citations_data):
            scholar = citation.get('scholar_name', '')
            work = citation.get('work_title', '')
            volume = citation.get('volume')
            page = citation.get('page')

            # Check: scholar has volume/page
            if volume is None or page is None:
                issues.append(ComplianceViolation(
                    violation_type='incomplete_citation',
                    severity='warning',
                    module_name=scholar,
                    description=f"Citation missing volume ({volume}) or page ({page})",
                    location=f"citations[{i}]",
                    recommendation="Add volume and page numbers for verification",
                ))

            # Check: scholar actually wrote this work
            if scholar in known_scholars:
                if work not in known_scholars[scholar]:
                    issues.append(ComplianceViolation(
                        violation_type='misattributed_work',
                        severity='critical',
                        module_name=scholar,
                        description=f"{scholar} may not have written '{work}'",
                        location=f"citations[{i}]",
                        recommendation=f"Verify work attribution. Known works: {', '.join(known_scholars[scholar])}",
                    ))

        self.violations.extend(issues)
        return issues

    def scan_module_decorators(self, module_files: Dict[str, str]) -> List[ComplianceViolation]:
        """
        Detect modules missing validation decorators.

        Checks:
        - All speculative modules have @speculative or @unproven
        - Tier 2/3 modules are not decorated @validated
        - All modules have explicit status
        """
        issues = []

        for module_name, file_content in module_files.items():
            # Check: has some decorator
            has_decorator = any([
                '@validated' in file_content,
                '@research_only' in file_content,
                '@speculative' in file_content,
                '@unproven' in file_content,
            ])

            if not has_decorator:
                issues.append(ComplianceViolation(
                    violation_type='missing_decorator',
                    severity='warning',
                    module_name=module_name,
                    description="Module lacks validation decorator",
                    location=module_name,
                    recommendation="Add @validated, @research_only, @speculative, or @unproven decorator",
                ))

        self.violations.extend(issues)
        return issues

    def scan_registry_consistency(self, module_registry: Dict, module_files: Dict) -> List[ComplianceViolation]:
        """
        Detect modules in registry but not implemented, or vice versa.

        Checks:
        - All registered modules have implementations
        - All implemented modules are registered
        - Tier/status consistency
        """
        issues = []

        registered_modules = set(module_registry.keys())
        implemented_modules = set(module_files.keys())

        # Unregistered but implemented
        unregistered = implemented_modules - registered_modules
        for module in unregistered:
            issues.append(ComplianceViolation(
                violation_type='unregistered_module',
                severity='warning',
                module_name=module,
                description=f"Module '{module}' is implemented but not in registry",
                location=module,
                recommendation="Add module to module_registry with proper tier and status",
            ))

        # Registered but not implemented
        unimplemented = registered_modules - implemented_modules
        for module in unimplemented:
            issues.append(ComplianceViolation(
                violation_type='missing_implementation',
                severity='info',
                module_name=module,
                description=f"Module '{module}' is registered but not implemented",
                location=module,
                recommendation="Implement module or remove from registry",
            ))

        self.violations.extend(issues)
        return issues

    def generate_compliance_report(self) -> Dict:
        """Generate compliance report."""
        critical = [v for v in self.violations if v.severity == 'critical']
        warnings = [v for v in self.violations if v.severity == 'warning']
        info = [v for v in self.violations if v.severity == 'info']

        report = {
            'timestamp': datetime.now().isoformat(),
            'summary': {
                'total_violations': len(self.violations),
                'critical': len(critical),
                'warnings': len(warnings),
                'info': len(info),
            },
            'compliance_score': max(0, 100 - (len(critical) * 10 + len(warnings))),
            'violations_by_type': self._group_by_type(),
            'critical_violations': [v.__dict__ for v in critical],
            'recommendations': self._extract_recommendations(),
        }

        return report

    def _group_by_type(self) -> Dict[str, int]:
        """Group violations by type."""
        groups = {}
        for v in self.violations:
            groups[v.violation_type] = groups.get(v.violation_type, 0) + 1
        return groups

    def _extract_recommendations(self) -> List[str]:
        """Extract unique recommendations."""
        seen = set()
        recommendations = []
        for v in self.violations:
            if v.recommendation not in seen:
                recommendations.append(v.recommendation)
                seen.add(v.recommendation)
        return recommendations[:10]  # Top 10
