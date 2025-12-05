"""
Decision Framework for pattern recommendation and selection.

Implements executable decision trees that analyze project context and
recommend appropriate patterns with reasoning.
"""

from __future__ import annotations

from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Callable

from pydantic import BaseModel, Field

from build.src.pattern_templates import PatternTemplate


# =============================================================================
# Data Models
# =============================================================================


class ProjectContext(BaseModel):
    """Context information about a project."""

    project_path: Path
    project_type: str = "general"  # agent, rag, chatbot, automation, analysis
    tech_stack: List[str] = Field(default_factory=list)
    detected_framework: Optional[str] = None
    existing_patterns: List[str] = Field(default_factory=list)
    team_maturity: str = "intermediate"  # beginner, intermediate, advanced
    priorities: List[str] = Field(default_factory=list)  # performance, safety, cost, simplicity
    constraints: Dict[str, Any] = Field(default_factory=dict)


class DecisionResult(BaseModel):
    """Result of a decision framework evaluation."""

    recommended: bool
    confidence: float  # 0.0 to 1.0
    reasoning: List[str] = Field(default_factory=list)
    alternatives: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
    estimated_effort: str = ""  # low, medium, high
    expected_impact: str = ""  # low, medium, high


class PatternRecommendation(BaseModel):
    """A pattern recommendation with scoring."""

    pattern_id: str
    pattern_name: str
    relevance_score: float  # 0.0 to 1.0
    impact_score: float  # 0.0 to 1.0
    effort_score: float  # 0.0 to 1.0 (lower is better)
    priority_score: float  # Combined score: (impact * relevance) / effort
    decision_result: DecisionResult
    implementation_notes: List[str] = Field(default_factory=list)


# =============================================================================
# Decision Rules
# =============================================================================


class DecisionRule(BaseModel):
    """A single decision rule."""

    condition: str  # Description of the condition
    weight: float = 1.0  # Importance weight
    evaluator: Optional[Callable[[ProjectContext], bool]] = None

    class Config:
        arbitrary_types_allowed = True


# =============================================================================
# Decision Framework
# =============================================================================


