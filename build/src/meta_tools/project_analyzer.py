"""
Project Analyzer for analyzing external projects and identifying improvement opportunities.

Capabilities:
1. Discover project structure and tech stack
2. Detect existing patterns
3. Identify missing patterns
4. Run best practices checks
5. Generate recommendations
6. Create implementation plan
"""

from __future__ import annotations

import ast
import json
import re
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Set

import yaml
from pydantic import BaseModel, Field


# =============================================================================
# Data Models
# =============================================================================


class TechStackInfo(BaseModel):
    """Information about project's technology stack."""

    languages: List[str] = Field(default_factory=list)
    frameworks: List[str] = Field(default_factory=list)
    libraries: List[str] = Field(default_factory=list)
    detected_framework: Optional[str] = None  # Primary AI framework


class PatternDetectionResult(BaseModel):
    """Result of pattern detection."""

    pattern_id: str
    pattern_name: str
    detected: bool
    confidence: float  # 0.0 to 1.0
    evidence: List[str] = Field(default_factory=list)
    files_with_pattern: List[str] = Field(default_factory=list)


class ProjectStructureInfo(BaseModel):
    """Information about project structure."""

    total_files: int = 0
    python_files: int = 0
    config_files: int = 0
    test_files: int = 0
    has_dockerfile: bool = False
    has_cicd: bool = False
    has_tests: bool = False
    main_directories: List[str] = Field(default_factory=list)


class ProjectAnalysisReport(BaseModel):
    """Complete project analysis report."""

    project_path: Path
    project_type: str = "general"  # agent, rag, chatbot, automation, analysis
    structure: ProjectStructureInfo = Field(default_factory=ProjectStructureInfo)
    tech_stack: TechStackInfo = Field(default_factory=TechStackInfo)
    detected_patterns: List[PatternDetectionResult] = Field(default_factory=list)
    missing_patterns: List[str] = Field(default_factory=list)
    best_practices_issues: List[Dict[str, Any]] = Field(default_factory=list)
    recommendations: List[Dict[str, Any]] = Field(default_factory=list)
    overall_score: float = 0.0  # 0.0 to 100.0


# =============================================================================
# Pattern Detector
# =============================================================================


