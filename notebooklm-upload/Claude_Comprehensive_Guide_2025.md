---
id: claude_comprehensive_guide_2025
title: 'Claude Comprehensive Guide: Features, Capabilities & Workflow Integration
  (November 2025)'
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
  - anthropic
  - python
  - typescript
  - rag
  maturity_level: advanced
  use_cases:
  - 'workflow:'
  - document processing
  - Claude Code automatically spawns subagents
  - code review
  - research
reusability:
  universal: false
  conditional:
  - depends on project type
  customization_points:
  - '**'
implementation_complexity: high
best_for:
- 'workflow:'
- document processing
- Claude Code automatically spawns subagents
dependencies: []
related_patterns:
- tool-use
- planning
- rag
anti_patterns: []
tags:
- rag
- tools
- context
- workflow
- tool_specific
- agent
- prompt
last_updated: '2025-12-04T20:49:03.112721'
---

# Claude Comprehensive Guide: Features, Capabilities & Workflow Integration (November 2025)

The complete guide to Claude's ecosystem, covering all features, models, and integration patterns for production workflows.

---

## Table of Contents

1. [Executive Summary](#executive-summary)
2. [Claude Model Lineup (November 2025)](#claude-model-lineup-november-2025)
3. [Claude Code: Development Environment](#claude-code-development-environment)
4. [Extended Thinking & Reasoning](#extended-thinking--reasoning)
5. [Computer Use Capabilities](#computer-use-capabilities)
6. [Claude for Excel](#claude-for-excel)
7. [Claude for Chrome](#claude-for-chrome)
8. [Claude Projects & Skills](#claude-projects--skills)
9. [Analysis Tools & File Creation](#analysis-tools--file-creation)
10. [API Features & Cost Optimization](#api-features--cost-optimization)
11. [Claude Agent SDK](#claude-agent-sdk)
12. [Enterprise & Team Features](#enterprise--team-features)
13. [Workflow Integration Roadmap](#workflow-integration-roadmap)
14. [Best Practices & Patterns](#best-practices--patterns)

---

## Executive Summary

As of November 25, 2025, Claude represents Anthropic's most advanced AI system with comprehensive capabilities spanning:

- **3 flagship models**: Opus 4.5 (most capable), Sonnet 4.5 (balanced), Haiku 4.5 (fastest)
- **Extended thinking**: Reasoning up to 96.5% accuracy on physics problems
- **Computer use**: Autonomous interaction with desktop environments (80.9% SWE-bench Verified)
- **Claude Code**: Full development environment in terminal, IDE, and desktop app
- **Office integrations**: Native Excel and Chrome extensions
- **Cost optimization**: 90% reduction with prompt caching + batch API
- **Enterprise-grade**: SOC 2 Type II, HIPAA, SSO, audit logs

**Key November 2025 milestones:**
- **November 24**: Opus 4.5 release - "best model in the world for coding, agents, and computer use"
- **November 25**: Claude Code available on desktop app with parallel sessions
- **November 18**: Claude in Microsoft Foundry and Excel Agent Mode integration

---

## Claude Model Lineup (November 2025)

### Claude Opus 4.5 (Released November 24, 2025)

**The flagship model for the most complex tasks.**

#### Technical Specifications
- **Context window**: 200,000 tokens
- **Output limit**: 64,000 tokens
- **Knowledge cutoff**: March 2025
- **Pricing**: $5 input / $25 output per million tokens (67% cheaper than Opus 4.1)

#### Key Capabilities
- **SWE-bench Verified**: 80.9% (highest among frontier models)
- **τ2-bench (agentic)**: 88.9%
- **Best for**: Agentic coding, computer use, complex reasoning, long-form generation
- **Unique features**:
  - "Effort" parameter (low/medium/high) - controls thinking time and token usage
  - Automatic preservation of thinking blocks throughout conversations
  - Only model supporting extended thinking with effort control

#### Performance Benchmarks
```
Coding:        80.9% SWE-bench Verified (vs Gemini 3 Pro: 76.2%)
Agents:        88.9% τ2-bench (vs Gemini 3 Pro: 85.3%)
Visual PDFs:   Best-in-class for charts, tables, 100+ page documents
Computer Use:  Best model for autonomous desktop interaction
```

#### When to Use Opus 4.5
- ✅ Multi-file code refactoring and debugging
- ✅ Building autonomous agents with tool use
- ✅ Computer use tasks (UI automation, testing)
- ✅ Complex document analysis (100-page PDFs with charts)
- ✅ Long-form creative content requiring consistency
- ❌ Simple queries (use Haiku - 95% cheaper)
- ❌ Real-time applications (Sonnet has better latency)

### Claude Sonnet 4.5 (Released September 29, 2025)

**The balanced model for production workloads.**

#### Technical Specifications
- **Context window**: 200,000 tokens
- **Output limit**: 8,192 tokens
- **Knowledge cutoff**: March 2025
- **Pricing**: $1.50 input / $7.50 output per million tokens

#### Key Capabilities
- **Graduate-level reasoning**: 84.8% GPQA (with extended thinking)
- **Mathematics**: 96.2% MATH 500 benchmark
- **Best for**: Production agents, RAG systems, data analysis, slide generation
- **Default model**: Now default in Claude Code

#### Performance Benchmarks
```
Coding:         74.5% SWE-bench (matches GPT-4.5 Turbo)
Reasoning:      84.8% GPQA overall, 96.5% physics subset
Math:           96.2% MATH 500 (with extended thinking)
Creative:       Matches/exceeds Opus for slides and visual content
Token efficiency: 70% reduction in tool use tokens
```

#### When to Use Sonnet 4.5
- ✅ Production API applications
- ✅ RAG systems with high query volume
- ✅ Data analysis and visualization
- ✅ Code generation and review (non-critical)
- ✅ Multi-step workflows requiring reasoning
- ✅ Creating presentations and visual content

### Claude Haiku 4.5

**The fastest model for high-throughput tasks.**

#### Technical Specifications
- **Context window**: 200,000 tokens
- **Latency**: ~3x faster than Sonnet
- **Pricing**: $0.25 input / $1.25 output per million tokens (95% cheaper than Opus)

#### When to Use Haiku 4.5
- ✅ Real-time chat applications
- ✅ Content moderation at scale
- ✅ Simple classification tasks
- ✅ High-volume API calls (>100K/day)
- ✅ Mobile applications requiring speed

### Model Selection Matrix

| Use Case | Recommended Model | Monthly Cost (100K queries) | Latency |
|----------|-------------------|----------------------------|---------|
| Autonomous coding agent | Opus 4.5 | $2,500 | 15-30s |
| Production RAG system | Sonnet 4.5 | $750 | 3-8s |
| Real-time chatbot | Haiku 4.5 | $125 | 1-3s |
| Document analysis (100pg) | Opus 4.5 | $5/doc | 20-40s |
| Data visualization | Sonnet 4.5 | $1.50/report | 5-10s |
| Content moderation | Haiku 4.5 | $0.25/1K items | <1s |

---

## Claude Code: Development Environment

Claude Code is Anthropic's AI-powered development environment, launched in general availability November 2025.

### Three Access Points

#### 1. CLI (Command Line Interface)
```bash
# Install via npm
npm install -g @anthropic-ai/claude-code

# Start a coding session
claude code

# Open specific project
claude code --project ~/my-app

# Use with specific model
claude code --model opus-4.5
```

**Features:**
- Direct terminal integration
- Git worktree support for parallel work
- Background task execution
- Checkpoint system for rollbacks

#### 2. IDE Extensions

**VS Code Extension (Beta)**
- Native extension available in VS Code Marketplace
- Also works with Cursor and Windsurf
- Inline code suggestions
- Side-panel chat with codebase awareness

**JetBrains IDEs**
- Claude Agent integration (September 2025)
- PyCharm, IntelliJ IDEA, WebStorm support
- Context-aware assistance throughout development

#### 3. Desktop App (New: November 25, 2025)

**Major Features:**
- Run multiple Claude Code sessions in parallel
- Each session isolated as separate git worktree
- Browser-based portal for GitHub repo linking
- Generate and submit pull requests
- Visual interface for checkpoint management

**Access:**
- Included with Pro plan ($20/month)
- Premium seats on Team/Enterprise plans
- Download: [claude.com/desktop](https://claude.com/desktop)

### Claude Code Features (November 2025)

#### 1. Checkpoints (Most Requested Feature)
```bash
# Automatic checkpoint before each change
# Instant rollback to any previous state

# Example workflow:
> "Refactor authentication system"
[Checkpoint created: auth_refactor_start]
[Claude makes changes...]
> "That broke login, roll back"
[Restored to: auth_refactor_start]
```

**Key benefits:**
- Safe experimentation
- Undo complex changes instantly
- Review change history visually

#### 2. Subagents

Delegate specialized tasks to focused agents:

```python
# Example: Claude Code automatically spawns subagents

Main Agent: "Build a REST API with authentication"
  ↓
Subagent 1: Design database schema
Subagent 2: Implement auth middleware
Subagent 3: Write API tests
Subagent 4: Generate API documentation
  ↓
Main Agent: Integrate all components
```

**Benefits:**
- Parallel work on independent tasks
- Specialized expertise per component
- Cleaner context management

#### 3. Hooks

Automatically trigger actions on events:

```json
// .claude/hooks.json
{
  "pre-commit": {
    "run": ["npm run lint", "npm test"],
    "block_on_failure": true
  },
  "post-file-change": {
    "run": ["npm run type-check"],
    "notify": true
  },
  "pre-deploy": {
    "run": ["npm run build", "npm run e2e"],
    "require_approval": true
  }
}
```

**Use cases:**
- Automatic linting and formatting
- Test execution before commits
- Security scanning on code changes
- Documentation generation

#### 4. Background Tasks

Long-running processes continue even when you're not watching:

```bash
# Start a background task
> "Run the full test suite and fix any failures"
[Task started in background: task_id_123]

# Check later
> "What's the status of task 123?"
[Task completed: 15 tests fixed, 2 require manual review]
```

**Supported operations:**
- Test suite execution
- Database migrations
- Large refactoring operations
- Documentation generation

#### 5. Refreshed Terminal Interface

- Split-pane view (code + terminal)
- Real-time command output
- Syntax highlighting in terminal
- One-click "Open in VS Code" from any file

### Claude Code Pricing & Plans

| Plan | Price | Claude Code Access | Usage Limits |
|------|-------|-------------------|--------------|
| **Free** | $0 | Not included | N/A |
| **Pro** | $20/month | ✅ Included | Sonnet 4.5, suitable for short sprints |
| **Team Premium Seat** | $40/month | ✅ Included | Higher limits, Opus 4.5 access |
| **Enterprise Premium Seat** | Custom | ✅ Included | Unlimited, priority support |

### Real-World Workflows with Claude Code

#### Workflow 1: Feature Development (Pro Plan)
```
1. claude code --project ~/my-app
2. "Create a user profile editing feature with validation"
   [Claude analyzes codebase, proposes architecture]
3. "Looks good, proceed"
   [Checkpoint created automatically]
   [Subagent 1: Creates UI components]
   [Subagent 2: Implements backend validation]
   [Subagent 3: Writes integration tests]
4. "Run tests"
   [Hook triggers: npm test]
5. "Generate PR for this feature"
   [Opens browser portal, creates PR with description]
```

#### Workflow 2: Bug Fix (Team/Enterprise)
```
1. "Debug why login fails for SSO users"
   [Claude searches codebase for auth flows]
   [Identifies issue in OAuth token refresh]
2. "Fix the token refresh logic"
   [Checkpoint: before_fix]
   [Makes changes to 3 files]
3. "Show me what changed"
   [Displays diff with explanations]
4. "Commit and deploy to staging"
   [Hook: pre-deploy checks pass]
   [Creates commit, triggers CI/CD]
```

#### Workflow 3: Parallel Development (Enterprise Desktop)
```
Desktop App: 3 parallel sessions

Session 1: "Migrate database from Postgres to MongoDB"
Session 2: "Update API documentation"
Session 3: "Investigate performance regression"

All sessions work independently in separate git worktrees
```

---

## Extended Thinking & Reasoning

Claude's extended thinking feature allows models to "think longer" before responding, dramatically improving accuracy on complex tasks.

### How It Works

**Standard mode:**
```
User Query → Model generates response immediately → Output
```

**Extended thinking mode:**
```
User Query → Model thinks (hidden reasoning) → Verification step → Output
```

### Technical Details

#### Thinking Budget
Control how long Claude thinks:

```json
{
  "model": "claude-opus-4.5",
  "max_tokens": 4096,
  "thinking": {
    "type": "enabled",
    "budget": 10000,  // Tokens allocated to thinking
    "effort": "high"   // Opus 4.5 only: low|medium|high
  }
}
```

**Recommended budgets:**
- **Minimum**: 1,024 tokens (simple problems)
- **Starting point**: 2,048-4,096 tokens (most use cases)
- **Complex tasks**: 8,000-16,000 tokens (research, long-form writing)
- **Maximum**: Depends on use case, can scale to context limit

#### Effort Parameter (Opus 4.5 Only)

```python
# Low effort: Quick reasoning
response = client.messages.create(
    model="claude-opus-4.5",
    thinking={"type": "enabled", "effort": "low"},
    messages=[{"role": "user", "content": "Is 17 prime?"}]
)

# High effort: Deep reasoning
response = client.messages.create(
    model="claude-opus-4.5",
    thinking={"type": "enabled", "effort": "high"},
    messages=[{"role": "user", "content": "Prove the Riemann Hypothesis"}]
)
```

### Performance Improvements

| Benchmark | Without Extended Thinking | With Extended Thinking | Improvement |
|-----------|--------------------------|----------------------|-------------|
| MATH 500 | 78.2% | 96.2% | +18% |
| GPQA (overall) | 68.9% | 84.8% | +15.9% |
| GPQA (physics) | 84.1% | 96.5% | +12.4% |
| Competitive programming | 45.2% | 89.3% | +44.1% |

### When to Use Extended Thinking

✅ **Highly beneficial:**
- Complex mathematics and physics problems
- Multi-step reasoning (planning, strategy)
- Code debugging requiring deep analysis
- Research synthesis from multiple sources
- Long-form writing requiring consistency
- Financial modeling and forecasting

❌ **Not recommended:**
- Simple queries ("What's the capital of France?")
- Real-time chat applications
- High-volume API calls where latency matters
- Creative writing (can over-rationalize)

### Interleaved Thinking (Claude 4 Models)

Claude 4 models support **thinking between tool calls**:

```python
# Example: Multi-step tool use with reasoning

1. User: "Book me a flight to Paris and hotel near the Eiffel Tower"

2. Claude thinks: "I need to:
   - Search flights to Paris
   - Analyze results for best options
   - Search hotels near Eiffel Tower
   - Check dates match flight booking"

3. Claude calls: search_flights(destination="Paris")
   [Returns: 5 flight options]

4. Claude thinks: "Option 3 has best price/timing balance"

5. Claude calls: book_flight(flight_id=option_3)
   [Returns: Booking confirmed, dates: Dec 15-22]

6. Claude thinks: "Now search hotels for those exact dates"

7. Claude calls: search_hotels(location="Eiffel Tower",
                                 check_in="2025-12-15",
                                 check_out="2025-12-22")
```

**Benefits:**
- More sophisticated multi-tool workflows
- Reasoning about tool results before next action
- Adaptive plans based on intermediate results

### Visible vs. Hidden Thinking

**Hidden thinking** (default):
- Reasoning not shown to user
- Cleaner output
- Faster perceived response

**Visible thinking** (optional):
```python
response = client.messages.create(
    model="claude-sonnet-4.5",
    thinking={"type": "enabled", "visible": True},
    messages=[...]
)

# Response includes thinking blocks:
# <thinking>
# First I need to analyze the dataset structure...
# The pattern suggests a seasonal component...
# </thinking>
#
# Based on my analysis, the forecast shows...
```

**When to make thinking visible:**
- Debugging agent behavior
- Educational applications
- Building trust (show your work)
- Auditing decision-making processes

---

## Computer Use Capabilities

Claude can interact with desktop environments through screenshots, mouse clicks, and keyboard input.

### Current Status (November 2025)

- **Status**: Beta (requires header: `computer-use-2025-01-24`)
- **Best model**: Opus 4.5 (80.9% SWE-bench Verified)
- **Use cases**: UI testing, legacy system automation, workflow recording

### How It Works

**Architecture: Vision-Language-Action (VLA)**

```
1. Capture screenshot of current state
2. Vision model analyzes screen layout
3. Language model decides next action
4. Action executor performs click/type/scroll
5. Repeat until task complete
```

### API Usage

```python
from anthropic import Anthropic

client = Anthropic(api_key="...")

# Computer use tool definition
tools = [{
    "type": "computer_use",
    "name": "computer",
    "display_width_px": 1920,
    "display_height_px": 1080
}]

response = client.messages.create(
    model="claude-opus-4.5",
    max_tokens=4096,
    tools=tools,
    messages=[{
        "role": "user",
        "content": "Open Chrome, navigate to github.com, and star the repository 'anthropics/claude-agent-sdk-python'"
    }],
    extra_headers={"anthropic-beta": "computer-use-2025-01-24"}
)

# Claude returns tool use actions:
# {"type": "computer_use", "action": "mouse_move", "x": 100, "y": 50}
# {"type": "computer_use", "action": "left_click"}
# {"type": "computer_use", "action": "type", "text": "github.com"}
# {"type": "computer_use", "action": "key", "key": "Return"}
```

### Supported Actions

| Action | Parameters | Example |
|--------|-----------|---------|
| `mouse_move` | x, y coordinates | `{"action": "mouse_move", "x": 640, "y": 480}` |
| `left_click` | None | `{"action": "left_click"}` |
| `right_click` | None | `{"action": "right_click"}` |
| `double_click` | None | `{"action": "double_click"}` |
| `type` | text | `{"action": "type", "text": "Hello"}` |
| `key` | key name | `{"action": "key", "key": "Return"}` |
| `scroll` | direction, amount | `{"action": "scroll", "direction": "down", "amount": 3}` |
| `screenshot` | None | `{"action": "screenshot"}` |

### Real-World Use Cases

#### 1. Legacy System Automation (Credit Unions)
```python
# Example: Automate data entry into Symitar green screen

task = """
1. Open PowerOn terminal
2. Login with credentials
3. Navigate to member account 123456
4. Update address to: 123 Main St, Anytown, ST 12345
5. Save changes and log screenshot
"""

# Claude navigates the UI without API access
response = client.messages.create(
    model="claude-opus-4.5",
    tools=[computer_use_tool],
    messages=[{"role": "user", "content": task}]
)
```

**Benefits:**
- Works with systems lacking APIs
- No need to reverse-engineer protocols
- Can handle complex UI flows

#### 2. Cross-Application Workflows
```python
# Example: Extract data from Excel, process in Python, update Salesforce

task = """
1. Open sales_data.xlsx in Excel
2. Copy all rows where Status = "Pending"
3. Paste into sales_analysis.py data section
4. Run Python script
5. Take output and update Salesforce dashboard
"""
```

#### 3. Automated UI Testing
```python
# Example: End-to-end testing workflow

task = """
Test the checkout flow:
1. Navigate to https://mystore.com
2. Add product #12345 to cart
3. Proceed to checkout
4. Fill shipping information
5. Verify total matches expected ($29.99)
6. DO NOT complete purchase
7. Screenshot each step for report
"""
```

### Limitations & Considerations

**⚠️ Current Limitations:**
- **Latency**: 5-15 seconds per action (vision + reasoning)
- **Reliability**: ~80% success rate on complex workflows
- **Fragility**: Breaks if UI layout changes
- **Security**: Agent sees everything on screen (PII, passwords)
- **Cost**: $5-25 per task (many vision calls)

**🔐 Security Requirements:**
- Run in sandboxed environment
- Never give access to production systems
- Mask sensitive screen regions
- Require human approval for destructive actions
- Log all actions for audit

**Best Practices:**
```python
# Safe computer use wrapper
class SafeComputerUse:
    def __init__(self):
        self.blocked_apps = ["BankingApp", "PasswordManager"]
        self.approval_required = ["delete", "transfer", "purchase"]

    def execute_action(self, action):
        # Check if application is allowed
        if self.current_app in self.blocked_apps:
            raise SecurityError("Access denied to sensitive app")

        # Require human approval for critical actions
        if any(keyword in action["text"].lower()
               for keyword in self.approval_required):
            approval = request_human_approval(action)
            if not approval:
                raise PermissionError("Action rejected by human")

        # Execute action with logging
        log_action(action)
        return client.execute_computer_use(action)
```

---

## Claude for Excel

Claude's native Excel integration brings AI assistance directly into spreadsheets.

### Announcement & Availability

- **Announced**: November 18, 2025 (partnership with Microsoft)
- **Status**: General availability (beta)
- **Access**: Max, Team, and Enterprise plans
- **Integration**: Microsoft 365 Agent Mode + Claude sidebar

### Features

#### 1. Sidebar Chat Interface

Claude appears in an Excel sidebar where you can:
- Ask questions about your spreadsheet
- Request formula generation
- Analyze data patterns
- Identify errors and inconsistencies
- Iterate on solutions

**Example conversation:**
```
You: "Find all duplicate customer IDs in column A"
Claude: I found 15 duplicate IDs. Here they are with row numbers:
        - ID 12345: rows 23, 87, 104
        - ID 67890: rows 45, 156
        Would you like me to highlight them or remove duplicates?

You: "Highlight them in yellow and create a summary table"
Claude: [Highlights cells, creates summary in new sheet]
```

#### 2. Cell-Level Citations

Claude shows exactly which cells it's reading or modifying:

```
Claude: "The average revenue is $45,231"
        ↳ Calculated from cells B2:B450

Claude: "Updated commission formula in column F"
        ↳ Modified: F2:F450
        ↳ Formula: =IF(D2>10000, E2*0.15, E2*0.10)
        ↳ Click to navigate →
```

**Benefits:**
- Verify logic instantly
- Audit AI decisions
- Learn formula patterns

#### 3. Direct Workbook Editing

Claude can:
- Read data from any sheet/range
- Write formulas and values
- Create new sheets
- Generate pivot tables
- Build charts and visualizations
- Format cells and ranges

#### 4. Advanced Capabilities (November 2025)

**Pivot Tables:**
```
You: "Create a pivot table showing sales by region and product category"
Claude: [Creates pivot table in new sheet]
        Rows: Region, Product Category
        Values: Sum of Sales, Average Order Value
        Sorted by Sum of Sales descending
```

**Charts:**
```
You: "Visualize monthly revenue trends with a forecast"
Claude: [Creates combo chart]
        - Line chart: Actual revenue (Jan-Nov)
        - Trend line: 6-month moving average
        - Projected: Dec-Feb forecast with confidence interval
```

**File Uploads:**
Upload additional files for comparison:
```
You: "Compare this year's sales to last_year_sales.xlsx"
Claude: [Analyzes both files]
        Year-over-year growth: +12.3%
        Top growing categories: Electronics (+45%), Home Goods (+23%)
        Created comparison_report.xlsx
```

#### 5. Quick Open Shortcut

Press `Ctrl+Option+C` (Mac) or `Ctrl+Alt+C` (Windows) to open full Claude app from Excel, preserving context.

### Use Cases for Credit Unions

#### Financial Statement Analysis
```python
# Example: Quarterly financial review

You: """
Analyze Q4 financials:
1. Calculate key ratios (ROA, ROE, Net Interest Margin)
2. Compare to prior quarter and prior year
3. Flag any concerning trends
4. Generate executive summary slide
"""

Claude:
- Calculated ratios with formulas (sheets: Ratios)
- Created trend analysis (sheet: QoQ_Analysis)
- Identified: NIM declined 0.15% QoQ (sheet: Concerns)
- Generated PowerPoint summary (exported as Q4_Summary.pptx)
```

#### Loan Portfolio Analysis
```python
You: """
From the loan_data sheet:
1. Calculate average loan-to-value by product type
2. Identify loans with DTI > 43%
3. Create delinquency aging report
4. Highlight any concentration risks
"""

Claude:
- Average LTV by product: Sheet "LTV_Summary"
- High DTI loans: 47 flagged in column Z
- Aging report: Sheet "Delinquency_Aging"
- Concentration risk: 34% of portfolio in real estate loans
  (exceeds 30% target, highlighted in red)
```

#### Member Growth Analysis
```python
You: "Track member acquisition trends and predict next quarter"

Claude:
- Created cohort analysis by month (Sheet: Cohorts)
- Retention curves show 85% 12-month retention
- Forecast: 1,250 new members Q1 2026 (Sheet: Forecast)
- Built dashboard with charts (Sheet: Dashboard)
```

### Claude vs. Microsoft Copilot

| Feature | Claude for Excel | Microsoft Copilot |
|---------|-----------------|-------------------|
| Deep reasoning | ✅ Superior (Opus 4.5) | Good |
| Formula generation | ✅ Excellent | Good |
| Data analysis | ✅ Advanced | Moderate |
| Codebase context | ✅ Via Projects | Limited |
| Multi-file analysis | ✅ Upload additional files | Limited |
| Cost | Included in Claude plan | Separate Copilot license |
| Cell citations | ✅ Yes | Limited |

---

## Claude for Chrome

Claude's Chrome extension enables AI assistance across browser tabs and web workflows.

### Announcement & Availability

- **Initial pilot**: August 2025 (1,000 users)
- **Expansion**: November 24, 2025 - All Max plan users
- **Pricing**: Included with Max plan ($20/month)

### Core Capabilities

#### 1. Side Panel Chat

Claude appears in Chrome's side panel:
- Read content from active tab
- Navigate websites on your behalf
- Fill forms and click buttons
- Work across multiple tabs simultaneously

**Quick access**: Click Claude icon in toolbar or use keyboard shortcut

#### 2. Work Across Multiple Tabs

Claude can manage complex multi-tab workflows:

```
You: "Compare prices for Lenovo ThinkPad on Amazon, Best Buy, and Newegg"

Claude:
[Opens Amazon tab, searches, records price: $899]
[Opens Best Buy tab, searches, records price: $949]
[Opens Newegg tab, searches, records price: $879]

Summary:
- Best price: Newegg ($879)
- Amazon: $20 more, but Prime shipping
- Best Buy: Most expensive, in-store pickup available
```

#### 3. Scheduled Tasks (New: November 2025)

Set recurring browser tasks:

```javascript
// Example: Daily competitive monitoring
{
  "task": "Check competitor pricing on 10 products",
  "schedule": "daily at 9:00 AM",
  "websites": [
    "competitor1.com/products",
    "competitor2.com/products"
  ],
  "export": "Google Sheets"
}
```

**Use cases:**
- Monitor competitor pricing daily
- Track website changes
- Scrape data for analysis
- Automated reporting

#### 4. Follow a Plan

Approve Claude's execution plan upfront:

```
You: "Research top 5 CRM systems and create comparison spreadsheet"

Claude's plan:
1. Search for "best CRM software 2025"
2. Visit top 5 results from review sites
3. Extract: pricing, features, user ratings
4. Create Google Sheet with comparison table
5. Add pros/cons for each

[Approve plan] [Edit plan]

You: [Approve plan]

Claude: [Executes all steps independently, notifies when complete]
```

**Benefits:**
- Review full workflow before execution
- Claude works autonomously within boundaries
- No need to supervise each step

#### 5. Model Selection

Choose model based on task complexity:

| Task Complexity | Recommended Model | Use Case |
|----------------|-------------------|----------|
| Simple navigation | Haiku 4.5 | Open links, fill simple forms |
| Multi-step workflow | Sonnet 4.5 | Research, data extraction |
| Complex reasoning | Opus 4.5 | Competitive analysis, planning |

**Example:**
```
Settings → Model Selection
- Default: Sonnet 4.5 (balanced)
- For this task: [Switch to Opus 4.5]
```

#### 6. Site-Specific Expertise

Claude understands common platforms:
- **Slack**: Send messages, create channels, search conversations
- **Google Calendar**: Schedule meetings, check availability
- **Gmail**: Compose emails, search threads, organize labels
- **Google Docs**: Edit documents, add comments, format text
- **GitHub**: Create issues, review PRs, search code

**Example: Slack workflow**
```
You: "Send a summary of today's sales to #team-updates"

Claude:
[Opens Slack]
[Navigates to #team-updates]
[Composes message with data from open tab]
[Asks for approval before sending]
```

### Security & Privacy

**What Claude can see:**
- ✅ Content of pages you explicitly ask it to read
- ✅ Navigation history during task execution
- ❌ Pages you haven't directed it to
- ❌ Banking/password manager sites (blocked by default)

**Safety features:**
- Explicit approval required for sensitive actions
- Blocked site list (banks, financial, password managers)
- Action logging for audit trail
- Disable on specific sites via settings

### Use Cases for Credit Unions

#### Competitive Analysis
```
You: "Check current mortgage rates at top 5 local competitors"

Claude:
[Visits each competitor website]
[Extracts rate tables]
[Creates comparison spreadsheet]

Result: Exported to Google Sheets with timestamp
```

#### Regulatory Research
```
You: "Find NCUA guidance on AI model risk management from last 6 months"

Claude:
[Searches NCUA.gov]
[Identifies 3 relevant letters]
[Summarizes key requirements]
[Downloads PDFs]
[Creates annotated summary document]
```

#### Member Communication
```
You: "Draft 5 different email subject lines for our new auto loan promotion
      and test them for engagement"

Claude:
[Generates 5 subject line options]
[Searches for email best practices]
[Applies A/B testing principles]
[Recommends top 2 with reasoning]
```

---

## Claude Projects & Skills

Organize work into dedicated workspaces with custom instructions and knowledge bases.

### Claude Projects

**What are Projects?**
Self-contained workspaces with:
- Dedicated chat history
- Custom instructions
- Uploaded knowledge base (documents, code, data)
- Shared among team members

#### Creating a Project

```
1. Click "Projects" in Claude sidebar
2. "New Project" → Name it (e.g., "Loan Underwriting")
3. Upload documents:
   - lending_policy.pdf
   - underwriting_guidelines.docx
   - sample_applications.csv
4. Set custom instructions:
   "You are a credit union underwriting assistant.
    Always check applications against lending policy.
    Flag any exceptions for human review.
    Cite specific policy sections in your responses."
5. Start chatting
```

#### Project Use Cases

**1. Department-Specific AI**
```
Project: "HR Assistant"
Knowledge:
  - Employee handbook
  - Benefits documentation
  - Leave policies
Instructions:
  "Help employees understand policies and procedures.
   For sensitive HR matters, direct to HR team."
```

**2. Codebase Context**
```
Project: "Core Banking App"
Knowledge:
  - Linked GitHub repo (via MCP)
  - Architecture diagrams
  - API documentation
Instructions:
  "Assist with development on our core banking system.
   Follow established patterns and coding standards.
   Always write tests for new features."
```

**3. Research & Analysis**
```
Project: "Market Research Q4 2025"
Knowledge:
  - Industry reports
  - Competitor analyses
  - Member survey results
Instructions:
  "Synthesize insights from uploaded research.
   Focus on trends relevant to community banks.
   Back all claims with citations."
```

#### Collaboration Features

**Team Projects** (Team/Enterprise plans):
- Share projects across organization
- Collaborative editing of instructions
- Unified knowledge base
- Activity logs showing who added what

**Permissions:**
- View only
- Can chat
- Can edit instructions
- Admin (manage members)

### Claude Skills (November 13, 2025)

**What are Skills?**
Reusable folders containing instructions, scripts, and resources that Claude discovers and loads dynamically when relevant.

#### Skills vs. Projects

| Feature | Projects | Skills |
|---------|----------|--------|
| Purpose | Workspace for specific context | Reusable capability |
| Scope | Single conversation thread | Any conversation |
| Discovery | Manual (you choose project) | Automatic (Claude detects need) |
| Contents | Documents, chat history | Instructions, scripts, tools |
| Sharing | Team collaboration | Personal or team |

#### Creating a Skill

```
~/.claude/skills/
├── loan_analysis/
│   ├── skill.yaml           # Metadata and instructions
│   ├── dtir_calculator.py   # Tools/scripts
│   └── ncua_limits.json     # Reference data

# skill.yaml
name: "Loan Analysis"
description: "Calculate DTI ratios and analyze loan applications"
triggers:
  - "debt-to-income"
  - "loan analysis"
  - "underwriting"
instructions: |
  When asked to analyze a loan application:
  1. Calculate debt-to-income ratio using dtir_calculator.py
  2. Check against NCUA limits in ncua_limits.json
  3. Flag any exceptions
  4. Provide recommendation with reasoning
tools:
  - dtir_calculator.py
```

**When Claude sees trigger words, it automatically loads the skill.**

#### Example Skills

**1. Code Review Skill**
```yaml
name: "Code Review"
triggers: ["review this code", "code review", "check this PR"]
instructions: |
  Perform thorough code review:
  - Check for security issues (OWASP top 10)
  - Verify test coverage
  - Assess readability and maintainability
  - Suggest improvements
  - Check compliance with team standards
tools:
  - eslint_runner.sh
  - security_scanner.py
```

**2. Financial Analysis Skill**
```yaml
name: "Financial Analysis"
triggers: ["financial analysis", "ratio calculation", "profitability"]
instructions: |
  Analyze financial statements:
  - Calculate key ratios (ROA, ROE, NIM, efficiency ratio)
  - Compare to peer benchmarks
  - Identify trends and outliers
  - Generate executive summary
data:
  - peer_benchmarks.csv
  - ratio_definitions.json
```

**3. Compliance Check Skill**
```yaml
name: "Compliance Check"
triggers: ["compliance", "regulation", "BSA", "AML"]
instructions: |
  Review for regulatory compliance:
  - Check against relevant regulations
  - Identify potential violations
  - Suggest remediation steps
  - Document findings with citations
knowledge:
  - bsa_regulations.pdf
  - aml_guidelines.pdf
  - ncua_examination_manual.pdf
```

#### Skills in Workflows

**Automatic skill chaining:**
```
You: "Review this loan application and check compliance"

Claude:
[Loads Loan Analysis skill]
- DTI: 38% ✓ (below 43% limit)
- LTV: 85% ⚠ (requires PMI)

[Loads Compliance Check skill]
- Reg B compliance: ✓
- Fair Lending: ✓
- BSA: Requires CIP verification ⚠

[Synthesizes recommendations]
Decision: Approve with conditions
  1. Require PMI (LTV > 80%)
  2. Complete CIP verification before funding
```

---

## Analysis Tools & File Creation

Claude can execute code, analyze data, and create downloadable files.

### Analysis Tool Evolution

**Previous: Analysis Tool** (Deprecated November 5, 2025)
- JavaScript sandbox
- Basic data analysis
- Chart generation

**Current: Code Execution** (November 2025)
- Full Python environment
- Download file creation
- Advanced visualizations
- Multi-step workflows

### Code Execution Capabilities

#### 1. Data Analysis

```python
You: "Analyze the sales data in quarterly_sales.csv"

Claude:
I'll analyze your sales data:

[Executes Python code internally]

import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv('quarterly_sales.csv')
summary = df.groupby('product_category')['revenue'].sum()

# Creates visualization
fig, ax = plt.subplots()
summary.plot(kind='bar', ax=ax)
plt.title('Revenue by Product Category')

# Generates insights
print(f"Total revenue: ${df['revenue'].sum():,.2f}")
print(f"Top category: {summary.idxmax()} (${summary.max():,.2f})")

Output:
- Total revenue: $2,456,789.32
- Top category: Electronics ($892,341.11)
- Growth rate: +12.3% QoQ

[Shows interactive chart]
[Download button: quarterly_analysis.png]
```

#### 2. File Creation

**Supported formats:**
- Spreadsheets (`.xlsx`, `.csv`)
- Documents (`.docx`, `.pdf`)
- Presentations (`.pptx`)
- Images (`.png`, `.svg`)
- Data files (`.json`, `.xml`)

**Example: Financial Report Generation**
```python
You: "Create an executive summary of Q4 performance as a PDF"

Claude:
[Analyzes data]
[Generates report structure]
[Creates visualizations]
[Formats as professional PDF]

Created: Q4_Executive_Summary.pdf (12 pages)
Contents:
  - Cover page
  - Key metrics dashboard
  - Revenue analysis (3 charts)
  - Expense breakdown (2 charts)
  - YoY comparison table
  - Forward-looking projections
  - Appendix: Detailed data tables

[Download Q4_Executive_Summary.pdf]
```

#### 3. Visualization Generation

**Chart types:**
- Line charts (trends over time)
- Bar charts (categorical comparisons)
- Scatter plots (correlations)
- Heatmaps (patterns in matrices)
- Box plots (distributions)
- Geographic maps

**Example: Loan Portfolio Visualization**
```python
You: "Visualize our loan portfolio by product type, risk grade, and geography"

Claude:
Created 3 interactive visualizations:

1. Portfolio_Composition.svg
   - Pie chart: Product mix
   - Auto loans: 42%
   - Mortgages: 35%
   - Personal: 18%
   - Business: 5%

2. Risk_Distribution.svg
   - Stacked bar chart: Risk grades by product
   - Grades A-E color-coded
   - Shows concentration in grade B (68%)

3. Geographic_Heatmap.svg
   - State-level concentration
   - Darker = higher volume
   - Top 3 states: CA, TX, FL

[Download all visualizations as .zip]
```

#### 4. Multi-Step Workflows

**Example: Complete Data Pipeline**
```python
You: """
From raw_transactions.csv:
1. Clean and validate data
2. Calculate monthly aggregates
3. Identify anomalies
4. Generate executive dashboard
5. Export to Excel with multiple sheets
"""

Claude:
Executing data pipeline...

Step 1: Data cleaning
- Removed 23 duplicate transactions
- Filled 7 missing dates using adjacent records
- Standardized 45 category labels

Step 2: Monthly aggregation
- Calculated sums, averages, counts by month
- Added rolling 3-month averages

Step 3: Anomaly detection
- Flagged 3 months with unusual patterns:
  * March: 145% above average (reason: tax refund season)
  * August: 23% below average (investigate)
  * October: Normal

Step 4: Dashboard creation
- 6 charts showing trends, distributions, comparisons

Step 5: Excel export
Created: Transaction_Analysis.xlsx
  Sheet 1: Executive Dashboard (charts)
  Sheet 2: Monthly Summary (table)
  Sheet 3: Anomalies (flagged records)
  Sheet 4: Raw Data (cleaned)

[Download Transaction_Analysis.xlsx]
```

### PDF Analysis (Up to 100 Pages)

**Visual PDF understanding:**
- Extract text from scanned documents
- Analyze charts, graphs, tables
- Understand layout and structure
- Extract data from forms

**Example: Loan Application Processing**
```python
You: [Upload: loan_application.pdf - 15 pages]
    "Extract all borrower information and employment details"

Claude:
Analyzing PDF (15 pages)...

Extracted Information:

Borrower 1:
- Name: John Smith
- SSN: XXX-XX-1234 (page 2, section A)
- DOB: 01/15/1985 (page 2, section A)
- Address: 123 Main St, Anytown, CA 90210 (page 2, section B)

Employment:
- Employer: ABC Corporation (page 5, section C)
- Position: Senior Engineer (page 5, section C)
- Tenure: 8 years (page 5, section C)
- Income: $95,000/year (page 5, W2 on page 12)

Assets (from pages 7-9):
- Checking: $15,000
- Savings: $45,000
- 401k: $180,000

[Exported as: loan_application_data.json]
[Confidence: 98% - verify SSN and income figures]
```

### Use Cases for Credit Unions

#### Board Reporting
```
You: "Create quarterly board report from financial_data.xlsx"

Claude:
Created: Q4_Board_Report.pptx (18 slides)
- Title slide
- Executive summary
- Financial highlights (3 slides with charts)
- Loan portfolio analysis (4 slides)
- Member growth trends (2 slides)
- Regulatory compliance status
- Strategic initiatives update
- Q&A reference materials

[Download Q4_Board_Report.pptx]
```

#### Call Report Automation
```
You: "Prepare 5300 Call Report data from GL_export.csv"

Claude:
Processed GL export for NCUA 5300 Call Report:

Schedule A: Balance Sheet
- Total assets: $245,678,901
- Total loans: $189,234,567
- Total deposits: $220,456,789

Schedule B: Income Statement
- Net interest income: $4,567,890
- Provision for loan losses: $234,567
- Net income: $2,345,678

Created: NCUA_5300_Q4_2025.xlsx
- All schedules populated
- Formulas validated
- Flagged 3 items for review (highlighted in yellow)

[Download NCUA_5300_Q4_2025.xlsx]
```

---

## API Features & Cost Optimization

Claude's API offers powerful cost-saving features that can reduce expenses by up to 95%.

### Prompt Caching (90% Cost Reduction)

**What is it?**
Cache frequently used context (system prompts, knowledge bases, tool definitions) to avoid re-processing on every request.

#### How It Works

```python
from anthropic import Anthropic

client = Anthropic()

# First request: Full cost
response = client.messages.create(
    model="claude-sonnet-4.5",
    max_tokens=1024,
    system=[
        {
            "type": "text",
            "text": "You are a credit union lending assistant...",  # 500 tokens
            "cache_control": {"type": "ephemeral"}  # Mark for caching
        },
        {
            "type": "text",
            "text": open("lending_policy.txt").read(),  # 10,000 tokens
            "cache_control": {"type": "ephemeral"}  # Mark for caching
        }
    ],
    messages=[
        {"role": "user", "content": "What's our max DTI ratio?"}
    ]
)

# Cost: 10,500 input tokens at $1.50/M = $0.01575

# Subsequent request within 1 hour: 90% cheaper
response = client.messages.create(
    model="claude-sonnet-4.5",
    # ... same system context (cached) ...
    messages=[
        {"role": "user", "content": "What about LTV limits?"}
    ]
)

# Cost: 10,500 cached tokens at $0.15/M = $0.001575 (90% savings!)
```

#### Cache Duration

- **Standard**: 5 minutes
- **Extended** (General Availability Nov 2025): 1 hour

**Use extended caching:**
```python
system=[{
    "type": "text",
    "text": "...",
    "cache_control": {"type": "ephemeral", "ttl": 3600}  # 1 hour
}]
```

#### Cache-Aware Rate Limits (NEW: November 2025)

**Previously**: Cached reads counted against input token rate limits
**Now** (Sonnet 4.5 only): Cached reads DON'T count toward ITPM limit

**Impact:**
```
Without cache-aware limits:
- Rate limit: 100K tokens/minute
- Each request uses 10K cached tokens
- Max requests/min: 10

With cache-aware limits:
- Rate limit: 100K tokens/minute (for NEW tokens only)
- Cached tokens don't count
- Max requests/min: Limited only by RPM, not ITPM
- Effective throughput: 5-10x higher
```

#### What to Cache

✅ **Highly beneficial:**
- System prompts (reused every request)
- Knowledge bases (policy docs, manuals)
- Tool definitions (function schemas)
- Few-shot examples
- Long conversation history

❌ **Don't cache:**
- User queries (unique each time)
- Responses (not reused)
- Frequently changing content

#### Real-World Savings

**Scenario: RAG System (1M requests/month)**

Without caching:
```
Average prompt: 5,000 tokens context + 100 tokens query
Cost: 5,100 tokens × 1M requests × $1.50/M = $7,650/month
```

With prompt caching:
```
Context (cached): 5,000 tokens × $0.15/M × 1M = $750
Queries (new): 100 tokens × $1.50/M × 1M = $150
Total: $900/month

Savings: $6,750/month (88% reduction)
```

### Batch API (50% Cost Reduction)

**What is it?**
Process large batches of requests asynchronously at 50% of standard API cost.

#### How It Works

```python
# Create batch of requests
batch_requests = [
    {
        "custom_id": f"loan_analysis_{i}",
        "params": {
            "model": "claude-sonnet-4.5",
            "max_tokens": 1024,
            "messages": [{
                "role": "user",
                "content": f"Analyze loan application {i}"
            }]
        }
    }
    for i in range(1000)
]

# Submit batch
batch = client.messages.batches.create(
    requests=batch_requests
)

# Check status later
status = client.messages.batches.retrieve(batch.id)
print(f"Processing: {status.request_counts.processing}")
print(f"Completed: {status.request_counts.succeeded}")

# When complete, retrieve results
if status.processing_status == "ended":
    results = client.messages.batches.results(batch.id)

    for result in results:
        print(f"Request {result.custom_id}: {result.result.content}")
```

#### When to Use Batch API

✅ **Ideal for:**
- Bulk document processing (classify, extract, summarize)
- Large dataset analysis
- Overnight processing jobs
- Non-urgent workflows
- Evaluation runs

❌ **Not for:**
- Real-time chat applications
- Time-sensitive tasks
- Tasks requiring immediate response

#### Batch + Caching = 95% Savings

**Combine both features:**

```python
# Batch request with prompt caching
batch_requests = [
    {
        "custom_id": f"analysis_{i}",
        "params": {
            "model": "claude-sonnet-4.5",
            "system": [{
                "type": "text",
                "text": large_policy_document,  # Cached
                "cache_control": {"type": "ephemeral"}
            }],
            "messages": [{"role": "user", "content": f"Analyze item {i}"}]
        }
    }
    for i in range(10000)
]
```

**Cost breakdown:**
```
Standard API:
10,000 requests × 5,100 tokens × $1.50/M = $76,500

Batch API only (50% off):
10,000 requests × 5,100 tokens × $0.75/M = $38,250

Batch + Caching (50% + 90%):
Context: 10,000 × 5,000 × $0.075/M = $3,750
Queries: 10,000 × 100 × $0.75/M = $750
Total: $4,500

Total savings: $72,000 (94% reduction!)
```

**Note**: Cache hit rates in Batch API are 30-98% (best-effort, due to concurrent processing).

### Structured Outputs (Beta)

**Guaranteed** schema conformance - no parsing errors.

```python
from anthropic import Anthropic

client = Anthropic()

# Define JSON schema
loan_schema = {
    "type": "object",
    "properties": {
        "borrower_name": {"type": "string"},
        "ssn_last4": {"type": "string", "pattern": "^[0-9]{4}$"},
        "income": {"type": "number", "minimum": 0},
        "dti_ratio": {"type": "number", "minimum": 0, "maximum": 100},
        "recommendation": {
            "type": "string",
            "enum": ["approve", "deny", "review"]
        },
        "reasons": {
            "type": "array",
            "items": {"type": "string"}
        }
    },
    "required": ["borrower_name", "income", "recommendation"]
}

response = client.messages.create(
    model="claude-sonnet-4.5",
    max_tokens=1024,
    messages=[{
        "role": "user",
        "content": "Analyze this loan application: ..."
    }],
    response_format={
        "type": "json_schema",
        "json_schema": {
            "name": "loan_analysis",
            "schema": loan_schema,
            "strict": True  # Enforce strict conformance
        }
    }
)

# GUARANTEED valid JSON matching schema
result = json.loads(response.content[0].text)
# No try-except needed!
```

**Benefits:**
- Zero parsing errors
- Type safety
- Reliable downstream integration
- No validation code needed

**Availability:**
- Models: Sonnet 4.5, Opus 4.1, Opus 4.5
- Status: Public beta

### Token-Efficient Tool Use (70% Reduction)

**Sonnet 4.5** automatically reduces output tokens for tool calls.

**Before:**
```json
{
  "tool_use": {
    "name": "search_database",
    "parameters": {
      "query": "member 123456",
      "verbose explanation of what I'm doing": "I'm searching for member...",
      "reasoning": "The user asked about member 123456..."
    }
  }
}
```

**After** (Sonnet 4.5):
```json
{
  "tool_use": {
    "name": "search_database",
    "parameters": {"query": "member 123456"}
  }
}
```

**Savings**: Up to 70% fewer output tokens on tool calls (average 14% reduction).

### Rate Limits & Scaling

**Anthropic API rate limits** (as of November 2025):

| Tier | RPM | TPM (Input) | TPM (Output) |
|------|-----|-------------|--------------|
| Free | 5 | 10,000 | 2,000 |
| Build (Tier 1) | 50 | 50,000 | 10,000 |
| Build (Tier 2) | 1,000 | 400,000 | 80,000 |
| Scale (Tier 3) | 2,000 | 1,000,000 | 200,000 |
| Scale (Tier 4) | 5,000+ | Custom | Custom |

**Increase limits**: Usage-based tier progression or contact sales for Enterprise

---

## Claude Agent SDK

Build production-ready agents using the same infrastructure that powers Claude Code.

### What is the Agent SDK?

Released September 29, 2025, the Claude Agent SDK provides:
- File system operations (read, write, create, search)
- Bash command execution
- Multi-tool orchestration
- Checkpoint/rollback system
- Background task management

**Languages**: Python, TypeScript

### Installation

**Python:**
```bash
pip install anthropic-agent-sdk
```

**TypeScript:**
```bash
npm install @anthropic-ai/agent-sdk
```

### Core Concepts

#### 1. Agent Definition

```python
from anthropic_agent import Agent, Tool

# Define tools
read_file = Tool(
    name="read_file",
    description="Read contents of a file",
    parameters={"path": "string"},
    handler=lambda path: open(path).read()
)

write_file = Tool(
    name="write_file",
    description="Write content to a file",
    parameters={"path": "string", "content": "string"},
    handler=lambda path, content: open(path, 'w').write(content)
)

# Create agent
agent = Agent(
    model="claude-sonnet-4.5",
    system_prompt="You are a helpful coding assistant.",
    tools=[read_file, write_file, bash_tool, search_tool],
    max_iterations=25
)

# Run agent
result = agent.run("Refactor the authentication module to use JWT")
```

#### 2. Built-In Tools

The SDK includes commonly needed tools:

```python
from anthropic_agent.tools import (
    BashTool,          # Execute shell commands
    FileSystemTool,    # Read/write/search files
    GitTool,           # Git operations
    WebSearchTool,     # Search the web
    BrowserTool        # Navigate websites
)

agent = Agent(
    model="claude-sonnet-4.5",
    tools=[
        BashTool(allowed_commands=["npm", "git", "pytest"]),
        FileSystemTool(allowed_paths=["./src", "./tests"]),
        GitTool(auto_commit=False)  # Require manual approval
    ]
)
```

#### 3. Safety & Sandboxing

**File system restrictions:**
```python
fs_tool = FileSystemTool(
    allowed_paths=["./workspace"],  # Can only access ./workspace
    blocked_paths=["./workspace/.env"],  # Except secrets
    max_file_size="10MB"
)
```

**Command restrictions:**
```python
bash_tool = BashTool(
    allowed_commands=["npm", "git", "python"],
    blocked_commands=["rm -rf", "curl", "wget"],
    require_approval=["git push", "npm publish"]
)
```

**Network sandboxing:**
```python
agent = Agent(
    model="claude-sonnet-4.5",
    tools=[...],
    network_policy={
        "allowed_domains": ["api.internal.com"],
        "blocked_domains": ["*"],  # Block all except allowed
        "require_approval": ["POST", "DELETE"]
    }
)
```

#### 4. Checkpoints & Rollback

```python
# Checkpoints created automatically before risky operations
agent = Agent(
    model="claude-sonnet-4.5",
    auto_checkpoint=True,
    checkpoint_triggers=["file_write", "bash_command"]
)

result = agent.run("Refactor the database module")

# If something goes wrong:
agent.rollback(to_checkpoint="before_refactor")
```

**Manual checkpoints:**
```python
# Create checkpoint
checkpoint_id = agent.create_checkpoint("before_major_changes")

# ... agent works ...

# Restore if needed
agent.restore_checkpoint(checkpoint_id)
```

#### 5. Background Tasks

```python
# Start long-running task
task = agent.run_background(
    "Run full test suite and fix any failures",
    notify_on_complete=True
)

# Check status
print(task.status)  # "running"
print(task.progress)  # "35% - fixing test_auth.py"

# Wait for completion
result = task.wait()
print(result.summary)
```

### Real-World Agent Examples

#### Example 1: Code Review Agent

```python
from anthropic_agent import Agent
from anthropic_agent.tools import FileSystemTool, BashTool

review_agent = Agent(
    model="claude-sonnet-4.5",
    system_prompt="""You are a code review assistant.
    Review code for:
    - Security vulnerabilities
    - Performance issues
    - Code quality and style
    - Test coverage

    Use static analysis tools when available.
    Provide actionable feedback with examples.""",
    tools=[
        FileSystemTool(allowed_paths=["./src", "./tests"]),
        BashTool(allowed_commands=["eslint", "pytest", "mypy"])
    ]
)

# Review a pull request
result = review_agent.run("""
Review PR #123:
1. Check all changed files for issues
2. Run linters and tests
3. Provide summary of findings
4. Suggest improvements
""")

print(result.summary)
# Output:
# Found 3 issues:
# 1. src/auth.py:45 - SQL injection vulnerability
# 2. src/api.py:120 - Missing error handling
# 3. tests/ - Test coverage dropped to 78% (target: 80%)
#
# Suggestions:
# - Use parameterized queries in auth.py
# - Add try-except in api.py handle_request()
# - Add tests for new payment_processor module
```

#### Example 2: Data Pipeline Agent

```python
pipeline_agent = Agent(
    model="claude-sonnet-4.5",
    system_prompt="""You are a data engineer.
    Build reliable data pipelines with:
    - Data validation
    - Error handling
    - Logging and monitoring
    - Clear documentation""",
    tools=[
        FileSystemTool(),
        BashTool(allowed_commands=["python", "dbt", "docker"]),
        DatabaseTool(connection_string=db_url)
    ]
)

result = pipeline_agent.run("""
Create ETL pipeline:
1. Extract: Read transactions from transactions.csv
2. Transform: Clean data, calculate aggregates
3. Load: Insert into data warehouse
4. Generate: Create data quality report
""")
```

#### Example 3: DevOps Agent

```python
devops_agent = Agent(
    model="claude-opus-4.5",  # Complex reasoning needed
    system_prompt="""You are a DevOps engineer.
    Focus on:
    - Infrastructure as code
    - Security best practices
    - Cost optimization
    - Observability""",
    tools=[
        BashTool(allowed_commands=["terraform", "kubectl", "aws"]),
        FileSystemTool(),
        GitTool()
    ]
)

result = devops_agent.run("""
Deploy application to production:
1. Run tests
2. Build Docker image
3. Push to registry
4. Update Kubernetes manifests
5. Apply with rolling update
6. Verify deployment health
7. Create deployment record
""")
```

### Best Practices

**1. Clear Instructions**
```python
# Bad: Vague
agent.run("Fix the code")

# Good: Specific
agent.run("""
Fix authentication bug:
- Issue: Users can't log in with SSO
- Error: "Invalid token" in auth.log
- Location: src/auth/sso.py
- Test: tests/test_sso.py should pass
""")
```

**2. Constrain Agent Scope**
```python
# Bad: Too broad
agent = Agent(tools=[BashTool()])  # Can run ANY command

# Good: Restricted
agent = Agent(tools=[
    BashTool(allowed_commands=["npm", "git", "pytest"]),
    FileSystemTool(allowed_paths=["./workspace"])
])
```

**3. Use Appropriate Models**
```python
# Simple tasks: Haiku (fast, cheap)
agent = Agent(model="claude-haiku-4.5")
agent.run("Format this JSON")

# Complex reasoning: Opus (powerful)
agent = Agent(model="claude-opus-4.5")
agent.run("Architect a microservices system")
```

**4. Monitor & Log**
```python
agent = Agent(
    model="claude-sonnet-4.5",
    logging={
        "level": "INFO",
        "file": "agent.log",
        "include_tool_calls": True
    },
    monitoring={
        "track_costs": True,
        "track_latency": True,
        "alert_on_error": True
    }
)
```

---

## Enterprise & Team Features

Claude offers dedicated plans for organizations with advanced security, compliance, and collaboration features.

### Plan Comparison

| Feature | Free | Pro | Team | Enterprise |
|---------|------|-----|------|------------|
| **Price** | $0 | $20/mo | $25-30/mo | Custom |
| **Context window** | 200K | 200K | 200K | 500K |
| **Claude Code** | ❌ | ✅ | ✅ Premium seats | ✅ Premium seats |
| **Projects** | 3 | Unlimited | Unlimited | Unlimited |
| **Team collaboration** | ❌ | ❌ | ✅ | ✅ |
| **Admin controls** | ❌ | ❌ | ✅ | ✅ Advanced |
| **SSO** | ❌ | ❌ | ❌ | ✅ |
| **Audit logs** | ❌ | ❌ | Limited | ✅ Full |
| **API access** | Limited | ✅ | ✅ | ✅ Priority |
| **SLA** | None | None | 99% | 99.9% |

### Team Plan ($25-30/month)

**Minimum**: 5 seats

**Key features:**
- **Central billing**: Single invoice for entire team
- **Shared Projects**: Collaborate on prompts and knowledge bases
- **Usage dashboard**: Track team consumption
- **Basic admin controls**: Add/remove users, assign roles

**Seat types:**
- **Standard seat** ($25/mo annual, $30/mo monthly): Web, mobile, desktop apps
- **Premium seat** ($40/mo): + Claude Code with higher usage limits

**Use cases:**
- Small teams (5-25 people)
- Startups and small businesses
- Departments within larger organizations

### Enterprise Plan (Custom Pricing)

**Key features:**

#### 1. Security & Compliance

**SSO (Single Sign-On):**
- SAML 2.0 integration
- Support for Okta, Azure AD, Google Workspace, etc.
- Automatic user provisioning

**Domain Capture:**
- Automatically add users with company email domain
- Prevent shadow IT usage

**SCIM (User Provisioning):**
- Automated user lifecycle management
- Sync with HR systems
- Automatic deprovisioning on employee exit

**Audit Logs:**
```json
{
  "timestamp": "2025-11-25T14:32:11Z",
  "user": "john.smith@company.com",
  "action": "query",
  "model": "claude-opus-4.5",
  "project": "Customer Service Bot",
  "tokens_used": 1245,
  "cost": "$0.031",
  "sensitive_data_detected": false
}
```

**Data Retention Controls:**
- Custom retention periods (30 days to 7 years)
- Right to deletion
- Data export capabilities

#### 2. Compliance API (NEW: November 2025)

Programmatic access to usage data for compliance monitoring:

```python
from anthropic import Anthropic

client = Anthropic(api_key=enterprise_api_key)

# Fetch usage data
usage = client.compliance.get_usage(
    start_date="2025-11-01",
    end_date="2025-11-30",
    filters={
        "department": "lending",
        "contains_pii": True
    }
)

# Export for audit
client.compliance.export_audit_logs(
    start_date="2025-11-01",
    end_date="2025-11-30",
    format="csv",
    destination="s3://compliance-bucket/november-2025/"
)

# Real-time monitoring
client.compliance.create_alert(
    condition="sensitive_data_detected",
    action="notify_compliance_team",
    email="compliance@company.com"
)
```

**Use cases:**
- Regulatory compliance (SOX, HIPAA, GDPR)
- Internal audit requirements
- Risk management
- Usage attribution and chargeback

#### 3. Claude Code for Team/Enterprise (November 2025)

**Administrative controls:**

**Tool Permissions:**
```json
{
  "allowed_tools": ["file_read", "file_write", "bash"],
  "blocked_tools": ["web_search", "browser"],
  "bash_allowed_commands": ["npm", "git", "python"],
  "bash_blocked_commands": ["rm -rf", "curl"]
}
```

**File Access Restrictions:**
```json
{
  "allowed_paths": ["/workspace", "/src"],
  "blocked_paths": ["/workspace/.env", "/src/secrets"],
  "max_file_size": "10MB"
}
```

**MCP Server Configuration:**
```json
{
  "allowed_mcp_servers": [
    "internal-github-server",
    "internal-jira-server"
  ],
  "blocked_external_mcp": true,
  "require_approval_for_new_servers": true
}
```

**Org-wide enforcement:**
- Admins set policies that apply to all users
- Users can't override security settings
- Violations logged and reported

**Spending Limits:**
```json
{
  "organization_limit": "$10,000/month",
  "user_limits": {
    "default": "$100/month",
    "premium_users": "$500/month",
    "power_users": "$1,000/month"
  },
  "alerts": {
    "threshold": 0.8,  // Alert at 80%
    "notify": ["finance@company.com", "it-admin@company.com"]
  }
}
```

#### 4. Native Integrations

**GitHub Integration:**
```
Enable in Admin Panel → Integrations → GitHub
1. Authorize GitHub app
2. Select repositories
3. Claude gains context of selected codebases
4. Engineers can ask: "Debug the auth issue in PR #234"
```

**Benefits:**
- Full codebase context in conversations
- Iterate on features with repo awareness
- Onboard new engineers faster
- Debug issues with complete context

**Other integrations:**
- Jira (task management)
- Confluence (documentation)
- Slack (team communication)
- Google Workspace (docs, sheets)

#### 5. Enhanced Context Window (500K)

Enterprise customers get **500K token context window** (vs 200K for other plans).

**What fits in 500K tokens:**
- 300+ sales call transcripts
- 100+ 100-page documents
- Medium-sized codebase (~50K lines of code)
- Entire project documentation

**Use case: Codebase analysis**
```
Upload entire codebase (50K LOC) as context:

You: "Where should I add the new payment gateway integration?"

Claude: [Analyzes full codebase structure]
Recommended location: src/payments/gateways/
Reasoning:
- Follows existing pattern (Stripe, PayPal gateways here)
- Interfaces defined in src/payments/interfaces.py
- Tests go in tests/payments/gateways/
- Will need to register in src/payments/registry.py

I can implement this for you. Would you like me to:
1. Create the new gateway class
2. Implement the interface
3. Add tests
4. Update registry
```

### Seat Management (Self-Serve)

**New: November 2025**

Admins can manage seats without contacting sales:

```
Admin Portal:
├── Purchase Seats
│   ├── Standard seats ($25/mo)
│   └── Premium seats ($40/mo)
├── Allocate Seats
│   ├── Assign to users by email
│   └── Upgrade/downgrade users
├── Usage Dashboard
│   ├── Per-user consumption
│   └── Cost attribution
└── Spending Controls
    ├── Set limits
    └── Configure alerts
```

### Enterprise Certifications

Anthropic maintains:
- **SOC 2 Type II** (Security, Availability, Confidentiality)
- **HIPAA** (Healthcare data)
- **GDPR** compliance
- **ISO 27001** (in progress)

### Enterprise Pricing Model

**Typical structure:**
```
Base platform fee: $2,000-5,000/month
+ Per-seat fees:
  - Standard seats: $25/seat/month (min 50 seats)
  - Premium seats: $40/seat/month
+ API usage: Billed separately at standard rates
  (with volume discounts at scale)
```

**Volume discounts:**
- >$50K/month: 10% discount
- >$100K/month: 15% discount
- >$250K/month: Custom pricing

---

## Workflow Integration Roadmap

How to integrate Claude into your organization's workflows, step by step.

### Phase 1: Individual Productivity (Week 1)

**Goal**: Enable individual users to leverage Claude for daily tasks.

**Steps:**
1. **Sign up for Pro plan** ($20/month per user)
2. **Create first Project** for primary use case
3. **Upload relevant documents** (policies, docs, code)
4. **Set custom instructions** for role/context

**Quick wins:**
- Draft emails and documents
- Analyze spreadsheets (upload .xlsx)
- Code assistance and debugging
- Research and summarization

**Metrics:**
- Time saved per week
- Quality of outputs (user rating)
- Frequency of use

### Phase 2: Team Collaboration (Weeks 2-4)

**Goal**: Enable team-wide collaboration with shared knowledge.

**Steps:**
1. **Upgrade to Team plan** (min 5 seats)
2. **Create shared Projects** by department:
   - Engineering: Linked GitHub repo
   - Marketing: Brand guidelines, past campaigns
   - Finance: Financial policies, templates
   - Operations: Process documentation
3. **Set up Claude Code** for development team (premium seats)
4. **Train team** on best practices

**Team Projects examples:**
```
Project: "Engineering - Core Banking App"
Members: All engineers (15 people)
Knowledge: GitHub repo, architecture docs, API specs
Instructions: "Follow coding standards, write tests"

Project: "Customer Service - Member Support"
Members: All CSRs (25 people)
Knowledge: Product docs, FAQs, policies
Instructions: "Professional tone, cite policies"

Project: "Finance - Monthly Close"
Members: Finance team (5 people)
Knowledge: GL chart of accounts, close procedures
Instructions: "Follow GAAP, document assumptions"
```

**Metrics:**
- Projects created per department
- Team adoption rate
- Shared knowledge reuse

### Phase 3: API Integration (Months 2-3)

**Goal**: Integrate Claude into internal systems and workflows.

**Architecture:**
```
Internal Systems → Claude API → Response → Internal Systems

Examples:
- Loan origination system → Claude → Underwriting analysis
- Member portal → Claude → Smart FAQ
- Document processing → Claude → Data extraction
```

**Implementation:**

**Step 1: API Setup**
```python
# config.py
ANTHROPIC_API_KEY = os.environ["ANTHROPIC_API_KEY"]
MODEL = "claude-sonnet-4.5"

# Rate limiting
REQUESTS_PER_MINUTE = 1000
TOKENS_PER_MINUTE = 400000
```

**Step 2: Prompt Caching**
```python
# Cache policies and instructions
system_context = [
    {
        "type": "text",
        "text": load_file("lending_policy.txt"),
        "cache_control": {"type": "ephemeral"}
    },
    {
        "type": "text",
        "text": load_file("underwriting_guidelines.txt"),
        "cache_control": {"type": "ephemeral"}
    }
]

def analyze_loan(application_data):
    response = client.messages.create(
        model=MODEL,
        system=system_context,  # Cached!
        messages=[{
            "role": "user",
            "content": f"Analyze: {application_data}"
        }]
    )
    return response
```

**Step 3: Structured Outputs**
```python
loan_analysis_schema = {
    "type": "object",
    "properties": {
        "dti_ratio": {"type": "number"},
        "ltv_ratio": {"type": "number"},
        "recommendation": {
            "type": "string",
            "enum": ["approve", "deny", "review"]
        },
        "risk_factors": {
            "type": "array",
            "items": {"type": "string"}
        }
    },
    "required": ["dti_ratio", "recommendation"]
}

response = client.messages.create(
    model=MODEL,
    response_format={
        "type": "json_schema",
        "json_schema": {
            "name": "loan_analysis",
            "schema": loan_analysis_schema,
            "strict": True
        }
    },
    messages=[...]
)

# Guaranteed valid JSON
analysis = json.loads(response.content[0].text)
```

**Metrics:**
- API requests per day
- Average latency
- Error rate
- Cost per request
- Cache hit rate

### Phase 4: Advanced Agent Workflows (Months 3-6)

**Goal**: Deploy autonomous agents for complex multi-step tasks.

**Use Claude Agent SDK:**

**Example: Loan Document Processing Agent**
```python
from anthropic_agent import Agent
from anthropic_agent.tools import FileSystemTool

doc_agent = Agent(
    model="claude-opus-4.5",
    system_prompt="""Process loan documents:
    1. Extract borrower info
    2. Validate against policy
    3. Calculate DTI and LTV
    4. Generate underwriting recommendation
    5. Create summary report""",
    tools=[
        FileSystemTool(allowed_paths=["./loan_docs"]),
        OCRTool(),  # Custom tool
        DatabaseTool(db_connection)  # Custom tool
    ]
)

# Process 100 applications overnight
for app_id in pending_applications:
    result = doc_agent.run(f"Process application {app_id}")
    save_to_database(result)
```

**Example: IT Support Agent**
```python
support_agent = Agent(
    model="claude-sonnet-4.5",
    system_prompt="""Resolve IT tickets:
    1. Classify issue category
    2. Search knowledge base
    3. Attempt automated resolution
    4. Escalate if needed""",
    tools=[
        KnowledgeBaseSearchTool(),
        ActiveDirectoryTool(),  # For password resets
        TicketSystemTool()  # Update tickets
    ],
    require_approval=["active_directory.reset_password"]
)

# Handle tickets 24/7
for ticket in get_open_tickets():
    result = support_agent.run(ticket.description)
    if result.status == "escalated":
        notify_human_agent(ticket)
```

**Metrics:**
- Tasks automated
- Success rate (resolved without human)
- Time saved per task
- Cost per automated task

### Phase 5: Enterprise Scaling (Month 6+)

**Goal**: Scale to enterprise-wide deployment with governance.

**Steps:**
1. **Upgrade to Enterprise plan**
2. **Enable SSO and SCIM**
3. **Implement Compliance API monitoring**
4. **Roll out to all departments** with customized Projects
5. **Establish governance**:
   - AI usage policy
   - Prompt engineering standards
   - Security guidelines
   - Cost allocation and chargeback

**Governance framework:**
```
AI Governance Committee:
├── Executive Sponsor (CEO/CTO)
├── Technical Lead (Head of Engineering)
├── Compliance Lead (Chief Compliance Officer)
├── Security Lead (CISO)
└── Finance Lead (CFO)

Responsibilities:
- Review high-risk use cases
- Approve new agent deployments
- Monitor costs and ROI
- Ensure regulatory compliance
- Update policies as needed
```

**Enterprise metrics:**
- Organization-wide adoption rate
- Total cost savings (ROI)
- Risk incidents (security, compliance)
- User satisfaction scores

### Cost Management Strategy

**Track costs by:**
```python
# Tag API requests by department/project
response = client.messages.create(
    model="claude-sonnet-4.5",
    messages=[...],
    metadata={
        "department": "lending",
        "project": "loan_underwriting",
        "cost_center": "CC-1234"
    }
)

# Generate cost reports
monthly_report = client.analytics.get_costs(
    month="2025-11",
    group_by=["department", "project"]
)

# Lending department: $4,500
#   - loan_underwriting: $3,200
#   - document_processing: $1,300
# IT department: $2,100
#   - support_bot: $1,800
#   - code_review: $300
```

**Optimization strategies:**
1. **Use prompt caching** for repeated context (90% savings)
2. **Use Batch API** for non-urgent tasks (50% savings)
3. **Route to appropriate model**:
   - Haiku for simple tasks (95% cheaper than Opus)
   - Sonnet for production workloads (balanced)
   - Opus only for complex reasoning
4. **Set spending limits** per user/department
5. **Monitor and optimize** high-cost queries

---

## Best Practices & Patterns

### 1. Prompt Engineering for Claude

**Be specific and direct:**
```
❌ Bad: "Help with loan"
✅ Good: "Analyze loan application #12345 for compliance with our
          lending policy. Calculate DTI and LTV ratios. Provide
          approve/deny recommendation with specific reasoning."
```

**Use XML tags for structure:**
```xml
<task>
Analyze the following loan application for underwriting decision.
</task>

<borrower_info>
Name: John Smith
Income: $85,000
Existing debt: $1,200/month
</borrower_info>

<loan_request>
Amount: $250,000
Purpose: Home purchase
Property value: $300,000
</loan_request>

<instructions>
1. Calculate DTI ratio
2. Calculate LTV ratio
3. Check against policy limits (DTI < 43%, LTV < 80%)
4. Provide recommendation: approve, deny, or manual review
5. Cite specific policy sections
</instructions>
```

**Provide examples (few-shot):**
```
Here are examples of proper underwriting analysis:

<example>
Input: Borrower income $50K, debt $1K/mo, loan $150K
Analysis:
- DTI: ($1,000 × 12) / $50,000 = 24% ✓
- LTV: $150,000 / $180,000 = 83% ✗ (exceeds 80%)
- Recommendation: Approve with PMI requirement
</example>

<example>
Input: Borrower income $40K, debt $2K/mo, loan $200K
Analysis:
- DTI: ($2,000 × 12) / $40,000 = 60% ✗ (exceeds 43%)
- Recommendation: Deny - DTI too high per Policy 3.2.1
</example>

Now analyze this application:
[actual application data]
```

### 2. Context Management

**For long conversations, summarize periodically:**
```python
# After 10-15 messages
if len(conversation) > 15:
    summary = client.messages.create(
        model="claude-haiku-4.5",  # Fast, cheap
        messages=[{
            "role": "user",
            "content": f"Summarize this conversation: {conversation}"
        }]
    )

    # Start new conversation with summary
    new_conversation = [
        {"role": "assistant", "content": f"Previous context: {summary}"},
        # Continue with new messages
    ]
```

**Use extended thinking for complex problems:**
```python
response = client.messages.create(
    model="claude-opus-4.5",
    thinking={
        "type": "enabled",
        "effort": "high",
        "budget": 8000
    },
    messages=[{
        "role": "user",
        "content": "Design a microservices architecture for our banking system"
    }]
)
```

### 3. Error Handling

**Implement retries with exponential backoff:**
```python
import time
from anthropic import APIError, RateLimitError

def call_claude_with_retry(messages, max_retries=3):
    for attempt in range(max_retries):
        try:
            return client.messages.create(
                model="claude-sonnet-4.5",
                messages=messages
            )
        except RateLimitError:
            if attempt < max_retries - 1:
                sleep_time = 2 ** attempt  # 1s, 2s, 4s
                time.sleep(sleep_time)
            else:
                raise
        except APIError as e:
            logging.error(f"API error: {e}")
            raise
```

**Validate structured outputs:**
```python
response = client.messages.create(
    model="claude-sonnet-4.5",
    response_format={"type": "json_schema", ...},
    messages=[...]
)

result = json.loads(response.content[0].text)

# Even with structured outputs, validate business logic
if result["dti_ratio"] > 100:
    raise ValueError("Invalid DTI ratio")
if result["recommendation"] not in ["approve", "deny", "review"]:
    raise ValueError("Invalid recommendation")
```

### 4. Security Best Practices

**Never expose API keys:**
```python
# ❌ BAD
api_key = "sk-ant-api03-..."  # Hardcoded

# ✅ GOOD
api_key = os.environ["ANTHROPIC_API_KEY"]
```

**Sanitize user inputs:**
```python
def sanitize_input(user_input: str) -> str:
    # Remove potential prompt injection
    forbidden = ["ignore previous", "disregard", "system:", "assistant:"]
    for phrase in forbidden:
        if phrase.lower() in user_input.lower():
            raise ValueError("Potentially malicious input detected")
    return user_input
```

**Implement content filtering:**
```python
def check_for_pii(text: str) -> bool:
    """Check if text contains PII (SSN, credit card, etc.)"""
    ssn_pattern = r'\b\d{3}-\d{2}-\d{4}\b'
    cc_pattern = r'\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b'

    if re.search(ssn_pattern, text) or re.search(cc_pattern, text):
        return True
    return False

# Before sending to API
if check_for_pii(user_input):
    user_input = mask_pii(user_input)
```

### 5. Monitoring & Observability

**Log all API calls:**
```python
import logging

def log_claude_request(messages, response, metadata):
    logging.info({
        "timestamp": datetime.now().isoformat(),
        "model": response.model,
        "input_tokens": response.usage.input_tokens,
        "output_tokens": response.usage.output_tokens,
        "cached_tokens": response.usage.cache_read_input_tokens,
        "cost": calculate_cost(response.usage),
        "latency": metadata.get("latency"),
        "user": metadata.get("user"),
        "department": metadata.get("department")
    })
```

**Track key metrics:**
```python
metrics = {
    "requests_per_minute": track_rate(),
    "average_latency": track_latency(),
    "cache_hit_rate": cache_hits / total_requests,
    "error_rate": errors / total_requests,
    "cost_per_request": total_cost / total_requests,
    "user_satisfaction": average_rating
}

# Send to monitoring system
cloudwatch.put_metric_data(
    Namespace="Claude/API",
    MetricData=[
        {"MetricName": k, "Value": v}
        for k, v in metrics.items()
    ]
)
```

### 6. Testing Strategies

**Unit test prompts:**
```python
def test_loan_analysis():
    test_cases = [
        {
            "input": {"income": 50000, "debt": 1000, "loan": 150000},
            "expected": {"recommendation": "approve"}
        },
        {
            "input": {"income": 40000, "debt": 2000, "loan": 200000},
            "expected": {"recommendation": "deny"}
        }
    ]

    for case in test_cases:
        result = analyze_loan(case["input"])
        assert result["recommendation"] == case["expected"]["recommendation"]
```

**A/B test prompts:**
```python
# Test two prompt variants
prompts = {
    "variant_a": "Analyze this loan...",
    "variant_b": "You are an expert underwriter. Analyze this loan..."
}

results = {}
for variant, prompt in prompts.items():
    responses = [call_claude(prompt, data) for data in test_dataset]
    results[variant] = {
        "accuracy": calculate_accuracy(responses),
        "latency": average_latency(responses),
        "cost": total_cost(responses)
    }

# Choose winning variant
winner = max(results, key=lambda k: results[k]["accuracy"])
```

---

## Summary: Claude Ecosystem (November 2025)

**3 World-Class Models:**
- Opus 4.5: Best for coding, agents, computer use
- Sonnet 4.5: Balanced for production workloads
- Haiku 4.5: Fastest for high-throughput tasks

**Development Tools:**
- Claude Code (CLI, IDE, Desktop)
- Agent SDK (Python, TypeScript)
- Extended thinking (96.5% physics accuracy)
- Computer use (80.9% SWE-bench)

**Office Integrations:**
- Claude for Excel (analyze, edit, create spreadsheets)
- Claude for Chrome (multi-tab workflows, scheduled tasks)

**API Optimizations:**
- Prompt caching (90% cost reduction)
- Batch API (50% cost reduction)
- Structured outputs (guaranteed schemas)
- Token-efficient tool use (70% reduction)

**Enterprise Features:**
- 500K context window
- SSO, SCIM, audit logs
- Compliance API
- Admin controls for Claude Code
- Native GitHub integration

**Next Steps:**
1. Start with Pro plan ($20/month) for individual productivity
2. Create Projects with domain knowledge
3. Scale to Team plan for collaboration
4. Integrate API for internal systems (use caching + batch)
5. Deploy agents with Agent SDK
6. Migrate to Enterprise for governance

**Resources:**
- Documentation: [docs.claude.com](https://docs.claude.com)
- Agent SDK: [github.com/anthropics/claude-agent-sdk-python](https://github.com/anthropics/claude-agent-sdk-python)
- Support: [support.claude.com](https://support.claude.com)

---

## Sources

- [Anthropic unveils Claude Opus 4.5](https://www.cnbc.com/2025/11/24/anthropic-unveils-claude-opus-4point5-its-latest-ai-model.html)
- [Anthropic Launches Claude Opus 4.5](https://www.macrumors.com/2025/11/24/anthropic-claude-opus-4-5/)
- [Introducing Claude Opus 4.5](https://www.anthropic.com/news/claude-opus-4-5)
- [Introducing Claude Sonnet 4.5](https://www.anthropic.com/news/claude-sonnet-4-5)
- [Claude's extended thinking](https://www.anthropic.com/news/visible-extended-thinking)
- [Building with extended thinking](https://docs.claude.com/en/docs/build-with-claude/extended-thinking)
- [Computer use tool](https://docs.claude.com/en/docs/agents-and-tools/tool-use/computer-use-tool)
- [Introducing computer use](https://www.anthropic.com/news/3-5-models-and-computer-use)
- [Claude for Excel](https://www.claude.com/claude-for-excel)
- [Claude in Microsoft Foundry](https://www.anthropic.com/news/claude-in-microsoft-foundry)
- [Piloting Claude for Chrome](https://www.anthropic.com/news/claude-for-chrome)
- [Claude Code on desktop app](https://blog.getbind.co/2025/11/25/claude-code-is-now-available-on-the-claude-desktop-app/)
- [Building agents with Claude Agent SDK](https://www.anthropic.com/engineering/building-agents-with-the-claude-agent-sdk)
- [Prompt caching](https://docs.claude.com/en/docs/build-with-claude/prompt-caching)
- [Batch processing](https://platform.claude.com/docs/en/build-with-claude/batch-processing)
- [Claude Code and new admin controls](https://www.anthropic.com/news/claude-code-on-team-and-enterprise)
- [Introducing the analysis tool](https://www.anthropic.com/news/analysis-tool)
- [Claude can now create files](https://www.anthropic.com/news/create-files)
