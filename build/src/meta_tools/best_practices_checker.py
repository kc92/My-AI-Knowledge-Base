"""
Best Practices Checker for validating projects against best practices.

Validates projects against checklists for:
- Security
- Reliability
- Observability
- Production readiness
"""

from __future__ import annotations

import re
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml
from pydantic import BaseModel, Field


# =============================================================================
# Data Models
# =============================================================================


class CheckStatus(str, Enum):
    """Status of a best practice check."""
    PASS = "pass"
    FAIL = "fail"
    WARNING = "warning"
    SKIPPED = "skipped"


class CheckResult(BaseModel):
    """Result of a single best practice check."""

    check_id: str
    check_name: str
    status: CheckStatus
    severity: str  # critical, high, medium, low
    description: str
    auto_fixable: bool = False
    fix_suggestion: str = ""
    evidence: List[str] = Field(default_factory=list)
    reference: str = ""


class CheckerReport(BaseModel):
    """Complete best practices checker report."""

    total_checks: int = 0
    passed: int = 0
    failed: int = 0
    warnings: int = 0
    skipped: int = 0

    critical_issues: int = 0
    high_issues: int = 0
    medium_issues: int = 0
    low_issues: int = 0

    auto_fixable_count: int = 0

    results: List[CheckResult] = Field(default_factory=list)
    summary_by_category: Dict[str, Dict[str, int]] = Field(default_factory=dict)


# =============================================================================
# Best Practices Checker
# =============================================================================


