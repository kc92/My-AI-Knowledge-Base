---
id: agentic_ai_patterns_guide
title: Agentic AI Patterns Guide (November 2025)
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
  - anthropic
  - python
  - rag
  maturity_level: advanced
  use_cases:
  - '1: Document Processing (Prompt Chaining)'
  - document processing
  - usage** - Multiple varied examples
  - code review
  - '2: Customer Service (Routing)'
reusability:
  universal: false
  conditional:
  - depends on project type
  customization_points: []
implementation_complexity: high
best_for:
- '1: Document Processing (Prompt Chaining)'
- document processing
- usage** - Multiple varied examples
dependencies: []
related_patterns:
- Multi-Agent Orchestration Guide
- MCP Tool Integration Guide
- Production Operations Guide
- Consolidated AI Workflow Model
- prompt-chaining
anti_patterns: []
code_template_id: agentic_ai_patterns_guide-template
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
last_updated: '2025-12-04T20:49:02.757816'
---

# Agentic AI Patterns Guide (November 2025)

A comprehensive guide to agentic AI design patterns, workflows, and best practices synthesizing insights from Tina Huang, Andrew Ng, Anthropic, and industry research.

---

## Key Sources

| Source | Focus | Key Contribution |
|--------|-------|------------------|
| **Tina Huang** | Practical implementation | Top 3 mistakes, production experience |
| **Andrew Ng** | Design patterns | 4 foundational patterns |
| **Anthropic** | Architecture principles | 5 workflow patterns, simplicity-first |
| **Industry (2025)** | Production patterns | 20+ enterprise workflow patterns |

---

## The Golden Rules

### From Tina Huang
> "The prompt is literally the thing that's going to make or break your agent."

### From Andrew Ng
> "The single biggest predictor of whether someone executes well is their ability to drive a disciplined process for evals and error analysis."

### From Anthropic
> "When building applications with LLMs, we recommend finding the simplest solution possible, and only increasing complexity when needed. This might mean not building agentic systems at all."

---

## Core Distinction: Workflows vs Agents

| Type | Definition | Control | Use When |
|------|------------|---------|----------|
| **Workflows** | LLMs orchestrated through predefined code paths | You control flow | Steps are predictable |
| **Agents** | LLMs dynamically direct their own processes | LLM controls flow | Steps are unpredictable |

---

## The Top 3 Mistakes (Tina Huang)

### 1. Over-Engineering

**The Problem:**
> "A really common mistake anyone with the 'engineer-brain' tends to make is build a really complex agentic system for a task that could probably be done faster manually or with a simple no-code automation."

**Signs You're Over-Engineering:**
- Building multi-agent systems for single-step tasks
- Using frameworks when direct API calls would work
- Adding "cool" features that don't improve outcomes

**The Fix:**
Before building, ask: "Does this actually need an agent?"

### 2. Bad Prompting

**The Problem:**
> "If you order a chef to follow a bad recipe, the food will be terrible no matter how great the chef is."

**Common Prompt Issues:**
- Vague instructions
- Missing context
- No examples
- Unclear output format

**The Fix:**
Invest significant time in prompt engineering before building system architecture.

### 3. Poor System Design

**The Problem:**
> "Huge complex AI agent systems which look 'cool' but are usually inefficient, fragile and difficult to debug."

**Signs of Poor Design:**
- No clear architecture diagram
- Can't explain data flow
- Difficult to debug failures
- No error handling strategy

**The Fix:**
Follow sound engineering principles. Select appropriate architecture before implementation.

---

## Andrew Ng's Four Design Patterns

### 1. Reflection

Agent examines its own output and improves it iteratively.

```python
def reflection_pattern(task: str, max_iterations: int = 3) -> str:
    output = generate(task)

    for i in range(max_iterations):
        critique = evaluate(output, task)
        if critique.is_satisfactory:
            break
        output = generate(task, previous=output, feedback=critique)

    return output
```

