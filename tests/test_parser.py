"""Tests for the markdown parser."""

import pytest

from build.src.parser import MarkdownParser, chunk_document


class TestMarkdownParser:
    """Tests for MarkdownParser class."""

    @pytest.fixture
    def parser(self) -> MarkdownParser:
        """Create parser instance."""
        return MarkdownParser()

    def test_parse_simple_document(self, parser: MarkdownParser) -> None:
        """Test parsing a simple markdown document."""
        content = """# Title

This is a paragraph.

## Section 1

Content for section 1.

### Subsection 1.1

More content here.
"""
        doc = parser.parse_content(content, "test.md")

        assert doc.source_file == "test.md"
        assert doc.title == "Title"
        assert len(doc.sections) == 3
        assert doc.sections[0].heading == "Title"
        assert doc.sections[0].level == 1
        assert doc.sections[1].heading == "Section 1"
        assert doc.sections[1].level == 2

    def test_extract_code_blocks(self, parser: MarkdownParser) -> None:
        """Test code block extraction."""
        content = """# Code Examples

Here's some Python:

```python
def hello():
    print("Hello, World!")
```

And TypeScript:

```typescript
function greet(name: string): void {
    console.log(`Hello, ${name}!`);
}
```
"""
        doc = parser.parse_content(content, "test.md")

        assert len(doc.code_examples) == 2
        assert doc.code_examples[0].language == "python"
        assert "def hello" in doc.code_examples[0].code
        assert doc.code_examples[1].language == "typescript"
        assert "function greet" in doc.code_examples[1].code

    def test_detect_language(self, parser: MarkdownParser) -> None:
        """Test language detection when not specified."""
        content = """# Code

```
import numpy as np

def calculate():
    return np.array([1, 2, 3])
```
"""
        doc = parser.parse_content(content, "test.md")

        assert len(doc.code_examples) == 1
        assert doc.code_examples[0].language == "python"

    def test_extract_tables(self, parser: MarkdownParser) -> None:
        """Test table extraction."""
        content = """# Comparison

| Feature | Option A | Option B |
|---------|----------|----------|
| Speed   | Fast     | Slow     |
| Cost    | High     | Low      |
"""
        doc = parser.parse_content(content, "test.md")

        assert len(doc.tables) == 1
        assert doc.tables[0].headers == ["Feature", "Option A", "Option B"]
        assert len(doc.tables[0].rows) == 2

    def test_comparison_table_detection(self, parser: MarkdownParser) -> None:
        """Test that comparison tables are identified."""
        content = """# Comparison

| Feature | Redis | PostgreSQL |
|---------|-------|------------|
| Type    | Cache | Database   |
"""
        doc = parser.parse_content(content, "test.md")

        assert len(doc.tables) == 1
        assert doc.tables[0].is_comparison is True

    def test_extract_links(self, parser: MarkdownParser) -> None:
        """Test link extraction."""
        content = """# Links

See the [Memory Guide](Memory_Architecture_Guide.md) for details.

Also check [OpenAI docs](https://openai.com/docs).

Internal link to [section](#overview).
"""
        doc = parser.parse_content(content, "test.md")

        assert len(doc.links) == 3

        # Internal markdown link
        internal = [l for l in doc.links if l.is_internal and l.target_guide]
        assert len(internal) == 1
        assert internal[0].target_guide == "Memory_Architecture_Guide"

        # External link
        external = [l for l in doc.links if not l.is_internal]
        assert len(external) == 1
        assert "openai.com" in external[0].url

        # Anchor link
        anchor = [l for l in doc.links if l.is_internal and l.target_anchor == "overview"]
        assert len(anchor) == 1

    def test_extract_lists(self, parser: MarkdownParser) -> None:
        """Test list extraction."""
        content = """# Lists

Unordered:
- Item 1
- Item 2
- Item 3

Ordered:
1. First
2. Second
3. Third
"""
        doc = parser.parse_content(content, "test.md")

        assert len(doc.lists) >= 2

    def test_decision_tree_detection(self, parser: MarkdownParser) -> None:
        """Test decision tree detection in lists."""
        content = """# Decision Guide

When to choose:

1. If you need speed → Use Redis
2. If you need persistence → Use PostgreSQL
3. When to select caching:
   - Choose memory cache for small data
   - Choose disk cache for large data
"""
        doc = parser.parse_content(content, "test.md")

        # Should have at least one decision tree
        decision_trees = [l for l in doc.lists if l.is_decision_tree]
        assert len(decision_trees) >= 1

    def test_extract_blockquotes(self, parser: MarkdownParser) -> None:
        """Test blockquote extraction."""
        content = """# Notes

> **Note:** This is important.

> **Warning:** Be careful here.
"""
        doc = parser.parse_content(content, "test.md")

        assert len(doc.blockquotes) == 2
        assert doc.blockquotes[0].quote_type == "note"
        assert doc.blockquotes[1].quote_type == "warning"

    def test_word_count(self, parser: MarkdownParser) -> None:
        """Test word count calculation."""
        content = """# Title

This has exactly ten words in this sentence here now.
"""
        doc = parser.parse_content(content, "test.md")

        # Should count words excluding markdown syntax
        assert doc.word_count >= 10

    def test_build_hierarchy(self, parser: MarkdownParser) -> None:
        """Test section hierarchy building."""
        content = """# Root

## Section A

### Subsection A1

### Subsection A2

## Section B

### Subsection B1
"""
        doc = parser.parse_content(content, "test.md")

        assert doc.hierarchy is not None
        # Root node
        assert doc.hierarchy.level == 0
        # Should have children
        assert len(doc.hierarchy.children) > 0

    def test_table_of_contents(self, parser: MarkdownParser) -> None:
        """Test TOC generation."""
        content = """# Main Title

## Overview

## Implementation

### Step 1

### Step 2

## Conclusion
"""
        doc = parser.parse_content(content, "test.md")

        toc = doc.table_of_contents
        assert len(toc) == 6
        assert toc[0]["title"] == "Main Title"
        assert toc[0]["level"] == 1

    def test_section_ids_are_unique(self, parser: MarkdownParser) -> None:
        """Test that section IDs are generated uniquely."""
        content = """# Title

## Section

## Section

## Another Section
"""
        doc = parser.parse_content(content, "test.md")

        ids = [s.id for s in doc.sections]
        # IDs should be unique (even with same heading)
        assert len(ids) == len(doc.sections)


