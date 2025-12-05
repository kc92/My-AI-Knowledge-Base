"""
Metadata Enricher for adding YAML frontmatter to markdown documentation.

Analyzes document content to infer metadata including:
- Category and pattern type
- Portability level (universal/framework_specific/project_specific/conditional)
- Applicability (project types, tech stack, maturity level)
- Reusability markers and customization points
- Related patterns and dependencies
"""

from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml
from pydantic import BaseModel, Field

from build.src.parser import MarkdownParser, ParsedDocument


# =============================================================================
# Data Models
# =============================================================================


class ApplicabilityMetadata(BaseModel):
    """Metadata about pattern applicability."""

    project_types: List[str] = Field(default_factory=list)
    tech_stack: List[str] = Field(default_factory=list)
    maturity_level: str = "intermediate"
    use_cases: List[str] = Field(default_factory=list)


class ReusabilityMetadata(BaseModel):
    """Metadata about pattern reusability."""

    universal: bool = False
    conditional: List[str] = Field(default_factory=list)
    customization_points: List[str] = Field(default_factory=list)


class DocumentFrontmatter(BaseModel):
    """Complete frontmatter metadata for a document."""

    id: str
    title: str
    category: str
    pattern_type: Optional[str] = None
    portability: str = "universal"

    applicability: ApplicabilityMetadata = Field(default_factory=ApplicabilityMetadata)
    reusability: ReusabilityMetadata = Field(default_factory=ReusabilityMetadata)

    implementation_complexity: str = "medium"
    best_for: List[str] = Field(default_factory=list)

    dependencies: List[str] = Field(default_factory=list)
    related_patterns: List[str] = Field(default_factory=list)
    anti_patterns: List[str] = Field(default_factory=list)

    code_template_id: Optional[str] = None
    decision_framework: Optional[str] = None

    tags: List[str] = Field(default_factory=list)
    last_updated: str = Field(default_factory=lambda: datetime.now().isoformat())


# =============================================================================
# Content Analyzers
# =============================================================================


