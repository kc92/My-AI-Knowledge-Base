"""
Transformers for converting parsed documents to various formats.

Supports:
- JSON: Structured data format
- YAML: Human-readable configuration format
- JSON-LD: Linked data with semantic context
"""

from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel

from build.src.parser import ChunkData, CodeExample, ParsedDocument, TableData, chunk_document


# =============================================================================
# Output Models
# =============================================================================


class GuideMetadata(BaseModel):
    """Guide metadata for output."""

    id: str
    title: str
    source_file: str
    word_count: int = 0
    char_count: int = 0
    last_modified: str = ""
    version: str = "1.0.0"
    category: str = ""
    difficulty: str = ""
    estimated_read_time: str = ""
    prerequisites: list[str] = []
    tags: list[str] = []


class GuideStructure(BaseModel):
    """Guide structure information."""

    sections: list[dict[str, Any]] = []
    hierarchy: dict[str, Any] = {}
    table_of_contents: list[dict[str, Any]] = []


class GuideContent(BaseModel):
    """Extracted guide content."""

    summary: str = ""
    key_concepts: list[dict[str, Any]] = []
    code_examples: list[dict[str, Any]] = []
    decision_trees: list[dict[str, Any]] = []
    comparison_tables: list[dict[str, Any]] = []
    best_practices: list[dict[str, Any]] = []
    anti_patterns: list[dict[str, Any]] = []
    external_references: list[dict[str, Any]] = []
    internal_links: list[dict[str, Any]] = []


class GuideSemantic(BaseModel):
    """Semantic analysis results."""

    entities: list[dict[str, Any]] = []
    relationships: list[dict[str, Any]] = []
    topics: list[dict[str, Any]] = []


class TransformedGuide(BaseModel):
    """Complete transformed guide output."""

    metadata: GuideMetadata
    structure: GuideStructure
    content: GuideContent
    semantic: GuideSemantic
    chunks: list[dict[str, Any]] = []


# =============================================================================
# Base Transformer
# =============================================================================


