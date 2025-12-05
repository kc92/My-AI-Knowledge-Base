---
id: agentic_ai_course_summary
title: Key Concepts of Agentic AI (Based on Andrew Ng's Course)
category: agentic_pattern
pattern_type: integration
portability: universal
applicability:
  project_types:
  - agent
  - automation
  tech_stack:
  - anthropic
  maturity_level: beginner
  use_cases:
  - research
  - executes **multiple steps** to complete a complex task, going beyond a single
    input-output exchange
  - Ground Truth:** The "correct" answer is unique for each input (e
  - Ground Truth:**
reusability:
  universal: true
  conditional: []
  customization_points: []
implementation_complexity: low
best_for:
- research
- executes **multiple steps** to complete a complex task, going beyond a single input-output
  exchange
- Ground Truth:** The "correct" answer is unique for each input (e
dependencies: []
related_patterns:
- reflection
- tool-use
- planning
- multi-agent
anti_patterns: []
code_template_id: agentic_ai_course_summary-template
tags:
- llm
- agentic_pattern
- tools
- context
- workflow
- agent
- prompt
last_updated: '2025-12-04T20:49:02.721703'
---

# Key Concepts of Agentic AI (Based on Andrew Ng's Course)

This document summarizes the core building blocks, design patterns, and practical methodologies for creating Agentic AI systems as presented in the summary of Andrew Ng's course.

## 1. What is Agentic AI?

- **Core Idea:** A process where an AI-based application executes **multiple steps** to complete a complex task, going beyond a single input-output exchange.
- **The Spectrum of Autonomy:** Agentic AI is not a binary "agent vs. non-agent" state but a spectrum.
    - **Less Autonomous:** The workflow follows clear, predefined steps. This offers more control and predictable results.
    - **More Autonomous:** The agent is given a set of tools and has the freedom to decide its own sequence of actions. This can produce more creative or powerful results but with less control and predictability.

---

## 2. The Three Building Blocks of Agentic AI

Every agentic system is composed of three fundamental components:

1.  **Models:** The core AI models that provide intelligence. This includes Large Language Models (LLMs) as well as other specialized models (e.g., for image or audio generation).
2.  **Tools:** External functions and capabilities that allow the agent to interact with the outside world, overcoming the inherent limitations of the model.
    - Examples: Web search, database queries, code execution, interacting with software via APIs.
3.  **Evaluations (Evals):** The critical component for systematic improvement. Evals are mechanisms to assess the performance of the agent, allowing developers to measure progress and target specific weaknesses.

---

## 3. Agentic Design Patterns

These are common, reusable structures for designing agentic workflows. The course covers four key patterns, moving from less to more autonomous.

### Less Autonomous Patterns

1.  **Reflection:**
    - **Concept:** The agent produces an initial output, and then is prompted to critique or "reflect" on its own work to create an improved second version.
    - **Analogy:** Asking a person to write a draft, then review and revise it. It's a simple but powerful way to improve quality.

2.  **Tool Use:**
    - **Concept:** Explicitly giving an agent access to a set of tools to perform tasks it cannot do on its own.
    - **Implementation:** The agent must be told what tools it has and what they do, typically via a system prompt. Tool access can be provided through custom code (functions) or standardized protocols like Anthropic's **MCP (Model Context Protocol)**.

### More Autonomous (Experimental) Patterns

3.  **Planning:**
    - **Concept:** For tasks where the solution path is not obvious, the agent first creates a dynamic, step-by-step **plan** to solve the problem, and then executes that plan.
    - **Key Trait:** The plan is not predetermined by the developer; the agent generates it based on the specific query and its available tools. This allows for great flexibility but makes troubleshooting harder.

4.  **Multi-Agent Systems:**
    - **Concept:** Decomposing a complex task by assigning different roles or specializations to multiple distinct agents that collaborate to produce a final result.
    - **Analogy:** Instead of one person doing everything in a company, you have specialists (e.g., a researcher, a designer, a writer). This division of labor can lead to a higher quality outcome.

---

## 4. The Framework for Evaluations (Evals)

Evals are crucial for moving from a prototype to a reliable system. The course categorizes evals along two axes, creating a 2x2 matrix.

### The Two Axes of Evaluation

1.  **Objective vs. Subjective:**
    - **Objective:** The evaluation has a clear, binary, right/wrong answer (e.g., an extracted date either matches the source or it doesn't). Often automatable with code.
    - **Subjective:** The evaluation is based on quality, which is a matter of judgment (e.g., "How good is this essay?"). Often requires an **"LM as a Judge"**.

2.  **With vs. Without Per-Example Ground Truth:**
    - **With Per-Example Ground Truth:** The "correct" answer is unique for each input (e.g., every invoice has its own specific due date).
    - **Without Per-Example Ground Truth (Universal Standard):** A single, universal rule applies to all outputs (e.g., the marketing copy must *always* be under 10 words).

### The Four Types of Evals

1.  **Objective + Per-Example Ground Truth:**
    - *Example:* Checking if the `due_date` extracted from an invoice matches the actual `due_date` on that specific invoice.

2.  **Objective + No Per-Example Ground Truth:**
    - *Example:* Checking if the generated marketing copy is under a universal limit of 10 words.

3.  **Subjective + Per-Example Ground Truth:**
    - *Example:* Evaluating a research essay on black holes by checking if it contains specific "golden" talking points relevant only to that topic (e.g., "event horizon"). Requires an LM as a Judge.

4.  **Subjective + No Per-Example Ground Truth:**
    - *Example:* Grading a generated graph based on a universal rubric (e.g., "Does it have axis labels?", "Are colors easy to see?"). Requires an LM as a Judge.

### "LM as a Judge"

This technique uses another LLM, given a specific rubric or set of criteria, to score the output of an agent. It is the standard method for automating subjective evaluations.
