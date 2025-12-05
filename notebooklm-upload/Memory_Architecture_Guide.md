---
id: memory_architecture_guide
title: Memory Architecture Guide for AI Agents
category: agentic_pattern
pattern_type: workflow
portability: conditional
applicability:
  project_types:
  - agent
  - rag
  - chatbot
  - automation
  - analysis
  tech_stack:
  - langchain
  - python
  - rag
  maturity_level: advanced
  use_cases: []
reusability:
  universal: false
  conditional:
  - depends on project type
  customization_points:
  - self
implementation_complexity: high
best_for: []
dependencies: []
related_patterns:
- multi-agent
- rag
anti_patterns: []
code_template_id: memory_architecture_guide-template
tags:
- llm
- rag
- agentic_pattern
- context
- memory
- workflow
- vector
- agent
- embeddings
- prompt
last_updated: '2025-12-04T20:49:03.690561'
---

# Memory Architecture Guide for AI Agents

Implementing long-term memory systems beyond basic RAG for persistent, context-aware AI agents.

---

## Overview

Memory is a systems problem, not a prompt trick. Modern AI agents require sophisticated memory architectures that combine multiple memory types to support long-term reasoning, personalization, and context continuity across sessions.

**Key Insight:** "Episodic memory is the missing piece for long-term LLM agents" - arXiv:2502.06975

---

## Memory Types

### 1. Episodic Memory

Stores specific experiences and interactions with full context.

**Characteristics:**
- Instance-specific (unique events)
- Temporally ordered
- Rich contextual detail
- Supports single-shot learning

**Use Cases:**
- Member interaction history
- Successful problem resolutions
- Error recovery patterns

```python
class EpisodicMemory:
    """Store and retrieve specific interaction episodes."""

    def __init__(self, db, embedder):
        self.db = db
        self.embedder = embedder

    async def store_episode(
        self,
        member_id: str,
        interaction: dict,
        outcome: str,
        context: dict
    ):
        """Store a complete interaction episode."""
        episode = {
            "member_id": member_id,
            "timestamp": datetime.utcnow(),
            "interaction": interaction,
            "outcome": outcome,
            "context": context,
            "thought_process": interaction.get("reasoning"),
            "embedding": self.embedder.encode(
                f"{interaction['query']} {outcome}"
            )
        }
        await self.db.episodes.insert_one(episode)

    async def recall_similar(
        self,
        query: str,
        member_id: str = None,
        limit: int = 5
    ) -> list:
        """Recall episodes similar to current situation."""
        query_embedding = self.embedder.encode(query)

        filter_query = {}
        if member_id:
            filter_query["member_id"] = member_id

        return await self.db.episodes.find(
            filter_query,
            sort=[("embedding", query_embedding)],
            limit=limit
        )
```

### 2. Semantic Memory

Stores structured facts and knowledge independent of specific events.

**Characteristics:**
- Context-independent facts
- Hierarchically organized
- Generalizable knowledge
- Updated through aggregation

**Use Cases:**
- Member preferences
- Product knowledge
- Policy information

```python
class SemanticMemory:
    """Store and retrieve factual knowledge."""

    def __init__(self, graph_db):
        self.graph = graph_db

    async def store_fact(
        self,
        subject: str,
        predicate: str,
        object: str,
        confidence: float = 1.0,
        source: str = None
    ):
        """Store a knowledge triple."""
        await self.graph.execute("""
            MERGE (s:Entity {name: $subject})
            MERGE (o:Entity {name: $object})
            MERGE (s)-[r:RELATION {type: $predicate}]->(o)
            SET r.confidence = $confidence,
                r.source = $source,
                r.updated = datetime()
        """, {
            "subject": subject,
            "predicate": predicate,
            "object": object,
            "confidence": confidence,
            "source": source
        })

    async def query_facts(self, subject: str) -> list:
        """Retrieve all facts about a subject."""
        return await self.graph.execute("""
            MATCH (s:Entity {name: $subject})-[r]->(o)
            RETURN r.type as predicate, o.name as object, r.confidence
        """, {"subject": subject})

    async def update_from_interaction(
        self,
        member_id: str,
        extracted_facts: list
    ):
        """Update semantic memory from interaction."""
        for fact in extracted_facts:
            await self.store_fact(
                subject=f"member:{member_id}",
                predicate=fact["predicate"],
                object=fact["object"],
                source="interaction"
            )
```

