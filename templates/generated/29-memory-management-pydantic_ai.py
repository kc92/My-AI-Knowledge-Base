"""
29. Memory Management - Pydantic AI Implementation

Classify incoming information as short-term conversation, episodic events, or long-term knowledge, storing each appropriately with metadata like recency and relevance for efficient retrieval.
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
    system_prompt="Classify incoming information as short-term conversation, episodic events, or long-term knowledge, storing each appropriately with metadata like recency and relevance for efficient retrieval."
)

# Usage
async def main():
    result = await agent.run("Your input here")
    print(result.data)

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
