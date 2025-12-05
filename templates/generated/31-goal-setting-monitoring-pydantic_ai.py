"""
31. Goal Setting & Monitoring - Pydantic AI Implementation

Define specific, measurable (SMART) goals, monitor metrics and KPIs against targets, and recalculate or adjust the plan when the system drifts off course.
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
    system_prompt="Define specific, measurable (SMART) goals, monitor metrics and KPIs against targets, and recalculate or adjust the plan when the system drifts off course."
)

# Usage
async def main():
    result = await agent.run("Your input here")
    print(result.data)

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
