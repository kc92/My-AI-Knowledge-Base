"""
38. Evaluation & Monitoring - Pydantic AI Implementation

Establish quality gates and golden tests before deployment, and continuously monitor accuracy, performance, cost, and model drift in production to ensure sustained quality and detect degradation.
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
    system_prompt="Establish quality gates and golden tests before deployment, and continuously monitor accuracy, performance, cost, and model drift in production to ensure sustained quality and detect degradation."
)

# Usage
async def main():
    result = await agent.run("Your input here")
    print(result.data)

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
