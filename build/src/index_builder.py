"""
Index Builder for creating centralized registries and cross-reference maps.

Builds:
- Concept registry: All concepts mentioned across documents
- Pattern registry: Catalog of all patterns
- Cross-reference map: Document relationships and dependencies
- Master index: Complete document metadata
"""

from __future__ import annotations

import json
import re
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Set

import yaml
from pydantic import BaseModel, Field

from build.src.parser import MarkdownParser, ParsedDocument
from build.src.transformer import TransformedGuide


# =============================================================================
# Data Models
# =============================================================================


class ConceptDefinition(BaseModel):
    """Definition of a concept extracted from documentation."""

    name: str
    definition: str
    canonical_source: str
    all_mentions: List[Dict[str, str]] = Field(default_factory=list)
    related_concepts: List[str] = Field(default_factory=list)
    use_cases: List[str] = Field(default_factory=list)
    category: str = "general"


class PatternEntry(BaseModel):
    """Entry in the pattern registry."""

    id: str
    name: str
    file: str
    type: str
    complexity: str
    portability: str
    template_id: Optional[str] = None
    framework_variants: List[str] = Field(default_factory=list)


class CrossReference(BaseModel):
    """Cross-reference information for a document."""

    document_id: str
    references: List[str] = Field(default_factory=list)
    referenced_by: List[str] = Field(default_factory=list)
    implements: List[str] = Field(default_factory=list)
    part_of: List[str] = Field(default_factory=list)
    depends_on: List[str] = Field(default_factory=list)


# =============================================================================
# Concept Extractor
# =============================================================================


class ConceptExtractor:
    """Extract concepts from documentation."""

    # Common concept patterns to look for
    CONCEPT_PATTERNS = [
        # Markdown definitions
        r'\*\*([A-Z][a-zA-Z\s]+)\*\*:\s*([^.\n]+)',
        # Heading-based definitions
        r'###\s+([A-Z][a-zA-Z\s]+)\n\n([^#\n]+)',
        # Bold terms
        r'\*\*([a-zA-Z\-]+)\*\*',
    ]

    def __init__(self):
        self.parser = MarkdownParser()

    def extract_concepts(self, doc: ParsedDocument, file_path: Path) -> List[ConceptDefinition]:
        """Extract concept definitions from a document."""
        concepts = []
        content = doc.raw_content

        # Extract from structured definitions
        for pattern in self.CONCEPT_PATTERNS:
            matches = re.findall(pattern, content, re.MULTILINE)
            for match in matches:
                if isinstance(match, tuple):
                    name, definition = match[0], match[1] if len(match) > 1 else ""
                else:
                    name, definition = match, ""

                # Clean up
                name = name.strip()
                definition = definition.strip()

                if len(name) > 3 and len(name) < 50:  # Reasonable concept name length
                    concepts.append(
                        ConceptDefinition(
                            name=name,
                            definition=definition[:200] if definition else "",
                            canonical_source=file_path.stem,
                            category=self._categorize_concept(name, definition)
                        )
                    )

        return concepts

    def _categorize_concept(self, name: str, definition: str) -> str:
        """Categorize a concept based on its name and definition."""
        text = (name + " " + definition).lower()

        categories = {
            'pattern': ['pattern', 'workflow', 'architecture'],
            'tool': ['tool', 'framework', 'library', 'sdk'],
            'technique': ['technique', 'method', 'approach', 'strategy'],
            'metric': ['metric', 'measurement', 'score', 'evaluation'],
            'component': ['component', 'module', 'layer', 'system'],
        }

        for category, keywords in categories.items():
            if any(keyword in text for keyword in keywords):
                return category

        return 'general'

    def find_concept_mentions(
        self,
        concept_name: str,
        documents: List[tuple[Path, ParsedDocument]]
    ) -> List[Dict[str, str]]:
        """Find all mentions of a concept across documents."""
        mentions = []

        for file_path, doc in documents:
            content = doc.raw_content.lower()
            concept_lower = concept_name.lower()

            if concept_lower in content:
                # Find context around mention
                pattern = rf'.{{0,100}}{re.escape(concept_lower)}.{{0,100}}'
                matches = re.findall(pattern, content, re.IGNORECASE)

                for match in matches[:3]:  # Limit to 3 per document
                    mentions.append({
                        'guide_id': file_path.stem,
                        'context': match.strip()
                    })

        return mentions


# =============================================================================
# Link Analyzer
# =============================================================================