**When to Use:**
- Writing and content creation
- Code generation
- Analysis and reasoning tasks
- Any task with clear quality criteria

**Key Insight:** Two-agent implementation (generator + critic) often works better than self-reflection.

### 2. Tool Use

LLM decides which functions to call based on the task.

```python
tools = [
    {"name": "web_search", "description": "Search the web for information"},
    {"name": "calculator", "description": "Perform mathematical calculations"},
    {"name": "database_query", "description": "Query the member database"},
]

response = llm.generate(
    prompt=task,
    tools=tools,
    tool_choice="auto"
)
```

**When to Use:**
- Tasks requiring external data
- Actions in external systems
- Real-time information needs
- Multi-step operations

**Best Practices:**
- Document tools thoroughly (ACI matters as much as prompts)
- Include examples and edge cases
- Test extensively with varied inputs

### 3. Planning

LLM breaks down complex tasks into sub-tasks.

```python
def planning_pattern(complex_task: str) -> str:
    # Generate plan
    plan = llm.generate(f"Break this task into steps: {complex_task}")

    # Execute each step
    results = []
    for step in plan.steps:
        result = execute_step(step)
        results.append(result)

    # Synthesize results
    return synthesize(results)
```

**When to Use:**
- Complex multi-step problems
- Research tasks
- Project execution
- Any task requiring decomposition

**Variations:**
- Static planning (plan once, execute)
- Dynamic planning (replan based on results)
- Hierarchical planning (plans within plans)

### 4. Multi-Agent Collaboration

Multiple specialized agents work together on complex tasks.

```python
# Define specialized agents
researcher = Agent(role="Research specialist", tools=[web_search])
analyst = Agent(role="Data analyst", tools=[calculator, database])
writer = Agent(role="Content writer", tools=[])

# Orchestrate collaboration
def multi_agent_task(task: str) -> str:
    research = researcher.execute(f"Research: {task}")
    analysis = analyst.execute(f"Analyze: {research}")
    report = writer.execute(f"Write report on: {analysis}")
    return report
```

**When to Use:**
- Tasks requiring diverse expertise
- Complex workflows with distinct phases
- When single agent context window is insufficient

**Warning:** 80% of use cases should remain single-agent. Only add agents when clearly needed.

---

## Anthropic's Five Workflow Patterns

### 1. Prompt Chaining

Sequential steps where each LLM call processes previous output.

```
[Input] → [Step 1: Extract] → [Gate] → [Step 2: Transform] → [Step 3: Format] → [Output]
```

**Implementation:**

```python
def prompt_chain(document: str) -> dict:
    # Step 1: Extract key information
    extracted = llm.generate(f"Extract key facts from: {document}")

    # Gate: Validate extraction
    if not validate(extracted):
        return {"error": "Extraction failed validation"}

    # Step 2: Analyze
    analysis = llm.generate(f"Analyze these facts: {extracted}")

    # Step 3: Format output
    formatted = llm.generate(f"Format as JSON: {analysis}")

    return json.loads(formatted)
```

**Best For:**
- Fixed, decomposable subtasks
- When accuracy matters more than speed
- Document processing pipelines
- Data transformation workflows

**Key Feature:** Add programmatic gates between steps for quality control.

### 2. Routing

Classify inputs and direct to specialized handlers.

```
[Input] → [Classifier] → Route A: Technical Support
                       → Route B: Billing Questions
                       → Route C: General Inquiries
```

**Implementation:**

```python
def routing_pattern(query: str) -> str:
    # Classify the input
    classification = llm.generate(
        f"Classify this query into: technical, billing, general\nQuery: {query}"
    )

    # Route to specialized handler
    handlers = {
        "technical": technical_support_prompt,
        "billing": billing_specialist_prompt,
        "general": general_assistant_prompt
    }

    handler = handlers.get(classification, handlers["general"])
    return llm.generate(handler.format(query=query))
```

**Best For:**
- Customer service systems
- Complex tasks with distinct categories
- When specialized prompts improve quality
- Multi-domain knowledge bases

