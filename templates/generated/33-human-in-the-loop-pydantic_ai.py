"""
33. Human-in-the-Loop - Pydantic AI Implementation

Integrate human intervention at critical decision points, for low-to-high-risk situations, or specifically for edge cases, allowing humans to review, approve, edit, or take over.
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
    system_prompt="Integrate human intervention at critical decision points, for low-to-high-risk situations, or specifically for edge cases, allowing humans to review, approve, edit, or take over."
)

# Usage
async def main():
    result = await agent.run("Your input here")
    print(result.data)

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
