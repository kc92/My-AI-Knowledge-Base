"""
Long-Running Agent Harness - Complete Implementation Example

This production-ready example demonstrates:
- Two-phase architecture (Initializer + Coding Agent)
- Persistent state management (progress.txt, feature_list.json)
- Git-based checkpointing with rollback capability
- Session resumption from interruptions
- Error recovery and validation

Based on Anthropic's Long-Running Agent Harness pattern (November 2025)
"""

import json
import subprocess
import asyncio
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional
from pydantic import BaseModel, Field


# ============================================================================
# Data Models (Pydantic for validation)
# ============================================================================

class Feature(BaseModel):
    """Single feature in the feature list."""
    id: str
    name: str
    description: str
    status: str = "pending"  # pending | in_progress | completed
    dependencies: List[str] = []
    completion_criteria: List[str] = []
    started_at: Optional[str] = None
    completed_at: Optional[str] = None


class FeatureList(BaseModel):
    """Complete feature list for the project."""
    project_name: str
    created_at: str
    features: List[Feature]


class SessionContext(BaseModel):
    """Session metadata and configuration."""
    project_name: str
    initialized_at: str
    last_session_at: str
    total_features: int
    current_checkpoint: int
    checkpoint_history: List[Dict] = []
    configuration: Dict = Field(default_factory=lambda: {
        "auto_commit": True,
        "run_tests": True,
        "require_approval": False
    })


# ============================================================================
# State Management Utilities
# ============================================================================

class ProgressTracker:
    """Atomic progress tracking with append-only log."""

    def __init__(self, session_dir: Path):
        self.progress_file = session_dir / "progress.txt"

    def log(self, category: str, message: str) -> None:
        """Append entry to progress log."""
        timestamp = datetime.utcnow().isoformat()
        entry = f"[{timestamp}] {category.upper()}: {message}\n"

        with self.progress_file.open("a") as f:
            f.write(entry)

    def log_status(self, message: str) -> None:
        """Log general status update."""
        self.log("STATUS", message)

    def log_feature_started(self, feature_name: str) -> None:
        """Log feature start."""
        self.log("FEATURE", f"{feature_name} - Started")

    def log_feature_completed(self, feature_name: str) -> None:
        """Log feature completion."""
        self.log("FEATURE", f"{feature_name} - Completed")

    def log_checkpoint(self, completed: int, total: int) -> None:
        """Log checkpoint with progress percentage."""
        percentage = (completed / total * 100) if total > 0 else 0
        self.log("CHECKPOINT", f"{completed}/{total} features complete ({percentage:.1f}%)")

    def log_error(self, error: str) -> None:
        """Log error occurrence."""
        self.log("ERROR", error)


class FeatureManager:
    """Manage feature list with atomic updates."""

    def __init__(self, session_dir: Path):
        self.feature_file = session_dir / "feature_list.json"

    def load(self) -> FeatureList:
        """Load feature list from file."""
        data = json.loads(self.feature_file.read_text())
        return FeatureList(**data)

    def save(self, feature_list: FeatureList) -> None:
        """Save feature list with atomic write."""
        temp_file = self.feature_file.with_suffix(".tmp")
        temp_file.write_text(feature_list.model_dump_json(indent=2))
        temp_file.replace(self.feature_file)

    def get_next_feature(self) -> Optional[Feature]:
        """Get next pending feature respecting dependencies."""
        feature_list = self.load()
        completed_ids = {
            f.id for f in feature_list.features if f.status == "completed"
        }

        for feature in feature_list.features:
            if feature.status == "pending":
                if all(dep in completed_ids for dep in feature.dependencies):
                    return feature

        return None

    def start_feature(self, feature_id: str) -> None:
        """Mark feature as in_progress."""
        feature_list = self.load()
        for feature in feature_list.features:
            if feature.id == feature_id:
                feature.status = "in_progress"
                feature.started_at = datetime.utcnow().isoformat()
                break
        self.save(feature_list)

    def complete_feature(self, feature_id: str) -> None:
        """Mark feature as completed."""
        feature_list = self.load()
        for feature in feature_list.features:
            if feature.id == feature_id:
                feature.status = "completed"
                feature.completed_at = datetime.utcnow().isoformat()
                break
        self.save(feature_list)

    def fail_feature(self, feature_id: str) -> None:
        """Revert feature to pending after failure."""
        feature_list = self.load()
        for feature in feature_list.features:
            if feature.id == feature_id:
                feature.status = "pending"
                feature.started_at = None
                break
        self.save(feature_list)

    def get_statistics(self) -> Dict:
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


