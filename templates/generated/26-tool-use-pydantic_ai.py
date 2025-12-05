"""
26. Tool Use - Pydantic AI Implementation

When an AI needs external information or actions, it discovers available tools, checks permissions, and calls the right tool with proper parameters, including fallback methods for failures.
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
    system_prompt="When an AI needs external information or actions, it discovers available tools, checks permissions, and calls the right tool with proper parameters, including fallback methods for failures."
)

# Usage
async def main():
    result = await agent.run("Your input here")
    print(result.data)

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
