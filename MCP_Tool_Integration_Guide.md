# MCP & Tool Integration Guide (November 2025)

A comprehensive guide to the Model Context Protocol (MCP) and AI tool integration patterns for production systems.

---

## Overview

The **Model Context Protocol (MCP)** is an open standard introduced by Anthropic (November 2024) that enables secure, standardized connections between AI systems and external tools, data sources, and services.

### June 2025 Specification Updates
- OAuth 2.1 standardized authorization
- Structured tool outputs
- Elicitation for server-initiated user interactions
- PKCE mandated for all clients

### Industry Adoption
- **OpenAI** (March 2025): Integrated across ChatGPT desktop, Agents SDK
- **Google DeepMind** (April 2025): MCP support in Gemini models

---

## MCP vs Function Calling vs A2A

| Feature | Function Calling | MCP | A2A |
|---------|-----------------|-----|-----|
| **Primary Use** | Model-to-tool | Model-to-tool (standardized) | Agent-to-agent |
| **Standardization** | Vendor-specific | Open standard | Open standard |
| **Architecture** | In-process | Client-server | Peer-to-peer |
| **Portability** | Low (vendor lock-in) | High (provider-agnostic) | High |

### When to Use Each

**Function Calling:**
- Simple prototypes with 2-3 functions
- Single-provider applications
- Quick integrations without reuse needs

**MCP:**
- Multi-model or multi-provider support
- Tools shared across applications
- Enterprise environments requiring governance
- Complex integrations with multiple data sources

**A2A (Agent-to-Agent):**
- Multiple specialized agents collaborating
- Cross-framework agent communication
- Dynamic task delegation

---

## MCP Architecture

### Core Primitives

1. **Tools** - Functions the AI can execute
2. **Resources** - Data sources the AI can access
3. **Prompts** - Templates for structured interactions

### Communication

- **Protocol:** JSON-RPC 2.0
- **Transports:** stdio (local), HTTP with SSE (remote)
- **Inspired by:** Language Server Protocol (LSP)

---

## Implementation Examples

### Python Server (FastMCP)

```python
from mcp.server.fastmcp import FastMCP

# Create server instance
mcp = FastMCP("weather_server")

@mcp.tool()
async def get_weather(city: str, units: str = "celsius") -> str:
    """Get current weather for a city.

    Args:
        city: Name of the city
        units: Temperature units (celsius/fahrenheit)
    """
    # Implementation here
    weather_data = await fetch_weather_api(city)
    return f"Weather in {city}: {weather_data['temp']}{units[0].upper()}"

@mcp.resource("config://settings")
def get_settings() -> str:
    """Return application settings."""
    return '{"theme": "dark", "language": "en"}'

if __name__ == "__main__":
    mcp.run(transport="stdio")
```

### TypeScript Server

```typescript
import { Server } from "@modelcontextprotocol/sdk/server/index.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";

const server = new Server({
  name: "example-server",
  version: "1.0.0"
}, {
  capabilities: { tools: {} }
});

server.setRequestHandler("tools/list", async () => ({
  tools: [{
    name: "calculate",
    description: "Perform mathematical calculations",
    inputSchema: {
      type: "object",
      properties: {
        expression: { type: "string", description: "Math expression" }
      },
      required: ["expression"]
    }
  }]
}));

server.setRequestHandler("tools/call", async (request) => {
  const { name, arguments: args } = request.params;
  if (name === "calculate") {
    const result = evaluateExpression(args.expression);
    return { content: [{ type: "text", text: String(result) }] };
  }
});

const transport = new StdioServerTransport();
await server.connect(transport);
```

### Python Client

```python
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def main():
    server_params = StdioServerParameters(
        command="python",
        args=["weather_server.py"]
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # List available tools
            tools = await session.list_tools()

            # Call a tool
            result = await session.call_tool(
                "get_weather",
                arguments={"city": "London"}
            )
            print(result)
```

---

## Tool Design Best Practices

### 1. Clear, Descriptive Names

```python
# Good
@mcp.tool()
async def get_user_by_email(email: str) -> dict:
    ...

# Avoid
@mcp.tool()
async def get_user(param: str) -> dict:
    ...
```

### 2. Comprehensive Docstrings

```python
@mcp.tool()
async def search_documents(
    query: str,
    max_results: int = 10,
    file_types: list[str] | None = None
) -> dict:
    """Search documents in the knowledge base.

    Returns matching documents with relevance scores.
    Use this when the user needs to find specific information
    or documents by keyword or semantic search.

    Args:
        query: Search query (supports natural language)
        max_results: Maximum number of results to return (1-100)
        file_types: Filter by file extensions (e.g., ["pdf", "docx"])

    Returns:
        Dictionary with 'results' array and 'total_count'
    """
```

