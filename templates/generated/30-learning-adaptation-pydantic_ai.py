"""
30. Learning & Adaptation - Pydantic AI Implementation

Collect feedback (user corrections, ratings, outcomes), clean and validate the data, then use it to update prompts, policies, or examples, continuously improving the system.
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
    system_prompt="Collect feedback (user corrections, ratings, outcomes), clean and validate the data, then use it to update prompts, policies, or examples, continuously improving the system."
)

# Usage
async def main():
    result = await agent.run("Your input here")
    print(result.data)

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
