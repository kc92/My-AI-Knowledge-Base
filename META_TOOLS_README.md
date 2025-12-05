# Meta-Tools: AI-Powered Best Practices Transfer System

## Overview

The Meta-Tools system transforms a static AI knowledge base into an active transformation engine that can analyze external projects, identify improvement opportunities, and generate implementation code to apply best practices.

## Features

### 1. Project Analysis
- Automatically analyzes external projects for:
  - Project structure (files, directories, tests, Docker, CI/CD)
  - Tech stack detection (languages, frameworks, libraries)
  - Pattern detection (20 agentic patterns)
  - Overall quality scoring (0-100)
  - Missing patterns identification

### 2. Best Practices Validation
- Automated checks across 4 categories:
  - **Security/Safety** (7 checks): PII detection, input validation, prompt injection protection
  - **Reliability** (6 checks): Retry logic, error handling, timeout management
  - **Observability** (6 checks): Logging, tracing, metrics, monitoring
  - **Production Readiness** (8 checks): Tests, CI/CD, Docker, documentation

- 27 total automated checks
- Auto-fixable vs manual categorization
- Severity levels: critical, high, medium, low

### 3. Pattern Recommendations
- Intelligent pattern matching based on:
  - Project type (chatbot, agent, RAG system, pipeline, assistant)
  - Current tech stack
  - Detected vs missing patterns
  - Project maturity level

- Recommendations categorized as:
  - **Quick Wins**: High impact, low effort
  - **High Impact**: Significant improvements, moderate effort
  - **Long Term**: Strategic improvements, high effort

### 4. Code Generation
- Generates framework-specific implementation code
- Supports 4 frameworks:
  - **LangChain** - Sequential chains, tools, memory
  - **LangGraph** - State machines, conditional routing
  - **Pydantic AI** - Type-safe agents, structured outputs
  - **CrewAI** - Multi-agent collaboration

- 20 pattern templates × 4 frameworks = 80 code templates
- Auto-detects framework from project
- Customizable via context variables

## Architecture

```
┌─────────────────────────────────────────┐
│   Knowledge Base (74 docs)              │
│   + 20 Agentic Patterns                 │
│   + 27 Best Practice Checks             │
│   + Pattern Detection Signatures         │
└─────────────────────────────────────────┘
                  ↓
          ┌───────────────┐
          │   Meta-Tools  │
          └───────────────┘
                  ↓
    ┌──────────────────────────┐
    │ • ProjectAnalyzer        │
    │ • BestPracticesChecker   │
    │ • PatternMatcher         │
    │ • TemplateGenerator      │
    └──────────────────────────┘
                  ↓
    ┌──────────────────────────┐
    │     Interfaces           │
    │ • MCP Server (AI tools)  │
    │ • CLI Commands (human)   │
    └──────────────────────────┘
```

## Components

### ProjectAnalyzer
**Purpose**: Analyzes external projects comprehensively

**Key Features**:
- Structure analysis (files, directories, entry points)
- Tech stack detection (languages, frameworks, libraries)
- Pattern detection using signature matching
- Overall quality scoring
- Recommendation generation

**Usage**:
```python
from build.src.meta_tools.project_analyzer import ProjectAnalyzer

analyzer = ProjectAnalyzer()
report = await analyzer.analyze_project(Path("path/to/project"))

print(f"Project Type: {report.project_type}")
print(f"Overall Score: {report.overall_score}/100")
print(f"Detected Patterns: {len([p for p in report.detected_patterns if p.detected])}")
```

### BestPracticesChecker
**Purpose**: Validates projects against best practice checklists

**Key Features**:
- 27 automated checks across 4 categories
- Pattern and anti-pattern detection
- Auto-fix command generation
- Severity-based prioritization

**Usage**:
```python
from build.src.meta_tools.best_practices_checker import BestPracticesChecker

checker = BestPracticesChecker()
report = await checker.check_project(Path("path/to/project"))

print(f"Total Checks: {report.total_checks}")
print(f"Passed: {report.passed}")
print(f"Failed: {report.failed}")
print(f"Auto-fixable: {report.auto_fixable_count}")

# Generate fix commands
fix_commands = checker.generate_fix_commands(report)
for cmd in fix_commands:
    print(f"$ {cmd}")
```

### PatternMatcher
**Purpose**: Recommends patterns based on project analysis

**Key Features**:
- Relevance scoring (project type, tech stack, maturity)
- Priority calculation (impact / effort × relevance)
- Categorization (quick wins, high impact, long term)
- Implementation plan generation

**Usage**:
```python
from build.src.meta_tools.pattern_matcher import PatternMatcher

# Load patterns
patterns = load_patterns_from_templates()

# Get recommendations
matcher = PatternMatcher(patterns)
improvement_report = matcher.recommend_patterns(analysis_report)

print(f"Current Score: {improvement_report.current_score}/100")
print(f"Potential Score: {improvement_report.potential_score}/100")
print(f"Quick Wins: {len(improvement_report.quick_wins)}")
print(f"High Impact: {len(improvement_report.high_impact)}")
```

