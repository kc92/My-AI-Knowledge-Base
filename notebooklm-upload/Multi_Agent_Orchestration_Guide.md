---
id: multi_agent_orchestration_guide
title: Multi-Agent Orchestration Guide (November 2025)
category: agentic_pattern
pattern_type: integration
portability: framework_specific
applicability:
  project_types:
  - agent
  - rag
  - chatbot
  - automation
  - analysis
  tech_stack:
  - langchain
  - langgraph
  - pydantic
  - crewai
  - autogen
  - openai
  - anthropic
  - python
  - rag
  maturity_level: beginner
  use_cases:
  - '**'
  - from langgraph
  - research
  - data analysis
reusability:
  universal: false
  conditional:
  - depends on project type
  customization_points: []
implementation_complexity: low
best_for:
- '**'
- from langgraph
- research
dependencies: []
related_patterns:
- Long_Running_Agent_Harness_Guide.md
- Long_Running_Agent_Harness_Guide.md
- Consolidated AI Workflow Model
- Long Running Agent Harness Guide
- MCP Tool Integration Guide
anti_patterns: []
code_template_id: multi_agent_orchestration_guide-template
tags:
- llm
- rag
- agentic_pattern
- tools
- context
- memory
- workflow
- agent
- prompt
last_updated: '2025-12-04T20:49:03.727812'
---

# Multi-Agent Orchestration Guide (November 2025)

A comprehensive guide to multi-agent AI system design, patterns, and frameworks for production deployments.

---

## When to Use Multi-Agent Systems

### The 80/20 Rule

**80% of use cases should remain single-agent.** Only add agents when there's a clear need.

### Use Single Agent When:
- Problem scope is narrow and well-defined
- Centralized reasoning preferred
- All context fits in single repository
- Resources are limited
- Environment is static/predictable

**Examples:** Document summarization, data entry automation, simple Q&A, drafting replies

### Use Multi-Agent When:
- Tasks need specialized delegation
- Single perspective insufficient
- Need parallelization or redundancy
- No single fixed path to outcome
- Fault tolerance required
- Multiple distinct roles needed

**Examples:** Autonomous systems in dynamic environments, financial systems, healthcare AI, complex research workflows

---

## Architecture Patterns

### 1. Hierarchical Pattern
Agents organized in layers where higher-level agents oversee and delegate to lower-level agents.

```
[Manager Agent]
    ├── [Research Agent]
    ├── [Analysis Agent]
    └── [Writing Agent]
```

**Best for:** Breaking large problems into manageable parts with clear chains of command.

### 2. Orchestrator-Worker Pattern
Central orchestrator assigns tasks to specialized workers.

```python
# LangGraph Supervisor Example
from langgraph.prebuilt import create_supervisor

supervisor = create_supervisor(
    agents=[researcher, writer, reviewer],
    model=model,
    prompt="Route tasks to appropriate specialist agents"
)
```

**Benefits:**
- Modular design promotes maintainability
- Easy to add new agents
- Flexible dynamic routing based on task state

### 3. Collaborative/Group Chat Pattern
Multiple agents participate in a shared conversation thread, coordinated by a chat manager.

**Best for:** Problem-solving requiring diverse perspectives.

**Warning:** Limit to 3 or fewer agents to reduce cognitive redundancy.

### 4. Sequential/Pipeline Pattern
Agents organized in a pipeline where each processes and passes output to the next.

```
[Input] → [Agent A] → [Agent B] → [Agent C] → [Output]
```

**Best for:** Workflows where steps build upon each other.

### 5. Handoff Pattern
Agents transfer control based on context or expertise.

```python
# Structured handoff with validation
handoff_payload = {
    "schemaVersion": "1.0",
    "trace_id": uuid4(),
    "context": summarized_context,
    "task_state": current_state
}
validate_schema(handoff_payload)
```

### 6. Two-Phase Long-Running Pattern
A specialized orchestration pattern for complex, long-running workflows that require session persistence and resumability across interruptions.

```
[Initializer Agent] → [State Files] ← [Coding Agent]
        ↓                  ↑              ↓
    [Creates]          [Reads]       [Updates]
```

**Architecture Overview:**

The Two-Phase pattern separates initialization from execution, using file-based state as the coordination mechanism. Phase 1 (Initializer) analyzes requirements and creates state files with task decomposition. Phase 2 (Coding Agent) executes iteratively, updating state files to track progress.

**When to Use:**
- Tasks requiring >10 minutes of execution time
- Multi-session workflows (e.g., overnight processing)
- Complex projects with multiple interdependent subtasks
- Scenarios requiring audit trails and version control
- Work that must survive process restarts or failures

