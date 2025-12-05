"""
37. Reasoning Techniques - LangGraph Implementation

Choose the right LLM reasoning method for the problem (e.g., Chain of Thought for sequential logic, Tree of Thought for exploring multiple paths, Self-Consistency for multiple solutions, Debate for adversarial analysis) and combine them as needed.
"""

from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI

# Define state
class WorkflowState(TypedDict):
    input: str
    step1_output: str
    step2_output: str
    final_output: str

# Initialize LLM
llm = ChatOpenAI(model="gpt-4")

# Define workflow nodes
def step1(state: WorkflowState) -> WorkflowState:
    """First processing step."""
    result = llm.invoke(f"Process: {state['input']}")
    state["step1_output"] = result.content
    return state

def step2(state: WorkflowState) -> WorkflowState:
    """Second processing step."""
    result = llm.invoke(f"Refine: {state['step1_output']}")
    state["step2_output"] = result.content
    return state

def finalize(state: WorkflowState) -> WorkflowState:
    """Finalization step."""
    state["final_output"] = state["step2_output"]
    return state

# Build graph
workflow = StateGraph(WorkflowState)

# Add nodes
workflow.add_node("step1", step1)
workflow.add_node("step2", step2)
workflow.add_node("finalize", finalize)

# Add edges
workflow.set_entry_point("step1")
workflow.add_edge("step1", "step2")
workflow.add_edge("step2", "finalize")
workflow.add_edge("finalize", END)

# Compile
app = workflow.compile()

# Usage
if __name__ == "__main__":
    result = app.invoke({"input": "Your task here"})
    print(result["final_output"])
