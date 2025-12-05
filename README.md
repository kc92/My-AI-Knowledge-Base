# AI Agent Development Framework

![Build Status](https://github.com/kc92/My-AI-Knowledge-Base/actions/workflows/build.yml/badge.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.11+-blue.svg)
![Version](https://img.shields.io/badge/version-1.0.0-blue.svg)

A comprehensive knowledge base for building effective, reliable, and safe AI agents. This framework synthesizes concepts from Andrew Ng's Agentic AI course, Anthropic's Claude documentation, context engineering principles, and AI safety research into a unified 5-phase workflow model.

---

## Quick Start

**New to this framework?** Start with the [Consolidated AI Workflow Model](Consolidated_AI_Workflow_Model.md) - it's the central document that ties everything together.

**Setting up local AI?** Follow the [QUICKSTART Guide](QUICKSTART.md) for step-by-step setup, or see the [Local AI Masterclass Summary](Local_AI_Masterclass_Summary.md) for comprehensive infrastructure guidance.

**Need terminology help?** Check the [Glossary](GLOSSARY.md) for standardized definitions.

**What's new?** See the [CHANGELOG](CHANGELOG.md) for November 2025 updates including GPT-5, Claude 4.5, and new agent frameworks.

---

## The 5-Phase Workflow Model

```
Phase 1: DEFINE & PLAN     → Identify opportunities, set goals, map risks
Phase 2: DEVELOP & REFINE  → Build components using DIG framework + context engineering
Phase 3: EVALUATE          → Test with evals (2x2 matrix, LM-as-Judge)
Phase 4: DEPLOY            → Package for production, implement security
Phase 5: MONITOR           → Continuous improvement and feedback loops
```

---

## Core Documents

| Document | Description |
|----------|-------------|
| [Consolidated_AI_Workflow_Model.md](Consolidated_AI_Workflow_Model.md) | **Start here.** The unified 5-phase framework integrating all concepts |
| [Agentic_AI_Course_Summary.md](Agentic_AI_Course_Summary.md) | Andrew Ng's course on multi-step AI agents with tools and planning |
| [Context_Engineering_Summary.md](Context_Engineering_Summary.md) | 6-component prompt structure and context management strategies |
| [Claude_Skills_Summary.md](Claude_Skills_Summary.md) | Reusable instruction sets for modular AI capabilities |
| [AI_Agent_Insights_Summary.md](AI_Agent_Insights_Summary.md) | Agent components, evals framework, and Agent Engineer role |
| [AI_Data_Analysis_Summary.md](AI_Data_Analysis_Summary.md) | ACHIEVE and DIG frameworks for AI-assisted analysis |
| [AI_Safety_Summary.md](AI_Safety_Summary.md) | NIST risk management and safety-by-design principles |
| [Local_AI_Masterclass_Summary.md](Local_AI_Masterclass_Summary.md) | Self-hosted AI infrastructure with Ollama, N8N, Docker |

---

## Implementation Guides (November 2025)

Detailed technical guides for production AI systems:

| Guide | Description |
|-------|-------------|
| [Multi_Agent_Orchestration_Guide.md](Multi_Agent_Orchestration_Guide.md) | Patterns, frameworks (LangGraph, CrewAI), anti-patterns |
| [RAG_Implementation_Guide.md](RAG_Implementation_Guide.md) | Chunking, embeddings, vector databases, retrieval optimization |
| [MCP_Tool_Integration_Guide.md](MCP_Tool_Integration_Guide.md) | Model Context Protocol, tool design, structured outputs |
| [Production_Operations_Guide.md](Production_Operations_Guide.md) | Observability, error handling, prompt caching, durable execution |
| [Fine_Tuning_Decision_Guide.md](Fine_Tuning_Decision_Guide.md) | When to fine-tune vs RAG, QLoRA, synthetic data generation |
| [Agentic_AI_Patterns_Guide.md](Agentic_AI_Patterns_Guide.md) | Tina Huang, Andrew Ng, Anthropic patterns and best practices |
| [Human_in_the_Loop_Guide.md](Human_in_the_Loop_Guide.md) | Approval workflows, LangGraph interrupt, async patterns |
| [Guardrails_Implementation_Guide.md](Guardrails_Implementation_Guide.md) | NeMo Guardrails, content filtering, PII detection |
| [Memory_Architecture_Guide.md](Memory_Architecture_Guide.md) | Episodic, semantic, procedural memory systems |
| [LLM_Routing_Optimization_Guide.md](LLM_Routing_Optimization_Guide.md) | Dynamic model selection, cost optimization (75%+ savings) |
| [Long_Running_Agent_Harness_Guide.md](Long_Running_Agent_Harness_Guide.md) | Two-phase architecture, session checkpointing, persistent state, git versioning, browser testing patterns |
| [Emerging_AI_Capabilities_Guide.md](Emerging_AI_Capabilities_Guide.md) | Reasoning models, computer use agents, benchmarks |
| [Enhanced_8B_Model_Guide.md](Enhanced_8B_Model_Guide.md) | Make 8B models perform like larger models with RAG + verification loops |
| [Claude_Comprehensive_Guide_2025.md](Claude_Comprehensive_Guide_2025.md) | Complete guide to Claude Opus 4.5, Code, Excel, Chrome, API features & workflows |
| [Claude_Code_CLI_Exhaustive_Guide.md](Claude_Code_CLI_Exhaustive_Guide.md) | **50,000+ word** exhaustive guide to Claude Code CLI for power users |

---

## Key Concepts

### Six Components of Every AI Agent
1. **Model** - LLM providing core intelligence
2. **Tools** - APIs, databases, code execution
3. **Knowledge & Memory** - Storage, RAG, retrieval
4. **Audio & Speech** - Natural language I/O
5. **Guardrails** - Safety mechanisms and rules
6. **Orchestration** - Lifecycle management

### Six-Component Prompt Structure
1. **Role** - Agent identity and function
2. **Task** - Step-by-step instructions
3. **Input** - Expected format and source
4. **Output** - Desired format and content
5. **Constraints** - Limitations and rules
6. **Capabilities & Reminders** - Available tools and behaviors

### DIG Framework (Exploratory AI Interaction)
- **D**escribe - Have AI summarize data to verify understanding
- **I**ntrospect - Probe for insights and correct misconceptions
- **G**oal-setting - Define clear objectives and execute

---

## Visual Resources

| Resource | Description |
|----------|-------------|
| [RAG Evolution Diagram](orh7kmzwkt2g1.jpeg) | Evolution from isolated chunks to active reasoning (4 stages) |

---

## Technology Stack (November 2025)

**Frontier LLMs:** Claude 4.5 Sonnet/Opus 4.1, GPT-5/5.1, Gemini 2.5/3, Grok 4.1

**Open Source LLMs:** DeepSeek-R1, Qwen 2.5/3, Llama 4 Scout/Maverick, Mistral Small 3

**Agent Frameworks:** Pydantic AI (recommended), LangGraph, CrewAI, Google ADK, OpenAI Agents SDK

**Infrastructure:** Docker, Ollama, Open WebUI, Caddy, N8N

**Databases:** PostgreSQL, Qdrant, Neo4j

**Evaluation:** DeepEval, Arize Phoenix, Langfuse, LangSmith

---

## Hardware Requirements (Local AI)

| Model Size | VRAM Required | Example GPUs |
|------------|---------------|--------------|
| 7B params | 4-6 GB | RTX 3060 |
| 13B params | 8-10 GB | RTX 3060Ti, 4070 |
| 30B params | 16-20 GB | RTX 3090, 4090 |
| 70B params | 35-40 GB | 2x 3090, H100 |

---

## Project Structure

```
Workflow Development/
├── README.md                           ← You are here
├── QUICKSTART.md                       ← Fast local AI setup guide
├── GLOSSARY.md                         ← Terminology definitions
├── CHANGELOG.md                        ← Version history & updates
├── Consolidated_AI_Workflow_Model.md   ← Core framework document
├── Agentic_AI_Course_Summary.md        ← Agent design patterns
├── Context_Engineering_Summary.md      ← Prompt engineering
├── Claude_Skills_Summary.md            ← Reusable skills
├── AI_Agent_Insights_Summary.md        ← Evals, components & frameworks
├── AI_Data_Analysis_Summary.md         ← Analysis frameworks
├── AI_Safety_Summary.md                ← Risk management & 2025 practices
├── Local_AI_Masterclass_Summary.md     ← Infrastructure setup
├── Multi_Agent_Orchestration_Guide.md  ← Multi-agent patterns & frameworks
├── RAG_Implementation_Guide.md         ← RAG best practices
├── MCP_Tool_Integration_Guide.md       ← Tool protocols & MCP
├── Production_Operations_Guide.md      ← Observability & operations
├── Fine_Tuning_Decision_Guide.md       ← Fine-tuning decisions & synthetic data
├── Agentic_AI_Patterns_Guide.md        ← Agentic patterns (Huang, Ng, Anthropic)
├── Human_in_the_Loop_Guide.md          ← Approval workflows & async patterns
├── Guardrails_Implementation_Guide.md  ← NeMo Guardrails & content filtering
├── Memory_Architecture_Guide.md        ← Episodic, semantic, procedural memory
├── LLM_Routing_Optimization_Guide.md   ← Dynamic model selection & cost savings
├── Emerging_AI_Capabilities_Guide.md   ← Reasoning models, computer use, benchmarks
├── Enhanced_8B_Model_Guide.md          ← Enhancing 8B models with RAG + verification
├── Claude_Comprehensive_Guide_2025.md  ← Claude Opus 4.5, Code, API, integrations
├── Claude_Code_CLI_Exhaustive_Guide.md ← 50K+ word CLI power user guide
├── orh7kmzwkt2g1.jpeg                  ← RAG evolution diagram
└── examples/                           ← Implementation templates
    ├── python-agent-template.py        ← Pydantic AI agent (recommended)
    ├── eval-lm-judge.py                ← LM-as-Judge evaluations
    ├── cu-intelliagent-enhanced.py     ← Enhanced 8B system (TrueCore adaptation)
    ├── docker-compose.yml              ← Full local AI stack
    └── env.example                     ← Environment template
```

---

## Contributing

This is a living knowledge base. To contribute:
1. Follow the established terminology in [GLOSSARY.md](GLOSSARY.md)
2. Cross-reference related documents using markdown links
3. Include practical examples where possible
4. Update this README when adding new documents

---

## License

Personal knowledge base for AI agent development research and education.
