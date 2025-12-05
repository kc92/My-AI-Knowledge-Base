"""
41. Exploration & Discovery - Pydantic AI Implementation

Broadly explore a knowledge space (papers, data, experts), identify patterns, cluster themes, and then probe the most promising leads for deep investigation, extracting artifacts and synthesizing insights.
"""

from pydantic_ai import Agent
from pydantic import BaseModel

# Define output model
class OutputModel(BaseModel):
    result: str
    confidence: float

# Create agent
agent = Agent(
    'openai:gpt-4',
    result_type=OutputModel,
    system_prompt="Broadly explore a knowledge space (papers, data, experts), identify patterns, cluster themes, and then probe the most promising leads for deep investigation, extracting artifacts and synthesizing insights."
)

# Usage
async def main():
    result = await agent.run("Your input here")
    print(result.data)

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
