"""
Pydantic AI Agent Template (November 2025)
==========================================
A production-ready template using Pydantic AI - the recommended framework for
type-safe, model-agnostic AI agents with durable execution.

Install: pip install pydantic-ai

Features demonstrated:
- Six-component prompt structure (Role, Task, Input, Output, Constraints, Capabilities)
- Type-safe structured outputs with Pydantic models
- Tool integration with automatic schema generation
- Model-agnostic design (works with OpenAI, Anthropic, Ollama, etc.)
- Durable execution for handling failures

Documentation: https://ai.pydantic.dev/
"""

import asyncio
from dataclasses import dataclass
from typing import Optional
from pydantic import BaseModel, Field
from pydantic_ai import Agent, RunContext

# =============================================================================
# CONFIGURATION
# =============================================================================

# Model options (Pydantic AI is model-agnostic):
# - "openai:gpt-4o" or "openai:gpt-5"
# - "anthropic:claude-sonnet-4-5-20250929"
# - "ollama:qwen2.5" or "ollama:deepseek-r1" or "ollama:llama4"
# - "gemini-2.5-pro"
# - "groq:llama-3.3-70b"

MODEL = "ollama:qwen2.5"  # Change to your preferred model


# =============================================================================
# STRUCTURED OUTPUT (Pydantic Models)
# =============================================================================

class ResearchResult(BaseModel):
    """Structured output that the agent must return."""
    answer: str = Field(description="Direct answer to the research question")
    confidence: str = Field(description="High, Medium, or Low based on source quality")
    reasoning: str = Field(description="How the answer was derived")
    sources: list[str] = Field(default_factory=list, description="Information sources used")
    follow_up_questions: list[str] = Field(default_factory=list, description="Suggested follow-up questions")


class CodeReviewResult(BaseModel):
    """Structured output for code review tasks."""
    summary: str = Field(description="Brief summary of the code")
    issues: list[str] = Field(default_factory=list, description="Identified issues or bugs")
    suggestions: list[str] = Field(default_factory=list, description="Improvement suggestions")
    security_concerns: list[str] = Field(default_factory=list, description="Security issues found")
    score: int = Field(ge=1, le=10, description="Code quality score 1-10")


# =============================================================================
# DEPENDENCIES (Shared Context)
# =============================================================================

@dataclass
class AgentDependencies:
    """
    Dependencies injected into the agent at runtime.
    Use this for database connections, API clients, user context, etc.
    """
    user_id: str
    session_id: str
    search_enabled: bool = True
    max_search_results: int = 5


# =============================================================================
# TOOLS (External Capabilities)
# =============================================================================

# Tools are defined as functions decorated with @agent.tool
# They automatically get type hints converted to JSON schema for the LLM

async def search_web(query: str, num_results: int = 5) -> str:
    """
    Search the web for information.

    In production, replace with actual search API:
    - SearXNG (self-hosted, private)
    - Serper API
    - Brave Search API
    - Tavily
    """
    # Simulated search - replace with actual implementation
    return f"[Search results for '{query}': Found {num_results} relevant articles about the topic.]"


async def query_knowledge_base(query: str, collection: str = "default") -> str:
    """
    Query a vector database / knowledge base.

    In production, connect to:
    - Qdrant
    - Pinecone
    - Weaviate
    - PostgreSQL with pgvector
    """
    return f"[Knowledge base results from '{collection}': Relevant documents found for '{query}'.]"


async def execute_code(code: str, language: str = "python") -> str:
    """
    Execute code in a sandboxed environment.

    WARNING: Always sandbox code execution in production.
    Use: Docker, Firecracker, gVisor, or E2B.
    """
    # Never execute untrusted code without sandboxing
    return f"[Code execution result ({language}): Executed {len(code)} characters of code.]"


# =============================================================================
# AGENT DEFINITION
# =============================================================================

# Create the agent with structured output
research_agent = Agent(
    model=MODEL,
    result_type=ResearchResult,
    deps_type=AgentDependencies,
    system_prompt="""
<role>
You are a Research Assistant AI specialized in gathering, analyzing, and
synthesizing information. You provide accurate, well-sourced answers with
clear reasoning and appropriate confidence levels.
</role>

<task>
When given a research question:
1. Identify what information is needed to answer the question
2. Use available tools to gather relevant information
3. Synthesize findings into a clear, structured answer
4. Cite sources and explain your reasoning
5. Suggest follow-up questions for deeper exploration
</task>

<input>
User will provide research questions in natural language. Questions may be
simple factual queries or complex analytical requests requiring multiple sources.
</input>

<output>
Return a structured ResearchResult with:
- answer: Direct, concise answer to the question
- confidence: High/Medium/Low based on source quality and consistency
- reasoning: Step-by-step explanation of how you arrived at the answer
- sources: List of sources consulted
- follow_up_questions: 2-3 suggested questions for deeper exploration
</output>

<constraints>
- Only state facts you can verify or clearly mark as uncertain
- Do not fabricate sources or citations
- Acknowledge when you don't have enough information
- Keep answers concise but complete
- Mark speculation clearly with phrases like "It's possible that..." or "This suggests..."
</constraints>

<capabilities>
- Web search for current information
- Knowledge base queries for domain-specific data
- Ability to synthesize multiple sources
</capabilities>
""",
    retries=2,  # Automatic retries on failure (durable execution)
)