### TemplateGenerator
**Purpose**: Generates framework-specific implementation code

**Key Features**:
- 4 framework variants per pattern
- Context-based customization
- Syntactically valid Python output
- Includes documentation and examples

**Usage**:
```python
from build.src.pattern_templates import PatternTemplate, TemplateGenerator

generator = TemplateGenerator()
code = generator.generate_langchain_code(
    pattern,
    context={"project_name": "MyProject"}
)

# Save generated code
output_file.write_text(code, encoding='utf-8')
```

## Interfaces

### CLI Commands

#### 1. Analyze Project
```bash
ai-build analyze <project_path> [-v]

# Example
ai-build analyze ./my-chatbot --verbose
```

**Output**:
- Project overview (type, score, files)
- Tech stack (languages, frameworks)
- Detected patterns (with confidence)
- Missing patterns
- Recommendations

#### 2. Check Best Practices
```bash
ai-build check <project_path> [--fix] [--show-passed]

# Example
ai-build check ./my-chatbot --fix
```

**Output**:
- Summary (total, passed, failed, warnings)
- Issues by severity
- Results by category
- Auto-fix commands (with --fix)

#### 3. Get Recommendations
```bash
ai-build recommend <project_path> [-n MAX] [--show-steps]

# Example
ai-build recommend ./my-chatbot --show-steps
```

**Output**:
- Score impact (current vs potential)
- Quick wins
- High impact improvements
- Long term improvements
- Implementation plan

#### 4. Generate Implementation
```bash
ai-build implement <pattern_id> <project_path> [-f FRAMEWORK] [--dry-run]

# Example
ai-build implement 39-guardrails-safety ./my-chatbot --framework langchain
ai-build implement 34-retrieval-rag ./my-chatbot --dry-run
```

**Output**:
- Generated code file
- Framework auto-detection
- Code preview

### MCP Server Tools

The MCP server exposes 5 tools for AI assistants:

#### 1. `analyze_project`
**Input**:
```json
{
  "project_path": "/path/to/project"
}
```

**Output**: Project analysis report (JSON)

#### 2. `check_best_practices`
**Input**:
```json
{
  "project_path": "/path/to/project",
  "checklists": ["security", "reliability"]  // optional
}
```

**Output**: Best practices check report (JSON)

#### 3. `recommend_patterns`
**Input**:
```json
{
  "project_path": "/path/to/project",
  "max_recommendations": 10
}
```

**Output**: Pattern recommendations report (JSON)

#### 4. `generate_implementation`
**Input**:
```json
{
  "pattern_id": "39-guardrails-safety",
  "project_path": "/path/to/project",
  "framework": "langchain",  // optional: auto-detects
  "output_path": "/path/to/output"  // optional
}
```

**Output**: Generated code and metadata (JSON)

#### 5. `scaffold_improvements`
**Input**:
```json
{
  "project_path": "/path/to/project",
  "pattern_ids": ["39-guardrails-safety", "34-retrieval-rag"],
  "framework": "langchain"
}
```

**Output**: Multiple generated files (JSON)

## Patterns Library

### 20 Agentic Patterns

**Workflow Patterns**:
- 22. Prompt Chaining - Sequential prompt execution
- 23. Routing - Dynamic query routing
- 24. Parallelization - Concurrent task execution
- 27. Planning - Goal decomposition and planning
- 33. Human-in-the-Loop - Human feedback integration
- 37. Reasoning Techniques - Advanced reasoning (CoT, ReAct)
- 40. Prioritization - Task prioritization
- 41. Exploration & Discovery - Autonomous exploration

**Architecture Patterns**:
- 25. Reflection - Self-evaluation and refinement
- 28. Multi-Agent Collaboration - Agent coordination
- 32. Exception Handling & Recovery - Fault tolerance
- 35. Inter-Agent Communication - Agent messaging

**Integration Patterns**:
- 26. Tool Use - External tool integration
- 34. Retrieval (RAG) - Document retrieval and augmentation

**Optimization Patterns**:
- 29. Memory Management - Context and history management
- 30. Learning & Adaptation - Continuous improvement
- 31. Goal Setting & Monitoring - Goal tracking
- 36. Resource-Aware Optimization - Resource optimization
- 38. Evaluation & Monitoring - Performance monitoring
- 39. Guardrails & Safety - Safety and compliance

## Best Practices Checklists

### Security/Safety (7 checks)
- PII Detection
- Input Validation
- Prompt Injection Protection
- Output Filtering
- Secrets Management
- Rate Limiting
- Authentication

### Reliability (6 checks)
- Retry Logic with Exponential Backoff
- Comprehensive Error Handling
- Timeout Management
- Circuit Breaker Pattern
- Graceful Degradation
- Health Checks

