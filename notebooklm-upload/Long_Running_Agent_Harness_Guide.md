---
id: long_running_agent_harness_guide
title: Long-Running Agent Harness Guide (November 2025)
category: agentic_pattern
pattern_type: safety
portability: conditional
applicability:
  project_types:
  - agent
  - rag
  - chatbot
  - automation
  - analysis
  tech_stack:
  - pydantic
  - anthropic
  - python
  maturity_level: advanced
  use_cases:
  - '| Long-running harness ✓ |'
  - '```python'
  - 'for task management" might:'
  - research
reusability:
  universal: false
  conditional:
  - depends on project type
  customization_points:
  - '├── checkpoints/               # Snapshot history'
  - stored in `session_context
  - for cold start
implementation_complexity: high
best_for:
- '| Long-running harness ✓ |'
- '```python'
- 'for task management" might:'
dependencies: []
related_patterns:
- Memory_Architecture_Guide.md
- Multi_Agent_Orchestration_Guide.md
- Production_Operations_Guide.md
- Testing_Validation_Guide.md
- planning
anti_patterns: []
code_template_id: long_running_agent_harness_guide-template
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
last_updated: '2025-12-04T20:49:03.594793'
---

# Long-Running Agent Harness Guide (November 2025)

Building durable AI agents that maintain consistent progress across multiple sessions with two-phase architecture, persistent state, and git-based versioning.

---

## Introduction & Overview

Most AI agent frameworks assume agents complete tasks in a single session. However, complex real-world applications often require agents to work across multiple sessions - building software over days, conducting research across weeks, or managing incremental system migrations. These **long-running agents** face unique challenges that standard agentic patterns don't address.

### The Core Problems

**1. Context Loss Between Sessions**
Each new agent invocation begins with no memory of previous work. Like shift workers arriving without handoff notes, the agent must reconstruct context from scratch, leading to wasted effort and inconsistent decision-making.

**2. Premature Completion**
Without structured progress tracking, agents often declare tasks "complete" before finishing all requirements. They may implement 60% of features, mark the project done, and move on - leaving critical functionality unbuilt.

**3. Buggy Handoffs**
When agents pause and resume, inconsistent state can cause:
- Undocumented code changes that break existing functionality
- Incomplete feature implementations left in broken states
- Lost context about design decisions and constraints
- No rollback capability when errors are discovered

### Anthropic's Solution

Research from Anthropic Engineering (November 2025) introduced a **Long-Running Agent Harness** - an architectural pattern that enables Claude to maintain consistent progress across extended tasks like building full-stack web applications over multiple days.

The solution combines three key innovations:

**1. Two-Phase Architecture**
Separate initialization (planning, setup, decomposition) from execution (implementation, checkpoint, iterate). This prevents premature completion by requiring explicit setup before work begins.

**2. Persistent State Files**
File-based state tracking including:
- `progress.txt` - Human-readable linear log of completed work
- `feature_list.json` - Structured task definitions with dependencies
- `session_context.json` - Metadata, configuration, and checkpoint history

**3. Git-Based Version Control**
Every meaningful checkpoint becomes a git commit. This provides:
- Rollback capability to known-good states
- Complete history of changes and decisions
- Branch-based experimentation without risk

### When to Use This Pattern

**Use long-running agent harness when:**
- Tasks expected to span hours, days, or weeks
- Work naturally decomposes into 5+ distinct features or milestones
- Resume capability required (agent may be interrupted)
- Rollback/recovery needed (agent may make mistakes)
- Multiple stakeholders need visibility into progress
- Human approval gates needed at checkpoints

**Use standard agentic patterns when:**
- Task completes in single session (<30 minutes)
- Simple linear workflow without complex dependencies
- No need to pause/resume
- Failures are inexpensive to recover from
- No audit trail required

**Examples:**

| Scenario | Pattern Choice |
|----------|----------------|
| Build a full-stack web application | Long-running harness ✓ |
| Conduct multi-week research project | Long-running harness ✓ |
| Migrate legacy system module-by-module | Long-running harness ✓ |
| Summarize a PDF document | Standard agentic |
| Answer customer support questions | Standard agentic |
| Draft a marketing email | Standard agentic |

### Integration with Framework

Long-running agent harness complements existing patterns in this framework:

- **Memory Architecture:** Session state files act as a specialized 5th memory type alongside episodic, semantic, procedural, and working memory. See [Memory_Architecture_Guide.md](Memory_Architecture_Guide.md).
- **Multi-Agent Orchestration:** Two-phase architecture is a distinct orchestration pattern for durable workflows. See [Multi_Agent_Orchestration_Guide.md](Multi_Agent_Orchestration_Guide.md).
- **Production Operations:** Git-based checkpointing complements durable execution frameworks (Temporal/DBOS). See [Production_Operations_Guide.md](Production_Operations_Guide.md).

---

## Two-Phase Architecture

The foundation of long-running agents is **separation of initialization from execution**. This architectural split prevents the most common failure mode: agents declaring victory prematurely because they conflate "getting started" with "finishing the work."

### Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    PHASE 1: INITIALIZER AGENT                │
│                                                               │
│  • Decompose requirements into features                      │
│  • Create feature_list.json (all items marked "pending")     │
│  • Set up environment (init.sh script)                       │
│  • Establish progress tracking (progress.txt)                │
│  • Make initial git commit                                   │
│  • Handoff to Coding Agent with validated state             │
└─────────────────────────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────┐
│                    PHASE 2: CODING AGENT                     │
│                                                               │
│  • Load session state and feature list                       │
│  • Work on ONE feature at a time (sequential)                │
│  • Test each feature before marking complete                 │
│  • Update progress.txt and commit changes                    │
│  • Check for incomplete work (validation gates)              │
│  • Loop until all features marked "completed"                │
└─────────────────────────────────────────────────────────────┘
```

### Why Separate Initialization from Execution?

**Problem Without Separation:**
An agent given the task "Build a web application for task management" might:
1. Create basic file structure
2. Implement user authentication
3. Declare the project "complete" ✗

The agent conflates "started" with "finished" because it lacks a comprehensive checklist defined upfront.

**Solution With Two-Phase:**
1. **Initializer** creates a feature list: `["User auth", "Task CRUD", "Task sharing", "Notifications", "Settings page", ...]` - all marked `status: "pending"`
2. **Coding Agent** cannot mark the project complete until ALL features are `status: "completed"`
3. Explicit progress tracking prevents premature completion

---

## Phase 1: Initializer Agent

The Initializer Agent is responsible for **setup, decomposition, and state file creation**. It runs once at project start (or restart after significant scope changes).

### Responsibilities

1. **Environment Setup**
   - Create necessary directories
   - Install dependencies
   - Configure development environment
   - Create `init.sh` script for rapid server startup

2. **Task Decomposition**
   - Break high-level requirements into 10-50 concrete features
   - Define completion criteria for each feature
   - Identify dependencies between features
   - Create comprehensive `feature_list.json`

3. **State Initialization**
   - Create `progress.txt` with initial entry
   - Create `session_context.json` with metadata
   - Initialize git repository
   - Make first commit with project structure

4. **Handoff Preparation**
   - Validate all state files are present
   - Ensure environment is functional
   - Document any constraints or decisions
   - Generate handoff payload for Coding Agent

### Implementation Example

```python
import json
import subprocess
from datetime import datetime
from pathlib import Path
from typing import List, Dict
from pydantic import BaseModel


class Feature(BaseModel):
    """Single feature in the feature list."""
    id: str
    name: str
    description: str
    status: str = "pending"  # pending | in_progress | completed
    dependencies: List[str] = []
    completion_criteria: List[str] = []
    started_at: str | None = None
    completed_at: str | None = None


class FeatureList(BaseModel):
    """Complete feature list for the project."""
    project_name: str
    created_at: str
    features: List[Feature]


class InitializerAgent:
    """Phase 1: Initialize long-running agent session."""

    def __init__(self, project_path: Path):
        self.project_path = project_path
        self.session_dir = project_path / ".agent-session"

    async def initialize(self, requirements: str) -> Dict:
        """Run complete initialization process."""
        print("🚀 Initializer Agent starting...")

        # Create session directory
        self.session_dir.mkdir(parents=True, exist_ok=True)

        # Decompose requirements into features
        features = await self._decompose_requirements(requirements)

        # Create feature list file
        feature_list = FeatureList(
            project_name=self.project_path.name,
            created_at=datetime.utcnow().isoformat(),
            features=features
        )
        feature_list_path = self.session_dir / "feature_list.json"
        feature_list_path.write_text(feature_list.model_dump_json(indent=2))

        # Initialize progress file
        progress_path = self.session_dir / "progress.txt"
        self._init_progress_file(progress_path, len(features))

        # Create session context
        context = {
            "project_name": self.project_path.name,
            "initialized_at": datetime.utcnow().isoformat(),
            "total_features": len(features),
            "current_checkpoint": 0
        }
        context_path = self.session_dir / "session_context.json"
        context_path.write_text(json.dumps(context, indent=2))

        # Set up git repository
        await self._init_git_repo()

        # Create init script
        await self._create_init_script()

        # Make initial commit
        await self._initial_commit()

        print(f"✅ Initialized with {len(features)} features")
        print(f"📁 Session files: {self.session_dir}")

        return {
            "session_dir": str(self.session_dir),
            "feature_count": len(features),
            "context": context
        }

    async def _decompose_requirements(self, requirements: str) -> List[Feature]:
        """Decompose high-level requirements into features."""
        # In production, this would use LLM to intelligently decompose
        # For this example, we'll show the structure

        # Example decomposition for a task management app
        features = [
            Feature(
                id="feat-001",
                name="User Authentication",
                description="Implement user registration, login, and session management",
                completion_criteria=[
                    "Users can register with email/password",
                    "Users can log in and log out",
                    "Sessions persist across page reloads",
                    "Tests pass for auth flows"
                ]
            ),
            Feature(
                id="feat-002",
                name="Task CRUD Operations",
                description="Create, read, update, delete tasks",
                dependencies=["feat-001"],  # Requires auth
                completion_criteria=[
                    "Users can create tasks",
                    "Users can view task list",
                    "Users can edit tasks",
                    "Users can delete tasks",
                    "All CRUD operations tested"
                ]
            ),
            # ... more features would be defined here
        ]

        return features

    def _init_progress_file(self, path: Path, feature_count: int):
        """Create initial progress.txt file."""
        timestamp = datetime.utcnow().isoformat()
        content = f"""[{timestamp}] PROJECT INITIALIZED
[{timestamp}] Total Features: {feature_count}
[{timestamp}] Status: Ready for development
[{timestamp}] Next: Coding Agent should start with first pending feature
"""
        path.write_text(content)

    async def _init_git_repo(self):
        """Initialize git repository if not exists."""
        git_dir = self.project_path / ".git"
        if not git_dir.exists():
            subprocess.run(
                ["git", "init"],
                cwd=self.project_path,
                check=True
            )
            subprocess.run(
                ["git", "config", "user.name", "AI Agent"],
                cwd=self.project_path,
                check=True
            )
            subprocess.run(
                ["git", "config", "user.email", "agent@example.com"],
                cwd=self.project_path,
                check=True
            )

    async def _create_init_script(self):
        """Create init.sh for quick environment setup."""
        init_script = self.project_path / "init.sh"
        content = """#!/bin/bash
# Quick environment setup and server start

echo "Starting development environment..."

# Install dependencies (if needed)
if [ -f "requirements.txt" ]; then
    pip install -r requirements.txt
fi

# Start development server
echo "Environment ready. Start your dev server with appropriate command."
"""
        init_script.write_text(content)
        init_script.chmod(0o755)  # Make executable

    async def _initial_commit(self):
        """Make initial git commit with project structure."""
        subprocess.run(
            ["git", "add", "."],
            cwd=self.project_path,
            check=True
        )
        subprocess.run(
            ["git", "commit", "-m", "Initial project structure - Initializer Agent"],
            cwd=self.project_path,
            check=True
        )
        subprocess.run(
            ["git", "tag", "checkpoint-000-init"],
            cwd=self.project_path,
            check=True
        )