# Register tools with the agent
@research_agent.tool
async def search(ctx: RunContext[AgentDependencies], query: str) -> str:
    """Search the web for information on a topic."""
    if not ctx.deps.search_enabled:
        return "Search is disabled for this session."
    return await search_web(query, ctx.deps.max_search_results)


@research_agent.tool
async def lookup(ctx: RunContext[AgentDependencies], query: str, collection: str = "default") -> str:
    """Look up information in the knowledge base."""
    return await query_knowledge_base(query, collection)


# =============================================================================
# CODE REVIEW AGENT (Second Example)
# =============================================================================

code_review_agent = Agent(
    model=MODEL,
    result_type=CodeReviewResult,
    system_prompt="""
You are a Senior Code Reviewer specializing in identifying bugs, security issues,
and opportunities for improvement. Provide constructive, actionable feedback.

When reviewing code:
1. Identify logical errors and potential bugs
2. Check for security vulnerabilities (OWASP Top 10)
3. Assess code quality and maintainability
4. Suggest specific improvements with examples
5. Assign a quality score from 1-10

Be thorough but constructive. Focus on significant issues over style preferences.
""",
)


# =============================================================================
# USAGE EXAMPLES
# =============================================================================

async def main():
    """Demonstrate agent usage patterns."""

    print("=" * 60)
    print("Pydantic AI Agent Template - November 2025")
    print("=" * 60)

    # Set up dependencies
    deps = AgentDependencies(
        user_id="user-123",
        session_id="session-456",
        search_enabled=True,
        max_search_results=5
    )

    # Example 1: Research Agent
    print("\n--- Research Agent ---\n")

    query = "What are the key components needed to build an AI agent in 2025?"

    result = await research_agent.run(query, deps=deps)

    print(f"Question: {query}\n")
    print(f"Answer: {result.data.answer}\n")
    print(f"Confidence: {result.data.confidence}")
    print(f"Reasoning: {result.data.reasoning}\n")
    print("Sources:")
    for source in result.data.sources:
        print(f"  - {source}")
    print("\nFollow-up Questions:")
    for q in result.data.follow_up_questions:
        print(f"  - {q}")

    # Show usage statistics
    print(f"\nUsage: {result.usage()}")

    # Example 2: Code Review Agent
    print("\n" + "=" * 60)
    print("--- Code Review Agent ---\n")

    code_to_review = '''
def get_user(user_id):
    query = f"SELECT * FROM users WHERE id = {user_id}"
    result = db.execute(query)
    return result[0] if result else None
'''

    review_result = await code_review_agent.run(
        f"Review this Python code:\n```python\n{code_to_review}\n```"
    )

    print(f"Summary: {review_result.data.summary}\n")
    print("Issues Found:")
    for issue in review_result.data.issues:
        print(f"  - {issue}")
    print("\nSecurity Concerns:")
    for concern in review_result.data.security_concerns:
        print(f"  - {concern}")
    print("\nSuggestions:")
    for suggestion in review_result.data.suggestions:
        print(f"  - {suggestion}")
    print(f"\nQuality Score: {review_result.data.score}/10")

    print("\n" + "=" * 60)


# =============================================================================
# STREAMING EXAMPLE (for chat interfaces)
# =============================================================================

async def streaming_example():
    """Demonstrate streaming responses for real-time chat."""

    deps = AgentDependencies(
        user_id="user-123",
        session_id="session-789",
    )

    print("\n--- Streaming Response ---\n")

    async with research_agent.run_stream(
        "Explain the evolution of RAG systems",
        deps=deps
    ) as response:
        async for text in response.stream():
            print(text, end="", flush=True)

    print("\n")


# =============================================================================
# ENTRY POINT
# =============================================================================

if __name__ == "__main__":
    asyncio.run(main())
    # Uncomment for streaming demo:
    # asyncio.run(streaming_example())
