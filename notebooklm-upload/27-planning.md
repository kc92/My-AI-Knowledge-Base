---
id: 27-planning
title: 27. Planning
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
  - research
reusability:
  universal: false
  conditional:
  - depends on project type
  customization_points: []
implementation_complexity: high
best_for:
- research
dependencies: []
related_patterns:
- planning
anti_patterns: []
code_template_id: 27-planning-template
tags:
- agent
- tools
- agentic_pattern
- workflow
last_updated: '2025-12-04T20:49:02.291721'
---

# 27. Planning

**TL;DR:** Break down a big goal into a step-by-step plan with milestones, dependencies, and constraints. Assign agents and tools, then execute each step, tracking progress and adapting as needed.

## When to Use

*   Goal-oriented workflows, especially with ambitious or complex goals.
*   Projects requiring a structured approach and task decomposition.
*   Scenarios where adaptability to new variables and environments is crucial.

## Where it Fits

*   Project management
*   Software development
*   Research projects
*   Strategic execution of complex tasks

## Pros

*   **Strategic Execution:** More clarity on what needs to be done, leading to efficient execution.
*   **Adaptability:** Workflow becomes more flexible to new variables and environments.
*   **Progress Tracking:** Enables monitoring of progress against milestones and clear checkpoints.

## Cons

*   **Setup Complexity:** Requires significant effort to define goals, milestones, dependencies, and constraints.
*   **Coordination Overhead:** Coordinating multiple agents and their tools can be challenging.
*   **Fallback Mechanism:** Needs robust mechanisms for handling failures or unexpected outcomes (e.g., analyzing new information, escalating issues).
*   **Initial Time Investment:** More time spent planning initially can delay immediate execution.

## Actual Applications

*   Developing a new software feature from concept to deployment.
*   Managing a complex scientific research initiative.
*   Coordinating a marketing campaign with multiple deliverables.
*   Building an automation workflow that integrates several services.