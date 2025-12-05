---
id: 03-parser-module
title: Parser Module (build/src/parser.py)
category: project_implementation
portability: conditional
applicability:
  project_types:
  - general
  tech_stack:
  - python
  maturity_level: intermediate
  use_cases:
  - Represents a code block
  - objects
  - = CodeExample(
reusability:
  universal: false
  conditional:
  - depends on project type
  customization_points: []
implementation_complexity: medium
best_for:
- Represents a code block
- objects
- = CodeExample(
dependencies: []
related_patterns: []
anti_patterns: []
tags:
- project_implementation
- context
- memory
last_updated: '2025-12-04T20:49:01.973142'
---

# Parser Module (build/src/parser.py)

## Purpose

Parse markdown files into structured AST (Abstract Syntax Tree) representation for downstream processing. Uses mistune v3 for robust markdown parsing.

## Key Classes

### MarkdownParser

The main parser class that processes markdown files.

```python
from build.src.parser import MarkdownParser

parser = MarkdownParser()
doc = parser.parse_file("guide.md")
```

**Capabilities:**
- Extracts headings with hierarchy levels
- Parses code blocks with language detection
- Extracts tables as structured data
- Identifies internal and external links
- Handles lists and blockquotes
- Detects frontmatter metadata

### ParsedDocument

Structured output model containing all extracted data.

**Fields:**
- `title` - Document title (from first H1 or filename)
- `source_file` - Original file path
- `raw_content` - Original markdown text
- `sections` - List of SectionData objects
- `code_examples` - List of CodeExample objects
- `tables` - List of TableData objects
- `links` - List of LinkData objects
- `metadata` - Extracted frontmatter

### SectionData

Represents a document section.

**Fields:**
- `id` - Generated section ID (slugified heading)
- `heading` - Section heading text
- `level` - Heading level (1-6)
- `content` - Section content text
- `subsections` - Nested subsections

### CodeExample

Represents a code block.

**Fields:**
- `language` - Programming language
- `code` - Code content
- `line_count` - Number of lines
- `description` - Context from surrounding text

### TableData

Represents a markdown table.

**Fields:**
- `headers` - Column headers
- `rows` - Table rows as lists
- `caption` - Optional table caption

### LinkData

Represents a link.

**Fields:**
- `text` - Link text
- `target` - Link URL or path
- `is_internal` - Whether link is internal (.md file)

## Implementation Details

### Mistune v3 Integration

```python
import mistune

class MarkdownParser:
    def __init__(self) -> None:
        self.state = ParserState()
        # mistune v3 uses create_markdown with renderer='ast' and plugins
        self._markdown = mistune.create_markdown(
            renderer="ast",
            plugins=["table"]
        )
```

### Section Extraction

The parser walks the AST to extract sections:

1. Identifies heading nodes
2. Collects content until next heading of same or higher level
3. Builds hierarchical section structure
4. Generates unique section IDs from headings

### Code Block Handling

```python
# mistune v3 uses "block_code" as the node type
if node["type"] in ("code_block", "block_code"):
    code_example = CodeExample(
        language=node.get("info", ""),  # Language from fence
        code=node.get("raw", node.get("text", "")),
        line_count=len(code.split("\n"))
    )
```

### Table Parsing

Tables are parsed with the `table` plugin enabled:

```python
# Enable table plugin
self._markdown = mistune.create_markdown(
    renderer="ast",
    plugins=["table"]
)
```

Table structure in mistune v3:
- `table_head` contains header cells
- `table_body` contains row cells
- `table_cell` contains cell content

## Usage Examples

### Parse a Single File

```python
from build.src.parser import MarkdownParser

parser = MarkdownParser()
doc = parser.parse_file("memory-architecture-guide.md")

print(f"Title: {doc.title}")
print(f"Sections: {len(doc.sections)}")
print(f"Code examples: {len(doc.code_examples)}")
print(f"Tables: {len(doc.tables)}")
print(f"Links: {len(doc.links)}")
```

### Access Section Content

```python
for section in doc.sections:
    print(f"## {section.heading} (Level {section.level})")
    print(f"Content: {section.content[:200]}...")

    for subsection in section.subsections:
        print(f"  ### {subsection.heading}")
```

### Extract Code Examples

```python
for code in doc.code_examples:
    print(f"Language: {code.language}")
    print(f"Lines: {code.line_count}")
    print(f"```{code.language}")
    print(code.code)
    print("```")
```

## Error Handling

The parser handles common issues:

- Missing H1 heading: Uses filename as title
- Malformed tables: Falls back to raw content
- Invalid code fences: Treats as plain text
- Broken links: Preserves as-is for later validation