### 3. Procedural Memory

Stores learned sequences of actions for completing tasks.

**Characteristics:**
- Action sequences
- Skill-based
- Improves with practice
- Transferable to similar tasks

**Use Cases:**
- Workflow execution patterns
- Tool usage sequences
- Problem-solving strategies

```python
class ProceduralMemory:
    """Store and retrieve action sequences."""

    def __init__(self, db):
        self.db = db

    async def store_procedure(
        self,
        task_type: str,
        steps: list,
        success_rate: float,
        context_requirements: dict
    ):
        """Store a successful procedure."""
        procedure = {
            "task_type": task_type,
            "steps": steps,
            "success_rate": success_rate,
            "context_requirements": context_requirements,
            "execution_count": 1,
            "last_used": datetime.utcnow()
        }

        # Update existing or insert new
        await self.db.procedures.update_one(
            {"task_type": task_type},
            {
                "$set": procedure,
                "$inc": {"execution_count": 1}
            },
            upsert=True
        )

    async def get_procedure(self, task_type: str) -> dict:
        """Retrieve best procedure for task type."""
        return await self.db.procedures.find_one(
            {"task_type": task_type},
            sort=[("success_rate", -1)]
        )

    async def update_success_rate(
        self,
        task_type: str,
        success: bool
    ):
        """Update procedure success rate based on outcome."""
        procedure = await self.get_procedure(task_type)
        if procedure:
            n = procedure["execution_count"]
            current_rate = procedure["success_rate"]
            new_rate = (current_rate * n + (1 if success else 0)) / (n + 1)

            await self.db.procedures.update_one(
                {"_id": procedure["_id"]},
                {"$set": {"success_rate": new_rate}}
            )
```

### 4. Working Memory

Short-term memory for current task context.

**Characteristics:**
- Limited capacity
- Fast access
- Current session only
- Actively maintained

```python
class WorkingMemory:
    """Manage current task context."""

    def __init__(self, max_items: int = 10):
        self.max_items = max_items
        self.items = []

    def add(self, item: dict, priority: float = 1.0):
        """Add item to working memory."""
        self.items.append({
            "content": item,
            "priority": priority,
            "added_at": datetime.utcnow()
        })

        # Prune if over capacity
        if len(self.items) > self.max_items:
            self._prune()

    def _prune(self):
        """Remove lowest priority items."""
        self.items.sort(key=lambda x: x["priority"], reverse=True)
        self.items = self.items[:self.max_items]

    def get_context(self) -> list:
        """Get current working memory contents."""
        return [item["content"] for item in self.items]

    def clear(self):
        """Clear working memory."""
        self.items = []
```

### 5. Session State Memory

Persistent memory for long-running agent sessions that can span interruptions, restarts, and multi-day workflows.

**Characteristics:**
- File-based persistence (JSON/pickle)
- Git-backed for version control and rollback
- Resume-optimized for interrupted workflows
- Session-scoped (cleared between distinct tasks)
- Supports complex object serialization

**Use Cases:**
- Multi-step workflows spanning hours/days
- Agent processes requiring restart capability
- Complex state machines with checkpoints
- Debugging and replay scenarios
- Collaborative agent sessions

**When to Use Session State vs. Episodic Memory:**

Session state memory is optimized for *active* work while episodic memory is for *completed* experiences:

- **Use Session State** when:
  - Agent needs to resume after interruption
  - State includes complex objects (not just data)
  - You need version control of agent state
  - Workflow spans multiple sessions
  - Debugging requires state inspection

- **Use Episodic Memory** when:
  - Interaction is complete
  - Learning from past experiences
  - Searching for similar situations
  - Building long-term knowledge
  - Analytics and pattern detection

**Key Difference:** Session state is *transactional* (active work), episodic is *historical* (completed work). When a session completes successfully, key learnings should be promoted from session state to episodic memory.

