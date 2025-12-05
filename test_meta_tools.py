"""
Comprehensive test of Meta-Tools system.

Demonstrates:
1. Project Analysis - analyzing external projects
2. Pattern Detection - detecting existing patterns
3. Best Practices Checking - validating against checklists
4. Pattern Recommendation - suggesting improvements
5. Implementation Planning - creating actionable plans
"""

import asyncio
import json
from pathlib import Path

from build.src.meta_tools.project_analyzer import ProjectAnalyzer
from build.src.meta_tools.best_practices_checker import BestPracticesChecker, CheckStatus
from build.src.meta_tools.pattern_matcher import PatternMatcher
from build.src.pattern_templates import PatternTemplate


def load_patterns():
    """Load pattern templates."""
    patterns = {}
    template_dir = Path("templates/extracted")

    if not template_dir.exists():
        print(f"Warning: Template directory {template_dir} not found")
        return patterns

    for template_file in template_dir.glob("*-template.json"):
        try:
            with open(template_file, encoding='utf-8') as f:
                data = json.load(f)
                pattern = PatternTemplate(**data)
                patterns[pattern.id] = pattern
        except Exception as e:
            print(f"Error loading {template_file}: {e}")

    return patterns


async def test_project_analysis():
    """Test project analysis."""
    print("=" * 80)
    print("1. PROJECT ANALYSIS TEST")
    print("=" * 80)

    project_path = Path("sample-external-project")

    if not project_path.exists():
        print(f"\nError: Sample project not found at {project_path}")
        return None

    print(f"\nAnalyzing project: {project_path.absolute()}\n")

    analyzer = ProjectAnalyzer()
    report = await analyzer.analyze_project(project_path)

    print(f"Project Type: {report.project_type}")
    print(f"Overall Score: {report.overall_score:.1f}/100")
    print(f"\nStructure:")
    print(f"  Total files: {report.structure.total_files}")
    print(f"  Python files: {report.structure.python_files}")
    print(f"  Has tests: {report.structure.has_tests}")
    print(f"  Has Docker: {report.structure.has_dockerfile}")
    print(f"  Has CI/CD: {report.structure.has_cicd}")

    print(f"\nTech Stack:")
    print(f"  Languages: {', '.join(report.tech_stack.languages)}")
    print(f"  Frameworks: {', '.join(report.tech_stack.frameworks)}")
    print(f"  Detected framework: {report.tech_stack.detected_framework}")

    print(f"\nDetected Patterns ({len([p for p in report.detected_patterns if p.detected])}):")
    for pattern in report.detected_patterns:
        if pattern.detected:
            print(f"  + {pattern.pattern_name} (confidence: {pattern.confidence:.0%})")
            for evidence in pattern.evidence[:2]:
                print(f"      - {evidence}")

    print(f"\nMissing Patterns ({len(report.missing_patterns)}):")
    for pattern_id in report.missing_patterns:
        print(f"  - {pattern_id}")

    print(f"\nRecommendations ({len(report.recommendations)}):")
    for rec in report.recommendations[:5]:
        print(f"  {rec['priority'].upper()}: {rec['title']}")
        print(f"    {rec['description']}")

    return report


async def test_best_practices_checker():
    """Test best practices checker."""
    print("\n" + "=" * 80)
    print("2. BEST PRACTICES CHECKER TEST")
    print("=" * 80)

    project_path = Path("sample-external-project")

    if not project_path.exists():
        print(f"\nError: Sample project not found at {project_path}")
        return None

    print(f"\nChecking best practices for: {project_path.absolute()}\n")

    checker = BestPracticesChecker()
    report = await checker.check_project(project_path)

    print(f"Total Checks: {report.total_checks}")
    print(f"Passed: {report.passed}")
    print(f"Failed: {report.failed}")
    print(f"Warnings: {report.warnings}")
    print(f"\nIssues by Severity:")
    print(f"  Critical: {report.critical_issues}")
    print(f"  High: {report.high_issues}")
    print(f"  Medium: {report.medium_issues}")
    print(f"  Low: {report.low_issues}")
    print(f"\nAuto-fixable: {report.auto_fixable_count}")

    print(f"\nResults by Category:")
    for category, stats in report.summary_by_category.items():
        print(f"  {category.upper()}:")
        print(f"    Pass: {stats['pass']}, Fail: {stats['fail']}, Warning: {stats['warning']}")

    print(f"\nFailed Checks:")
    failed_checks = [r for r in report.results if r.status == CheckStatus.FAIL]
    for check in failed_checks[:10]:
        symbol = "[AUTO-FIX]" if check.auto_fixable else "[MANUAL]"
        print(f"  {symbol} {check.check_name} ({check.severity})")
        print(f"    {check.description}")
        if check.fix_suggestion:
            print(f"    Fix: {check.fix_suggestion}")

    # Generate fix commands
    fix_commands = checker.generate_fix_commands(report)
    if fix_commands:
        print(f"\nAuto-fix Commands:")
        for cmd in fix_commands:
            print(f"  $ {cmd}")

    return report