class BestPracticesChecker:
    """Check projects against best practices checklists."""

    def __init__(self, checklists_dir: Optional[Path] = None):
        """
        Initialize checker.

        Args:
            checklists_dir: Directory containing checklist YAML files
        """
        self.checklists_dir = checklists_dir or Path("data/checklists")
        self.checklists = self._load_checklists()

    def _load_checklists(self) -> Dict[str, Dict]:
        """Load all checklist files."""
        checklists = {}

        if not self.checklists_dir.exists():
            return checklists

        for checklist_file in self.checklists_dir.glob("*.yaml"):
            try:
                with open(checklist_file, encoding='utf-8') as f:
                    checklist_data = yaml.safe_load(f)
                    checklist_id = checklist_data.get('checklist_id')
                    if checklist_id:
                        checklists[checklist_id] = checklist_data
            except Exception as e:
                print(f"Error loading checklist {checklist_file}: {e}")

        return checklists

    async def check_project(
        self,
        project_path: Path,
        checklists_to_run: Optional[List[str]] = None
    ) -> CheckerReport:
        """
        Check project against best practices.

        Args:
            project_path: Path to project directory
            checklists_to_run: Specific checklists to run (None = all)

        Returns:
            CheckerReport with results
        """
        report = CheckerReport()

        # Collect project information
        code_samples = self._collect_code_samples(project_path)
        project_files = list(project_path.rglob("*"))

        # Determine which checklists to run
        if checklists_to_run:
            checklists = {k: v for k, v in self.checklists.items() if k in checklists_to_run}
        else:
            checklists = self.checklists

        # Run all checks
        for checklist_id, checklist_data in checklists.items():
            category = checklist_data.get('category', 'general')
            checks = checklist_data.get('checks', [])

            category_stats = {'pass': 0, 'fail': 0, 'warning': 0, 'skipped': 0}

            for check in checks:
                result = self._run_check(check, code_samples, project_files, project_path)
                report.results.append(result)

                # Update statistics
                report.total_checks += 1

                if result.status == CheckStatus.PASS:
                    report.passed += 1
                    category_stats['pass'] += 1
                elif result.status == CheckStatus.FAIL:
                    report.failed += 1
                    category_stats['fail'] += 1

                    # Count by severity
                    if result.severity == 'critical':
                        report.critical_issues += 1
                    elif result.severity == 'high':
                        report.high_issues += 1
                    elif result.severity == 'medium':
                        report.medium_issues += 1
                    elif result.severity == 'low':
                        report.low_issues += 1

                    if result.auto_fixable:
                        report.auto_fixable_count += 1

                elif result.status == CheckStatus.WARNING:
                    report.warnings += 1
                    category_stats['warning'] += 1
                else:
                    report.skipped += 1
                    category_stats['skipped'] += 1

            report.summary_by_category[category] = category_stats

        return report

    def _run_check(
        self,
        check: Dict[str, Any],
        code_samples: Dict[Path, str],
        project_files: List[Path],
        project_path: Path
    ) -> CheckResult:
        """Run a single check."""
        check_id = check.get('id', '')
        check_name = check.get('name', '')
        description = check.get('description', '')
        severity = check.get('severity', 'medium')
        auto_fixable = check.get('auto_fixable', False)
        fix_suggestion = check.get('fix_suggestion', '')
        reference = check.get('reference', '')
        detection = check.get('detection', {})

        evidence = []
        status = CheckStatus.FAIL

        # Check patterns in code
        patterns = detection.get('patterns', [])
        if patterns:
            all_code = '\n'.join(code_samples.values())

            for pattern in patterns:
                if re.search(pattern, all_code, re.IGNORECASE):
                    evidence.append(f"Found pattern: {pattern}")

            if evidence:
                status = CheckStatus.PASS

        # Check anti-patterns (if found, it's a FAIL)
        anti_patterns = detection.get('anti_patterns', [])
        if anti_patterns:
            all_code = '\n'.join(code_samples.values())

            for pattern in anti_patterns:
                matches = re.findall(pattern, all_code)
                if matches:
                    evidence.append(f"Anti-pattern found: {pattern}")
                    status = CheckStatus.FAIL
                    break

            # If no anti-patterns found, consider it a pass for this check
            if not evidence and anti_patterns:
                status = CheckStatus.PASS
                evidence.append("No anti-patterns detected")

        # Check for specific files
        required_files = detection.get('files', [])
        if required_files:
            for req_file in required_files:
                # Check if file or directory exists
                if (project_path / req_file).exists():
                    evidence.append(f"Found: {req_file}")
                    status = CheckStatus.PASS
                else:
                    status = CheckStatus.FAIL

        # If no detection method specified, skip
        if not patterns and not anti_patterns and not required_files:
            status = CheckStatus.SKIPPED

        return CheckResult(
            check_id=check_id,
            check_name=check_name,
            status=status,
            severity=severity,
            description=description,
            auto_fixable=auto_fixable,
            fix_suggestion=fix_suggestion,
            evidence=evidence,
            reference=reference
        )

    def _collect_code_samples(self, project_path: Path, max_files: int = 50) -> Dict[Path, str]:
        """Collect code samples for checking."""
        code_samples = {}

        python_files = list(project_path.rglob("*.py"))[:max_files]

        for file_path in python_files:
            try:
                content = file_path.read_text(encoding='utf-8')
                code_samples[file_path] = content
            except Exception:
                continue

        return code_samples

    def get_auto_fixable_issues(self, report: CheckerReport) -> List[CheckResult]:
        """Get list of auto-fixable issues."""
        return [r for r in report.results if r.status == CheckStatus.FAIL and r.auto_fixable]

    def get_critical_issues(self, report: CheckerReport) -> List[CheckResult]:
        """Get list of critical issues."""
        return [r for r in report.results if r.status == CheckStatus.FAIL and r.severity == 'critical']

    def generate_fix_commands(self, report: CheckerReport) -> List[str]:
        """Generate commands to fix auto-fixable issues."""
        commands = []

        auto_fixable = self.get_auto_fixable_issues(report)

        for issue in auto_fixable:
            if 'presidio' in issue.fix_suggestion.lower():
                commands.append("pip install presidio-analyzer presidio-anonymizer")
            elif 'retry' in issue.fix_suggestion.lower() or 'tenacity' in issue.fix_suggestion.lower():
                commands.append("pip install tenacity")
            elif 'structlog' in issue.fix_suggestion.lower():
                commands.append("pip install structlog")
            elif 'opentelemetry' in issue.fix_suggestion.lower():
                commands.append("pip install opentelemetry-api opentelemetry-sdk")
            elif 'prometheus' in issue.fix_suggestion.lower():
                commands.append("pip install prometheus-client")
            elif 'sentry' in issue.fix_suggestion.lower():
                commands.append("pip install sentry-sdk")

        return list(set(commands))  # Remove duplicates
