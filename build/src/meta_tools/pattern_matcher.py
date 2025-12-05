"""
Pattern Matcher for scoring and recommending patterns for projects.

Integrates with the decision framework to provide intelligent pattern recommendations
based on project analysis.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field

from build.src.decision_framework import (
    ProjectContext,
    PatternDecisionFramework,
    PatternRecommendation
)
from build.src.pattern_templates import PatternTemplate
from build.src.meta_tools.project_analyzer import ProjectAnalysisReport


# =============================================================================
# Data Models
# =============================================================================


class ImprovementPlan(BaseModel):
    """Plan for implementing improvements."""

    pattern_id: str
    pattern_name: str
    priority: int  # 1 = highest
    estimated_effort: str  # low, medium, high
    expected_impact: str  # low, medium, high
    implementation_steps: List[str] = Field(default_factory=list)
    dependencies: List[str] = Field(default_factory=list)
    code_template: Optional[str] = None


class ProjectImprovementReport(BaseModel):
    """Complete report with improvement recommendations."""

    project_path: Path
    current_score: float
    potential_score: float

    quick_wins: List[PatternRecommendation] = Field(default_factory=list)
    high_impact: List[PatternRecommendation] = Field(default_factory=list)
    long_term: List[PatternRecommendation] = Field(default_factory=list)

    improvement_plan: List[ImprovementPlan] = Field(default_factory=list)
    estimated_total_effort: str = "medium"


# =============================================================================
# Pattern Matcher
# =============================================================================


class PatternMatcher:
    """Match and recommend patterns for projects."""

    def __init__(self, patterns: Dict[str, PatternTemplate]):
        """
        Initialize pattern matcher.

        Args:
            patterns: Dictionary of available pattern templates
        """
        self.patterns = patterns
        self.decision_framework = PatternDecisionFramework(patterns)

    def recommend_patterns(
        self,
        analysis_report: ProjectAnalysisReport,
        max_recommendations: int = 10
    ) -> ProjectImprovementReport:
        """
        Recommend patterns based on project analysis.

        Args:
            analysis_report: Project analysis report
            max_recommendations: Maximum number of recommendations

        Returns:
            ProjectImprovementReport with recommendations
        """
        # Create project context from analysis
        context = self._create_project_context(analysis_report)

        # Get pattern recommendations
        recommendations = self.decision_framework.recommend_patterns(
            context,
            max_recommendations=max_recommendations
        )

        # Filter out already detected patterns
        detected_pattern_ids = {p.pattern_id for p in analysis_report.detected_patterns if p.detected}
        recommendations = [r for r in recommendations if r.pattern_id not in detected_pattern_ids]

        # Categorize recommendations
        quick_wins = []
        high_impact = []
        long_term = []

        for rec in recommendations:
            # Quick wins: low effort, medium+ impact
            if rec.effort_score <= 0.4 and rec.impact_score >= 0.6:
                quick_wins.append(rec)
            # High impact: high impact, any effort
            elif rec.impact_score >= 0.8:
                high_impact.append(rec)
            # Long term: high effort
            elif rec.effort_score >= 0.8:
                long_term.append(rec)
            else:
                # Add to appropriate category based on priority score
                if rec.priority_score > 0.8:
                    high_impact.append(rec)
                else:
                    long_term.append(rec)

        # Create improvement plan
        improvement_plan = self._create_improvement_plan(recommendations[:5])

        # Calculate potential score
        current_score = analysis_report.overall_score
        potential_score = min(current_score + (len(recommendations) * 5), 100.0)

        # Estimate total effort
        total_effort = self._estimate_total_effort(recommendations[:5])

        return ProjectImprovementReport(
            project_path=analysis_report.project_path,
            current_score=current_score,
            potential_score=potential_score,
            quick_wins=quick_wins[:3],
            high_impact=high_impact[:3],
            long_term=long_term[:3],
            improvement_plan=improvement_plan,
            estimated_total_effort=total_effort
        )

    def _create_project_context(self, analysis_report: ProjectAnalysisReport) -> ProjectContext:
        """Create ProjectContext from analysis report."""
        # Determine priorities based on analysis
        priorities = []

        # If no guardrails detected, safety is a priority
        guardrails_detected = any(
            p.pattern_id == '39-guardrails-safety' and p.detected
            for p in analysis_report.detected_patterns
        )
        if not guardrails_detected:
            priorities.append('safety')

        # If it's a RAG project, add relevant priorities
        if analysis_report.project_type == 'rag':
            priorities.append('rag')

        # If it's a chatbot, routing may be important
        if analysis_report.project_type == 'chatbot':
            priorities.append('routing')

        # Determine constraints
        constraints = {}

        # Check if public-facing (look for FastAPI, Flask, etc.)
        if any(fw in analysis_report.tech_stack.frameworks for fw in ['fastapi', 'flask']):
            constraints['public'] = True

        # Create context
        context = ProjectContext(
            project_path=analysis_report.project_path,
            project_type=analysis_report.project_type,
            tech_stack=analysis_report.tech_stack.frameworks + analysis_report.tech_stack.libraries,
            detected_framework=analysis_report.tech_stack.detected_framework,
            existing_patterns=[p.pattern_id for p in analysis_report.detected_patterns if p.detected],
            team_maturity='intermediate',  # Default assumption
            priorities=priorities,
            constraints=constraints
        )

        return context

    def _create_improvement_plan(
        self,
        recommendations: List[PatternRecommendation]
    ) -> List[ImprovementPlan]:
        """Create ordered improvement plan."""
        plan = []

        for i, rec in enumerate(recommendations, 1):
            # Get pattern template
            pattern = self.patterns.get(rec.pattern_id)
            if not pattern:
                continue

            # Create implementation steps
            steps = []
            if pattern.implementation_steps:
                steps = [
                    f"{step.step_number}. {step.title}: {step.description}"
                    for step in pattern.implementation_steps
                ]
            else:
                # Generic steps
                steps = [
                    "1. Review pattern documentation",
                    "2. Identify integration points in existing code",
                    "3. Implement pattern using recommended framework",
                    "4. Add tests for new functionality",
                    "5. Deploy and monitor"
                ]

            improvement = ImprovementPlan(
                pattern_id=rec.pattern_id,
                pattern_name=rec.pattern_name,
                priority=i,
                estimated_effort=rec.decision_result.estimated_effort,
                expected_impact=rec.decision_result.expected_impact,
                implementation_steps=steps,
                dependencies=pattern.dependencies if pattern else []
            )

            plan.append(improvement)

        return plan

    def _estimate_total_effort(self, recommendations: List[PatternRecommendation]) -> str:
        """Estimate total effort for recommendations."""
        if not recommendations:
            return "low"

        effort_scores = [r.effort_score for r in recommendations]
        avg_effort = sum(effort_scores) / len(effort_scores)

        if avg_effort < 0.4:
            return "low"
        elif avg_effort < 0.7:
            return "medium"
        else:
            return "high"

    def find_similar_patterns(
        self,
        pattern_id: str,
        max_similar: int = 3
    ) -> List[str]:
        """Find patterns similar to the given pattern."""
        if pattern_id not in self.patterns:
            return []

        target_pattern = self.patterns[pattern_id]
        similar = []

        for pid, pattern in self.patterns.items():
            if pid == pattern_id:
                continue

            # Same pattern type
            if pattern.pattern_type == target_pattern.pattern_type:
                similar.append(pid)

        return similar[:max_similar]

    def get_prerequisite_patterns(self, pattern_id: str) -> List[str]:
        """Get patterns that should be implemented before this one."""
        if pattern_id not in self.patterns:
            return []

        pattern = self.patterns[pattern_id]
        return pattern.dependencies


# =============================================================================
# Scoring Functions
# =============================================================================


def calculate_impact_score(pattern: PatternTemplate, project_type: str) -> float:
    """Calculate impact score for a pattern given project type."""
    base_score = 0.5

    # Pattern type alignment
    if project_type == 'rag' and pattern.pattern_id == '34-retrieval-rag':
        base_score += 0.4
    elif project_type == 'agent' and 'agent' in pattern.pattern_id:
        base_score += 0.3
    elif pattern.pattern_type == 'safety':
        base_score += 0.3  # Safety always important

    # Portability bonus
    if pattern.portability == 'universal':
        base_score += 0.1

    return min(base_score, 1.0)


def calculate_effort_score(pattern: PatternTemplate) -> float:
    """Calculate effort score (lower is better)."""
    complexity_map = {
        'low': 0.3,
        'medium': 0.6,
        'high': 1.0
    }

    return complexity_map.get(pattern.complexity, 0.6)