### 3. Parallelization

Run LLM calls simultaneously for speed or diversity.

**Variant A: Sectioning**
Break task into independent subtasks run in parallel.

```python
import asyncio

async def parallel_sectioning(document: str) -> dict:
    # Run independent analyses in parallel
    results = await asyncio.gather(
        analyze_sentiment(document),
        extract_entities(document),
        summarize_content(document),
        identify_topics(document)
    )

    return {
        "sentiment": results[0],
        "entities": results[1],
        "summary": results[2],
        "topics": results[3]
    }
```

**Variant B: Voting**
Run same task multiple times for diverse outputs.

```python
async def parallel_voting(task: str, num_votes: int = 3) -> str:
    # Generate multiple responses
    responses = await asyncio.gather(
        *[llm.generate(task) for _ in range(num_votes)]
    )

    # Aggregate (e.g., majority vote, best-of-n, synthesis)
    return aggregate_responses(responses)
```

**Best For:**
- When multiple perspectives increase confidence
- Independent subtasks that can run concurrently
- Code review (multiple reviewers)
- Content moderation

### 4. Orchestrator-Workers

Central LLM dynamically breaks down tasks and delegates to workers.

```
[Orchestrator] ──→ [Analyze Task]
       │
       ├──→ [Worker A] ──→ [Result A]
       ├──→ [Worker B] ──→ [Result B]
       └──→ [Worker C] ──→ [Result C]
                              │
              [Aggregate] ←───┘
```

**Implementation:**

```python
def orchestrator_workers(task: str) -> str:
    # Orchestrator analyzes and plans
    plan = orchestrator.generate(f"""
    Analyze this task and break it into subtasks:
    {task}

    Return a list of subtasks with worker assignments.
    """)

    # Delegate to workers
    results = []
    for subtask in plan.subtasks:
        worker = get_worker(subtask.type)
        result = worker.execute(subtask.description)
        results.append(result)

    # Orchestrator synthesizes
    final = orchestrator.generate(f"""
    Synthesize these results into a final answer:
    {results}
    """)

    return final
```

**Best For:**
- Unpredictable subtasks that can't be pre-defined
- Research and investigation tasks
- Complex analysis requiring multiple tools
- When task decomposition needs intelligence

### 5. Evaluator-Optimizer

One LLM generates, another provides iterative feedback.

```
[Generator] → [Output] → [Evaluator] → [Feedback]
     ↑                                      │
     └──────────── [Refine] ←───────────────┘
```

**Implementation:**

```python
def evaluator_optimizer(task: str, max_iterations: int = 3) -> str:
    output = generator.generate(task)

    for i in range(max_iterations):
        evaluation = evaluator.generate(f"""
        Evaluate this output for the task: {task}

        Output: {output}

        Provide:
        1. Score (1-10)
        2. Specific feedback for improvement
        3. Whether it passes (score >= 8)
        """)

        if evaluation.passes:
            return output

        output = generator.generate(f"""
        Improve this output based on feedback:

        Original: {output}
        Feedback: {evaluation.feedback}
        """)

    return output
```

**Best For:**
- Clear evaluation criteria exist
- Iterative refinement demonstrably improves results
- Writing and content tasks
- Code generation with tests

**Pro Tip:** Use different models for generator and evaluator (e.g., GPT-4 generates, DeepSeek evaluates).

---

## Multi-Agent Configurations

From Tina Huang's workshops:

### Sequential
Agents execute one after another in a fixed order.

```
[Agent A] → [Agent B] → [Agent C] → [Output]
```

### Hierarchical
Manager agent delegates to worker agents.

```
        [Manager]
       /    |    \
   [Worker] [Worker] [Worker]
```

### Parallel
Agents work simultaneously on different aspects.

```
    ┌─→ [Agent A] ─┐
[Input] → [Agent B] → [Aggregate]
    └─→ [Agent C] ─┘
```

### Hybrid
Combination of patterns based on task needs.

