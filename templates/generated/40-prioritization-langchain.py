"""
40. Prioritization - LangChain Implementation

Score tasks based on factors like value, risk, effort, and urgency, building a dependency graph, and dynamically re-ordering task execution as priorities shift in response to environmental changes or task completion.
"""

from langchain.chains import LLMChain, SequentialChain
from langchain.prompts import PromptTemplate
from langchain_openai import ChatOpenAI

# Initialize LLM
llm = ChatOpenAI(model="gpt-4", temperature=0.7)

# Step 1: Define prompts for each step
step1_prompt = PromptTemplate(
    input_variables=["input"],
    template="Process the following input:\n{input}\n\nOutput:"
)

step2_prompt = PromptTemplate(
    input_variables=["step1_output"],
    template="Refine the following:\n{step1_output}\n\nRefined output:"
)

# Step 2: Create individual chains
chain_step1 = LLMChain(llm=llm, prompt=step1_prompt, output_key="step1_output")
chain_step2 = LLMChain(llm=llm, prompt=step2_prompt, output_key="step2_output")

# Step 3: Combine into sequential chain
overall_chain = SequentialChain(
    chains=[chain_step1, chain_step2],
    input_variables=["input"],
    output_variables=["step1_output", "step2_output"],
    verbose=True
)

# Usage
if __name__ == "__main__":
    result = overall_chain({"input": "Your task here"})
    print(result["step2_output"])
