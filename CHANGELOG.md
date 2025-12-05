# Changelog

All notable updates to this AI Agent Development Framework are documented here.

---

## [2.7.0] - November 2025

### Long-Running Agent Patterns (November 2025)
- **NEW**: Long_Running_Agent_Harness_Guide.md - Comprehensive guide to Anthropic's two-phase architecture for durable agents
- **NEW**: examples/long-running-agent-example.py - Production-ready implementation example with 600+ lines
- **ENHANCED**: Memory_Architecture_Guide.md - Added Session State Memory as 5th memory type with complete implementation
- **ENHANCED**: Multi_Agent_Orchestration_Guide.md - Added Two-Phase Long-Running Pattern as 6th orchestration pattern
- **ENHANCED**: Consolidated_AI_Workflow_Model.md - Expanded Deploy and Monitor phases with long-running agent deployment and monitoring patterns
- **Source**: Anthropic Engineering Blog "Effective Harnesses for Long-Running Agents" (November 2025)

---

## [2.6.0] - November 25, 2025

### Claude Code CLI Exhaustive Guide

The definitive 50,000+ word guide to mastering Claude Code CLI for maximum productivity.

### Added

#### New Implementation Guide

- **Claude_Code_CLI_Exhaustive_Guide.md**: Complete power user guide (50,000+ words)
  - 18 comprehensive sections covering every aspect of Claude Code CLI
  - Complete CLI command reference with all flags and options
  - Interactive mode slash commands (20+ commands documented)
  - Configuration system (hierarchical settings, permissions, environment variables)
  - CLAUDE.md file format, best practices, and real-world examples
  - Checkpoint/rollback system with git integration patterns
  - Subagents & parallel execution for complex workflows
  - Hooks & automation (PreToolUse, PermissionRequest, SessionEnd)
  - MCP (Model Context Protocol) integration with 50+ server examples
  - Headless mode & CI/CD automation (GitHub Actions, pre-commit hooks)
  - Plugin ecosystem (175+ plugins, marketplace integration)
  - Cost optimization strategies (60-90% savings techniques)
  - Best practices from Anthropic and community experts
  - 15+ common workflow patterns with complete code examples
  - Troubleshooting guide for all common issues
  - Comparison with Cursor and Windsurf
  - 10 advanced techniques for power users
  - Complete source citations and official documentation links

### Key Highlights

**Comprehensive Coverage:**
- Installation & setup (native binary, npm, all OS)
- All CLI commands, flags, and options documented
- Complete slash command reference for interactive mode
- Configuration hierarchy (global, project, local)
- CLAUDE.md patterns for monorepos and teams

**Advanced Features:**
- Checkpoint system: instant rollback without git
- Subagents: parallel execution for 4x speedup
- Hooks: automation at PreToolUse, PermissionRequest, SessionEnd events
- MCP integration: 50+ servers (GitHub, Perplexity, databases, Slack)
- Headless mode: CI/CD automation with GitHub Actions

**Cost Optimization:**
- Model selection: 60-70% savings (Sonnet vs Opus)
- Context management: 50-70% savings (/clear frequently)
- Prompt caching: 90% savings on repeated context
- Batch processing: 50% additional savings
- Combined strategies: up to 95% total cost reduction

**Real-World Examples:**
- Credit union banking workflows (compliance checking, loan analysis)
- Multi-agent orchestration for large codebases
- Automated documentation sync with SessionEnd hooks
- Self-healing code with pre-commit hooks
- CI/CD integration patterns
- Custom MCP servers for internal tools
- Team plugin development and sharing

### Research Sources

