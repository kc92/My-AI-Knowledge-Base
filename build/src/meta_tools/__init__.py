"""
Meta-Tools for AI-driven project analysis and improvement.

Provides tools to:
- Analyze external projects
- Detect existing patterns
- Check best practices
- Recommend improvements
- Generate implementation code
"""

from build.src.meta_tools.project_analyzer import (
    ProjectAnalyzer,
    ProjectAnalysisReport,
    PatternDetectionResult,
    TechStackInfo,
    ProjectStructureInfo
)

from build.src.meta_tools.best_practices_checker import (
    BestPracticesChecker,
    CheckerReport,
    CheckResult,
    CheckStatus
)

from build.src.meta_tools.pattern_matcher import (
    PatternMatcher,
    ProjectImprovementReport,
    ImprovementPlan
)

__all__ = [
    # Project Analyzer
    'ProjectAnalyzer',
    'ProjectAnalysisReport',
    'PatternDetectionResult',
    'TechStackInfo',
    'ProjectStructureInfo',

    # Best Practices Checker
    'BestPracticesChecker',
    'CheckerReport',
    'CheckResult',
    'CheckStatus',

    # Pattern Matcher
    'PatternMatcher',
    'ProjectImprovementReport',
    'ImprovementPlan',
]