```

---

## Phase 2: Coding Agent

The Coding Agent is responsible for **incremental execution with progress tracking**. It runs repeatedly, each time working on a single feature and updating state files.

### Responsibilities

1. **Session Resumption**
   - Load `feature_list.json` and `progress.txt`
   - Identify next pending feature
   - Reconstruct context from previous work
   - Validate environment is functional

2. **Incremental Development**
   - Work on ONE feature at a time (sequential execution)
   - Implement feature according to completion criteria
   - Test feature before marking complete
   - Update progress and commit changes

3. **Progress Validation**
   - Verify completion criteria met before marking feature "completed"
   - Run tests to confirm functionality
   - Update `feature_list.json` with timestamps
   - Append to `progress.txt`

4. **Completion Detection**
   - Check if all features marked "completed"
   - Validate no incomplete work left behind
   - Generate final report
   - Tag final commit

### Implementation Example

```python
import json
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional


class CodingAgent:
    """Phase 2: Execute features with checkpointing."""

    def __init__(self, project_path: Path):
        self.project_path = project_path
        self.session_dir = project_path / ".agent-session"

    async def execute_session(self) -> Dict:
        """Execute one session of feature development."""
        print("💻 Coding Agent starting session...")

        # Load session state
        feature_list = self._load_feature_list()
        progress = self._load_progress()

        # Find next pending feature
        next_feature = self._get_next_feature(feature_list)

        if not next_feature:
            print("🎉 All features completed!")
            await self._finalize_project()
            return {"status": "completed", "all_features_done": True}

        print(f"📝 Working on: {next_feature.name}")

        # Update feature status to in_progress
        next_feature.status = "in_progress"
        next_feature.started_at = datetime.utcnow().isoformat()
        self._save_feature_list(feature_list)

        # Execute feature (this would call LLM/code execution in production)
        success = await self._implement_feature(next_feature)

        if success:
            # Mark feature as completed
            next_feature.status = "completed"
            next_feature.completed_at = datetime.utcnow().isoformat()
            self._save_feature_list(feature_list)

            # Update progress file
            self._append_progress(
                f"COMPLETED: {next_feature.name} - {next_feature.description}"
            )

            # Commit changes
            await self._checkpoint_commit(next_feature)

            print(f"✅ Completed: {next_feature.name}")

            return {
                "status": "feature_completed",
                "feature": next_feature.name,
                "remaining": len([f for f in feature_list.features if f.status != "completed"])
            }
        else:
            # Revert to pending if failed
            next_feature.status = "pending"
            next_feature.started_at = None
            self._save_feature_list(feature_list)

            self._append_progress(
                f"FAILED: {next_feature.name} - Rolling back"
            )

            return {
                "status": "feature_failed",
                "feature": next_feature.name,
                "error": "Implementation failed validation"
            }

    def _load_feature_list(self) -> FeatureList:
        """Load feature list from file."""
        path = self.session_dir / "feature_list.json"
        data = json.loads(path.read_text())
        return FeatureList(**data)

    def _save_feature_list(self, feature_list: FeatureList):
        """Save feature list to file."""
        path = self.session_dir / "feature_list.json"
        path.write_text(feature_list.model_dump_json(indent=2))

    def _load_progress(self) -> str:
        """Load progress file."""
        path = self.session_dir / "progress.txt"
        return path.read_text()

    def _append_progress(self, message: str):
        """Append to progress file."""
        timestamp = datetime.utcnow().isoformat()
        path = self.session_dir / "progress.txt"
        with path.open("a") as f:
            f.write(f"[{timestamp}] {message}\n")

    def _get_next_feature(self, feature_list: FeatureList) -> Optional[Feature]:
        """Get next pending feature respecting dependencies."""
        completed_ids = {
            f.id for f in feature_list.features
            if f.status == "completed"
        }

        for feature in feature_list.features:
            if feature.status == "pending":
                # Check if dependencies are met
                deps_met = all(
                    dep_id in completed_ids
                    for dep_id in feature.dependencies
                )
                if deps_met:
                    return feature

        return None

    async def _implement_feature(self, feature: Feature) -> bool:
        """Implement a single feature."""
        # In production, this would:
        # 1. Use LLM to generate code
        # 2. Write files
        # 3. Run tests
        # 4. Validate completion criteria

        # For this example, we'll simulate success
        print(f"  Implementing: {feature.description}")
        print(f"  Completion criteria:")
        for criterion in feature.completion_criteria:
            print(f"    • {criterion}")

        # Simulate implementation and testing
        # In real system, this calls LLM and executes code
        implementation_successful = True
        tests_pass = True

        return implementation_successful and tests_pass

    async def _checkpoint_commit(self, feature: Feature):
        """Create git checkpoint commit for completed feature."""
        # Add all changes
        subprocess.run(
            ["git", "add", "."],
            cwd=self.project_path,
            check=True
        )

        # Commit with descriptive message
        message = f"[AGENT] Feature: {feature.name}\n\n{feature.description}"
        subprocess.run(
            ["git", "commit", "-m", message],
            cwd=self.project_path,
            check=True
        )

        # Tag checkpoint
        checkpoint_num = len([
            f for f in (self.project_path / ".git" / "refs" / "tags").glob("checkpoint-*")
        ])
        tag_name = f"checkpoint-{checkpoint_num:03d}-{feature.id}"
        subprocess.run(
            ["git", "tag", tag_name],
            cwd=self.project_path,
            check=True
        )

    async def _finalize_project(self):
        """Finalize project when all features complete."""
        self._append_progress("🎉 PROJECT COMPLETED - All features implemented")

        # Final commit
        subprocess.run(
            ["git", "add", "."],
            cwd=self.project_path,
            check=True
        )
        subprocess.run(
            ["git", "commit", "-m", "[AGENT] Project completion - all features done"],
            cwd=self.project_path,
            check=True
        )
        subprocess.run(
            ["git", "tag", "v1.0-complete"],
            cwd=self.project_path,
            check=True
        )
```

---

## Handoff Protocol

Communication between Initializer and Coding Agent uses a structured handoff payload with validation.

```python
from pydantic import BaseModel, Field
from typing import Dict
from uuid import uuid4


class HandoffPayload(BaseModel):
    """Structured handoff between Initializer and Coding Agent."""
    schema_version: str = "1.0"
    trace_id: str = Field(default_factory=lambda: str(uuid4()))
    source_agent: str  # "initializer" or "coding"
    target_agent: str  # "initializer" or "coding"
    session_dir: Path
    project_name: str
    total_features: int
    checkpoint_number: int
    context: Dict


def create_handoff(
    source: str,
    target: str,
    session_dir: Path,
    project_name: str,
    total_features: int,
    checkpoint: int
) -> HandoffPayload:
    """Create validated handoff payload."""
    return HandoffPayload(
        source_agent=source,
        target_agent=target,
        session_dir=session_dir,
        project_name=project_name,
        total_features=total_features,
        checkpoint_number=checkpoint,
        context={
            "initialized": datetime.utcnow().isoformat(),
            "ready_for_execution": True
        }
    )


# Example usage
handoff = create_handoff(
    source="initializer",
    target="coding",
    session_dir=Path(".agent-session"),
    project_name="task-manager",
    total_features=15,
    checkpoint=0
)

# Validation happens automatically via Pydantic
print(f"Handoff trace: {handoff.trace_id}")
```

### Handoff Validation Checklist

Before Coding Agent starts, validate:
- [ ] `feature_list.json` exists and has >0 features
- [ ] All features have `status`, `completion_criteria`
- [ ] `progress.txt` exists with initialization entry
- [ ] Git repository initialized with initial commit
- [ ] `init.sh` exists and is executable
- [ ] `session_context.json` exists with metadata

---

## Persistent State Management

Persistent state is the backbone of long-running agents. While standard agents rely on conversation context, long-running agents use **file-based state** that survives across sessions, crashes, and even system reboots.

### State File Architecture

```
.agent-session/
├── feature_list.json          # Structured task definitions
├── progress.txt               # Human-readable linear log
├── session_context.json       # Metadata and configuration
├── checkpoints/               # Snapshot history
│   ├── checkpoint_001.json
│   ├── checkpoint_002.json
│   └── checkpoint_003.json
└── artifacts/                 # Generated outputs
    ├── design_docs/
    ├── test_results/
    └── screenshots/
```

### Progress Tracking

The `progress.txt` file provides a human-readable audit trail of all work completed. It uses a simple append-only format that both agents and humans can easily parse.

**Format Specification:**

```
[ISO-8601 Timestamp] STATUS: <status message>
[ISO-8601 Timestamp] FEATURE: <feature name> - <action>
[ISO-8601 Timestamp] CHECKPOINT: <summary>
[ISO-8601 Timestamp] ERROR: <error description>
```

**Example:**

```
[2025-11-26T10:00:00Z] STATUS: Project initialized
[2025-11-26T10:00:00Z] CHECKPOINT: 0/15 features complete
[2025-11-26T10:30:00Z] FEATURE: User Authentication - Started
[2025-11-26T11:45:00Z] FEATURE: User Authentication - Completed
[2025-11-26T11:45:00Z] CHECKPOINT: 1/15 features complete (6.7%)
[2025-11-26T12:00:00Z] FEATURE: Task CRUD - Started
[2025-11-26T13:30:00Z] FEATURE: Task CRUD - Completed
[2025-11-26T13:30:00Z] CHECKPOINT: 2/15 features complete (13.3%)
```

**Implementation:**

```python
from datetime import datetime
from pathlib import Path
from typing import Optional


class ProgressTracker:
    """Atomic progress tracking with append-only log."""

    def __init__(self, session_dir: Path):
        self.progress_file = session_dir / "progress.txt"

    def log(self, category: str, message: str):
        """Append entry to progress log."""
        timestamp = datetime.utcnow().isoformat()
        entry = f"[{timestamp}] {category.upper()}: {message}\n"

        # Atomic append
        with self.progress_file.open("a") as f:
            f.write(entry)

    def log_status(self, message: str):
        """Log general status update."""
        self.log("STATUS", message)

    def log_feature_started(self, feature_name: str):
        """Log feature start."""
        self.log("FEATURE", f"{feature_name} - Started")

    def log_feature_completed(self, feature_name: str):
        """Log feature completion."""
        self.log("FEATURE", f"{feature_name} - Completed")

    def log_checkpoint(self, completed: int, total: int):
        """Log checkpoint with progress percentage."""
        percentage = (completed / total * 100) if total > 0 else 0
        self.log("CHECKPOINT", f"{completed}/{total} features complete ({percentage:.1f}%)")

    def log_error(self, error: str):
        """Log error occurrence."""
        self.log("ERROR", error)

    def get_latest_checkpoint(self) -> Optional[str]:
        """Get the most recent checkpoint entry."""
        if not self.progress_file.exists():
            return None

        lines = self.progress_file.read_text().splitlines()
        checkpoint_lines = [line for line in lines if "CHECKPOINT:" in line]

        return checkpoint_lines[-1] if checkpoint_lines else None

    def parse_progress(self) -> dict:
        """Parse progress file into structured data."""
        if not self.progress_file.exists():
            return {"entries": [], "features_completed": 0, "errors": 0}

        lines = self.progress_file.read_text().splitlines()

        entries = []
        features_completed = 0
        errors = 0

        for line in lines:
            # Parse: [timestamp] CATEGORY: message
            parts = line.split("] ", 1)
            if len(parts) != 2:
                continue

            timestamp = parts[0][1:]  # Remove leading [
            rest = parts[1]

            category_parts = rest.split(": ", 1)
            if len(category_parts) != 2:
                continue

            category, message = category_parts

            entries.append({
                "timestamp": timestamp,
                "category": category,
                "message": message
            })

            if category == "FEATURE" and "Completed" in message:
                features_completed += 1

            if category == "ERROR":
                errors += 1

        return {
            "entries": entries,
            "features_completed": features_completed,
            "errors": errors
        }
