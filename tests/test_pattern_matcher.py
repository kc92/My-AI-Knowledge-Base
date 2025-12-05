"""
Unit tests for PatternMatcher.
"""
import pytest
from pathlib import Path
from build.src.meta_tools.pattern_matcher import PatternMatcher, PatternRecommendation
from build.src.meta_tools.project_analyzer import (
    ProjectAnalysisReport,
    ProjectStructureInfo,
    TechStackInfo,
    PatternDetectionResult,
)
from build.src.pattern_templates import PatternTemplate


class TestPatternMatcher:
    """Test PatternMatcher."""

    def setup_method(self):
        # Create some test patterns
        self.patterns = {
            "22-prompt-chaining": PatternTemplate(
                id="22-prompt-chaining",
                name="Prompt Chaining",
                pattern_type="workflow",
                category="patterns",
                description="Chain multiple prompts together",
                when_to_use=["Sequential processing", "Multi-step workflows"],
                complexity="medium",
                portability="universal",
                implementation_guide="Use sequential chains",
                code_template="",
                dependencies=["langchain"],
                related_patterns=["23-routing"]
            ),
            "23-routing": PatternTemplate(
                id="23-routing",
                name="Routing",
                pattern_type="workflow",
                category="patterns",
                description="Route queries to specialized handlers",
                when_to_use=["Multiple capabilities", "Dynamic routing"],
                complexity="medium",
                portability="universal",
                implementation_guide="Use router chains",
                code_template="",
                dependencies=["langchain"],
                related_patterns=["22-prompt-chaining"]
            ),
            "39-guardrails-safety": PatternTemplate(
                id="39-guardrails-safety",
                name="Guardrails & Safety",
                pattern_type="security",
                category="patterns",
                description="Implement safety checks",
                when_to_use=["Production systems", "User-facing apps"],
                complexity="high",
                portability="universal",
                implementation_guide="Implement input/output validation",
                code_template="",
                dependencies=["presidio"],
                related_patterns=[]
            )
        }
        self.matcher = PatternMatcher(self.patterns)

    def test_initialization(self):
        """Test PatternMatcher initialization."""
        assert len(self.matcher.patterns) == 3
        assert "22-prompt-chaining" in self.matcher.patterns

    def test_calculate_pattern_score(self):
        """Test pattern relevance scoring."""
        # Create a mock analysis report
        report = ProjectAnalysisReport(
            project_path=Path("test"),
            project_type="chatbot",
            structure=ProjectStructureInfo(
                total_files=10,
                python_files=5,
                has_tests=False,
                has_dockerfile=False,
                has_cicd=False,
                main_entry_points=["main.py"]
            ),
            tech_stack=TechStackInfo(
                languages=["python"],
                frameworks=["langchain"],
                libraries=["openai"],
                detected_framework="langchain"
            ),
            detected_patterns=[],
            missing_patterns=["39-guardrails-safety"],
            recommendations=[],
            overall_score=50.0
        )

        pattern = self.patterns["39-guardrails-safety"]
        score = self.matcher._calculate_pattern_score(pattern, report)

        assert 0.0 <= score <= 1.0
        assert score > 0.0  # Should have some relevance

    def test_recommend_patterns_empty_project(self):
        """Test recommendations for a basic project."""
        report = ProjectAnalysisReport(
            project_path=Path("test"),
            project_type="chatbot",
            structure=ProjectStructureInfo(
                total_files=5,
                python_files=2,
                has_tests=False,
                has_dockerfile=False,
                has_cicd=False,
                main_entry_points=["main.py"]
            ),
            tech_stack=TechStackInfo(
                languages=["python"],
                frameworks=["langchain"],
                libraries=["openai"],
                detected_framework="langchain"
            ),
            detected_patterns=[],
            missing_patterns=list(self.patterns.keys()),
            recommendations=[],
            overall_score=30.0
        )

        improvement_report = self.matcher.recommend_patterns(report, max_recommendations=5)

        # Check report structure
        assert improvement_report.current_score == 30.0
        assert improvement_report.potential_score >= 30.0
        assert len(improvement_report.improvement_plan) <= 5

    def test_filter_already_detected(self):
        """Test that already detected patterns are filtered out."""
        report = ProjectAnalysisReport(
            project_path=Path("test"),
            project_type="chatbot",
            structure=ProjectStructureInfo(
                total_files=10,
                python_files=5,
                has_tests=True,
                has_dockerfile=False,
                has_cicd=False,
                main_entry_points=["main.py"]
            ),
            tech_stack=TechStackInfo(
                languages=["python"],
                frameworks=["langchain"],
                libraries=["openai"],
                detected_framework="langchain"
            ),
            detected_patterns=[
                PatternDetectionResult(
                    pattern_id="22-prompt-chaining",
                    pattern_name="Prompt Chaining",
                    detected=True,
                    confidence=0.8,
                    evidence=["Found SequentialChain"]
                )
            ],
            missing_patterns=["23-routing", "39-guardrails-safety"],
            recommendations=[],
            overall_score=60.0
        )

        improvement_report = self.matcher.recommend_patterns(report)

        # Should not recommend already detected patterns
        recommended_ids = [p.pattern_id for p in improvement_report.improvement_plan]
        assert "22-prompt-chaining" not in recommended_ids

    def test_prioritization(self):
        """Test that patterns are prioritized correctly."""
        report = ProjectAnalysisReport(
            project_path=Path("test"),
            project_type="agent",
            structure=ProjectStructureInfo(
                total_files=20,
                python_files=10,
                has_tests=False,
                has_dockerfile=False,
                has_cicd=False,
                main_entry_points=["main.py"]
            ),
            tech_stack=TechStackInfo(
                languages=["python"],
                frameworks=["langchain"],
                libraries=["openai"],
                detected_framework="langchain"
            ),
            detected_patterns=[],
            missing_patterns=list(self.patterns.keys()),
            recommendations=[],
            overall_score=40.0
        )

        improvement_report = self.matcher.recommend_patterns(report)

        # Check that higher priority items come first
        if len(improvement_report.improvement_plan) > 1:
            first = improvement_report.improvement_plan[0]
            last = improvement_report.improvement_plan[-1]
            # Priority 1 should be before priority N
            assert first.priority < last.priority

    def test_categorization(self):
        """Test quick wins, high impact, and long term categorization."""
        report = ProjectAnalysisReport(
            project_path=Path("test"),
            project_type="chatbot",
            structure=ProjectStructureInfo(
                total_files=10,
                python_files=5,
                has_tests=False,
                has_dockerfile=False,
                has_cicd=False,
                main_entry_points=["main.py"]
            ),
            tech_stack=TechStackInfo(
                languages=["python"],
                frameworks=["langchain"],
                libraries=["openai"],
                detected_framework="langchain"
            ),
            detected_patterns=[],
            missing_patterns=list(self.patterns.keys()),
            recommendations=[],
            overall_score=50.0
        )

        improvement_report = self.matcher.recommend_patterns(report)

        # Check that categorization happens
        total_categorized = (
            len(improvement_report.quick_wins) +
            len(improvement_report.high_impact) +
            len(improvement_report.long_term)
        )
        assert total_categorized > 0

    def test_implementation_steps_generated(self):
        """Test that implementation steps are generated."""
        report = ProjectAnalysisReport(
            project_path=Path("test"),
            project_type="agent",
            structure=ProjectStructureInfo(
                total_files=5,
                python_files=3,
                has_tests=False,
                has_dockerfile=False,
                has_cicd=False,
                main_entry_points=["main.py"]
            ),
            tech_stack=TechStackInfo(
                languages=["python"],
                frameworks=["langchain"],
                libraries=["openai"],
                detected_framework="langchain"
            ),
            detected_patterns=[],
            missing_patterns=list(self.patterns.keys()),
            recommendations=[],
            overall_score=40.0
        )

        improvement_report = self.matcher.recommend_patterns(report)

        # Check that at least one recommendation has implementation steps
        has_steps = any(
            len(plan.implementation_steps) > 0
            for plan in improvement_report.improvement_plan
        )
        assert has_steps

    def test_effort_estimation(self):
        """Test that effort levels are estimated."""
        report = ProjectAnalysisReport(
            project_path=Path("test"),
            project_type="chatbot",
            structure=ProjectStructureInfo(
                total_files=10,
                python_files=5,
                has_tests=False,
                has_dockerfile=False,
                has_cicd=False,
                main_entry_points=["main.py"]
            ),
            tech_stack=TechStackInfo(
                languages=["python"],
                frameworks=["langchain"],
                libraries=["openai"],
                detected_framework="langchain"
            ),
            detected_patterns=[],
            missing_patterns=list(self.patterns.keys()),
            recommendations=[],
            overall_score=50.0
        )

        improvement_report = self.matcher.recommend_patterns(report)

        # Check that estimated effort is one of the valid values
        assert improvement_report.estimated_total_effort in ["low", "medium", "high"]

        # Check individual pattern efforts
        for plan in improvement_report.improvement_plan:
            assert plan.estimated_effort in ["low", "medium", "high"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
