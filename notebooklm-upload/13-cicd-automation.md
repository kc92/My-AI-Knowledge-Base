---
id: 13-cicd-automation
title: CI/CD Automation
category: agentic_pattern
pattern_type: safety
portability: conditional
applicability:
  project_types:
  - rag
  - automation
  tech_stack:
  - openai
  - python
  - rag
  maturity_level: intermediate
  use_cases:
  - '**'
reusability:
  universal: false
  conditional:
  - depends on project type
  customization_points: []
implementation_complexity: medium
best_for:
- '**'
dependencies: []
related_patterns:
- rag
anti_patterns: []
code_template_id: 13-cicd-automation-template
tags:
- rag
- agentic_pattern
- workflow
- vector
- embeddings
- memory
last_updated: '2025-12-04T20:49:02.121776'
---

# CI/CD Automation

## Overview

The project includes GitHub Actions workflows for automated building, validation, and deployment of the documentation knowledge base.

## Workflows

### 1. build.yml - Main Build Workflow

Triggers on:
- Push to main/master branches
- Pull requests to main/master
- Manual dispatch

```yaml
name: Build AI-Ready Documentation

on:
  push:
    branches: [main, master]
    paths:
      - '*.md'
      - 'build/**'
      - '.github/workflows/build.yml'
  pull_request:
    branches: [main, master]
  workflow_dispatch:
    inputs:
      build_embeddings:
        description: 'Build vector embeddings'
        type: boolean
        default: false
      build_graph:
        description: 'Build knowledge graph'
        type: boolean
        default: true
      embedding_provider:
        description: 'Embedding provider'
        type: choice
        options: [mock, local, openai]
        default: mock
```

**Jobs:**

1. **build** - Main build job
   - Checkout repository
   - Set up Python 3.11
   - Install dependencies
   - Lint code with ruff
   - Run tests
   - Build documentation
   - Validate outputs
   - Upload artifacts
   - Generate build summary

2. **deploy** - Deployment job (on main branch push)
   - Download artifacts
   - Optional GitHub Pages deployment
   - Create release on tags

### 2. validate-pr.yml - PR Validation

Triggers on:
- Pull request opened, synchronized, or reopened
- Only for markdown and build file changes

```yaml
name: Validate Pull Request

on:
  pull_request:
    types: [opened, synchronize, reopened]
    paths:
      - '*.md'
      - 'build/**'
```

**Steps:**
1. Checkout with full history
2. Set up Python
3. Install dependencies
4. Check changed markdown files
5. Validate each changed file (parse + transform)
6. Run tests
7. Build and compare
8. Comment on PR with build preview

**PR Comment Example:**
```markdown
## 🔍 Build Preview

This PR will update the AI-ready documentation:

| Metric | Value |
|--------|-------|
| Total Guides | 23 |
| Total Words | 76,759 |
| Chunks | 106 |
| Tokens | 28,589 |

✅ All validations passed
```

### 3. scheduled-rebuild.yml - Weekly Rebuild

Triggers on:
- Schedule: Sundays at midnight UTC
- Manual dispatch

```yaml
name: Scheduled Rebuild

on:
  schedule:
    - cron: '0 0 * * 0'  # Weekly on Sundays
  workflow_dispatch:
```

**Steps:**
1. Checkout repository
2. Set up Python
3. Install all dependencies
4. Full rebuild with all phases
5. Validate outputs
6. Generate statistics report
7. Upload build report and full outputs
8. Create issue on failure

**Statistics Report:**
```markdown
# Weekly Build Report

Generated: 2025-11-27T00:00:00Z

## Documentation Statistics

- **Guides**: 23
- **Total Words**: 76,759
- **Code Examples**: 596

## RAG Statistics

- **Chunks**: 106
- **Tokens**: 28,589

## Knowledge Graph

- **Nodes**: 1,697
- **Edges**: 1,910

## Entities

- **Total**: 146
- **Technologies**: 33
- **Concepts**: 20
- **Patterns**: 93
```

## Makefile

For local development convenience:

```makefile
# Setup
make install      # Install base dependencies
make install-all  # Install all dependencies (embeddings, graph, MCP)

# Build
make build        # Build Phase 1-2 (JSON, YAML, JSON-LD, search)
make build-full   # Build all phases (includes embeddings and graph)
make clean        # Remove generated files

# Development
make test         # Run tests
make lint         # Run linter
make watch        # Watch for changes and rebuild
make validate     # Validate generated outputs

# Query
make search q='your query'   # Search documentation
make query id=guide-id       # Query a specific guide
make entities                # List entities
make graph q='query'         # Graph-based query

# Server
make mcp-server   # Start MCP server
make stats        # Show statistics
```

**Examples:**
```bash
# Install and build
make install-all
make build-full

# Search for RAG
make search q='RAG implementation'

# Query a guide
make query id=memory-architecture-guide

# Start MCP server
make mcp-server
```

## Artifact Management

### Build Artifacts

| Artifact | Retention | Contents |
|----------|-----------|----------|
| `ai-ready-outputs` | 30 days | Full ai-ready directory |
| `ai-ready-full` | 30 days | Full outputs from scheduled rebuild |
| `build-report` | 90 days | Statistics report markdown |

### Accessing Artifacts

1. Go to Actions tab in GitHub
2. Select workflow run
3. Download from Artifacts section

## Deployment Options

### GitHub Pages

Enable by setting repository variable:
```
DEPLOY_TO_PAGES=true
```

Deploys to: `https://username.github.io/repo/ai-ready/`

### Releases

On git tags, creates a GitHub release with:
- `ai-ready/json/index.json`
- `ai-ready/search/bm25-index.json`
- `ai-ready/graph/knowledge-graph.json`

## Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `GITHUB_TOKEN` | Auto-provided by GitHub | No |
| `OPENAI_API_KEY` | For OpenAI embeddings | If using openai provider |
| `DEPLOY_TO_PAGES` | Enable Pages deployment | No |

## Workflow Inputs

### build.yml Manual Dispatch

| Input | Type | Default | Description |
|-------|------|---------|-------------|
| `build_embeddings` | boolean | false | Build vector embeddings |
| `build_graph` | boolean | true | Build knowledge graph |
| `embedding_provider` | choice | mock | Embedding provider |

### Running Manual Builds

1. Go to Actions tab
2. Select "Build AI-Ready Documentation"
3. Click "Run workflow"
4. Configure options
5. Click "Run workflow" button

## Failure Handling

### scheduled-rebuild.yml

On failure, creates a GitHub issue:
```markdown
Title: 🚨 Scheduled rebuild failed

The weekly scheduled rebuild failed.

**Workflow run**: [link to run]

Please investigate and fix the issue.

Labels: bug, build
```

## Best Practices

1. **Run tests locally before pushing**
   ```bash
   make test
   ```

2. **Validate outputs**
   ```bash
   make validate
   ```

3. **Check build locally**
   ```bash
   make build-full
   ```

4. **Review PR build preview** before merging

5. **Monitor scheduled rebuilds** for failures