class BaseTransformer:
    """Base class for document transformers."""

    # Category inference patterns
    CATEGORY_PATTERNS = {
        "foundation": ["consolidated", "quickstart", "readme"],
        "implementation": ["guide", "implementation"],
        "reference": ["glossary", "changelog"],
        "summary": ["summary"],
        "example": ["example"],
    }

    # Difficulty inference based on content complexity
    DIFFICULTY_KEYWORDS = {
        "beginner": ["introduction", "basic", "getting started", "quickstart"],
        "intermediate": ["implementation", "pattern", "architecture"],
        "advanced": ["optimization", "production", "scaling", "advanced"],
    }

    def __init__(self) -> None:
        """Initialize transformer."""
        pass

    def transform(self, doc: ParsedDocument) -> TransformedGuide:
        """
        Transform parsed document to structured output.

        Args:
            doc: Parsed document

        Returns:
            Transformed guide with all extracted information
        """
        # Generate ID from filename
        guide_id = self._generate_id(doc.source_file)

        # Infer metadata
        category = self._infer_category(doc.source_file, doc.title)
        difficulty = self._infer_difficulty(doc.raw_content)
        read_time = self._calculate_read_time(doc.word_count)
        tags = self._extract_tags(doc)

        # Build metadata
        metadata = GuideMetadata(
            id=guide_id,
            title=doc.title or self._title_from_filename(doc.source_file),
            source_file=doc.source_file,
            word_count=doc.word_count,
            char_count=doc.char_count,
            last_modified=doc.parsed_at,
            category=category,
            difficulty=difficulty,
            estimated_read_time=read_time,
            tags=tags,
        )

        # Build structure
        structure = GuideStructure(
            sections=[s.model_dump() for s in doc.sections],
            hierarchy=doc.hierarchy.model_dump() if doc.hierarchy else {},
            table_of_contents=doc.table_of_contents,
        )

        # Build content
        content = self._build_content(doc, guide_id)

        # Build semantic
        semantic = self._build_semantic(doc)

        # Generate chunks
        chunks = chunk_document(doc)

        return TransformedGuide(
            metadata=metadata,
            structure=structure,
            content=content,
            semantic=semantic,
            chunks=[c.model_dump() for c in chunks],
        )

    def _generate_id(self, filename: str) -> str:
        """Generate guide ID from filename."""
        # Remove extension
        name = Path(filename).stem
        # Convert to lowercase and replace underscores
        name = name.lower().replace("_", "-")
        return name

    def _title_from_filename(self, filename: str) -> str:
        """Generate title from filename."""
        name = Path(filename).stem
        # Replace underscores with spaces
        name = name.replace("_", " ")
        # Title case
        return name.title()

    def _infer_category(self, filename: str, title: str) -> str:
        """Infer guide category from filename and title."""
        text = f"{filename} {title}".lower()
        for category, keywords in self.CATEGORY_PATTERNS.items():
            if any(kw in text for kw in keywords):
                return category
        return "implementation"

    def _infer_difficulty(self, content: str) -> str:
        """Infer difficulty from content."""
        content_lower = content.lower()
        scores = {
            "beginner": 0,
            "intermediate": 0,
            "advanced": 0,
        }

        for difficulty, keywords in self.DIFFICULTY_KEYWORDS.items():
            for kw in keywords:
                scores[difficulty] += content_lower.count(kw)

        # Default to intermediate if no clear winner
        max_score = max(scores.values())
        if max_score == 0:
            return "intermediate"

        for difficulty, score in scores.items():
            if score == max_score:
                return difficulty

        return "intermediate"

    def _calculate_read_time(self, word_count: int, wpm: int = 200) -> str:
        """Calculate estimated read time."""
        minutes = max(1, word_count // wpm)
        return f"{minutes} min"

    def _extract_tags(self, doc: ParsedDocument) -> list[str]:
        """Extract searchable tags from document."""
        tags: set[str] = set()

        # Add from code languages
        for code in doc.code_examples:
            if code.language and code.language != "text":
                tags.add(code.language)

        # Add common technology keywords
        tech_keywords = [
            "rag", "embedding", "llm", "agent", "mcp", "memory",
            "orchestration", "production", "evaluation", "security",
            "prompt", "context", "tool", "function", "api",
        ]
        content_lower = doc.raw_content.lower()
        for kw in tech_keywords:
            if kw in content_lower:
                tags.add(kw)

        return sorted(tags)

    def _build_content(self, doc: ParsedDocument, guide_id: str) -> GuideContent:
        """Build content section from parsed document."""
        content = GuideContent()

        # Extract summary (first paragraph after title)
        if doc.sections:
            for section in doc.sections:
                if section.content:
                    # Get first paragraph
                    paragraphs = section.content.split("\n\n")
                    if paragraphs:
                        content.summary = paragraphs[0][:500]
                        break

        # Transform code examples
        for idx, code in enumerate(doc.code_examples):
            content.code_examples.append({
                "id": f"{guide_id}-{code.id}",
                "language": code.language,
                "code": code.code,
                "purpose": code.purpose,
                "context": code.context,
                "section_id": code.section_id,
                "line_count": code.line_count,
                "imports": code.imports,
                "dependencies": code.dependencies,
            })

        # Transform tables (identify comparison tables and decision trees)
        for table in doc.tables:
            if table.is_comparison:
                content.comparison_tables.append({
                    "id": f"{guide_id}-{table.id}",
                    "title": table.title,
                    "headers": table.headers,
                    "rows": table.rows,
                    "section_id": table.section_id,
                })

        # Transform lists (identify decision trees)
        for lst in doc.lists:
            if lst.is_decision_tree:
                content.decision_trees.append({
                    "id": f"{guide_id}-{lst.id}",
                    "type": "numbered_list" if lst.is_ordered else "bullet_list",
                    "items": lst.items,
                    "section_id": lst.section_id,
                })

        # Transform links
        for link in doc.links:
            if link.is_internal:
                content.internal_links.append({
                    "target": link.target_guide or link.target_anchor,
                    "anchor": link.target_anchor,
                    "text": link.text,
                    "context": link.context,
                })
            else:
                content.external_references.append({
                    "url": link.url,
                    "title": link.text,
                    "domain": self._extract_domain(link.url),
                    "context": link.context,
                })

        # Extract best practices and anti-patterns from blockquotes
        for quote in doc.blockquotes:
            if quote.quote_type in ("tip", "note"):
                # Might be best practice
                if any(kw in quote.content.lower() for kw in ["do:", "should:", "best"]):
                    content.best_practices.append({
                        "id": f"{guide_id}-bp-{len(content.best_practices)}",
                        "description": quote.content,
                        "section_id": quote.section_id,
                    })
            elif quote.quote_type in ("warning", "caution"):
                # Might be anti-pattern
                if any(kw in quote.content.lower() for kw in ["don't:", "avoid:", "never"]):
                    content.anti_patterns.append({
                        "id": f"{guide_id}-ap-{len(content.anti_patterns)}",
                        "description": quote.content,
                        "section_id": quote.section_id,
                    })

        return content

    def _build_semantic(self, doc: ParsedDocument) -> GuideSemantic:
        """Build semantic analysis from document."""
        semantic = GuideSemantic()

        # Extract entities from code dependencies
        for code in doc.code_examples:
            for dep in code.dependencies:
                semantic.entities.append({
                    "name": dep,
                    "type": "tool",
                    "mentions": 1,
                    "sections": [code.section_id],
                })

        # Extract relationships from internal links
        for link in doc.links:
            if link.is_internal and link.target_guide:
                semantic.relationships.append({
                    "source": doc.source_file.replace(".md", ""),
                    "target": link.target_guide,
                    "type": "references",
                    "context": link.text,
                })

        return semantic

    def _extract_domain(self, url: str) -> str:
        """Extract domain from URL."""
        match = re.match(r"https?://([^/]+)", url)
        return match.group(1) if match else ""


# =============================================================================
# JSON Transformer
# =============================================================================


class JSONTransformer(BaseTransformer):
    """Transform documents to JSON format."""

    def __init__(self, pretty_print: bool = True, indent: int = 2) -> None:
        """Initialize JSON transformer."""
        super().__init__()
        self.pretty_print = pretty_print
        self.indent = indent

    def to_json(self, doc: ParsedDocument) -> str:
        """
        Transform document to JSON string.

        Args:
            doc: Parsed document

        Returns:
            JSON string
        """
        transformed = self.transform(doc)
        return json.dumps(
            transformed.model_dump(),
            indent=self.indent if self.pretty_print else None,
            ensure_ascii=False,
        )

    def to_dict(self, doc: ParsedDocument) -> dict[str, Any]:
        """
        Transform document to dictionary.

        Args:
            doc: Parsed document

        Returns:
            Dictionary representation
        """
        transformed = self.transform(doc)
        return transformed.model_dump()

    def save(self, doc: ParsedDocument, output_path: Path | str) -> None:
        """
        Save transformed document to JSON file.

        Args:
            doc: Parsed document
            output_path: Output file path
        """
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(self.to_json(doc), encoding="utf-8")


# =============================================================================
# YAML Transformer
# =============================================================================


class YAMLTransformer(BaseTransformer):
    """Transform documents to YAML format."""

    def __init__(
        self,
        default_flow_style: bool = False,
        allow_unicode: bool = True,
    ) -> None:
        """Initialize YAML transformer."""
        super().__init__()
        self.default_flow_style = default_flow_style
        self.allow_unicode = allow_unicode

    def to_yaml(self, doc: ParsedDocument) -> str:
        """
        Transform document to YAML string.

        Args:
            doc: Parsed document

        Returns:
            YAML string
        """
        transformed = self.transform(doc)
        return yaml.dump(
            transformed.model_dump(),
            default_flow_style=self.default_flow_style,
            allow_unicode=self.allow_unicode,
            sort_keys=False,
            width=100,
        )

    def save(self, doc: ParsedDocument, output_path: Path | str) -> None:
        """
        Save transformed document to YAML file.

        Args:
            doc: Parsed document
            output_path: Output file path
        """
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(self.to_yaml(doc), encoding="utf-8")


# =============================================================================
# JSON-LD Transformer
# =============================================================================


class JSONLDTransformer(BaseTransformer):
    """Transform documents to JSON-LD format with semantic context."""

    # Default JSON-LD context
    DEFAULT_CONTEXT = {
        "@vocab": "https://workflow.dev/ontology#",
        "schema": "https://schema.org/",
        "dcterms": "http://purl.org/dc/terms/",
        "skos": "http://www.w3.org/2004/02/skos/core#",
        "id": "@id",
        "type": "@type",
        "title": "dcterms:title",
        "description": "dcterms:description",
        "name": "schema:name",
        "wordCount": "schema:wordCount",
        "dateModified": "schema:dateModified",
        "author": "schema:author",
        "programmingLanguage": "schema:programmingLanguage",
        "codeRepository": "schema:codeRepository",
        "text": "schema:text",
        "url": "schema:url",
        "isPartOf": "schema:isPartOf",
        "hasPart": "schema:hasPart",
        "about": "schema:about",
        "mentions": "schema:mentions",
        "requires": "schema:requirements",
        "Guide": "schema:TechArticle",
        "Section": "schema:Article",
        "CodeExample": "schema:SoftwareSourceCode",
        "Concept": "skos:Concept",
        "definition": "skos:definition",
        "broader": "skos:broader",
        "narrower": "skos:narrower",
        "related": "skos:related",
    }

    def __init__(
        self,
        context_url: str | None = None,
        base_url: str = "https://workflow.dev/",
    ) -> None:
        """Initialize JSON-LD transformer."""
        super().__init__()
        self.context_url = context_url
        self.base_url = base_url

    def to_jsonld(self, doc: ParsedDocument) -> str:
        """
        Transform document to JSON-LD string.

        Args:
            doc: Parsed document

        Returns:
            JSON-LD string
        """
        transformed = self.transform(doc)
        jsonld = self._build_jsonld(transformed, doc)
        return json.dumps(jsonld, indent=2, ensure_ascii=False)

    def _build_jsonld(
        self,
        transformed: TransformedGuide,
        doc: ParsedDocument,
    ) -> dict[str, Any]:
        """Build JSON-LD structure."""
        guide_uri = f"{self.base_url}guides/{transformed.metadata.id}"

        # Build main document
        jsonld: dict[str, Any] = {
            "@context": self.context_url or self.DEFAULT_CONTEXT,
            "@id": guide_uri,
            "@type": "Guide",
            "title": transformed.metadata.title,
            "dcterms:identifier": transformed.metadata.id,
            "wordCount": transformed.metadata.word_count,
            "dateModified": transformed.metadata.last_modified,
            "category": transformed.metadata.category,
            "difficulty": transformed.metadata.difficulty,
            "estimatedReadTime": transformed.metadata.estimated_read_time,
        }

        # Add tags as keywords
        if transformed.metadata.tags:
            jsonld["schema:keywords"] = transformed.metadata.tags

        # Add sections as graph nodes
        sections_graph: list[dict[str, Any]] = []
        for section_data in transformed.structure.sections:
            section_uri = f"{guide_uri}#section-{section_data['id']}"
            section_node = {
                "@id": section_uri,
                "@type": "Section",
                "title": section_data["heading"],
                "level": section_data["level"],
                "isPartOf": {"@id": guide_uri},
            }
            if section_data.get("word_count"):
                section_node["wordCount"] = section_data["word_count"]
            sections_graph.append(section_node)

        # Add code examples as graph nodes
        code_graph: list[dict[str, Any]] = []
        for code_data in transformed.content.code_examples:
            code_uri = f"{guide_uri}#code-{code_data['id']}"
            code_node = {
                "@id": code_uri,
                "@type": "CodeExample",
                "programmingLanguage": code_data["language"],
                "text": code_data["code"],
                "isPartOf": {"@id": guide_uri},
            }
            if code_data.get("purpose"):
                code_node["description"] = code_data["purpose"]
            if code_data.get("dependencies"):
                code_node["requires"] = code_data["dependencies"]
            code_graph.append(code_node)

        # Add relationships to external references
        references: list[dict[str, Any]] = []
        for ref in transformed.content.external_references:
            references.append({
                "@id": ref["url"],
                "@type": "schema:WebPage",
                "name": ref.get("title", ""),
            })

        # Add internal links as relationships
        internal_refs: list[dict[str, Any]] = []
        for link in transformed.content.internal_links:
            if link.get("target"):
                target_uri = f"{self.base_url}guides/{link['target']}"
                internal_refs.append({"@id": target_uri})

        if internal_refs:
            jsonld["schema:relatedLink"] = internal_refs

        if references:
            jsonld["schema:citation"] = references

        # Add sections and code to hasPart
        if sections_graph or code_graph:
            jsonld["hasPart"] = sections_graph + code_graph

        # Add @graph for all entities
        jsonld["@graph"] = sections_graph + code_graph

        return jsonld

    def save(self, doc: ParsedDocument, output_path: Path | str) -> None:
        """
        Save transformed document to JSON-LD file.

        Args:
            doc: Parsed document
            output_path: Output file path
        """
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(self.to_jsonld(doc), encoding="utf-8")


# =============================================================================
# Collection Generators
# =============================================================================


def generate_code_collection(
    guides: list[TransformedGuide],
    output_path: Path | str,
) -> None:
    """
    Generate collection of all code examples across guides.

    Args:
        guides: List of transformed guides
        output_path: Output file path
    """
    all_examples: list[dict[str, Any]] = []

    for guide in guides:
        for example in guide.content.code_examples:
            example_with_source = {
                **example,
                "source_guide": guide.metadata.id,
                "source_title": guide.metadata.title,
            }
            all_examples.append(example_with_source)

    collection = {
        "metadata": {
            "type": "code_examples",
            "count": len(all_examples),
            "generated_at": datetime.now().isoformat(),
        },
        "examples": all_examples,
    }

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(collection, indent=2, ensure_ascii=False), encoding="utf-8")


