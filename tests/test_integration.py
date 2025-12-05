"""
Integration tests for the complete meta-tools workflow.
"""
import asyncio
import json
import pytest
from pathlib import Path
from build.src.meta_tools.project_analyzer import ProjectAnalyzer
from build.src.meta_tools.best_practices_checker import BestPracticesChecker
from build.src.meta_tools.pattern_matcher import PatternMatcher
from build.src.pattern_templates import PatternTemplate, TemplateGenerator


class TestCompleteWorkflow:
    """Test the complete end-to-end workflow."""

    def setup_method(self):
        self.test_project_path = Path("sample-external-project")
        self.templates_dir = Path("templates/extracted")

    @pytest.mark.asyncio
    async def test_full_analysis_workflow(self):
        """Test the complete analysis workflow."""
        if not self.test_project_path.exists():
            pytest.skip("Sample project not found")

        # Step 1: Analyze project
        analyzer = ProjectAnalyzer()
        analysis_report = await analyzer.analyze_project(self.test_project_path)

        assert analysis_report is not None
        assert analysis_report.project_type in ["chatbot", "agent", "rag_system", "pipeline", "assistant"]
        assert 0 <= analysis_report.overall_score <= 100

        # Step 2: Check best practices
        checker = BestPracticesChecker()
        checker_report = await checker.check_project(self.test_project_path)

        assert checker_report is not None
        assert checker_report.total_checks > 0

        # Step 3: Get pattern recommendations
        if self.templates_dir.exists():
            patterns = {}
            for template_file in self.templates_dir.glob("*-template.json"):
                with open(template_file, encoding='utf-8') as f:
                    data = json.load(f)
                    pattern = PatternTemplate(**data)
                    patterns[pattern.id] = pattern

            if patterns:
                matcher = PatternMatcher(patterns)
                improvement_report = matcher.recommend_patterns(analysis_report)

                assert improvement_report is not None
                assert improvement_report.current_score == analysis_report.overall_score

        # Step 4: Generate implementation for a pattern
        if self.templates_dir.exists():
            template_files = list(self.templates_dir.glob("*-template.json"))
            if template_files:
                with open(template_files[0], encoding='utf-8') as f:
                    data = json.load(f)
                    pattern = PatternTemplate(**data)

                generator = TemplateGenerator()
                code = generator.generate_langchain_code(
                    pattern,
                    {"project_name": "TestProject"}
                )

                assert code is not None
                assert len(code) > 0

    @pytest.mark.asyncio
    async def test_analysis_then_checks(self):
        """Test analysis followed by best practices checks."""
        if not self.test_project_path.exists():
            pytest.skip("Sample project not found")

        # Analyze first
        analyzer = ProjectAnalyzer()
        analysis_report = await analyzer.analyze_project(self.test_project_path)

        # Then check
        checker = BestPracticesChecker()
        checker_report = await checker.check_project(self.test_project_path)

        # Both should complete successfully
        assert analysis_report.overall_score >= 0
        assert checker_report.total_checks > 0

        # Failed checks should align with missing patterns
        if checker_report.failed > 0:
            assert len(analysis_report.missing_patterns) > 0

    @pytest.mark.asyncio
    async def test_recommendations_based_on_analysis(self):
        """Test that recommendations are based on analysis results."""
        if not self.test_project_path.exists():
            pytest.skip("Sample project not found")

        if not self.templates_dir.exists():
            pytest.skip("Templates not found")

        # Analyze project
        analyzer = ProjectAnalyzer()
        analysis_report = await analyzer.analyze_project(self.test_project_path)

        # Load patterns
        patterns = {}
        for template_file in self.templates_dir.glob("*-template.json"):
            with open(template_file, encoding='utf-8') as f:
                data = json.load(f)
                pattern = PatternTemplate(**data)
                patterns[pattern.id] = pattern

        if not patterns:
            pytest.skip("No patterns loaded")

        # Get recommendations
        matcher = PatternMatcher(patterns)
        improvement_report = matcher.recommend_patterns(analysis_report)

        # Recommendations should not include already detected patterns
        detected_ids = [p.pattern_id for p in analysis_report.detected_patterns if p.detected]
        recommended_ids = [p.pattern_id for p in improvement_report.improvement_plan]

        for detected_id in detected_ids:
            assert detected_id not in recommended_ids

    @pytest.mark.asyncio
    async def test_auto_fix_generation(self):
        """Test auto-fix command generation from checks."""
        if not self.test_project_path.exists():
            pytest.skip("Sample project not found")

        checker = BestPracticesChecker()
        checker_report = await checker.check_project(self.test_project_path)

        if checker_report.auto_fixable_count > 0:
            fix_commands = checker.generate_fix_commands(checker_report)
            assert len(fix_commands) > 0
            assert all(cmd.startswith("pip install") for cmd in fix_commands)

    def test_pattern_code_generation_all_frameworks(self):
        """Test code generation for all frameworks."""
        if not self.templates_dir.exists():
            pytest.skip("Templates not found")

        template_files = list(self.templates_dir.glob("*-template.json"))
        if not template_files:
            pytest.skip("No templates found")

        # Pick first pattern
        with open(template_files[0], encoding='utf-8') as f:
            data = json.load(f)
            pattern = PatternTemplate(**data)

        generator = TemplateGenerator()
        context = {"project_name": "TestProject"}

        frameworks = {
            "langchain": generator.generate_langchain_code,
            "langgraph": generator.generate_langgraph_code,
            "pydantic_ai": generator.generate_pydantic_ai_code,
            "crewai": generator.generate_crewai_code,
        }

        for framework_name, generator_func in frameworks.items():
            code = generator_func(pattern, context)

            assert code is not None
            assert len(code) > 0

            # Validate Python syntax
            try:
                compile(code, "<string>", "exec")
            except SyntaxError:
                pytest.fail(f"{framework_name} generated invalid Python code")

    @pytest.mark.asyncio
    async def test_project_scoring_correlation(self):
        """Test that project scores correlate with checks."""
        if not self.test_project_path.exists():
            pytest.skip("Sample project not found")

        # Analyze and check
        analyzer = ProjectAnalyzer()
        analysis_report = await analyzer.analyze_project(self.test_project_path)

        checker = BestPracticesChecker()
        checker_report = await checker.check_project(self.test_project_path)

        # If many checks fail, overall score should be lower
        pass_rate = checker_report.passed / checker_report.total_checks if checker_report.total_checks > 0 else 0

        # Lower pass rate should generally correlate with lower score
        # (this is a loose correlation check)
        if pass_rate < 0.3:
            assert analysis_report.overall_score < 80
        elif pass_rate > 0.7:
            assert analysis_report.overall_score > 40


class TestErrorHandling:
    """Test error handling in the workflow."""

    @pytest.mark.asyncio
    async def test_nonexistent_project(self):
        """Test handling of non-existent project."""
        fake_path = Path("nonexistent-project-xyz-123")

        analyzer = ProjectAnalyzer()

        with pytest.raises(Exception):
            await analyzer.analyze_project(fake_path)

    @pytest.mark.asyncio
    async def test_empty_project(self):
        """Test handling of empty project directory."""
        import tempfile
        import os

        with tempfile.TemporaryDirectory() as tmpdir:
            empty_path = Path(tmpdir)

            analyzer = ProjectAnalyzer()
            report = await analyzer.analyze_project(empty_path)

            # Should still generate a report, just with low scores
            assert report.structure.total_files == 0
            assert report.overall_score < 50

    def test_invalid_pattern_template(self):
        """Test handling of invalid pattern template."""
        from pydantic import ValidationError

        invalid_data = {
            "id": "test",
            "name": "Test",
            # Missing required fields
        }

        with pytest.raises(ValidationError):
            PatternTemplate(**invalid_data)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