class PatternDecisionFramework:
    """Framework for making pattern selection decisions."""

    def __init__(self, patterns: Dict[str, PatternTemplate]):
        """
        Initialize decision framework.

        Args:
            patterns: Dictionary of available patterns
        """
        self.patterns = patterns
        self._init_decision_rules()

    def _init_decision_rules(self):
        """Initialize decision rules for each pattern type."""
        # This could be loaded from YAML configs in data/decision-frameworks/
        self.rules = {
            "workflow": self._workflow_rules(),
            "optimization": self._optimization_rules(),
            "safety": self._safety_rules(),
            "architecture": self._architecture_rules(),
        }

    def _workflow_rules(self) -> List[DecisionRule]:
        """Decision rules for workflow patterns."""
        return [
            DecisionRule(
                condition="Project requires multi-step processing",
                weight=1.5,
                evaluator=lambda ctx: "multi-step" in str(ctx.priorities).lower()
            ),
            DecisionRule(
                condition="Project handles data transformation",
                weight=1.2,
                evaluator=lambda ctx: ctx.project_type in ["automation", "analysis"]
            ),
        ]

    def _optimization_rules(self) -> List[DecisionRule]:
        """Decision rules for optimization patterns."""
        return [
            DecisionRule(
                condition="Project needs cost optimization",
                weight=1.8,
                evaluator=lambda ctx: "cost" in ctx.priorities
            ),
            DecisionRule(
                condition="Project handles multiple request types",
                weight=1.3,
                evaluator=lambda ctx: "routing" in str(ctx.priorities).lower()
            ),
        ]

    def _safety_rules(self) -> List[DecisionRule]:
        """Decision rules for safety patterns."""
        return [
            DecisionRule(
                condition="Project is public-facing",
                weight=2.0,
                evaluator=lambda ctx: "public" in str(ctx.constraints).lower()
            ),
            DecisionRule(
                condition="Project handles sensitive data",
                weight=2.0,
                evaluator=lambda ctx: "sensitive" in str(ctx.constraints).lower() or "pii" in str(ctx.priorities).lower()
            ),
            DecisionRule(
                condition="Safety is a priority",
                weight=1.8,
                evaluator=lambda ctx: "safety" in ctx.priorities
            ),
        ]

    def _architecture_rules(self) -> List[DecisionRule]:
        """Decision rules for architecture patterns."""
        return [
            DecisionRule(
                condition="Project requires specialized agents",
                weight=1.5,
                evaluator=lambda ctx: ctx.project_type == "agent"
            ),
        ]

    def evaluate_pattern(
        self,
        pattern: PatternTemplate,
        context: ProjectContext
    ) -> DecisionResult:
        """
        Evaluate whether a pattern is suitable for the given context.

        Args:
            pattern: Pattern to evaluate
            context: Project context

        Returns:
            DecisionResult with recommendation and reasoning
        """
        reasoning = []
        confidence = 0.5  # Base confidence
        warnings = []

        # Check pattern type rules
        pattern_rules = self.rules.get(pattern.pattern_type, [])
        matched_rules = 0

        for rule in pattern_rules:
            if rule.evaluator and rule.evaluator(context):
                confidence += 0.1 * rule.weight
                reasoning.append(f"+ {rule.condition}")
                matched_rules += 1

        # Check complexity vs team maturity
        complexity_map = {"low": 1, "medium": 2, "high": 3}
        maturity_map = {"beginner": 1, "intermediate": 2, "advanced": 3}

        pattern_complexity = complexity_map.get(pattern.complexity, 2)
        team_maturity = maturity_map.get(context.team_maturity, 2)

        if pattern_complexity > team_maturity:
            confidence -= 0.2
            warnings.append(
                f"Pattern complexity ({pattern.complexity}) may be high for team maturity ({context.team_maturity})"
            )
        elif pattern_complexity == team_maturity:
            reasoning.append(f"+ Pattern complexity matches team maturity")

        # Check if pattern already exists
        if pattern.id in context.existing_patterns:
            confidence -= 0.3
            warnings.append("Pattern may already be implemented")

        # Check tech stack compatibility
        pattern_tech = pattern.decision_criteria.best_for
        if any(tech in context.tech_stack for tech in pattern_tech):
            confidence += 0.15
            reasoning.append("+ Compatible with existing tech stack")

        # Determine recommendation
        recommended = confidence > 0.6
        confidence = min(max(confidence, 0.0), 1.0)

        # Estimate effort and impact
        effort_map = {"low": "low", "medium": "medium", "high": "high"}
        estimated_effort = effort_map.get(pattern.complexity, "medium")

        # Impact based on pattern type and priorities
        if pattern.pattern_type == "safety" and "safety" in context.priorities:
            expected_impact = "high"
        elif pattern.pattern_type == "optimization" and "cost" in context.priorities:
            expected_impact = "high"
        else:
            expected_impact = "medium"

        # Find alternatives
        alternatives = self._find_alternatives(pattern, context)

        return DecisionResult(
            recommended=recommended,
            confidence=confidence,
            reasoning=reasoning,
            alternatives=alternatives,
            warnings=warnings,
            estimated_effort=estimated_effort,
            expected_impact=expected_impact
        )

    def _find_alternatives(
        self,
        pattern: PatternTemplate,
        context: ProjectContext
    ) -> List[str]:
        """Find alternative patterns that might also fit."""
        alternatives = []

        # Find patterns of same type
        for pid, p in self.patterns.items():
            if p.pattern_type == pattern.pattern_type and p.id != pattern.id:
                alternatives.append(p.name)

        return alternatives[:3]

    def recommend_patterns(
        self,
        context: ProjectContext,
        max_recommendations: int = 10
    ) -> List[PatternRecommendation]:
        """
        Recommend patterns for a given project context.

        Args:
            context: Project context
            max_recommendations: Maximum number of recommendations

        Returns:
            List of PatternRecommendation, sorted by priority score
        """
        recommendations = []

        for pattern_id, pattern in self.patterns.items():
            # Evaluate pattern
            decision = self.evaluate_pattern(pattern, context)

            # Calculate scores
            relevance_score = decision.confidence

            impact_map = {"low": 0.3, "medium": 0.6, "high": 1.0}
            impact_score = impact_map.get(decision.expected_impact, 0.6)

            effort_map = {"low": 0.3, "medium": 0.6, "high": 1.0}
            effort_score = effort_map.get(decision.estimated_effort, 0.6)

            # Priority score: (impact * relevance) / effort
            # Higher is better
            priority_score = (impact_score * relevance_score) / max(effort_score, 0.1)

            recommendation = PatternRecommendation(
                pattern_id=pattern.id,
                pattern_name=pattern.name,
                relevance_score=relevance_score,
                impact_score=impact_score,
                effort_score=effort_score,
                priority_score=priority_score,
                decision_result=decision,
                implementation_notes=self._generate_implementation_notes(pattern, context)
            )

            if decision.recommended or priority_score > 0.5:
                recommendations.append(recommendation)

        # Sort by priority score
        recommendations.sort(key=lambda x: x.priority_score, reverse=True)

        return recommendations[:max_recommendations]

    def _generate_implementation_notes(
        self,
        pattern: PatternTemplate,
        context: ProjectContext
    ) -> List[str]:
        """Generate implementation notes for a pattern."""
        notes = []

        # Framework-specific notes
        if context.detected_framework:
            notes.append(f"Use {context.detected_framework} variant for consistency")
        else:
            notes.append("Consider project framework: LangChain (mature), LangGraph (stateful), Pydantic AI (type-safe), CrewAI (multi-agent)")

        # Customization points
        if pattern.customization_points:
            notes.append(f"Key customization points: {', '.join(pattern.customization_points[:3])}")

        # Setup requirements
        if pattern.setup_requirements:
            notes.append(f"Install: {', '.join(pattern.setup_requirements[:3])}")

        return notes


