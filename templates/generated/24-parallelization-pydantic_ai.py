"""
24. Parallelization - Pydantic AI Implementation

Split a large job into independent chunks that can be processed simultaneously by multiple agents ("workers"), then combine and merge the results.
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
    system_prompt="Split a large job into independent chunks that can be processed simultaneously by multiple agents ("workers"), then combine and merge the results."
)

# Usage
async def main():
    result = await agent.run("Your input here")
    print(result.data)

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
