"""
Intelligent Semantic Chunking System.

Implements section-aware chunking optimized for RAG retrieval,
preserving semantic boundaries and context.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

from pydantic import BaseModel, Field


# =============================================================================
# Data Models
# =============================================================================


class SemanticChunk(BaseModel):
    """A semantic chunk optimized for retrieval."""

    id: str
    guide_id: str
    guide_title: str = ""

    # Location
    section_id: str = ""
    section_title: str = ""
    section_path: list[str] = Field(default_factory=list)
    chunk_index: int = 0
    total_chunks_in_section: int = 0

    # Content
    content: str
    content_type: str = "text"  # "text", "code", "table", "mixed"

    # Metrics
    char_count: int = 0
    word_count: int = 0
    token_estimate: int = 0

    # Metadata for filtering
    has_code: bool = False
    has_table: bool = False
    has_list: bool = False
    code_languages: list[str] = Field(default_factory=list)

    # Context
    preceding_context: str = ""  # Brief context from previous chunk
    following_context: str = ""  # Brief context from next chunk

    # Retrieval hints
    keywords: list[str] = Field(default_factory=list)
    entities: list[str] = Field(default_factory=list)


class ChunkingConfig(BaseModel):
    """Configuration for chunking behavior."""

    # Size targets (in estimated tokens)
    target_size: int = 400
    max_size: int = 800
    min_size: int = 100

    # Overlap
    overlap_size: int = 50

    # Behavior
    preserve_code_blocks: bool = True
    preserve_tables: bool = True
    preserve_lists: bool = True
    include_section_header: bool = True
    include_hierarchy_context: bool = True

    # Context
    context_sentences: int = 1


# =============================================================================
# Semantic Chunker
# =============================================================================


class SemanticChunker:
    """
    Intelligent chunker that respects semantic boundaries.

    Features:
    - Section-aware chunking
    - Code block preservation
    - Table preservation
    - Contextual overlap
    - Hierarchy-aware headers
    """

    def __init__(self, config: ChunkingConfig | None = None) -> None:
        """Initialize chunker with configuration."""
        self.config = config or ChunkingConfig()
        self._chunk_counter = 0

    def chunk_guide(self, guide_data: dict[str, Any]) -> list[SemanticChunk]:
        """
        Chunk a guide into semantic chunks.

        Args:
            guide_data: Transformed guide dictionary

        Returns:
            List of semantic chunks
        """
        guide_id = guide_data["metadata"]["id"]
        guide_title = guide_data["metadata"]["title"]
        sections = guide_data.get("structure", {}).get("sections", [])

        self._chunk_counter = 0
        chunks: list[SemanticChunk] = []

        # Build section hierarchy for context
        hierarchy = self._build_section_hierarchy(sections)

        for section in sections:
            section_chunks = self._chunk_section(
                section=section,
                guide_id=guide_id,
                guide_title=guide_title,
                hierarchy=hierarchy,
            )
            chunks.extend(section_chunks)

        # Add context links between chunks
        self._add_context_links(chunks)

        return chunks

    def _chunk_section(
        self,
        section: dict[str, Any],
        guide_id: str,
        guide_title: str,
        hierarchy: dict[str, list[str]],
    ) -> list[SemanticChunk]:
        """Chunk a single section."""
        section_id = section.get("id", "")
        section_title = section.get("heading", "")
        content = section.get("content", "")

        if not content.strip():
            return []

        # Get section path from hierarchy
        section_path = hierarchy.get(section_id, [section_title])

        # Analyze content
        has_code = "```" in content
        has_table = self._detect_table(content)
        has_list = self._detect_list(content)

        # Estimate tokens
        total_tokens = self._estimate_tokens(content)

        # If content fits in one chunk, return as-is
        if total_tokens <= self.config.max_size:
            if total_tokens >= self.config.min_size:
                chunk = self._create_chunk(
                    content=content,
                    guide_id=guide_id,
                    guide_title=guide_title,
                    section_id=section_id,
                    section_title=section_title,
                    section_path=section_path,
                    chunk_index=0,
                    total_chunks=1,
                )
                return [chunk]
            return []

        # Split content into segments
        segments = self._split_into_segments(content)

        # Merge segments into chunks
        chunks = self._merge_segments_into_chunks(
            segments=segments,
            guide_id=guide_id,
            guide_title=guide_title,
            section_id=section_id,
            section_title=section_title,
            section_path=section_path,
        )

        return chunks

    def _split_into_segments(self, content: str) -> list[dict[str, Any]]:
        """
        Split content into semantic segments.

        Preserves code blocks and tables as atomic units.
        """
        segments: list[dict[str, Any]] = []

        # Pattern to match code blocks
        code_pattern = re.compile(r"```(\w*)\n([\s\S]*?)```", re.MULTILINE)

        # Pattern to match tables
        table_pattern = re.compile(
            r"^\|.*\|$\n^\|[-:| ]+\|$\n(?:^\|.*\|$\n?)+",
            re.MULTILINE,
        )

        current_pos = 0
        content_parts: list[tuple[int, int, str, str]] = []  # (start, end, type, lang)

        # Find all code blocks
        for match in code_pattern.finditer(content):
            content_parts.append((match.start(), match.end(), "code", match.group(1)))

        # Find all tables
        for match in table_pattern.finditer(content):
            content_parts.append((match.start(), match.end(), "table", ""))

        # Sort by position
        content_parts.sort(key=lambda x: x[0])

        # Process content between special blocks
        for start, end, block_type, lang in content_parts:
            # Add text before this block
            if start > current_pos:
                text_content = content[current_pos:start].strip()
                if text_content:
                    # Split text into paragraphs
                    paragraphs = text_content.split("\n\n")
                    for para in paragraphs:
                        para = para.strip()
                        if para:
                            segments.append({
                                "type": "text",
                                "content": para,
                                "tokens": self._estimate_tokens(para),
                            })

            # Add the special block
            block_content = content[start:end]
            segments.append({
                "type": block_type,
                "content": block_content,
                "tokens": self._estimate_tokens(block_content),
                "language": lang,
            })

            current_pos = end

        # Add remaining text
        if current_pos < len(content):
            remaining = content[current_pos:].strip()
            if remaining:
                paragraphs = remaining.split("\n\n")
                for para in paragraphs:
                    para = para.strip()
                    if para:
                        segments.append({
                            "type": "text",
                            "content": para,
                            "tokens": self._estimate_tokens(para),
                        })

        return segments

    def _merge_segments_into_chunks(
        self,
        segments: list[dict[str, Any]],
        guide_id: str,
        guide_title: str,
        section_id: str,
        section_title: str,
        section_path: list[str],
    ) -> list[SemanticChunk]:
        """Merge segments into appropriately sized chunks."""
        chunks: list[SemanticChunk] = []
        current_content: list[str] = []
        current_tokens = 0
        chunk_index = 0

        for segment in segments:
            segment_tokens = segment["tokens"]
            segment_content = segment["content"]
            segment_type = segment["type"]

            # Check if adding this segment would exceed max size
            if current_tokens + segment_tokens > self.config.max_size and current_content:
                # Save current chunk
                chunk = self._create_chunk(
                    content="\n\n".join(current_content),
                    guide_id=guide_id,
                    guide_title=guide_title,
                    section_id=section_id,
                    section_title=section_title,
                    section_path=section_path,
                    chunk_index=chunk_index,
                    total_chunks=0,  # Will update later
                )
                chunks.append(chunk)
                chunk_index += 1

                # Start new chunk with overlap if configured
                if self.config.overlap_size > 0 and current_content:
                    overlap = current_content[-1][:200]  # Take last paragraph as context
                    current_content = [overlap] if overlap else []
                    current_tokens = self._estimate_tokens(overlap) if overlap else 0
                else:
                    current_content = []
                    current_tokens = 0

            # Handle large segments (code blocks, tables)
            if segment_tokens > self.config.max_size:
                # Save current chunk first if not empty
                if current_content:
                    chunk = self._create_chunk(
                        content="\n\n".join(current_content),
                        guide_id=guide_id,
                        guide_title=guide_title,
                        section_id=section_id,
                        section_title=section_title,
                        section_path=section_path,
                        chunk_index=chunk_index,
                        total_chunks=0,
                    )
                    chunks.append(chunk)
                    chunk_index += 1
                    current_content = []
                    current_tokens = 0

                # Large segment gets its own chunk
                chunk = self._create_chunk(
                    content=segment_content,
                    guide_id=guide_id,
                    guide_title=guide_title,
                    section_id=section_id,
                    section_title=section_title,
                    section_path=section_path,
                    chunk_index=chunk_index,
                    total_chunks=0,
                    content_type=segment_type,
                )
                chunks.append(chunk)
                chunk_index += 1
            else:
                # Add segment to current chunk
                current_content.append(segment_content)
                current_tokens += segment_tokens

        # Save remaining content
        if current_content and current_tokens >= self.config.min_size:
            chunk = self._create_chunk(
                content="\n\n".join(current_content),
                guide_id=guide_id,
                guide_title=guide_title,
                section_id=section_id,
                section_title=section_title,
                section_path=section_path,
                chunk_index=chunk_index,
                total_chunks=0,
            )
            chunks.append(chunk)

        # Update total chunks count
        total = len(chunks)
        for chunk in chunks:
            chunk.total_chunks_in_section = total

        return chunks

    def _create_chunk(
        self,
        content: str,
        guide_id: str,
        guide_title: str,
        section_id: str,
        section_title: str,
        section_path: list[str],
        chunk_index: int,
        total_chunks: int,
        content_type: str = "text",
    ) -> SemanticChunk:
        """Create a semantic chunk with all metadata."""
        self._chunk_counter += 1

        # Detect content characteristics
        has_code = "```" in content
        has_table = self._detect_table(content)
        has_list = self._detect_list(content)

        # Extract code languages
        code_languages = []
        if has_code:
            lang_matches = re.findall(r"```(\w+)", content)
            code_languages = list(set(lang_matches))

        # Determine content type
        if content_type == "text":
            if has_code and has_table:
                content_type = "mixed"
            elif has_code:
                content_type = "code"
            elif has_table:
                content_type = "table"

        # Add section header if configured
        final_content = content
        if self.config.include_section_header and section_title:
            if self.config.include_hierarchy_context and len(section_path) > 1:
                header = " > ".join(section_path)
            else:
                header = section_title
            final_content = f"## {header}\n\n{content}"

        # Extract keywords (simple approach - proper NLP would be better)
        keywords = self._extract_keywords(content)

        return SemanticChunk(
            id=f"{guide_id}-chunk-{self._chunk_counter:04d}",
            guide_id=guide_id,
            guide_title=guide_title,
            section_id=section_id,
            section_title=section_title,
            section_path=section_path,
            chunk_index=chunk_index,
            total_chunks_in_section=total_chunks,
            content=final_content,
            content_type=content_type,
            char_count=len(final_content),
            word_count=len(final_content.split()),
            token_estimate=self._estimate_tokens(final_content),
            has_code=has_code,
            has_table=has_table,
            has_list=has_list,
            code_languages=code_languages,
            keywords=keywords,
        )

    def _add_context_links(self, chunks: list[SemanticChunk]) -> None:
        """Add preceding and following context to chunks."""
        for i, chunk in enumerate(chunks):
            # Add preceding context
            if i > 0:
                prev_content = chunks[i - 1].content
                # Get last sentence or first 100 chars
                chunk.preceding_context = self._get_context_snippet(prev_content, from_end=True)

            # Add following context
            if i < len(chunks) - 1:
                next_content = chunks[i + 1].content
                # Get first sentence or first 100 chars
                chunk.following_context = self._get_context_snippet(next_content, from_end=False)

    def _get_context_snippet(self, content: str, from_end: bool = False) -> str:
        """Extract a context snippet from content."""
        # Remove headers
        content = re.sub(r"^#+\s+.*$", "", content, flags=re.MULTILINE).strip()

        if not content:
            return ""

        # Split into sentences
        sentences = re.split(r"[.!?]\s+", content)
        sentences = [s.strip() for s in sentences if s.strip()]

        if not sentences:
            return content[:100] + "..." if len(content) > 100 else content

        if from_end:
            return sentences[-1][:150]
        else:
            return sentences[0][:150]

    def _build_section_hierarchy(
        self,
        sections: list[dict[str, Any]],
    ) -> dict[str, list[str]]:
        """Build section hierarchy paths."""
        hierarchy: dict[str, list[str]] = {}
        path_stack: list[tuple[int, str]] = []

        for section in sections:
            level = section.get("level", 1)
            heading = section.get("heading", "")
            section_id = section.get("id", "")

            # Pop stack until we find parent level
            while path_stack and path_stack[-1][0] >= level:
                path_stack.pop()

            # Current path
            path = [h for _, h in path_stack] + [heading]
            hierarchy[section_id] = path

            # Push current section
            path_stack.append((level, heading))

        return hierarchy

    def _estimate_tokens(self, text: str) -> int:
        """Estimate token count (roughly 4 chars per token)."""
        return len(text) // 4

    def _detect_table(self, content: str) -> bool:
        """Detect if content contains a markdown table."""
        lines = content.split("\n")
        for i, line in enumerate(lines):
            if line.strip().startswith("|") and line.strip().endswith("|"):
                if i + 1 < len(lines):
                    next_line = lines[i + 1].strip()
                    if re.match(r"^\|[-:| ]+\|$", next_line):
                        return True
        return False

    def _detect_list(self, content: str) -> bool:
        """Detect if content contains a list."""
        list_patterns = [
            r"^\s*[-*+]\s+",  # Unordered list
            r"^\s*\d+\.\s+",  # Ordered list
        ]
        for pattern in list_patterns:
            if re.search(pattern, content, re.MULTILINE):
                return True
        return False

    def _extract_keywords(self, content: str, max_keywords: int = 10) -> list[str]:
        """Extract keywords from content."""
        # Remove code blocks
        content = re.sub(r"```[\s\S]*?```", "", content)

        # Remove URLs
        content = re.sub(r"https?://\S+", "", content)

        # Extract words (alphanumeric, allow hyphens)
        words = re.findall(r"\b[a-zA-Z][a-zA-Z0-9-]*[a-zA-Z0-9]\b", content.lower())

        # Filter common words
        stopwords = {
            "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for",
            "of", "with", "by", "from", "as", "is", "was", "are", "were", "been",
            "be", "have", "has", "had", "do", "does", "did", "will", "would",
            "could", "should", "may", "might", "can", "this", "that", "these",
            "those", "it", "its", "you", "your", "we", "our", "they", "their",
            "which", "what", "when", "where", "how", "why", "if", "then", "else",
            "each", "all", "both", "few", "more", "most", "other", "some", "such",
            "into", "through", "during", "before", "after", "above", "below",
            "between", "under", "over", "out", "up", "down", "off", "about",
        }

        # Count word frequencies
        word_counts: dict[str, int] = {}
        for word in words:
            if word not in stopwords and len(word) > 2:
                word_counts[word] = word_counts.get(word, 0) + 1

        # Get top keywords
        sorted_words = sorted(word_counts.items(), key=lambda x: -x[1])
        return [word for word, _ in sorted_words[:max_keywords]]


# =============================================================================
# Main Functions
# =============================================================================


def chunk_all_guides(
    guides: list[dict[str, Any]],
    config: ChunkingConfig | None = None,
) -> list[SemanticChunk]:
    """
    Chunk all guides into semantic chunks.

    Args:
        guides: List of transformed guide dictionaries
        config: Chunking configuration

    Returns:
        List of all semantic chunks
    """
    chunker = SemanticChunker(config)
    all_chunks: list[SemanticChunk] = []

    for guide in guides:
        chunks = chunker.chunk_guide(guide)
        all_chunks.extend(chunks)

    return all_chunks


def save_chunks(
    chunks: list[SemanticChunk],
    output_path: str,
) -> None:
    """Save chunks to JSON file."""
    import json
    from pathlib import Path

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    data = {
        "metadata": {
            "total_chunks": len(chunks),
            "total_tokens": sum(c.token_estimate for c in chunks),
            "avg_chunk_size": sum(c.token_estimate for c in chunks) // len(chunks) if chunks else 0,
        },
        "chunks": [c.model_dump() for c in chunks],
    }

    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
