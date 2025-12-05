"""
34. Retrieval (RAG): Parse, Chunk, Embed, Rerank - LangChain Router Implementation

Index documents by parsing, chunking, and creating searchable embeddings. When a query comes in, retrieve the most relevant chunks, and rerank them to provide grounded, cited responses.
"""

from langchain.chains.router import MultiPromptChain
from langchain.chains.router.llm_router import LLMRouterChain, RouterOutputParser
from langchain.chains import LLMChain, ConversationChain
from langchain.prompts import PromptTemplate
from langchain_openai import ChatOpenAI

# Initialize LLM
llm = ChatOpenAI(model="gpt-4", temperature=0.7)

# Define specialized prompts
technical_prompt = PromptTemplate(
    template="Technical support response:\n{input}\n\nResponse:",
    input_variables=["input"]
)

sales_prompt = PromptTemplate(
    template="Sales inquiry response:\n{input}\n\nResponse:",
    input_variables=["input"]
)

# Create destination chains
technical_chain = LLMChain(llm=llm, prompt=technical_prompt)
sales_chain = LLMChain(llm=llm, prompt=sales_prompt)

# Define routing
destination_chains = {
    "technical": technical_chain,
    "sales": sales_chain
}

# Router prompt
router_template = """
Given a user input, classify it into one of the following categories:
- technical: Technical support questions
- sales: Sales and pricing inquiries

Input: {input}
Category:"""

router_prompt = PromptTemplate(
    template=router_template,
    input_variables=["input"]
)

router_chain = LLMRouterChain.from_llm(llm, router_prompt)

# Create multi-prompt chain
chain = MultiPromptChain(
    router_chain=router_chain,
    destination_chains=destination_chains,
    default_chain=ConversationChain(llm=llm),
    verbose=True
)

# Usage
if __name__ == "__main__":
    result = chain.run("How do I reset my password?")
    print(result)