```

### Feature List Management

The `feature_list.json` file is the source of truth for what needs to be done. It's structured, machine-readable, and supports complex dependency graphs.

**Schema:**

```json
{
  "project_name": "task-manager",
  "created_at": "2025-11-26T10:00:00Z",
  "features": [
    {
      "id": "feat-001",
      "name": "User Authentication",
      "description": "Implement user registration, login, and session management",
      "status": "completed",
      "dependencies": [],
      "completion_criteria": [
        "Users can register with email/password",
        "Users can log in and log out",
        "Sessions persist across page reloads",
        "Tests pass for auth flows"
      ],
      "started_at": "2025-11-26T10:30:00Z",
      "completed_at": "2025-11-26T11:45:00Z"
    },
    {
      "id": "feat-002",
      "name": "Task CRUD Operations",
      "description": "Create, read, update, delete tasks",
      "status": "in_progress",
      "dependencies": ["feat-001"],
      "completion_criteria": [
        "Users can create tasks",
        "Users can view task list",
        "Users can edit tasks",
        "Users can delete tasks",
        "All CRUD operations tested"
      ],
      "started_at": "2025-11-26T12:00:00Z",
      "completed_at": null
    }
  ]
}
```

**Implementation:**

```python
import json
from pathlib import Path
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime


class FeatureManager:
    """Manage feature list with atomic updates."""

    def __init__(self, session_dir: Path):
        self.feature_file = session_dir / "feature_list.json"

    def load(self) -> FeatureList:
        """Load feature list from file."""
        data = json.loads(self.feature_file.read_text())
        return FeatureList(**data)

    def save(self, feature_list: FeatureList):
        """Save feature list with atomic write."""
        # Write to temp file first
        temp_file = self.feature_file.with_suffix(".tmp")
        temp_file.write_text(feature_list.model_dump_json(indent=2))

        # Atomic rename
        temp_file.replace(self.feature_file)

    def get_next_feature(self) -> Optional[Feature]:
        """Get next pending feature respecting dependencies."""
        feature_list = self.load()
        completed_ids = {
            f.id for f in feature_list.features
            if f.status == "completed"
        }

        for feature in feature_list.features:
            if feature.status == "pending":
                # Check dependencies
                if all(dep in completed_ids for dep in feature.dependencies):
                    return feature

        return None

    def start_feature(self, feature_id: str):
        """Mark feature as in_progress."""
        feature_list = self.load()

        for feature in feature_list.features:
            if feature.id == feature_id:
                feature.status = "in_progress"
                feature.started_at = datetime.utcnow().isoformat()
                break

        self.save(feature_list)

    def complete_feature(self, feature_id: str):
        """Mark feature as completed."""
        feature_list = self.load()

        for feature in feature_list.features:
            if feature.id == feature_id:
                feature.status = "completed"
                feature.completed_at = datetime.utcnow().isoformat()
                break

        self.save(feature_list)

    def fail_feature(self, feature_id: str):
        """Revert feature to pending after failure."""
        feature_list = self.load()

        for feature in feature_list.features:
            if feature.id == feature_id:
                feature.status = "pending"
                feature.started_at = None
                break

        self.save(feature_list)

    def get_statistics(self) -> dict:
        """Get feature completion statistics."""
        feature_list = self.load()

        total = len(feature_list.features)
        completed = len([f for f in feature_list.features if f.status == "completed"])
        in_progress = len([f for f in feature_list.features if f.status == "in_progress"])
        pending = len([f for f in feature_list.features if f.status == "pending"])

        return {
            "total": total,
            "completed": completed,
            "in_progress": in_progress,
            "pending": pending,
            "completion_percentage": (completed / total * 100) if total > 0 else 0
        }
```

### Session State Files

Additional metadata and configuration stored in `session_context.json`:

```json
{
  "project_name": "task-manager",
  "initialized_at": "2025-11-26T10:00:00Z",
  "last_session_at": "2025-11-26T14:30:00Z",
  "total_features": 15,
  "current_checkpoint": 5,
  "checkpoint_history": [
    {"checkpoint": 0, "timestamp": "2025-11-26T10:00:00Z", "git_tag": "checkpoint-000-init"},
    {"checkpoint": 1, "timestamp": "2025-11-26T11:45:00Z", "git_tag": "checkpoint-001-feat-001"},
    {"checkpoint": 2, "timestamp": "2025-11-26T13:30:00Z", "git_tag": "checkpoint-002-feat-002"}
  ],
  "configuration": {
    "auto_commit": true,
    "run_tests": true,
    "require_approval": false
  }
}
```

**Atomic File Write Pattern:**

```python
def atomic_write(file_path: Path, content: str):
    """Write file atomically to prevent corruption."""
    temp_path = file_path.with_suffix(".tmp")

    # Write to temp file
    temp_path.write_text(content)

    # Atomic rename (platform-specific behavior, but generally atomic on same filesystem)
    temp_path.replace(file_path)
```

### Cleanup Policies

**Session Archival:**

When a project completes, archive the session:

```python
def archive_session(session_dir: Path, project_name: str):
    """Archive completed session."""
    archive_name = f"{project_name}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.tar.gz"
    archive_path = session_dir.parent / "archives" / archive_name

    import tarfile

    with tarfile.open(archive_path, "w:gz") as tar:
        tar.add(session_dir, arcname=session_dir.name)

    print(f"Archived session to: {archive_path}")
```

**Checkpoint Pruning:**

Keep only last N checkpoints to manage disk usage:

```python
def prune_old_checkpoints(session_dir: Path, keep_last: int = 10):
    """Remove old checkpoint files, keeping only recent ones."""
    checkpoint_dir = session_dir / "checkpoints"
    checkpoints = sorted(
        checkpoint_dir.glob("checkpoint_*.json"),
        key=lambda p: p.stat().st_mtime,
        reverse=True
    )

    for old_checkpoint in checkpoints[keep_last:]:
        old_checkpoint.unlink()
        print(f"Pruned old checkpoint: {old_checkpoint.name}")
```

---

## Git-Based Version Control

Git provides the rollback capability that makes long-running agents safe for production use. Every checkpoint becomes a git commit, creating a complete audit trail and enabling instant recovery from mistakes.

### Repository as State Container

The git repository serves as both code storage and state machine:

```
project/
├── .git/                    # Git repository
│   ├── refs/
│   │   └── tags/
│   │       ├── checkpoint-000-init
│   │       ├── checkpoint-001-feat-001
│   │       ├── checkpoint-002-feat-002
│   │       └── v1.0-complete
│   └── logs/               # Reflog for recovery
├── .agent-session/         # State files (committed)
│   ├── feature_list.json
│   ├── progress.txt
│   └── session_context.json
├── src/                    # Application code (committed)
│   ├── auth/
│   ├── tasks/
│   └── api/
└── tests/                  # Tests (committed)
    ├── test_auth.py
    └── test_tasks.py
```

### Commit-as-Checkpoint Pattern

Each feature completion becomes a git commit:

```python
import subprocess
from pathlib import Path
from typing import Optional


class GitCheckpointManager:
    """Manage git-based checkpoints for rollback capability."""

    def __init__(self, project_path: Path):
        self.project_path = project_path

    def create_checkpoint(
        self,
        feature_id: str,
        feature_name: str,
        description: str
    ) -> str:
        """Create checkpoint commit and tag."""
        # Stage all changes
        subprocess.run(
            ["git", "add", "."],
            cwd=self.project_path,
            check=True
        )

        # Create commit
        commit_message = f"""[AGENT] Feature: {feature_name}

{description}

Feature ID: {feature_id}
Checkpoint: {datetime.utcnow().isoformat()}
"""
        subprocess.run(
            ["git", "commit", "-m", commit_message],
            cwd=self.project_path,
            check=True
        )

        # Get commit hash
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=self.project_path,
            capture_output=True,
            text=True,
            check=True
        )
        commit_hash = result.stdout.strip()

        # Create tag
        checkpoint_num = self._get_next_checkpoint_number()
        tag_name = f"checkpoint-{checkpoint_num:03d}-{feature_id}"

        subprocess.run(
            ["git", "tag", "-a", tag_name, "-m", f"Checkpoint: {feature_name}"],
            cwd=self.project_path,
            check=True
        )

        print(f"✅ Created checkpoint: {tag_name} ({commit_hash[:8]})")
        return tag_name

    def rollback_to_checkpoint(self, checkpoint_tag: str):
        """Rollback to a specific checkpoint."""
        # Verify tag exists
        result = subprocess.run(
            ["git", "tag", "-l", checkpoint_tag],
            cwd=self.project_path,
            capture_output=True,
            text=True
        )

        if not result.stdout.strip():
            raise ValueError(f"Checkpoint tag '{checkpoint_tag}' does not exist")

        # Hard reset to tag (WARNING: Loses uncommitted work)
        subprocess.run(
            ["git", "reset", "--hard", checkpoint_tag],
            cwd=self.project_path,
            check=True
        )

        print(f"⏪ Rolled back to: {checkpoint_tag}")

    def list_checkpoints(self) -> list:
        """List all checkpoint tags."""
        result = subprocess.run(
            ["git", "tag", "-l", "checkpoint-*"],
            cwd=self.project_path,
            capture_output=True,
            text=True,
            check=True
        )

        tags = result.stdout.strip().split("\n")
        return [tag for tag in tags if tag]

    def get_checkpoint_diff(self, checkpoint1: str, checkpoint2: str) -> str:
        """Get diff between two checkpoints."""
        result = subprocess.run(
            ["git", "diff", checkpoint1, checkpoint2],
            cwd=self.project_path,
            capture_output=True,
            text=True,
            check=True
        )

        return result.stdout

    def _get_next_checkpoint_number(self) -> int:
        """Get next checkpoint number."""
        checkpoints = self.list_checkpoints()
        if not checkpoints:
            return 0

        # Extract numbers from checkpoint-NNN-* tags
        numbers = []
        for tag in checkpoints:
            parts = tag.split("-")
            if len(parts) >= 2 and parts[1].isdigit():
                numbers.append(int(parts[1]))

        return max(numbers) + 1 if numbers else 0

    def verify_clean_state(self) -> bool:
        """Verify working directory is clean (no uncommitted changes)."""
        result = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=self.project_path,
            capture_output=True,
            text=True,
            check=True
        )

        is_clean = len(result.stdout.strip()) == 0
        return is_clean
```

### Branch Strategies

**Main Branch:**
Production-ready code with all completed features.

**Feature Branches (Optional):**
For experimental features that might be discarded:

```bash
# Create experimental branch from checkpoint
git checkout -b experiment-feat-010 checkpoint-009-feat-009

# Work on experimental feature
# ... agent implements feature ...

# If successful, merge to main
git checkout main
git merge experiment-feat-010

# If failed, abandon branch
git checkout main
git branch -D experiment-feat-010
```

**Tag Conventions:**

```
checkpoint-000-init              # Initial setup
checkpoint-001-feat-001          # First feature
checkpoint-002-feat-002          # Second feature
...
checkpoint-015-feat-015          # Final feature
v1.0-complete                    # Project completion milestone
```

### Rollback Procedures

**Scenario 1: Feature introduced bug**

```python
# Agent detects tests failing after checkpoint-005
manager = GitCheckpointManager(Path("."))

# Rollback to last known good state
manager.rollback_to_checkpoint("checkpoint-004-feat-004")

# Agent resumes from checkpoint-004, avoiding the buggy feature
```

**Scenario 2: Review checkpoint before proceeding**

```python
# Get diff to see what changed
diff = manager.get_checkpoint_diff(
    "checkpoint-004-feat-004",
    "checkpoint-005-feat-005"
)

# If changes look wrong, rollback
if "suspicious_code" in diff:
    manager.rollback_to_checkpoint("checkpoint-004-feat-004")
```

**Scenario 3: Recover from accidental deletion**

```bash
# Even if you delete files, git reflog can recover
git reflog  # Find commit hash
git reset --hard <commit-hash>
```

### Git Hooks for Automation

**Pre-Commit Hook:**

Validate state files before committing:

```bash
#!/bin/bash
# .git/hooks/pre-commit

