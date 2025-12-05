"""
Markdown Parser for AI Framework Builder.

Parses markdown documentation into structured data suitable for
transformation into AI-readable formats.
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

import mistune
from pydantic import BaseModel, Field


# =============================================================================
# Data Models
# =============================================================================


class SectionData(BaseModel):
    """Represents a document section."""

    id: str
    heading: str
    level: int
    content: str = ""
    word_count: int = 0
    start_line: int = 0
    end_line: int = 0
    children: list[SectionData] = Field(default_factory=list)


class CodeExample(BaseModel):
    """Represents a code example."""

    id: str
    language: str
    code: str
    purpose: str = ""
    context: str = ""
    section_id: str = ""
    line_count: int = 0
    imports: list[str] = Field(default_factory=list)
    dependencies: list[str] = Field(default_factory=list)


class TableData(BaseModel):
    """Represents a markdown table."""

    id: str
    title: str = ""
    headers: list[str] = Field(default_factory=list)
    rows: list[list[str]] = Field(default_factory=list)
    section_id: str = ""
    is_comparison: bool = False


class LinkData(BaseModel):
    """Represents a link."""

    url: str
    text: str
    title: str = ""
    is_internal: bool = False
    target_guide: str = ""
    target_anchor: str = ""
    context: str = ""


class ListData(BaseModel):
    """Represents a list (ordered or unordered)."""

    id: str
    items: list[str] = Field(default_factory=list)
    is_ordered: bool = False
    section_id: str = ""
    is_decision_tree: bool = False


class BlockQuoteData(BaseModel):
    """Represents a blockquote."""

    id: str
    content: str
    section_id: str = ""
    quote_type: str = ""  # "note", "warning", "tip", etc.


class ChunkData(BaseModel):
    """Represents a semantic chunk for RAG."""

    id: str
    section_id: str = ""
    section_path: list[str] = Field(default_factory=list)
    content: str
    token_count: int = 0
    char_count: int = 0
    chunk_index: int = 0
    total_chunks: int = 0
    has_code: bool = False
    has_table: bool = False


class ParsedDocument(BaseModel):
    """Complete parsed document structure."""

    # Metadata
    source_file: str
    title: str = ""
    word_count: int = 0
    char_count: int = 0
    line_count: int = 0
    parsed_at: str = ""

    # Structure
    sections: list[SectionData] = Field(default_factory=list)
    hierarchy: SectionData | None = None
    table_of_contents: list[dict[str, Any]] = Field(default_factory=list)

    # Content elements
    code_examples: list[CodeExample] = Field(default_factory=list)
    tables: list[TableData] = Field(default_factory=list)
    links: list[LinkData] = Field(default_factory=list)
    lists: list[ListData] = Field(default_factory=list)
    blockquotes: list[BlockQuoteData] = Field(default_factory=list)

    # Raw content
    raw_content: str = ""


# =============================================================================
# Custom Mistune Renderer
# =============================================================================


@dataclass
class ParserState:
    """Tracks state during parsing."""

    current_section_id: str = ""
    current_section_path: list[str] = field(default_factory=list)
    section_stack: list[SectionData] = field(default_factory=list)
    code_counter: int = 0
    table_counter: int = 0
    list_counter: int = 0
    quote_counter: int = 0
    line_number: int = 0


class MarkdownParser:
    """
    Parses markdown documentation into structured data.

    Uses mistune for parsing with custom extraction logic for:
    - Document structure (headings, sections)
    - Code blocks with language detection
    - Tables (including comparison tables)
    - Links (internal and external)
    - Lists (including decision trees)
    - Blockquotes (with type detection)
    """

    # Patterns for content analysis
    MERMAID_PATTERN = re.compile(r"```mermaid\s*([\s\S]*?)```", re.MULTILINE)
    DECISION_KEYWORDS = ["if", "when", "choose", "select", "decision", "→", "->"]
    BEST_PRACTICE_KEYWORDS = ["best practice", "recommendation", "do:", "should:"]
    ANTI_PATTERN_KEYWORDS = ["anti-pattern", "don't:", "avoid:", "warning:"]
    QUOTE_TYPE_PATTERNS = {
        "note": re.compile(r"^\s*(?:\*\*)?note(?:\*\*)?:?\s*", re.IGNORECASE),
        "warning": re.compile(r"^\s*(?:\*\*)?warning(?:\*\*)?:?\s*", re.IGNORECASE),
        "tip": re.compile(r"^\s*(?:\*\*)?tip(?:\*\*)?:?\s*", re.IGNORECASE),
        "important": re.compile(r"^\s*(?:\*\*)?important(?:\*\*)?:?\s*", re.IGNORECASE),
        "caution": re.compile(r"^\s*(?:\*\*)?caution(?:\*\*)?:?\s*", re.IGNORECASE),
    }

    # Language detection patterns
    LANGUAGE_PATTERNS = {
        "python": [
            re.compile(r"^import\s+\w+", re.MULTILINE),
            re.compile(r"^from\s+\w+\s+import", re.MULTILINE),
            re.compile(r"def\s+\w+\s*\(", re.MULTILINE),
            re.compile(r"class\s+\w+.*:", re.MULTILINE),
            re.compile(r"async\s+def\s+", re.MULTILINE),
        ],
        "typescript": [
            re.compile(r"^import\s+.*from\s+['\"]", re.MULTILINE),
            re.compile(r"^export\s+(?:default\s+)?(?:class|function|interface|type)", re.MULTILINE),
            re.compile(r":\s*(?:string|number|boolean|any)\b"),
            re.compile(r"interface\s+\w+\s*\{"),
        ],
        "javascript": [
            re.compile(r"^const\s+\w+\s*=", re.MULTILINE),
            re.compile(r"^let\s+\w+\s*=", re.MULTILINE),
            re.compile(r"function\s+\w+\s*\("),
            re.compile(r"=>\s*\{"),
        ],
        "yaml": [
            re.compile(r"^\w+:\s*$", re.MULTILINE),
            re.compile(r"^\s*-\s+\w+:", re.MULTILINE),
        ],
        "json": [
            re.compile(r"^\s*\{", re.MULTILINE),
            re.compile(r'"[^"]+"\s*:\s*["\[\{]'),
        ],
        "bash": [
            re.compile(r"^#!/bin/(?:ba)?sh", re.MULTILINE),
            re.compile(r"^\$\s+", re.MULTILINE),
            re.compile(r"^(?:export|echo|cd|ls|mkdir|rm|cp|mv)\s+", re.MULTILINE),
        ],
        "sql": [
            re.compile(r"\b(?:SELECT|INSERT|UPDATE|DELETE|CREATE|DROP)\b", re.IGNORECASE),
            re.compile(r"\bFROM\s+\w+", re.IGNORECASE),
        ],
    }

    def __init__(self) -> None:
        """Initialize the parser."""
        self.state = ParserState()
        # mistune v3 uses create_markdown with renderer='ast' and plugins
        self._markdown = mistune.create_markdown(renderer="ast", plugins=["table"])

    def parse_file(self, file_path: Path | str) -> ParsedDocument:
        """
        Parse a markdown file.

        Args:
            file_path: Path to the markdown file

        Returns:
            ParsedDocument with extracted structure and content
        """
        path = Path(file_path)
        content = path.read_text(encoding="utf-8")
        return self.parse_content(content, source_file=path.name)

    def parse_content(self, content: str, source_file: str = "") -> ParsedDocument:
        """
        Parse markdown content string.

        Args:
            content: Markdown content
            source_file: Source filename for reference

        Returns:
            ParsedDocument with extracted structure and content
        """
        # Reset state
        self.state = ParserState()

        # Parse with mistune
        ast = self._markdown(content)

        # Initialize document
        doc = ParsedDocument(
            source_file=source_file,
            raw_content=content,
            line_count=content.count("\n") + 1,
            char_count=len(content),
            parsed_at=datetime.now().isoformat(),
        )

        # Extract content
        self._extract_structure(ast, doc)
        self._extract_code_blocks(ast, doc)
        self._extract_tables(ast, doc)
        self._extract_links(ast, doc)
        self._extract_lists(ast, doc)
        self._extract_blockquotes(ast, doc)

        # Calculate word count
        doc.word_count = self._count_words(content)

        # Build hierarchy and TOC
        doc.hierarchy = self._build_hierarchy(doc.sections)
        doc.table_of_contents = self._build_toc(doc.sections)

        # Extract title from first h1
        if doc.sections:
            for section in doc.sections:
                if section.level == 1:
                    doc.title = section.heading
                    break

        return doc

    def _extract_structure(self, ast: list[dict], doc: ParsedDocument) -> None:
        """Extract document structure (sections and headings)."""
        current_content: list[str] = []
        current_section: SectionData | None = None

        for node in ast:
            if node["type"] == "heading":
                # Save previous section content
                if current_section is not None:
                    current_section.content = "\n".join(current_content).strip()
                    current_section.word_count = self._count_words(current_section.content)
                    current_content = []

                # Create new section
                heading_text = self._extract_text(node["children"])
                section_id = self._generate_id(heading_text)

                current_section = SectionData(
                    id=section_id,
                    heading=heading_text,
                    level=node["attrs"]["level"],
                )
                doc.sections.append(current_section)
                self.state.current_section_id = section_id

            elif current_section is not None:
                # Accumulate content for current section
                text = self._node_to_text(node)
                if text:
                    current_content.append(text)

        # Save last section content
        if current_section is not None:
            current_section.content = "\n".join(current_content).strip()
            current_section.word_count = self._count_words(current_section.content)

    def _extract_code_blocks(self, ast: list[dict], doc: ParsedDocument) -> None:
        """Extract code blocks from AST."""
        for node in ast:
            # mistune v3 uses "block_code" for fenced code blocks
            if node["type"] in ("code_block", "block_code"):
                self.state.code_counter += 1
                code_id = f"code-{self.state.code_counter:03d}"

                # Get language and code - mistune v3 uses attrs.info
                info = node.get("attrs", {}).get("info", "") or ""
                raw_code = node.get("raw", "") or ""

                # Detect language if not specified
                language = info.split()[0] if info else self._detect_language(raw_code)

                # Extract imports and dependencies
                imports, deps = self._analyze_code(raw_code, language)

                example = CodeExample(
                    id=code_id,
                    language=language,
                    code=raw_code,
                    section_id=self.state.current_section_id,
                    line_count=raw_code.count("\n") + 1,
                    imports=imports,
                    dependencies=deps,
                )
                doc.code_examples.append(example)

            # Recurse into children
            if "children" in node and isinstance(node["children"], list):
                self._extract_code_blocks(node["children"], doc)

    def _extract_tables(self, ast: list[dict], doc: ParsedDocument) -> None:
        """Extract tables from AST."""
        for node in ast:
            if node["type"] == "table":
                self.state.table_counter += 1
                table_id = f"table-{self.state.table_counter:03d}"

                headers: list[str] = []
                rows: list[list[str]] = []

                # Process table - mistune v3 uses table_head with table_cell children directly
                if "children" in node:
                    for child in node["children"]:
                        if child["type"] == "table_head":
                            # table_head contains table_cell directly in mistune v3
                            cells = child.get("children", [])
                            if cells and cells[0].get("type") == "table_cell":
                                headers = [
                                    self._extract_text(cell.get("children", []))
                                    for cell in cells
                                ]
                            else:
                                # Fallback for table_row structure
                                for row in cells:
                                    if row["type"] == "table_row":
                                        headers = [
                                            self._extract_text(cell.get("children", []))
                                            for cell in row.get("children", [])
                                        ]
                        elif child["type"] == "table_body":
                            for row in child.get("children", []):
                                if row["type"] == "table_row":
                                    row_data = [
                                        self._extract_text(cell.get("children", []))
                                        for cell in row.get("children", [])
                                    ]
                                    rows.append(row_data)

                # Determine if comparison table
                is_comparison = self._is_comparison_table(headers, rows)

                table = TableData(
                    id=table_id,
                    headers=headers,
                    rows=rows,
                    section_id=self.state.current_section_id,
                    is_comparison=is_comparison,
                )
                doc.tables.append(table)

            # Recurse
            if "children" in node and isinstance(node["children"], list):
                self._extract_tables(node["children"], doc)

    def _extract_links(self, ast: list[dict], doc: ParsedDocument) -> None:
        """Extract links from AST."""
        for node in ast:
            if node["type"] == "link":
                url = node.get("attrs", {}).get("url", "") or node.get("link", "")
                text = self._extract_text(node.get("children", []))
                title = node.get("attrs", {}).get("title", "")

                # Determine if internal link
                is_internal = url.endswith(".md") or url.startswith("#")
                target_guide = ""
                target_anchor = ""

                if is_internal:
                    if url.startswith("#"):
                        target_anchor = url[1:]
                    else:
                        parts = url.split("#")
                        target_guide = parts[0].replace(".md", "")
                        if len(parts) > 1:
                            target_anchor = parts[1]

                link = LinkData(
                    url=url,
                    text=text,
                    title=title,
                    is_internal=is_internal,
                    target_guide=target_guide,
                    target_anchor=target_anchor,
                )
                doc.links.append(link)

            # Recurse
            if "children" in node and isinstance(node["children"], list):
                self._extract_links(node["children"], doc)

    def _extract_lists(self, ast: list[dict], doc: ParsedDocument) -> None:
        """Extract lists from AST."""
        for node in ast:
            if node["type"] in ("list", "bullet_list", "ordered_list"):
                self.state.list_counter += 1
                list_id = f"list-{self.state.list_counter:03d}"

                is_ordered = node.get("attrs", {}).get("ordered", False)
                if node["type"] == "ordered_list":
                    is_ordered = True

                items: list[str] = []
                for child in node.get("children", []):
                    if child["type"] == "list_item":
                        item_text = self._extract_text(child.get("children", []))
                        items.append(item_text)

                # Check if decision tree
                is_decision = self._is_decision_tree(items)

                list_data = ListData(
                    id=list_id,
                    items=items,
                    is_ordered=is_ordered,
                    section_id=self.state.current_section_id,
                    is_decision_tree=is_decision,
                )
                doc.lists.append(list_data)

            # Recurse
            if "children" in node and isinstance(node["children"], list):
                self._extract_lists(node["children"], doc)

    def _extract_blockquotes(self, ast: list[dict], doc: ParsedDocument) -> None:
        """Extract blockquotes from AST."""
        for node in ast:
            if node["type"] == "block_quote":
                self.state.quote_counter += 1
                quote_id = f"quote-{self.state.quote_counter:03d}"

                content = self._extract_text(node.get("children", []))
                quote_type = self._detect_quote_type(content)

                quote = BlockQuoteData(
                    id=quote_id,
                    content=content,
                    section_id=self.state.current_section_id,
                    quote_type=quote_type,
                )
                doc.blockquotes.append(quote)

            # Recurse
            if "children" in node and isinstance(node["children"], list):
                self._extract_blockquotes(node["children"], doc)

    # =========================================================================
    # Helper Methods
    # =========================================================================

    def _extract_text(self, children: list[dict]) -> str:
        """Extract plain text from AST children."""
        parts: list[str] = []
        for child in children:
            if child["type"] == "text":
                parts.append(child.get("raw", ""))
            elif child["type"] == "codespan":
                parts.append(f"`{child.get('raw', '')}`")
            elif child["type"] == "strong":
                inner = self._extract_text(child.get("children", []))
                parts.append(f"**{inner}**")
            elif child["type"] == "emphasis":
                inner = self._extract_text(child.get("children", []))
                parts.append(f"*{inner}*")
            elif "children" in child:
                parts.append(self._extract_text(child["children"]))
        return "".join(parts)

    def _node_to_text(self, node: dict) -> str:
        """Convert AST node to plain text."""
        if node["type"] == "paragraph":
            return self._extract_text(node.get("children", []))
        elif node["type"] == "code_block":
            return ""  # Skip code blocks in section content
        elif node["type"] == "table":
            return ""  # Skip tables in section content
        elif "children" in node:
            return self._extract_text(node["children"])
        return ""

    def _generate_id(self, text: str) -> str:
        """Generate URL-safe ID from text."""
        # Convert to lowercase and replace spaces
        id_text = text.lower().strip()
        # Remove special characters
        id_text = re.sub(r"[^\w\s-]", "", id_text)
        # Replace spaces with hyphens
        id_text = re.sub(r"[\s_]+", "-", id_text)
        # Remove multiple hyphens
        id_text = re.sub(r"-+", "-", id_text)
        return id_text.strip("-")

    def _count_words(self, text: str) -> int:
        """Count words in text."""
        # Remove code blocks
        text = re.sub(r"```[\s\S]*?```", "", text)
        # Remove inline code
        text = re.sub(r"`[^`]+`", "", text)
        # Count words
        words = re.findall(r"\b\w+\b", text)
        return len(words)

    def _detect_language(self, code: str) -> str:
        """Detect programming language from code content."""
        for lang, patterns in self.LANGUAGE_PATTERNS.items():
            for pattern in patterns:
                if pattern.search(code):
                    return lang
        return "text"

    def _analyze_code(self, code: str, language: str) -> tuple[list[str], list[str]]:
        """Analyze code for imports and dependencies."""
        imports: list[str] = []
        dependencies: list[str] = []

        if language == "python":
            # Extract imports
            import_matches = re.findall(r"^(?:from\s+(\w+)|import\s+(\w+))", code, re.MULTILINE)
            for match in import_matches:
                module = match[0] or match[1]
                imports.append(module)
                # Map to package names
                package_map = {
                    "fastapi": "fastapi",
                    "pydantic": "pydantic",
                    "openai": "openai",
                    "anthropic": "anthropic",
                    "langchain": "langchain",
                    "numpy": "numpy",
                    "pandas": "pandas",
                }
                if module in package_map:
                    dependencies.append(package_map[module])

        elif language in ("typescript", "javascript"):
            # Extract imports
            import_matches = re.findall(r'import.*from\s+[\'"]([^\'"]+)[\'"]', code)
            imports.extend(import_matches)
            # External packages (not relative imports)
            for imp in import_matches:
                if not imp.startswith("."):
                    pkg = imp.split("/")[0]
                    if not pkg.startswith("@") or "/" in imp:
                        dependencies.append(pkg if not pkg.startswith("@") else imp.split("/")[0] + "/" + imp.split("/")[1])

        return imports, dependencies

    def _is_comparison_table(self, headers: list[str], rows: list[list[str]]) -> bool:
        """Determine if a table is a comparison table."""
        if len(headers) < 2:
            return False

        # Check for comparison keywords in headers
        comparison_keywords = ["vs", "comparison", "difference", "pro", "con", "advantage", "disadvantage"]
        header_text = " ".join(headers).lower()
        if any(kw in header_text for kw in comparison_keywords):
            return True

        # Check if first column contains item names being compared
        if len(rows) >= 2 and headers[0].lower() in ("", "feature", "aspect", "property", "name"):
            return True

        return False

    def _is_decision_tree(self, items: list[str]) -> bool:
        """Determine if a list represents a decision tree."""
        item_text = " ".join(items).lower()
        matches = sum(1 for kw in self.DECISION_KEYWORDS if kw in item_text)
        return matches >= 2

    def _detect_quote_type(self, content: str) -> str:
        """Detect the type of blockquote (note, warning, etc.)."""
        for quote_type, pattern in self.QUOTE_TYPE_PATTERNS.items():
            if pattern.match(content):
                return quote_type
        return ""

    def _build_hierarchy(self, sections: list[SectionData]) -> SectionData | None:
        """Build nested section hierarchy."""
        if not sections:
            return None

        # Create root node
        root = SectionData(
            id="root",
            heading="Document",
            level=0,
        )

        stack: list[SectionData] = [root]

        for section in sections:
            # Pop stack until we find parent level
            while len(stack) > 1 and stack[-1].level >= section.level:
                stack.pop()

            # Create copy without children for hierarchy
            section_node = SectionData(
                id=section.id,
                heading=section.heading,
                level=section.level,
                word_count=section.word_count,
            )

            # Add to parent
            stack[-1].children.append(section_node)

            # Push onto stack
            stack.append(section_node)

        return root

    def _build_toc(self, sections: list[SectionData]) -> list[dict[str, Any]]:
        """Build table of contents from sections."""
        return [
            {
                "level": s.level,
                "title": s.heading,
                "anchor": s.id,
            }
            for s in sections
        ]


# =============================================================================
# Chunking Functions
# =============================================================================


def chunk_document(
    doc: ParsedDocument,
    target_size: int = 512,
    max_size: int = 1024,
    min_size: int = 100,
    overlap: int = 50,
) -> list[ChunkData]:
    """
    Split document into semantic chunks for RAG.

    Args:
        doc: Parsed document
        target_size: Target chunk size in tokens (approximate)
        max_size: Maximum chunk size
        min_size: Minimum chunk size
        overlap: Overlap between chunks

    Returns:
        List of chunks
    """
    chunks: list[ChunkData] = []
    chunk_index = 0

    # Token estimation (roughly 4 chars per token)
    def estimate_tokens(text: str) -> int:
        return len(text) // 4

    for section in doc.sections:
        content = section.content
        if not content:
            continue

        # If section fits in one chunk
        tokens = estimate_tokens(content)
        if tokens <= max_size:
            if tokens >= min_size:
                chunk = ChunkData(
                    id=f"chunk-{chunk_index:04d}",
                    section_id=section.id,
                    section_path=[section.heading],
                    content=f"# {section.heading}\n\n{content}",
                    token_count=tokens,
                    char_count=len(content),
                    chunk_index=chunk_index,
                    has_code="```" in content,
                    has_table="|" in content and "---" in content,
                )
                chunks.append(chunk)
                chunk_index += 1
        else:
            # Split large sections
            paragraphs = content.split("\n\n")
            current_chunk: list[str] = []
            current_tokens = 0

            for para in paragraphs:
                para_tokens = estimate_tokens(para)

                if current_tokens + para_tokens > max_size and current_chunk:
                    # Save current chunk
                    chunk_content = "\n\n".join(current_chunk)
                    chunk = ChunkData(
                        id=f"chunk-{chunk_index:04d}",
                        section_id=section.id,
                        section_path=[section.heading],
                        content=f"# {section.heading}\n\n{chunk_content}",
                        token_count=current_tokens,
                        char_count=len(chunk_content),
                        chunk_index=chunk_index,
                        has_code="```" in chunk_content,
                        has_table="|" in chunk_content and "---" in chunk_content,
                    )
                    chunks.append(chunk)
                    chunk_index += 1

                    # Start new chunk with overlap
                    if overlap > 0 and current_chunk:
                        overlap_text = current_chunk[-1]
                        current_chunk = [overlap_text, para]
                        current_tokens = estimate_tokens(overlap_text) + para_tokens
                    else:
                        current_chunk = [para]
                        current_tokens = para_tokens
                else:
                    current_chunk.append(para)
                    current_tokens += para_tokens

            # Save remaining content
            if current_chunk and current_tokens >= min_size:
                chunk_content = "\n\n".join(current_chunk)
                chunk = ChunkData(
                    id=f"chunk-{chunk_index:04d}",
                    section_id=section.id,
                    section_path=[section.heading],
                    content=f"# {section.heading}\n\n{chunk_content}",
                    token_count=current_tokens,
                    char_count=len(chunk_content),
                    chunk_index=chunk_index,
                    has_code="```" in chunk_content,
                    has_table="|" in chunk_content and "---" in chunk_content,
                )
                chunks.append(chunk)
                chunk_index += 1

    # Update total chunks count
    total = len(chunks)
    for chunk in chunks:
        chunk.total_chunks = total

    return chunks
