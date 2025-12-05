---
id: 40-prioritization
title: 40. Prioritization
category: agentic_pattern
pattern_type: workflow
portability: conditional
applicability:
  project_types:
  - agent
  - automation
  tech_stack: []
  maturity_level: advanced
  use_cases:
  - customer service
reusability:
  universal: false
  conditional:
  - depends on project type
  customization_points: []
implementation_complexity: high
best_for:
- customer service
dependencies: []
related_patterns:
- routing
anti_patterns: []
code_template_id: 40-prioritization-template
tags:
- llm
- tools
- agentic_pattern
- context
- agent
last_updated: '2025-12-04T20:49:02.399051'
---

# 40. Prioritization

**TL;DR:** Score tasks based on factors like value, risk, effort, and urgency, building a dependency graph, and dynamically re-ordering task execution as priorities shift in response to environmental changes or task completion.

## When to Use

*   In dynamic environments where initial plans may quickly become outdated due to new information or changing circumstances.
*   For task management systems dealing with a continuous stream of varied tasks.
*   When efficient allocation of resources and timely completion of critical tasks are paramount.

## Where it Fits

*   Task management systems (e.g., project management, personal productivity tools)
*   Customer service (e.g., triage and routing of support tickets)
*   Manufacturing (e.g., optimizing production schedules)
*   Healthcare (e.g., emergency room triage systems)
*   DevOps (e.g., prioritizing incident response, deployment pipelines)

## Pros

*   **Adaptability:** Enables the system to respond effectively to changing conditions and new information.
*   **Transparency:** Provides a clear, data-driven rationale for task ordering and execution.
*   **Efficiency:** Ensures that the most critical or impactful tasks are addressed first.
*   **Resource Optimization:** Helps allocate resources effectively to tasks with the highest priority.

## Cons

*   **Context Switching Overhead:** Recalculating priorities and reassessing the state after each action can introduce significant overhead, especially with LLM-based agents.
*   **Determinism Challenges:** Ensuring a deterministic way to assess priority shifts is crucial, as non-deterministic LLMs can lead to inconsistent behavior.
*   **Complexity of Scoring:** Designing a robust and fair scoring formula (value x effort x urgency x risk) that accurately reflects priorities is challenging.
*   **Dependency Graph Maintenance:** Building and maintaining accurate dependency graphs for a large number of tasks can be resource-intensive.
*   **Edge Cases:** Dynamic environments often present unique edge cases that the prioritization system must be able to handle or escalate appropriately.

## Actual Applications

*   Emergency room triage systems prioritizing patients based on severity.
*   Agile project management tools dynamically adjusting sprint backlogs.
*   Automated support systems prioritizing customer issues by impact and urgency.
*   Supply chain management systems optimizing order fulfillment based on various factors.