def generate_index(
    guides: list[TransformedGuide],
    output_path: Path | str,
) -> None:
    """
    Generate master index of all guides.

    Args:
        guides: List of transformed guides
        output_path: Output file path
    """
    index = {
        "metadata": {
            "version": "1.0.0",
            "generated_at": datetime.now().isoformat(),
            "guide_count": len(guides),
            "total_words": sum(g.metadata.word_count for g in guides),
            "total_code_examples": sum(len(g.content.code_examples) for g in guides),
        },
        "guides": [
            {
                "id": g.metadata.id,
                "title": g.metadata.title,
                "source_file": g.metadata.source_file,
                "category": g.metadata.category,
                "difficulty": g.metadata.difficulty,
                "word_count": g.metadata.word_count,
                "tags": g.metadata.tags,
                "sections": len(g.structure.sections),
                "code_examples": len(g.content.code_examples),
            }
            for g in guides
        ],
        "categories": {},
        "tags": {},
    }

    # Aggregate by category
    categories: dict[str, list[str]] = {}
    for guide in guides:
        cat = guide.metadata.category
        if cat not in categories:
            categories[cat] = []
        categories[cat].append(guide.metadata.id)
    index["categories"] = categories

    # Aggregate by tag
    tags: dict[str, list[str]] = {}
    for guide in guides:
        for tag in guide.metadata.tags:
            if tag not in tags:
                tags[tag] = []
            tags[tag].append(guide.metadata.id)
    index["tags"] = tags

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(index, indent=2, ensure_ascii=False), encoding="utf-8")
