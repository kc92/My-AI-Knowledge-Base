# 22. Prompt Chaining

**TL;DR:** Break a big task into smaller steps and run one after the other, with each step validating the output of the previous one.

## When to Use

*   Complex multi-step processes
*   Data transformation (e.g., dirty, unstandardized data)
*   Pipelines mixing generative AI and non-generative AI (e.g., Python/JavaScript)

## Where it Fits

*   Document processing
*   Data ETL (Extract, Transform, Load)
*   Code generation
*   Content creation

## Pros

*   **Modular:** Easily swap parts of the chain without breaking the entire flow (assuming similar expected input/output).
*   **Validation:** Each step validates output, catching failures early.
*   **Traceability:** Logs artifacts to track exactly where issues occur.

## Cons

*   **Context Explosion:** Carrying context across many steps can lead to large, expensive payloads, increasing hallucination likelihood.
*   **Error Propagation:** A mistake in an early step can be inherited by all subsequent steps.
*   **Slower:** Multiple points of inference (LLM interventions) mean increased processing time.
*   **Diminishing Returns:** Too many steps can lead to overthinking and hallucination.

## Actual Applications

*   Legal document analysis
*   E-commerce product descriptions
*   Academic research assistance
*   Report generation