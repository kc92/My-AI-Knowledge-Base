"""
23. Routing - Pydantic AI Implementation

Analyze incoming requests and send them to the appropriate specialist agent based on their needs. If unsure, ask clarifying questions.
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
    system_prompt="Analyze incoming requests and send them to the appropriate specialist agent based on their needs. If unsure, ask clarifying questions."
)

# Usage
async def main():
    result = await agent.run("Your input here")
    print(result.data)

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