# =============================================================================
# Specific Decision Frameworks
# =============================================================================


class RAGvsFineTuningDecision(BaseModel):
    """Decision framework for RAG vs Fine-tuning."""

    recommendation: str  # "rag", "fine-tuning", "hybrid"
    confidence: float
    reasoning: List[str]


def decide_rag_vs_finetuning(context: ProjectContext) -> RAGvsFineTuningDecision:
    """
    Decide between RAG and Fine-tuning.

    Decision factors:
    - Knowledge update frequency
    - Data volume
    - Attribution needs
    - Budget constraints
    """
    reasoning = []
    rag_score = 0.5
    ft_score = 0.5

    # Knowledge update frequency
    if "frequent_updates" in context.constraints:
        rag_score += 0.3
        reasoning.append("Frequent knowledge updates favor RAG (no retraining needed)")
    else:
        ft_score += 0.2

    # Attribution requirements
    if "citations" in context.priorities or "attribution" in context.priorities:
        rag_score += 0.3
        reasoning.append("Citation requirements strongly favor RAG")

    # Budget
    if "cost" in context.priorities:
        rag_score += 0.2
        reasoning.append("RAG typically more cost-effective than repeated fine-tuning")

    # Data volume
    data_volume = context.constraints.get("data_volume", "medium")
    if data_volume == "small":
        rag_score += 0.1
        reasoning.append("Small data volume works well with RAG")
    elif data_volume == "large":
        ft_score += 0.2
        reasoning.append("Large structured dataset available for fine-tuning")

    # Task specificity
    if context.constraints.get("task_specific", False):
        ft_score += 0.2
        reasoning.append("Task-specific behavior change favors fine-tuning")

    # Make decision
    if abs(rag_score - ft_score) < 0.2:
        recommendation = "hybrid"
        confidence = 0.6
        reasoning.append("Scores are close - consider hybrid approach")
    elif rag_score > ft_score:
        recommendation = "rag"
        confidence = min(rag_score, 1.0)
    else:
        recommendation = "fine-tuning"
        confidence = min(ft_score, 1.0)

    return RAGvsFineTuningDecision(
        recommendation=recommendation,
        confidence=confidence,
        reasoning=reasoning
    )


class MultiAgentDecision(BaseModel):
    """Decision framework for multi-agent architecture."""

    recommended: bool
    agent_count: int
    agent_roles: List[str]
    reasoning: List[str]


def decide_multi_agent_architecture(context: ProjectContext) -> MultiAgentDecision:
    """
    Decide on multi-agent architecture.

    Decision factors:
    - Task complexity
    - Need for specialization
    - Parallel processing potential
    """
    reasoning = []
    recommended = False
    agent_count = 1
    agent_roles = []

    # Check project type
    if context.project_type in ["agent", "automation"]:
        # Analyze complexity
        complexity_indicators = context.constraints.get("complexity_indicators", [])

        if "multi-domain" in complexity_indicators:
            recommended = True
            agent_count = 3
            reasoning.append("Multi-domain requirements benefit from specialized agents")
            agent_roles = ["Domain Expert 1", "Domain Expert 2", "Coordinator"]

        if "parallel_processing" in complexity_indicators:
            recommended = True
            agent_count = max(agent_count, 4)
            reasoning.append("Parallel processing needs justify multiple agents")

        if "iterative_refinement" in complexity_indicators:
            recommended = True
            reasoning.append("Iterative refinement workflows work well with multi-agent")
            if "Reviewer" not in agent_roles:
                agent_roles.append("Reviewer")

    # Team maturity check
    if context.team_maturity == "beginner" and recommended:
        reasoning.append("Warning: Multi-agent adds complexity - ensure team readiness")

    return MultiAgentDecision(
        recommended=recommended,
        agent_count=agent_count,
        agent_roles=agent_roles,
        reasoning=reasoning
    )


# =============================================================================
# Pattern Selection Helper
# =============================================================================


def select_best_pattern_for_task(
    task_description: str,
    context: ProjectContext,
    patterns: Dict[str, PatternTemplate]
) -> Optional[PatternRecommendation]:
    """
    Select the best pattern for a specific task.

    Args:
        task_description: Description of the task
        context: Project context
        patterns: Available patterns

    Returns:
        Best PatternRecommendation or None
    """
    framework = PatternDecisionFramework(patterns)

    # Enhance context based on task description
    task_lower = task_description.lower()

    if "multi-step" in task_lower or "pipeline" in task_lower:
        context.priorities.append("workflow")

    if "routing" in task_lower or "classify" in task_lower:
        context.priorities.append("routing")

    if "safe" in task_lower or "guardrail" in task_lower or "pii" in task_lower:
        context.priorities.append("safety")

    if "knowledge" in task_lower or "documents" in task_lower:
        context.priorities.append("rag")

    # Get recommendations
    recommendations = framework.recommend_patterns(context, max_recommendations=1)

    return recommendations[0] if recommendations else None