**When NOT to Use:**
- Simple request/response interactions (<2 minutes)
- Stateless workflows where resumption isn't needed
- Real-time conversational agents
- Tasks fitting in single LLM context window

**Key Components:**

1. **Initializer Agent:** Analyzes requirements, decomposes into tasks, creates state files (session.json, tasks.json, context.md)
2. **Coding Agent:** Executes tasks iteratively, updates state files, handles implementation
3. **State Files:** Git-versioned JSON/Markdown files providing session persistence and observability

**Implementation Example:**

```python
from pydantic import BaseModel
from typing import List, Optional
import json
from pathlib import Path

class TaskState(BaseModel):
    id: str
    description: str
    status: str  # pending, in_progress, completed, failed
    dependencies: List[str] = []
    result: Optional[str] = None

class SessionState(BaseModel):
    session_id: str
    phase: str  # initialization, execution, completed
    current_task: Optional[str] = None
    tasks: List[TaskState] = []
    context_summary: str = ""

class LongRunningOrchestrator:
    def __init__(self, state_dir: Path):
        self.state_dir = state_dir
        self.state_file = state_dir / "session.json"

    def initialize_session(self, requirements: str):
        """Phase 1: Initializer decomposes requirements"""
        # Initializer agent creates task breakdown
        tasks = self._decompose_requirements(requirements)

        session = SessionState(
            session_id=str(uuid4()),
            phase="initialization",
            tasks=tasks,
            context_summary=requirements
        )

        self._save_state(session)
        return session

    def execute_session(self):
        """Phase 2: Coding agent executes iteratively"""
        session = self._load_state()
        session.phase = "execution"

        while not self._all_tasks_complete(session):
            # Get next ready task (dependencies met)
            task = self._get_next_task(session)
            if not task:
                break

            # Update state before execution
            task.status = "in_progress"
            session.current_task = task.id
            self._save_state(session)

            # Execute task (coding agent)
            try:
                result = self._execute_task(task)
                task.status = "completed"
                task.result = result
            except Exception as e:
                task.status = "failed"
                task.result = str(e)

            self._save_state(session)

        session.phase = "completed"
        self._save_state(session)

    def resume_session(self):
        """Resume from interruption"""
        session = self._load_state()
        if session.phase == "execution":
            self.execute_session()

    def _save_state(self, session: SessionState):
        with open(self.state_file, 'w') as f:
            json.dump(session.model_dump(), f, indent=2)

    def _load_state(self) -> SessionState:
        with open(self.state_file, 'r') as f:
            return SessionState(**json.load(f))
```

**Integration with Git:**

State files are committed at checkpoints, providing version history and enabling rollback:

```bash
# After each task completion
git add session.json tasks.json
git commit -m "Task X completed: [summary]"
```

**Comparison with Other Patterns:**

- **vs. Orchestrator-Worker:** Two-Phase adds persistence layer; use when resumability needed
- **vs. Sequential/Pipeline:** Two-Phase enables non-linear task graphs with dependencies
- **vs. Handoff:** Two-Phase uses files instead of memory; survives process restarts

**See Also:** [Long_Running_Agent_Harness_Guide.md](Long_Running_Agent_Harness_Guide.md) for detailed implementation patterns and examples.

---

## Framework Comparison (November 2025)

| Framework | Market Share | Best For | Key Strength |
|-----------|-------------|----------|--------------|
| **LangGraph** | 63% | Production workflows | Graph-based DAGs, state management, debugging |
| **CrewAI** | - | Rapid prototyping | Simple setup, role-based teams |
| **AutoGen** | - | Research/dynamic | Async conversations, R&D scenarios |
| **OpenAI Agents SDK** | - | OpenAI ecosystem | Minimal abstractions, simple patterns |
| **Google ADK** | - | Enterprise | Model-agnostic, Vertex AI integration |

### Framework Selection Guide

- **Rapid prototyping:** CrewAI
- **Production workflows:** LangGraph
- **Research/dynamic dialogues:** AutoGen
- **Enterprise/Google ecosystem:** ADK
- **OpenAI ecosystem:** OpenAI Agents SDK

---

## Inter-Agent Communication Protocols

| Protocol | Provider | Description |
|----------|----------|-------------|
| **MCP** | Anthropic | Standard for tool/context integration |
| **A2A** | Google | Agent-to-agent interoperability |
| **ACP** | IBM BeeAI | Built-in session state management |
| **ANP** | Decentralized | Agent discovery protocol |

### Communication Approaches

**Stateless:** Fast, scalable, suited for simple tasks (OpenAI Swarm approach)

**Stateful:** Enables planning, negotiation, context-aware behavior (ACP/ADK approach)

---

## State Management Strategies