class LinkAnalyzer:
    """Analyze links and references between documents."""

    def extract_internal_links(self, doc: ParsedDocument) -> List[str]:
        """Extract internal document references."""
        content = doc.raw_content

        links = []

        # Markdown links
        md_link_pattern = r'\[([^\]]+)\]\(([^)]+)\)'
        for match in re.findall(md_link_pattern, content):
            link_text, link_url = match

            # Check if it's an internal link (not http/https)
            if not link_url.startswith(('http://', 'https://')):
                # Extract document ID from link
                if '.md' in link_url:
                    doc_id = Path(link_url).stem
                    links.append(doc_id)

        # File references
        file_ref_pattern = r'(?:see|refer to|described in)\s+`?([a-z0-9-]+\.md)`?'
        file_refs = re.findall(file_ref_pattern, content, re.IGNORECASE)
        links.extend([Path(ref).stem for ref in file_refs])

        # Numbered file references (like "file 22")
        numbered_pattern = r'(?:file|document)\s+(\d+)'
        numbered = re.findall(numbered_pattern, content, re.IGNORECASE)
        links.extend([f"{num:02d}" for num in map(int, numbered)])

        return list(set(links))

    def extract_dependencies(self, frontmatter: Dict[str, Any]) -> List[str]:
        """Extract dependencies from frontmatter."""
        return frontmatter.get('dependencies', [])

    def extract_related(self, frontmatter: Dict[str, Any]) -> List[str]:
        """Extract related documents from frontmatter."""
        return frontmatter.get('related_patterns', [])


# =============================================================================
# Index Builder
# =============================================================================