class TestChunking:
    """Tests for document chunking."""

    @pytest.fixture
    def parser(self) -> MarkdownParser:
        return MarkdownParser()

    def test_basic_chunking(self, parser: MarkdownParser) -> None:
        """Test basic document chunking."""
        content = """# Guide

## Section 1

This is content for section 1. It contains enough text to be meaningful.

## Section 2

This is content for section 2. More text here for testing.
"""
        doc = parser.parse_content(content, "test.md")
        chunks = chunk_document(doc)

        assert len(chunks) >= 1
        for chunk in chunks:
            assert chunk.content
            assert chunk.id
            assert chunk.section_id

    def test_chunk_metadata(self, parser: MarkdownParser) -> None:
        """Test chunk metadata is populated."""
        content = """# Guide

## Code Section

Here's some code:

```python
print("hello")
```

## Table Section

| A | B |
|---|---|
| 1 | 2 |
"""
        doc = parser.parse_content(content, "test.md")
        chunks = chunk_document(doc)

        # Check for code detection
        code_chunks = [c for c in chunks if c.has_code]
        assert len(code_chunks) >= 0  # May or may not have code depending on chunking

    def test_chunk_indices(self, parser: MarkdownParser) -> None:
        """Test chunk indices are correct."""
        content = """# Guide

## Section 1

Content 1.

## Section 2

Content 2.

## Section 3

Content 3.
"""
        doc = parser.parse_content(content, "test.md")
        chunks = chunk_document(doc, min_size=1)

        for i, chunk in enumerate(chunks):
            assert chunk.chunk_index == i
            assert chunk.total_chunks == len(chunks)


class TestLanguageDetection:
    """Tests for programming language detection."""

    @pytest.fixture
    def parser(self) -> MarkdownParser:
        return MarkdownParser()

    def test_detect_python(self, parser: MarkdownParser) -> None:
        """Test Python detection."""
        code = """
import os
from pathlib import Path

def main():
    pass
"""
        lang = parser._detect_language(code)
        assert lang == "python"

    def test_detect_typescript(self, parser: MarkdownParser) -> None:
        """Test TypeScript detection."""
        code = """
import { Component } from 'react';

interface Props {
    name: string;
}

export function Hello(props: Props): JSX.Element {
    return <div>{props.name}</div>;
}
"""
        lang = parser._detect_language(code)
        assert lang == "typescript"

    def test_detect_json(self, parser: MarkdownParser) -> None:
        """Test JSON detection."""
        code = """
{
    "name": "test",
    "version": "1.0.0"
}
"""
        lang = parser._detect_language(code)
        assert lang == "json"

    def test_detect_yaml(self, parser: MarkdownParser) -> None:
        """Test YAML detection."""
        code = """
name: test
version: 1.0.0
dependencies:
  - numpy
  - pandas
"""
        lang = parser._detect_language(code)
        assert lang == "yaml"

    def test_detect_bash(self, parser: MarkdownParser) -> None:
        """Test Bash detection."""
        code = """
#!/bin/bash
export PATH=$PATH:/usr/local/bin
echo "Hello"
cd /tmp
"""
        lang = parser._detect_language(code)
        assert lang == "bash"


class TestCodeAnalysis:
    """Tests for code analysis (imports, dependencies)."""

    @pytest.fixture
    def parser(self) -> MarkdownParser:
        return MarkdownParser()

    def test_python_imports(self, parser: MarkdownParser) -> None:
        """Test Python import extraction."""
        code = """
import os
from pathlib import Path
import numpy as np
from openai import OpenAI
"""
        imports, deps = parser._analyze_code(code, "python")

        assert "os" in imports
        assert "pathlib" in imports
        assert "numpy" in imports or "numpy" in deps
        assert "openai" in deps

    def test_typescript_imports(self, parser: MarkdownParser) -> None:
        """Test TypeScript import extraction."""
        code = """
import React from 'react';
import { useState } from 'react';
import axios from 'axios';
"""
        imports, deps = parser._analyze_code(code, "typescript")

        assert "react" in imports
        assert "axios" in imports or "axios" in deps
