"""
22. Prompt Chaining - Pydantic AI Implementation

Break a big task into smaller steps and run one after the other, with each step validating the output of the previous one.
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
    system_prompt="Break a big task into smaller steps and run one after the other, with each step validating the output of the previous one."
)

# Usage
async def main():
    result = await agent.run("Your input here")
    print(result.data)

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
