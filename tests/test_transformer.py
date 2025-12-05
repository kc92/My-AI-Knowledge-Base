"""Tests for the transformers."""

import json

import pytest
import yaml

from build.src.parser import MarkdownParser
from build.src.transformer import (
    JSONLDTransformer,
    JSONTransformer,
    YAMLTransformer,
)


class TestJSONTransformer:
    """Tests for JSON transformer."""

    @pytest.fixture
    def parser(self) -> MarkdownParser:
        return MarkdownParser()

    @pytest.fixture
    def transformer(self) -> JSONTransformer:
        return JSONTransformer()

    def test_transform_basic_document(
        self,
        parser: MarkdownParser,
        transformer: JSONTransformer,
    ) -> None:
        """Test basic document transformation."""
        content = """# Test Guide

This is a test guide about testing.

## Overview

An overview section.

## Implementation

Implementation details.
"""
        doc = parser.parse_content(content, "Test_Guide.md")
        result = transformer.to_dict(doc)

        assert "metadata" in result
        assert "structure" in result
        assert "content" in result
        assert "chunks" in result

    def test_metadata_generation(
        self,
        parser: MarkdownParser,
        transformer: JSONTransformer,
    ) -> None:
        """Test metadata is correctly generated."""
        content = """# Memory Architecture Guide

A guide about memory systems.
"""
        doc = parser.parse_content(content, "Memory_Architecture_Guide.md")
        result = transformer.to_dict(doc)

        meta = result["metadata"]
        assert meta["id"] == "memory-architecture-guide"
        assert meta["title"] == "Memory Architecture Guide"
        assert meta["source_file"] == "Memory_Architecture_Guide.md"
        assert meta["word_count"] > 0
        assert "category" in meta
        assert "difficulty" in meta

    def test_code_examples_extraction(
        self,
        parser: MarkdownParser,
        transformer: JSONTransformer,
    ) -> None:
        """Test code examples are properly extracted."""
        content = """# Code Guide

## Examples

```python
def hello():
    print("Hello")
```

```typescript
function greet(): void {
    console.log("Hi");
}
```
"""
        doc = parser.parse_content(content, "test.md")
        result = transformer.to_dict(doc)

        code_examples = result["content"]["code_examples"]
        assert len(code_examples) == 2

        languages = [c["language"] for c in code_examples]
        assert "python" in languages
        assert "typescript" in languages

    def test_json_output_valid(
        self,
        parser: MarkdownParser,
        transformer: JSONTransformer,
    ) -> None:
        """Test JSON output is valid JSON."""
        content = """# Test

Content with special chars: "quotes" and <brackets>.
"""
        doc = parser.parse_content(content, "test.md")
        json_str = transformer.to_json(doc)

        # Should be valid JSON
        parsed = json.loads(json_str)
        assert parsed is not None

    def test_category_inference(
        self,
        parser: MarkdownParser,
        transformer: JSONTransformer,
    ) -> None:
        """Test category is correctly inferred."""
        test_cases = [
            ("Quickstart_Guide.md", "foundation"),
            ("Memory_Implementation_Guide.md", "implementation"),
            ("AI_Summary.md", "summary"),
            ("GLOSSARY.md", "reference"),
        ]

        for filename, expected_category in test_cases:
            content = f"# {filename.replace('.md', '').replace('_', ' ')}\n\nContent."
            doc = parser.parse_content(content, filename)
            result = transformer.to_dict(doc)

            assert result["metadata"]["category"] == expected_category, \
                f"Expected {expected_category} for {filename}"

    def test_read_time_calculation(
        self,
        parser: MarkdownParser,
        transformer: JSONTransformer,
    ) -> None:
        """Test read time is calculated correctly."""
        # Create content with ~400 words (should be ~2 min at 200 wpm)
        words = " ".join(["word"] * 400)
        content = f"# Test\n\n{words}"

        doc = parser.parse_content(content, "test.md")
        result = transformer.to_dict(doc)

        read_time = result["metadata"]["estimated_read_time"]
        # Should be "2 min" or close
        assert "min" in read_time

    def test_tags_extraction(
        self,
        parser: MarkdownParser,
        transformer: JSONTransformer,
    ) -> None:
        """Test tags are extracted from content."""
        content = """# RAG Implementation

This guide covers RAG with embeddings and LLM integration.

```python
from openai import OpenAI
```
"""
        doc = parser.parse_content(content, "test.md")
        result = transformer.to_dict(doc)

        tags = result["metadata"]["tags"]
        assert "rag" in tags
        assert "embedding" in tags or "llm" in tags
        assert "python" in tags  # From code example


class TestYAMLTransformer:
    """Tests for YAML transformer."""

    @pytest.fixture
    def parser(self) -> MarkdownParser:
        return MarkdownParser()

    @pytest.fixture
    def transformer(self) -> YAMLTransformer:
        return YAMLTransformer()

    def test_yaml_output_valid(
        self,
        parser: MarkdownParser,
        transformer: YAMLTransformer,
    ) -> None:
        """Test YAML output is valid YAML."""
        content = """# Test Guide

Content here.
"""
        doc = parser.parse_content(content, "test.md")
        yaml_str = transformer.to_yaml(doc)

        # Should be valid YAML
        parsed = yaml.safe_load(yaml_str)
        assert parsed is not None
        assert "metadata" in parsed

    def test_yaml_preserves_structure(
        self,
        parser: MarkdownParser,
        transformer: YAMLTransformer,
    ) -> None:
        """Test YAML preserves document structure."""
        content = """# Main

## Section 1

Content 1.

## Section 2

Content 2.
"""
        doc = parser.parse_content(content, "test.md")
        yaml_str = transformer.to_yaml(doc)
        parsed = yaml.safe_load(yaml_str)

        sections = parsed["structure"]["sections"]
        assert len(sections) == 3  # Main + 2 sections

    def test_yaml_unicode(
        self,
        parser: MarkdownParser,
        transformer: YAMLTransformer,
    ) -> None:
        """Test YAML handles unicode correctly."""
        content = """# Unicode Test

Japanese: 日本語
Emoji: 🚀
"""
        doc = parser.parse_content(content, "test.md")
        yaml_str = transformer.to_yaml(doc)

        assert "日本語" in yaml_str
        assert "🚀" in yaml_str