class ContentAnalyzer:
    """Analyze document content to extract metadata."""

    # Category patterns
    CATEGORY_PATTERNS = {
        'agentic_pattern': [
            r'\bpattern\b',
            r'\bagentic\b',
            r'\bworkflow\b',
            r'when to use',
            r'pros and cons',
        ],
        'comprehensive_guide': [
            r'\bguide\b',
            r'\bimplementation\b',
            r'\barchitecture\b',
            r'step-by-step',
        ],
        'tool_specific': [
            r'\bClaude\b',
            r'\bAntigravity\b',
            r'\bMCP\b',
            r'\bLangGraph\b',
        ],
        'meta_analysis': [
            r'\bgaps?\b',
            r'\banalysis\b',
            r'\bsummary\b',
            r'\btranscript\b',
        ],
        'project_implementation': [
            r'\bmodule\b',
            r'\bparser\b',
            r'\btransformer\b',
            r'\bproject overview\b',
        ],
    }

    # Portability indicators
    UNIVERSAL_INDICATORS = [
        r'applies to any',
        r'universal',
        r'framework.?agnostic',
        r'can be used with',
    ]

    PROJECT_SPECIFIC_INDICATORS = [
        r'this project',
        r'our implementation',
        r'AI Framework Builder',
        r'specific to this',
    ]

    # Tech stack patterns
    TECH_STACK_PATTERNS = {
        'langchain': r'\bLangChain\b',
        'langgraph': r'\bLangGraph\b',
        'pydantic': r'\bPydantic\b',
        'pydantic_ai': r'\bPydantic AI\b',
        'crewai': r'\bCrewAI\b',
        'autogen': r'\bAutoGen\b',
        'openai': r'\bOpenAI\b',
        'anthropic': r'\bAnthropic\b|\bClaude\b',
        'python': r'\bPython\b',
        'typescript': r'\bTypeScript\b',
        'fastapi': r'\bFastAPI\b',
        'rag': r'\bRAG\b|\bRetrieval Augmented',
        'vector_db': r'\bvector database\b|\bPinecone\b|\bQdrant\b|\bWeaviate\b',
    }

    def __init__(self):
        self.parser = MarkdownParser()

    def analyze_category(self, doc: ParsedDocument) -> str:
        """Determine document category from content."""
        content_lower = doc.raw_content.lower()

        scores = {}
        for category, patterns in self.CATEGORY_PATTERNS.items():
            score = sum(
                len(re.findall(pattern, content_lower, re.IGNORECASE))
                for pattern in patterns
            )
            scores[category] = score

        if max(scores.values()) == 0:
            return 'general'

        return max(scores, key=scores.get)

    def analyze_portability(self, doc: ParsedDocument) -> str:
        """Determine portability level."""
        content_lower = doc.raw_content.lower()

        # Check for universal indicators
        universal_score = sum(
            len(re.findall(pattern, content_lower, re.IGNORECASE))
            for pattern in self.UNIVERSAL_INDICATORS
        )

        # Check for project-specific indicators
        project_specific_score = sum(
            len(re.findall(pattern, content_lower, re.IGNORECASE))
            for pattern in self.PROJECT_SPECIFIC_INDICATORS
        )

        # Check for framework mentions
        framework_mentions = sum(
            1 for tech in ['langchain', 'langgraph', 'crewai', 'autogen']
            if re.search(self.TECH_STACK_PATTERNS.get(tech, ''), doc.raw_content, re.IGNORECASE)
        )

        if project_specific_score > 5:
            return 'project_specific'
        elif framework_mentions > 3:
            return 'framework_specific'
        elif universal_score > 2:
            return 'universal'
        else:
            return 'conditional'

    def extract_tech_stack(self, doc: ParsedDocument) -> List[str]:
        """Extract mentioned technologies from content."""
        found_tech = []
        for tech, pattern in self.TECH_STACK_PATTERNS.items():
            if re.search(pattern, doc.raw_content, re.IGNORECASE):
                found_tech.append(tech)
        return found_tech

    def infer_pattern_type(self, doc: ParsedDocument, category: str) -> Optional[str]:
        """Infer pattern type from content."""
        if category != 'agentic_pattern':
            return None

        content_lower = doc.raw_content.lower()

        type_indicators = {
            'workflow': ['chain', 'pipeline', 'sequence', 'step'],
            'architecture': ['structure', 'architecture', 'design'],
            'integration': ['tool', 'integration', 'protocol'],
            'optimization': ['routing', 'cost', 'performance', 'cache'],
            'safety': ['guardrail', 'safety', 'validation', 'security'],
        }

        scores = {
            ptype: sum(content_lower.count(indicator) for indicator in indicators)
            for ptype, indicators in type_indicators.items()
        }

        if max(scores.values()) == 0:
            return 'workflow'

        return max(scores, key=scores.get)

    def extract_related_patterns(self, doc: ParsedDocument) -> List[str]:
        """Extract related pattern references."""
        content = doc.raw_content

        # Look for explicit "related" sections
        related_section_pattern = r'(?:##\s+Related|See also|Related patterns?)[:\s]+(.*?)(?=##|$)'
        related_matches = re.findall(related_section_pattern, content, re.IGNORECASE | re.DOTALL)

        related = []
        for match in related_matches:
            # Extract pattern names from markdown links
            links = re.findall(r'\[([^\]]+)\]', match)
            related.extend(links)

        # Also look for common pattern names
        pattern_names = [
            'prompt-chaining', 'routing', 'parallelization', 'reflection',
            'tool-use', 'planning', 'multi-agent', 'memory-management',
            'human-in-the-loop', 'rag', 'guardrails'
        ]

        for pattern in pattern_names:
            pattern_variations = [
                pattern,
                pattern.replace('-', ' '),
                pattern.replace('-', '_'),
            ]
            for variation in pattern_variations:
                if re.search(rf'\b{re.escape(variation)}\b', content, re.IGNORECASE):
                    if pattern not in related:
                        related.append(pattern)

        return related[:5]  # Limit to top 5

    def infer_complexity(self, doc: ParsedDocument) -> str:
        """Infer implementation complexity from content."""
        content_lower = doc.raw_content.lower()

        complexity_indicators = {
            'low': ['simple', 'basic', 'straightforward', 'easy'],
            'medium': ['moderate', 'intermediate'],
            'high': ['complex', 'advanced', 'sophisticated', 'challenging'],
        }

        scores = {
            level: sum(content_lower.count(indicator) for indicator in indicators)
            for level, indicators in complexity_indicators.items()
        }

        if max(scores.values()) == 0:
            return 'medium'

        return max(scores, key=scores.get)

    def extract_use_cases(self, doc: ParsedDocument) -> List[str]:
        """Extract use cases or application examples."""
        content = doc.raw_content

        use_cases = []

        # Look for "use case" or "example" sections
        use_case_pattern = r'(?:use case|example|application)[:\s]+([^.\n]+)'
        matches = re.findall(use_case_pattern, content, re.IGNORECASE)
        use_cases.extend(matches[:3])

        # Look for common domain keywords
        domains = [
            'document processing', 'data analysis', 'customer service',
            'content generation', 'research', 'code review', 'data transformation'
        ]

        for domain in domains:
            if re.search(rf'\b{re.escape(domain)}\b', content, re.IGNORECASE):
                use_cases.append(domain)

        return list(set(use_cases))[:5]