### Asynchronous
Agents communicate via message queues, not direct calls.

---

## Decision Framework

### Complexity Ladder

```
Level 0: Single LLM call with good prompt ← START HERE
Level 1: Prompt chaining (sequential steps)
Level 2: Routing (specialized handlers)
Level 3: Parallelization (concurrent execution)
Level 4: Orchestrator-workers (dynamic delegation)
Level 5: Multi-agent with memory (full autonomy)
```

**Rule:** Only climb when demonstrably needed.

### Pattern Selection Flowchart

```
Is it a single, well-defined step?
→ YES: Simple LLM call
→ NO: ↓

Can steps be predefined?
→ YES: Prompt Chaining or Routing
→ NO: ↓

Are subtasks independent?
→ YES: Parallelization
→ NO: ↓

Do you need dynamic task decomposition?
→ YES: Orchestrator-Workers
→ NO: ↓

Do you need iterative refinement?
→ YES: Evaluator-Optimizer
→ NO: ↓

Do you need multiple specialized roles?
→ YES: Multi-Agent
→ NO: Re-evaluate if you need an agent
```

---

## Implementation Best Practices

### Architecture

1. **Start simple** - Single LLM call with good prompt first
2. **Add complexity incrementally** - Only when it demonstrably improves outcomes
3. **Orchestrate with state machines** - Explicit states, transitions, retries, timeouts
4. **Design for modularity** - Agents as composable, specialized entities

### Prompts

1. **Invest heavily in prompts** - They make or break your agent
2. **Use formats from training data** - Not custom schemas
3. **Include examples and edge cases** - Show don't tell
4. **Specify output format clearly** - JSON schemas, templates

### Tools (ACI - Agent-Computer Interface)

1. **Document thoroughly** - As important as the prompt itself
2. **Include example usage** - Multiple varied examples
3. **Specify clear boundaries** - What it can and cannot do
4. **Apply poka-yoke** - Mistake-proof the interface
5. **Test extensively** - Many inputs, edge cases

### Evaluation

1. **Build evals first** - Before building the agent
2. **Use diverse test cases** - Happy path and edge cases
3. **Automate evaluation** - LLM-as-judge for subjective quality
4. **Track metrics over time** - Detect regression

### Memory

1. **Short-term memory** - Current conversation context
2. **Long-term memory** - Learning from past interactions
3. **Summarize aggressively** - Manage context window
4. **Retrieve selectively** - RAG for relevant context

---

## Common Anti-Patterns

### 1. Premature Multi-Agent
Adding agents without clear need.

**Fix:** Prove single agent is insufficient first.

### 2. Framework Obsession
Using complex frameworks for simple tasks.

**Fix:** Start with direct API calls. Add frameworks only when needed.

### 3. Prompt Neglect
Focusing on architecture over prompts.

**Fix:** Spend 50%+ of development time on prompts.

### 4. Missing Evals
Building without evaluation criteria.

**Fix:** Define success metrics before building.

### 5. Monolithic Memory
Single shared memory for all agents.

**Fix:** Separate short-term, long-term, and agent-specific memory.

### 6. Hidden Errors
Not surfacing failures to downstream agents.

**Fix:** Explicit error reporting in all agent responses.

---

## Industry Adoption (2025)

- **93%** of IT leaders plan to introduce autonomous AI agents within 2 years
- **50%** already piloting implementations
- **Deloitte prediction:** 25% of GenAI companies will launch agentic pilots by end of 2025, growing to 50% by 2027

---

## Practical Examples

### Example 1: Document Processing (Prompt Chaining)

```python
async def process_document(document: str) -> dict:
    # Step 1: Extract metadata
    metadata = await llm.generate(
        f"Extract title, author, date from:\n{document[:1000]}"
    )

    # Step 2: Summarize content
    summary = await llm.generate(
        f"Summarize in 3 sentences:\n{document}"
    )

    # Step 3: Extract key entities
    entities = await llm.generate(
        f"Extract people, organizations, locations:\n{document}"
    )

    # Step 4: Generate tags
    tags = await llm.generate(
        f"Generate 5 tags for:\n{summary}"
    )

    return {
        "metadata": metadata,
        "summary": summary,
        "entities": entities,
        "tags": tags
    }
```

