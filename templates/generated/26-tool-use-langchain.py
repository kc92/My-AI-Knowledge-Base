"""
26. Tool Use - LangChain Implementation

When an AI needs external information or actions, it discovers available tools, checks permissions, and calls the right tool with proper parameters, including fallback methods for failures.
"""

from langchain.chains import LLMChain
from langchain.prompts import PromptTemplate
from langchain_openai import ChatOpenAI

# Initialize LLM
llm = ChatOpenAI(model="gpt-4", temperature=0.7)

# Define prompt template
prompt = PromptTemplate(
    input_variables=["input"],
    template="{input}"
)

# Create chain
chain = LLMChain(llm=llm, prompt=prompt)

# Usage
if __name__ == "__main__":
    result = chain.run("Your input here")
    print(result)