```python
import json
import pickle
import asyncio
from pathlib import Path
from datetime import datetime
from typing import Any, Optional, Dict
from dataclasses import dataclass, asdict


@dataclass
class SessionMetadata:
    """Metadata for session state tracking."""
    session_id: str
    started_at: datetime
    last_updated: datetime
    agent_version: str
    checkpoint_count: int = 0
    status: str = "active"  # active, paused, completed, failed


class SessionStateMemory:
    """File-based persistent memory for long-running agent sessions.

    Provides git-backed state persistence with checkpoint support for
    agent workflows that need to survive interruptions and restarts.

    See: Long_Running_Agent_Harness_Guide.md for integration patterns.
    """

    def __init__(
        self,
        session_id: str,
        state_dir: Path,
        use_git: bool = True,
        auto_checkpoint: bool = True,
        checkpoint_interval: int = 300  # seconds
    ):
        self.session_id = session_id
        self.state_dir = Path(state_dir)
        self.use_git = use_git
        self.auto_checkpoint = auto_checkpoint
        self.checkpoint_interval = checkpoint_interval

        # Session file paths
        self.session_file = self.state_dir / f"{session_id}.json"
        self.pickle_file = self.state_dir / f"{session_id}.pkl"
        self.metadata_file = self.state_dir / f"{session_id}_meta.json"

        # In-memory state
        self.state: Dict[str, Any] = {}
        self.metadata: Optional[SessionMetadata] = None
        self.last_checkpoint: datetime = datetime.utcnow()

        # Ensure state directory exists
        self.state_dir.mkdir(parents=True, exist_ok=True)

        # Background checkpoint task
        self._checkpoint_task = None
        if auto_checkpoint:
            self._start_auto_checkpoint()

    async def initialize(self, initial_state: Dict = None):
        """Initialize new session or load existing."""
        if self.session_file.exists():
            await self.load()
        else:
            self.state = initial_state or {}
            self.metadata = SessionMetadata(
                session_id=self.session_id,
                started_at=datetime.utcnow(),
                last_updated=datetime.utcnow(),
                agent_version="1.0"
            )
            await self.save()

    async def save(self, commit_message: str = None):
        """Save current state to disk with optional git commit."""
        # Update metadata
        self.metadata.last_updated = datetime.utcnow()
        self.metadata.checkpoint_count += 1

        # Save JSON state (human-readable)
        with open(self.session_file, 'w') as f:
            json.dump(self.state, f, indent=2, default=str)

        # Save pickle state (full object graph)
        with open(self.pickle_file, 'wb') as f:
            pickle.dump(self.state, f)

        # Save metadata
        with open(self.metadata_file, 'w') as f:
            json.dump(asdict(self.metadata), f, indent=2, default=str)

        # Git commit if enabled
        if self.use_git and commit_message:
            await self._git_commit(commit_message)

        self.last_checkpoint = datetime.utcnow()

    async def load(self) -> Dict:
        """Load session state from disk."""
        try:
            # Try pickle first (preserves object types)
            if self.pickle_file.exists():
                with open(self.pickle_file, 'rb') as f:
                    self.state = pickle.load(f)
            else:
                # Fallback to JSON
                with open(self.session_file, 'r') as f:
                    self.state = json.load(f)

            # Load metadata
            if self.metadata_file.exists():
                with open(self.metadata_file, 'r') as f:
                    meta_dict = json.load(f)
                    self.metadata = SessionMetadata(**meta_dict)

            return self.state
        except Exception as e:
            raise RuntimeError(f"Failed to load session {self.session_id}: {e}")

    def get(self, key: str, default=None) -> Any:
        """Get value from session state."""
        return self.state.get(key, default)

    def set(self, key: str, value: Any):
        """Set value in session state."""
        self.state[key] = value

    def update(self, updates: Dict):
        """Update multiple values in session state."""
        self.state.update(updates)

    async def checkpoint(self, message: str = None):
        """Create explicit checkpoint."""
        msg = message or f"Checkpoint {self.metadata.checkpoint_count + 1}"
        await self.save(commit_message=msg)

    async def complete(self, final_state: str = "completed"):
        """Mark session as complete and save final state."""
        self.metadata.status = final_state
        await self.save(commit_message=f"Session {final_state}")

        # Stop auto-checkpoint if running
        if self._checkpoint_task:
            self._checkpoint_task.cancel()

    async def promote_to_episodic(
        self,
        episodic_memory: 'EpisodicMemory',
        extract_learnings: bool = True
    ):
        """Promote completed session to episodic memory.

        Moves key learnings from session state to long-term episodic memory.
        Call this when a session successfully completes.
        """
        if self.metadata.status != "completed":
            raise ValueError("Only completed sessions can be promoted to episodic")

        episode = {
            "session_id": self.session_id,
            "started_at": self.metadata.started_at,
            "completed_at": self.metadata.last_updated,
            "duration": (self.metadata.last_updated - self.metadata.started_at).total_seconds(),
            "checkpoint_count": self.metadata.checkpoint_count,
            "final_state": self.state,
            "outcome": "success" if self.metadata.status == "completed" else "failed"
        }

        # Extract learnings if requested
        if extract_learnings and "learnings" in self.state:
            episode["learnings"] = self.state["learnings"]

        await episodic_memory.store_episode(
            member_id=self.state.get("member_id"),
            interaction=episode,
            outcome=episode["outcome"],
            context={"source": "session_state", "session_id": self.session_id}
        )

    async def _git_commit(self, message: str):
        """Commit session state to git."""
        import subprocess

        try:
            subprocess.run(
                ["git", "add", str(self.session_file), str(self.pickle_file), str(self.metadata_file)],
                cwd=self.state_dir,
                check=True
            )
            subprocess.run(
                ["git", "commit", "-m", f"[Session {self.session_id}] {message}"],
                cwd=self.state_dir,
                check=True
            )
        except subprocess.CalledProcessError:
            # Git commit failed, continue anyway
            pass

    def _start_auto_checkpoint(self):
        """Start background auto-checkpoint task."""
        async def auto_checkpoint_loop():
            while True:
                await asyncio.sleep(self.checkpoint_interval)
                if (datetime.utcnow() - self.last_checkpoint).total_seconds() >= self.checkpoint_interval:
                    await self.checkpoint("Auto-checkpoint")

        self._checkpoint_task = asyncio.create_task(auto_checkpoint_loop())

    def __enter__(self):
        """Context manager support."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Cleanup on context exit."""
        if self._checkpoint_task:
            self._checkpoint_task.cancel()
```

