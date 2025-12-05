# Long-Running Agent - Quick Reference Card

## Quick Start

```python
from pathlib import Path
from long_running_agent_example import run_long_running_agent
import asyncio

# Define your project
project_path = Path("./my-project")
requirements = "Build a web app with auth and dashboard"

# Run the agent
asyncio.run(run_long_running_agent(project_path, requirements))
```

## Core Classes

### ProgressTracker
```python
tracker = ProgressTracker(session_dir)
tracker.log_status("Started working")
tracker.log_feature_started("User Auth")
tracker.log_feature_completed("User Auth")
tracker.log_checkpoint(completed=5, total=10)
tracker.log_error("Database connection failed")
```

### FeatureManager
```python
manager = FeatureManager(session_dir)

# Get next feature to work on
next_feature = manager.get_next_feature()

# Update feature status
manager.start_feature("feat-001")
manager.complete_feature("feat-001")
manager.fail_feature("feat-001")  # Rollback to pending

# Get statistics
stats = manager.get_statistics()
print(f"{stats['completed']}/{stats['total']} done")
```

### GitCheckpointManager
```python
git_mgr = GitCheckpointManager(project_path)

# Create checkpoint after feature
git_mgr.create_checkpoint(
    feature_id="feat-001",
    feature_name="User Authentication",
    description="Complete auth system"
)

# List checkpoints
checkpoints = git_mgr.list_checkpoints()

# Rollback if needed
git_mgr.rollback_to_checkpoint("checkpoint-001-feat-001")
```

## Two-Phase Pattern

### Phase 1: Initialize
```python
initializer = InitializerAgent(project_path)
result = await initializer.initialize(requirements)

# Creates:
# - .agent-session/feature_list.json
# - .agent-session/progress.txt
# - .agent-session/session_context.json
# - Initial git commit
```

### Phase 2: Execute
```python
coding_agent = CodingAgent(project_path)

while True:
    result = await coding_agent.execute_session()

    if result["status"] == "completed":
        break  # All features done
    elif result["status"] == "feature_failed":
        # Handle error
        break
```

## Data Models

### Feature
```python
feature = Feature(
    id="feat-001",
    name="User Authentication",
    description="Implement login/register",
    status="pending",  # pending | in_progress | completed
    dependencies=["feat-000"],  # List of feature IDs
    completion_criteria=[
        "Users can register",
        "Users can login",
        "Tests pass"
    ]
)
```

### FeatureList
```python
feature_list = FeatureList(
    project_name="my-project",
    created_at="2025-11-27T10:00:00Z",
    features=[feature1, feature2, feature3]
)
```

## File Structure

```
my-project/
├── .agent-session/
│   ├── feature_list.json       # All features
│   ├── progress.txt            # Audit log
│   └── session_context.json    # Metadata
└── .git/
    └── refs/tags/
        ├── checkpoint-000-init
        ├── checkpoint-001-feat-001
        └── v1.0-complete
```

## Progress.txt Format

```
[2025-11-27T10:00:00Z] STATUS: Project initialized
[2025-11-27T10:00:00Z] CHECKPOINT: 0/10 features complete (0.0%)
[2025-11-27T10:30:00Z] FEATURE: User Auth - Started
[2025-11-27T11:00:00Z] FEATURE: User Auth - Completed
[2025-11-27T11:00:00Z] CHECKPOINT: 1/10 features complete (10.0%)
```

## Common Patterns

### Resume from Interruption
```python
session_dir = project_path / ".agent-session"
if (session_dir / "feature_list.json").exists():
    # Resume existing session
    coding_agent = CodingAgent(project_path)
    await coding_agent.execute_session()
else:
    # Start new session
    initializer = InitializerAgent(project_path)
    await initializer.initialize(requirements)
```

### Validate Before Feature
```python
def _validate_session_state(self):
    required_files = [
        self.session_dir / "feature_list.json",
        self.session_dir / "progress.txt"
    ]
    for file_path in required_files:
        if not file_path.exists():
            raise RuntimeError(f"Missing: {file_path}")
```

### Atomic File Updates
```python
def save(self, feature_list):
    temp_file = self.feature_file.with_suffix(".tmp")
    temp_file.write_text(feature_list.model_dump_json(indent=2))
    temp_file.replace(self.feature_file)  # Atomic
```

## Error Handling

### Feature Failure
```python
try:
    success = await self._implement_feature(feature)
except Exception as e:
    # Rollback feature status
    self.feature_manager.fail_feature(feature.id)
    self.progress_tracker.log_error(f"{feature.name}: {e}")

    # Optionally rollback git
    checkpoints = self.git_manager.list_checkpoints()
    if checkpoints:
        last_checkpoint = checkpoints[-1]
        self.git_manager.rollback_to_checkpoint(last_checkpoint)
```

### State Corruption Recovery
```python
try:
    feature_list = manager.load()
except Exception as e:
    # Restore from git
    subprocess.run(
        ["git", "checkout", "HEAD", ".agent-session/feature_list.json"],
        cwd=project_path
    )
```

## Dependency Resolution

```python
def get_next_feature(self) -> Optional[Feature]:
    feature_list = self.load()
    completed_ids = {
        f.id for f in feature_list.features
        if f.status == "completed"
    }

    for feature in feature_list.features:
        if feature.status == "pending":
            # Check all dependencies are completed
            if all(dep in completed_ids for dep in feature.dependencies):
                return feature

    return None
```

## Best Practices

1. **Always validate state before execution**
2. **Use atomic file writes for critical files**
3. **Create git checkpoint after each feature**
4. **Log all state transitions to progress.txt**
5. **Handle errors gracefully with rollback**
6. **Respect feature dependencies**
7. **Test completion criteria before marking complete**

## Testing the Example

```bash
# Install dependencies
pip install pydantic

# Run example
cd examples
python long-running-agent-example.py

# Inspect results
cd demo-project
git log --oneline --graph --all
cat .agent-session/progress.txt
cat .agent-session/feature_list.json
```

## Next Steps

1. Replace `_implement_feature()` with real LLM calls
2. Add actual test execution
3. Implement completion criteria validation
4. Add human approval gates
5. Set up monitoring/alerts
6. Scale to larger feature lists (50+ features)
