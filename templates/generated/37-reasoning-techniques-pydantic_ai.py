"""
37. Reasoning Techniques - Pydantic AI Implementation

Choose the right LLM reasoning method for the problem (e.g., Chain of Thought for sequential logic, Tree of Thought for exploring multiple paths, Self-Consistency for multiple solutions, Debate for adversarial analysis) and combine them as needed.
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
    system_prompt="Choose the right LLM reasoning method for the problem (e.g., Chain of Thought for sequential logic, Tree of Thought for exploring multiple paths, Self-Consistency for multiple solutions, Debate for adversarial analysis) and combine them as needed."
)

# Usage
async def main():
    result = await agent.run("Your input here")
    print(result.data)

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
