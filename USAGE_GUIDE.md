# Meta-Tools Usage Guide

## Table of Contents

1. [Getting Started](#getting-started)
2. [Tutorial 1: Analyzing Your First Project](#tutorial-1-analyzing-your-first-project)
3. [Tutorial 2: Implementing Best Practices](#tutorial-2-implementing-best-practices)
4. [Tutorial 3: Adding New Patterns](#tutorial-3-adding-new-patterns)
5. [Tutorial 4: Using with AI Assistants via MCP](#tutorial-4-using-with-ai-assistants-via-mcp)
6. [Advanced Usage](#advanced-usage)
7. [Troubleshooting](#troubleshooting)

---

## Getting Started

### Prerequisites

```bash
# Python 3.10+
python --version

# Install dependencies
pip install -r requirements.txt

# Optional: Install pytest for running tests
pip install pytest pytest-asyncio
```

### Verify Installation

```bash
# Test CLI
ai-build --version

# List available commands
ai-build --help
```

---

## Tutorial 1: Analyzing Your First Project

### Scenario
You have a simple chatbot project and want to understand its quality and identify improvement opportunities.

### Step 1: Project Structure

Let's say your project looks like this:
```
my-chatbot/
├── src/
│   ├── main.py
│   └── router.py
├── requirements.txt
└── README.md
```

### Step 2: Run Analysis

```bash
ai-build analyze my-chatbot
```

**Expected Output**:
```
Project Analysis
Analyzing: C:\Users\...\my-chatbot

Analysis Complete

             Project Overview
+-----------------------------------------+
| Metric        | Value                   |
|---------------+-------------------------|
| Project Path  | my-chatbot              |
| Project Type  | chatbot                 |
| Overall Score | 70.0/100                |
| Total Files   | 4                       |
| Python Files  | 2                       |
| Has Tests     | No                      |
| Has Docker    | No                      |
| Has CI/CD     | No                      |
+-----------------------------------------+

Tech Stack
Languages: python
Frameworks: langchain
Primary Framework: langchain

Detected Patterns (2)
  + Prompt Chaining (confidence: 50%)
  + Routing (confidence: 50%)

Missing Patterns (2)
  - 39-guardrails-safety
  - 29-memory-management

Recommendations (4)
  HIGH: Implement 39 Guardrails Safety
  HIGH: Implement 29 Memory Management
  HIGH: Add automated tests
  MEDIUM: Set up CI/CD pipeline
```

### Step 3: Understand the Results

**Overall Score (70/100)**:
- ✓ Has basic structure and framework
- ✗ Missing tests
- ✗ No Docker/containerization
- ✗ Missing production-ready patterns

**Detected Patterns**:
- Your chatbot uses prompt chaining
- Has some form of routing

**Key Improvements Needed**:
1. Add guardrails for safety
2. Implement memory management
3. Add tests
4. Set up CI/CD

---

## Tutorial 2: Implementing Best Practices

### Scenario
You want to validate your project against best practices and fix issues.

### Step 1: Run Best Practices Check

```bash
ai-build check my-chatbot --fix
```

**Expected Output**:
```
Best Practices Check
Project: C:\Users\...\my-chatbot

Check Complete

        Summary
+----------------------+
| Metric       | Count |
|--------------+-------|
| Total Checks | 27    |
| Passed       | 2     |
| Failed       | 25    |
| Warnings     | 0     |
| Auto-fixable | 14    |
+----------------------+

Issues by Severity
  Critical: 4
  High: 10
  Medium: 10
  Low: 1

Failed Checks (25)
  [AUTO-FIX] PII Detection (critical)
    Check if PII detection is implemented
    Fix: Implement Presidio for PII detection

  [AUTO-FIX] Retry Logic with Exponential Backoff (high)
    Retry failed operations with exponential backoff
    Fix: Add retry decorator (use tenacity library)

  [MANUAL] Automated Tests (high)
    Unit and integration tests exist
    Fix: Add pytest tests with good coverage

Auto-fix Commands
  $ pip install presidio-analyzer presidio-anonymizer
  $ pip install tenacity
  $ pip install structlog
  $ pip install opentelemetry-api opentelemetry-sdk
```

### Step 2: Apply Auto-Fixes

Run the suggested pip install commands:

```bash
pip install presidio-analyzer presidio-anonymizer
pip install tenacity
pip install structlog
pip install opentelemetry-api opentelemetry-sdk
```

### Step 3: Get Implementation Recommendations

```bash
ai-build recommend my-chatbot --show-steps
```

**Expected Output**:
```
Pattern Recommendations
Project: C:\Users\...\my-chatbot

Recommendations Generated

         Score Impact
+-----------------------------+
| Metric           | Value    |
|------------------+----------|
| Current Score    | 70.0/100 |
| Potential Score  | 85.0/100 |
| Improvement      | +15.0    |
| Estimated Effort | MEDIUM   |
+-----------------------------+

Quick Wins (1)
  > Structured Logging
    Priority: 8.5 | Impact: 60% | Effort: 20%
    Adds JSON logging for better observability

High Impact (2)
  * 39. Guardrails & Safety
    Priority: 9.2 | Impact: 80% | Effort: 50%

  * 29. Memory Management
    Priority: 8.8 | Impact: 70% | Effort: 45%

Implementation Plan

  #1 39. Guardrails & Safety
  Effort: MEDIUM | Impact: HIGH
  Steps:
    - Install Presidio for PII detection
    - Create input validation layer
    - Add prompt injection detection
    - Implement output filtering
    - Add rate limiting
```

### Step 4: Generate Implementation Code

```bash
ai-build implement 39-guardrails-safety my-chatbot
```

**Expected Output**:
```
Pattern Implementation
Pattern: 39-guardrails-safety
Project: C:\Users\...\my-chatbot
Output: C:\Users\...\my-chatbot

Detected framework: langchain

Generating langchain implementation...

[SUCCESS] Implementation Generated
Output file: my-chatbot\39-guardrails-safety-langchain.py
Lines of code: 96

Preview:
"""
39. Guardrails & Safety - LangChain Implementation

Implement checks for all inputs and outputs to detect harmful
content, PII, and injection attacks.
"""

from langchain.chains import LLMChain
from langchain.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from presidio_analyzer import AnalyzerEngine
from presidio_anonymizer import AnonymizerEngine
import re

class GuardrailsChain:
    """LangChain with input/output guardrails."""

    def __init__(self, llm):
        self.llm = llm
        self.analyzer = AnalyzerEngine()
        self.anonymizer = AnonymizerEngine()
...
```

### Step 5: Integrate Generated Code

1. Review the generated file: `my-chatbot/39-guardrails-safety-langchain.py`
2. Import and use the `GuardrailsChain` class in your main application:

```python
# my-chatbot/src/main.py
from guardrails_safety_langchain import GuardrailsChain

# Wrap your existing chain
safe_chain = GuardrailsChain(your_llm)
result = safe_chain.run(user_input)  # Automatically validated
```

### Step 6: Verify Improvements

```bash
ai-build analyze my-chatbot
```

**New Score**: 85/100 (improved from 70!)

---

## Tutorial 3: Adding New Patterns

### Scenario
You've developed a new agentic pattern and want to add it to the system.

### Step 1: Document the Pattern

Create `notebooklm-upload/42-custom-pattern.md`:

```markdown
# 42. Custom Pattern

## Overview
Description of your custom pattern...

## When to Use
- Use case 1
- Use case 2

## Implementation
```python
# Example implementation
class CustomPattern:
    def __init__(self):
        pass

    def execute(self):
        # Pattern logic
        pass
```

## Benefits
- Benefit 1
- Benefit 2

## Trade-offs
- Trade-off 1
- Trade-off 2
```

### Step 2: Extract the Pattern Template

```bash
ai-build extract-patterns --patterns 42-custom-pattern
```

This creates `templates/extracted/42-custom-pattern-template.json`.

### Step 3: Create Detection Signature

Create `data/pattern-signatures/custom-pattern.yaml`:

```yaml
detection_rules:
  imports:
    - "your_package.CustomPattern"

  class_patterns:
    - regex: "class\\s+CustomPattern"

  function_patterns:
    - regex: "def\\s+custom_.*"

  architectural_markers:
    - "CustomPattern"
    - "custom_handler"

  thresholds:
    low_confidence: 2
    medium_confidence: 4
    high_confidence: 6
```

### Step 4: Generate Code Templates

```bash
python generate_all_templates.py
```

This generates code for all 4 frameworks.

### Step 5: Test Pattern Detection

```bash
# Analyze a project that uses your pattern
ai-build analyze ./project-with-custom-pattern
```

You should see your pattern in the detected patterns list!

---

## Tutorial 4: Using with AI Assistants via MCP

### Scenario
You want to use Meta-Tools from Claude Desktop or other AI assistants.

### Step 1: Start the MCP Server

```bash
# In one terminal
python build/mcp_server.py
```

The server listens for MCP connections.

### Step 2: Configure Claude Desktop

Add to `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "ai-framework-builder": {
      "command": "python",
      "args": ["C:/path/to/build/mcp_server.py"],
      "env": {}
    }
  }
}
```

### Step 3: Use Meta-Tools from Claude

In Claude Desktop, you can now say:

**Example 1: Analyze Project**
```
User: "Analyze my chatbot project at C:\Users\me\my-chatbot"

Claude: [Uses analyze_project tool]
"I've analyzed your chatbot project. Here's what I found:

- Project Type: chatbot
- Overall Score: 70/100
- Detected Patterns: Prompt Chaining (50%), Routing (50%)
- Missing Patterns: Guardrails & Safety, Memory Management

Key recommendations:
1. [HIGH] Implement Guardrails & Safety for production readiness
2. [HIGH] Add Memory Management for better context handling
3. Add automated tests for reliability

Would you like me to generate implementation code for any of these patterns?"
```

**Example 2: Check Best Practices**
```
User: "Check best practices for my project"

Claude: [Uses check_best_practices tool]
"I've run 27 best practice checks on your project. Here are the results:

- Passed: 2
- Failed: 25
- Auto-fixable: 14

Critical Issues (4):
- PII Detection not implemented
- No input validation
- Missing authentication layer
- Secrets management needs improvement

I can generate auto-fix commands or implementation code for these issues. What would you like to do first?"
```

**Example 3: Generate Implementation**
```
User: "Generate guardrails implementation for my project"

Claude: [Uses generate_implementation tool with pattern_id="39-guardrails-safety"]
"I've generated a complete Guardrails & Safety implementation for your LangChain project.

The generated file (96 lines) includes:
- PII detection using Presidio
- Input validation
- Prompt injection protection
- Output filtering
- Rate limiting

I've saved it to: my-chatbot/39-guardrails-safety-langchain.py

Would you like me to explain how to integrate it into your existing code?"
```

---

## Advanced Usage

### Custom Checklist Creation

Create a custom checklist for your organization:

```yaml
# data/checklists/custom-org.yaml
checklist_id: "custom-org"
checklist_name: "Acme Corp Standards"
category: "organizational"

checks:
  - id: "company-header"
    name: "Company Copyright Header"
    description: "All files have company copyright header"
    severity: "medium"
    auto_fixable: false
    detection:
      patterns:
        - "Copyright.*Acme Corp"
    fix_suggestion: "Add copyright header to all source files"
    reference: "internal-standards.md"

  - id: "approved-libraries"
    name: "Only Approved Libraries"
    description: "Only use approved third-party libraries"
    severity: "high"
    auto_fixable: false
    detection:
      patterns:
        - "langchain"
        - "openai"
      anti_patterns:
        - "unapproved_lib"
    fix_suggestion: "Replace with approved alternatives"
    reference: "approved-libraries.md"
```

Then use it:

```bash
ai-build check ./my-project --checklists custom-org
```

### Batch Processing Multiple Projects

```bash
# Create a script to analyze multiple projects
for project in projects/*; do
    echo "Analyzing $project..."
    ai-build analyze "$project" > "reports/$(basename $project)-analysis.txt"
    ai-build check "$project" > "reports/$(basename $project)-checks.txt"
done
```

### CI/CD Integration

Add to your `.github/workflows/quality-check.yml`:

```yaml
name: Quality Check

on: [push, pull_request]

jobs:
  quality:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2

      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: '3.10'

      - name: Install Meta-Tools
        run: |
          pip install -r requirements.txt

      - name: Analyze Project
        run: |
          ai-build analyze . > analysis-report.txt
          cat analysis-report.txt

      - name: Check Best Practices
        run: |
          ai-build check . > check-report.txt
          cat check-report.txt

      - name: Upload Reports
        uses: actions/upload-artifact@v2
        with:
          name: quality-reports
          path: |
            analysis-report.txt
            check-report.txt
```

### Programmatic Usage

```python
import asyncio
from pathlib import Path
from build.src.meta_tools.project_analyzer import ProjectAnalyzer
from build.src.meta_tools.best_practices_checker import BestPracticesChecker
from build.src.meta_tools.pattern_matcher import PatternMatcher

async def analyze_and_improve(project_path: Path):
    """Complete analysis and improvement workflow."""

    # Step 1: Analyze
    analyzer = ProjectAnalyzer()
    analysis = await analyzer.analyze_project(project_path)

    print(f"Project Score: {analysis.overall_score}/100")

    # Step 2: Check
    checker = BestPracticesChecker()
    checks = await checker.check_project(project_path)

    print(f"Failed Checks: {checks.failed}")

    # Step 3: Recommend
    patterns = load_patterns()  # Load from templates
    matcher = PatternMatcher(patterns)
    recommendations = matcher.recommend_patterns(analysis)

    print(f"Top Recommendation: {recommendations.improvement_plan[0].pattern_name}")

    # Step 4: Generate
    top_pattern = recommendations.improvement_plan[0]
    generator = TemplateGenerator()
    code = generator.generate_langchain_code(
        patterns[top_pattern.pattern_id],
        {"project_name": project_path.name}
    )

    # Save generated code
    output_file = project_path / f"{top_pattern.pattern_id}-langchain.py"
    output_file.write_text(code, encoding='utf-8')

    print(f"Generated: {output_file}")

# Run
asyncio.run(analyze_and_improve(Path("./my-project")))
```

---

## Troubleshooting

### Issue: "Pattern not detected despite being present"

**Solution**: Adjust detection thresholds in `data/pattern-signatures/PATTERN.yaml`:

```yaml
thresholds:
  low_confidence: 1      # Lower threshold
  medium_confidence: 2
  high_confidence: 4
```

### Issue: "Auto-fix commands don't work"

**Cause**: Missing pip packages or network issues

**Solution**:
```bash
# Use --upgrade and --user flags
pip install --upgrade --user presidio-analyzer

# Or use conda if pip fails
conda install -c conda-forge presidio-analyzer
```

### Issue: "Generated code has syntax errors"

**Cause**: Template customization issue

**Solution**: Check context variables are correctly passed:

```python
context = {
    "project_name": "MyProject",
    "author": "Your Name",
    "description": "Project description"
}

code = generator.generate_langchain_code(pattern, context)
```

### Issue: "MCP server not connecting"

**Solution**:
1. Check server is running: `ps aux | grep mcp_server`
2. Check logs: `tail -f mcp_server.log`
3. Verify config path in Claude Desktop settings
4. Restart Claude Desktop

### Issue: "Tests failing"

**Solution**:
```bash
# Install test dependencies
pip install pytest pytest-asyncio

# Run specific test
pytest tests/test_project_analyzer.py::TestProjectAnalyzer::test_analyze_sample_project -v

# Check sample project exists
ls sample-external-project/
```

---

## Next Steps

1. **Start Simple**: Analyze a small project first
2. **Iterate**: Apply one improvement at a time
3. **Customize**: Add custom patterns and checklists for your needs
4. **Integrate**: Add to your CI/CD pipeline
5. **Contribute**: Share your patterns and improvements!

## Support

- **Documentation**: See META_TOOLS_README.md for full reference
- **GitHub Issues**: [Your Repo]/issues
- **Community**: [Your Discord/Slack]