### 3. Input Validation

```python
@mcp.tool()
async def search_documents(query: str, max_results: int = 10) -> dict:
    # Validate inputs at entry
    if not query.strip():
        raise ValueError("Query cannot be empty")
    max_results = min(max(1, max_results), 100)  # Clamp to valid range

    # Implementation
    ...
```

### 4. Agent-Centric Design

Remember: the agent calls your tool, not the user directly.

```python
# Provide actionable error messages
try:
    result = await database.query(sql)
except ConnectionError:
    return {
        "error": "Database connection failed",
        "suggestion": "Try again in a few moments or check database status"
    }
```

### 5. Consistent Response Format

```python
# Always return structured, predictable responses
return {
    "success": True,
    "data": results,
    "metadata": {
        "total_count": len(results),
        "query_time_ms": elapsed
    }
}
```

---

## Error Handling

### The `isError` Flag Pattern

```python
from mcp.types import CallToolResult, TextContent

@mcp.tool()
async def risky_operation(input: str) -> CallToolResult:
    try:
        result = await perform_operation(input)
        return CallToolResult(
            content=[TextContent(type="text", text=str(result))]
        )
    except ValidationError as e:
        return CallToolResult(
            isError=True,
            content=[TextContent(
                type="text",
                text=f"Invalid input: {e}. Please provide a valid value."
            )]
        )
    except ExternalServiceError as e:
        return CallToolResult(
            isError=True,
            content=[TextContent(
                type="text",
                text=f"Service unavailable: {e}. Try again in a few moments."
            )]
        )
```

### Retry Strategy

```python
import asyncio
from functools import wraps

def with_retry(max_retries=3, base_delay=1.0, backoff=2.0):
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            last_error = None
            for attempt in range(max_retries):
                try:
                    return await func(*args, **kwargs)
                except (ConnectionError, TimeoutError) as e:
                    last_error = e
                    if attempt < max_retries - 1:
                        delay = base_delay * (backoff ** attempt)
                        await asyncio.sleep(delay)
            raise last_error
        return wrapper
    return decorator

@mcp.tool()
@with_retry(max_retries=3)
async def fetch_external_data(url: str) -> str:
    """Fetch data with automatic retry on transient failures."""
    return await http_client.get(url)
```

---

## Security Best Practices

### Authentication (OAuth 2.1)

```python
from mcp.server.fastmcp import FastMCP
from mcp.server.auth import OAuth2Config

mcp = FastMCP("secure_server")

oauth_config = OAuth2Config(
    issuer="https://auth.example.com",
    audience="mcp-server",
    scopes=["read", "write"]
)

@mcp.tool(auth=oauth_config)
async def sensitive_operation(data: str) -> str:
    """Requires authentication."""
    return f"Processed: {data}"
```

### Key Security Practices

1. **Session Security**
   - Use secure, non-deterministic session IDs (UUIDs)
   - Rotate/expire session IDs regularly
   - Never use sessions for authentication alone

2. **Token Security**
   - Avoid token passthrough (explicitly forbidden)
   - Use short-lived, scoped tokens
   - Implement Resource Indicators

3. **Authorization**
   - Implement RBAC (Role-Based Access Control)
   - Apply zero-trust principles
   - Use per-request authorization

4. **Sandboxing**
   - Run code execution in secure containers
   - Enforce resource limits
   - Restrict network access where appropriate

5. **Monitoring**
   - Log all MCP tool invocations
   - Centralize logs in SIEM
   - Track permission grants and usage

### Anti-Patterns to Avoid

- Token passthrough without validation
- Static tokens instead of scoped access
- Missing input validation
- Overly permissive default permissions

---

## Available MCP Servers

### Official Reference Servers

| Server | Description |
|--------|-------------|
| **Filesystem** | Secure file operations with configurable access |
| **GitHub** | Repository management, issues, PRs |
| **PostgreSQL** | Read-only database access with schema inspection |
| **SQLite** | Database interaction and BI capabilities |
| **Redis** | Key-value store operations |

### Popular Community Servers

- **Slack** - Messaging and channel management
- **Google Drive** - File access and search
- **Notion** - Document and database access
- **Puppeteer** - Browser automation
- **Docker** - Container management

### Resources

