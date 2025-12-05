---
id: 25-reflection
title: 25. Reflection
category: agentic_pattern
pattern_type: architecture
portability: conditional
applicability:
  project_types:
  - agent
  - rag
  tech_stack: []
  maturity_level: advanced
  use_cases:
  - code review
  - content generation
reusability:
  universal: false
  conditional:
  - depends on project type
  customization_points: []
implementation_complexity: high
best_for:
- code review
- content generation
dependencies: []
related_patterns:
- reflection
anti_patterns: []
code_template_id: 25-reflection-template
tags:
- llm
- rag
- agent
- agentic_pattern
last_updated: '2025-12-04T20:49:02.278723'
---

# 25. Reflection

**TL;DR:** Generate a first draft, have a critic review it against quality standards, then revise and improve based on feedback. Repeat until quality standards are met.

## When to Use

*   When strict quality control is required.
*   For complex reasoning tasks where iterative refinement is beneficial.
*   For creative tasks where you want to leverage LLM creativity but ensure a polished, predictable result.
*   To continuously improve output quality over multiple iterations.

## Where it Fits

*   Content generation (marketing copy, articles, legal documents, academic writing)
*   Product descriptions (e.g., for e-commerce stores)
*   Code review and refinement
*   Design and creative processes

## Pros

*   **Quality Focused:** Ensures outputs meet predefined quality standards.
*   **Iterative Improvement:** Allows for continuous refinement based on feedback.
*   **Reduced Hallucination:** By having a critic agent, it reduces the likelihood of unpredicted or chaotic results.

## Cons

*   **Cost:** Multiple iterations and LLM inferences can be expensive.
*   **API Throttling:** Rapid, repeated requests can lead to API timeouts or rate limits.
*   **Max Count Requirement:** Needs a defined maximum number of retries to prevent endless loops.
*   **Error Propagation:** If the critic agent or rubric has flaws, it can lead to incorrect revisions or missed issues.

## Actual Applications

*   Legal document writing
*   Academic paper drafting
*   E-commerce product description generation
*   Automated content creation for various platforms