# Validate feature_list.json is valid JSON
if ! jq empty .agent-session/feature_list.json 2>/dev/null; then
    echo "Error: feature_list.json is invalid JSON"
    exit 1
fi

# Validate progress.txt exists
if [ ! -f .agent-session/progress.txt ]; then
    echo "Error: progress.txt missing"
    exit 1
fi

echo "✅ State files validated"
```

**Post-Commit Hook:**

Update checkpoint counter in session context:

```bash
#!/bin/bash
# .git/hooks/post-commit

# Update session context with new checkpoint
python -c "
import json
from pathlib import Path
from datetime import datetime

context_file = Path('.agent-session/session_context.json')
context = json.loads(context_file.read_text())

context['current_checkpoint'] += 1
context['last_commit_at'] = datetime.utcnow().isoformat()

context_file.write_text(json.dumps(context, indent=2))
"
```

---

## Structured Session Startup

Long-running agents must handle two distinct startup scenarios: **cold starts** (initializing a brand new session) and **warm resumes** (continuing from a previous checkpoint). Each requires different validation, context loading, and error recovery procedures.

### Cold Start Sequence

A cold start occurs when beginning a completely new project. The agent must verify the environment, initialize all state files, and prepare for execution.

**Cold Start Workflow:**

```
1. Environment Verification
   ↓
2. State Initialization
   ↓
3. Git Repository Setup
   ↓
4. Validation & Handoff
```

**Implementation:**

```python
import os
import subprocess
from pathlib import Path
from typing import Dict, Optional
from pydantic import BaseModel, ValidationError
import json
from datetime import datetime


class EnvironmentConfig(BaseModel):
    """Environment configuration for cold start."""
    python_version: str
    required_tools: list[str]
    project_path: Path
    session_dir: Path


class ColdStartManager:
    """Handle cold start initialization sequence."""

    def __init__(self, project_path: Path):
        self.project_path = project_path
        self.session_dir = project_path / ".agent-session"

    async def execute_cold_start(self, requirements: str) -> Dict:
        """Execute complete cold start sequence."""
        print("🔵 COLD START: Initializing new session...")

        # Step 1: Environment verification
        env_ok = await self._verify_environment()
        if not env_ok:
            raise RuntimeError("Environment verification failed")

        # Step 2: State initialization
        await self._initialize_state_files(requirements)

        # Step 3: Git repository setup
        await self._setup_git_repository()

        # Step 4: Validation
        validation_result = await self._validate_initialization()
        if not validation_result["valid"]:
            raise RuntimeError(f"Validation failed: {validation_result['errors']}")

        print("✅ Cold start complete")
        return {
            "status": "initialized",
            "session_dir": str(self.session_dir),
            "ready_for_execution": True
        }

    async def _verify_environment(self) -> bool:
        """Verify required environment tools and dependencies."""
        print("  Verifying environment...")

        checks = {
            "python": self._check_python(),
            "git": self._check_git(),
            "disk_space": self._check_disk_space(),
            "permissions": self._check_permissions()
        }

        for check_name, check_passed in checks.items():
            if not check_passed:
                print(f"    ✗ {check_name} check failed")
                return False
            print(f"    ✓ {check_name} OK")

        return True

    def _check_python(self) -> bool:
        """Verify Python is available."""
        try:
            result = subprocess.run(
                ["python", "--version"],
                capture_output=True,
                text=True,
                check=True
            )
            return "Python 3" in result.stdout
        except Exception:
            return False

    def _check_git(self) -> bool:
        """Verify Git is installed."""
        try:
            subprocess.run(
                ["git", "--version"],
                capture_output=True,
                check=True
            )
            return True
        except Exception:
            return False

    def _check_disk_space(self, required_mb: int = 100) -> bool:
        """Verify sufficient disk space."""
        stat = os.statvfs(self.project_path)
        free_mb = (stat.f_bavail * stat.f_frsize) / (1024 * 1024)
        return free_mb >= required_mb

    def _check_permissions(self) -> bool:
        """Verify write permissions."""
        try:
            test_file = self.project_path / ".write_test"
            test_file.write_text("test")
            test_file.unlink()
            return True
        except Exception:
            return False

    async def _initialize_state_files(self, requirements: str):
        """Initialize all session state files."""
        print("  Initializing state files...")

        # Create session directory
        self.session_dir.mkdir(parents=True, exist_ok=True)

        # Create feature_list.json
        feature_list = {
            "project_name": self.project_path.name,
            "created_at": datetime.utcnow().isoformat(),
            "features": []  # Will be populated by Initializer Agent
        }
        (self.session_dir / "feature_list.json").write_text(
            json.dumps(feature_list, indent=2)
        )

        # Create progress.txt
        timestamp = datetime.utcnow().isoformat()
        (self.session_dir / "progress.txt").write_text(
            f"[{timestamp}] STATUS: Cold start initiated\n"
        )

        # Create session_context.json
        context = {
            "project_name": self.project_path.name,
            "initialized_at": timestamp,
            "session_type": "cold_start",
            "total_features": 0,
            "current_checkpoint": 0
        }
        (self.session_dir / "session_context.json").write_text(
            json.dumps(context, indent=2)
        )

    async def _setup_git_repository(self):
        """Initialize git repository with initial commit."""
        print("  Setting up git repository...")

        git_dir = self.project_path / ".git"
        if not git_dir.exists():
            subprocess.run(
                ["git", "init"],
                cwd=self.project_path,
                check=True
            )
            subprocess.run(
                ["git", "config", "user.name", "AI Agent"],
                cwd=self.project_path,
                check=True
            )
            subprocess.run(
                ["git", "config", "user.email", "agent@example.com"],
                cwd=self.project_path,
                check=True
            )

    async def _validate_initialization(self) -> Dict:
        """Validate cold start completed successfully."""
        errors = []

        # Check state files exist
        required_files = [
            "feature_list.json",
            "progress.txt",
            "session_context.json"
        ]

        for filename in required_files:
            filepath = self.session_dir / filename
            if not filepath.exists():
                errors.append(f"Missing state file: {filename}")

        # Validate JSON files are valid
        try:
            json.loads((self.session_dir / "feature_list.json").read_text())
        except json.JSONDecodeError as e:
            errors.append(f"Invalid feature_list.json: {e}")

        try:
            json.loads((self.session_dir / "session_context.json").read_text())
        except json.JSONDecodeError as e:
            errors.append(f"Invalid session_context.json: {e}")

        # Check git repository
        if not (self.project_path / ".git").exists():
            errors.append("Git repository not initialized")

        return {
            "valid": len(errors) == 0,
            "errors": errors
        }
```

### Warm Resume Sequence

A warm resume occurs when continuing work from a previous session. The agent must parse progress, load context deltas, and reconstruct the working state.

**Warm Resume Workflow:**

```
1. Load Checkpoint State
   ↓
2. Parse Progress Delta
   ↓
3. Validate State Consistency
   ↓
4. Resume Execution
```

**Implementation:**

```python
class WarmResumeManager:
    """Handle warm resume from checkpoint."""

    def __init__(self, project_path: Path):
        self.project_path = project_path
        self.session_dir = project_path / ".agent-session"

    async def execute_warm_resume(self) -> Dict:
        """Execute warm resume sequence."""
        print("🟢 WARM RESUME: Loading checkpoint state...")

        # Step 1: Load checkpoint state
        state = await self._load_checkpoint_state()

        # Step 2: Parse progress delta
        delta = await self._parse_progress_delta(state)

        # Step 3: Validate consistency
        validation = await self._validate_state_consistency(state)
        if not validation["valid"]:
            return await self._attempt_recovery(validation["errors"])

        # Step 4: Prepare resume context
        resume_context = {
            "status": "resumed",
            "checkpoint": state["current_checkpoint"],
            "features_completed": delta["completed_count"],
            "features_remaining": delta["pending_count"],
            "last_activity": state["last_activity"],
            "ready_for_execution": True
        }

        print(f"✅ Resume complete - {delta['completed_count']}/{state['total_features']} features done")
        return resume_context

    async def _load_checkpoint_state(self) -> Dict:
        """Load all state from checkpoint files."""
        print("  Loading state files...")

        # Load feature list
        feature_list_path = self.session_dir / "feature_list.json"
        feature_list = json.loads(feature_list_path.read_text())

        # Load session context
        context_path = self.session_dir / "session_context.json"
        context = json.loads(context_path.read_text())

        # Load progress history
        progress_path = self.session_dir / "progress.txt"
        progress = progress_path.read_text()

        # Get git status
        git_status = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=self.project_path,
            capture_output=True,
            text=True
        )

        return {
            "feature_list": feature_list,
            "context": context,
            "progress": progress,
            "git_clean": len(git_status.stdout.strip()) == 0,
            "current_checkpoint": context.get("current_checkpoint", 0),
            "total_features": context.get("total_features", 0),
            "last_activity": context.get("last_session_at", context.get("initialized_at"))
        }

    async def _parse_progress_delta(self, state: Dict) -> Dict:
        """Parse what changed since last checkpoint."""
        print("  Parsing progress delta...")

        features = state["feature_list"]["features"]

        completed = [f for f in features if f["status"] == "completed"]
        in_progress = [f for f in features if f["status"] == "in_progress"]
        pending = [f for f in features if f["status"] == "pending"]

        # Parse progress file for recent activity
        progress_lines = state["progress"].splitlines()
        recent_entries = progress_lines[-10:] if len(progress_lines) > 10 else progress_lines

        return {
            "completed_count": len(completed),
            "in_progress_count": len(in_progress),
            "pending_count": len(pending),
            "recent_activity": recent_entries,
            "last_completed_feature": completed[-1]["name"] if completed else None
        }

    async def _validate_state_consistency(self, state: Dict) -> Dict:
        """Validate state files are consistent."""
        print("  Validating state consistency...")

        errors = []

        # Check for orphaned in_progress features (should only be 0 or 1)
        features = state["feature_list"]["features"]
        in_progress = [f for f in features if f["status"] == "in_progress"]

        if len(in_progress) > 1:
            errors.append(f"Multiple features marked in_progress: {[f['name'] for f in in_progress]}")

        # Verify git state is clean (or has expected uncommitted work)
        if not state["git_clean"] and len(in_progress) == 0:
            errors.append("Uncommitted git changes but no feature in progress")

        # Check feature dependencies are satisfied
        completed_ids = {f["id"] for f in features if f["status"] == "completed"}
        for feature in features:
            if feature["status"] == "completed":
                for dep_id in feature.get("dependencies", []):
                    if dep_id not in completed_ids:
                        errors.append(
                            f"Feature {feature['name']} marked complete but dependency {dep_id} not completed"
                        )

        return {
            "valid": len(errors) == 0,
            "errors": errors
        }

    async def _attempt_recovery(self, errors: list) -> Dict:
        """Attempt to recover from state inconsistencies."""
        print("  ⚠️  State inconsistencies detected, attempting recovery...")

        for error in errors:
            print(f"    - {error}")

        # Strategy 1: Rollback to last checkpoint tag
        tags = subprocess.run(
            ["git", "tag", "-l", "checkpoint-*"],
            cwd=self.project_path,
            capture_output=True,
            text=True
        )

        checkpoint_tags = [t for t in tags.stdout.strip().split("\n") if t]

        if checkpoint_tags:
            last_checkpoint = sorted(checkpoint_tags)[-1]
            print(f"  Rolling back to: {last_checkpoint}")

            subprocess.run(
                ["git", "reset", "--hard", last_checkpoint],
                cwd=self.project_path,
                check=True
            )

            return {
                "status": "recovered",
                "action": f"rolled_back_to_{last_checkpoint}",
                "ready_for_execution": True
            }

        return {
            "status": "recovery_failed",
            "errors": errors,
            "ready_for_execution": False
        }