class PatternDetector:
    """Detect patterns in code using signature matching."""

    def __init__(self, signatures_dir: Path):
        """
        Initialize pattern detector.

        Args:
            signatures_dir: Directory containing pattern signature YAML files
        """
        self.signatures_dir = signatures_dir
        self.signatures = self._load_signatures()

    def _load_signatures(self) -> Dict[str, Dict]:
        """Load all pattern signatures."""
        signatures = {}

        if not self.signatures_dir.exists():
            return signatures

        for sig_file in self.signatures_dir.glob("*.yaml"):
            try:
                with open(sig_file, encoding='utf-8') as f:
                    sig_data = yaml.safe_load(f)
                    pattern_id = sig_data.get('pattern_id')
                    if pattern_id:
                        signatures[pattern_id] = sig_data
            except Exception as e:
                print(f"Error loading signature {sig_file}: {e}")

        return signatures

    def detect_pattern(
        self,
        pattern_id: str,
        project_files: List[Path],
        code_samples: Dict[Path, str]
    ) -> PatternDetectionResult:
        """
        Detect if a pattern exists in the project.

        Args:
            pattern_id: ID of pattern to detect
            project_files: List of project file paths
            code_samples: Dictionary mapping file paths to their content

        Returns:
            PatternDetectionResult with detection details
        """
        if pattern_id not in self.signatures:
            return PatternDetectionResult(
                pattern_id=pattern_id,
                pattern_name=pattern_id,
                detected=False,
                confidence=0.0
            )

        signature = self.signatures[pattern_id]
        detection_rules = signature.get('detection_rules', {})
        thresholds = signature.get('thresholds', {})

        evidence = []
        files_with_pattern = []
        match_count = 0

        # Check imports
        imports_to_check = detection_rules.get('imports', [])
        for file_path, content in code_samples.items():
            for imp in imports_to_check:
                if re.search(rf'\bimport\s+{re.escape(imp)}\b|\bfrom\s+{re.escape(imp)}\b', content):
                    match_count += 1
                    evidence.append(f"Import: {imp} in {file_path.name}")
                    if file_path not in files_with_pattern:
                        files_with_pattern.append(str(file_path))

        # Check class patterns
        class_patterns = detection_rules.get('class_patterns', [])
        for file_path, content in code_samples.items():
            for pattern_def in class_patterns:
                if isinstance(pattern_def, dict):
                    pattern = pattern_def.get('regex', '')
                    desc = pattern_def.get('description', '')
                else:
                    pattern = pattern_def
                    desc = pattern

                if re.search(pattern, content):
                    match_count += 1
                    evidence.append(f"Class pattern: {desc} in {file_path.name}")
                    if file_path not in files_with_pattern:
                        files_with_pattern.append(str(file_path))

        # Check function patterns
        function_patterns = detection_rules.get('function_patterns', [])
        for file_path, content in code_samples.items():
            for pattern_def in function_patterns:
                if isinstance(pattern_def, dict):
                    pattern = pattern_def.get('regex', '')
                    desc = pattern_def.get('description', '')
                else:
                    pattern = pattern_def
                    desc = pattern

                if re.search(pattern, content):
                    match_count += 1
                    evidence.append(f"Function pattern: {desc} in {file_path.name}")
                    if file_path not in files_with_pattern:
                        files_with_pattern.append(str(file_path))

        # Check architectural markers
        arch_markers = detection_rules.get('architectural_markers', [])
        for file_path, content in code_samples.items():
            for marker_def in arch_markers:
                if isinstance(marker_def, dict):
                    pattern = marker_def.get('pattern', '')
                    desc = marker_def.get('description', '')
                else:
                    pattern = marker_def
                    desc = pattern

                if re.search(pattern, content, re.IGNORECASE):
                    match_count += 1
                    evidence.append(f"Architectural: {desc} in {file_path.name}")
                    if file_path not in files_with_pattern:
                        files_with_pattern.append(str(file_path))

        # Determine confidence based on match count
        high_threshold = thresholds.get('high_confidence', 6)
        medium_threshold = thresholds.get('medium_confidence', 4)
        low_threshold = thresholds.get('low_confidence', 2)

        if match_count >= high_threshold:
            confidence = 0.9
            detected = True
        elif match_count >= medium_threshold:
            confidence = 0.7
            detected = True
        elif match_count >= low_threshold:
            confidence = 0.5
            detected = True
        else:
            confidence = min(match_count * 0.2, 0.4)
            detected = False

        return PatternDetectionResult(
            pattern_id=pattern_id,
            pattern_name=signature.get('pattern_name', pattern_id),
            detected=detected,
            confidence=confidence,
            evidence=evidence[:10],  # Limit evidence to top 10
            files_with_pattern=files_with_pattern[:10]
        )


# =============================================================================
# Tech Stack Analyzer
# =============================================================================


class TechStackAnalyzer:
    """Analyze project's technology stack."""

    FRAMEWORK_INDICATORS = {
        'langchain': ['langchain', 'from langchain'],
        'langgraph': ['langgraph', 'from langgraph'],
        'crewai': ['crewai', 'from crewai'],
        'autogen': ['autogen', 'from autogen'],
        'pydantic_ai': ['pydantic_ai', 'from pydantic_ai'],
        'fastapi': ['fastapi', 'from fastapi'],
        'flask': ['flask', 'from flask'],
        'django': ['django', 'from django'],
    }

    LIBRARY_INDICATORS = {
        'openai': ['openai', 'from openai'],
        'anthropic': ['anthropic', 'from anthropic'],
        'chromadb': ['chromadb', 'import chromadb'],
        'pinecone': ['pinecone', 'import pinecone'],
        'redis': ['redis', 'import redis'],
        'celery': ['celery', 'from celery'],
    }

    def analyze(self, project_files: List[Path], code_samples: Dict[Path, str]) -> TechStackInfo:
        """Analyze technology stack from code."""
        tech_stack = TechStackInfo()

        # Detect languages
        languages = set()
        for file_path in project_files:
            suffix = file_path.suffix.lower()
            if suffix == '.py':
                languages.add('python')
            elif suffix in ['.js', '.jsx']:
                languages.add('javascript')
            elif suffix in ['.ts', '.tsx']:
                languages.add('typescript')

        tech_stack.languages = sorted(list(languages))

        # Detect frameworks and libraries
        all_content = '\n'.join(code_samples.values())

        detected_frameworks = []
        for framework, indicators in self.FRAMEWORK_INDICATORS.items():
            if any(ind in all_content for ind in indicators):
                detected_frameworks.append(framework)

        detected_libraries = []
        for library, indicators in self.LIBRARY_INDICATORS.items():
            if any(ind in all_content for ind in indicators):
                detected_libraries.append(library)

        tech_stack.frameworks = detected_frameworks
        tech_stack.libraries = detected_libraries

        # Determine primary AI framework
        ai_frameworks = ['langchain', 'langgraph', 'crewai', 'autogen', 'pydantic_ai']
        for fw in ai_frameworks:
            if fw in detected_frameworks:
                tech_stack.detected_framework = fw
                break

        return tech_stack


