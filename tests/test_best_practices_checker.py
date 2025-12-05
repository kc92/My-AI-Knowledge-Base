"""
Unit tests for BestPracticesChecker.
"""
import asyncio
import pytest
from pathlib import Path
from build.src.meta_tools.best_practices_checker import (
    BestPracticesChecker,
    CheckStatus,
    CheckResult,
    CheckerReport,
)


class TestBestPracticesChecker:
    """Test BestPracticesChecker."""

    def setup_method(self):
        self.checker = BestPracticesChecker()
        self.test_project_path = Path("sample-external-project")

    def test_load_checklists(self):
        """Test checklist loading."""
        checklists = self.checker._load_checklists()
        assert len(checklists) > 0
        assert "security" in [c["checklist_id"] for c in checklists]
        assert "reliability" in [c["checklist_id"] for c in checklists]

    def test_load_specific_checklists(self):
        """Test loading specific checklists."""
        checklists = self.checker._load_checklists(["security"])
        assert len(checklists) == 1
        assert checklists[0]["checklist_id"] == "security"

    @pytest.mark.asyncio
    async def test_check_sample_project(self):
        """Test checking the sample project."""
        if not self.test_project_path.exists():
            pytest.skip("Sample project not found")

        report = await self.checker.check_project(self.test_project_path)

        # Check report structure
        assert isinstance(report, CheckerReport)
        assert report.total_checks > 0
        assert report.passed >= 0
        assert report.failed >= 0
        assert report.warnings >= 0
        assert report.passed + report.failed + report.warnings == report.total_checks

    @pytest.mark.asyncio
    async def test_check_specific_checklist(self):
        """Test checking with specific checklist."""
        if not self.test_project_path.exists():
            pytest.skip("Sample project not found")

        report = await self.checker.check_project(
            self.test_project_path,
            checklists=["security"]
        )

        # Should only have security checks
        security_checks = [r for r in report.results if r.category == "safety"]
        assert len(security_checks) > 0

    @pytest.mark.asyncio
    async def test_run_check_pass(self):
        """Test a check that should pass."""
        # Create a check that looks for Python
        check_def = {
            "id": "test-python",
            "name": "Python Language",
            "description": "Uses Python",
            "severity": "low",
            "auto_fixable": False,
            "detection": {
                "patterns": [r"\.py$"]
            }
        }

        code_samples = [("test.py", "print('hello')")]
        result = await self.checker._run_check(
            check_def,
            code_samples,
            self.test_project_path,
            "test_category"
        )

        assert result.status == CheckStatus.PASS

    @pytest.mark.asyncio
    async def test_run_check_fail(self):
        """Test a check that should fail."""
        # Create a check that looks for something that doesn't exist
        check_def = {
            "id": "test-missing",
            "name": "Missing Feature",
            "description": "Should not be found",
            "severity": "medium",
            "auto_fixable": True,
            "detection": {
                "patterns": ["NONEXISTENT_PATTERN_XYZ"]
            }
        }

        code_samples = [("test.py", "print('hello')")]
        result = await self.checker._run_check(
            check_def,
            code_samples,
            self.test_project_path,
            "test_category"
        )

        assert result.status == CheckStatus.FAIL

    @pytest.mark.asyncio
    async def test_anti_patterns(self):
        """Test anti-pattern detection."""
        check_def = {
            "id": "test-secrets",
            "name": "No Hardcoded Secrets",
            "description": "Should not have hardcoded API keys",
            "severity": "critical",
            "auto_fixable": False,
            "detection": {
                "patterns": ["os.environ"],
                "anti_patterns": [r"api_key\s*=\s*['\"]sk-"]
            }
        }

        # Code without hardcoded secrets
        code_samples_good = [("test.py", "api_key = os.environ.get('API_KEY')")]
        result_good = await self.checker._run_check(
            check_def,
            code_samples_good,
            self.test_project_path,
            "security"
        )
        assert result_good.status == CheckStatus.PASS

        # Code with hardcoded secrets
        code_samples_bad = [("test.py", "api_key = 'sk-12345'")]
        result_bad = await self.checker._run_check(
            check_def,
            code_samples_bad,
            self.test_project_path,
            "security"
        )
        assert result_bad.status == CheckStatus.FAIL

    def test_generate_fix_commands(self):
        """Test auto-fix command generation."""
        # Create a report with auto-fixable issues
        results = [
            CheckResult(
                check_id="test-1",
                check_name="Test 1",
                description="Auto-fixable test",
                status=CheckStatus.FAIL,
                severity="high",
                category="test",
                auto_fixable=True,
                fix_suggestion="Install package X",
                evidence=[],
                reference=""
            ),
            CheckResult(
                check_id="test-2",
                check_name="Test 2",
                description="Manual fix test",
                status=CheckStatus.FAIL,
                severity="medium",
                category="test",
                auto_fixable=False,
                fix_suggestion="Manually configure Y",
                evidence=[],
                reference=""
            )
        ]

        report = CheckerReport(
            project_path=Path("test"),
            total_checks=2,
            passed=0,
            failed=2,
            warnings=0,
            critical_issues=0,
            high_issues=1,
            medium_issues=1,
            low_issues=0,
            auto_fixable_count=1,
            results=results,
            summary_by_category={}
        )

        fix_commands = self.checker.generate_fix_commands(report)
        assert len(fix_commands) > 0

    def test_severity_counts(self):
        """Test severity counting in report."""
        results = [
            CheckResult(
                check_id="c1",
                check_name="Critical",
                description="Critical issue",
                status=CheckStatus.FAIL,
                severity="critical",
                category="test",
                auto_fixable=False,
                fix_suggestion="",
                evidence=[],
                reference=""
            ),
            CheckResult(
                check_id="h1",
                check_name="High",
                description="High issue",
                status=CheckStatus.FAIL,
                severity="high",
                category="test",
                auto_fixable=False,
                fix_suggestion="",
                evidence=[],
                reference=""
            ),
            CheckResult(
                check_id="m1",
                check_name="Medium",
                description="Medium issue",
                status=CheckStatus.FAIL,
                severity="medium",
                category="test",
                auto_fixable=False,
                fix_suggestion="",
                evidence=[],
                reference=""
            )
        ]

        report = CheckerReport(
            project_path=Path("test"),
            total_checks=3,
            passed=0,
            failed=3,
            warnings=0,
            critical_issues=1,
            high_issues=1,
            medium_issues=1,
            low_issues=0,
            auto_fixable_count=0,
            results=results,
            summary_by_category={}
        )

        assert report.critical_issues == 1
        assert report.high_issues == 1
        assert report.medium_issues == 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
