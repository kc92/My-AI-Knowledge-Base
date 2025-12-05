---
id: 45-mcp-protocol-update
title: 'The MCP Protocol: A New Approach with Docker'
category: tool_specific
portability: conditional
applicability:
  project_types:
  - agent
  - automation
  tech_stack:
  - anthropic
  maturity_level: beginner
  use_cases:
  - 'of how code mode can be used:'
  - research
  - 'Workflow: From GitHub to Notion'
reusability:
  universal: false
  conditional:
  - depends on project type
  customization_points: []
implementation_complexity: low
best_for:
- 'of how code mode can be used:'
- research
- 'Workflow: From GitHub to Notion'
dependencies: []
related_patterns:
- tool-use
anti_patterns: []
tags:
- tools
- context
- workflow
- tool_specific
- agent
last_updated: '2025-12-04T20:49:02.452600'
---

# The MCP Protocol: A New Approach with Docker

## The Problem with MCP

The MCP protocol, once a cornerstone of AI development, has become a significant challenge. Initially, developers ran only a few MCP servers locally. However, the landscape has evolved dramatically. Now, it's common to have hundreds of MCP servers running, with thousands of tools available at any given time. This explosion in scale has created several problems:

1.  **Trust and Security:** How do we know which MCP servers to trust?
2.  **Context Overload:** How can we avoid filling our context window with tool definitions that we might not even use in a given session?
3.  **Tool Discovery and Usage:** How can agents discover, configure, and use these tools efficiently and autonomously?

Cloudflare and Anthropic have both published research on this issue, and Docker has now implemented a solution.

## Docker's Solution: The MCP Gateway and Dynamic Tool Selection

Docker has introduced a new "dynamic mode" for using MCPs, which promises to save tokens, speed up agents, and enable new types of automation. This solution is built on two key components:

1.  **MCP Catalog:** Docker has created a catalog of verified MCP servers that users can trust. This catalog is integrated directly into Docker, making it easy to connect to and manage multiple MCP servers. Your MCP client (e.g., Claude Code) connects only to Docker, which then manages all the individual MCP servers. This solves the problem of trust.

2.  **MCP Gateway:** To address the context overload and tool discovery problems, Docker has implemented an MCP gateway. This gateway has pre-built tools that allow agents to autonomously use the MCP servers in the catalog. The gateway has context on all the connected tools and can dynamically bring only the necessary tool definitions into the context window. This prevents the context from becoming bloated with unused tool definitions.

To facilitate this, Docker has added new tools like `mcp find`, `mcp add`, and `mcp remove`, which allow agents to find, add, and remove MCP servers from the catalog by name or description.

## Code Mode: A New Paradigm for Tool Use

The most significant innovation in Docker's new approach is "code mode." This feature allows agents to write and execute code that calls other MCP tools. Instead of just calling pre-defined tools, the agent can create a new, custom tool in JavaScript that orchestrates calls to other MCP tools.

This has three main benefits:

1.  **Security:** The agent-written code runs in a sandbox (a Docker container), so it can't do any damage to your system.
2.  **Token and Tool Efficiency:** Instead of sending the definitions of all available tools to the model on every request, the model only needs to know about the single "code mode" tool. The agent can write a custom tool that uses only the specific tools it needs for a given task, and then reference that one tool in subsequent calls. This saves a significant amount of context.
3.  **State Persistence:** Data can be saved to a volume between tool calls, so it doesn't have to be sent to the model. For example, if you download a large dataset, it can be saved to a volume, and the model only needs to be told that the download was successful. The model can then read from the volume to perform operations on the data, and only the results, summaries, or error messages are sent back to the model.

### Example Workflow: From GitHub to Notion

Here's a practical example of how code mode can be used:

1.  **Discovering Tools:** The user wants to find new open-source tools to feature in videos. They use the `find GitHub repo` tool with different keywords to search for interesting repositories.
2.  **Creating a Custom Tool:** The user asks their agent (Claude Code) to combine these multiple tool calls into a single tool that searches for repos based on a list of keywords. The agent creates a `multi-search-repos` tool using code mode.
3.  **Executing the Tool:** The agent uses the `mcp exec` tool to run the new `multi-search-repos` tool, which returns a list of 29 unique repos.
4.  **Refining the Output:** Initially, all the results are returned directly to the context window. The user then tells the agent to write the results to a file and only return the description of the repos to the model. The agent modifies the tool to do this.
5.  **Chaining MCPs:** The user then finds the Notion MCP and connects to it. They ask the agent to create a tool that takes the GitHub search results and puts them directly into a Notion database.
6.  **The `GitHub to Notion` Tool:** The agent creates a `github-to-notion` tool that searches GitHub for repos and then populates a Notion database with the results, including the name, description, and date. The model only gets the name and description of each repository, while the rest of the information is saved in Notion.

## Getting Started

To get started with these new features, you need to:

1.  Update your Docker version.
2.  Enable the "Docker MCP toolkit" in the beta features section of your Docker settings.

Once you've done that, you'll have access to the MCP catalog and the new dynamic tool features. You can then connect your client and start building amazing workflows.
