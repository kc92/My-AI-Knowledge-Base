"""
40. Prioritization - Pydantic AI Implementation

Score tasks based on factors like value, risk, effort, and urgency, building a dependency graph, and dynamically re-ordering task execution as priorities shift in response to environmental changes or task completion.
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
    system_prompt="Score tasks based on factors like value, risk, effort, and urgency, building a dependency graph, and dynamically re-ordering task execution as priorities shift in response to environmental changes or task completion."
)

# Usage
async def main():
    result = await agent.run("Your input here")
    print(result.data)

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