# =============================================================================
# Project Analyzer
# =============================================================================


class ProjectAnalyzer:
    """Main class for analyzing external projects."""

    def __init__(
        self,
        signatures_dir: Optional[Path] = None,
        checklists_dir: Optional[Path] = None
    ):
        """
        Initialize project analyzer.

        Args:
            signatures_dir: Directory with pattern signatures
            checklists_dir: Directory with best practices checklists
        """
        self.signatures_dir = signatures_dir or Path("data/pattern-signatures")
        self.checklists_dir = checklists_dir or Path("data/checklists")

        self.pattern_detector = PatternDetector(self.signatures_dir)
        self.tech_stack_analyzer = TechStackAnalyzer()

    async def analyze_project(self, project_path: Path) -> ProjectAnalysisReport:
        """
        Analyze a project comprehensively.

        Args:
            project_path: Path to project directory

        Returns:
            Complete ProjectAnalysisReport
        """
        report = ProjectAnalysisReport(project_path=project_path)

        # Step 1: Analyze project structure
        report.structure = self._analyze_structure(project_path)

        # Step 2: Collect code samples
        code_samples = self._collect_code_samples(project_path)
        python_files = [f for f in code_samples.keys()]

        # Step 3: Analyze tech stack
        report.tech_stack = self.tech_stack_analyzer.analyze(python_files, code_samples)

        # Step 4: Infer project type
        report.project_type = self._infer_project_type(report.tech_stack, code_samples)

        # Step 5: Detect patterns
        report.detected_patterns = self._detect_patterns(python_files, code_samples)

        # Step 6: Identify missing patterns
        report.missing_patterns = self._identify_missing_patterns(
            report.detected_patterns,
            report.project_type
        )

        # Step 7: Calculate overall score
        report.overall_score = self._calculate_score(report)

        # Step 8: Generate recommendations
        report.recommendations = self._generate_recommendations(report)

        return report

    def _analyze_structure(self, project_path: Path) -> ProjectStructureInfo:
        """Analyze project structure."""
        structure = ProjectStructureInfo()

        # Count files
        all_files = list(project_path.rglob("*"))
        structure.total_files = len([f for f in all_files if f.is_file()])

        python_files = list(project_path.rglob("*.py"))
        structure.python_files = len(python_files)

        test_files = [f for f in python_files if 'test' in f.name.lower()]
        structure.test_files = len(test_files)
        structure.has_tests = len(test_files) > 0

        # Check for specific files
        structure.has_dockerfile = (project_path / "Dockerfile").exists()
        structure.has_cicd = (
            (project_path / ".github" / "workflows").exists() or
            (project_path / ".gitlab-ci.yml").exists() or
            (project_path / "Jenkinsfile").exists()
        )

        # Get main directories
        dirs = [d.name for d in project_path.iterdir() if d.is_dir() and not d.name.startswith('.')]
        structure.main_directories = sorted(dirs[:10])

        return structure

    def _collect_code_samples(self, project_path: Path, max_files: int = 50) -> Dict[Path, str]:
        """Collect code samples for analysis."""
        code_samples = {}

        python_files = list(project_path.rglob("*.py"))

        # Prioritize certain files
        priority_files = []
        regular_files = []

        for file_path in python_files:
            # Skip test files and migrations
            if 'test' in file_path.name.lower() or 'migration' in str(file_path).lower():
                continue

            # Prioritize main, app, agent, chain files
            if any(keyword in file_path.name.lower() for keyword in ['main', 'app', 'agent', 'chain', 'router']):
                priority_files.append(file_path)
            else:
                regular_files.append(file_path)

        # Collect samples
        files_to_analyze = priority_files[:max_files // 2] + regular_files[:max_files // 2]

        for file_path in files_to_analyze[:max_files]:
            try:
                content = file_path.read_text(encoding='utf-8')
                code_samples[file_path] = content
            except Exception:
                continue

        return code_samples

    def _infer_project_type(self, tech_stack: TechStackInfo, code_samples: Dict[Path, str]) -> str:
        """Infer project type from tech stack and code."""
        all_content = '\n'.join(code_samples.values()).lower()

        # Check for specific indicators
        if 'retrieval' in all_content or 'vectorstore' in all_content or 'embeddings' in all_content:
            return 'rag'
        elif 'agent' in all_content and 'tool' in all_content:
            return 'agent'
        elif 'chat' in all_content or 'conversation' in all_content:
            return 'chatbot'
        elif 'pipeline' in all_content or 'workflow' in all_content:
            return 'automation'
        elif 'analysis' in all_content or 'analytics' in all_content:
            return 'analysis'

        return 'general'

    def _detect_patterns(
        self,
        python_files: List[Path],
        code_samples: Dict[Path, str]
    ) -> List[PatternDetectionResult]:
        """Detect all patterns."""
        results = []

        for pattern_id in self.pattern_detector.signatures.keys():
            result = self.pattern_detector.detect_pattern(pattern_id, python_files, code_samples)
            results.append(result)

        # Sort by confidence
        results.sort(key=lambda x: x.confidence, reverse=True)

        return results

    def _identify_missing_patterns(
        self,
        detected_patterns: List[PatternDetectionResult],
        project_type: str
    ) -> List[str]:
        """Identify patterns that should exist but don't."""
        missing = []

        detected_ids = {p.pattern_id for p in detected_patterns if p.detected}

        # Recommended patterns by project type
        recommendations_by_type = {
            'rag': ['34-retrieval-rag', '39-guardrails-safety'],
            'agent': ['26-tool-use', '39-guardrails-safety'],
            'chatbot': ['23-routing', '39-guardrails-safety', '29-memory-management'],
            'automation': ['22-prompt-chaining', '32-exception-handling-recovery'],
            'general': ['39-guardrails-safety']
        }

        recommended = recommendations_by_type.get(project_type, [])

        for pattern_id in recommended:
            if pattern_id not in detected_ids:
                missing.append(pattern_id)

        return missing

    def _calculate_score(self, report: ProjectAnalysisReport) -> float:
        """Calculate overall project score."""
        score = 50.0  # Base score

        # Patterns detected
        detected_count = sum(1 for p in report.detected_patterns if p.detected)
        score += detected_count * 5  # +5 per pattern

        # Structure bonuses
        if report.structure.has_tests:
            score += 10
        if report.structure.has_dockerfile:
            score += 5
        if report.structure.has_cicd:
            score += 5

        # Tech stack bonus
        if report.tech_stack.detected_framework:
            score += 10

        return min(score, 100.0)

    def _generate_recommendations(self, report: ProjectAnalysisReport) -> List[Dict[str, Any]]:
        """Generate improvement recommendations."""
        recommendations = []

        # Recommend missing patterns
        for pattern_id in report.missing_patterns[:5]:
            pattern_name = pattern_id.replace('-', ' ').title()
            recommendations.append({
                'type': 'pattern',
                'priority': 'high',
                'pattern_id': pattern_id,
                'title': f"Implement {pattern_name}",
                'description': f"This pattern is recommended for {report.project_type} projects",
                'benefit': "Improves reliability, maintainability, and best practices adherence"
            })

        # Recommend infrastructure improvements
        if not report.structure.has_tests:
            recommendations.append({
                'type': 'infrastructure',
                'priority': 'high',
                'title': "Add automated tests",
                'description': "No test files detected",
                'benefit': "Ensures code quality and prevents regressions"
            })

        if not report.structure.has_cicd:
            recommendations.append({
                'type': 'infrastructure',
                'priority': 'medium',
                'title': "Set up CI/CD pipeline",
                'description': "No CI/CD configuration detected",
                'benefit': "Automates testing and deployment"
            })

        return recommendations
