"""
24. Parallelization - CrewAI Implementation

Split a large job into independent chunks that can be processed simultaneously by multiple agents ("workers"), then combine and merge the results.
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
