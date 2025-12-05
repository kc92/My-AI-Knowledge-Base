# 42. Agentic Design Patterns Transcript Summary

This document summarizes a 1-hour video that provides a plain English overview of 20 agentic design patterns, derived from a 400-page book by a Google engineer. The video aims to simplify complex architectural concepts into practical patterns that can solve real-world problems.

**Key Highlights:**

*   **Source:** Based on a comprehensive book on agentic design patterns by a Google engineer.
*   **Purpose:** To distill complex agentic architectures into easily understandable, practical patterns without jargon or extensive theory.
*   **Core Content:** Covers 20 distinct agentic design patterns, each with a TL;DR summary, use cases, applicability, pros, cons, and actual applications.
*   **Visuals:** The video (and associated free resources) includes visuals and workflows to explain each pattern.
*   **Practicality:** Each pattern is presented with an emphasis on its utility for solving specific problems.
*   **Free Resources:** Mention of a free repository containing all patterns, ASCII art breakdowns, and Mermaid diagrams for enhanced understanding.

**The 20 Agentic Design Patterns Covered:**

1.  **Prompt Chaining:** Breaking big tasks into smaller, validated steps.
2.  **Routing:** Directing requests to specialist agents based on intent.
3.  **Parallelization:** Splitting large jobs into independent chunks for simultaneous processing.
4.  **Reflection:** Iterative review and revision of initial drafts by a critic agent.
5.  **Tool Use:** Discovering, authorizing, and executing external tools for specific actions or information.
6.  **Planning:** Creating step-by-step plans with milestones, dependencies, and constraints for complex goals.
7.  **Multi-Agent Collaboration:** Specialized agents working together, coordinated by a manager, often with shared memory.
8.  **Memory Management:** Classifying and storing information as short-term, episodic, or long-term knowledge with metadata.
9.  **Learning & Adaptation:** Collecting feedback to update prompts, policies, or examples for continuous improvement.
10. **Goal Setting & Monitoring:** Defining measurable goals, tracking KPIs, and adapting plans as needed.
11. **Exception Handling & Recovery:** Catching errors, classifying them, and implementing recovery actions.
12. **Human-in-the-Loop:** Integrating human review, approval, or intervention at critical points.
13. **Retrieval (RAG):** Indexing documents to retrieve relevant information for grounded responses.
14. **Inter-Agent Communication:** Structured messaging between agents with defined protocols and security checks.
15. **Resource-Aware Optimization:** Routing tasks to appropriate (cost-effective/powerful) models based on complexity.
16. **Reasoning Techniques:** Choosing specific LLM methods (CoT, ToT, Self-Consistency, Debate) for complex problems.
17. **Evaluation & Monitoring:** Setting quality gates and continuously tracking accuracy, performance, cost, and drift in production.
18. **Guardrails & Safety:** Checking inputs/outputs for harmful content, PII, and injection attacks.
19. **Prioritization:** Scoring and re-ordering tasks based on value, risk, effort, and urgency in dynamic environments.
20. **Exploration & Discovery:** Broadly exploring knowledge spaces, identifying patterns, and probing promising leads for research.