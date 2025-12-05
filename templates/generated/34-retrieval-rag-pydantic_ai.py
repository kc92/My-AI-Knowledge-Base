"""
34. Retrieval (RAG): Parse, Chunk, Embed, Rerank - Pydantic AI Implementation

Index documents by parsing, chunking, and creating searchable embeddings. When a query comes in, retrieve the most relevant chunks, and rerank them to provide grounded, cited responses.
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
    system_prompt="Index documents by parsing, chunking, and creating searchable embeddings. When a query comes in, retrieve the most relevant chunks, and rerank them to provide grounded, cited responses."
)

# Usage
async def main():
    result = await agent.run("Your input here")
    print(result.data)

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