class GitCheckpointManager:
    """Manage git-based checkpoints for rollback capability."""

    def __init__(self, project_path: Path):
        self.project_path = project_path

    def create_checkpoint(self, feature_id: str, feature_name: str, description: str) -> str:
        """Create checkpoint commit and tag."""
        subprocess.run(["git", "add", "."], cwd=self.project_path, check=True)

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

        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=self.project_path,
            capture_output=True,
            text=True,
            check=True
        )
        commit_hash = result.stdout.strip()

        checkpoint_num = self._get_next_checkpoint_number()
        tag_name = f"checkpoint-{checkpoint_num:03d}-{feature_id}"

        subprocess.run(
            ["git", "tag", "-a", tag_name, "-m", f"Checkpoint: {feature_name}"],
            cwd=self.project_path,
            check=True
        )

        print(f"Created checkpoint: {tag_name} ({commit_hash[:8]})")
        return tag_name

    def rollback_to_checkpoint(self, checkpoint_tag: str) -> None:
        """Rollback to a specific checkpoint."""
        result = subprocess.run(
            ["git", "tag", "-l", checkpoint_tag],
            cwd=self.project_path,
            capture_output=True,
            text=True
        )

        if not result.stdout.strip():
            raise ValueError(f"Checkpoint tag '{checkpoint_tag}' does not exist")

        subprocess.run(
            ["git", "reset", "--hard", checkpoint_tag],
            cwd=self.project_path,
            check=True
        )

        print(f"Rolled back to: {checkpoint_tag}")

    def list_checkpoints(self) -> List[str]:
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

    def _get_next_checkpoint_number(self) -> int:
        """Get next checkpoint number."""
        checkpoints = self.list_checkpoints()
        if not checkpoints:
            return 0

        numbers = []
        for tag in checkpoints:
            parts = tag.split("-")
            if len(parts) >= 2 and parts[1].isdigit():
                numbers.append(int(parts[1]))

        return max(numbers) + 1 if numbers else 0


# ============================================================================
# Phase 1: Initializer Agent
# ============================================================================

class InitializerAgent:
    """Phase 1: Initialize long-running agent session."""

    def __init__(self, project_path: Path):
        self.project_path = project_path
        self.session_dir = project_path / ".agent-session"
        self.progress_tracker = ProgressTracker(self.session_dir)

    async def initialize(self, requirements: str) -> Dict:
        """Run complete initialization process."""
        print("\n=== Initializer Agent Starting ===\n")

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
        context = SessionContext(
            project_name=self.project_path.name,
            initialized_at=datetime.utcnow().isoformat(),
            last_session_at=datetime.utcnow().isoformat(),
            total_features=len(features),
            current_checkpoint=0
        )
        context_path = self.session_dir / "session_context.json"
        context_path.write_text(context.model_dump_json(indent=2))

        # Set up git repository
        await self._init_git_repo()

        # Make initial commit
        await self._initial_commit()

        print(f"\nInitialized with {len(features)} features")
        print(f"Session directory: {self.session_dir}\n")

        return {
            "session_dir": str(self.session_dir),
            "feature_count": len(features),
            "context": context.model_dump()
        }

    async def _decompose_requirements(self, requirements: str) -> List[Feature]:
        """Decompose high-level requirements into features."""
        # Simulated decomposition - in production, use LLM
        features = [
            Feature(
                id="feat-001",
                name="Project Structure",
                description="Set up basic project structure with directories",
                completion_criteria=[
                    "Create src/ directory",
                    "Create tests/ directory",
                    "Create README.md"
                ]
            ),
            Feature(
                id="feat-002",
                name="Configuration",
                description="Set up configuration files and environment",
                completion_criteria=[
                    "Create config.json",
                    "Set up environment variables",
                    "Document configuration options"
                ]
            ),
            Feature(
                id="feat-003",
                name="Core Module",
                description="Implement core business logic module",
                dependencies=["feat-001"],
                completion_criteria=[
                    "Implement main functions",
                    "Add error handling",
                    "Write unit tests"
                ]
            ),
        ]
        return features

    def _init_progress_file(self, path: Path, feature_count: int) -> None:
        """Create initial progress.txt file."""
        timestamp = datetime.utcnow().isoformat()
        content = f"""[{timestamp}] STATUS: Project initialized
[{timestamp}] STATUS: Total features: {feature_count}
[{timestamp}] STATUS: Ready for development
[{timestamp}] CHECKPOINT: 0/{feature_count} features complete (0.0%)
"""
        path.write_text(content)

    async def _init_git_repo(self) -> None:
        """Initialize git repository if not exists."""
        git_dir = self.project_path / ".git"
        if not git_dir.exists():
            subprocess.run(["git", "init"], cwd=self.project_path, check=True)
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

    async def _initial_commit(self) -> None:
        """Make initial git commit with project structure."""
        subprocess.run(["git", "add", "."], cwd=self.project_path, check=True)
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


# ============================================================================
# Phase 2: Coding Agent
# ============================================================================

