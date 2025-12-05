# 23. Routing

**TL;DR:** Analyze incoming requests and send them to the appropriate specialist agent based on their needs. If unsure, ask clarifying questions.

## When to Use

*   When handling requests across multiple domains (e.g., technical support, sales, accounting).
*   To distribute tasks to agents with specific specializations.
*   When certain tools should only be invoked by specific paths or departments.
*   To prevent agents from using tools they shouldn't or misfiring.

## Where it Fits

*   Customer service
*   Enterprise automations
*   Healthcare triage (e.g., voice agent routing to specific departments, booking, answering FAQs)

## Pros

*   **Specialization:** Directs tasks to agents best equipped to handle them.
*   **Scalability:** Efficiently handles a diverse range of requests.
*   **Efficiency:** Reduces misfires and ensures tasks are handled by the correct agent/tool.

## Cons

*   **Wrong Path Routing:** Possibility of routing to the incorrect agent or department.
*   **Prompting Issues:** If the routing prompt isn't well-tested, it might misinterpret requests.
*   **Hallucination Risk:** LLM-generated confidence scores can be unreliable.
*   **Prone to Edge Cases:** Difficult to properly tag and route unusual or novel requests, potentially requiring human intervention.

## Actual Applications

*   Customer service platforms
*   Healthcare front-end reception (voice agents)