# =============================================================================
# Frontmatter Enricher
# =============================================================================


class FrontmatterEnricher:
    """Add YAML frontmatter metadata to markdown documents."""

    def __init__(self):
        self.parser = MarkdownParser()
        self.analyzer = ContentAnalyzer()

    def enrich_file(self, file_path: Path) -> str:
        """
        Add frontmatter to a markdown file.

        Args:
            file_path: Path to markdown file

        Returns:
            Enriched markdown content with frontmatter
        """
        # Parse document
        doc = self.parser.parse_file(str(file_path))

        # Check if frontmatter already exists
        if doc.raw_content.strip().startswith('---'):
            # Already has frontmatter, skip
            return doc.raw_content

        # Generate frontmatter
        frontmatter = self._generate_frontmatter(doc, file_path)

        # Serialize and combine
        frontmatter_yaml = self._serialize_frontmatter(frontmatter)

        return f"{frontmatter_yaml}\n\n{doc.raw_content}"

    def _generate_frontmatter(
        self,
        doc: ParsedDocument,
        file_path: Path
    ) -> DocumentFrontmatter:
        """Generate frontmatter metadata from document analysis."""

        # Generate ID from filename
        doc_id = file_path.stem.lower()

        # Analyze content
        category = self.analyzer.analyze_category(doc)
        portability = self.analyzer.analyze_portability(doc)
        tech_stack = self.analyzer.extract_tech_stack(doc)
        pattern_type = self.analyzer.infer_pattern_type(doc, category)
        complexity = self.analyzer.infer_complexity(doc)
        related = self.analyzer.extract_related_patterns(doc)
        use_cases = self.analyzer.extract_use_cases(doc)

        # Determine project types from content
        project_types = self._infer_project_types(doc)

        # Determine reusability
        is_universal = portability == 'universal'

        # Generate code template ID for patterns
        code_template_id = None
        if category == 'agentic_pattern':
            code_template_id = f"{doc_id}-template"

        return DocumentFrontmatter(
            id=doc_id,
            title=doc.title or file_path.stem.replace('-', ' ').title(),
            category=category,
            pattern_type=pattern_type,
            portability=portability,
            applicability=ApplicabilityMetadata(
                project_types=project_types,
                tech_stack=tech_stack,
                maturity_level=self._infer_maturity(complexity),
                use_cases=use_cases
            ),
            reusability=ReusabilityMetadata(
                universal=is_universal,
                conditional=[] if is_universal else ['depends on project type'],
                customization_points=self._extract_customization_points(doc)
            ),
            implementation_complexity=complexity,
            best_for=use_cases[:3],
            related_patterns=related,
            code_template_id=code_template_id,
            tags=self._generate_tags(doc, category)
        )

    def _infer_project_types(self, doc: ParsedDocument) -> List[str]:
        """Infer applicable project types from content."""
        content_lower = doc.raw_content.lower()

        project_type_keywords = {
            'agent': ['agent', 'autonomous', 'llm'],
            'rag': ['rag', 'retrieval', 'embedding', 'vector'],
            'chatbot': ['chat', 'conversation', 'dialogue'],
            'automation': ['automation', 'workflow', 'pipeline'],
            'analysis': ['analysis', 'analytics', 'data processing'],
        }

        types = []
        for ptype, keywords in project_type_keywords.items():
            if any(keyword in content_lower for keyword in keywords):
                types.append(ptype)

        return types or ['general']

    def _infer_maturity(self, complexity: str) -> str:
        """Map complexity to maturity level."""
        maturity_map = {
            'low': 'beginner',
            'medium': 'intermediate',
            'high': 'advanced'
        }
        return maturity_map.get(complexity, 'intermediate')

    def _extract_customization_points(self, doc: ParsedDocument) -> List[str]:
        """Extract customization points from content."""
        content = doc.raw_content

        customization_patterns = [
            r'(?:customize|configuration|configurable)[:\s]+([^.\n]+)',
            r'(?:TODO|FIXME|CUSTOMIZE)[:\s]+([^.\n]+)',
        ]

        points = []
        for pattern in customization_patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            points.extend(matches)

        return list(set(points))[:5]

    def _generate_tags(self, doc: ParsedDocument, category: str) -> List[str]:
        """Generate tags from document content."""
        tags = [category]

        content_lower = doc.raw_content.lower()

        # Add technology tags
        tech_keywords = [
            'llm', 'rag', 'agent', 'embeddings', 'vector',
            'prompt', 'context', 'memory', 'tools', 'workflow'
        ]

        for keyword in tech_keywords:
            if keyword in content_lower:
                tags.append(keyword)

        return list(set(tags))[:10]

    def _serialize_frontmatter(self, frontmatter: DocumentFrontmatter) -> str:
        """Serialize frontmatter to YAML format."""
        data = frontmatter.model_dump(exclude_none=True)

        # Convert to YAML
        yaml_content = yaml.dump(
            data,
            default_flow_style=False,
            allow_unicode=True,
            sort_keys=False
        )

        return f"---\n{yaml_content}---"


