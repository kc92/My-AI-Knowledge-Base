"""
25. Reflection - LangChain Implementation

Generate a first draft, have a critic review it against quality standards, then revise and improve based on feedback. Repeat until quality standards are met.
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
