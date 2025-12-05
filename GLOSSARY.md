# Glossary

Standardized terminology for this AI Agent Development Framework. Use these definitions consistently across all documents.

---

## Core Concepts

### Agent
A software system that uses AI (typically an LLM) to autonomously pursue goals, make decisions, and complete tasks. Agents combine a model with tools, memory, and orchestration to act on behalf of users.

### Agentic AI
AI systems designed to operate with some degree of autonomy, making decisions and taking actions across multiple steps rather than simple request-response interactions.

### Checkpoint
Snapshot of agent state saved to enable resumption after interruption.

### Coding Agent
Second phase agent responsible for execution with checkpoints in two-phase architecture.

### Context Engineering
The practice of designing and optimizing the information provided to an LLM to achieve desired outputs. Encompasses prompt structure, context management, and information retrieval strategies.

### Initializer Agent
First phase agent responsible for setup and planning in two-phase architecture.

### Evals (Evaluations)
Systematic testing methodologies for measuring AI agent performance across dimensions like task completion, reasoning quality, and robustness. Considered a "crown jewel" of agent development.

### Long-Running Agent
Agent that executes across multiple sessions with persistent state.

### Prompt Engineering
A subset of context engineering focused specifically on crafting effective prompts. See **Context Engineering** for the broader practice.

---

## Agent Components

### Model
The underlying AI model (LLM, multi-modal model) providing core intelligence and reasoning capabilities.

### Tool
An external function or capability that allows an agent to interact with systems, access data, or execute code. Examples: API calls, database queries, web search, code execution.

### Skill
A reusable, packaged set of instructions that defines how an agent should perform a specific task. Skills are modular and can be combined. Think of skills as "instruction templates" that leverage tools.

**Distinction:** A *Tool* is what the agent can do (capability). A *Skill* is how the agent should do it (instructions).

### Knowledge Base
Stored information the agent can retrieve and use, typically via RAG (Retrieval-Augmented Generation). Includes documents, databases, and vector stores.

### Memory
The agent's ability to persist and recall information across interactions. Includes:
- **Short-term memory:** Current conversation context
- **Long-term memory:** Persistent storage across sessions

### Guardrails
Safety mechanisms and rules that constrain agent behavior to remain appropriate, ethical, and within defined boundaries. Includes input validation, output filtering, and behavioral limits.

### Orchestration
Systems that manage an agent's lifecycle: deployment, execution flow, monitoring, error handling, and coordination between multiple agents or components.

### Session State Memory
File-based memory type for tracking progress across agent sessions.

---

## Frameworks & Patterns

### DIG Framework
An exploratory interaction pattern for AI-assisted work:
- **Describe:** Have AI summarize data to verify understanding
- **Introspect:** Probe for insights and identify misconceptions
- **Goal-setting:** Define objectives and execute tasks

### Six-Component Prompt Structure
A comprehensive template for crafting agent instructions:
1. **Role** - Identity and function
2. **Task** - Step-by-step instructions
3. **Input** - Expected format
4. **Output** - Desired format
5. **Constraints** - Limitations
6. **Capabilities & Reminders** - Available tools and behaviors

### 2x2 Eval Matrix
Framework for selecting evaluation methods based on two dimensions:
- **Objective vs. Subjective:** Clear right/wrong vs. quality judgment
- **Per-example Ground Truth vs. Universal Standard:** Known correct answer vs. general criteria

### LM-as-Judge
Using a language model to evaluate another model's output against a rubric. Used for subjective evaluations where human judgment would be required.

### RAG (Retrieval-Augmented Generation)
Pattern where relevant information is retrieved from a knowledge base and injected into the LLM's context to inform its response.

### Two-Phase Architecture
Separation of initialization and execution for durable agents.

---

## Development Phases

### Phase 1: Define & Plan
Identify opportunities, set goals, map workflows, assess risks, and inventory available components.

### Phase 2: Develop & Refine
Iteratively build agent components using the DIG framework and context engineering principles.

### Phase 3: Evaluate
Test agent performance using evals across task completion, reasoning, tool use, and robustness.

### Phase 4: Deploy
Package agents for production, create documentation, implement security controls.

### Phase 5: Monitor
Continuous observation, feedback collection, and iterative improvement of deployed agents.

---

## Safety & Risk

### NIST AI Risk Management Framework
Four-function framework for AI safety:
- **Govern:** Establish policies and accountability
- **Map:** Identify and assess risks
- **Measure:** Evaluate risks quantitatively
- **Manage:** Implement mitigations and controls

### Risk Categories
1. **Malicious Use** - Intentional misuse or abuse
2. **AI Racing Dynamics** - Competitive pressure compromising safety
3. **Organizational Risk** - Human error and process failure
4. **Rogue AI** - Misalignment and unintended goals

### OWASP Top 10 for LLMs
Security vulnerabilities specific to LLM applications, including prompt injection, data leakage, and insecure output handling.

---

## Infrastructure

### Vertical AI Agent
An AI agent specialized for a specific industry or function, as opposed to general-purpose assistants.

### Local AI
Self-hosted AI infrastructure running on personal or private servers, prioritizing privacy and control over cloud convenience.

### MCP (Model Context Protocol)
A protocol for connecting AI models to external tools and data sources in a standardized way.

---

## Related Terms

| Term | Preferred Term | Notes |
|------|----------------|-------|
| Prompt | Context/Instructions | "Context" is broader and more accurate |
| Capability | Tool | Use "Tool" for what agents can do |
| Instruction Set | Skill | Use "Skill" for packaged instructions |
| Test | Eval | Use "Eval" in agent development context |
| Workflow | Agent | Use "Agent" when referring to the AI system |

---

## Acronyms

- **AI** - Artificial Intelligence
- **API** - Application Programming Interface
- **GPU** - Graphics Processing Unit
- **LLM** - Large Language Model
- **MCP** - Model Context Protocol
- **NIST** - National Institute of Standards and Technology
- **OWASP** - Open Web Application Security Project
- **RAG** - Retrieval-Augmented Generation
- **VRAM** - Video Random Access Memory