### 1. Shared Memory with ACLs
Central project memory plus per-agent private memory to reduce cross-talk.

### 2. Aggressive Summarization
Rehydrate on demand via RAG to manage context explosion.

### 3. Session State Brokering
Central service tracking workflows with context, logs, and shared memory.

### 4. Memory as Data Architecture
Treat memory management as a data architecture problem at scale.

### 5. File-Based Session State
Persist state to disk for long-running workflows requiring resumability and audit trails.

**When to Use:**
- Multi-session workflows spanning hours or days
- Scenarios requiring process restart tolerance
- Audit requirements for regulatory compliance
- Complex task graphs with interdependencies

**How It Complements In-Memory State:**

In-memory state (e.g., LangGraph's `State` objects) is fast and suitable for short-lived workflows, but volatile. File-based state persists across process restarts, enabling resumption after failures or intentional pauses. The two approaches work together: use in-memory for active execution, periodically checkpoint to disk.

**Git Integration for Version Control:**

Treating state files as code provides:
- **Versioned history:** Track workflow evolution over time
- **Rollback capability:** Revert to previous checkpoints on errors
- **Audit trail:** Full record of decision points and state transitions
- **Branch experimentation:** Test alternative execution paths

```bash
# Initialize state repository
git init workflow-state
cd workflow-state

# Commit state after each major milestone
git add session.json tasks.json context.md
git commit -m "Checkpoint: Data preprocessing completed"

# Branch for experimental execution
git checkout -b experiment-optimization
# ... execute alternative approach ...
git checkout main  # Return to main path if needed
```

**Implementation Example:**

```python
from pydantic import BaseModel
from typing import Dict, Any, Optional
from pathlib import Path
import json
import subprocess

class StateBroker:
    """Manages file-based session state with Git integration"""

    def __init__(self, state_dir: Path, enable_git: bool = True):
        self.state_dir = state_dir
        self.state_file = state_dir / "session.json"
        self.enable_git = enable_git
        self.state_dir.mkdir(parents=True, exist_ok=True)

        if enable_git and not (state_dir / ".git").exists():
            subprocess.run(["git", "init"], cwd=state_dir)

    def save_state(self, state: Dict[str, Any], message: str = ""):
        """Save state to disk with optional Git commit"""
        with open(self.state_file, 'w') as f:
            json.dump(state, f, indent=2)

        if self.enable_git:
            self._git_commit(message or "State update")

    def load_state(self) -> Optional[Dict[str, Any]]:
        """Load state from disk"""
        if not self.state_file.exists():
            return None

        with open(self.state_file, 'r') as f:
            return json.load(f)

    def checkpoint(self, state: Dict[str, Any], checkpoint_name: str):
        """Create named checkpoint with Git tag"""
        self.save_state(state, f"Checkpoint: {checkpoint_name}")

        if self.enable_git:
            subprocess.run(
                ["git", "tag", checkpoint_name],
                cwd=self.state_dir
            )

    def rollback_to_checkpoint(self, checkpoint_name: str):
        """Restore state from Git tag"""
        if self.enable_git:
            subprocess.run(
                ["git", "checkout", checkpoint_name, "--", "session.json"],
                cwd=self.state_dir
            )
        return self.load_state()

    def _git_commit(self, message: str):
        subprocess.run(["git", "add", "."], cwd=self.state_dir)
        subprocess.run(
            ["git", "commit", "-m", message],
            cwd=self.state_dir,
            capture_output=True
        )
```

**Best Practices:**
- Commit after completing significant tasks, not every minor update
- Use descriptive commit messages reflecting business logic, not technical details
- Include timestamps in state files for temporal tracking
- Implement state validation to prevent corruption

---

## Production Patterns

### Reliable Handoffs
- Treat handoffs as versioned APIs with strict validation
- Include trace IDs for observability
- Summarize context to manage token limits

### Containerized Micro-Agents
- One pod per role, autoscaled by demand in Kubernetes
- Independent scaling and deployment

### Circuit Breaker Pattern
- Prevent cascading failures when agents depend on external services
- States: Closed → Open → Half-open

### Event-Driven Architecture
- Async coordination via message queues
- Decouples agent communication

---

## Anti-Patterns to Avoid

### 1. Vague Agent Responsibilities
Multiple "research agents" without differentiation leads to cognitive redundancy and circular delegation.

**Fix:** Each agent should exist for a specific, documented reason.

### 2. Premature Multi-Agent
Adding agents without clear need adds complexity without value.

**Fix:** Start single-agent, add only when tasks clearly need distinct logic.

### 3. Hidden Errors
Surface errors explicitly so downstream agents can respond appropriately.

**Fix:** Implement structured error reporting in all agent responses.

### 4. Monolithic Memory
Not separating shared vs. private memory causes cross-talk.

**Fix:** Design memory architecture upfront with clear ACLs.

### 5. Missing Observability
No tracing or monitoring for handoffs.

**Fix:** Implement full observability with trace IDs across all agent communication.

### 6. Missing Session Resumption
Long-running workflows without checkpointing fail catastrophically on interruptions, requiring full restart and wasting resources.

**Problem:** Agent systems running multi-hour workflows have no mechanism to resume after process crashes, network failures, or intentional pauses. All progress is lost, and work must restart from the beginning.

**Fix:** Implement checkpointing with file-based state persistence. Save workflow state at logical milestones (task completions, phase transitions). On restart, load last checkpoint and resume from that point. Use Git for versioning state files to enable rollback on errors.

**See Also:** [Long_Running_Agent_Harness_Guide.md](Long_Running_Agent_Harness_Guide.md) for detailed resumption patterns and checkpoint strategies.

### Early Warning Signs
- Cost overruns
- Inconsistent outputs
- Trust erosion
- Delivery delays
- Circular delegation loops

---

## Security Best Practices

1. **Bind tool permissions to agent roles** - Least privilege principle
2. **Implement ACLs on shared memory** - Control what agents can read/write
3. **Secure inter-agent communication** - Encrypt sensitive payloads
4. **Limit each agent's access to sensitive data** - Need-to-know basis

---

## Implementation Checklist

### Getting Started
- [ ] Confirm single-agent won't suffice
- [ ] Define distinct agent roles with clear differentiation
- [ ] Choose framework based on use case
- [ ] Design memory architecture upfront

### Production Readiness
- [ ] Treat handoffs as versioned APIs with strict validation
- [ ] Implement full observability with trace IDs
- [ ] Use circuit breakers for agent dependencies
- [ ] Monitor for anti-pattern warning signs
- [ ] Document escalation paths to humans

### Testing
- [ ] Test individual agents in isolation
- [ ] Test agent interactions and handoffs
- [ ] Test failure scenarios and recovery
- [ ] Load test multi-agent coordination

---

## Code Examples

### LangGraph Supervisor Pattern

```python
from langgraph.prebuilt import create_supervisor
from langgraph.graph import StateGraph

# Define specialized agents
researcher = create_agent("researcher", research_tools)
analyst = create_agent("analyst", analysis_tools)
writer = create_agent("writer", writing_tools)

# Create supervisor
supervisor = create_supervisor(
    agents=[researcher, analyst, writer],
    model="gpt-4o",
    prompt="""Route tasks to the appropriate specialist:
    - Research questions → researcher
    - Data analysis → analyst
    - Content creation → writer"""
)

# Execute
result = await supervisor.invoke({"task": "Research AI trends and write a summary"})
```

### Handoff with Validation

```python
from pydantic import BaseModel
from uuid import uuid4

class HandoffPayload(BaseModel):
    schema_version: str = "1.0"
    trace_id: str
    source_agent: str
    target_agent: str
    context: dict
    task_state: dict

def handoff(source: str, target: str, context: dict, state: dict):
    payload = HandoffPayload(
        trace_id=str(uuid4()),
        source_agent=source,
        target_agent=target,
        context=context,
        task_state=state
    )
    # Validation happens automatically via Pydantic
    return payload
```

---

## Related Documents

- [Consolidated AI Workflow Model](Consolidated_AI_Workflow_Model.md) - Overall framework
- [Long Running Agent Harness Guide](Long_Running_Agent_Harness_Guide.md) - Two-phase pattern implementation
- [MCP Tool Integration Guide](MCP_Tool_Integration_Guide.md) - Tool protocols
- [Production Operations Guide](Production_Operations_Guide.md) - Observability and error handling

---

## Sources

- [Azure AI Agent Design Patterns](https://learn.microsoft.com/en-us/azure/architecture/ai-ml/guide/ai-agent-design-patterns)
- [LangGraph Supervisor Pattern](https://langchain-ai.github.io/langgraphjs/tutorials/multi_agent/agent_supervisor/)
- [OpenAI Agents SDK Documentation](https://openai.github.io/openai-agents-python/multi_agent/)
- [Google ADK Documentation](https://google.github.io/adk-docs/)
- [CrewAI vs LangGraph vs AutoGen](https://www.datacamp.com/tutorial/crewai-vs-langgraph-vs-autogen)
- [Anti-Patterns in Multi-Agent Gen AI](https://medium.com/@armankamran/anti-patterns-in-multi-agent-gen-ai-solutions-enterprise-pitfalls-and-best-practices-ea39118f3b70)