```

### Validation and Error Recovery

Comprehensive validation ensures the session can safely proceed.

```python
class SessionValidator:
    """Validate session state and recover from errors."""

    def __init__(self, project_path: Path):
        self.project_path = project_path
        self.session_dir = project_path / ".agent-session"

    def validate_full_session(self) -> Dict:
        """Run comprehensive validation checks."""
        checks = {
            "state_files": self._validate_state_files(),
            "git_integrity": self._validate_git_integrity(),
            "feature_consistency": self._validate_feature_consistency(),
            "environment": self._validate_environment()
        }

        all_passed = all(check["passed"] for check in checks.values())

        return {
            "valid": all_passed,
            "checks": checks,
            "errors": [
                error
                for check in checks.values()
                for error in check.get("errors", [])
            ]
        }

    def _validate_state_files(self) -> Dict:
        """Validate all state files exist and are valid."""
        errors = []

        # Check existence
        required = ["feature_list.json", "progress.txt", "session_context.json"]
        for filename in required:
            if not (self.session_dir / filename).exists():
                errors.append(f"Missing {filename}")

        # Validate JSON
        for json_file in ["feature_list.json", "session_context.json"]:
            try:
                json.loads((self.session_dir / json_file).read_text())
            except Exception as e:
                errors.append(f"Invalid JSON in {json_file}: {e}")

        return {"passed": len(errors) == 0, "errors": errors}

    def _validate_git_integrity(self) -> Dict:
        """Validate git repository integrity."""
        errors = []

        try:
            # Check git fsck
            subprocess.run(
                ["git", "fsck"],
                cwd=self.project_path,
                capture_output=True,
                check=True
            )
        except subprocess.CalledProcessError:
            errors.append("Git repository corruption detected")

        return {"passed": len(errors) == 0, "errors": errors}

    def _validate_feature_consistency(self) -> Dict:
        """Validate feature dependencies and status."""
        errors = []

        feature_list = json.loads(
            (self.session_dir / "feature_list.json").read_text()
        )

        completed_ids = {
            f["id"] for f in feature_list["features"]
            if f["status"] == "completed"
        }

        for feature in feature_list["features"]:
            # Check dependencies
            for dep_id in feature.get("dependencies", []):
                if dep_id not in [f["id"] for f in feature_list["features"]]:
                    errors.append(f"Feature {feature['name']} references unknown dependency {dep_id}")

        return {"passed": len(errors) == 0, "errors": errors}

    def _validate_environment(self) -> Dict:
        """Validate environment is ready."""
        errors = []

        # Check Python
        try:
            subprocess.run(["python", "--version"], check=True, capture_output=True)
        except Exception:
            errors.append("Python not available")

        # Check git
        try:
            subprocess.run(["git", "--version"], check=True, capture_output=True)
        except Exception:
            errors.append("Git not available")

        return {"passed": len(errors) == 0, "errors": errors}
```

---

## Browser Automation Testing

Browser automation provides end-to-end validation that features actually work as intended. Integrating Puppeteer MCP enables long-running agents to test web applications, capture screenshots, and detect regressions.

### Puppeteer MCP Integration

Puppeteer MCP (Model Context Protocol) allows Claude to control a headless Chrome browser for testing web applications.

**Setup:**

```json
{
  "mcpServers": {
    "puppeteer": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-puppeteer"]
    }
  }
}
```

### Test Execution as Checkpoint Validation

Each feature checkpoint should include automated browser tests to verify functionality.

```python
import asyncio
import json
from pathlib import Path
from typing import Dict, List
from datetime import datetime


class BrowserTestHarness:
    """Execute browser-based end-to-end tests for feature validation."""

    def __init__(self, project_path: Path):
        self.project_path = project_path
        self.test_results_dir = project_path / ".agent-session" / "artifacts" / "test_results"
        self.screenshots_dir = project_path / ".agent-session" / "artifacts" / "screenshots"
        self.test_results_dir.mkdir(parents=True, exist_ok=True)
        self.screenshots_dir.mkdir(parents=True, exist_ok=True)

    async def validate_feature_e2e(
        self,
        feature_id: str,
        feature_name: str,
        test_scenarios: List[Dict]
    ) -> Dict:
        """Run end-to-end tests for a feature using browser automation."""
        print(f"🧪 Running E2E tests for: {feature_name}")

        results = []
        all_passed = True

        for scenario in test_scenarios:
            print(f"  Testing: {scenario['name']}")

            result = await self._execute_test_scenario(
                feature_id,
                scenario
            )

            results.append(result)

            if not result["passed"]:
                all_passed = False
                print(f"    ✗ FAILED: {result['error']}")
            else:
                print(f"    ✓ PASSED")

        # Save test results
        test_report = {
            "feature_id": feature_id,
            "feature_name": feature_name,
            "timestamp": datetime.utcnow().isoformat(),
            "all_passed": all_passed,
            "scenarios": results
        }

        report_path = self.test_results_dir / f"{feature_id}_e2e_results.json"
        report_path.write_text(json.dumps(test_report, indent=2))

        return {
            "passed": all_passed,
            "total_scenarios": len(test_scenarios),
            "passed_scenarios": len([r for r in results if r["passed"]]),
            "report_path": str(report_path)
        }

    async def _execute_test_scenario(
        self,
        feature_id: str,
        scenario: Dict
    ) -> Dict:
        """Execute a single test scenario."""
        try:
            # In production, this would use Puppeteer MCP to:
            # 1. Navigate to URL
            # 2. Perform interactions (click, type, etc.)
            # 3. Assert expected results
            # 4. Capture screenshot

            # Example pseudo-code for Puppeteer MCP integration:
            # await puppeteer.navigate(scenario["url"])
            # for action in scenario["actions"]:
            #     await puppeteer.execute_action(action)
            # screenshot = await puppeteer.screenshot()

            # For this example, we simulate test execution
            scenario_passed = scenario.get("expected_result", True)

            if scenario.get("capture_screenshot", False):
                screenshot_path = await self._capture_screenshot(
                    feature_id,
                    scenario["name"]
                )
            else:
                screenshot_path = None

            return {
                "name": scenario["name"],
                "passed": scenario_passed,
                "screenshot": screenshot_path,
                "duration_ms": 0  # Would be actual timing
            }

        except Exception as e:
            return {
                "name": scenario["name"],
                "passed": False,
                "error": str(e),
                "screenshot": None
            }

    async def _capture_screenshot(
        self,
        feature_id: str,
        scenario_name: str
    ) -> str:
        """Capture screenshot during test execution."""
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        screenshot_name = f"{feature_id}_{scenario_name}_{timestamp}.png"
        screenshot_path = self.screenshots_dir / screenshot_name

        # In production, this would use Puppeteer MCP:
        # screenshot_data = await puppeteer.screenshot()
        # screenshot_path.write_bytes(screenshot_data)

        # For example, create placeholder
        screenshot_path.write_text("Screenshot placeholder")

        return str(screenshot_path)

    async def run_visual_regression_test(
        self,
        feature_id: str,
        baseline_screenshot: Path,
        current_screenshot: Path
    ) -> Dict:
        """Compare screenshots for visual regression."""
        # In production, would use image comparison library
        # like pixelmatch or resemblejs

        # Pseudo-code:
        # diff = await compare_images(baseline_screenshot, current_screenshot)
        # return {"match": diff < threshold, "diff_percentage": diff}

        return {
            "match": True,
            "diff_percentage": 0.0,
            "baseline": str(baseline_screenshot),
            "current": str(current_screenshot)
        }

    def generate_test_report_html(self) -> Path:
        """Generate HTML report from test results."""
        results = []
        for result_file in self.test_results_dir.glob("*_e2e_results.json"):
            results.append(json.loads(result_file.read_text()))

        html = f"""
<!DOCTYPE html>
<html>
<head>
    <title>E2E Test Report</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; }}
        .passed {{ color: green; }}
        .failed {{ color: red; }}
        .scenario {{ margin: 10px 0; padding: 10px; border: 1px solid #ddd; }}
    </style>
</head>
<body>
    <h1>End-to-End Test Report</h1>
    <p>Generated: {datetime.utcnow().isoformat()}</p>

    {''.join(self._format_feature_result(r) for r in results)}
</body>
</html>
"""

        report_path = self.test_results_dir / "test_report.html"
        report_path.write_text(html)
        return report_path

    def _format_feature_result(self, result: Dict) -> str:
        """Format single feature result as HTML."""
        status_class = "passed" if result["all_passed"] else "failed"
        status_text = "PASSED" if result["all_passed"] else "FAILED"

        scenarios_html = ''.join(
            f'<div class="scenario {("passed" if s["passed"] else "failed")}">'
            f'{s["name"]}: {("✓" if s["passed"] else "✗")}</div>'
            for s in result["scenarios"]
        )

        return f"""
<div class="feature">
    <h2>{result["feature_name"]} <span class="{status_class}">[{status_text}]</span></h2>
    {scenarios_html}
</div>
"""
```

### Screenshot Capture and Visual Regression

Visual regression testing ensures UI changes don't introduce unintended visual bugs.

```python
class VisualRegressionTestManager:
    """Manage visual regression testing across checkpoints."""

    def __init__(self, project_path: Path):
        self.project_path = project_path
        self.baseline_dir = project_path / ".agent-session" / "artifacts" / "baselines"
        self.screenshots_dir = project_path / ".agent-session" / "artifacts" / "screenshots"
        self.baseline_dir.mkdir(parents=True, exist_ok=True)

    async def establish_baseline(self, feature_id: str, pages: List[str]):
        """Capture baseline screenshots for a feature."""
        print(f"📸 Establishing visual baseline for {feature_id}")

        for page in pages:
            screenshot_path = self.baseline_dir / f"{feature_id}_{page}_baseline.png"
            # Capture screenshot via Puppeteer MCP
            print(f"  Captured baseline: {page}")

    async def check_visual_regression(self, feature_id: str, pages: List[str]) -> bool:
        """Check for visual regressions against baseline."""
        print(f"🔍 Checking visual regression for {feature_id}")

        regressions = []

        for page in pages:
            baseline = self.baseline_dir / f"{feature_id}_{page}_baseline.png"
            current = self.screenshots_dir / f"{feature_id}_{page}_current.png"

            if baseline.exists():
                # Compare images
                diff_percentage = 0.0  # Would use actual image comparison

                if diff_percentage > 1.0:  # More than 1% difference
                    regressions.append(page)
                    print(f"  ⚠️  Regression detected: {page} ({diff_percentage}% diff)")

        return len(regressions) == 0
```

---

## Failure Mode Prevention

Long-running agents face three critical failure modes: premature completion, buggy handoffs, and state corruption. Each requires specific prevention strategies.

### Premature Completion Detection

Agents often declare victory before finishing all work. Prevention requires validation gates that block completion until all criteria are met.

**Implementation:**

```python
class CompletionValidator:
    """Prevent premature completion with validation gates."""

    def __init__(self, project_path: Path):
        self.project_path = project_path
        self.session_dir = project_path / ".agent-session"

    def can_mark_complete(self, feature_id: str) -> Dict:
        """Validate if a feature can be marked complete."""
        feature_list = json.loads(
            (self.session_dir / "feature_list.json").read_text()
        )

        feature = next(
            (f for f in feature_list["features"] if f["id"] == feature_id),
            None
        )

        if not feature:
            return {"allowed": False, "reason": "Feature not found"}

        # Validation gates
        gates = [
            self._check_completion_criteria(feature),
            self._check_tests_passing(feature),
            self._check_code_quality(feature),
            self._check_documentation(feature)
        ]

        failed_gates = [g for g in gates if not g["passed"]]

        return {
            "allowed": len(failed_gates) == 0,
            "gates_passed": len([g for g in gates if g["passed"]]),
            "gates_total": len(gates),
            "failed_gates": failed_gates
        }

    def _check_completion_criteria(self, feature: Dict) -> Dict:
        """Verify all completion criteria are met."""
        criteria = feature.get("completion_criteria", [])

        if len(criteria) == 0:
            return {
                "name": "completion_criteria",
                "passed": False,
                "reason": "No completion criteria defined"
            }

        # In production, would actually verify each criterion
        # For now, assume they need manual verification
        return {
            "name": "completion_criteria",
            "passed": True,
            "criteria_count": len(criteria)
        }

    def _check_tests_passing(self, feature: Dict) -> Dict:
        """Verify tests are passing."""
        test_results_dir = self.session_dir / "artifacts" / "test_results"
        test_result_file = test_results_dir / f"{feature['id']}_e2e_results.json"

        if not test_result_file.exists():
            return {
                "name": "tests_passing",
                "passed": False,
                "reason": "No test results found"
            }

        results = json.loads(test_result_file.read_text())

        return {
            "name": "tests_passing",
            "passed": results.get("all_passed", False),
            "scenarios": results.get("total_scenarios", 0)
        }

    def _check_code_quality(self, feature: Dict) -> Dict:
        """Verify code quality standards."""
        # In production, would run linters, type checkers, etc.
        return {
            "name": "code_quality",
            "passed": True
        }

    def _check_documentation(self, feature: Dict) -> Dict:
        """Verify documentation exists."""
        # Check if feature has description and criteria
        has_description = len(feature.get("description", "")) > 0
        has_criteria = len(feature.get("completion_criteria", [])) > 0

        return {
            "name": "documentation",
            "passed": has_description and has_criteria
        }

    def validate_project_completion(self) -> Dict:
        """Validate entire project can be marked complete."""
        feature_list = json.loads(
            (self.session_dir / "feature_list.json").read_text()
        )

        features = feature_list["features"]
        incomplete = [f for f in features if f["status"] != "completed"]

        if len(incomplete) > 0:
            return {
                "complete": False,
                "reason": f"{len(incomplete)} features not completed",
                "incomplete_features": [f["name"] for f in incomplete]
            }

        return {
            "complete": True,
            "total_features": len(features),
            "all_tests_passed": True
        }