# =============================================================================
# Batch Processing
# =============================================================================


def enrich_directory(
    source_dir: Path,
    output_dir: Optional[Path] = None,
    pattern: str = "*.md"
) -> Dict[str, Any]:
    """
    Enrich all markdown files in a directory.

    Args:
        source_dir: Directory containing markdown files
        output_dir: Directory to write enriched files (default: same as source)
        pattern: Glob pattern for markdown files

    Returns:
        Summary of enrichment process
    """
    enricher = FrontmatterEnricher()

    source_dir = Path(source_dir)
    output_dir = Path(output_dir) if output_dir else source_dir

    files = list(source_dir.glob(pattern))
    enriched_count = 0
    skipped_count = 0
    errors = []

    for file_path in files:
        try:
            enriched_content = enricher.enrich_file(file_path)

            # Determine output path
            output_path = output_dir / file_path.name

            # Write enriched content
            output_path.write_text(enriched_content, encoding='utf-8')

            if enriched_content != file_path.read_text(encoding='utf-8'):
                enriched_count += 1
            else:
                skipped_count += 1

        except Exception as e:
            errors.append({"file": str(file_path), "error": str(e)})

    return {
        "total_files": len(files),
        "enriched": enriched_count,
        "skipped": skipped_count,
        "errors": errors
    }
