"""
25. Reflection - Pydantic AI Implementation

Generate a first draft, have a critic review it against quality standards, then revise and improve based on feedback. Repeat until quality standards are met.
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
    system_prompt="Generate a first draft, have a critic review it against quality standards, then revise and improve based on feedback. Repeat until quality standards are met."
)

# Usage
async def main():
    result = await agent.run("Your input here")
    print(result.data)

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