```

### Buggy Handoff Prevention

Handoffs between sessions must be validated to prevent corrupted or inconsistent state.

```python
from pydantic import BaseModel, validator, Field
from typing import List, Optional


class FeatureHandoff(BaseModel):
    """Validated feature structure for handoffs."""
    id: str = Field(..., pattern=r"^feat-\d{3}$")
    name: str = Field(..., min_length=1, max_length=200)
    description: str = Field(..., min_length=10)
    status: str = Field(..., pattern=r"^(pending|in_progress|completed)$")
    dependencies: List[str] = []
    completion_criteria: List[str] = Field(..., min_items=1)
    started_at: Optional[str] = None
    completed_at: Optional[str] = None

    @validator("completed_at")
    def validate_completed_at(cls, v, values):
        """Ensure completed_at set only if status is completed."""
        if values.get("status") == "completed" and not v:
            raise ValueError("completed_at required when status is completed")
        if values.get("status") != "completed" and v:
            raise ValueError("completed_at should be None unless status is completed")
        return v


class HandoffValidator:
    """Validate handoffs between agent sessions."""

    def __init__(self, project_path: Path):
        self.project_path = project_path
        self.session_dir = project_path / ".agent-session"

    def validate_handoff(self) -> Dict:
        """Validate session state before handoff."""
        errors = []

        # Load and validate feature list
        try:
            feature_list = json.loads(
                (self.session_dir / "feature_list.json").read_text()
            )

            # Validate each feature with Pydantic
            for feature_data in feature_list["features"]:
                try:
                    FeatureHandoff(**feature_data)
                except Exception as e:
                    errors.append(f"Invalid feature {feature_data.get('id', 'unknown')}: {e}")

        except Exception as e:
            errors.append(f"Failed to load feature list: {e}")

        # Validate progress file
        progress_path = self.session_dir / "progress.txt"
        if not progress_path.exists():
            errors.append("Missing progress.txt")
        else:
            # Verify progress file has recent entry
            lines = progress_path.read_text().splitlines()
            if len(lines) == 0:
                errors.append("progress.txt is empty")

        # Validate git state
        git_status = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=self.project_path,
            capture_output=True,
            text=True
        )

        # Check for in_progress features vs uncommitted changes
        feature_list = json.loads(
            (self.session_dir / "feature_list.json").read_text()
        )
        in_progress = [
            f for f in feature_list["features"]
            if f["status"] == "in_progress"
        ]

        has_uncommitted = len(git_status.stdout.strip()) > 0

        if len(in_progress) > 0 and not has_uncommitted:
            errors.append("Feature in_progress but no uncommitted changes")

        if len(in_progress) == 0 and has_uncommitted:
            errors.append("Uncommitted changes but no feature in_progress")

        return {
            "valid": len(errors) == 0,
            "errors": errors
        }

    def create_handoff_snapshot(self) -> Path:
        """Create immutable snapshot of session state for handoff."""
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        snapshot_dir = self.session_dir / "checkpoints" / f"handoff_{timestamp}"
        snapshot_dir.mkdir(parents=True, exist_ok=True)

        # Copy state files to snapshot
        import shutil
        for state_file in ["feature_list.json", "progress.txt", "session_context.json"]:
            src = self.session_dir / state_file
            dst = snapshot_dir / state_file
            shutil.copy(src, dst)

        # Record git commit hash
        commit_hash = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=self.project_path,
            capture_output=True,
            text=True,
            check=True
        ).stdout.strip()

        snapshot_meta = {
            "timestamp": timestamp,
            "git_commit": commit_hash,
            "snapshot_dir": str(snapshot_dir)
        }

        (snapshot_dir / "snapshot_meta.json").write_text(
            json.dumps(snapshot_meta, indent=2)
        )

        return snapshot_dir
```

### State Corruption Recovery

Protect against file corruption with atomic writes and corruption detection.

```python
import hashlib
import shutil
from typing import Any


class StateFileManager:
    """Manage state files with corruption detection and recovery."""

    def __init__(self, session_dir: Path):
        self.session_dir = session_dir
        self.backup_dir = session_dir / "backups"
        self.backup_dir.mkdir(parents=True, exist_ok=True)

    def atomic_write(self, filename: str, content: str):
        """Write file atomically with backup."""
        file_path = self.session_dir / filename

        # Create backup if file exists
        if file_path.exists():
            backup_path = self.backup_dir / f"{filename}.backup"
            shutil.copy(file_path, backup_path)

        # Write to temp file
        temp_path = file_path.with_suffix(".tmp")
        temp_path.write_text(content)

        # Calculate checksum
        checksum = hashlib.sha256(content.encode()).hexdigest()
        checksum_path = file_path.with_suffix(".sha256")
        checksum_path.write_text(checksum)

        # Atomic rename
        temp_path.replace(file_path)

        print(f"✓ Wrote {filename} (checksum: {checksum[:8]})")

    def read_with_verification(self, filename: str) -> str:
        """Read file and verify integrity."""
        file_path = self.session_dir / filename
        checksum_path = file_path.with_suffix(".sha256")

        if not file_path.exists():
            raise FileNotFoundError(f"{filename} not found")

        content = file_path.read_text()

        # Verify checksum if exists
        if checksum_path.exists():
            expected_checksum = checksum_path.read_text().strip()
            actual_checksum = hashlib.sha256(content.encode()).hexdigest()

            if actual_checksum != expected_checksum:
                print(f"⚠️  Checksum mismatch for {filename}, attempting recovery...")
                return self._recover_from_backup(filename)

        return content

    def _recover_from_backup(self, filename: str) -> str:
        """Recover file from backup."""
        backup_path = self.backup_dir / f"{filename}.backup"

        if not backup_path.exists():
            raise RuntimeError(f"Corruption detected in {filename} and no backup available")

        print(f"  Restoring {filename} from backup...")

        # Restore backup
        file_path = self.session_dir / filename
        shutil.copy(backup_path, file_path)

        # Recalculate checksum
        content = file_path.read_text()
        checksum = hashlib.sha256(content.encode()).hexdigest()
        checksum_path = file_path.with_suffix(".sha256")
        checksum_path.write_text(checksum)

        return content

    def detect_corruption(self) -> Dict:
        """Detect corruption in all state files."""
        state_files = ["feature_list.json", "progress.txt", "session_context.json"]
        corrupted = []

        for filename in state_files:
            file_path = self.session_dir / filename
            checksum_path = file_path.with_suffix(".sha256")

            if not file_path.exists():
                corrupted.append({"file": filename, "reason": "missing"})
                continue

            if checksum_path.exists():
                content = file_path.read_text()
                expected = checksum_path.read_text().strip()
                actual = hashlib.sha256(content.encode()).hexdigest()

                if actual != expected:
                    corrupted.append({
                        "file": filename,
                        "reason": "checksum_mismatch",
                        "expected": expected[:8],
                        "actual": actual[:8]
                    })

        return {
            "clean": len(corrupted) == 0,
            "corrupted_files": corrupted
        }

    def create_checkpoint_backup(self, checkpoint_id: str):
        """Create full backup at checkpoint."""
        checkpoint_backup = self.backup_dir / f"checkpoint_{checkpoint_id}"
        checkpoint_backup.mkdir(exist_ok=True)

        state_files = ["feature_list.json", "progress.txt", "session_context.json"]

        for filename in state_files:
            src = self.session_dir / filename
            if src.exists():
                dst = checkpoint_backup / filename
                shutil.copy(src, dst)

        print(f"✓ Created checkpoint backup: {checkpoint_id}")
```

---

## Production Implementation Patterns

Deploying long-running agents to production requires careful architecture, monitoring, and security considerations.

### Deployment Architecture

**Containerized Agent Deployment:**

```yaml
# docker-compose.yml
version: '3.8'

services:
  agent-harness:
    image: long-running-agent:latest
    volumes:
      - ./projects:/workspace/projects
      - ./session-state:/workspace/.agent-sessions
    environment:
      - ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}
      - SESSION_PERSISTENCE=enabled
      - CHECKPOINT_FREQUENCY=per_feature
    restart: unless-stopped

  state-storage:
    image: postgres:15
    volumes:
      - pgdata:/var/lib/postgresql/data
    environment:
      - POSTGRES_DB=agent_state
      - POSTGRES_USER=agent
      - POSTGRES_PASSWORD=${DB_PASSWORD}

  monitoring:
    image: grafana/grafana:latest
    ports:
      - "3000:3000"
    volumes:
      - ./monitoring:/etc/grafana/provisioning

volumes:
  pgdata:
```

**Kubernetes Deployment:**

For high-availability production deployments:

```yaml
# agent-deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: long-running-agent
spec:
  replicas: 1  # Single instance for state consistency
  selector:
    matchLabels:
      app: long-running-agent
  template:
    metadata:
      labels:
        app: long-running-agent
    spec:
      containers:
      - name: agent
        image: long-running-agent:latest
        volumeMounts:
        - name: session-state
          mountPath: /workspace/.agent-sessions
        - name: project-data
          mountPath: /workspace/projects
      volumes:
      - name: session-state
        persistentVolumeClaim:
          claimName: session-state-pvc
      - name: project-data
        persistentVolumeClaim:
          claimName: project-data-pvc
```

### Scaling Considerations

**Horizontal Scaling Strategy:**

Long-running agents don't horizontally scale like stateless services. Instead:

1. **Project-Level Parallelism:** Run separate agent instances per project
2. **Feature-Level Parallelism:** Use worker queue for independent features
3. **Resource Isolation:** Allocate dedicated compute per long-running task

**Vertical Scaling:**

```python
class ResourceAllocator:
    """Allocate resources based on project complexity."""

    def calculate_resources(self, feature_count: int) -> Dict:
        """Calculate required CPU/memory."""
        base_cpu = 1.0
        base_memory_gb = 2.0

        # Scale with feature count
        cpu_cores = base_cpu + (feature_count * 0.1)
        memory_gb = base_memory_gb + (feature_count * 0.2)

        return {
            "cpu_cores": min(cpu_cores, 8.0),
            "memory_gb": min(memory_gb, 32.0),
            "disk_gb": 10 + (feature_count * 1.0)
        }
```

### Monitoring and Observability Integration

**OpenTelemetry Integration:**

```python
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

tracer_provider = TracerProvider()
tracer_provider.add_span_processor(
    BatchSpanProcessor(OTLPSpanExporter())
)
trace.set_tracer_provider(tracer_provider)
tracer = trace.get_tracer(__name__)


