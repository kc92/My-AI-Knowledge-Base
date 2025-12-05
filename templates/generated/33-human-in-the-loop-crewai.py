"""
33. Human-in-the-Loop - CrewAI Implementation

Integrate human intervention at critical decision points, for low-to-high-risk situations, or specifically for edge cases, allowing humans to review, approve, edit, or take over.
"""

from crewai import Agent, Task, Crew

# Define agents
agent1 = Agent(
    role="Processor",
    goal="Process input effectively",
    backstory="Expert at processing and transforming data",
    verbose=True
)

agent2 = Agent(
    role="Validator",
    goal="Validate outputs",
    backstory="Expert at quality assurance",
    verbose=True
)

# Define tasks
task1 = Task(
    description="Process the input",
    agent=agent1
)

task2 = Task(
    description="Validate the output",
    agent=agent2
)

# Create crew
crew = Crew(
    agents=[agent1, agent2],
    tasks=[task1, task2],
    verbose=True
)

# Usage
if __name__ == "__main__":
    result = crew.kickoff()
    print(result)
