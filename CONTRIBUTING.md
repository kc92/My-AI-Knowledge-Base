# Contributing to AI Agent Development Framework

Thank you for your interest in contributing! This document provides guidelines for contributing to the AI Agent Development Framework.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [How to Contribute](#how-to-contribute)
- [Development Setup](#development-setup)
- [Contribution Guidelines](#contribution-guidelines)
- [Documentation Standards](#documentation-standards)
- [Testing Guidelines](#testing-guidelines)
- [Pull Request Process](#pull-request-process)

---

## Code of Conduct

This project adheres to a code of conduct based on respect, inclusivity, and professionalism:

- **Be respectful**: Treat all contributors with respect and kindness
- **Be inclusive**: Welcome contributors of all skill levels and backgrounds
- **Be collaborative**: Work together to improve the project
- **Be constructive**: Provide helpful feedback and suggestions

Unacceptable behavior includes harassment, discrimination, or any form of abuse.

---

## How to Contribute

There are many ways to contribute:

1. **Documentation**: Improve guides, fix typos, add examples
2. **Bug Reports**: Report issues you encounter
3. **Feature Requests**: Suggest new features or improvements
4. **Code Contributions**: Add new patterns, fix bugs, improve existing code
5. **Testing**: Write tests, improve test coverage
6. **Examples**: Create practical examples and use cases

---

## Development Setup

### Prerequisites

- Python 3.11 or higher
- Git
- (Optional) Virtual environment tool (venv, conda, etc.)

### Setup Steps

```bash
# Clone the repository
git clone https://github.com/YOUR-USERNAME/ai-agent-framework.git
cd ai-agent-framework

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install development dependencies
pip install -e ".[dev,all]"

# Run tests to verify setup
pytest tests/ -v
```

---

## Contribution Guidelines

### File Organization

Follow the established project structure:

```
Workflow Development/
├── README.md                    # Main project documentation
├── build/                       # Build system and tools
│   ├── src/                    # Source code
│   │   ├── meta_tools/         # Meta-tools for project analysis
│   │   └── ...
│   ├── cli.py                  # CLI interface
│   └── mcp_server.py           # MCP server
├── data/                        # Configuration data
│   ├── checklists/             # Best practices checklists
│   └── pattern-signatures/     # Pattern detection rules
├── templates/                   # Code templates
│   ├── extracted/              # Pattern templates (JSON)
│   └── generated/              # Framework-specific code (Python)
├── tests/                       # Test suite
├── examples/                    # Example implementations
└── docs/                        # Additional documentation
```

### Coding Standards

- **Python Style**: Follow PEP 8 guidelines
- **Type Hints**: Use type hints for all function signatures
- **Docstrings**: Include docstrings for all public functions and classes
- **Formatting**: Use ruff for code formatting (`ruff format .`)
- **Linting**: Run ruff linter (`ruff check .`)
- **Type Checking**: Run mypy (`mypy build/`)

### Naming Conventions

- **Files**: Use lowercase with underscores (`project_analyzer.py`)
- **Classes**: Use PascalCase (`ProjectAnalyzer`)
- **Functions**: Use lowercase with underscores (`analyze_project`)
- **Constants**: Use UPPERCASE with underscores (`MAX_RETRIES`)
- **Private**: Prefix with underscore (`_internal_function`)

---

## Documentation Standards

### Markdown Guidelines

1. **Follow Established Terminology**: Use terms defined in [GLOSSARY.md](GLOSSARY.md)
2. **Cross-Reference Documents**: Link to related documents using relative paths
3. **Include Practical Examples**: Provide code examples where applicable
4. **Update README**: When adding new documents, update the main README

### Pattern Documentation

When adding new agentic patterns (patterns 42+):

1. **Create Pattern File**: `XX-pattern-name.md` in root directory
2. **Include Sections**:
   - Overview
   - When to Use
   - Implementation Details
   - Code Examples (multiple frameworks if applicable)
   - Benefits and Trade-offs
   - Related Patterns
   - References

3. **Extract Template**: Use `ai-build extract-patterns --patterns XX-pattern-name`
4. **Generate Code**: Run `python generate_all_templates.py`
5. **Create Detection Signature**: Add `data/pattern-signatures/pattern-name.yaml`
6. **Update Documentation**: Add pattern to META_TOOLS_README.md

### Frontmatter Metadata

For documents processed by the build system, include YAML frontmatter:

```yaml
---
id: "unique-id"
title: "Document Title"
category: "patterns|guides|reference"
pattern_type: "workflow|architecture|integration|optimization"
portability: "universal|conditional|framework_specific"
dependencies:
  - "langchain"
  - "openai"
related_patterns:
  - "22-prompt-chaining"
  - "23-routing"
---
```

---

## Testing Guidelines

### Writing Tests

- **Location**: Place tests in `tests/` directory
- **Naming**: Test files should be named `test_*.py`
- **Structure**: Use pytest conventions
- **Coverage**: Aim for >80% code coverage
- **Markers**: Use pytest markers for categorization:
  - `@pytest.mark.slow` - For slow-running tests
  - `@pytest.mark.integration` - For integration tests

### Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/test_project_analyzer.py -v

# Run with coverage
pytest tests/ --cov=build --cov-report=html

# Run only fast tests (skip slow)
pytest tests/ -v -m "not slow"
```

### Test Structure

```python
"""
Unit tests for MyComponent.
"""
import pytest
from pathlib import Path
from build.src.my_module import MyComponent

class TestMyComponent:
    """Test MyComponent."""

    def setup_method(self):
        """Setup test fixtures."""
        self.component = MyComponent()

    def test_basic_functionality(self):
        """Test basic functionality."""
        result = self.component.do_something()
        assert result is not None

    @pytest.mark.asyncio
    async def test_async_operation(self):
        """Test async operation."""
        result = await self.component.async_operation()
        assert result.success
```

---

## Pull Request Process

### Before Submitting

1. **Run Tests**: Ensure all tests pass (`pytest tests/ -v`)
2. **Run Linters**: Fix any linting issues (`ruff check .`)
3. **Update Documentation**: Update relevant docs
4. **Update CHANGELOG**: Add entry to CHANGELOG.md
5. **Test Locally**: Test your changes in a clean environment

### PR Guidelines

1. **Title**: Use clear, descriptive titles
   - ✓ "Add guardrails pattern detection signature"
   - ✗ "Fix stuff"

2. **Description**: Include:
   - What changed and why
   - Related issues (if any)
   - Testing performed
   - Breaking changes (if any)

3. **Size**: Keep PRs focused and manageable
   - Aim for <500 lines changed
   - Split large changes into multiple PRs

4. **Commits**: Use clear commit messages
   - Format: `<type>: <description>`
   - Types: feat, fix, docs, test, refactor, style, chore
   - Example: `feat: add memory management pattern template`

### Review Process

1. **Automated Checks**: CI/CD pipeline will run automatically
2. **Code Review**: A maintainer will review your PR
3. **Feedback**: Address any requested changes
4. **Approval**: Once approved, your PR will be merged

### Example PR Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Documentation update
- [ ] Code refactoring
- [ ] Test addition/improvement

## Related Issues
Closes #123

## Testing
- [ ] Added/updated tests
- [ ] All tests pass locally
- [ ] Tested manually with: [describe]

## Checklist
- [ ] Code follows project style guidelines
- [ ] Documentation updated
- [ ] CHANGELOG.md updated
- [ ] No breaking changes (or documented)
```

---

## Questions or Issues?

- **Documentation**: Check existing guides and README
- **Bugs**: Open an issue with reproduction steps
- **Questions**: Open a discussion in GitHub Discussions
- **Security**: Report security issues privately to maintainers

---

## Recognition

Contributors will be recognized in:
- CHANGELOG.md for significant contributions
- GitHub contributors page
- Project documentation (where applicable)

Thank you for contributing to the AI Agent Development Framework!