**Integration with Other Memory Types:**

```python
class HybridMemoryWithSession:
    """Hybrid memory system with session state support."""

    def __init__(self, config: dict):
        self.episodic = EpisodicMemory(config["episodic_db"], config["embedder"])
        self.semantic = SemanticMemory(config["graph_db"])
        self.procedural = ProceduralMemory(config["procedural_db"])
        self.working = WorkingMemory(max_items=config.get("working_memory_size", 10))

        # Session state configuration
        self.session_state_dir = Path(config.get("session_state_dir", "./sessions"))
        self.active_sessions: Dict[str, SessionStateMemory] = {}

    async def create_session(
        self,
        session_id: str,
        initial_context: Dict = None
    ) -> SessionStateMemory:
        """Create new session with state tracking."""
        session = SessionStateMemory(
            session_id=session_id,
            state_dir=self.session_state_dir,
            use_git=True,
            auto_checkpoint=True
        )
        await session.initialize(initial_state=initial_context)
        self.active_sessions[session_id] = session
        return session

    async def resume_session(self, session_id: str) -> SessionStateMemory:
        """Resume existing session from disk."""
        session = SessionStateMemory(
            session_id=session_id,
            state_dir=self.session_state_dir
        )
        await session.load()
        self.active_sessions[session_id] = session
        return session

    async def complete_session(self, session_id: str):
        """Complete session and promote learnings to episodic memory."""
        if session_id not in self.active_sessions:
            raise ValueError(f"Session {session_id} not active")

        session = self.active_sessions[session_id]
        await session.complete()
        await session.promote_to_episodic(self.episodic, extract_learnings=True)

        # Remove from active sessions
        del self.active_sessions[session_id]
```

