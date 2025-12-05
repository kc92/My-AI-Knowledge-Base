"""
36. Resource-Aware Optimization - Pydantic AI Implementation

Analyze task complexity and route it to appropriate resources. Simple tasks use cheaper, faster models; complex tasks use more powerful, but expensive, models, while staying within a defined budget.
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
    system_prompt="Analyze task complexity and route it to appropriate resources. Simple tasks use cheaper, faster models; complex tasks use more powerful, but expensive, models, while staying within a defined budget."
)

# Usage
async def main():
    result = await agent.run("Your input here")
    print(result.data)

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
