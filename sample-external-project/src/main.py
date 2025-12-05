"""
Sample chatbot application using LangChain.
This is a simple customer support chatbot.
"""

from langchain.chains import LLMChain
from langchain.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
import os

# Initialize LLM
api_key = os.environ.get("OPENAI_API_KEY")
llm = ChatOpenAI(model="gpt-4", api_key=api_key)

# Create a simple chain
prompt = PromptTemplate(
    input_variables=["question"],
    template="Answer the customer question: {question}"
)

chain = LLMChain(llm=llm, prompt=prompt)

def handle_customer_query(question: str) -> str:
    """Handle customer query."""
    try:
        response = chain.run(question)
        return response
    except Exception as e:
        return f"Error: {str(e)}"

if __name__ == "__main__":
    result = handle_customer_query("How do I reset my password?")
    print(result)