**See Also:** Long_Running_Agent_Harness_Guide.md for complete patterns on implementing resumable agent workflows with session state memory.

---

## Hybrid Memory Architecture

Combine multiple memory types for comprehensive agent memory.

### MIRIX-Style Architecture

```python
class HybridMemorySystem:
    """Multi-component memory system inspired by MIRIX."""

    def __init__(self, config: dict):
        self.episodic = EpisodicMemory(config["episodic_db"], config["embedder"])
        self.semantic = SemanticMemory(config["graph_db"])
        self.procedural = ProceduralMemory(config["procedural_db"])
        self.working = WorkingMemory(max_items=config.get("working_memory_size", 10))

        # Session state for long-running workflows
        self.session_state_dir = Path(config.get("session_state_dir", "./sessions"))
        self.active_sessions: Dict[str, SessionStateMemory] = {}

        # Memory consolidation settings
        self.consolidation_threshold = config.get("consolidation_threshold", 0.8)

    async def remember(
        self,
        interaction: dict,
        outcome: str,
        context: dict
    ):
        """Store interaction across memory systems."""

        # Store in episodic memory
        await self.episodic.store_episode(
            member_id=context.get("member_id"),
            interaction=interaction,
            outcome=outcome,
            context=context
        )

        # Extract and store facts in semantic memory
        facts = await self._extract_facts(interaction, outcome)
        if context.get("member_id"):
            await self.semantic.update_from_interaction(
                context["member_id"],
                facts
            )

        # Update procedural memory if task was completed
        if interaction.get("task_type") and outcome == "success":
            await self.procedural.store_procedure(
                task_type=interaction["task_type"],
                steps=interaction.get("steps", []),
                success_rate=1.0,
                context_requirements=context
            )

    async def recall(
        self,
        query: str,
        context: dict
    ) -> dict:
        """Recall relevant memories for current query."""

        member_id = context.get("member_id")

        # Gather from all memory types
        memories = {
            "episodic": await self.episodic.recall_similar(
                query,
                member_id=member_id,
                limit=3
            ),
            "semantic": await self.semantic.query_facts(
                f"member:{member_id}"
            ) if member_id else [],
            "procedural": None,
            "working": self.working.get_context()
        }

        # Get relevant procedure if task type identified
        task_type = await self._identify_task_type(query)
        if task_type:
            memories["procedural"] = await self.procedural.get_procedure(task_type)

        return memories

    async def _extract_facts(self, interaction: dict, outcome: str) -> list:
        """Extract factual knowledge from interaction."""
        # Use LLM to extract facts
        prompt = f"""Extract factual information from this interaction:
        Query: {interaction['query']}
        Response: {interaction['response']}
        Outcome: {outcome}

        Return as JSON list of {{"predicate": "...", "object": "..."}}
        """
        # ... LLM call to extract facts
        return []

    async def _identify_task_type(self, query: str) -> str:
        """Identify the type of task from query."""
        # Classification logic
        return None

    async def create_session(
        self,
        session_id: str,
        initial_context: Dict = None
    ) -> SessionStateMemory:
        """Create new long-running session with state persistence.

        Use for workflows that need to survive interruptions or span multiple
        interactions. Session state persists to disk and can be resumed.
        """
        session = SessionStateMemory(
            session_id=session_id,
            state_dir=self.session_state_dir,
            use_git=True,
            auto_checkpoint=True
        )
        await session.initialize(initial_state=initial_context)
        self.active_sessions[session_id] = session
        return session

    async def resume_session(self, session_id: str) -> SessionStateMemory:
        """Resume existing session from persistent storage."""
        session = SessionStateMemory(
            session_id=session_id,
            state_dir=self.session_state_dir
        )
        await session.load()
        self.active_sessions[session_id] = session
        return session

    async def complete_session(self, session_id: str):
        """Complete session and promote learnings to episodic memory.

        This bridges session state (active work) with episodic memory
        (completed experiences) for long-term learning.
        """
        if session_id not in self.active_sessions:
            raise ValueError(f"Session {session_id} not active")

        session = self.active_sessions[session_id]
        await session.complete()

        # Promote to episodic memory for long-term learning
        await session.promote_to_episodic(self.episodic, extract_learnings=True)

        # Extract any new procedures discovered during session
        if "successful_procedures" in session.state:
            for proc in session.state["successful_procedures"]:
                await self.procedural.store_procedure(
                    task_type=proc["task_type"],
                    steps=proc["steps"],
                    success_rate=1.0,
                    context_requirements=proc.get("context", {})
                )

        # Remove from active sessions
        del self.active_sessions[session_id]
```