class MonitoredCodingAgent(CodingAgent):
    """Coding agent with observability."""

    async def execute_session(self) -> Dict:
        """Execute session with tracing."""
        with tracer.start_as_current_span("agent.session.execute") as span:
            span.set_attribute("project.path", str(self.project_path))

            result = await super().execute_session()

            span.set_attribute("session.status", result["status"])
            span.set_attribute("features.remaining", result.get("remaining", 0))

            return result
```

### Cost Optimization Strategies

**Token Usage Optimization:**

```python
class CostOptimizer:
    """Optimize LLM API costs for long-running agents."""

    def __init__(self):
        self.context_cache = {}

    def minimize_context_reload(self, feature_id: str) -> str:
        """Use cached context to reduce token usage."""
        # Only load delta since last checkpoint
        if feature_id in self.context_cache:
            return self.context_cache[feature_id]

        # Load full context and cache
        context = self._load_full_context()
        self.context_cache[feature_id] = context
        return context

    def use_prompt_caching(self, system_prompt: str) -> Dict:
        """Leverage Anthropic's prompt caching."""
        # System prompt cached across requests
        return {
            "system": [
                {
                    "type": "text",
                    "text": system_prompt,
                    "cache_control": {"type": "ephemeral"}
                }
            ]
        }
```

### Security Considerations for Session State

**Encryption at Rest:**

```python
from cryptography.fernet import Fernet


class EncryptedStateManager:
    """Encrypt sensitive session state."""

    def __init__(self, encryption_key: bytes):
        self.cipher = Fernet(encryption_key)

    def write_encrypted_state(self, filename: str, data: str):
        """Write encrypted state file."""
        encrypted = self.cipher.encrypt(data.encode())
        Path(filename).write_bytes(encrypted)

    def read_encrypted_state(self, filename: str) -> str:
        """Read and decrypt state file."""
        encrypted = Path(filename).read_bytes()
        decrypted = self.cipher.decrypt(encrypted)
        return decrypted.decode()
```

**Access Control:**

- Store session state in secure storage with IAM policies
- Use temporary credentials with least-privilege access
- Audit all state file access via CloudTrail or equivalent
- Implement state file signing to detect tampering

---

## Integration with Framework

The long-running agent harness integrates with other framework patterns to create comprehensive production systems.

### Relationship to Memory Architecture

Session state files act as a specialized memory type:

**Memory Type Mapping:**

| Memory Type | Session State Equivalent | Purpose |
|------------|-------------------------|---------|
| Episodic Memory | `progress.txt` | Linear history of actions taken |
| Semantic Memory | `feature_list.json` | Structured knowledge of what to do |
| Procedural Memory | Git commits | How work was completed |
| Working Memory | Current session context | Active task state |
| **Session Memory** | **All state files** | **Durable cross-session memory** |

**Integration Example:**

```python
from memory_architecture import EpisodicMemory, SemanticMemory


class HybridMemoryAgent:
    """Agent combining session state with memory architecture."""

    def __init__(self, project_path: Path):
        self.project_path = project_path

        # Session state (durable)
        self.session_dir = project_path / ".agent-session"

        # Memory layers (ephemeral)
        self.episodic = EpisodicMemory()
        self.semantic = SemanticMemory()

    async def execute_with_memory(self):
        """Execute using both session state and memory layers."""
        # Load durable session state
        feature_list = self._load_feature_list()

        # Populate semantic memory with features
        for feature in feature_list.features:
            self.semantic.store({
                "type": "feature",
                "content": feature.description,
                "metadata": {"feature_id": feature.id}
            })

        # Execute and track in episodic memory
        result = await self._execute_feature(feature_list.features[0])

        self.episodic.append({
            "action": "feature_completed",
            "feature_id": feature.id,
            "timestamp": datetime.utcnow().isoformat()
        })

        # Persist to session state
        self._update_feature_status(feature.id, "completed")
```

See [Memory_Architecture_Guide.md](Memory_Architecture_Guide.md) for complete memory patterns.

### Integration with Multi-Agent Orchestration

Two-phase architecture is an orchestration pattern for durable workflows:

**Orchestration Comparison:**

| Pattern | Use Case | Session Persistence |
|---------|----------|-------------------|
| Sequential | Chain of dependent tasks | No |
| Parallel | Independent concurrent tasks | No |
| Hierarchical | Manager → Worker delegation | Partial |
| **Two-Phase** | **Long-running incremental work** | **Yes** |

**Combined Example:**

```python
from multi_agent_orchestration import OrchestratorAgent


class DurableOrchestrator(OrchestratorAgent):
    """Orchestrator with session persistence."""

    def __init__(self, project_path: Path):
        super().__init__()
        self.harness = LongRunningHarness(project_path)

    async def orchestrate_long_running_task(self, requirements: str):
        """Orchestrate with checkpointing."""
        # Phase 1: Initialize (orchestrator delegates to initializer)
        init_result = await self.delegate_to_agent(
            "initializer",
            {"action": "initialize", "requirements": requirements}
        )

        # Phase 2: Execute features (orchestrator delegates to coding agent)
        while not self.harness.is_complete():
            next_feature = self.harness.get_next_feature()

            await self.delegate_to_agent(
                "coding",
                {"action": "implement", "feature": next_feature}
            )

            # Checkpoint after each feature
            await self.harness.checkpoint()
```

See [Multi_Agent_Orchestration_Guide.md](Multi_Agent_Orchestration_Guide.md) for orchestration patterns.

### Integration with Production Operations

Long-running harness complements durable execution frameworks:

**Temporal Integration:**

```python
from temporalio import workflow
from datetime import timedelta


@workflow.defn
class LongRunningAgentWorkflow:
    """Temporal workflow for durable agent execution."""

    @workflow.run
    async def run(self, project_path: str, requirements: str) -> dict:
        """Execute long-running agent with Temporal durability."""
        # Phase 1: Initialize (durable)
        init_result = await workflow.execute_activity(
            initialize_agent_session,
            args=[project_path, requirements],
            start_to_close_timeout=timedelta(minutes=10)
        )

        # Phase 2: Execute features (each feature is durable activity)
        feature_count = init_result["feature_count"]

        for i in range(feature_count):
            feature_result = await workflow.execute_activity(
                execute_next_feature,
                args=[project_path],
                start_to_close_timeout=timedelta(hours=1),
                retry_policy={"maximum_attempts": 3}
            )

            if feature_result["status"] == "failed":
                # Temporal handles retry automatically
                workflow.logger.warning(f"Feature {i} failed, retrying...")

        return {"status": "completed", "features": feature_count}
```

**Benefits of Combining:**

- **Session state** provides human-readable progress tracking
- **Temporal** provides infrastructure-level durability and retry
- **Git** provides rollback capability
- Together: Complete durability at multiple layers

See [Production_Operations_Guide.md](Production_Operations_Guide.md) for deployment patterns.

---

## Real-World Examples

### Example 1: Multi-Day Web Application Development

**Scenario:** Build a full-stack task management application with 15 features over 3 days.

**Day 1: Initialization and Core Features**

```python
# Initialize project
initializer = InitializerAgent(Path("./task-manager-app"))
await initializer.initialize("""
Build a task management web application with:
- User authentication
- Task CRUD operations
- Task sharing between users
- Real-time notifications
- Mobile-responsive UI
""")

# Coding agent executes first session (4 hours)
coding_agent = CodingAgent(Path("./task-manager-app"))

# Session 1: User authentication
result1 = await coding_agent.execute_session()
# Output: Feature "User Authentication" completed, checkpoint created

# Session 2: Task CRUD
result2 = await coding_agent.execute_session()
# Output: Feature "Task CRUD Operations" completed, checkpoint created
```

**Day 2: Advanced Features**

```python
# Resume from checkpoint (agent loads previous state)
coding_agent = CodingAgent(Path("./task-manager-app"))

# Session 3: Task sharing
result3 = await coding_agent.execute_session()
# Output: Feature "Task Sharing" completed

# Session 4: Notifications
result4 = await coding_agent.execute_session()
# Output: Feature "Real-time Notifications" completed
```

**Day 3: Polish and Completion**

```python
# Final sessions
result5 = await coding_agent.execute_session()  # Mobile UI
result6 = await coding_agent.execute_session()  # Final polish

# Validation
validator = CompletionValidator(Path("./task-manager-app"))
completion_check = validator.validate_project_completion()

if completion_check["complete"]:
    print("✅ Project complete! All 15 features implemented.")
```

**Actual Progress Log:**

```
[2025-11-24T09:00:00Z] STATUS: Project initialized
[2025-11-24T09:00:00Z] CHECKPOINT: 0/15 features complete
[2025-11-24T10:30:00Z] FEATURE: User Authentication - Completed
[2025-11-24T10:30:00Z] CHECKPOINT: 1/15 features complete (6.7%)
[2025-11-24T13:00:00Z] FEATURE: Task CRUD Operations - Completed
[2025-11-24T13:00:00Z] CHECKPOINT: 2/15 features complete (13.3%)
...
[2025-11-26T16:00:00Z] FEATURE: Final UI Polish - Completed
[2025-11-26T16:00:00Z] CHECKPOINT: 15/15 features complete (100%)
[2025-11-26T16:00:00Z] STATUS: PROJECT COMPLETED
```

### Example 2: Long-Running Research Task

**Scenario:** Conduct comprehensive market research across 20 companies over 2 weeks.

```python
# Initialize research project
initializer = InitializerAgent(Path("./market-research"))
await initializer.initialize("""
Comprehensive market research for SaaS pricing:
- Analyze 20 competitor companies
- Extract pricing tiers, features, and positioning
- Identify market gaps and opportunities
- Generate strategic recommendations
""")

# Research features decomposed to:
# - Company analysis (20 features, one per company)
# - Cross-company analysis (1 feature)
# - Gap analysis (1 feature)
# - Recommendations (1 feature)

# Week 1: Company research (10 companies)
for i in range(10):
    result = await coding_agent.execute_session()
    # Each session analyzes one company

# Week 2: Remaining companies and synthesis
for i in range(10):
    result = await coding_agent.execute_session()

# Final synthesis
await coding_agent.execute_session()  # Cross-company analysis
await coding_agent.execute_session()  # Gap analysis
await coding_agent.execute_session()  # Recommendations

# Output: Comprehensive 50-page market research report
```

### Example 3: Incremental System Migration

**Scenario:** Migrate legacy monolith to microservices, one module at a time.

```python
# Initialize migration project
initializer = InitializerAgent(Path("./system-migration"))
await initializer.initialize("""
Migrate legacy monolith to microservices:
- Extract user service
- Extract product catalog service
- Extract order processing service
- Extract payment service
- Update API gateway
- Migrate database schemas
- Deploy to Kubernetes
""")

# Month 1: First service
result1 = await coding_agent.execute_session()  # Extract user service
test_result = await browser_test_harness.validate_feature_e2e(
    "feat-001",
    "User Service",
    test_scenarios=[...]
)

# Checkpoint - deploy to staging
git_manager.create_checkpoint("feat-001", "User Service", "Deployed to staging")

# Month 2-4: Remaining services (incremental rollout)
# Each service gets its own checkpoint
# Rollback capability if migration causes issues

# Final validation
validator.validate_project_completion()
```

---

## Best Practices & Anti-Patterns

### Best Practices

**1. Checkpoint Frequently**

Create checkpoints after each meaningful unit of work:

```python
# Good: Checkpoint per feature
await implement_feature("User Authentication")
await checkpoint("feat-001-user-auth")

await implement_feature("Task CRUD")
await checkpoint("feat-002-task-crud")

# Bad: Single checkpoint at end
await implement_all_features()
await checkpoint("all-done")  # Can't rollback to intermediate states
```

**2. Human-Readable State Design**

Make state files readable by humans, not just machines:

```python
# Good: Clear progress log
[2025-11-26T10:00:00Z] FEATURE: User Authentication - Started
[2025-11-26T11:30:00Z] FEATURE: User Authentication - Completed
[2025-11-26T11:30:00Z] CHECKPOINT: 1/15 features complete (6.7%)

