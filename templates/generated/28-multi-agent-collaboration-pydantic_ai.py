"""
28. Multi-Agent Collaboration - Pydantic AI Implementation

Multiple specialized agents work together on a complex task, coordinated by a central manager, often sharing a common memory.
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
    system_prompt="Multiple specialized agents work together on a complex task, coordinated by a central manager, often sharing a common memory."
)

# Usage
async def main():
    result = await agent.run("Your input here")
    print(result.data)

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