- Official servers: [github.com/modelcontextprotocol/servers](https://github.com/modelcontextprotocol/servers)
- Curated list: [github.com/punkpeye/awesome-mcp-servers](https://github.com/punkpeye/awesome-mcp-servers)
- Docker MCP Catalog: A collection of verified MCP servers available through the Docker MCP Gateway.

---

## Provider-Specific Patterns

### OpenAI Function Calling

```python
from openai import OpenAI

client = OpenAI()

response = client.chat.completions.create(
    model="gpt-4o",
    messages=[{"role": "user", "content": "Get weather for London"}],
    tools=[{
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get weather for a location",
            "strict": True,  # Enable structured outputs
            "parameters": {
                "type": "object",
                "properties": {
                    "location": {"type": "string"},
                    "units": {"type": "string", "enum": ["celsius", "fahrenheit"]}
                },
                "required": ["location", "units"],
                "additionalProperties": False
            }
        }
    }],
    tool_choice="auto"
)
```

### Anthropic Tool Use

```python
import anthropic

client = anthropic.Anthropic()

response = client.messages.create(
    model="claude-sonnet-4-5-20250929",
    max_tokens=1024,
    tools=[{
        "name": "get_weather",
        "description": "Get weather for a location",
        "input_schema": {
            "type": "object",
            "properties": {
                "location": {"type": "string", "description": "City name"},
                "units": {"type": "string", "enum": ["celsius", "fahrenheit"]}
            },
            "required": ["location"]
        }
    }],
    messages=[{"role": "user", "content": "What's the weather in Paris?"}]
)

# Handle tool use
for block in response.content:
    if block.type == "tool_use":
        tool_name = block.name
        tool_input = block.input
        # Execute tool and return result
```

---

## Tool Orchestration Patterns

### Sequential

```python
async def research_and_summarize(topic: str):
    # Step 1: Search
    search_results = await call_tool("search_web", {"query": topic})

    # Step 2: Fetch content
    content = await call_tool("fetch_url", {"url": search_results[0]})

    # Step 3: Summarize
    summary = await call_tool("summarize_text", {"text": content})

    return summary
```

### Parallel

```python
import asyncio

async def gather_information(entity: str):
    results = await asyncio.gather(
        call_tool("search_news", {"query": entity}),
        call_tool("search_financial", {"query": entity}),
        call_tool("search_social", {"query": entity}),
    )
    return merge_results(results)
```

### Circuit Breaker

```python
class CircuitBreaker:
    def __init__(self, failure_threshold=5, reset_timeout=60):
        self.failures = 0
        self.threshold = failure_threshold
        self.timeout = reset_timeout
        self.state = "closed"
        self.last_failure = None

    async def call(self, func, *args, **kwargs):
        if self.state == "open":
            if time.time() - self.last_failure > self.timeout:
                self.state = "half-open"
            else:
                raise CircuitOpenError("Circuit breaker is open")

        try:
            result = await func(*args, **kwargs)
            if self.state == "half-open":
                self.state = "closed"
                self.failures = 0
            return result
        except Exception as e:
            self.failures += 1
            self.last_failure = time.time()
            if self.failures >= self.threshold:
                self.state = "open"
            raise
```

---

## Implementation Checklist

### Basic Setup
- [ ] Choose transport (stdio for local, HTTP for remote)
- [ ] Define tools with clear schemas and docstrings
- [ ] Implement error handling with `isError` flag
- [ ] Test tools individually

### Production Ready
- [ ] Add authentication (OAuth 2.1)
- [ ] Set up monitoring and logging
- [ ] Apply resource limits and sandboxing
- [ ] Test error paths and edge cases
- [ ] Document tool behavior

### Enterprise
- [ ] RBAC implementation
- [ ] Audit logging
- [ ] Rate limiting
- [ ] Multi-tenant isolation

---

## Structured Outputs & Constrained Decoding

Ensure LLM outputs conform to specific formats (JSON, regex, grammar) for reliable tool integration and data extraction.

### Why Structured Outputs Matter

- **Parsing reliability:** Avoid JSON errors breaking pipelines
- **Tool integration:** Ensure parameters match expected schema
- **Data extraction:** Consistent field extraction from documents
- **Type safety:** Validate outputs against schemas

### vLLM Implementation

```python
from vllm import LLM, SamplingParams

llm = LLM(model="meta-llama/Llama-3.1-70B-Instruct")

# JSON Schema constraint
sampling_params = SamplingParams(
    temperature=0.7,
    guided_json={
        "type": "object",
        "properties": {
            "risk_score": {"type": "number", "minimum": 0, "maximum": 1},
            "factors": {"type": "array", "items": {"type": "string"}},
            "recommendation": {"type": "string", "enum": ["approve", "deny", "review"]}
        },
        "required": ["risk_score", "factors", "recommendation"]
    }
)

output = llm.generate(
    ["Analyze this loan application: ..."],
    sampling_params
)
# Output guaranteed to be valid JSON matching schema
```

### Constraint Types

#### 1. JSON Schema

```python
# Full JSON schema support
guided_json = {
    "type": "object",
    "properties": {
        "name": {"type": "string"},
        "amount": {"type": "number"},
        "approved": {"type": "boolean"}
    }
}
```

#### 2. Regex Pattern

```python
# Phone number format
sampling_params = SamplingParams(
    guided_regex=r"\(\d{3}\) \d{3}-\d{4}"
)
```

#### 3. Choice Constraint

```python
# Must be exactly one of these values
sampling_params = SamplingParams(
    guided_choice=["approve", "deny", "escalate"]
)
```

#### 4. Context-Free Grammar

```python
# Complex nested structures
sampling_params = SamplingParams(
    guided_grammar="""
        start: object
        object: "{" pairs "}"
        pairs: pair ("," pair)*
        pair: string ":" value
        value: string | number | "true" | "false"
    """
)
```

### Backend Options

| Backend | Best For | Performance |
|---------|----------|-------------|
| **XGrammar** | Default, fastest | Pushdown automaton batching |
| **Outlines** | Compatibility | Wide format support |
| **lm-format-enforcer** | Simple constraints | Low overhead |

### NVIDIA NIM Support

```python
from openai import OpenAI

client = OpenAI(base_url="http://localhost:8000/v1")

response = client.chat.completions.create(
    model="meta/llama3-70b-instruct",
    messages=[{"role": "user", "content": "Extract loan data..."}],
    extra_body={
        "guided_json": loan_schema
    }
)
```

### Credit Union Use Cases

**Loan Document Extraction:**
```python
extraction_schema = {
    "type": "object",
    "properties": {
        "applicant_name": {"type": "string"},
        "income": {"type": "number"},
        "employer": {"type": "string"},
        "employment_length_months": {"type": "integer"},
        "document_type": {"type": "string", "enum": ["W2", "paystub", "tax_return"]}
    },
    "required": ["applicant_name", "income", "document_type"]
}
```

**Adverse Action Reasons:**
```python
adverse_action_schema = {
    "type": "object",
    "properties": {
        "reasons": {
            "type": "array",
            "items": {"type": "string"},
            "minItems": 1,
            "maxItems": 4
        },
        "primary_reason": {"type": "string"}
    }
}
```

### Sources
- [vLLM Structured Outputs](https://docs.vllm.ai/en/v0.8.2/features/structured_outputs.html)
- [NVIDIA NIM Structured Generation](https://docs.nvidia.com/nim/large-language-models/latest/structured-generation.html)

---

## Related Documents

- [Multi-Agent Orchestration Guide](Multi_Agent_Orchestration_Guide.md) - Agent patterns
- [Production Operations Guide](Production_Operations_Guide.md) - Error handling and monitoring
- [Consolidated AI Workflow Model](Consolidated_AI_Workflow_Model.md) - Overall framework

---

## Sources

- [MCP Specification 2025-06-18](https://modelcontextprotocol.io/specification/2025-06-18)
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
- [MCP Security Best Practices](https://modelcontextprotocol.io/specification/2025-06-18/basic/security_best_practices)
- [Tool Use with Claude](https://docs.anthropic.com/en/docs/agents-and-tools/tool-use/overview)
- [OpenAI Function Calling](https://platform.openai.com/docs/guides/function-calling)
- [MCP vs Function Calling](https://www.descope.com/blog/post/mcp-vs-function-calling)

---

## Docker's MCP Gateway and Dynamic Tooling

Docker has introduced a new approach to MCP that addresses the challenges of trust, context overload, and tool discovery. This is achieved through the MCP Gateway and a new "code mode."

### The MCP Gateway

The MCP Gateway acts as a centralized hub for all your MCP servers. Instead of connecting your agent to multiple servers, you connect it to the Docker MCP Gateway, which then manages all the individual servers. This has two main benefits:

1.  **Trust:** The gateway is integrated with Docker's MCP Catalog, a collection of verified MCP servers that you can trust.
2.  **Context Overload:** The gateway has context on all the connected tools and can dynamically bring only the necessary tool definitions into the context window. This prevents your context from becoming bloated with unused tool definitions.

### Dynamic Tool Selection

The MCP Gateway enables agents to dynamically discover and use tools from the MCP catalog. This is facilitated by new tools like `mcp find`, `mcp add`, and `mcp remove`, which allow agents to find, add, and remove MCP servers from the catalog by name or description.

### Code Mode

Code mode is a new paradigm for tool use that allows agents to write and execute code that calls other MCP tools. Instead of just calling pre-defined tools, the agent can create a new, custom tool in JavaScript that orchestrates calls to other MCP tools. This has three main benefits:

1.  **Security:** The agent-written code runs in a sandbox (a Docker container), so it can't do any damage to your system.
2.  **Token and Tool Efficiency:** The model only needs to know about the single "code mode" tool, which saves a significant amount of context.
3.  **State Persistence:** Data can be saved to a volume between tool calls, so it doesn't have to be sent to the model.

The `mcp exec` tool is used to execute the custom tools created in code mode.

