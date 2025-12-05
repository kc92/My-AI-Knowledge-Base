"""
Test script for pattern recommendation system.

Demonstrates:
1. Loading pattern templates
2. Creating project context
3. Getting pattern recommendations
4. Making decisions (RAG vs Fine-tuning, Multi-agent)
"""

import json
from pathlib import Path
from build.src.pattern_templates import PatternTemplate
from build.src.decision_framework import (
    ProjectContext,
    PatternDecisionFramework,
    decide_rag_vs_finetuning,
    decide_multi_agent_architecture,
    select_best_pattern_for_task
)


def load_patterns():
    """Load all extracted pattern templates."""
    patterns = {}
    template_dir = Path("templates/extracted")

    for template_file in template_dir.glob("*-template.json"):
        with open(template_file, encoding='utf-8') as f:
            data = json.load(f)
            pattern = PatternTemplate(**data)
            patterns[pattern.id] = pattern

    return patterns


def test_pattern_recommendations():
    """Test pattern recommendation system."""
    print("=" * 80)
    print("PATTERN RECOMMENDATION SYSTEM TEST")
    print("=" * 80)

    # Load patterns
    print("\n1. Loading pattern templates...")
    patterns = load_patterns()
    print(f"   Loaded {len(patterns)} patterns:")
    for pid in patterns.keys():
        print(f"   - {pid}")

    # Create project context
    print("\n2. Creating project context...")
    context = ProjectContext(
        project_path=Path("/example/customer-support-bot"),
        project_type="chatbot",
        tech_stack=["python", "fastapi"],
        team_maturity="intermediate",
        priorities=["safety", "cost"],
        constraints={
            "public": True,
            "sensitive": "customer data"
        }
    )
    print(f"   Project type: {context.project_type}")
    print(f"   Team maturity: {context.team_maturity}")
    print(f"   Priorities: {', '.join(context.priorities)}")

    # Get recommendations
    print("\n3. Getting pattern recommendations...")
    framework = PatternDecisionFramework(patterns)
    recommendations = framework.recommend_patterns(context, max_recommendations=5)

    print(f"\n   Top {len(recommendations)} recommendations:")
    for i, rec in enumerate(recommendations, 1):
        print(f"\n   #{i}: {rec.pattern_name}")
        print(f"      Pattern ID: {rec.pattern_id}")
        print(f"      Priority Score: {rec.priority_score:.2f}")
        print(f"      Relevance: {rec.relevance_score:.2f} | Impact: {rec.impact_score:.2f} | Effort: {rec.effort_score:.2f}")
        print(f"      Recommended: {'YES' if rec.decision_result.recommended else 'NO'}")
        print(f"      Confidence: {rec.decision_result.confidence:.1%}")

        if rec.decision_result.reasoning:
            print(f"      Reasoning:")
            for reason in rec.decision_result.reasoning[:3]:
                print(f"        - {reason}")

        if rec.decision_result.warnings:
            print(f"      Warnings:")
            for warning in rec.decision_result.warnings:
                print(f"        ! {warning}")


def test_rag_vs_finetuning_decision():
    """Test RAG vs Fine-tuning decision framework."""
    print("\n" + "=" * 80)
    print("RAG VS FINE-TUNING DECISION TEST")
    print("=" * 80)

    # Scenario 1: Frequent updates with citations needed
    print("\n1. Scenario: Customer support with frequent updates")
    context1 = ProjectContext(
        project_path=Path("/example/support-bot"),
        project_type="chatbot",
        priorities=["citations", "cost"],
        constraints={
            "frequent_updates": True,
            "data_volume": "small"
        }
    )

    decision1 = decide_rag_vs_finetuning(context1)
    print(f"   Recommendation: {decision1.recommendation.upper()}")
    print(f"   Confidence: {decision1.confidence:.1%}")
    print(f"   Reasoning:")
    for reason in decision1.reasoning:
        print(f"     - {reason}")

    # Scenario 2: Large dataset, task-specific behavior
    print("\n2. Scenario: Task-specific agent with large training data")
    context2 = ProjectContext(
        project_path=Path("/example/specialized-agent"),
        project_type="agent",
        priorities=["performance"],
        constraints={
            "frequent_updates": False,
            "data_volume": "large",
            "task_specific": True
        }
    )

    decision2 = decide_rag_vs_finetuning(context2)
    print(f"   Recommendation: {decision2.recommendation.upper()}")
    print(f"   Confidence: {decision2.confidence:.1%}")
    print(f"   Reasoning:")
    for reason in decision2.reasoning:
        print(f"     - {reason}")


def test_multi_agent_decision():
    """Test multi-agent architecture decision."""
    print("\n" + "=" * 80)
    print("MULTI-AGENT ARCHITECTURE DECISION TEST")
    print("=" * 80)

    # Scenario: Complex multi-domain project
    print("\n1. Scenario: Multi-domain automation with parallel processing")
    context = ProjectContext(
        project_path=Path("/example/enterprise-automation"),
        project_type="automation",
        team_maturity="advanced",
        constraints={
            "complexity_indicators": ["multi-domain", "parallel_processing", "iterative_refinement"]
        }
    )

    decision = decide_multi_agent_architecture(context)
    print(f"   Multi-agent recommended: {'YES' if decision.recommended else 'NO'}")
    print(f"   Suggested agent count: {decision.agent_count}")
    print(f"   Suggested roles:")
    for role in decision.agent_roles:
        print(f"     - {role}")
    print(f"   Reasoning:")
    for reason in decision.reasoning:
        print(f"     - {reason}")


def test_task_based_selection():
    """Test task-based pattern selection."""
    print("\n" + "=" * 80)
    print("TASK-BASED PATTERN SELECTION TEST")
    print("=" * 80)

    patterns = load_patterns()

    # Test different tasks
    tasks = [
        "Build a multi-step document processing pipeline",
        "Route customer queries to appropriate departments",
        "Add guardrails and PII detection to chatbot",
        "Implement knowledge base search with citations"
    ]

    context = ProjectContext(
        project_path=Path("/example/project"),
        project_type="agent",
        team_maturity="intermediate"
    )

    for i, task in enumerate(tasks, 1):
        print(f"\n{i}. Task: {task}")

        # Reset priorities for each task
        context.priorities = []

        recommendation = select_best_pattern_for_task(task, context, patterns)

        if recommendation:
            print(f"   > Recommended: {recommendation.pattern_name}")
            print(f"   > Priority Score: {recommendation.priority_score:.2f}")
            print(f"   > Top reasoning:")
            for reason in recommendation.decision_result.reasoning[:2]:
                print(f"      - {reason}")
        else:
            print(f"   > No clear recommendation")


if __name__ == "__main__":
    # Run all tests
    test_pattern_recommendations()
    test_rag_vs_finetuning_decision()
    test_multi_agent_decision()
    test_task_based_selection()

    print("\n" + "=" * 80)
    print("ALL TESTS COMPLETE")
    print("=" * 80)