**Session State Integration:**

Session state extends the hybrid memory system to support long-running workflows:

- **Working Memory**: Current task context (in-memory, cleared after task)
- **Session State**: Active multi-step workflow (persisted, resumable)
- **Episodic Memory**: Completed interactions (long-term, searchable)

The lifecycle: Working Memory → Session State (during active work) → Episodic Memory (on completion).

Use session state when a workflow needs to:
1. Survive process restarts
2. Span multiple days
3. Support rollback/replay
4. Track complex multi-step progress

See Long_Running_Agent_Harness_Guide.md for complete implementation patterns including retry logic, checkpoint strategies, and error recovery.

---

## Memory Consolidation

Move memories between systems based on importance and frequency.

### Intelligent Decay

```python
class MemoryConsolidator:
    """Consolidate and prune memories based on utility."""

    def __init__(self, memory_system: HybridMemorySystem):
        self.memory = memory_system

    async def consolidate(self):
        """Run consolidation process."""

        # Consolidate episodic to semantic
        await self._episodic_to_semantic()

        # Prune old, unused memories
        await self._intelligent_decay()

        # Update procedural from successful episodes
        await self._update_procedures()

    async def _episodic_to_semantic(self):
        """Extract recurring patterns into semantic memory."""
        # Find episodes with similar outcomes
        patterns = await self._find_patterns()

        for pattern in patterns:
            if pattern["frequency"] > 3:
                # Convert to semantic fact
                await self.memory.semantic.store_fact(
                    subject=pattern["subject"],
                    predicate=pattern["predicate"],
                    object=pattern["object"],
                    confidence=pattern["frequency"] / 10,
                    source="consolidation"
                )

    async def _intelligent_decay(self):
        """Remove memories based on recency, relevance, utility."""
        cutoff_date = datetime.utcnow() - timedelta(days=90)

        # Score each memory
        episodes = await self.memory.episodic.db.episodes.find({
            "timestamp": {"$lt": cutoff_date}
        })

        for episode in episodes:
            score = self._calculate_utility(episode)

            if score < 0.3:
                # Delete low-utility old memories
                await self.memory.episodic.db.episodes.delete_one(
                    {"_id": episode["_id"]}
                )
            elif score < 0.6:
                # Compress medium-utility memories
                await self._compress_episode(episode)

    def _calculate_utility(self, episode: dict) -> float:
        """Calculate memory utility score."""
        recency = (datetime.utcnow() - episode["timestamp"]).days
        access_count = episode.get("access_count", 0)
        outcome_value = 1.0 if episode["outcome"] == "success" else 0.5

        # Utility formula
        recency_score = max(0, 1 - recency / 365)
        frequency_score = min(1, access_count / 10)

        return 0.4 * recency_score + 0.3 * frequency_score + 0.3 * outcome_value
```

---

## Vector vs Graph Memory

### When to Use Vector Memory

- Semantic similarity search
- Unstructured content
- Fast approximate retrieval
- Content-based recommendations

```python
class VectorMemory:
    """Vector-based memory using embeddings."""

    def __init__(self, qdrant_client, collection_name: str):
        self.client = qdrant_client
        self.collection = collection_name

    async def store(self, content: str, metadata: dict):
        embedding = self.embedder.encode(content)

        await self.client.upsert(
            collection_name=self.collection,
            points=[{
                "id": str(uuid.uuid4()),
                "vector": embedding,
                "payload": {
                    "content": content,
                    **metadata
                }
            }]
        )

    async def search(self, query: str, limit: int = 5) -> list:
        query_embedding = self.embedder.encode(query)

        results = await self.client.search(
            collection_name=self.collection,
            query_vector=query_embedding,
            limit=limit
        )

        return [r.payload for r in results]
```