async def test_pattern_matcher(analysis_report):
    """Test pattern matcher and recommendations."""
    print("\n" + "=" * 80)
    print("3. PATTERN MATCHER & RECOMMENDATIONS TEST")
    print("=" * 80)

    if not analysis_report:
        print("\nSkipping - no analysis report available")
        return

    print(f"\nGenerating improvement recommendations...\n")

    # Load patterns
    patterns = load_patterns()
    if not patterns:
        print("Warning: No patterns loaded")
        return

    print(f"Loaded {len(patterns)} pattern templates")

    # Create pattern matcher
    matcher = PatternMatcher(patterns)

    # Get recommendations
    improvement_report = matcher.recommend_patterns(analysis_report, max_recommendations=10)

    print(f"\nCurrent Score: {improvement_report.current_score:.1f}/100")
    print(f"Potential Score: {improvement_report.potential_score:.1f}/100")
    print(f"Estimated Total Effort: {improvement_report.estimated_total_effort.upper()}")

    print(f"\nQUICK WINS ({len(improvement_report.quick_wins)}):")
    for rec in improvement_report.quick_wins:
        print(f"  + {rec.pattern_name}")
        print(f"    Priority Score: {rec.priority_score:.2f}")
        print(f"    Impact: {rec.impact_score:.1%} | Effort: {rec.effort_score:.1%}")
        print(f"    Reasoning: {rec.decision_result.reasoning[0] if rec.decision_result.reasoning else 'N/A'}")

    print(f"\nHIGH IMPACT ({len(improvement_report.high_impact)}):")
    for rec in improvement_report.high_impact:
        print(f"  + {rec.pattern_name}")
        print(f"    Priority Score: {rec.priority_score:.2f}")
        print(f"    Impact: {rec.impact_score:.1%} | Effort: {rec.effort_score:.1%}")

    print(f"\nLONG TERM ({len(improvement_report.long_term)}):")
    for rec in improvement_report.long_term:
        print(f"  + {rec.pattern_name}")
        print(f"    Priority Score: {rec.priority_score:.2f}")
        print(f"    Impact: {rec.impact_score:.1%} | Effort: {rec.effort_score:.1%}")

    print(f"\nIMPROVEMENT PLAN:")
    for plan in improvement_report.improvement_plan:
        print(f"\n  Priority #{plan.priority}: {plan.pattern_name}")
        print(f"  Effort: {plan.estimated_effort.upper()} | Impact: {plan.expected_impact.upper()}")
        print(f"  Implementation Steps:")
        for step in plan.implementation_steps[:3]:
            print(f"    {step}")
        if len(plan.implementation_steps) > 3:
            print(f"    ... and {len(plan.implementation_steps) - 3} more steps")

    return improvement_report


async def main():
    """Run all tests."""
    print("\n" + "=" * 80)
    print("META-TOOLS COMPREHENSIVE TEST")
    print("=" * 80)

    # Test 1: Project Analysis
    analysis_report = await test_project_analysis()

    # Test 2: Best Practices Checking
    checker_report = await test_best_practices_checker()

    # Test 3: Pattern Matching & Recommendations
    improvement_report = await test_pattern_matcher(analysis_report)

    print("\n" + "=" * 80)
    print("ALL TESTS COMPLETE")
    print("=" * 80)

    if analysis_report and improvement_report:
        print(f"\nSUMMARY FOR: {analysis_report.project_path}")
        print(f"Current Score: {analysis_report.overall_score:.1f}/100")
        print(f"Potential Score: {improvement_report.potential_score:.1f}/100")
        print(f"Detected Patterns: {len([p for p in analysis_report.detected_patterns if p.detected])}")
        print(f"Recommended Improvements: {len(improvement_report.improvement_plan)}")

        if checker_report:
            print(f"Best Practices - Pass: {checker_report.passed}, Fail: {checker_report.failed}")


if __name__ == "__main__":
    asyncio.run(main())
