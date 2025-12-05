---
id: claude_code_cli_exhaustive_guide
title: 'Claude Code CLI: The Exhaustive Power User Guide (November 2025)'
category: tool_specific
portability: conditional
applicability:
  project_types:
  - agent
  - rag
  - chatbot
  - automation
  - analysis
  tech_stack:
  - langgraph
  - anthropic
  - python
  - typescript
  - fastapi
  - rag
  - vector_db
  maturity_level: advanced
  use_cases:
  - monorepo structure:**
  - code review
  - research
  - '`CLAUDE'
  - content generation
reusability:
  universal: false
  conditional:
  - depends on project type
  customization_points:
  - File Locations
  - Check
  - Claude Code with Plugins](https://www
  - status
  - comments without ticket references
implementation_complexity: high
best_for:
- monorepo structure:**
- code review
- research
dependencies: []
related_patterns:
- tool-use
- planning
- multi-agent
- rag
anti_patterns: []
tags:
- llm
- rag
- tools
- context
- memory
- workflow
- tool_specific
- vector
- agent
- embeddings
last_updated: '2025-12-04T20:49:02.981720'
---

# Claude Code CLI: The Exhaustive Power User Guide (November 2025)

The complete, definitive guide to mastering Claude Code CLI for maximum productivity and automation.

---

## Table of Contents

1. [Introduction & Overview](#introduction--overview)
2. [Installation & Setup](#installation--setup)
3. [CLI Command Reference](#cli-command-reference)
4. [Interactive Mode & Slash Commands](#interactive-mode--slash-commands)
5. [Configuration & Settings](#configuration--settings)
6. [CLAUDE.md Files](#claudemd-files)
7. [Checkpoints & Rollback](#checkpoints--rollback)
8. [Subagents & Parallel Execution](#subagents--parallel-execution)
9. [Hooks & Automation](#hooks--automation)
10. [MCP Integration](#mcp-integration)
11. [Headless Mode & CI/CD](#headless-mode--cicd)
12. [Plugins & Extensions](#plugins--extensions)
13. [Cost Optimization](#cost-optimization)
14. [Best Practices](#best-practices)
15. [Common Workflows](#common-workflows)
16. [Troubleshooting](#troubleshooting)
17. [Comparison with Alternatives](#comparison-with-alternatives)
18. [Advanced Techniques](#advanced-techniques)

---

## Introduction & Overview

### What is Claude Code CLI?

Claude Code is Anthropic's agentic coding tool that lives in your terminal, understands your codebase, and helps you code faster by executing routine tasks, explaining complex code, and handling git workflows - all through natural language commands.

**Official Repository:** [github.com/anthropics/claude-code](https://github.com/anthropics/claude-code)

### Key Features

**Terminal-First Design:**
- Deep codebase understanding through agentic search
- Multi-file context management (200K token window)
- Git integration with automatic workflow handling
- Natural language command interface

**Agentic Capabilities:**
- Autonomous task execution with multi-step planning
- Parallel subagent execution for complex workflows
- Background task management for long-running operations
- Checkpoint system for safe experimentation

**Integration Ecosystem:**
- Model Context Protocol (MCP) servers for tool integration
- Custom hooks for workflow automation
- Plugin system for extensibility
- GitHub Actions for CI/CD automation

### Claude Code vs Alternatives

| Feature | Claude Code | Cursor | Windsurf |
|---------|-------------|--------|----------|
| **Interface** | Terminal + IDE extensions | Full IDE (VS Code fork) | Full IDE |
| **Context** | 200K tokens (reliable) | 200K tokens | Auto-indexing |
| **Models** | Claude Opus 4.5, Sonnet 4.5, Haiku 4.5 | All frontier models | Multiple models |
| **Pricing** | Usage-based ($20-$200/mo) | $20-$200/mo | $15-$30/mo credits |
| **Strengths** | Deep reasoning, safe refactors, terminal workflows | Speed, model control, GUI | Polished chat, auto-indexing |
| **Best For** | Complex refactors, CLI power users, automation | Daily coding, familiar IDE | Front-end, mid-sized projects |

**Key insight:** Many developers use Claude Code for complex reasoning and large refactors while using Cursor/Windsurf for daily coding.

---

## Installation & Setup

### Installation Methods

#### Native Binary (Recommended)

**macOS, Linux, WSL:**
```bash
curl -fsSL https://claude.ai/install.sh | bash
```

**Windows PowerShell:**
```powershell
irm https://claude.ai/install.ps1 | iex
```

**Benefits:**
- Improved auto-updater stability
- Better performance
- Native OS integration

#### NPM Installation

```bash
npm install -g @anthropic-ai/claude-code
```

**⚠️ Important:** Avoid using `sudo npm install -g` to prevent permission and security risks.

### System Requirements

**Operating Systems:**
- macOS 10.15 or later
- Linux (Ubuntu 20.04+, Debian 10+, Alpine for native builds)
- Windows 10+ (via WSL or Git Bash)

**Hardware:**
- Minimum 4GB RAM (8GB+ recommended)
- Active internet connection
- Modern terminal (Bash, Zsh, Fish)

### Initial Authentication

After installation:

1. **Run verification:**
```bash
claude doctor
```

This checks your installation and displays version information.

2. **First run - OAuth authentication:**
```bash
claude
```

This opens a browser for one-time OAuth authentication with:
- Claude Max account ($20/month), or
- Anthropic Console account (API usage)

3. **Verify authentication:**
```bash
claude --version
claude /status
```

### Configuration Check

```bash
# Check installation type and version
claude doctor

# View configuration
claude /config

# Check API status
claude /status
```

---

## CLI Command Reference

### Core Commands

#### Starting Claude

```bash
# Start new session
claude

# Start with specific model
claude --model opus-4.5
claude --model sonnet-4.5
claude --model haiku-4.5

# Open specific project
claude --project ~/my-app
claude --project /absolute/path/to/project

# Resume most recent session
claude -c
claude --continue

# Resume specific session (interactive selector)
claude --resume

# Resume with continuation
claude --continue --print "Continue previous task"
```

#### System Prompts

```bash
# Custom system prompt (complete replacement)
claude --system-prompt "You are a senior TypeScript developer..."

# Load system prompt from file
claude --system-prompt-file ./prompts/senior-dev.txt

# Append to default system prompt (recommended)
claude --append-system-prompt "Always write tests for new functions"
```

**When to use each:**
- `--append-system-prompt`: Most use cases (adds to Claude Code's defaults)
- `--system-prompt-file`: Team consistency, version-controlled prompts
- `--system-prompt`: Complete control (removes all Claude Code defaults)

#### Headless Mode (Non-Interactive)

```bash
# Run single task and exit
claude -p "Fix all TypeScript errors"

# Output as JSON
claude -p "Analyze this codebase" --output-format json

# Stream JSON (for real-time parsing)
claude -p "Refactor auth module" --output-format stream-json

# Headless with verbose logging
claude -p "Run tests and fix failures" --verbose
```

#### Permission Management

```bash
# Skip all permission prompts (yolo mode)
claude --dangerously-skip-permissions

# Useful for CI/CD or trusted workflows
# ⚠️ Use cautiously - allows file edits and bash commands without approval
```

#### Debugging & Diagnostics

```bash
# Verbose output for debugging
claude --verbose

# Debug MCP connections
claude --mcp-debug

# Check installation
claude doctor
```

### MCP Server Management

```bash
# Add MCP server (user scope)
claude mcp add <name> <command> [parameters...]

# Examples:
claude mcp add filesystem -s user -- npx -y @modelcontextprotocol/server-filesystem ~/Documents

claude mcp add github -s user -e GITHUB_TOKEN=your-token -- npx -y @modelcontextprotocol/server-github

# List installed MCP servers
claude /mcp

# Remove MCP server
claude mcp remove <name>
```

### Advanced Flags

```bash
# Custom agents configuration
claude --agents '{"codeReviewer": {"model": "opus-4.5", "systemPrompt": "..."}}'

# Timeout for headless mode
claude -p "Complex task" --timeout 3600

# Set working directory
claude --dir /path/to/project

# Disable auto-update check
claude --no-update-check
```

---

## Interactive Mode & Slash Commands

### Essential Slash Commands

#### Session Management

```bash
/help           # Show all available commands
/exit           # Exit Claude (also: /quit)
/clear          # Clear conversation history (use frequently!)
/compact        # Summarize conversation to reduce tokens

# Session persistence
/export         # Export conversation for sharing
```

#### Configuration & Status

```bash
/config         # Open configuration interface (tabbed UI)
/status         # Show account and system information
/doctor         # Diagnose installation issues
/cost           # Display token usage and costs for session
/model          # Interactive model selector (Opus/Sonnet/Haiku)
```

#### Account Management

```bash
/login          # Switch Anthropic accounts
```

#### Project Setup

```bash
/init           # Generate CLAUDE.md project guide
/memory         # Edit project memory files (CLAUDE.md, etc.)
```

#### MCP Integration

```bash
/mcp            # View MCP server status
/mcp list       # List all configured MCP servers
```

#### Checkpoints (Rewind System)

```bash
/rewind         # Open rewind menu (restore code/conversation)

# Also available via keyboard:
# Press ESC ESC (double tap) to open rewind menu
```

**Rewind options:**
- Restore conversation only (keep code changes)
- Restore code only (keep conversation)
- Restore both code and conversation

#### Plugin Management

```bash
/plugin                          # Open plugin menu
/plugin marketplace add <repo>  # Add plugin marketplace
/plugin install <name>           # Install specific plugin
/plugin list                     # List installed plugins
```

### Custom Slash Commands

Create custom commands by adding markdown files to `.claude/commands/`:

```bash
# Directory structure:
.claude/
└── commands/
    ├── fix-types.md
    ├── review-pr.md
    └── deploy-staging.md
```

**Example: `.claude/commands/fix-types.md`**

```markdown
# Fix TypeScript Errors

Run the TypeScript compiler to check for errors:

```bash
npm run typecheck
```

For each error found:
1. Read the error message carefully
2. Navigate to the file and line number
3. Understand the root cause
4. Fix the error following our type conventions
5. Re-run typecheck to verify

After fixing all errors, run the test suite to ensure nothing broke.
```

**Usage:**
```bash
claude
> /fix-types
```

#### Global vs Project Commands

**Project commands** (`.claude/commands/`):
- Available only in the specific project
- Check into git for team sharing
- Project-specific workflows

**Global commands** (`~/.claude/commands/`):
- Available in all Claude sessions
- Personal productivity commands
- Cross-project utilities

### Keyboard Shortcuts (Interactive Mode)

```
ESC ESC        # Open rewind menu (double-tap ESC)
Ctrl+C         # Cancel current operation
Ctrl+D         # Exit Claude
Tab            # Toggle extended thinking on/off
```

### Interactive Mode Best Practices

1. **Use `/clear` frequently** - Start fresh between tasks to avoid token bloat
2. **Check `/cost` regularly** - Monitor token usage
3. **Leverage `/compact`** - Summarize long conversations
4. **Create custom commands** - For repeated workflows
5. **Enable extended thinking selectively** - Use Tab to toggle when needed

---

## Configuration & Settings

### Configuration File Locations

Claude Code uses a hierarchical configuration system:

```
~/.claude/
├── settings.json           # Global user settings (all projects)
├── claude.json             # CLI-managed config (being deprecated)
└── commands/               # Global custom commands

<project>/.claude/
├── settings.json           # Project settings (shared, checked in)
├── settings.local.json     # Local overrides (not checked in)
├── commands/               # Project-specific commands
└── hooks/                  # Project automation hooks
```

### Global Settings (`~/.claude/settings.json`)

```json
{
  "defaultModel": "sonnet-4.5",
  "spinnerTipsEnabled": true,
  "theme": "dark",
  "customApiKeyResponses": {
    "approved": ["abc...xyz"],
    "rejected": []
  },
  "shiftEnterKeyBindingInstalled": true,
  "hasCompletedOnboarding": true
}
```

### Project Settings (`.claude/settings.json`)

```json
{
  "permissions": {
    "allowedTools": ["Read", "Write", "Bash"],
    "allowedCommands": ["npm", "git", "pytest"],
    "blockedCommands": ["rm -rf", "curl", "wget"],
    "allowedPaths": ["./src", "./tests", "./docs"],
    "blockedPaths": [".env", "secrets.json", "./prod-data"]
  },
  "spinnerTipsEnabled": false,
  "defaultModel": "opus-4.5"
}
```

### Permission Configuration

**Whitelist approach (recommended for teams):**

```json
{
  "permissions": {
    "allowedTools": ["Read"],           // Start restrictive
    "allowedCommands": ["npm", "git"],  // Only safe commands
    "allowedPaths": ["./src", "./tests"] // Only necessary directories
  }
}
```

**Blacklist approach (for personal use):**

```json
{
  "permissions": {
    "deny": {
      "commands": ["rm -rf", "dd", "mkfs"],
      "paths": [".env", "*.key", "secrets/"]
    }
  }
}
```

### Environment Variables

```bash
# Authentication
export ANTHROPIC_AUTH_TOKEN="your-token"

# API Configuration
export ANTHROPIC_BASE_URL="https://api.anthropic.com"
export API_TIMEOUT_MS=60000

# Proxy Settings
export HTTP_PROXY="http://proxy.company.com:8080"
export HTTPS_PROXY="https://proxy.company.com:8080"

# Debugging
export CLAUDE_DEBUG=true
export CLAUDE_LOG_LEVEL=debug
```

### Model Selection

Configure default model globally or per-project:

```bash
# Via command line
claude --model opus-4.5

# In interactive mode
> /model
# Opens interactive selector
```

**Model selection strategy:**
- **Haiku 4.5**: Simple queries, real-time applications (cheapest)
- **Sonnet 4.5**: Default for most work (balanced cost/performance)
- **Opus 4.5**: Complex refactors, architectural decisions (most capable)

---

## CLAUDE.md Files

### What is CLAUDE.md?

`CLAUDE.md` is Claude Code's "constitution" - a special markdown file that Claude automatically reads when starting a session. It provides persistent context about your project without consuming conversation tokens.

### File Format

No required format - standard Markdown works. Keep it concise and human-readable.

**Recommended sections:**

```markdown
# Project Name

## Tech Stack
- Framework: Next.js 14
- Language: TypeScript 5.3
- Styling: Tailwind CSS 3.4
- Database: PostgreSQL 15
- ORM: Prisma 5.7

## Project Structure
```
src/
├── app/          # Next.js app router
├── components/   # Reusable UI components
├── lib/          # Core business logic
├── db/           # Database schema and migrations
└── utils/        # Helper functions
```

## Commands
- `npm run dev` - Start dev server
- `npm run build` - Build for production
- `npm run typecheck` - Run TypeScript compiler
- `npm run test` - Run test suite
- `npm run lint` - Run ESLint

## Code Style
- Use ES modules (import/export), not CommonJS
- Destructure imports when possible: `import { foo } from 'bar'`
- Prefer functional components with hooks
- Use `const` for immutable values, `let` for mutable

## Workflow
- Always run `npm run typecheck` after code changes
- Write tests for new features in `__tests__` directories
- Use conventional commits: `feat:`, `fix:`, `docs:`, etc.
- Never commit directly to `main` - use feature branches

## Architecture Decisions
- API routes in `src/app/api/`
- Server components by default, client components only when needed
- Database queries through Prisma, never raw SQL
- Authentication via NextAuth.js

## Constraints
- Never modify files in `node_modules/`
- Don't commit `.env` files (use `.env.example` template)
- Keep components under 200 lines (split if larger)
- Maximum function length: 50 lines
```

### File Locations (Hierarchy)

Claude searches for CLAUDE.md files in this order:

1. **Current directory**: `./CLAUDE.md`
2. **Parent directories**: `../CLAUDE.md`, `../../CLAUDE.md`, etc.
3. **Monorepo support**: Multiple CLAUDE.md files at different levels

**Example monorepo structure:**

```
root/
├── CLAUDE.md                    # Root-level instructions
├── packages/
│   ├── web-app/
│   │   └── CLAUDE.md           # Web app specific
│   └── api/
│       └── CLAUDE.md           # API specific
```

When running `claude` from `root/packages/web-app/`, Claude reads:
- `root/packages/web-app/CLAUDE.md` (most specific)
- `root/CLAUDE.md` (general project info)

### CLAUDE.local.md (Personal Overrides)

For personal preferences not shared with team:

```bash
# Create local overrides
touch CLAUDE.local.md

# Add to .gitignore
echo "CLAUDE.local.md" >> .gitignore
```

**Example `CLAUDE.local.md`:**

```markdown
# Personal Preferences

## My Workflow
- I prefer verbose commit messages
- Always run tests before committing
- Use `npm` instead of `yarn` or `pnpm`

## Custom Aliases
- Use `nr` as shorthand for `npm run`
- Use `gc` for `git commit`
```

### Best Practices

**DO:**
- ✅ Keep it concise (1-3 pages max)
- ✅ Update when architecture changes
- ✅ Include commands that aren't obvious
- ✅ Document non-standard conventions
- ✅ List critical constraints
- ✅ Check into git (share with team)

**DON'T:**
- ❌ Include implementation details (that's what code is for)
- ❌ Write a novel (Claude has 200K context, but be respectful)
- ❌ Duplicate information already in README
- ❌ Include secrets or sensitive data
- ❌ Over-specify trivial things

### Real-World Examples

**Example 1: Credit Union Core Banking App**

```markdown
# TrueCore Banking Platform

## Tech Stack
- Backend: Python 3.11, FastAPI
- Database: PostgreSQL 15 with Temporal Tables
- ORM: SQLAlchemy 2.0
- Testing: pytest
- Core Banking: Symitar integration via SymXchange API

## Regulatory Requirements
- All loan calculations must be auditable (log to audit_trail table)
- PII must never be logged in plain text
- BSA/AML thresholds: $10,000 (CTR), $3,000-5,000 (suspicious activity)
- Fair Lending: All decision factors must be documented

## Critical Commands
- `pytest -v` - Run full test suite (required before PR)
- `python scripts/audit_check.py` - Verify audit trail completeness
- `python scripts/compliance_scan.py` - Check for compliance violations

## Code Patterns
- All database operations through `db.repository` layer
- Member PII accessed only through `member.secure_data` property
- Loan decisions require `@audit_log` decorator
- Never use `SELECT *` - always specify columns

## Constraints
- NEVER modify `core_banking_tables` directly (read-only)
- NEVER delete audit trail records (retention: 7 years)
- NEVER bypass `compliance_middleware` checks
- Maximum loan amount without approval: $250,000
```

**Example 2: Multi-Agent Research Tool**

```markdown
# Research Assistant Agent

## Architecture
- Multi-agent system using LangGraph
- Agents: Researcher, Synthesizer, Fact-Checker, Writer
- Vector DB: Qdrant for knowledge storage
- LLM: Claude Sonnet 4.5

## Agent Workflows
1. Researcher: Gathers information from web + internal docs
2. Synthesizer: Combines findings into coherent summary
3. Fact-Checker: Verifies claims against sources
4. Writer: Generates final report with citations

## Commands
- `python -m agents.cli research "topic"` - Start research workflow
- `python -m agents.cli verify "claim"` - Fact-check specific claim

## Code Style
- All agents inherit from `BaseAgent` class
- Use `@agent_tool` decorator for tool definitions
- State management through `AgentState` dataclass
- Error handling: Always catch and log, never crash

## Testing
- Unit tests: `tests/unit/agents/`
- Integration tests: `tests/integration/workflows/`
- Use `@pytest.mark.agent` for agent-specific tests
```

---

## Checkpoints & Rollback

### Checkpoint System Overview

Claude Code v2.0.0 introduced `/rewind` - a built-in checkpoint system that allows restoring code and conversation to previous states **without relying on git**.

**Key insight:** Checkpoints complement git (not replace it). Think of checkpoints as "local undo" and git as "permanent history".

### How Checkpoints Work

**Automatic tracking:**
- Claude creates checkpoints automatically before each file edit
- Tracks both code changes and conversation state
- Session-scoped (not persisted between Claude runs)

**What gets tracked:**
- ✅ Files edited within the current session
- ✅ File content before each edit
- ✅ Conversation history
- ❌ Files modified by bash commands (`rm`, `mv`, `cp`)
- ❌ Manual changes outside Claude Code
- ❌ Concurrent edits from other tools (unless same files)

### Using the Rewind System

#### Opening Rewind Menu

**Method 1: Slash command**
```bash
> /rewind
```

**Method 2: Keyboard shortcut**
```
Press ESC ESC (double-tap ESC key)
```

#### Rewind Options

1. **Conversation only**: Rewind to a previous user message while keeping code changes
2. **Code only**: Revert file changes while keeping the conversation
3. **Both**: Restore both code and conversation to a prior point

**Example workflow:**

```
You: "Refactor the authentication system"
Claude: [Makes 15 file changes]
You: "Actually, the login flow is broken now"
You: ESC ESC (open rewind)
     Select: "Code only" → Back to checkpoint before refactor
     Keep conversation: Continue discussing alternative approach
```

### Checkpoint vs Git Workflow

**Use checkpoints for:**
- ✅ Quick experimentation ("try this approach")
- ✅ Mid-conversation rollbacks
- ✅ Undoing recent changes (< 1 hour)
- ✅ Testing different implementations

**Use git for:**
- ✅ Permanent version history
- ✅ Collaboration and code review
- ✅ Branch-based workflows
- ✅ Long-term archival

**Recommended workflow:**

```bash
# 1. Start work with clean git state
git status  # Should be clean or on feature branch

# 2. Use Claude with checkpoints
claude
> "Implement new payment gateway"
> [Claude makes changes, auto-checkpoints]
> "Let me try a different approach"
> /rewind → Restore code
> "Use Stripe instead of PayPal"

# 3. Once satisfied, commit to git
git add .
git commit -m "feat: add Stripe payment gateway"

# 4. For committed work needing rollback, use git
git revert <commit>  # Maintains clean PR history
```

### Git Integration via CLAUDE.md

For automatic git-based checkpointing, add this to CLAUDE.md:

```markdown
## Checkpoint Rule

Before making any code changes, create a git commit checkpoint:

1. Run `git add -A`
2. Run `git commit -m "checkpoint: before [description]"`
3. Proceed with changes
4. If changes are successful, amend checkpoint commit
5. If changes need rollback, run `git reset HEAD~1`

This ensures all changes are tracked in git for safety.
```

**Source:** [CLAUDE.md rule for Git-based Undo](https://gist.github.com/sohei1l/f19cc1d91320db9db3a6cb7c63b312e6)

### Checkpoint Limitations

**Important limitations to understand:**

1. **Bash command modifications not tracked:**
```bash
# These file operations CANNOT be undone via /rewind:
> "Remove all test files"
Claude runs: rm tests/*.test.ts
# Checkpoint won't restore deleted files
```

**Workaround:** Restrict bash operations or use hooks to intercept destructive commands.

2. **Manual edits outside Claude:**
```
# You manually edit file.ts in VS Code
# Claude then edits file.ts
# /rewind only restores Claude's changes, not yours
```

3. **Session-scoped only:**
```bash
# Session 1: Make changes, create checkpoints
> exit

# Session 2: Start new session
> /rewind  # Previous checkpoints are GONE
```

### Community Checkpoint Tools

**ccundo** - Third-party tool for enhanced checkpoint management:

```bash
npm install -g ccundo

# Automatic git-based checkpoints
ccundo watch

# Manual checkpoint creation
ccundo save "before-refactor"

# Restore checkpoint
ccundo restore "before-refactor"
```

**Source:** [ccundo - Restore Checkpoint for Claude Code](https://apidog.com/blog/ccundo/)

---

## Subagents & Parallel Execution

### What Are Subagents?

Subagents are lightweight Claude instances that run in parallel via the Task Tool, indicated by output like `Task(Performing task X)`.

**Key characteristics:**
- Each has its own 200K context window
- Runs independently (parallel execution)
- Primarily used for read operations (search, analyze, research)
- Can write, but Claude uses cautiously to avoid conflicts

### How Subagents Work

**Example: Parallel codebase exploration**

```
You: "Explore the codebase using 4 tasks in parallel. Each agent should explore different directories."

Claude spawns:
- Task 1: Analyze src/frontend/
- Task 2: Analyze src/backend/
- Task 3: Analyze src/database/
- Task 4: Analyze tests/

Output:
Task(Analyzing frontend structure)
Task(Analyzing backend API routes)
Task(Analyzing database schemas)
Task(Analyzing test coverage)

[All complete in parallel, results synthesized]
```

### Subagent Execution Model

**Batch execution:**
- Claude executes subagents in parallel batches
- Waits for all tasks in current batch to complete
- Then starts next batch
- Prevents overwhelming the system

**Example:**

```
Prompt: "Research 10 API endpoints in parallel"

Batch 1 (4 parallel):
- Task 1: /api/users
- Task 2: /api/orders
- Task 3: /api/products
- Task 4: /api/auth

Batch 2 (4 parallel):
- Task 5: /api/payments
- Task 6: /api/shipping
- Task 7: /api/analytics
- Task 8: /api/webhooks

Batch 3 (2 parallel):
- Task 9: /api/notifications
- Task 10: /api/admin
```

### Optimal Subagent Usage

**Best practices for orchestration:**

```
You: """
Analyze this codebase for security vulnerabilities:

Step 1: Create 4 read-only tasks to scan:
  - Task A: Authentication and authorization code
  - Task B: Database query construction
  - Task C: User input handling
  - Task D: API endpoint validation

Step 2: Each task should:
  - Search for common vulnerability patterns
  - Extract code examples
  - Report findings with file:line references

Step 3: After all tasks complete:
  - Synthesize findings into priority list
  - Suggest fixes for critical issues
"""
```

**Key insight:** Explicitly tell Claude which steps will use subagents, similar to programming with threads.

### Context Window Advantage

**Problem:** Large codebases exceed 200K token context

**Solution:** Subagents provide additional context capacity

```
Main agent context: 200K tokens (coordination)
  ├─ Subagent 1: 200K tokens (frontend analysis)
  ├─ Subagent 2: 200K tokens (backend analysis)
  └─ Subagent 3: 200K tokens (database analysis)

Effective total: 800K tokens
```

### Read vs Write Operations

**Read operations (safe for parallel execution):**
- ✅ File searching
- ✅ Code analysis
- ✅ Pattern detection
- ✅ Web research
- ✅ Documentation lookup

**Write operations (Claude uses cautiously):**
- ⚠️ File editing (risk of conflicts)
- ⚠️ Git operations (can create race conditions)
- ⚠️ Database modifications

**Example: Safe parallel writes**

```
You: """
Create new test files for these modules (no editing existing files):

Subagent 1: Create tests/auth.test.ts
Subagent 2: Create tests/api.test.ts
Subagent 3: Create tests/db.test.ts
Subagent 4: Create tests/utils.test.ts

All files are new, no conflicts possible.
"""
```

### Custom Subagent Configuration

Via `--agents` flag:

```bash
claude --agents '{
  "codeReviewer": {
    "model": "opus-4.5",
    "systemPrompt": "You are a senior code reviewer. Focus on security, performance, and maintainability.",
    "tools": ["Read", "Grep"]
  },
  "testWriter": {
    "model": "sonnet-4.5",
    "systemPrompt": "You write comprehensive tests following TDD principles.",
    "tools": ["Read", "Write"]
  },
  "docGenerator": {
    "model": "haiku-4.5",
    "systemPrompt": "You generate clear, concise documentation.",
    "tools": ["Read", "Write"]
  }
}'
```

### Parallel Execution Patterns

**Pattern 1: Map-Reduce**

```
You: """
Analyze all 50 API endpoints:

Map phase (10 subagents, each handles 5 endpoints):
- Extract: Method, path, parameters, auth requirements
- Analyze: Security, error handling, documentation

Reduce phase (main agent):
- Combine all findings
- Identify patterns
- Generate summary report
"""
```

**Pattern 2: Specialist Agents**

```
You: """
Implement feature: User profile editing

Subagent 1 (Frontend Specialist): React components
Subagent 2 (Backend Specialist): API endpoints
Subagent 3 (Database Specialist): Schema migrations
Subagent 4 (Test Specialist): Integration tests

Main agent: Coordinate, ensure interfaces match
"""
```

**Pattern 3: Divide and Conquer**

```
You: """
Migrate codebase from JavaScript to TypeScript:

Phase 1 (Parallel):
- Subagent 1: Convert src/components/ (20 files)
- Subagent 2: Convert src/utils/ (15 files)
- Subagent 3: Convert src/hooks/ (10 files)
- Subagent 4: Convert src/api/ (25 files)

Phase 2 (Sequential):
- Main agent: Fix type errors
- Main agent: Update tsconfig.json
- Main agent: Run tests, fix issues
"""
```

### Monitoring Subagent Activity

During execution, Claude shows subagent status:

```
Task(Analyzing authentication module) - In progress...
Task(Searching for SQL injection vulnerabilities) - Complete (3 found)
Task(Reviewing error handling) - In progress...
Task(Checking input validation) - Complete (5 issues)

Synthesizing results from 4 subagents...
```

### Subagent Cost Implications

**Each subagent consumes tokens:**

```
Main agent: 5,000 tokens
Subagent 1: 10,000 tokens
Subagent 2: 10,000 tokens
Subagent 3: 10,000 tokens
Subagent 4: 10,000 tokens

Total: 45,000 tokens (vs 5,000 for sequential)
```

**Cost-benefit analysis:**
- ✅ Faster completion (4x speedup)
- ✅ Better results (independent analysis)
- ❌ Higher token cost (4x subagent overhead)

**When to use subagents:**
- Complex tasks benefiting from parallel work
- Large codebases needing multi-perspective analysis
- Time-sensitive workflows
- Not for simple, sequential tasks

---

## Hooks & Automation

### What Are Claude Code Hooks?

Hooks are user-defined shell commands that execute automatically at specific points in Claude Code's lifecycle, providing deterministic control over behavior instead of relying on LLM compliance.

**Official Documentation:** [Get started with Claude Code hooks](https://docs.claude.com/en/docs/claude-code/hooks-guide)

### Hook Types

#### 1. PreToolUse Hook

**Runs before tool calls - can block them**

**Use cases:**
- Validate inputs before file edits
- Block modifications to protected files
- Log all commands for audit trail
- Enforce coding standards

**Example: Block production file edits**

`.claude/hooks/pre-tool-use.sh`:

```bash
#!/bin/bash

# Parse tool use JSON from stdin
TOOL_JSON=$(cat)
TOOL_NAME=$(echo "$TOOL_JSON" | jq -r '.tool')
FILE_PATH=$(echo "$TOOL_JSON" | jq -r '.path // empty')

# Block writes to production files
if [[ "$TOOL_NAME" == "Write" ]] && [[ "$FILE_PATH" =~ ^prod/ ]]; then
    echo "ERROR: Cannot modify production files directly" >&2
    exit 1
fi

# Block dangerous bash commands
if [[ "$TOOL_NAME" == "Bash" ]]; then
    COMMAND=$(echo "$TOOL_JSON" | jq -r '.command')
    if [[ "$COMMAND" =~ rm.*-rf|dd|mkfs ]]; then
        echo "ERROR: Dangerous command blocked: $COMMAND" >&2
        exit 1
    fi
fi

# Allow by default
exit 0
```

**Make executable:**
```bash
chmod +x .claude/hooks/pre-tool-use.sh
```

#### 2. PermissionRequest Hook

**Runs when permission dialog is shown - can auto-approve/deny**

**Use cases:**
- Auto-approve safe operations
- Auto-deny sensitive operations
- Custom permission logic based on context

**Example: Auto-approve safe commands**

`.claude/hooks/permission-request.sh`:

```bash
#!/bin/bash

PERMISSION_JSON=$(cat)
OPERATION=$(echo "$PERMISSION_JSON" | jq -r '.operation')
TARGET=$(echo "$PERMISSION_JSON" | jq -r '.target')

# Auto-approve read operations
if [[ "$OPERATION" == "read" ]]; then
    echo "ALLOW"
    exit 0
fi

# Auto-approve safe commands
SAFE_COMMANDS=("npm install" "git status" "pytest" "npm test")
for cmd in "${SAFE_COMMANDS[@]}"; do
    if [[ "$TARGET" == "$cmd"* ]]; then
        echo "ALLOW"
        exit 0
    fi
done

# Everything else requires manual approval
echo "ASK"
exit 0
```

#### 3. SessionEnd Hook

**Runs when Claude Code session ends**

**Use cases:**
- Clean up temporary files
- Generate session reports
- Commit work-in-progress
- Send notifications

**Example: Auto-commit at session end**

`.claude/hooks/session-end.sh`:

```bash
#!/bin/bash

# Check if there are uncommitted changes
if [[ -n $(git status --porcelain) ]]; then
    echo "Uncommitted changes found. Creating WIP commit..."

    git add -A
    git commit -m "WIP: Auto-commit at session end [$(date)]"

    echo "WIP commit created: $(git rev-parse HEAD)"
fi

# Generate session summary
echo "Session summary:"
echo "- Duration: $CLAUDE_SESSION_DURATION seconds"
echo "- Tokens used: $CLAUDE_TOKENS_USED"
echo "- Files modified: $(git diff --name-only HEAD~1 | wc -l)"
```

### Real-World Hook Examples

#### Example 1: Auto-format on file write

`.claude/hooks/pre-tool-use.sh`:

```bash
#!/bin/bash

TOOL_JSON=$(cat)
TOOL_NAME=$(echo "$TOOL_JSON" | jq -r '.tool')
FILE_PATH=$(echo "$TOOL_JSON" | jq -r '.path // empty')

# If writing a TypeScript file, format it
if [[ "$TOOL_NAME" == "Write" ]] && [[ "$FILE_PATH" =~ \.tsx?$ ]]; then
    echo "Auto-formatting TypeScript file: $FILE_PATH"
    npx prettier --write "$FILE_PATH" 2>&1
fi

exit 0
```

#### Example 2: Command logging for audit

`.claude/hooks/pre-tool-use.sh`:

```bash
#!/bin/bash

TOOL_JSON=$(cat)
TOOL_NAME=$(echo "$TOOL_JSON" | jq -r '.tool')

# Log all bash commands to audit trail
if [[ "$TOOL_NAME" == "Bash" ]]; then
    COMMAND=$(echo "$TOOL_JSON" | jq -r '.command')
    TIMESTAMP=$(date -u +"%Y-%m-%dT%H:%M:%SZ")

    echo "[$TIMESTAMP] Bash command: $COMMAND" >> .claude/audit.log
fi

exit 0
```

#### Example 3: Prevent .env file exposure

`.claude/hooks/pre-tool-use.sh`:

```bash
#!/bin/bash

TOOL_JSON=$(cat)
TOOL_NAME=$(echo "$TOOL_JSON" | jq -r '.tool')
FILE_PATH=$(echo "$TOOL_JSON" | jq -r '.path // empty')

# Block reading .env files
if [[ "$TOOL_NAME" == "Read" ]] && [[ "$FILE_PATH" =~ \.env ]]; then
    echo "ERROR: Cannot read .env files for security" >&2
    exit 1
fi

exit 0
```

#### Example 4: Custom notifications

`.claude/hooks/session-end.sh`:

```bash
#!/bin/bash

# Send Slack notification with session summary
curl -X POST https://slack.com/api/chat.postMessage \
  -H "Authorization: Bearer $SLACK_BOT_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{
    \"channel\": \"#dev-notifications\",
    \"text\": \"Claude Code session completed\",
    \"blocks\": [{
      \"type\": \"section\",
      \"text\": {
        \"type\": \"mrkdwn\",
        \"text\": \"*Claude Code Session Summary*\n• Tokens: $CLAUDE_TOKENS_USED\n• Duration: ${CLAUDE_SESSION_DURATION}s\"
      }
    }]
  }"
```

### Hook Configuration in Settings

Enable/disable hooks via `.claude/settings.json`:

```json
{
  "hooks": {
    "enabled": true,
    "preToolUse": ".claude/hooks/pre-tool-use.sh",
    "permissionRequest": ".claude/hooks/permission-request.sh",
    "sessionEnd": ".claude/hooks/session-end.sh"
  }
}
```

### Debugging Hooks

```bash
# Enable hook debugging
export CLAUDE_HOOK_DEBUG=true

# Run Claude with verbose output
claude --verbose

# Check hook logs
tail -f ~/.claude/logs/hooks.log
```

### Hook Best Practices

**DO:**
- ✅ Keep hooks fast (< 1 second execution)
- ✅ Handle errors gracefully
- ✅ Log hook activity for debugging
- ✅ Test hooks independently before using with Claude
- ✅ Document hook behavior in CLAUDE.md

**DON'T:**
- ❌ Make hooks that require user input (use ASK, not READ)
- ❌ Assume specific environment variables
- ❌ Block hooks on network calls (use timeouts)
- ❌ Forget to chmod +x your hook scripts
- ❌ Create hooks with side effects that can't be undone

### Community Hook Examples

**Awesome Claude Code repository:** [github.com/hesreallyhim/awesome-claude-code](https://github.com/hesreallyhim/awesome-claude-code)

Contains dozens of production-ready hook examples for:
- Code quality enforcement
- Security scanning
- Cost tracking
- Performance monitoring
- Custom workflows

---

## MCP Integration

### What is MCP (Model Context Protocol)?

MCP is an open-source standard for connecting AI assistants to external tools and data sources. Claude Code can connect to hundreds of MCP servers for extended capabilities.

**Official Introduction:** [Introducing the Model Context Protocol](https://www.anthropic.com/news/model-context-protocol)

### Why Use MCP?

**Without MCP:**
- Limited to built-in tools (Read, Write, Bash)
- Can't access external APIs directly
- No native integration with services

**With MCP:**
- ✅ GitHub integration (PRs, issues, CI/CD)
- ✅ Perplexity search (research without leaving terminal)
- ✅ Database access (query directly)
- ✅ Slack/Discord integration
- ✅ Cloud services (AWS, GCP, Azure)
- ✅ Custom internal tools

### Adding MCP Servers

#### Basic Syntax

```bash
claude mcp add <name> <command> [parameters...]

# Flags:
# -s, --scope : user|project|local
# -e, --env   : Environment variables
```

#### Common MCP Servers

**Filesystem access:**
```bash
claude mcp add filesystem -s user -- \
  npx -y @modelcontextprotocol/server-filesystem ~/Documents ~/Projects ~/Desktop
```

**GitHub integration:**
```bash
claude mcp add github -s user \
  -e GITHUB_TOKEN=your-token-here -- \
  npx -y @modelcontextprotocol/server-github
```

**Perplexity search:**
```bash
claude mcp add perplexity -s user \
  -e PERPLEXITY_API_KEY=your-key -- \
  npx -y @modelcontextprotocol/server-perplexity
```

**PostgreSQL database:**
```bash
claude mcp add postgres -s project \
  -e DATABASE_URL=postgresql://user:pass@localhost/dbname -- \
  npx -y @modelcontextprotocol/server-postgres
```

**Slack integration:**
```bash
claude mcp add slack -s user \
  -e SLACK_BOT_TOKEN=xoxb-your-token \
  -e SLACK_TEAM_ID=T1234567 -- \
  npx -y @modelcontextprotocol/server-slack
```

### MCP Server Scopes

**User scope (`-s user`):**
- Available in all projects
- Configured in `~/.claude/mcp-servers.json`
- Personal productivity tools

**Project scope (`-s project`):**
- Available only in specific project
- Configured in `.claude/mcp-servers.json`
- Checked into git for team sharing

**Local scope (`-s local`):**
- Available only in current project
- Configured in `.claude/mcp-servers.local.json`
- Not checked in (personal overrides)

### Managing MCP Servers

```bash
# List all configured MCP servers
claude /mcp
claude mcp list

# View specific server details
claude mcp show github

# Remove MCP server
claude mcp remove github

# Restart MCP server
claude mcp restart github

# Debug MCP connection issues
claude --mcp-debug
```

### Popular MCP Servers

#### GitHub Server

**Capabilities:**
- Review pull requests
- Create/update issues
- Search code across repositories
- Trigger CI/CD workflows
- Manage branches and tags

**Usage example:**
```
You: "Review PR #234 and suggest improvements"

Claude (using GitHub MCP):
1. Fetches PR diff
2. Analyzes code changes
3. Checks for common issues
4. Posts review comments
```

#### Sequential Thinking Server

**Capabilities:**
- Break down complex tasks into steps
- Plan refactoring strategies
- Architectural decision-making

**Usage example:**
```
You: "Plan migration from REST to GraphQL"

Claude (using Sequential Thinking MCP):
1. Identifies all REST endpoints
2. Maps to GraphQL schema design
3. Plans migration phases
4. Identifies risks and dependencies
5. Generates migration checklist
```

#### Context7 Documentation Server

**Capabilities:**
- Real-time, version-specific library docs
- API reference lookup
- Code examples from documentation

**Usage example:**
```
You: "How do I use React Query for data fetching?"

Claude (using Context7 MCP):
[Fetches latest React Query v5 docs]
[Provides current API, not outdated info]
```

### Building Custom MCP Servers

For internal tools, create custom MCP servers using the MCP SDK.

**Example: Credit Union Core Banking MCP Server**

```typescript
// symitar-mcp-server.ts
import { MCPServer } from '@modelcontextprotocol/sdk';

const server = new MCPServer({
  name: 'symitar-core-banking',
  version: '1.0.0'
});

// Tool: Search member by account number
server.addTool({
  name: 'search_member',
  description: 'Search for member by account number',
  parameters: {
    type: 'object',
    properties: {
      account_number: { type: 'string' }
    },
    required: ['account_number']
  },
  handler: async ({ account_number }) => {
    const response = await symitarAPI.getMember(account_number);
    return {
      member_id: response.id,
      name: response.name,
      account_balance: response.balance,
      member_since: response.open_date
    };
  }
});

// Tool: Get loan details
server.addTool({
  name: 'get_loan_details',
  description: 'Retrieve loan information',
  parameters: {
    type: 'object',
    properties: {
      loan_id: { type: 'string' }
    },
    required: ['loan_id']
  },
  handler: async ({ loan_id }) => {
    const loan = await symitarAPI.getLoan(loan_id);
    return {
      loan_id: loan.id,
      balance: loan.current_balance,
      payment_amount: loan.payment,
      due_date: loan.next_due_date,
      delinquency_status: loan.delinquency_code
    };
  }
});

server.start();
```

**Add to Claude Code:**
```bash
claude mcp add symitar -s project \
  -e SYMITAR_API_KEY=your-key \
  -e SYMITAR_BASE_URL=https://api.symitar.com -- \
  node ./mcp-servers/symitar-mcp-server.ts
```

**Usage:**
```
You: "Check member 123456's loan status"

Claude (using Symitar MCP):
[Calls search_member tool]
[Finds 2 active loans]
[Calls get_loan_details for each]
[Summarizes status]

Member 123456 - John Smith:
- Loan A: $15,234.56 balance, current
- Loan B: $2,345.67 balance, 15 days delinquent
```

### MCP Security Considerations

⚠️ **Security warning:** Use third-party MCP servers at your own risk. Anthropic has not verified the correctness or security of all servers.

**Best practices:**
1. **Review source code** before installing third-party servers
2. **Use project scope** for sensitive servers (not user scope)
3. **Limit permissions** via environment variables
4. **Audit MCP logs** regularly for suspicious activity
5. **Use local scope** for testing untrusted servers

**Example: Restricted GitHub MCP**

```bash
# Only allow read operations
claude mcp add github-readonly -s project \
  -e GITHUB_TOKEN=read-only-token \
  -e GITHUB_PERMISSIONS=read -- \
  npx -y @modelcontextprotocol/server-github
```

### Finding More MCP Servers

**Official MCP registry:** Find hundreds of servers on GitHub by searching for `modelcontextprotocol`

**Popular categories:**
- **Development**: GitHub, GitLab, Bitbucket
- **Databases**: PostgreSQL, MySQL, MongoDB, Redis
- **Cloud**: AWS, GCP, Azure, DigitalOcean
- **Communication**: Slack, Discord, Teams
- **Productivity**: Notion, Todoist, Jira, Linear
- **Search**: Perplexity, Google, Brave Search
- **AI Tools**: Embeddings, vector databases, RAG

**Community MCP Hub:** [github.com/topics/mcp-server](https://github.com/topics/mcp-server)

---

## Headless Mode & CI/CD

### Headless Mode Overview

Claude Code includes headless mode for non-interactive contexts: CI/CD pipelines, pre-commit hooks, build scripts, and automation workflows.

### Basic Headless Mode

**Simple one-shot command:**
```bash
claude -p "Fix all TypeScript errors"
```

**With output formatting:**
```bash
# JSON output (complete response at end)
claude -p "Analyze code quality" --output-format json

# Streaming JSON (real-time output)
claude -p "Refactor authentication" --output-format stream-json

# Human-readable (default)
claude -p "Update dependencies"
```

### Headless Mode in CI/CD

#### GitHub Actions Integration

**Official Action:** [anthropics/claude-code-action](https://github.com/anthropics/claude-code-action)

**Setup via Claude Code:**
```bash
# Open Claude Code
claude

# Run setup command
> /install-github-app

# Follow prompts to:
# 1. Install GitHub app
# 2. Configure repository access
# 3. Set up required secrets
```

**Manual setup:**

`.github/workflows/claude-code.yml`:

```yaml
name: Claude Code CI

on:
  pull_request:
    types: [opened, synchronize]
  issues:
    types: [opened, labeled]

jobs:
  claude-code:
    runs-on: ubuntu-latest
    permissions:
      contents: write
      pull-requests: write
      issues: write

    steps:
      - uses: actions/checkout@v4

      - name: Set up Node.js
        uses: actions/setup-node@v4
        with:
          node-version: '20'

      - name: Install Claude Code
        run: npm install -g @anthropic-ai/claude-code

      - name: Run Claude Code
        env:
          ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
        run: |
          claude -p "Review this PR and suggest improvements" \
            --output-format json > review.json

      - name: Post review comments
        uses: actions/github-script@v7
        with:
          script: |
            const review = require('./review.json');
            github.rest.pulls.createReview({
              owner: context.repo.owner,
              repo: context.repo.repo,
              pull_number: context.issue.number,
              body: review.summary,
              event: 'COMMENT'
            });
```

### CI/CD Use Cases

#### 1. Automated Code Review

```yaml
# .github/workflows/code-review.yml
name: Automated Code Review

on:
  pull_request:
    types: [opened, synchronize, reopened]

jobs:
  review:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0  # Full history for diff

      - name: Review with Claude
        env:
          ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
        run: |
          # Get list of changed files
          CHANGED_FILES=$(git diff --name-only ${{ github.event.pull_request.base.sha }} ${{ github.sha }})

          # Run Claude Code review
          claude -p "Review these changed files for:
            - Security vulnerabilities
            - Performance issues
            - Code quality
            - Test coverage

            Changed files:
            $CHANGED_FILES

            Provide specific file:line references for issues." \
            --output-format json > review.json

      - name: Post review
        run: |
          # Parse review.json and post to PR
          # (Implementation depends on your setup)
```

#### 2. Issue-to-PR Automation

```yaml
# .github/workflows/issue-to-pr.yml
name: Auto-implement Issue

on:
  issues:
    types: [labeled]

jobs:
  implement:
    if: contains(github.event.issue.labels.*.name, 'auto-implement')
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Create feature branch
        run: |
          git checkout -b auto/issue-${{ github.event.issue.number }}

      - name: Implement with Claude
        env:
          ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
        run: |
          claude -p "Implement the feature described in this issue:

            Issue #${{ github.event.issue.number }}
            Title: ${{ github.event.issue.title }}
            Description: ${{ github.event.issue.body }}

            Requirements:
            - Write production-quality code
            - Add comprehensive tests
            - Update documentation
            - Follow our coding standards (see CLAUDE.md)" \
            --dangerously-skip-permissions

      - name: Create pull request
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
        run: |
          git add -A
          git commit -m "feat: implement #${{ github.event.issue.number }}"
          git push origin auto/issue-${{ github.event.issue.number }}

          gh pr create \
            --title "Auto-implement: ${{ github.event.issue.title }}" \
            --body "Automatically implemented from #${{ github.event.issue.number }}" \
            --label "auto-generated"
```

#### 3. Pre-commit Hook

```bash
# .git/hooks/pre-commit
#!/bin/bash

echo "Running Claude Code pre-commit checks..."

# Get staged files
STAGED_FILES=$(git diff --cached --name-only --diff-filter=ACM)

if [ -z "$STAGED_FILES" ]; then
    echo "No files to check"
    exit 0
fi

# Run Claude Code in headless mode
claude -p "Review these staged files for:
  - Linting errors
  - Security issues
  - Missing tests
  - Code style violations

  Files: $STAGED_FILES

  If issues found, exit with error code 1" \
  --output-format json > /tmp/pre-commit-review.json

# Check result
if ! jq -e '.issues == []' /tmp/pre-commit-review.json > /dev/null; then
    echo "❌ Claude Code found issues:"
    jq -r '.issues[] | "  - \(.file):\(.line) - \(.message)"' /tmp/pre-commit-review.json
    echo ""
    echo "Fix issues or use 'git commit --no-verify' to bypass"
    exit 1
fi

echo "✅ Claude Code pre-commit checks passed"
exit 0
```

### Headless Mode Best Practices

**Cost controls:**
```bash
# Set maximum tokens to prevent runaway costs
claude -p "Task" --max-tokens 10000

# Set timeout
timeout 300 claude -p "Task with 5-minute limit"
```

**Error handling:**
```bash
#!/bin/bash

# Run with error capture
if ! OUTPUT=$(claude -p "Task" 2>&1); then
    echo "Claude Code failed: $OUTPUT"
    # Send alert, log error, etc.
    exit 1
fi

echo "Success: $OUTPUT"
```

**Parallel execution:**
```bash
# Process multiple tasks in parallel
#!/bin/bash

TASKS=(
    "Fix linting errors in src/auth/"
    "Update tests in tests/api/"
    "Refactor database queries"
)

for task in "${TASKS[@]}"; do
    claude -p "$task" --output-format json > "/tmp/task-${task// /-}.json" &
done

wait  # Wait for all to complete

echo "All tasks completed"
```

### Safeguards for Automation

**Rate limiting:**
```bash
# Limit concurrent Claude Code instances
MAX_CONCURRENT=3
RUNNING=0

for task in "${TASKS[@]}"; do
    while [ $RUNNING -ge $MAX_CONCURRENT ]; do
        sleep 5
        RUNNING=$(pgrep -c claude)
    done

    claude -p "$task" &
    RUNNING=$((RUNNING + 1))
done
```

**Budget controls:**
```bash
# Track API usage
DAILY_BUDGET_TOKENS=1000000
USED_TODAY=$(cat ~/.claude/daily-usage.txt || echo 0)

if [ $USED_TODAY -ge $DAILY_BUDGET_TOKENS ]; then
    echo "Daily budget exceeded ($DAILY_BUDGET_TOKENS tokens)"
    exit 1
fi

# Run task and track usage
# (Implementation depends on output parsing)
```

### Advanced CI/CD Patterns

**Large-scale refactoring:**
```bash
#!/bin/bash
# Parallel refactoring across multiple directories

DIRS=(
    "src/components"
    "src/utils"
    "src/hooks"
    "src/api"
)

for dir in "${DIRS[@]}"; do
    claude -p "In $dir, change all refs from foo to bar" \
        --output-format json \
        > "/tmp/refactor-$(basename $dir).json" &
done

wait
echo "Refactoring complete across ${#DIRS[@]} directories"
```

**Migration workflows:**
```bash
#!/bin/bash
# Migrate from Jest to Vitest

claude -p "
Phase 1: Update package.json
- Remove jest dependencies
- Add vitest dependencies
- Update test scripts

Phase 2: Migrate test files
- Convert jest.config.js to vitest.config.ts
- Update all test files in tests/ directory
- Replace Jest-specific APIs with Vitest equivalents

Phase 3: Run tests and fix issues
- Run npm test
- Fix any failing tests
- Ensure 100% pass rate
" --dangerously-skip-permissions
```

---

## Plugins & Extensions

### Claude Code Plugins Overview

**Announced:** Public beta for all users (November 2025)

Plugins are lightweight packages that bundle slash commands, subagents, MCP servers, and hooks into a single installable unit.

**What plugins contain:**
- **Slash commands**: Custom `/` commands for workflows
- **Subagents**: Specialized AI agents for tasks
- **MCP servers**: Tool integrations
- **Hooks**: Automated actions on events

**Official announcement:** [Customize Claude Code with plugins](https://www.claude.com/blog/claude-code-plugins)

### Using Plugins

#### Installing from Marketplaces

**Add a marketplace:**
```bash
> /plugin marketplace add user-or-org/repo-name
```

**Browse and install:**
```bash
> /plugin
# Opens interactive menu
# Browse available plugins
# Select to install
```

**Direct installation:**
```bash
> /plugin install <plugin-name>
```

#### Managing Plugins

```bash
> /plugin list              # List installed plugins
> /plugin remove <name>     # Uninstall plugin
> /plugin update <name>     # Update to latest version
> /plugin info <name>       # Show plugin details
```

### Popular Plugin Marketplaces

#### 1. Claude Code Plugins Hub (175+ plugins)

**Repository:** [github.com/jeremylongshore/claude-code-plugins-plus](https://github.com/jeremylongshore/claude-code-plugins-plus)

**Installation:**
```bash
> /plugin marketplace add jeremylongshore/claude-code-plugins-plus
```

**Categories:**
- **DevOps Automation**: CI/CD, deployment, infrastructure
- **Testing Suites**: Test generation, coverage analysis
- **Documentation**: Auto-docs, API references
- **AI/ML Engineering**: Model training, evaluation
- **Crypto Trading**: DeFi tools, trading bots
- **Creator Studio**: Content generation, media tools

#### 2. Every-Env Marketplace

**Repository:** [github.com/EveryInc/every-marketplace](https://github.com/EveryInc/every-marketplace)

**Focus:** Enterprise workflows and team productivity

#### 3. Plugin Agent Marketplace Hub (500+ extensions)

**Repository:** [github.com/pluginagentmarketplace/claude-plugin-ecosystem-hub](https://github.com/pluginagentmarketplace/claude-plugin-ecosystem-hub)

**Definitive index of:**
- Plugins
- Skills
- MCP servers
- Commands
- Agents
- Marketplaces

### Creating Custom Plugins

**Plugin structure:**

```
my-plugin/
├── plugin.json              # Plugin metadata
├── commands/                # Slash commands
│   ├── deploy.md
│   └── review.md
├── agents/                  # Subagents
│   └── code-reviewer.json
├── mcp-servers/            # MCP integrations
│   └── internal-api.ts
└── hooks/                   # Automation hooks
    └── pre-tool-use.sh
```

**plugin.json:**

```json
{
  "name": "truecore-banking-plugin",
  "version": "1.0.0",
  "description": "Credit union specific workflows",
  "author": "TrueCore IT Team",
  "commands": [
    {
      "name": "check-compliance",
      "file": "commands/check-compliance.md",
      "description": "Verify code against BSA/AML requirements"
    },
    {
      "name": "review-loan",
      "file": "commands/review-loan.md",
      "description": "Analyze loan application for approval"
    }
  ],
  "agents": [
    {
      "name": "compliance-checker",
      "file": "agents/compliance-checker.json",
      "triggers": ["compliance", "regulation", "BSA", "AML"]
    }
  ],
  "mcpServers": [
    {
      "name": "symitar",
      "command": "node mcp-servers/symitar.ts",
      "env": {
        "SYMITAR_API_KEY": "${SYMITAR_API_KEY}"
      }
    }
  ],
  "hooks": {
    "preToolUse": "hooks/pre-tool-use.sh"
  }
}
```

**Example command: `commands/check-compliance.md`**

```markdown
# Check Compliance

Analyze the codebase for regulatory compliance issues:

## BSA/AML Requirements

1. Search for transaction handling code
2. Verify CTR thresholds (>$10,000 daily aggregate)
3. Check for suspicious activity monitoring ($3,000-$5,000 patterns)
4. Ensure audit trail logging for all transactions

## Fair Lending

1. Check loan decision logic for prohibited factors
2. Verify ECOA compliance (no discrimination)
3. Ensure adverse action notices are generated

## Data Protection

1. Scan for PII in logs or error messages
2. Verify encryption at rest and in transit
3. Check access controls on sensitive data

## Generate Report

Create compliance_report.md with:
- Issues found (file:line references)
- Severity: critical/high/medium/low
- Remediation steps
- Compliance citations (regulation numbers)
```

**Publishing your plugin:**

```bash
# 1. Create GitHub repo
git init
git add .
git commit -m "Initial plugin"
git remote add origin https://github.com/your-org/your-plugin
git push -u origin main

# 2. Share with team
# Others can add: /plugin marketplace add your-org/your-plugin
```

### Plugin Use Cases

#### 1. Code Quality Enforcement

**Plugin:** code-quality-suite

**Features:**
- `/lint` - Run linters with auto-fix
- `/format` - Format code with Prettier
- `/test-coverage` - Check test coverage
- `/security-scan` - Scan for vulnerabilities
- Hook: Auto-lint on file write

#### 2. Documentation Generator

**Plugin:** auto-docs

**Features:**
- `/doc-function` - Generate JSDoc comments
- `/doc-api` - Create API documentation
- `/doc-readme` - Update README with changes
- Agent: Documentation writer (triggered on new features)

#### 3. Deployment Automation

**Plugin:** deploy-tools

**Features:**
- `/deploy-staging` - Deploy to staging
- `/deploy-prod` - Deploy to production (with approval)
- `/rollback` - Revert last deployment
- MCP: Kubernetes integration
- Hook: Run tests before deployment

### Finding More Plugins

**Official Plugin Directory:** [claudecodemarketplace.com](https://claudecodemarketplace.com/)

**GitHub Topics:**
- [github.com/topics/claude-code-plugin](https://github.com/topics/claude-code-plugin)
- [github.com/topics/claude-code](https://github.com/topics/claude-code)

**Community Resources:**
- [Awesome Claude Code](https://github.com/hesreallyhim/awesome-claude-code)
- [Claude Code Best Practices](https://www.anthropic.com/engineering/claude-code-best-practices)

---

## Cost Optimization

### Understanding Costs

**Average costs:**
- $6 per developer per day (median)
- $12 per developer per day (90th percentile)
- For teams: Usage-based API token consumption

**Official cost documentation:** [Manage costs effectively](https://docs.claude.com/en/docs/claude-code/costs)

### Token Usage Monitoring

#### Built-in Tools

```bash
# Check current session cost
> /cost

# Output example:
Session Cost Summary:
- Input tokens: 45,230
- Output tokens: 12,450
- Total cost: $0.234
- Model: Claude Sonnet 4.5
```

#### Community Tools

**claude-monitor** - Real-time usage tracking:

```bash
npm install -g claude-monitor

# Run alongside Claude Code
claude-monitor --watch

# Output:
┌─────────────────────┬────────────┐
│ Metric              │ Value      │
├─────────────────────┼────────────┤
│ Tokens Used         │ 45,230     │
│ Cost (session)      │ $0.234     │
│ Daily Quota Used    │ 34%        │
│ Messages Remaining  │ 156        │
└─────────────────────┴────────────┘
```

**Note:** Message limits reset every 5 hours.

### Cost Optimization Strategies

#### 1. Model Selection (60-70% savings)

**Default strategy:**
- **Sonnet 4.5**: 80% of tasks ($3/1M input tokens)
- **Opus 4.5**: 20% complex tasks only ($15/1M input tokens)

```bash
# Set default to Sonnet
> /model
> Select: Sonnet 4.5

# Use Opus only when needed
> "This requires deep reasoning - switch to Opus"
```

**Cost comparison:**

| Model | Input Cost | Output Cost | Use Case |
|-------|-----------|-------------|----------|
| **Haiku 4.5** | $0.25/1M | $1.25/1M | Simple queries, iteration |
| **Sonnet 4.5** | $1.50/1M | $7.50/1M | Default for most work |
| **Opus 4.5** | $5/1M | $25/1M | Complex refactors only |

**Potential savings:** 60-70% by using Sonnet instead of Opus for routine tasks.

#### 2. Context Management (50-70% savings)

**Use `/clear` frequently:**

```bash
# Between unrelated tasks
> "Fix authentication bug"
[Work complete]
> /clear
> "Now implement new feature"

# Why: Prevents old context from consuming tokens
```

**Benefits:**
- Reduces token consumption by 50-70%
- Avoids compaction calls (expensive summarization)
- Keeps conversations focused

**When to clear:**
- After completing a feature
- When switching to unrelated task
- If conversation reaches 50+ messages
- Before starting new work session

#### 3. CLAUDE.md Optimization

**Good CLAUDE.md (saves tokens):**

```markdown
# Project Setup

## Tech Stack
TypeScript, React, Node.js, PostgreSQL

## Commands
- `npm run dev` - Start dev server
- `npm test` - Run tests

## Style
- Use ESM imports
- Functional components only
- Max function length: 50 lines
```

**Bad CLAUDE.md (wastes tokens):**

```markdown
# Project Setup

This is our amazing project built with TypeScript, React, Node.js, and PostgreSQL.
We use TypeScript because it provides type safety and helps catch errors...
[10 pages of context that could be 1 page]
```

**Impact:** Well-crafted CLAUDE.md can save 50-70% of token usage vs repeating instructions in prompts.

#### 4. Prompt Caching (90% savings)

**Anthropic API users only** - Automatically caches system prompts and repeated context.

**How it works:**
```python
# First request: Full cost
response = client.messages.create(
    model="claude-sonnet-4.5",
    system=[{
        "type": "text",
        "text": large_policy_document,  # 10,000 tokens
        "cache_control": {"type": "ephemeral"}
    }]
)
# Cost: 10,000 tokens × $1.50/M = $0.015

# Subsequent requests within 1 hour: 90% cheaper
response = client.messages.create(...)
# Cost: 10,000 cached tokens × $0.15/M = $0.0015
```

**Savings:** 90% on repeated context (system prompts, CLAUDE.md content)

#### 5. Batch Processing (50% savings)

**For multiple similar tasks:**

```bash
# Instead of running sequentially in interactive mode
claude -p "Fix file1.ts" && claude -p "Fix file2.ts" && ...

# Use headless mode with script
#!/bin/bash
FILES=(file1.ts file2.ts file3.ts)

for file in "${FILES[@]}"; do
    claude -p "Fix linting errors in $file" \
        --output-format json > "/tmp/fix-$file.json" &
done

wait
```

**Savings:** 50% by using batch API pricing + efficient parallel execution.

### Budget Management

#### Setting Spending Limits

**For teams using Anthropic API:**

```bash
# Set workspace budget
claude config set workspace-budget 10000  # $10,000/month

# Per-user limits
claude config set user-budget 500  # $500/month per user
```

**Monitoring:**

```bash
# Check workspace spending
claude config get workspace-spending

# Output:
Workspace Spending (Current Month):
- Total: $4,567.23
- Budget: $10,000.00
- Remaining: $5,432.77 (54%)
- Days left in cycle: 12
```

#### Automated Safeguards

**For CI/CD workflows:**

```yaml
# .github/workflows/claude-code.yml
- name: Run Claude Code with budget check
  run: |
    # Check daily budget
    DAILY_BUDGET=1000000  # tokens
    USED_TODAY=$(cat ~/.claude/daily-usage.txt || echo 0)

    if [ $USED_TODAY -ge $DAILY_BUDGET ]; then
        echo "Daily budget exceeded"
        exit 1
    fi

    # Run with token limit
    claude -p "Task" --max-tokens 50000
```

**For agents:**

```python
# Set limits on automated agents
agent_config = {
    "max_turns": 10,           # Maximum conversation turns
    "timeout_minutes": 30,     # Total time limit
    "max_tokens_per_turn": 5000,
    "budget_alert_threshold": 0.8  # Alert at 80% budget
}
```

### Cost-Tracking Tools

**Personal tracking:**

```bash
# ~/.bashrc or ~/.zshrc
claude_with_tracking() {
    local start_cost=$(claude /cost | grep "Total cost" | awk '{print $3}')
    claude "$@"
    local end_cost=$(claude /cost | grep "Total cost" | awk '{print $3}')
    echo "Session cost: $((end_cost - start_cost))"
}

alias claude=claude_with_tracking
```

**Team tracking:**

```bash
# Log all Claude usage to centralized system
# hooks/session-end.sh

COST=$(claude /cost | grep "Total cost" | awk '{print $3}')
TOKENS=$(claude /cost | grep "Input tokens" | awk '{print $3}')

curl -X POST https://analytics.company.com/claude-usage \
  -H "Content-Type: application/json" \
  -d "{
    \"user\": \"$USER\",
    \"date\": \"$(date -u +%Y-%m-%d)\",
    \"cost\": $COST,
    \"tokens\": $TOKENS,
    \"project\": \"$(basename $(pwd))\"
  }"
```

### Optimization Checklist

**Daily habits:**
- [ ] Use `/clear` between unrelated tasks
- [ ] Check `/cost` regularly
- [ ] Use Sonnet 4.5 as default, not Opus
- [ ] Leverage extended thinking selectively (Tab to toggle)

**Weekly habits:**
- [ ] Review CLAUDE.md for token efficiency
- [ ] Audit high-cost sessions for optimization opportunities
- [ ] Update custom commands to reduce repetitive prompts

**Monthly habits:**
- [ ] Analyze spending trends
- [ ] Optimize frequently used workflows
- [ ] Review model selection strategy
- [ ] Update team on cost-saving best practices

**Expected total savings:** 50-70% cost reduction through combined strategies.

---

## Best Practices

### General Principles

#### 1. Be Specific with Instructions

**Bad:**
```
> "Fix the code"
```

**Good:**
```
> "Fix TypeScript errors in src/auth/login.ts:
   - Line 45: Type 'string | undefined' not assignable to 'string'
   - Line 67: Argument of type 'number' not assignable to parameter of type 'string'
   Use proper type guards and null checks."
```

**Impact:** Specific instructions improve success rate by 60-80% on first attempt.

#### 2. Use `/clear` Frequently

**When to clear:**
- After completing a discrete task
- Before starting unrelated work
- When conversation reaches 30-50 messages
- If Claude starts giving confused/off-track responses

**Why it matters:**
- Saves 50-70% token costs
- Keeps context focused
- Prevents compaction overhead
- Improves response quality

#### 3. Scope Conversations to Single Tasks

**Bad approach:**
```
Session covers:
- Implementing authentication (20 messages)
- Fixing bug in payment system (15 messages)
- Updating documentation (10 messages)
- Refactoring database layer (25 messages)

Result: Bloated 70-message conversation, mixed context
```

**Good approach:**
```
Session 1: Authentication only (15 messages)
> /clear

Session 2: Payment bug only (10 messages)
> /clear

Session 3: Documentation only (8 messages)
```

#### 4. Leverage CLAUDE.md

**Create comprehensive CLAUDE.md:**
- Tech stack and versions
- Project structure
- Critical commands
- Code style and conventions
- Workflow requirements
- Common gotchas

**Benefits:**
- Saves repeating context every session
- Ensures consistency across conversations
- Reduces token usage dramatically
- Enables team knowledge sharing

#### 5. Use `--dangerously-skip-permissions` Wisely

**When it's safe:**
- Trusted, isolated projects
- Personal projects
- Non-production environments
- CI/CD with restricted environments

**When to avoid:**
- Production codebases
- Shared/team projects
- Projects with sensitive data
- When learning Claude Code

**Usage:**
```bash
# Add alias for convenience (personal projects only)
alias claude-yolo='claude --dangerously-skip-permissions'
```

### Context Management Best Practices

#### Extended Thinking

**Toggle on-demand:**
```bash
# In conversation
> [Press Tab to toggle thinking on]
> "Solve this complex architectural problem"
[Claude thinks deeply]
> [Press Tab to toggle thinking off]
> "Now format this file" (simple task)
```

**When to enable:**
- ✅ Complex refactoring
- ✅ Architectural decisions
- ✅ Debugging subtle bugs
- ✅ Planning multi-file changes

**When to disable:**
- ❌ Simple formatting
- ❌ Routine fixes
- ❌ One-line changes
- ❌ Following clear instructions

#### Checkpoints

**Use checkpoints for experimentation:**

```
> "Try refactoring auth system to use JWT"
[Claude makes changes]
> "Hmm, doesn't feel right"
> ESC ESC (rewind to before)
> "Actually, let's keep sessions and just add 2FA"
```

**Git for permanence:**
```bash
# After successful Claude Code session
git add .
git commit -m "feat: implement 2FA"
```

### Workflow Best Practices

#### Plan Mode

**Use for complex changes:**

```bash
# Start in plan mode
claude --plan-mode

# Or use within session
> "Create a plan for migrating from REST to GraphQL"
> [Claude creates detailed plan with read-only operations]
> "Looks good, execute the plan"
```

**Benefits:**
- Align on approach before implementation
- Read-only exploration (safe)
- Review plan, iterate if needed
- Then execute with confidence

#### Iteration with Clear Targets

**Provide expected outputs:**

```
> "Implement login form validation. Expected behavior:
   - Email field: Invalid email shows 'Please enter valid email'
   - Password field: < 8 chars shows 'Password must be at least 8 characters'
   - Submit button: Disabled until form is valid
   - Test: npm test src/LoginForm.test.tsx should pass"
```

**Claude iterates against the target:**
1. Implements validation
2. Runs test
3. Sees failures
4. Fixes issues
5. Repeats until test passes

#### Custom Commands for Common Workflows

**Create reusable commands:**

```bash
# .claude/commands/debug-failing-test.md
```

```markdown
# Debug Failing Test

Given a failing test:

1. Run the test to see the failure
2. Read the test file to understand expectations
3. Read the implementation file
4. Identify the discrepancy
5. Fix the implementation
6. Re-run the test to verify
7. If still failing, repeat steps 3-6

Always show:
- What was expected
- What actually happened
- Why there's a mismatch
- What the fix does
```

**Usage:**
```bash
> /debug-failing-test tests/api.test.ts
```

### Team Best Practices

#### Share Knowledge via CLAUDE.md

**Check into version control:**
```bash
git add CLAUDE.md .claude/
git commit -m "docs: update Claude Code configuration"
```

**Benefits:**
- Team uses consistent instructions
- New members onboard faster
- Collective knowledge evolves

#### Custom Commands for Team Workflows

**.claude/commands/review-pr.md:**

```markdown
# Review Pull Request

1. Fetch the PR branch
2. Review all changed files
3. Check for:
   - Security vulnerabilities
   - Performance issues
   - Missing tests
   - Code style violations
   - Breaking changes
4. Run test suite
5. Generate review comments with file:line references
```

**Team can use:**
```bash
> /review-pr 234
```

#### Plugins for Consistency

**Install team plugins:**
```bash
> /plugin marketplace add company/internal-tools
> /plugin install company-standards
```

**Ensures:**
- Everyone uses same linting rules
- Consistent code generation
- Shared best practices

### Security Best Practices

#### Never Commit Secrets

**Use .gitignore:**
```bash
# .gitignore
.env
.env.local
CLAUDE.local.md
.claude/settings.local.json
*.key
secrets/
```

**Use CLAUDE.local.md for tokens:**
```markdown
# CLAUDE.local.md (not checked in)

## API Keys
- GitHub: Use $GITHUB_TOKEN environment variable
- Symitar: Use $SYMITAR_API_KEY environment variable
```

#### Permission Configuration

**Restrict sensitive operations:**

```json
// .claude/settings.json
{
  "permissions": {
    "deny": {
      "paths": [".env", "secrets/", "prod-data/"],
      "commands": ["rm -rf", "curl", "wget"]
    }
  }
}
```

#### Audit Logging

**Track Claude Code activity:**

```bash
# hooks/pre-tool-use.sh
echo "$(date -u) | $TOOL_NAME | $TOOL_PARAMS" >> .claude/audit.log
```

### Performance Best Practices

#### Minimize File Reads

**Bad:**
```
> "Check every file in src/ for security issues"
[Claude reads 200+ files]
```

**Good:**
```
> "Search src/ for patterns matching security issues:
   - eval(
   - innerHTML =
   - document.write(
   Only read files that match these patterns"
```

#### Use Subagents for Large Tasks

**Instead of sequential:**
```
> "Analyze all 50 API endpoints"
[Takes 30 minutes sequentially]
```

**Use parallel subagents:**
```
> "Analyze all 50 API endpoints using 5 subagents in parallel"
[Takes 6 minutes]
```

#### Batch File Operations

**Bad:**
```bash
# Run Claude 50 times
for file in src/*.ts; do
    claude -p "Fix $file"
done
```

**Good:**
```bash
# Single Claude session, multiple files
claude -p "Fix linting errors in all TypeScript files:
$(find src -name '*.ts')"
```

---

## Common Workflows

### Workflow 1: Feature Development

**Complete feature from start to finish:**

```bash
# 1. Start with plan
claude
> "Create implementation plan for user profile editing:
   - Frontend: React form component
   - Backend: API endpoint for updates
   - Database: Migration if needed
   - Tests: Unit and integration tests
   - Documentation: Update API docs"

[Review plan]
> "Plan looks good. Execute it step by step."

# 2. Claude implements (with checkpoints auto-created)
[Watches progress]

# 3. If something goes wrong
> ESC ESC
[Rewind to checkpoint before issue]
> "Try different approach for validation..."

# 4. Once satisfied
> /clear

# 5. Git commit
git add .
git commit -m "feat: add user profile editing"
```

### Workflow 2: Bug Investigation and Fix

```bash
claude
> "Debug failing test: tests/auth.test.ts
   Error: Expected 200, got 401
   Test: should login with valid credentials"

# Claude investigates:
# 1. Reads test file
# 2. Reads implementation
# 3. Identifies issue (token expiration not handled)
# 4. Proposes fix

> "That fix looks good. Implement it and verify test passes."

# Claude:
# 1. Makes fix
# 2. Runs test
# 3. Confirms pass

> "Great! Now write additional test for edge case: expired token."

[Additional test written]

> /clear
```

### Workflow 3: Large Refactoring

```bash
# Use plan mode first
claude --plan-mode
> "Plan refactoring: Move authentication logic from inline code to middleware
   Files affected: ~30 route handlers
   Requirements:
   - No breaking changes to API
   - Maintain current behavior
   - Add tests for middleware"

[Review generated plan]

> "Approved. Execute phase 1: Create middleware"

[Claude creates middleware with tests]

> "Run tests to verify middleware"
[Tests pass]

> "Execute phase 2: Refactor first 10 routes"

[Continue through phases]

> "All phases complete. Run full test suite."
[All tests pass]

> /clear

git add .
git commit -m "refactor: extract auth logic to middleware"
```

### Workflow 4: Code Review

```bash
# Option 1: Review existing PR
claude
> "Review PR #234 for:
   - Security vulnerabilities
   - Performance issues
   - Test coverage
   - Code style
   - Documentation
   Generate review comments in GitHub format."

[Claude analyzes, generates review]

# Option 2: Pre-commit review
git add -A
claude
> "Review staged changes before I commit:
   - Check for obvious bugs
   - Verify tests exist and pass
   - Check code style
   - Identify any concerns"

[Make any final fixes]
git commit -m "..."
```

### Workflow 5: Documentation Generation

```bash
claude
> "Generate documentation for this API:

   1. Read all files in src/api/routes/
   2. Extract endpoint definitions:
      - Method and path
      - Request parameters
      - Response format
      - Error codes
   3. Generate OpenAPI spec (docs/openapi.yaml)
   4. Generate human-readable docs (docs/API.md)"

[Documentation generated]

> "Add usage examples for each endpoint"

[Examples added]
```

### Workflow 6: Test Generation

```bash
claude
> "Write comprehensive tests for src/auth/login.ts:

   Test cases:
   - Valid credentials → Success
   - Invalid password → Error
   - User not found → Error
   - Account locked → Error
   - Too many failed attempts → Rate limit
   - Successful login → JWT token returned

   Use Jest, follow existing test patterns in tests/auth/"

[Tests generated]

> "Run tests and fix any failures"

[Claude runs, fixes issues]

> "Verify 100% code coverage for login.ts"
```

### Workflow 7: Migration

**Example: TypeScript migration**

```bash
claude
> "Migrate codebase from JavaScript to TypeScript:

   Phase 1: Setup
   - Add tsconfig.json
   - Install @types packages
   - Configure build tooling

   Phase 2: Convert files (use subagents for parallel)
   - Subagent 1: src/components/ (25 files)
   - Subagent 2: src/utils/ (15 files)
   - Subagent 3: src/hooks/ (10 files)
   - Subagent 4: src/api/ (20 files)

   Phase 3: Fix type errors
   - Run tsc --noEmit
   - Fix errors one by one
   - Iterate until zero errors

   Phase 4: Verify
   - All tests pass
   - Build succeeds
   - No any types used"

[Migration proceeds]
```

### Workflow 8: Performance Optimization

```bash
claude
> "Profile and optimize React app performance:

   1. Run React DevTools Profiler
   2. Identify slow components
   3. For each slow component:
      - Add React.memo if appropriate
      - Optimize re-renders with useMemo/useCallback
      - Check for expensive operations in render
   4. Re-profile to measure improvement
   5. Document changes in OPTIMIZATION.md"
```

### Workflow 9: Security Audit

```bash
claude
> "Security audit of codebase:

   Use 4 subagents to search in parallel:
   - Subagent 1: SQL injection vulnerabilities
   - Subagent 2: XSS vulnerabilities
   - Subagent 3: Authentication/authorization issues
   - Subagent 4: Sensitive data exposure

   For each finding:
   - File and line number
   - Severity: critical/high/medium/low
   - Description of vulnerability
   - Recommended fix
   - OWASP reference

   Generate security_audit_report.md"
```

### Workflow 10: CI/CD Integration

**GitHub Actions workflow:**

```yaml
# .github/workflows/ai-code-review.yml
name: AI Code Review

on:
  pull_request:
    types: [opened, synchronize]

jobs:
  review:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: AI Review
        env:
          ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
        run: |
          npm install -g @anthropic-ai/claude-code

          claude -p "Review this PR:
            Files changed: $(git diff --name-only ${{ github.event.pull_request.base.sha }})

            Check for:
            - Security issues
            - Performance problems
            - Test coverage
            - Code style

            Output JSON with issues found" \
            --output-format json > review.json

      - name: Post Review
        run: |
          # Post review.json to PR
          # (implementation depends on your setup)
```

---

## Troubleshooting

### Common Issues and Solutions

#### Issue 1: Claude is slow or unresponsive

**Symptoms:**
- Long delays before responses
- Spinning indicator for extended periods
- Requests timing out

**Possible causes and solutions:**

1. **Large context window filled**
   ```bash
   > /cost
   [Check tokens used]
   > /clear
   [Reset context]
   ```

2. **MCP server issues**
   ```bash
   > /mcp
   [Check MCP server status]

   # Restart problematic server
   claude mcp restart <server-name>

   # Debug MCP connections
   claude --mcp-debug
   ```

3. **Network connectivity**
   ```bash
   # Test API connection
   curl -I https://api.anthropic.com

   # Check proxy settings
   echo $HTTP_PROXY
   echo $HTTPS_PROXY
   ```

4. **Rate limiting**
   ```bash
   # Check if you hit rate limits
   > /status

   # Wait for limit reset (5 hours)
   # Or upgrade plan
   ```

#### Issue 2: Checkpoints not working

**Symptoms:**
- `/rewind` shows no checkpoints
- ESC ESC doesn't open rewind menu

**Possible causes:**

1. **No file edits made yet**
   - Checkpoints only track file edits by Claude
   - Solution: Make edits first, then checkpoints are available

2. **Files modified by bash commands**
   - Bash operations (rm, mv, cp) aren't tracked
   - Solution: Prefer file tools over bash for modifications

3. **New session**
   - Checkpoints are session-scoped only
   - Solution: Use git for permanent history

#### Issue 3: Claude not following CLAUDE.md instructions

**Symptoms:**
- Ignores project conventions
- Doesn't use specified commands
- Violates stated constraints

**Solutions:**

1. **Check CLAUDE.md location**
   ```bash
   ls -la CLAUDE.md
   # Should be in project root or parent
   ```

2. **Reinforce in prompt**
   ```
   > "Follow the coding style in CLAUDE.md:
      - Use ES modules
      - Functional components only
      - Max 50 lines per function"
   ```

3. **Make CLAUDE.md more specific**
   - Replace vague guidance with concrete examples
   - Use "NEVER" and "ALWAYS" for critical rules
   - Provide examples of correct vs incorrect patterns

#### Issue 4: High costs / token usage

**Check current usage:**
```bash
> /cost
```

**Solutions:**

1. **Use `/clear` more often**
   - Clear after each task
   - Prevents context bloat

2. **Switch to cheaper model**
   ```bash
   > /model
   > Select: Sonnet 4.5 (instead of Opus)
   ```

3. **Optimize CLAUDE.md**
   - Remove unnecessary verbosity
   - Keep instructions concise

4. **Use headless mode for batch tasks**
   ```bash
   # More efficient than interactive for bulk operations
   claude -p "Fix linting in all files"
   ```

#### Issue 5: Permission prompts annoying

**Quick solutions:**

1. **Skip all prompts (use carefully)**
   ```bash
   claude --dangerously-skip-permissions
   ```

2. **Configure allowed operations**
   ```json
   // .claude/settings.json
   {
     "permissions": {
       "allowedTools": ["Read", "Write", "Bash"],
       "allowedCommands": ["npm", "git", "pytest"]
     }
   }
   ```

3. **Use PermissionRequest hook**
   - Auto-approve safe operations
   - See Hooks section

#### Issue 6: MCP server won't connect

**Debug steps:**

1. **Enable MCP debug mode**
   ```bash
   claude --mcp-debug
   ```

2. **Check MCP server manually**
   ```bash
   # Test server directly
   npx @modelcontextprotocol/server-github --help
   ```

3. **Verify environment variables**
   ```bash
   # Example: GitHub MCP needs token
   echo $GITHUB_TOKEN
   ```

4. **Check MCP configuration**
   ```bash
   cat .claude/mcp-servers.json
   # Verify syntax is correct
   ```

#### Issue 7: Claude makes unexpected edits

**Prevention:**

1. **Use plan mode first**
   ```bash
   claude --plan-mode
   > "Plan this change before implementing"
   [Review plan]
   > "Approved, execute"
   ```

2. **Use checkpoints**
   - Claude auto-creates checkpoints before edits
   - Easy rollback with `/rewind`

3. **Be more specific**
   ```
   Bad:  "Update the auth code"
   Good: "In src/auth/login.ts, add email validation
          but don't modify the password hashing logic"
   ```

#### Issue 8: Installation issues

**macOS/Linux issues:**

```bash
# Permission errors
curl -fsSL https://claude.ai/install.sh | bash
# If fails, don't use sudo. Instead:
npm install -g @anthropic-ai/claude-code

# Verify installation
which claude
claude --version
```

**Windows issues:**

```powershell
# Run as Administrator
Set-ExecutionPolicy RemoteSigned -Scope CurrentUser
irm https://claude.ai/install.ps1 | iex

# Or use WSL
wsl
curl -fsSL https://claude.ai/install.sh | bash
```

**Verification:**

```bash
claude doctor
```

#### Issue 9: Git integration problems

**Symptoms:**
- Claude can't read git history
- Git commands fail

**Solutions:**

1. **Initialize git if needed**
   ```bash
   git init
   ```

2. **Check git config**
   ```bash
   git config --list
   # Verify user.name and user.email set
   ```

3. **Ensure clean working directory**
   ```bash
   git status
   # Commit or stash changes
   ```

#### Issue 10: Subagents not working

**Symptoms:**
- Claude doesn't spawn subagents
- "Task()" output never appears

**Solutions:**

1. **Be explicit about parallelism**
   ```
   Bad:  "Analyze the codebase"
   Good: "Analyze the codebase using 4 subagents in parallel:
          - Subagent 1: src/frontend/
          - Subagent 2: src/backend/
          - Subagent 3: src/database/
          - Subagent 4: tests/"
   ```

2. **Check if task is suitable**
   - Subagents work best for independent read operations
   - Write operations handled cautiously

### Getting Help

**Official resources:**
- Documentation: [docs.claude.com/en/docs/claude-code](https://docs.claude.com/en/docs/claude-code)
- GitHub: [github.com/anthropics/claude-code](https://github.com/anthropics/claude-code)
- Support: [support.claude.com](https://support.claude.com)

**Community resources:**
- Awesome Claude Code: [github.com/hesreallyhim/awesome-claude-code](https://github.com/hesreallyhim/awesome-claude-code)
- Discord: Anthropic Discord server

**Diagnostic command:**
```bash
claude doctor
```

Outputs:
- Installation type and version
- System information
- Configuration status
- Known issues

---

## Comparison with Alternatives

### Feature Matrix

| Feature | Claude Code | Cursor | Windsurf |
|---------|-------------|--------|----------|
| **Interface** | CLI + IDE extensions | Full IDE (VS Code fork) | Full IDE |
| **Primary Use** | Terminal, power users | GUI-first, beginners | Visual coding |
| **Context Window** | 200K (reliable) | 200K (varies) | Auto-indexing |
| **Models** | Claude Opus/Sonnet/Haiku | All frontier models | Multiple models |
| **Cost** | $20-$200/mo usage-based | $20-$200/mo tiers | $15-$30/mo credits |
| **Checkpoints** | Built-in `/rewind` | Manual git | Visual timeline |
| **Subagents** | ✅ Native parallel execution | ❌ Single agent | ⚠️ Limited |
| **MCP Integration** | ✅ Full support | ❌ No | ❌ No |
| **Hooks** | ✅ Automation | ❌ No | ❌ No |
| **Headless Mode** | ✅ CI/CD integration | ❌ GUI only | ❌ GUI only |
| **Custom Commands** | ✅ Slash commands | ⚠️ Limited | ⚠️ Limited |
| **Plugins** | ✅ Plugin system | ❌ Extensions only | ❌ No |
| **Git Integration** | ✅ Native | ✅ Native | ✅ Native |
| **Code Review** | ✅ CLI + GitHub Actions | ✅ In-IDE | ✅ In-IDE |
| **Multi-file Context** | ✅ Excellent | ✅ Very good | ✅ Good |
| **Learning Curve** | Medium-High | Low-Medium | Low |

### Strengths Comparison

**Claude Code best for:**
- ✅ Terminal-first workflows
- ✅ Complex refactoring and architectural changes
- ✅ Automation and CI/CD integration
- ✅ Large codebases requiring deep analysis
- ✅ Custom workflows via plugins/hooks
- ✅ Power users comfortable with CLI

**Cursor best for:**
- ✅ GUI-first developers
- ✅ Real-time code completion (Tab feature)
- ✅ Familiar VS Code interface
- ✅ Access to multiple models (GPT, Claude, etc.)
- ✅ Inline suggestions and quick fixes
- ✅ Beginners to AI coding

**Windsurf best for:**
- ✅ Polished chat experience
- ✅ Visual feedback and immediate edits
- ✅ Front-end and mid-sized projects
- ✅ Clean interface requiring minimal config
- ✅ Developers who prefer GUI over CLI

### Performance Comparison

**Code quality (SWE-bench-like tasks):**
- Claude Code: ~30% fewer reworks, higher first-attempt success
- Cursor: Fast iteration, good for familiar patterns
- Windsurf: Reliable for straightforward tasks

**Speed:**
- Cursor: Fastest (Tab completions, instant suggestions)
- Windsurf: Fast (optimized for responsiveness)
- Claude Code: Slower (deep reasoning, worth wait for complex tasks)

**Context handling:**
- Claude Code: Most reliable for 200K full capacity
- Cursor: Variable, depends on indexing
- Windsurf: Auto-indexed, good for scoped work

### Cost Comparison

**Claude Code:**
```
Free: Not available
Pro: $20/mo (Claude Max) + usage
Heavy use: $50-200/mo
```

**Cursor:**
```
Free: Limited
Pro: $20/mo (unlimited Tab, 500 premium requests)
Ultra: $200/mo (20x usage)
```

**Windsurf:**
```
Free: Limited
Pro: $15/mo (500 credits)
Teams: $30/user (admin features)
```

### When to Use Each

**Use Claude Code when:**
- Working on complex architectural changes
- Need deterministic automation (hooks, CI/CD)
- Prefer terminal-based workflows
- Building custom workflows with plugins
- Processing large codebases in parallel

**Use Cursor when:**
- Daily coding with fast feedback loop
- Want familiar VS Code environment
- Need access to multiple models
- Prefer GUI over CLI
- Working on familiar code patterns

**Use Windsurf when:**
- Front-end focused development
- Want polished, simple interface
- Mid-sized projects (< 50K LOC)
- Team collaboration with minimal setup
- Developers new to AI coding tools

### Hybrid Approach (Recommended)

Many developers use multiple tools:

```bash
# Daily coding and quick iterations
cursor

# Complex refactoring and architecture
claude

# Front-end visual work
windsurf
```

**Example workflow:**
```bash
# 1. Morning standup task: "Implement login form"
#    → Use Cursor for fast iteration

# 2. Code review arrives: "Refactor auth to use JWT"
#    → Use Claude Code for complex refactor

# 3. Designer sends mockup: "Update button styles"
#    → Use Windsurf for visual tweaking
```

---

## Advanced Techniques

### Technique 1: Multi-Repository Workflows

**Challenge:** Working across multiple related repositories

**Solution:** Parent-level CLAUDE.md

```bash
# Directory structure:
~/projects/
├── CLAUDE.md                    # Parent context
├── frontend/
│   └── CLAUDE.md               # Frontend-specific
├── backend/
│   └── CLAUDE.md               # Backend-specific
└── infrastructure/
    └── CLAUDE.md               # Infrastructure-specific

# Parent CLAUDE.md:
```markdown
# Microservices Architecture

## Repositories
- frontend: React app (port 3000)
- backend: Node.js API (port 8000)
- infrastructure: Terraform + K8s

## Inter-service Communication
- REST APIs via HTTP
- Message queue: RabbitMQ
- Service discovery: Consul

## Running Locally
1. cd infrastructure && docker-compose up
2. cd backend && npm run dev
3. cd frontend && npm run dev
```

**Usage:**
```bash
cd ~/projects/backend
claude
# Claude reads both parent and backend CLAUDE.md
> "Update API to match new frontend schema changes"
# Claude understands cross-repo context
```

### Technique 2: Custom Agent Orchestration

**Challenge:** Complex workflows requiring multiple specialized agents

**Solution:** Custom agent configuration

```bash
claude --agents '{
  "architect": {
    "model": "opus-4.5",
    "systemPrompt": "You are a system architect. Design high-level solutions.",
    "tools": ["Read", "Grep"]
  },
  "implementer": {
    "model": "sonnet-4.5",
    "systemPrompt": "You implement detailed solutions based on architecture.",
    "tools": ["Read", "Write", "Bash"]
  },
  "tester": {
    "model": "sonnet-4.5",
    "systemPrompt": "You write comprehensive tests for implementations.",
    "tools": ["Read", "Write", "Bash"]
  },
  "reviewer": {
    "model": "opus-4.5",
    "systemPrompt": "You review code for security, performance, quality.",
    "tools": ["Read", "Grep"]
  }
}'
```

**Usage within session:**
```
> "Design authentication system"
[Architect agent creates design]

> "Implement the architecture"
[Implementer agent writes code]

> "Write tests for implementation"
[Tester agent creates test suite]

> "Review everything"
[Reviewer agent analyzes all code]
```

### Technique 3: Progressive Enhancement

**Challenge:** Large migration/refactor that's too big for single session

**Solution:** Phased approach with checkpoints

```bash
# Phase 1: Setup and planning
claude --plan-mode
> "Plan TypeScript migration for 500-file codebase"
[Save plan to migration_plan.md]

# Phase 2: Batch processing (daily)
for batch in {1..10}; do
    claude -p "Execute migration phase $batch per migration_plan.md:
        - Convert files ${batch}1-${batch}50
        - Run type checker
        - Fix errors
        - Commit when clean" \
        --dangerously-skip-permissions

    # Review daily commit
    git log -1 --stat
done

# Phase 3: Integration
claude
> "All phases complete. Fix remaining type errors across entire codebase."
```

### Technique 4: Dynamic Context Loading

**Challenge:** Different contexts needed for different task types

**Solution:** Task-specific CLAUDE.md loading

```bash
# .claude/contexts/
#   ├── security-review.md
#   ├── performance-optimization.md
#   ├── feature-development.md
#   └── bug-fix.md

# Custom command: .claude/commands/use-context.md
```

```markdown
# Use Context

Load specific context file for focused work:

1. Read .claude/contexts/${CONTEXT_NAME}.md
2. Apply instructions from that context
3. Ignore conflicting instructions from CLAUDE.md
4. Proceed with task
```

**Usage:**
```
> /use-context security-review
> "Review authentication code for vulnerabilities"
```

### Technique 5: Intelligent Caching with MCP

**Challenge:** Repeated expensive operations (API calls, searches)

**Solution:** Custom caching MCP server

```typescript
// mcp-servers/cache-server.ts
import { MCPServer } from '@modelcontextprotocol/sdk';
import { createClient } from 'redis';

const cache = createClient();
const server = new MCPServer({ name: 'cache' });

server.addTool({
  name: 'cached_search',
  description: 'Search with 1-hour cache',
  parameters: {
    query: { type: 'string' }
  },
  handler: async ({ query }) => {
    // Check cache
    const cached = await cache.get(`search:${query}`);
    if (cached) {
      return JSON.parse(cached);
    }

    // Perform search
    const results = await expensiveSearch(query);

    // Cache for 1 hour
    await cache.setEx(`search:${query}`, 3600, JSON.stringify(results));

    return results;
  }
});
```

**Add to Claude:**
```bash
claude mcp add cache -s user -- node mcp-servers/cache-server.ts
```

**Usage:**
```
> "Research best practices for API design (use cached search)"
[First call: Searches and caches]
[Subsequent calls within 1 hour: Returns cached results instantly]
```

### Technique 6: Automated Documentation Sync

**Challenge:** Keeping documentation up to date with code changes

**Solution:** SessionEnd hook that updates docs

```bash
# .claude/hooks/session-end.sh
#!/bin/bash

# Check if code files changed
CODE_CHANGED=$(git diff --name-only HEAD | grep -E '\.(ts|tsx|js|jsx)$')

if [ -n "$CODE_CHANGED" ]; then
    echo "Code changed. Updating documentation..."

    # Headless mode to update docs
    claude -p "Review code changes since last commit:
        $(git diff --name-only HEAD)

        Update relevant documentation:
        - README.md (if API or setup changed)
        - docs/API.md (if endpoints changed)
        - CHANGELOG.md (if user-facing changes)

        Be concise. Only document what actually changed." \
        --output-format json > /tmp/doc-update.json

    # Auto-commit doc updates
    if [ -n "$(git status --porcelain -- docs/ README.md CHANGELOG.md)" ]; then
        git add docs/ README.md CHANGELOG.md
        git commit -m "docs: auto-update from code changes"
    fi
fi
```

### Technique 7: Cost-Optimized Bulk Operations

**Challenge:** Processing 1,000s of similar tasks efficiently

**Solution:** Batch + prompt caching + Haiku model

```bash
#!/bin/bash
# process-bulk.sh

# Use Haiku (fastest, cheapest) with prompt caching

SYSTEM_PROMPT=$(cat <<EOF
You are a code formatter.
Follow these rules:
- Use ESM imports
- Functional components only
- Max 50 lines per function
[1000 lines of detailed instructions]
EOF
)

# First request caches the system prompt
claude -p "$SYSTEM_PROMPT

Process file: $1" --model haiku-4.5

# Subsequent requests reuse cached prompt (90% cheaper)
for file in $(find src -name '*.ts'); do
    claude -p "$SYSTEM_PROMPT

Process file: $file" --model haiku-4.5 &
done

wait
```

**Result:**
- Haiku: 95% cheaper than Opus
- Prompt caching: Additional 90% savings on system prompt
- Total: 99.5% cheaper than baseline (Opus without caching)

### Technique 8: Continuous Integration Agent

**Challenge:** Maintain code quality across team commits

**Solution:** GitHub Action that runs on every commit

```yaml
# .github/workflows/ai-quality-gate.yml
name: AI Quality Gate

on:
  push:
    branches: [main, develop]
  pull_request:

jobs:
  quality-check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0  # Full history for comparison

      - name: Run AI Quality Checks
        env:
          ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
        run: |
          npm install -g @anthropic-ai/claude-code

          # Get changed files
          if [ "${{ github.event_name }}" == "pull_request" ]; then
            BASE_SHA=${{ github.event.pull_request.base.sha }}
          else
            BASE_SHA=${{ github.event.before }}
          fi

          CHANGED_FILES=$(git diff --name-only $BASE_SHA ${{ github.sha }})

          # Run quality checks
          claude -p "Quality gate check for changed files:
            $CHANGED_FILES

            Check for:
            1. Security vulnerabilities (SQL injection, XSS, etc.)
            2. Performance anti-patterns
            3. Missing tests
            4. Code smells
            5. Undocumented public APIs

            Fail CI if critical issues found.
            Output JSON with:
            - status: pass/fail
            - issues: [...]" \
            --output-format json > quality-report.json

          # Fail CI if issues found
          if jq -e '.status == "fail"' quality-report.json; then
            echo "Quality gate failed:"
            jq -r '.issues[] | "- \(.severity): \(.file):\(.line) - \(.message)"' quality-report.json
            exit 1
          fi

          echo "Quality gate passed ✅"
```

### Technique 9: Self-Healing Code

**Challenge:** Automatically fix common issues

**Solution:** Pre-commit hook with Claude Code

```bash
# .git/hooks/pre-commit
#!/bin/bash

echo "Running self-healing pre-commit..."

# Get staged files
STAGED=$(git diff --cached --name-only --diff-filter=ACM)

# Run Claude to auto-fix common issues
claude -p "Auto-fix common issues in staged files:
  $STAGED

  Fix:
  - Linting errors (auto-fixable only)
  - Missing semicolons
  - Unused imports
  - Console.log statements (remove in production code)
  - TODO comments without ticket references

  DO NOT change business logic.
  DO NOT add features.
  Only fix obvious issues.

  Run linter after fixes to verify." \
  --dangerously-skip-permissions

# Re-stage auto-fixed files
git add $STAGED

echo "Self-healing complete ✅"
```

### Technique 10: Knowledge Base Evolution

**Challenge:** CLAUDE.md becomes outdated as project evolves

**Solution:** Automated CLAUDE.md maintenance

```bash
# .claude/commands/update-claude-md.md
```

```markdown
# Update CLAUDE.md

Analyze codebase changes since last CLAUDE.md update:

1. Read current CLAUDE.md
2. Scan codebase for:
   - New dependencies (package.json)
   - New npm scripts
   - New project structure (directories added/removed)
   - New coding patterns in recent commits
3. Identify what's outdated or missing in CLAUDE.md
4. Update CLAUDE.md to reflect current state
5. Keep it concise (1-3 pages max)
6. Maintain existing sections unless obsolete
```

**Usage (monthly):**
```bash
claude
> /update-claude-md

git add CLAUDE.md
git commit -m "docs: update CLAUDE.md for current codebase state"
```

---

## Summary: Maximizing Claude Code CLI

### Key Takeaways

**1. Terminal-first, power-user focused**
- Deep codebase understanding through agentic search
- 200K token context window (reliable)
- Best for complex refactors and architectural work

**2. Extensive customization**
- CLAUDE.md for project context
- Custom slash commands for workflows
- Hooks for automation
- MCP for tool integration
- Plugins for extensibility

**3. Automation-friendly**
- Headless mode for CI/CD
- GitHub Actions integration
- Subagents for parallel execution
- Background tasks for long operations

**4. Cost-effective**
- Model selection: Haiku/Sonnet/Opus
- `/clear` frequently (50-70% savings)
- Prompt caching (90% savings on repeated context)
- Batch processing (50% savings)

**5. Safety features**
- Checkpoint system for instant rollback
- Permission controls
- Hooks for validation
- Read-only plan mode

### Getting Started Checklist

**Day 1: Installation & Setup**
- [ ] Install Claude Code (native or npm)
- [ ] Authenticate with Claude Max or API account
- [ ] Run `claude doctor` to verify
- [ ] Create first CLAUDE.md in project root

**Week 1: Core Features**
- [ ] Use `/clear` between tasks
- [ ] Create 2-3 custom slash commands
- [ ] Try checkpoint system (`/rewind`)
- [ ] Monitor costs with `/cost`
- [ ] Install 1-2 MCP servers (filesystem, GitHub)

**Week 2-4: Advanced Features**
- [ ] Set up hooks for automation
- [ ] Configure permission settings
- [ ] Try headless mode for scripting
- [ ] Experiment with subagents for parallel work
- [ ] Install team plugins

**Month 2+: Optimization**
- [ ] Integrate with CI/CD
- [ ] Create project-specific plugins
- [ ] Build custom MCP servers
- [ ] Optimize costs (model selection, caching)
- [ ] Share workflows with team

### Essential Resources

**Official:**
- Docs: [docs.claude.com/en/docs/claude-code](https://docs.claude.com/en/docs/claude-code)
- GitHub: [github.com/anthropics/claude-code](https://github.com/anthropics/claude-code)
- Best Practices: [anthropic.com/engineering/claude-code-best-practices](https://www.anthropic.com/engineering/claude-code-best-practices)

**Community:**
- Awesome Claude Code: [github.com/hesreallyhim/awesome-claude-code](https://github.com/hesreallyhim/awesome-claude-code)
- Cheat Sheet: [shipyard.build/blog/claude-code-cheat-sheet](https://shipyard.build/blog/claude-code-cheat-sheet)
- ClaudeLog: [claudelog.com](https://claudelog.com)

**Comparisons:**
- vs Cursor: [qodo.ai/blog/claude-code-vs-cursor](https://www.qodo.ai/blog/claude-code-vs-cursor/)
- vs Windsurf: [datacamp.com/blog/windsurf-vs-cursor](https://www.datacamp.com/blog/windsurf-vs-cursor)

---

## Sources

- [Claude Code Official GitHub Repository](https://github.com/anthropics/claude-code)
- [Claude Code CLI Reference Documentation](https://docs.claude.com/en/docs/claude-code/cli-reference)
- [Shipyard Claude Code Cheatsheet](https://shipyard.build/blog/claude-code-cheat-sheet/)
- [Claude Code Best Practices by Anthropic](https://www.anthropic.com/engineering/claude-code-best-practices)
- [Awesome Claude Code Community Repository](https://github.com/hesreallyhim/awesome-claude-code)
- [ClaudeLog Documentation Portal](https://claudelog.com/)
- [Claude Code Setup Guide](https://docs.claude.com/en/docs/claude-code/setup)
- [Common Workflows Documentation](https://docs.claude.com/en/docs/claude-code/common-workflows)
- [Checkpointing Documentation](https://docs.claude.com/en/docs/claude-code/checkpointing)
- [Claude Code Hooks Guide](https://docs.claude.com/en/docs/claude-code/hooks-guide)
- [MCP Integration Documentation](https://docs.anthropic.com/en/docs/claude-code/mcp)
- [Model Context Protocol Introduction](https://www.anthropic.com/news/model-context-protocol)
- [Claude Code GitHub Actions](https://github.com/anthropics/claude-code-action)
- [Claude Code Plugins Documentation](https://code.claude.com/docs/en/plugins)
- [Customize Claude Code with Plugins](https://www.claude.com/blog/claude-code-plugins)
- [Cost Management Guide](https://docs.claude.com/en/docs/claude-code/costs)
- [Claude Code vs Cursor Comparison](https://www.qodo.ai/blog/claude-code-vs-cursor/)
- [Windsurf vs Cursor Comparison](https://www.datacamp.com/blog/windsurf-vs-cursor)