### When to Use Graph Memory

- Relationship-based queries
- Multi-hop reasoning
- Structured knowledge
- Entity connections

```python
class GraphMemory:
    """Graph-based memory for relationships."""

    def __init__(self, neo4j_driver):
        self.driver = neo4j_driver

    async def store_relationship(
        self,
        entity1: str,
        relationship: str,
        entity2: str,
        properties: dict = None
    ):
        query = """
        MERGE (e1:Entity {name: $entity1})
        MERGE (e2:Entity {name: $entity2})
        MERGE (e1)-[r:RELATES {type: $relationship}]->(e2)
        SET r += $properties
        """
        await self.driver.execute(query, {
            "entity1": entity1,
            "entity2": entity2,
            "relationship": relationship,
            "properties": properties or {}
        })

    async def query_relationships(
        self,
        entity: str,
        hops: int = 2
    ) -> list:
        """Get relationships up to N hops away."""
        query = f"""
        MATCH path = (e:Entity {{name: $entity}})-[*1..{hops}]-(connected)
        RETURN path
        """
        return await self.driver.execute(query, {"entity": entity})
```

### Hybrid Approach

```python
class HybridVectorGraphMemory:
    """Combine vector and graph for best of both."""

    def __init__(self, vector_mem, graph_mem):
        self.vector = vector_mem
        self.graph = graph_mem

    async def recall(self, query: str, entity: str = None) -> dict:
        # Vector search for semantic similarity
        similar = await self.vector.search(query, limit=5)

        # Graph traversal for relationships
        relationships = []
        if entity:
            relationships = await self.graph.query_relationships(
                entity,
                hops=2
            )

        return {
            "semantic_matches": similar,
            "relationships": relationships
        }
```

---

## Credit Union Implementation

### Member Memory System

```python
class MemberMemorySystem:
    """Memory system for credit union member interactions."""

    def __init__(self, config):
        self.hybrid = HybridMemorySystem(config)

    async def get_member_context(self, member_id: str, query: str) -> dict:
        """Get full context for member interaction."""

        # Recall from all memory types
        memories = await self.hybrid.recall(query, {"member_id": member_id})

        # Get member profile from semantic memory
        profile = await self.hybrid.semantic.query_facts(f"member:{member_id}")

        # Get recent interaction history
        recent = await self.hybrid.episodic.recall_similar(
            query,
            member_id=member_id,
            limit=5
        )

        return {
            "profile": self._format_profile(profile),
            "recent_interactions": recent,
            "relevant_procedures": memories.get("procedural"),
            "working_context": memories.get("working")
        }

    async def learn_from_interaction(
        self,
        member_id: str,
        interaction: dict,
        outcome: str
    ):
        """Learn from completed interaction."""

        # Store episode
        await self.hybrid.remember(
            interaction=interaction,
            outcome=outcome,
            context={"member_id": member_id}
        )

        # Update member preferences if expressed
        if interaction.get("expressed_preferences"):
            for pref in interaction["expressed_preferences"]:
                await self.hybrid.semantic.store_fact(
                    subject=f"member:{member_id}",
                    predicate="prefers",
                    object=pref,
                    source="direct_expression"
                )

    def _format_profile(self, facts: list) -> dict:
        """Format facts into readable profile."""
        profile = {}
        for fact in facts:
            key = fact["predicate"]
            if key not in profile:
                profile[key] = []
            profile[key].append(fact["object"])
        return profile
```

### Collections Memory