# Bad: Opaque binary logs
b'\x00\x01\x02\xfe\xff...'  # Impossible to debug
```

**3. Test Before Checkpoint**

Always validate before committing:

```python
# Good: Test-driven checkpointing
async def complete_feature(feature_id: str):
    await implement_feature(feature_id)
    test_result = await run_tests(feature_id)

    if test_result["passed"]:
        await mark_complete(feature_id)
        await checkpoint(feature_id)
    else:
        await rollback()

# Bad: Checkpoint without validation
await implement_feature(feature_id)
await checkpoint(feature_id)  # Might checkpoint broken code
```

**4. Atomic State Updates**

Use atomic file operations to prevent corruption:

```python
# Good: Atomic write pattern
def save_state(data: dict):
    temp_path = state_file.with_suffix(".tmp")
    temp_path.write_text(json.dumps(data))
    temp_path.replace(state_file)  # Atomic on most filesystems

# Bad: Direct write (can corrupt on crash)
state_file.write_text(json.dumps(data))  # Not atomic
```

**5. Comprehensive Completion Criteria**

Define specific, measurable criteria:

```python
# Good: Specific criteria
{
    "completion_criteria": [
        "Users can register with email/password",
        "Password validation enforces 8+ characters",
        "Email verification sends confirmation email",
        "All auth tests pass (10/10)",
        "API endpoints documented in OpenAPI"
    ]
}

# Bad: Vague criteria
{
    "completion_criteria": ["Auth works"]  # Too vague
}
```

### Anti-Patterns

**1. Checkpointing Too Infrequently**

```python
# Anti-pattern: One checkpoint for entire project
async def build_entire_app():
    for feature in all_features:
        await implement(feature)  # No checkpoints
    await checkpoint("done")  # Can't resume mid-project

# Correct: Checkpoint per feature
async def build_app_incrementally():
    for feature in all_features:
        await implement(feature)
        await checkpoint(feature.id)  # Resume capability
```

**2. Memory-Only State**

```python
# Anti-pattern: In-memory state only
class Agent:
    def __init__(self):
        self.completed_features = []  # Lost on restart

# Correct: File-based state
class Agent:
    def __init__(self, session_dir: Path):
        self.state_file = session_dir / "state.json"
        self.completed_features = self._load_state()  # Persists across restarts
```

**3. No Validation Gates**

```python
# Anti-pattern: Mark complete without validation
async def finish_feature(feature_id: str):
    mark_complete(feature_id)  # No checks

# Correct: Validation before completion
async def finish_feature(feature_id: str):
    validation = validate_completion(feature_id)
    if validation["allowed"]:
        mark_complete(feature_id)
    else:
        raise Exception(f"Validation failed: {validation['failed_gates']}")
```

**4. Ignoring Dependencies**

```python
# Anti-pattern: Implement features out of order
async def implement_any_pending():
    feature = get_random_pending_feature()  # Ignores dependencies
    await implement(feature)

# Correct: Respect dependencies
async def implement_next_ready():
    feature = get_next_feature_with_deps_met()  # Only features with satisfied deps
    await implement(feature)
```

**5. No Rollback Plan**

```python
# Anti-pattern: No rollback capability
async def deploy_feature():
    await implement()
    await deploy()  # If this fails, can't undo

# Correct: Git-based rollback
async def deploy_feature():
    checkpoint_before = get_current_commit()
    try:
        await implement()
        await deploy()
    except Exception:
        await rollback_to_commit(checkpoint_before)
```

---

## Troubleshooting Guide

### Common Issues and Solutions

**Issue 1: Agent Marks Project Complete Prematurely**

**Symptoms:**
- Agent declares "done" with features still pending
- Progress shows <100% but agent stops

**Solution:**

```python
# Add completion validation
validator = CompletionValidator(project_path)
result = validator.validate_project_completion()

if not result["complete"]:
    print(f"❌ Cannot complete: {result['incomplete_features']}")
    # Force agent to continue with next feature
    next_feature = get_next_pending_feature()
```

**Issue 2: State Files Corrupted**

**Symptoms:**
- JSON parse errors
- Missing state files
- Checksum mismatches

**Solution:**

```python
# Detect and recover from corruption
state_mgr = StateFileManager(session_dir)
corruption_check = state_mgr.detect_corruption()

if not corruption_check["clean"]:
    print(f"Corruption detected: {corruption_check['corrupted_files']}")

    for corrupted_file in corruption_check["corrupted_files"]:
        # Restore from backup
        state_mgr._recover_from_backup(corrupted_file["file"])
```

**Issue 3: Git State Desynchronized**

**Symptoms:**
- Feature marked complete but no git commit
- Uncommitted changes with no in_progress feature

**Solution:**

```bash
# Debug git state
git status --porcelain
git log --oneline -5
git tag -l "checkpoint-*"

# Manually create checkpoint if needed
git add .
git commit -m "Manual checkpoint recovery"
git tag checkpoint-XXX-recovery
```

**Issue 4: Feature Dependencies Not Satisfied**

**Symptoms:**
- Agent tries to implement feature before dependencies complete
- Tests fail due to missing prerequisite features

**Solution:**

```python
# Validate dependencies before starting feature
def validate_dependencies(feature: Feature, completed_ids: set) -> bool:
    for dep_id in feature.dependencies:
        if dep_id not in completed_ids:
            print(f"❌ Cannot start {feature.name}: dependency {dep_id} not complete")
            return False
    return True

# Only implement features with satisfied dependencies
feature_mgr = FeatureManager(session_dir)
next_feature = feature_mgr.get_next_feature()  # Respects dependencies
```

### Debugging Git State

```bash
# View checkpoint history
git log --oneline --graph --all

# Check for detached HEAD
git branch -v

# View uncommitted changes
git status
git diff

# Recover lost commits
git reflog
git checkout <commit-hash>

# Verify repository integrity
git fsck --full
```

### Recovering Corrupted Sessions

**Full Recovery Procedure:**

```python
async def recover_corrupted_session(project_path: Path):
    """Comprehensive session recovery."""
    print("🔧 Starting session recovery...")

    # Step 1: Check git integrity
    try:
        subprocess.run(
            ["git", "fsck"],
            cwd=project_path,
            check=True,
            capture_output=True
        )
        print("  ✓ Git integrity OK")
    except subprocess.CalledProcessError:
        print("  ✗ Git corruption detected")
        return {"status": "failed", "reason": "git_corrupted"}

    # Step 2: Find last valid checkpoint
    checkpoints = subprocess.run(
        ["git", "tag", "-l", "checkpoint-*"],
        cwd=project_path,
        capture_output=True,
        text=True
    ).stdout.strip().split("\n")

    if checkpoints and checkpoints[0]:
        last_checkpoint = sorted(checkpoints)[-1]
        print(f"  Found last checkpoint: {last_checkpoint}")

        # Rollback to last checkpoint
        subprocess.run(
            ["git", "reset", "--hard", last_checkpoint],
            cwd=project_path,
            check=True
        )
        print("  ✓ Rolled back to last valid checkpoint")

    # Step 3: Restore state files from checkpoint
    session_dir = project_path / ".agent-session"
    backup_dir = session_dir / "backups"

    for state_file in ["feature_list.json", "progress.txt", "session_context.json"]:
        backup_path = backup_dir / f"{state_file}.backup"
        if backup_path.exists():
            target = session_dir / state_file
            import shutil
            shutil.copy(backup_path, target)
            print(f"  ✓ Restored {state_file}")

    return {"status": "recovered", "checkpoint": last_checkpoint}
```

### Performance Optimization

**Issue: Slow checkpoint creation**

```python
# Optimize git operations
class OptimizedGitManager:
    def create_checkpoint_fast(self, feature_id: str):
        """Create checkpoint with optimizations."""
        # Only add session state files (not entire workspace)
        subprocess.run(
            ["git", "add", ".agent-session/"],
            cwd=self.project_path,
            check=True
        )

        # Use git commit -F for faster commits
        commit_msg = f"Checkpoint: {feature_id}"
        msg_file = self.project_path / ".git" / "COMMIT_MSG"
        msg_file.write_text(commit_msg)

        subprocess.run(
            ["git", "commit", "-F", str(msg_file)],
            cwd=self.project_path,
            check=True
        )
```

**Issue: Large session state files**

```python
# Compress old checkpoints
def compress_old_checkpoints(session_dir: Path):
    """Compress checkpoints older than 30 days."""
    import gzip
    import time

    checkpoint_dir = session_dir / "checkpoints"
    cutoff_time = time.time() - (30 * 24 * 60 * 60)  # 30 days ago

    for checkpoint_file in checkpoint_dir.glob("*.json"):
        if checkpoint_file.stat().st_mtime < cutoff_time:
            # Compress
            compressed = checkpoint_file.with_suffix(".json.gz")
            with open(checkpoint_file, "rb") as f_in:
                with gzip.open(compressed, "wb") as f_out:
                    f_out.write(f_in.read())

            # Remove original
            checkpoint_file.unlink()
```

---

## Production Checklist

Before deploying long-running agents to production, verify:

**Pre-Deployment:**

- [ ] State files use atomic write operations
- [ ] Git repository initialized with proper config
- [ ] Checkpoint validation gates implemented
- [ ] Completion criteria defined for all features
- [ ] Rollback procedures tested
- [ ] State file corruption detection enabled
- [ ] Backup strategy configured
- [ ] Environment verification working
- [ ] Dependency validation implemented
- [ ] Feature list schema validated with Pydantic

**Monitoring & Observability:**

- [ ] OpenTelemetry/logging integrated
- [ ] Progress metrics exported
- [ ] Checkpoint creation monitored
- [ ] Error rate alerting configured
- [ ] Cost tracking enabled
- [ ] Performance metrics collected

**Security:**

- [ ] Session state encrypted at rest
- [ ] Access control policies applied
- [ ] API keys stored in secrets manager
- [ ] State files excluded from public repos (.gitignore)
- [ ] Audit logging enabled

**Disaster Recovery:**

- [ ] Backup frequency configured
- [ ] Recovery procedures documented
- [ ] Rollback tested in staging
- [ ] Corruption recovery tested
- [ ] State file restore validated

**Testing:**

- [ ] Cold start tested
- [ ] Warm resume tested
- [ ] Mid-feature resume tested
- [ ] Corruption recovery tested
- [ ] Dependency validation tested
- [ ] Completion validation tested
- [ ] Git rollback tested

**Documentation:**

- [ ] Feature completion criteria documented
- [ ] Handoff procedures documented
- [ ] Troubleshooting guide available
- [ ] Runbook for common issues
- [ ] Architecture diagram updated

---

## Related Documents & Sources

**Framework Guides:**

- [Memory_Architecture_Guide.md](Memory_Architecture_Guide.md) - How session state relates to episodic/semantic memory
- [Multi_Agent_Orchestration_Guide.md](Multi_Agent_Orchestration_Guide.md) - Two-phase architecture as orchestration pattern
- [Production_Operations_Guide.md](Production_Operations_Guide.md) - Temporal/DBOS integration for durable execution
- [Testing_Validation_Guide.md](Testing_Validation_Guide.md) - E2E testing strategies for long-running agents

**External Sources:**

- **Anthropic Engineering (November 2025):** "Building Long-Running Agents" - Original research introducing two-phase architecture and git-based checkpointing
- **Anthropic Documentation:** Prompt caching for cost optimization in long-running tasks
- **Puppeteer MCP:** Model Context Protocol for browser automation testing
- **Temporal.io:** Durable execution framework for workflow orchestration
- **Git Documentation:** Advanced git usage for state management and recovery

**Related Patterns:**

- **Event Sourcing:** Similar append-only pattern in progress.txt
- **SAGA Pattern:** Compensating transactions analogous to git rollback
- **Checkpoint/Restart:** HPC pattern applied to AI agents
- **Blue-Green Deployment:** Git branches for experimental features

---

**Document Version:** 1.0
**Last Updated:** November 2025
**Framework:** AI Agent Development Patterns
**Author:** Anthropic Research & Engineering