### Observability (6 checks)
- Structured Logging
- Distributed Tracing
- Metrics Collection
- LLM Call Tracking
- Error Tracking Service
- Performance Monitoring

### Production Readiness (8 checks)
- Automated Tests
- CI/CD Pipeline
- Docker Containerization
- Dependency Management
- Configuration Management
- Documentation
- Caching Strategy
- Resource Limits

## Configuration

### Pattern Detection Signatures

Located in `data/pattern-signatures/`, these YAML files define how to detect each pattern:

```yaml
# Example: prompt-chaining.yaml
detection_rules:
  imports:
    - "langchain.chains"
    - "SequentialChain"
  class_patterns:
    - regex: "class\\s+\\w*Chain\\w*"
  function_patterns:
    - regex: "def\\s+\\w*_chain\\w*"
  architectural_markers:
    - "SequentialChain"
    - "SimpleSequentialChain"
  thresholds:
    low_confidence: 2
    medium_confidence: 4
    high_confidence: 6
```

### Best Practices Checklists

Located in `data/checklists/`, these YAML files define validation rules:

```yaml
# Example: security.yaml
checks:
  - id: "pii-detection"
    name: "PII Detection Implemented"
    description: "Check if PII detection is implemented"
    severity: "critical"
    auto_fixable: true
    detection:
      patterns:
        - "presidio"
        - "detect.*pii"
    fix_suggestion: "Implement Presidio for PII detection"
    reference: "39-guardrails-safety.md"
```

## Development

### Running Tests

```bash
# Install dependencies
pip install pytest pytest-asyncio

# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/test_project_analyzer.py -v

# Run integration tests
pytest tests/test_integration.py -v
```

### Adding New Patterns

1. Create markdown documentation in `notebooklm-upload/`
2. Extract pattern template:
   ```bash
   ai-build extract-patterns --patterns YOUR-PATTERN-ID
   ```
3. Generate code templates:
   ```bash
   python generate_all_templates.py
   ```
4. Create detection signature in `data/pattern-signatures/YOUR-PATTERN.yaml`
5. Test pattern detection

### Adding New Checklists

1. Create YAML checklist in `data/checklists/YOUR-CHECKLIST.yaml`
2. Define checks with:
   - ID, name, description
   - Severity level
   - Auto-fixable flag
   - Detection patterns/anti-patterns
   - Fix suggestion
   - Reference documentation
3. Test checklist validation

## Example Workflow

### Complete Analysis and Improvement

```bash
# Step 1: Analyze the project
ai-build analyze ./my-project --verbose

# Output shows:
# - Project Type: chatbot
# - Overall Score: 65/100
# - Detected: Prompt Chaining, Routing
# - Missing: Guardrails, Memory Management

# Step 2: Run best practices checks
ai-build check ./my-project --fix

# Output shows:
# - 25 failed checks
# - 14 auto-fixable
# - Auto-fix commands for missing dependencies

# Step 3: Get pattern recommendations
ai-build recommend ./my-project --show-steps

# Output shows:
# - Quick Win: Implement Guardrails (high impact, medium effort)
# - High Impact: Add Memory Management
# - Implementation steps for each

# Step 4: Generate implementation for top recommendation
ai-build implement 39-guardrails-safety ./my-project

# Output:
# - Generated: my-project/39-guardrails-safety-langchain.py
# - 96 lines of implementation code
# - Ready to integrate

# Step 5: Apply auto-fixes
pip install presidio-analyzer presidio-anonymizer
pip install tenacity
pip install structlog

# Step 6: Integrate generated code into project
# (Manual step: review and integrate generated files)

# Step 7: Re-analyze to verify improvements
ai-build analyze ./my-project

# Output shows improved score: 85/100
```

## Performance

- **Project Analysis**: 1-5 seconds for typical projects
- **Best Practices Check**: 2-10 seconds (27 checks)
- **Pattern Recommendation**: <1 second
- **Code Generation**: <1 second per pattern

## Limitations

- **Language Support**: Currently Python-only
- **Framework Support**: LangChain, LangGraph, Pydantic AI, CrewAI
- **Pattern Detection**: Signature-based (may have false positives/negatives)
- **Code Generation**: Templates require manual integration

## Roadmap

- [ ] Support for JavaScript/TypeScript projects
- [ ] More framework variants (AutoGen, etc.)
- [ ] Interactive improvement wizard
- [ ] Automated code integration
- [ ] CI/CD integration (GitHub Actions, etc.)
- [ ] Web-based UI
- [ ] Pattern marketplace

## License

[Your License Here]

## Contributing

Contributions welcome! Please see CONTRIBUTING.md for guidelines.

## Support

- GitHub Issues: [Your Repo]/issues
- Documentation: [Your Docs URL]
- Discord/Slack: [Your Community Link]