```python
class CollectionsMemory:
    """Memory for collections strategies and outcomes."""

    async def store_strategy_outcome(
        self,
        account_id: str,
        strategy: str,
        outcome: str,
        context: dict
    ):
        """Store collections strategy and its outcome."""

        await self.procedural.store_procedure(
            task_type=f"collections:{strategy}",
            steps=context.get("steps", []),
            success_rate=1.0 if outcome == "payment_received" else 0.0,
            context_requirements={
                "delinquency_days": context.get("delinquency_days"),
                "amount_owed": context.get("amount_owed"),
                "member_segment": context.get("member_segment")
            }
        )

    async def get_best_strategy(
        self,
        account_context: dict
    ) -> dict:
        """Get best strategy based on historical outcomes."""

        # Find procedures matching context
        candidates = await self.procedural.db.procedures.find({
            "task_type": {"$regex": "^collections:"},
            "context_requirements.member_segment": account_context["member_segment"]
        }).sort("success_rate", -1).limit(5)

        return list(candidates)
```

---

## LangChain/LangMem Integration

Using LangChain's memory abstractions.

```python
from langmem import MemoryStore
from langchain.memory import ConversationBufferMemory

# LangMem for long-term
long_term = MemoryStore(
    embeddings=embeddings,
    storage=storage_backend
)

# Short-term conversation
short_term = ConversationBufferMemory(
    memory_key="chat_history",
    return_messages=True
)

async def agent_with_memory(query: str, member_id: str):
    # Load long-term context
    long_term_context = await long_term.search(
        query,
        filter={"member_id": member_id}
    )

    # Get short-term history
    short_term_history = short_term.load_memory_variables({})

    # Combine contexts
    full_context = {
        "long_term": long_term_context,
        "short_term": short_term_history
    }

    # Run agent with context
    response = await agent.run(query, context=full_context)

    # Save to memories
    short_term.save_context({"input": query}, {"output": response})
    await long_term.add(
        content=f"Q: {query}\nA: {response}",
        metadata={"member_id": member_id}
    )

    return response
```

---

## Best Practices

### 1. Separate Read and Write Paths

Reading needs to be fast; writing can be async.

### 2. Index Strategically

Create indexes on member_id, timestamp, task_type for fast retrieval.

### 3. Implement TTLs

Set time-to-live for different memory types based on utility.

### 4. Compress Old Memories

Summarize detailed episodes into compact representations over time.

### 5. Validate Before Storing

Check facts for consistency before adding to semantic memory.

### 6. Monitor Memory Growth

Track memory usage and implement cleanup policies.

### 7. Use Session State for Long-Running Agents

For workflows spanning hours, days, or requiring restart capability, implement session state memory alongside standard memory types. Session state provides file-based persistence with git-backing for resumable workflows.

**When to use:**
- Multi-step processes that can't complete in a single interaction
- Tasks requiring human approval or external wait times
- Complex state machines with rollback requirements
- Development/debugging scenarios needing state inspection

**Implementation pattern:**
```python
# Start long-running workflow
session = await memory.create_session(
    session_id=f"workflow_{task_id}",
    initial_context={"task_id": task_id, "step": 0}
)

# Work progresses with automatic checkpoints
session.set("current_step", 3)
session.set("results", partial_results)
# Auto-checkpoint runs every 5 minutes

# Resume after interruption
session = await memory.resume_session(f"workflow_{task_id}")
current_step = session.get("current_step")

# Complete and promote to episodic
await session.complete()
await memory.complete_session(session.session_id)
```

Session state bridges the gap between ephemeral working memory and permanent episodic memory, providing durability for active work. See Long_Running_Agent_Harness_Guide.md for comprehensive patterns including error recovery, retry logic, and checkpoint strategies.

---

## Sources

- [arXiv:2502.06975 - Episodic Memory for LLM Agents](https://arxiv.org/abs/2502.06975)
- [LangChain Memory Blog](https://blog.langchain.com/memory-for-agents/)
- [MIRIX Multi-Agent Memory](https://arxiv.org/html/2507.07957v1)
- [MarkTechPost - Comparing Memory Systems](https://www.marktechpost.com/2025/11/10/comparing-memory-systems-for-llm-agents-vector-graph-and-event-logs/)
- [LangMem Documentation](https://langchain-ai.github.io/langmem/concepts/conceptual_guide/)