class TestJSONLDTransformer:
    """Tests for JSON-LD transformer."""

    @pytest.fixture
    def parser(self) -> MarkdownParser:
        return MarkdownParser()

    @pytest.fixture
    def transformer(self) -> JSONLDTransformer:
        return JSONLDTransformer()

    def test_jsonld_has_context(
        self,
        parser: MarkdownParser,
        transformer: JSONLDTransformer,
    ) -> None:
        """Test JSON-LD output has @context."""
        content = """# Test

Content.
"""
        doc = parser.parse_content(content, "test.md")
        jsonld_str = transformer.to_jsonld(doc)
        parsed = json.loads(jsonld_str)

        assert "@context" in parsed
        assert "@id" in parsed
        assert "@type" in parsed

    def test_jsonld_has_type(
        self,
        parser: MarkdownParser,
        transformer: JSONLDTransformer,
    ) -> None:
        """Test JSON-LD has correct type."""
        content = """# Guide

Content.
"""
        doc = parser.parse_content(content, "test.md")
        jsonld_str = transformer.to_jsonld(doc)
        parsed = json.loads(jsonld_str)

        assert parsed["@type"] == "Guide"

    def test_jsonld_sections_in_graph(
        self,
        parser: MarkdownParser,
        transformer: JSONLDTransformer,
    ) -> None:
        """Test sections appear in @graph."""
        content = """# Main

## Section A

Content A.

## Section B

Content B.
"""
        doc = parser.parse_content(content, "test.md")
        jsonld_str = transformer.to_jsonld(doc)
        parsed = json.loads(jsonld_str)

        assert "@graph" in parsed
        graph = parsed["@graph"]
        assert len(graph) > 0

        # Check section types
        section_types = [n.get("@type") for n in graph]
        assert "Section" in section_types

    def test_jsonld_code_examples(
        self,
        parser: MarkdownParser,
        transformer: JSONLDTransformer,
    ) -> None:
        """Test code examples in JSON-LD."""
        content = """# Code Guide

```python
print("hello")
```
"""
        doc = parser.parse_content(content, "test.md")
        jsonld_str = transformer.to_jsonld(doc)
        parsed = json.loads(jsonld_str)

        graph = parsed.get("@graph", [])
        code_examples = [n for n in graph if n.get("@type") == "CodeExample"]

        assert len(code_examples) == 1
        assert code_examples[0]["programmingLanguage"] == "python"

    def test_jsonld_relationships(
        self,
        parser: MarkdownParser,
        transformer: JSONLDTransformer,
    ) -> None:
        """Test relationships in JSON-LD."""
        content = """# Guide

See [Other Guide](Other_Guide.md) for more.

External: [OpenAI](https://openai.com)
"""
        doc = parser.parse_content(content, "test.md")
        jsonld_str = transformer.to_jsonld(doc)
        parsed = json.loads(jsonld_str)

        # Should have relationships
        # Internal links -> schema:relatedLink
        # External links -> schema:citation
        has_relations = (
            "schema:relatedLink" in parsed or
            "schema:citation" in parsed or
            "hasPart" in parsed
        )
        assert has_relations

    def test_jsonld_uri_generation(
        self,
        parser: MarkdownParser,
    ) -> None:
        """Test URI generation with custom base."""
        transformer = JSONLDTransformer(base_url="https://example.com/")

        content = """# Test

Content.
"""
        doc = parser.parse_content(content, "test.md")
        jsonld_str = transformer.to_jsonld(doc)
        parsed = json.loads(jsonld_str)

        assert parsed["@id"].startswith("https://example.com/")


class TestTransformerIntegration:
    """Integration tests for transformers."""

    @pytest.fixture
    def parser(self) -> MarkdownParser:
        return MarkdownParser()

    def test_all_transformers_produce_consistent_data(
        self,
        parser: MarkdownParser,
    ) -> None:
        """Test all transformers produce consistent metadata."""
        content = """# Test Guide

This is a test.

## Section

Content.
"""
        doc = parser.parse_content(content, "Test_Guide.md")

        json_t = JSONTransformer()
        yaml_t = YAMLTransformer()
        jsonld_t = JSONLDTransformer()

        json_result = json_t.to_dict(doc)
        yaml_result = yaml.safe_load(yaml_t.to_yaml(doc))
        jsonld_result = json.loads(jsonld_t.to_jsonld(doc))

        # Metadata should be consistent
        assert json_result["metadata"]["id"] == yaml_result["metadata"]["id"]
        assert json_result["metadata"]["title"] == yaml_result["metadata"]["title"]

        # JSON-LD should have same title
        assert jsonld_result["title"] == json_result["metadata"]["title"]