- [Claude Code Official Repository](https://github.com/anthropics/claude-code)
- [Claude Code CLI Reference](https://docs.claude.com/en/docs/claude-code/cli-reference)
- [Claude Code Best Practices](https://www.anthropic.com/engineering/claude-code-best-practices)
- [Awesome Claude Code Community](https://github.com/hesreallyhim/awesome-claude-code)
- [ClaudeLog Documentation](https://claudelog.com/)
- [Checkpointing Documentation](https://docs.claude.com/en/docs/claude-code/checkpointing)
- [Hooks Guide](https://docs.claude.com/en/docs/claude-code/hooks-guide)
- [MCP Integration](https://docs.anthropic.com/en/docs/claude-code/mcp)
- [GitHub Actions Integration](https://github.com/anthropics/claude-code-action)
- [Plugins Documentation](https://code.claude.com/docs/en/plugins)
- [Cost Management](https://docs.claude.com/en/docs/claude-code/costs)
- [Shipyard Cheatsheet](https://shipyard.build/blog/claude-code-cheat-sheet/)
- [Common Workflows](https://docs.claude.com/en/docs/claude-code/common-workflows)

---

## [2.5.0] - November 25, 2025

### Claude Comprehensive Guide

Complete, exhaustive guide to Claude's ecosystem covering all November 2025 features and production workflows.

### Added

#### New Implementation Guide

- **Claude_Comprehensive_Guide_2025.md**: 30,000+ word comprehensive guide
  - Model lineup: Opus 4.5, Sonnet 4.5, Haiku 4.5 (Nov 24-25 releases)
  - Claude Code: CLI, IDE extensions, Desktop app (parallel sessions)
  - Extended thinking: 96.5% physics accuracy with effort parameter
  - Computer use: 80.9% SWE-bench Verified for autonomous UI interaction
  - Claude for Excel: GA release, pivot tables, charts, cell citations
  - Claude for Chrome: Multi-tab workflows, scheduled tasks, site expertise
  - Claude Projects & Skills: Workspace collaboration, automatic skill discovery
  - Analysis tools: Code execution, file creation (PDF, Excel, PowerPoint)
  - API optimization: Prompt caching (90% savings), Batch API (50% savings), structured outputs
  - Claude Agent SDK: Production-ready agents with checkpoints, sandboxing
  - Enterprise features: 500K context, SSO, Compliance API, admin controls
  - Workflow roadmap: 5-phase integration strategy (Individual → Team → API → Agents → Enterprise)
  - 50+ code examples and real-world use cases

### Key Highlights

**November 2025 Claude Releases:**
- Claude Opus 4.5 (Nov 24): Best model for coding, agents, computer use at $5/$25 per million tokens
- Claude Code on Desktop (Nov 25): Parallel sessions, checkpoints, improved terminal UI
- Claude for Excel (Nov 18): General availability with Microsoft Agent Mode integration
- Claude for Chrome: Expanded to all Max users with scheduled tasks and model selection
- Compliance API: Real-time programmatic access for regulatory monitoring
- Extended thinking 1-hour cache: GA with cache-aware rate limits (Sonnet 4.5)

**Cost Optimization:**
- Prompt caching: Up to 90% cost reduction
- Batch API: 50% cost reduction
- Combined: Up to 95% total savings
- Token-efficient tool use: 70% reduction in Sonnet 4.5

**Enterprise Capabilities:**
- 500K token context window (vs 200K standard)
- Self-serve seat management
- Claude Code admin controls (tool permissions, file restrictions, MCP configuration)
- Compliance API for SOX/HIPAA/GDPR requirements

### Research Sources

- [Anthropic Claude Opus 4.5 Announcement](https://www.anthropic.com/news/claude-opus-4-5)
- [Anthropic Claude Sonnet 4.5 Announcement](https://www.anthropic.com/news/claude-sonnet-4-5)
- [Claude Extended Thinking](https://www.anthropic.com/news/visible-extended-thinking)
- [Claude Computer Use](https://www.anthropic.com/news/3-5-models-and-computer-use)
- [Claude for Excel](https://www.claude.com/claude-for-excel)
- [Claude in Microsoft Foundry](https://www.anthropic.com/news/claude-in-microsoft-foundry)
- [Claude for Chrome](https://www.anthropic.com/news/claude-for-chrome)
- [Claude Agent SDK](https://www.anthropic.com/engineering/building-agents-with-the-claude-agent-sdk)
- [Claude Code Enterprise Controls](https://www.anthropic.com/news/claude-code-on-team-and-enterprise)
- [Prompt Caching Documentation](https://docs.claude.com/en/docs/build-with-claude/prompt-caching)

---

## [2.4.0] - November 25, 2025

### Enhanced 8B Model System

Adapted IntelliAgent-8B's core enhancement patterns for credit union operations.

### Added

#### New Implementation Guide

- **Enhanced_8B_Model_Guide.md**: Making small models perform like large models
  - Information feeding and RAG enhancement patterns
  - Policy verification and correction loops
  - Multi-model routing for specialized tasks
  - Structured outputs with vLLM guided_json
  - Cost analysis: Enhanced 8B vs fine-tuning vs APIs
  - Multi-hop retrieval and confidence-based routing
  - Integration with file processing, CFO operations, IT tickets

#### New Example Implementation

- **cu-intelliagent-enhanced.py**: Complete working implementation
  - Intent detection with structured outputs
  - Credit union knowledge base (RAG system)
  - Policy verification engine with correction loops
  - Specialized handlers (file processing, financial ops, IT tickets)
  - Multi-model management (3x 8B models on single GPU)
  - Pydantic models for type-safe structured outputs

### Key Features

- **Adaptation of IntelliAgent-8B patterns**:
  - Web search → Internal RAG (policies, procedures, regulations)
  - Fact-checking → Compliance checking
  - General knowledge → Domain-specific (lending, finance, IT)
  - Multi-source verification → Policy verification loops

- **Enhancement Pipeline**:
  - Intent classification → RAG retrieval → Generation → Verification → Correction
  - 90-95% accuracy with 8B models (vs 75% baseline)
  - 80% hallucination reduction through grounded retrieval
  - Zero ongoing cost (vs $8K-20K/year for fine-tuning)

### Research Source

- [IntelliAgent-8B GitHub](https://github.com/Adwaith673/IntelliAgent-8B) - Multi-agent enhancement pattern

---

## [2.3.0] - November 23, 2025

### Emerging Capabilities & Production Patterns

Major expansion covering emerging AI capabilities and production-critical patterns based on November 2025 research.

### Added

#### New Implementation Guides

- **Human_in_the_Loop_Guide.md**: Complete HITL patterns for AI agents
  - LangGraph interrupt() for approval gates
  - HumanLayer SDK for Slack/Email integration
  - Async approval workflows
  - Credit union loan approval use cases
  - Best practices for timeout and escalation

- **Guardrails_Implementation_Guide.md**: LLM safety and content filtering
  - NeMo Guardrails with Colang language
  - Llama Guard for content safety
  - PII detection with Presidio
  - Jailbreak prevention patterns
  - Credit union compliance guardrails (fair lending, BSA)

- **Memory_Architecture_Guide.md**: Long-term memory beyond RAG
  - Episodic, semantic, procedural memory types
  - Hybrid memory systems (MIRIX-style)
  - Memory consolidation and intelligent decay
  - Vector vs graph memory comparison
  - Member context implementation

- **LLM_Routing_Optimization_Guide.md**: Dynamic model selection
  - Threshold, cascade, semantic, preference-based routing
  - RouteLLM (up to 85% cost reduction)
  - Credit union query classification
  - A/B testing routing strategies
  - Budget-aware routing

- **Emerging_AI_Capabilities_Guide.md**: Advanced AI capabilities
  - Reasoning models (o3, o4-mini, extended thinking)
  - Computer use & GUI agents (CUA, UI-TARS, Magma)
  - Agent benchmarks (SWE-bench, AgentBench, τ-Bench)
  - Adoption recommendations by risk level

### Changed

#### Production_Operations_Guide.md
- Added comprehensive Prompt Caching section
  - Provider comparison (Anthropic, OpenAI, Gemini)
  - Cache warming patterns
  - 60-90% cost reduction examples
- Added Durable Execution section
  - Temporal workflow implementation
  - DBOS approach
  - Idempotent activities pattern
  - Long-running timer patterns

#### MCP_Tool_Integration_Guide.md
- Added Structured Outputs & Constrained Decoding section
  - vLLM guided_json, guided_regex, guided_choice
  - XGrammar, Outlines, lm-format-enforcer backends
  - NVIDIA NIM support
  - Credit union extraction schemas

#### Fine_Tuning_Decision_Guide.md
- Added comprehensive Synthetic Data Generation section
  - Knowledge distillation from teacher models
  - Self-improvement and Evol-Instruct methods
  - Quality control and validation
  - Tools (InstructLab, Distilabel, DataDreamer)
  - Cost comparison (1000x reduction possible)

### Research Sources

- [OpenAI o3/o4-mini](https://openai.com/index/introducing-o3-and-o4-mini/)
- [OpenAI CUA](https://openai.com/index/computer-using-agent/)
- [LangChain Memory](https://blog.langchain.com/memory-for-agents/)
- [arXiv - Episodic Memory](https://arxiv.org/abs/2502.06975)
- [RouteLLM](https://arxiv.org/abs/2406.18665)
- [NeMo Guardrails](https://developer.nvidia.com/nemo-guardrails)
- [vLLM Structured Outputs](https://docs.vllm.ai/en/v0.8.2/features/structured_outputs.html)
- [DBOS Durable Execution](https://www.dbos.dev/blog/durable-execution-crashproof-ai-agents)
- [Prompt Caching](https://www.prompthub.us/blog/prompt-caching-with-openai-anthropic-and-google-models)
- [SWE-bench](https://www.swebench.com/)

---

## [2.2.0] - November 23, 2025

### Agentic AI Patterns Guide

Added comprehensive agentic AI patterns guide synthesizing insights from multiple expert sources.

### Added

- **Agentic_AI_Patterns_Guide.md**: Complete guide to agentic patterns
  - Tina Huang's top 3 mistakes (over-engineering, bad prompting, poor system design)
  - Andrew Ng's 4 design patterns (Reflection, Tool Use, Planning, Multi-agent)
  - Anthropic's 5 workflow patterns (Prompt Chaining, Routing, Parallelization, Orchestrator-Workers, Evaluator-Optimizer)
  - Decision framework and complexity ladder
  - Implementation best practices and anti-patterns
  - Practical code examples

### Research Sources

- [Tina Huang - Top 3 Mistakes](https://tinahuang.substack.com/p/the-top-3-mistakes-people-make-building)
- [Andrew Ng - Agentic AI Course](https://www.deeplearning.ai/courses/agentic-ai/)
- [Anthropic - Building Effective Agents](https://www.anthropic.com/research/building-effective-agents)
- [Skywork - 20 Agentic Workflow Patterns](https://skywork.ai/blog/agentic-ai-examples-workflow-patterns-2025/)

---

## [2.1.0] - November 23, 2025

### Implementation Guides Release

Comprehensive technical guides based on November 2025 research covering all major production AI implementation areas.

### Added

#### New Implementation Guides

- **Multi_Agent_Orchestration_Guide.md**: Complete guide to multi-agent patterns
  - Architecture patterns (hierarchical, supervisor, handoff)
  - Framework comparison (LangGraph 63% market share, CrewAI, AutoGen, Google ADK)
  - Inter-agent communication protocols (MCP, A2A, ACP)
  - Anti-patterns to avoid
  - When to use single vs multi-agent (80/20 rule)

- **RAG_Implementation_Guide.md**: Production RAG best practices
  - Chunking strategies (semantic, recursive, agentic)
  - Embedding model comparison (Voyage-3-large 9.74% better than OpenAI)
  - Vector database selection (Qdrant, Pinecone, pgvector, etc.)
  - Retrieval optimization (hybrid search, reranking up to 48% improvement)
  - Advanced patterns (GraphRAG 76% gains, Self-RAG, CRAG)
  - RAGAS evaluation metrics

- **MCP_Tool_Integration_Guide.md**: Model Context Protocol guide
  - June 2025 spec updates (OAuth 2.1, structured outputs)
  - Python/TypeScript implementation examples
  - MCP vs function calling vs A2A decision guide
  - Security best practices (RBAC, sandboxing)
  - Error handling patterns (isError flag)
  - Available MCP servers

- **Production_Operations_Guide.md**: Observability and operations
  - Platform comparison (Langfuse, Arize Phoenix, LangSmith)
  - Error handling (retries, circuit breakers, fallbacks)
  - Cost optimization (30-50% reduction possible)
  - Latency optimization techniques
  - A/B testing and canary deployments
  - Prompt versioning systems
  - 10 common failure modes and prevention

- **Fine_Tuning_Decision_Guide.md**: When and how to fine-tune
  - Decision tree (prompt first → RAG → fine-tune)
  - QLoRA (95% memory reduction, production-ready)
  - Hardware requirements by model size
  - Cost analysis by provider
  - Synthetic data generation (distillation can reduce costs 1000x)
  - Domain-specific fine-tuning (code, finance, legal)

- **Credit_Union_AI_Compliance.md** (TrueCore project): Regulatory compliance framework
  - NCUA/FFIEC requirements (SR 11-7 application)
  - Fair lending testing (ECOA, disparate impact)
  - Explainability requirements (SHAP, LIME)
  - Third-party vendor management
  - GAO May 2025 findings on oversight gaps
  - Required documentation templates list
  - Examiner preparation checklist

### Changed

#### Consolidated_AI_Workflow_Model.md
- Added "Detailed Implementation Guides" section with links to all new guides

#### README.md
- Added "Implementation Guides (November 2025)" section
- Updated Project Structure with 5 new guide files

### Research Sources

Key sources for this update:
- [Azure AI Agent Design Patterns](https://learn.microsoft.com/en-us/azure/architecture/ai-ml/guide/ai-agent-design-patterns)
- [LangGraph Supervisor Pattern](https://langchain-ai.github.io/langgraphjs/tutorials/multi_agent/agent_supervisor/)
- [Voyage AI voyage-3-large](https://blog.voyageai.com/2025/01/07/voyage-3-large/)
- [MCP Specification 2025-06-18](https://modelcontextprotocol.io/specification/2025-06-18)
- [LLM Observability Best Practices 2025](https://www.getmaxim.ai/articles/llm-observability-best-practices-for-2025/)
- [RAG vs Fine-Tuning Decision Framework](https://medium.com/@karenpfeifer/rag-vs-fine-tuning-vs-prompt-engineering-a-caios-technical-decision-framework-4584418493fb)
- [NCUA AI Resources](https://ncua.gov/regulation-supervision/regulatory-compliance-resources/credit-union-artificial-intelligence-ai-resources)
- [GAO AI in Financial Services Report](https://www.gao.gov/products/gao-25-107197)

---

## [2.0.0] - November 23, 2025

### Major Update: 2025 Research Integration

Comprehensive update incorporating the latest developments in AI models, agent frameworks, evaluation tools, and safety practices.

### Added

#### New Documents
- **QUICKSTART.md**: Step-by-step local AI setup guide with 2025 model recommendations
- **GLOSSARY.md**: Standardized terminology definitions
- **CHANGELOG.md**: This file
- **README.md**: Central navigation and project overview

#### New Examples
- **python-agent-template.py**: Rewritten using Pydantic AI (2025 best practice)
- **eval-lm-judge.py**: LM-as-Judge evaluation implementation
- **docker-compose.yml**: Complete local AI stack configuration
- **env.example**: Environment variable template

#### 2025 Model Information
- Claude 4/4.5 (Opus 4.1, Sonnet 4.5) - 1M context, 74.5% SWE-bench
- GPT-5/5.1 - 400K context, adaptive reasoning
- Gemini 2.5/3 - 86.4 GPQA reasoning score
- Grok 4.1 - Real-time X knowledge access
- DeepSeek-R1 - Open source reasoning competitive with o1-mini
- Qwen 2.5/3 - First open-source 1M context
- Llama 4 Scout/Maverick - 10M token context, multimodal MoE
- Mistral Small 3 - 24B SOTA performance

#### New Agent Frameworks
- Google ADK (Cloud NEXT 2025)
- OpenAI Agents SDK
- NVIDIA NeMo (Enterprise, GA April 2025)
- Pydantic AI (type-safe, durable execution)
- Updated info on CrewAI, AutoGen, LangGraph

#### Evaluation Tools
- DeepEval - pytest-like LLM testing
- Arize Phoenix - Multi-step agent traces
- Langfuse updates
- LangSmith integration

#### Safety & Security
- 2025 statistics (39% unintended access, 97% breaches without controls)
- Defense-in-depth architecture (execution/data/observability planes)
- OWASP 2025 updates (prompt injection #1 risk)
- MITRE ATLAS references
- Allowlist vs denylist best practices

### Changed

#### Consolidated_AI_Workflow_Model.md
- Added "Current AI Landscape (November 2025)" section
- Updated model references from Claude 3 to Claude 4/4.5
- Added context window considerations (1M-10M tokens, context rot)
- Expanded evaluation section with 2025 tools and CoT research findings
- Added defense-in-depth security architecture to Deploy phase

#### AI_Agent_Insights_Summary.md
- Added 2025 Eval Tools section (DeepEval, Arize Phoenix, Langfuse, LangSmith)
- Added research finding on CoT fragility
- New section 3.5: Agent Frameworks Landscape (2025)
- Categorized frameworks by use case

#### Local_AI_Masterclass_Summary.md
- Added section 2.5: Recommended Local Models (November 2025)
- Model table with DeepSeek-R1, Qwen 2.5/3, Llama 4, Mistral Small 3, Gemma 2
- Ollama 2025 updates (streaming tool calls, cloud models, INT4/INT2 quantization)
- Updated Claude reference from Opus 3 to Opus 4.1

#### AI_Safety_Summary.md
- Added 2025 statistics from IBM, Gartner research
- Added defense-in-depth architecture description
- Updated OWASP section to 2025 edition
- Added best practices (allowlists, human-in-the-loop, red teaming)
- MITRE ATLAS reference for adversarial tactics

### Research Sources

Key sources for this update:
- [Top LLMs November 2025](https://alphacorp.ai/top-5-llms-for-november-2025/)
- [Top AI Agent Frameworks 2025](https://www.shakudo.io/blog/top-9-ai-agent-frameworks)
- [Anthropic Claude 4 Announcement](https://www.anthropic.com/news/claude-4)
- [Claude Sonnet 4.5 Announcement](https://www.anthropic.com/news/claude-sonnet-4-5)
- [DeepEval GitHub](https://github.com/confident-ai/deepeval)
- [Pydantic AI Documentation](https://ai.pydantic.dev/)
- [Agentic AI Safety Best Practices 2025](https://skywork.ai/blog/agentic-ai-safety-best-practices-2025-enterprise/)
- [LLM Evaluation Platforms Comparison](https://arize.com/llm-evaluation-platforms-top-frameworks/)
- [Context Rot Research](https://research.trychroma.com/context-rot)
- [OpenAI o3/o4-mini Announcement](https://openai.com/index/introducing-o3-and-o4-mini/)

---

## [1.0.0] - Initial Version

### Added
- Consolidated_AI_Workflow_Model.md - 5-phase workflow framework
- AI_Agent_Insights_Summary.md - Agent opportunities and skills
- Context_Engineering_Summary.md - 6-component prompt structure
- Claude_Skills_Summary.md - Reusable skills concept
- AI_Data_Analysis_Summary.md - ACHIEVE and DIG frameworks
- AI_Safety_Summary.md - NIST framework and risk categories
- Local_AI_Masterclass_Summary.md - Self-hosted AI infrastructure
- Agentic_AI_Course_Summary.md - Andrew Ng course concepts
- orh7kmzwkt2g1.jpeg - RAG evolution diagram