class CodingAgent:
    """Phase 2: Execute features with checkpointing."""

    def __init__(self, project_path: Path):
        self.project_path = project_path
        self.session_dir = project_path / ".agent-session"
        self.feature_manager = FeatureManager(self.session_dir)
        self.progress_tracker = ProgressTracker(self.session_dir)
        self.git_manager = GitCheckpointManager(project_path)

    async def execute_session(self) -> Dict:
        """Execute one session of feature development."""
        print("\n=== Coding Agent Starting Session ===\n")

        # Validate session state
        self._validate_session_state()

        # Find next pending feature
        next_feature = self.feature_manager.get_next_feature()

        if not next_feature:
            print("All features completed!")
            await self._finalize_project()
            return {"status": "completed", "all_features_done": True}

        print(f"Working on: {next_feature.name}")
        print(f"Description: {next_feature.description}\n")

        # Update feature status to in_progress
        self.feature_manager.start_feature(next_feature.id)
        self.progress_tracker.log_feature_started(next_feature.name)

        # Execute feature implementation
        try:
            success = await self._implement_feature(next_feature)
        except Exception as e:
            print(f"\nError during implementation: {e}")
            success = False

        if success:
            # Mark feature as completed
            self.feature_manager.complete_feature(next_feature.id)
            self.progress_tracker.log_feature_completed(next_feature.name)

            # Update checkpoint counter
            stats = self.feature_manager.get_statistics()
            self.progress_tracker.log_checkpoint(stats["completed"], stats["total"])

            # Commit changes
            await self._checkpoint_commit(next_feature)

            print(f"\nCompleted: {next_feature.name}")
            print(f"Progress: {stats['completed']}/{stats['total']} features")

            return {
                "status": "feature_completed",
                "feature": next_feature.name,
                "remaining": stats["pending"]
            }
        else:
            # Revert to pending if failed
            self.feature_manager.fail_feature(next_feature.id)
            self.progress_tracker.log_error(f"{next_feature.name} - Implementation failed")

            print(f"\nFailed: {next_feature.name} - Rolling back")

            return {
                "status": "feature_failed",
                "feature": next_feature.name,
                "error": "Implementation failed validation"
            }

    def _validate_session_state(self) -> None:
        """Validate session state files exist and are valid."""
        required_files = [
            self.session_dir / "feature_list.json",
            self.session_dir / "progress.txt",
            self.session_dir / "session_context.json"
        ]

        for file_path in required_files:
            if not file_path.exists():
                raise RuntimeError(f"Missing required state file: {file_path}")

        # Validate feature list can be loaded
        try:
            self.feature_manager.load()
        except Exception as e:
            raise RuntimeError(f"Corrupted feature list: {e}")

    async def _implement_feature(self, feature: Feature) -> bool:
        """Implement a single feature with validation."""
        # In production, this would:
        # 1. Use LLM to generate code
        # 2. Write files
        # 3. Run tests
        # 4. Validate completion criteria

        print("Completion criteria:")
        for criterion in feature.completion_criteria:
            print(f"  - {criterion}")

        # Simulate implementation
        await asyncio.sleep(0.5)  # Simulate work

        # For demonstration, create a simple file
        demo_file = self.project_path / f"{feature.id}.txt"
        demo_file.write_text(f"Feature: {feature.name}\n{feature.description}")

        # Validation: Check if all criteria could be met
        # In production, run actual tests here
        tests_pass = True

        return tests_pass

    async def _checkpoint_commit(self, feature: Feature) -> None:
        """Create git checkpoint commit for completed feature."""
        self.git_manager.create_checkpoint(
            feature.id,
            feature.name,
            feature.description
        )

    async def _finalize_project(self) -> None:
        """Finalize project when all features complete."""
        self.progress_tracker.log_status("PROJECT COMPLETED - All features implemented")

        subprocess.run(["git", "add", "."], cwd=self.project_path, check=True)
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


# ============================================================================
# Main Orchestration
# ============================================================================

async def run_long_running_agent(project_path: Path, requirements: str) -> None:
    """
    Main orchestration: Run initializer, then execute coding sessions.

    This demonstrates the complete workflow including:
    - Initialization
    - Multiple coding sessions
    - Resume capability
    - Completion detection
    """
    # Check if session exists (resume capability)
    session_dir = project_path / ".agent-session"
    feature_list_file = session_dir / "feature_list.json"

    if not feature_list_file.exists():
        # Phase 1: Initialize
        initializer = InitializerAgent(project_path)
        await initializer.initialize(requirements)
    else:
        print("\n=== Resuming Existing Session ===\n")

    # Phase 2: Execute features (loop until all complete)
    coding_agent = CodingAgent(project_path)

    while True:
        result = await coding_agent.execute_session()

        if result["status"] == "completed":
            print("\n=== Project Complete ===\n")
            break
        elif result["status"] == "feature_failed":
            print(f"\nError: {result['error']}")
            print("Manual intervention required")
            break

        # In production, you might pause here for human review
        # or continue automatically based on configuration
        await asyncio.sleep(1)


# ============================================================================
# Example Usage
# ============================================================================

if __name__ == "__main__":
    # Set up example project
    example_project = Path(__file__).parent / "demo-project"
    example_project.mkdir(exist_ok=True)

    # Define requirements
    requirements = """
    Build a simple task management system with:
    - Project structure
    - Configuration system
    - Core task module
    """

    # Run the agent
    print("=" * 60)
    print("Long-Running Agent Harness - Example Execution")
    print("=" * 60)

    asyncio.run(run_long_running_agent(example_project, requirements))

    print("\n" + "=" * 60)
    print("Execution Complete!")
    print(f"Project location: {example_project}")
    print(f"Session state: {example_project / '.agent-session'}")
    print("=" * 60)
