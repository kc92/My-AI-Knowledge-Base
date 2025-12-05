# Long-Running Agent Example - Usage Guide

## Overview

This is a complete, production-ready implementation of the Long-Running Agent Harness pattern from the guide. It demonstrates all key concepts including:

- Two-phase architecture (Initializer + Coding Agent)
- Persistent state management
- Git-based checkpointing
- Session resumption
- Error recovery

## File Location

```
examples/long-running-agent-example.py
```

## Installation

Install required dependencies:

```bash
pip install pydantic
```

## Running the Example

Simply run the script:

```bash
python long-running-agent-example.py
```

This will:
1. Create a demo project directory at `examples/demo-project/`
2. Initialize the session with 3 example features
3. Execute each feature sequentially
4. Create git checkpoints for each completed feature
5. Complete when all features are done

## What Gets Created

After running, you'll have:

```
demo-project/
├── .git/                           # Git repository
│   └── refs/tags/
│       ├── checkpoint-000-init     # Initial checkpoint
│       ├── checkpoint-001-feat-001 # Feature 1 checkpoint
│       ├── checkpoint-002-feat-002 # Feature 2 checkpoint
│       ├── checkpoint-003-feat-003 # Feature 3 checkpoint
│       └── v1.0-complete           # Final completion tag
├── .agent-session/                 # Session state
│   ├── feature_list.json           # All features with status
│   ├── progress.txt                # Human-readable log
│   └── session_context.json        # Metadata
├── feat-001.txt                    # Demo files created
├── feat-002.txt
└── feat-003.txt
```

## Key Components Demonstrated

### 1. Data Models (Lines 20-62)
- `Feature`: Individual task with status and dependencies
- `FeatureList`: Collection of all features
- `SessionContext`: Session metadata
- Uses Pydantic for validation

### 2. State Management (Lines 65-232)
- `ProgressTracker`: Append-only progress logging
- `FeatureManager`: Feature list with atomic updates
- `GitCheckpointManager`: Git-based version control

### 3. Initializer Agent (Lines 237-350)
- Creates session directory
- Decomposes requirements into features
- Initializes state files
- Makes initial git commit

### 4. Coding Agent (Lines 355-497)
- Validates session state
- Executes features sequentially
- Creates checkpoints
- Handles errors with rollback

### 5. Orchestration (Lines 502-550)
- Resume detection
- Main execution loop
- Completion detection

## Resume Capability

The example demonstrates resumption. To test:

1. Run the script once - it will complete
2. Delete the last checkpoint:
   ```bash
   cd examples/demo-project
   git reset --hard checkpoint-002-feat-002
   ```
3. Edit `.agent-session/feature_list.json` to mark feat-003 as pending
4. Run the script again - it resumes from feat-003

## Error Recovery

To test rollback:

```python
from pathlib import Path
from long_running_agent_example import GitCheckpointManager

project = Path("examples/demo-project")
git_mgr = GitCheckpointManager(project)

# List all checkpoints
checkpoints = git_mgr.list_checkpoints()
print(checkpoints)

# Rollback to earlier checkpoint
git_mgr.rollback_to_checkpoint("checkpoint-001-feat-001")
```

## Production Adaptations

To use in production:

1. **Replace simulated implementation** (line 474):
   - Connect to actual LLM for code generation
   - Implement real file operations
   - Run actual tests

2. **Add validation logic**:
   - Check completion criteria programmatically
   - Run test suites
   - Verify build succeeds

3. **Add human-in-the-loop**:
   - Pause after each feature for approval
   - Send notifications on completion/failure
   - Allow manual intervention

4. **Enhance error handling**:
   - Retry failed features
   - Collect detailed error logs
   - Alert on repeated failures

## Code Style

The example follows:
- PEP 8 formatting
- Type hints throughout
- Comprehensive docstrings
- Clear section separation
- Production-ready patterns

## Related Files

- Guide: `Long_Running_Agent_Harness_Guide.md`
- This demonstrates the patterns documented in the guide

## License

Example code for demonstration purposes.
