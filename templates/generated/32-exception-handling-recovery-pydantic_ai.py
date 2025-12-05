"""
32. Exception Handling & Recovery - Pydantic AI Implementation

Catch errors in agentic workflows, classify them (permanent vs. temporary), and execute appropriate recovery actions (retry, fallback, emergency response, human intervention) to ensure continuity.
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
    system_prompt="Catch errors in agentic workflows, classify them (permanent vs. temporary), and execute appropriate recovery actions (retry, fallback, emergency response, human intervention) to ensure continuity."
)

# Usage
async def main():
    result = await agent.run("Your input here")
    print(result.data)

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