class IndexBuilder:
    """Build centralized indexes and registries."""

    def __init__(self):
        self.parser = MarkdownParser()
        self.concept_extractor = ConceptExtractor()
        self.link_analyzer = LinkAnalyzer()

    def build_complete_index(
        self,
        docs_dir: Path,
        output_dir: Path,
        pattern: str = "*.md"
    ) -> Dict[str, Any]:
        """
        Build complete index including concepts, patterns, and cross-references.

        Args:
            docs_dir: Directory containing markdown documentation
            output_dir: Directory to write index files
            pattern: Glob pattern for markdown files

        Returns:
            Summary of index building
        """
        # Ensure output directories exist
        registry_dir = output_dir / "registry"
        registry_dir.mkdir(parents=True, exist_ok=True)

        # Load all documents
        documents = self._load_documents(docs_dir, pattern)

        # Build concept registry
        concept_registry = self._build_concept_registry(documents)

        # Build pattern registry
        pattern_registry = self._build_pattern_registry(documents)

        # Build cross-reference map
        cross_reference_map = self._build_cross_reference_map(documents)

        # Build master index
        master_index = self._build_master_index(documents)

        # Save all registries
        self._save_registry(registry_dir / "concept-registry.json", concept_registry)
        self._save_registry(registry_dir / "pattern-registry.json", pattern_registry)
        self._save_registry(registry_dir / "cross-reference-map.json", cross_reference_map)
        self._save_registry(registry_dir / "master-index.json", master_index)

        return {
            "total_documents": len(documents),
            "total_concepts": len(concept_registry.get("concepts", {})),
            "total_patterns": len(pattern_registry.get("patterns", [])),
            "cross_references": len(cross_reference_map),
            "output_dir": str(registry_dir)
        }

    def _load_documents(
        self,
        docs_dir: Path,
        pattern: str
    ) -> List[tuple[Path, ParsedDocument, Dict[str, Any]]]:
        """Load all documents with their frontmatter."""
        documents = []

        for file_path in docs_dir.glob(pattern):
            try:
                # Read file content
                content = file_path.read_text(encoding='utf-8')

                # Extract frontmatter if present
                frontmatter = {}
                if content.strip().startswith('---'):
                    parts = content.split('---', 2)
                    if len(parts) >= 3:
                        frontmatter = yaml.safe_load(parts[1])
                        content = parts[2]

                # Parse document
                doc = self.parser.parse_content(content, source_file=file_path.name)
                doc.title = doc.title or file_path.stem.replace('-', ' ').title()

                documents.append((file_path, doc, frontmatter))

            except Exception as e:
                print(f"Error loading {file_path}: {e}")

        return documents

    def _build_concept_registry(
        self,
        documents: List[tuple[Path, ParsedDocument, Dict[str, Any]]]
    ) -> Dict[str, Any]:
        """Build concept registry from all documents."""
        concepts_map = {}

        # Extract concepts from each document
        for file_path, doc, frontmatter in documents:
            concepts = self.concept_extractor.extract_concepts(doc, file_path)

            for concept in concepts:
                concept_key = concept.name.lower()

                if concept_key not in concepts_map:
                    concepts_map[concept_key] = concept.model_dump()
                else:
                    # Add mention to existing concept
                    concepts_map[concept_key]['all_mentions'].extend(
                        concept.all_mentions
                    )

        # Find related concepts based on co-occurrence
        self._link_related_concepts(concepts_map, documents)

        return {
            "concepts": concepts_map,
            "total": len(concepts_map),
            "categories": self._categorize_concepts(concepts_map)
        }

    def _link_related_concepts(
        self,
        concepts_map: Dict[str, Any],
        documents: List[tuple[Path, ParsedDocument, Dict[str, Any]]]
    ) -> None:
        """Link related concepts based on co-occurrence."""
        # Build co-occurrence matrix
        co_occurrence = defaultdict(lambda: defaultdict(int))

        for file_path, doc, _ in documents:
            content_lower = doc.raw_content.lower()
            concepts_in_doc = [
                concept_key
                for concept_key in concepts_map.keys()
                if concept_key in content_lower
            ]

            # Count co-occurrences
            for i, concept1 in enumerate(concepts_in_doc):
                for concept2 in concepts_in_doc[i + 1:]:
                    co_occurrence[concept1][concept2] += 1
                    co_occurrence[concept2][concept1] += 1

        # Add top related concepts to each concept
        for concept_key in concepts_map:
            related = sorted(
                co_occurrence[concept_key].items(),
                key=lambda x: x[1],
                reverse=True
            )
            concepts_map[concept_key]['related_concepts'] = [
                concept for concept, _ in related[:5]
            ]

    def _categorize_concepts(self, concepts_map: Dict[str, Any]) -> Dict[str, int]:
        """Categorize concepts by type."""
        categories = defaultdict(int)

        for concept in concepts_map.values():
            categories[concept['category']] += 1

        return dict(categories)

    def _build_pattern_registry(
        self,
        documents: List[tuple[Path, ParsedDocument, Dict[str, Any]]]
    ) -> Dict[str, Any]:
        """Build pattern registry from documents."""
        patterns = []

        for file_path, doc, frontmatter in documents:
            if frontmatter.get('category') == 'agentic_pattern':
                pattern = PatternEntry(
                    id=frontmatter.get('id', file_path.stem),
                    name=frontmatter.get('title', doc.title),
                    file=file_path.name,
                    type=frontmatter.get('pattern_type', 'workflow'),
                    complexity=frontmatter.get('implementation_complexity', 'medium'),
                    portability=frontmatter.get('portability', 'universal'),
                    template_id=frontmatter.get('code_template_id'),
                    framework_variants=['langchain', 'langgraph', 'pydantic_ai', 'crewai']
                )
                patterns.append(pattern.model_dump())

        return {
            "patterns": patterns,
            "total": len(patterns),
            "by_type": self._group_by_key(patterns, 'type'),
            "by_complexity": self._group_by_key(patterns, 'complexity')
        }

    def _build_cross_reference_map(
        self,
        documents: List[tuple[Path, ParsedDocument, Dict[str, Any]]]
    ) -> Dict[str, Any]:
        """Build cross-reference map showing document relationships."""
        cross_refs = {}

        # Build initial references
        for file_path, doc, frontmatter in documents:
            doc_id = frontmatter.get('id', file_path.stem)

            # Extract links
            links = self.link_analyzer.extract_internal_links(doc)
            dependencies = self.link_analyzer.extract_dependencies(frontmatter)
            related = self.link_analyzer.extract_related(frontmatter)

            cross_refs[doc_id] = CrossReference(
                document_id=doc_id,
                references=links,
                depends_on=dependencies,
                part_of=self._infer_collection(frontmatter)
            ).model_dump()

        # Build reverse references (referenced_by)
        for doc_id, refs in cross_refs.items():
            for referenced_id in refs['references']:
                if referenced_id in cross_refs:
                    cross_refs[referenced_id]['referenced_by'].append(doc_id)

        return cross_refs

    def _infer_collection(self, frontmatter: Dict[str, Any]) -> List[str]:
        """Infer what collection a document belongs to."""
        collections = []

        category = frontmatter.get('category', '')
        if category == 'agentic_pattern':
            collections.append('agentic_patterns_collection')

        if 'guide' in frontmatter.get('title', '').lower():
            collections.append('guides_collection')

        return collections

    def _build_master_index(
        self,
        documents: List[tuple[Path, ParsedDocument, Dict[str, Any]]]
    ) -> Dict[str, Any]:
        """Build master index of all documents."""
        index = {
            "documents": {},
            "by_category": defaultdict(list),
            "by_portability": defaultdict(list),
            "by_complexity": defaultdict(list)
        }

        for file_path, doc, frontmatter in documents:
            doc_id = frontmatter.get('id', file_path.stem)

            doc_entry = {
                "id": doc_id,
                "file": file_path.name,
                "title": frontmatter.get('title', doc.title),
                "category": frontmatter.get('category', 'general'),
                "portability": frontmatter.get('portability', 'universal'),
                "complexity": frontmatter.get('implementation_complexity', 'medium'),
                "tags": frontmatter.get('tags', []),
                "last_updated": frontmatter.get('last_updated', '')
            }

            index["documents"][doc_id] = doc_entry
            index["by_category"][doc_entry["category"]].append(doc_id)
            index["by_portability"][doc_entry["portability"]].append(doc_id)
            index["by_complexity"][doc_entry["complexity"]].append(doc_id)

        # Convert defaultdicts to regular dicts
        index["by_category"] = dict(index["by_category"])
        index["by_portability"] = dict(index["by_portability"])
        index["by_complexity"] = dict(index["by_complexity"])

        return index

    def _group_by_key(self, items: List[Dict], key: str) -> Dict[str, int]:
        """Group items by a key and count."""
        groups = defaultdict(int)
        for item in items:
            groups[item.get(key, 'unknown')] += 1
        return dict(groups)

    def _save_registry(self, file_path: Path, data: Dict[str, Any]) -> None:
        """Save registry to JSON file."""
        file_path.write_text(
            json.dumps(data, indent=2, ensure_ascii=False),
            encoding='utf-8'
        )