### Example 2: Customer Service (Routing)

```python
async def handle_customer_query(query: str) -> str:
    # Classify intent
    intent = await llm.generate(f"""
    Classify this customer query:
    - technical_support
    - billing_inquiry
    - account_management
    - general_question

    Query: {query}
    """)

    # Route to specialized prompt
    prompts = {
        "technical_support": """You are a technical support specialist.
        Access to: troubleshooting guides, system status, escalation.
        Query: {query}""",

        "billing_inquiry": """You are a billing specialist.
        Access to: account balance, payment history, refund policy.
        Query: {query}""",

        # ... other specialized prompts
    }

    return await llm.generate(prompts[intent].format(query=query))
```

### Example 3: Research Task (Orchestrator-Workers)

```python
async def research_topic(topic: str) -> str:
    # Orchestrator plans the research
    plan = await orchestrator.generate(f"""
    Plan research on: {topic}

    Available workers:
    - web_researcher: searches and summarizes web content
    - data_analyst: analyzes numerical data
    - fact_checker: verifies claims

    Return JSON with subtasks and worker assignments.
    """)

    # Execute subtasks
    results = []
    for task in plan.subtasks:
        worker = workers[task.worker]
        result = await worker.execute(task.description)
        results.append({"task": task, "result": result})

    # Synthesize findings
    report = await orchestrator.generate(f"""
    Synthesize these research findings into a coherent report:
    {json.dumps(results, indent=2)}
    """)

    return report
```

---

## Related Documents

- [Multi-Agent Orchestration Guide](Multi_Agent_Orchestration_Guide.md) - Framework comparisons and production patterns
- [MCP Tool Integration Guide](MCP_Tool_Integration_Guide.md) - Tool design and protocols
- [Production Operations Guide](Production_Operations_Guide.md) - Error handling and monitoring
- [Consolidated AI Workflow Model](Consolidated_AI_Workflow_Model.md) - Overall framework

---

## Sources

### Primary Sources
- [Tina Huang - Top 3 Mistakes Building AI Agents](https://tinahuang.substack.com/p/the-top-3-mistakes-people-make-building)
- [Tina Huang - AI Agents Workshop](https://tinahuang.substack.com/p/building-ai-agents-workshop-going)
- [Andrew Ng - Agentic AI Course](https://www.deeplearning.ai/courses/agentic-ai/)
- [Anthropic - Building Effective Agents](https://www.anthropic.com/research/building-effective-agents)
- [Anthropic - Effective Context Engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)

### Industry Sources
- [Skywork - 20 Agentic Workflow Patterns 2025](https://skywork.ai/blog/agentic-ai-examples-workflow-patterns-2025/)
- [MarkTechPost - 9 Agentic Patterns 2025](https://www.marktechpost.com/2025/08/09/9-agentic-ai-workflow-patterns-transforming-ai-agents-in-2025/)
- [Vellum - 2025 Guide to AI Agent Workflows](https://www.vellum.ai/blog/agentic-workflows-emerging-architectures-and-design-patterns)
- [AWS - Agentic AI Patterns](https://docs.aws.amazon.com/prescriptive-guidance/latest/agentic-ai-patterns/introduction.html)
- [Spring AI - Agentic Patterns](https://spring.io/blog/2025/01/21/spring-ai-agentic-patterns/)
- [Microsoft Azure - Agent Factory](https://azure.microsoft.com/en-us/blog/agent-factory-the-new-era-of-agentic-ai-common-use-cases-and-design-patterns/)

### Educational Platforms
- [Lonely Octopus](https://www.lonelyoctopus.com/) - Tina Huang's AI education platform
- [DeepLearning.AI](https://www.deeplearning.ai/) - Andrew Ng's courses
