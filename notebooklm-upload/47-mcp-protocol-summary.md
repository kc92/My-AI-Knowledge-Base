---
id: 47-mcp-protocol-summary
title: 'Summary: The MCP Protocol: A New Approach with Docker'
category: tool_specific
portability: conditional
applicability:
  project_types:
  - agent
  - automation
  tech_stack: []
  maturity_level: intermediate
  use_cases: []
reusability:
  universal: false
  conditional:
  - depends on project type
  customization_points: []
implementation_complexity: medium
best_for: []
dependencies: []
related_patterns: []
anti_patterns: []
tags:
- agent
- tools
- tool_specific
- context
last_updated: '2025-12-04T20:49:02.473314'
---

# Summary: The MCP Protocol: A New Approach with Docker

This document summarizes the key points from the transcript "The MCP Protocol: A New Approach with Docker."

## The Problem with MCP

The MCP protocol has become a victim of its own success. The proliferation of MCP servers and tools has led to several challenges:

-   **Trust:** It's difficult to know which MCP servers are trustworthy.
-   **Context Overload:** The context window of AI agents gets filled with tool definitions that may not even be used.
-   **Tool Discovery:** Agents struggle to discover, configure, and use tools efficiently and autonomously.

## Docker's Solution

Docker has introduced a new "dynamic mode" for MCPs that addresses these challenges through two key components:

1.  **MCP Catalog:** A catalog of verified, trustworthy MCP servers integrated into Docker.
2.  **MCP Gateway:** A centralized hub that manages all MCP servers. The agent connects only to the gateway, which dynamically provides the necessary tool definitions, thus avoiding context overload.

## Code Mode

"Code mode" is a new feature that allows agents to write and execute JavaScript code that calls other MCP tools. This offers several benefits:

-   **Security:** Agent-written code runs in a sandbox, preventing it from damaging the system.
-   **Efficiency:** The agent only needs to know about the "code mode" tool, which significantly reduces the context size.
-   **State Persistence:** Data can be saved to a volume between tool calls, so it doesn't need to be sent to the model, further reducing context and improving efficiency.

This new approach from Docker promises to save tokens, speed up agents, and enable a new generation of powerful and efficient AI automations.
