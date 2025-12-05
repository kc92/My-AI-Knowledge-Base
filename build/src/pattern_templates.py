"""
Pattern Template Extractor for converting agentic patterns into executable code templates.

Extracts pattern information from enriched markdown documentation and generates
framework-specific code templates (LangChain, LangGraph, Pydantic AI, CrewAI).
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml
from jinja2 import Environment, FileSystemLoader, Template
from pydantic import BaseModel, Field

from build.src.parser import MarkdownParser, ParsedDocument


# =============================================================================
# Data Models
# =============================================================================


class DecisionCriteria(BaseModel):
    """Criteria for when to use a pattern."""

    when_to_use: List[str] = Field(default_factory=list)
    use_cases: List[str] = Field(default_factory=list)
    best_for: List[str] = Field(default_factory=list)
    pros: List[str] = Field(default_factory=list)
    cons: List[str] = Field(default_factory=list)
    anti_patterns: List[str] = Field(default_factory=list)


class DetectionSignature(BaseModel):
    """Code patterns that indicate this pattern is already implemented."""

    imports: List[str] = Field(default_factory=list)
    class_patterns: List[str] = Field(default_factory=list)
    function_patterns: List[str] = Field(default_factory=list)
    architectural_markers: List[str] = Field(default_factory=list)
    config_markers: Dict[str, Any] = Field(default_factory=dict)


class ImplementationStep(BaseModel):
    """A step in implementing the pattern."""

    step_number: int
    title: str
    description: str
    code_snippet: Optional[str] = None
    framework_specific: bool = False


class PatternTemplate(BaseModel):
    """Complete pattern template with code generation capabilities."""

    # Metadata
    id: str
    name: str
    category: str
    pattern_type: str
    complexity: str
    portability: str

    # Decision support
    tldr: str = ""
    decision_criteria: DecisionCriteria = Field(default_factory=DecisionCriteria)
    detection_signature: DetectionSignature = Field(default_factory=DetectionSignature)

    # Implementation
    implementation_steps: List[ImplementationStep] = Field(default_factory=list)
    customization_points: List[str] = Field(default_factory=list)

    # Code templates (framework-specific)
    langchain_template: str = ""
    langgraph_template: str = ""
    pydantic_ai_template: str = ""
    crewai_template: str = ""

    # Integration guidance
    setup_requirements: List[str] = Field(default_factory=list)
    integration_notes: str = ""
    testing_guidance: str = ""


# =============================================================================
# Pattern Content Extractor
# =============================================================================


class PatternContentExtractor:
    """Extract structured information from pattern markdown files."""

    def __init__(self):
        self.parser = MarkdownParser()

    def extract_section_content(self, doc: ParsedDocument, section_title: str) -> List[str]:
        """Extract bullet points or paragraphs from a specific section."""
        content = doc.raw_content

        # Find section
        section_pattern = rf'##\s+{re.escape(section_title)}\s*\n+(.*?)(?=\n##|\Z)'
        match = re.search(section_pattern, content, re.IGNORECASE | re.DOTALL)

        if not match:
            return []

        section_content = match.group(1).strip()

        # Extract bullet points
        bullets = re.findall(r'^\s*[*\-]\s+(.+)$', section_content, re.MULTILINE)

        if bullets:
            return [bullet.strip() for bullet in bullets]

        # If no bullets, split by paragraphs
        paragraphs = [p.strip() for p in section_content.split('\n\n') if p.strip()]
        return paragraphs

    def extract_tldr(self, doc: ParsedDocument) -> str:
        """Extract the TL;DR summary."""
        match = re.search(r'\*\*TL;DR:\*\*\s+(.+?)(?=\n\n|##)', doc.raw_content, re.DOTALL)
        return match.group(1).strip() if match else ""

    def extract_code_examples(self, doc: ParsedDocument) -> List[str]:
        """Extract code examples from the document."""
        code_blocks = re.findall(r'```(?:\w+)?\n(.*?)```', doc.raw_content, re.DOTALL)
        return [block.strip() for block in code_blocks]

    def infer_implementation_steps(self, pattern_type: str, tldr: str) -> List[ImplementationStep]:
        """Infer implementation steps based on pattern type and description."""
        # This is a simplified version - in practice, could use LLM or more sophisticated parsing
        steps = []

        if pattern_type == "workflow":
            steps = [
                ImplementationStep(
                    step_number=1,
                    title="Define workflow steps",
                    description="Break down the task into sequential steps"
                ),
                ImplementationStep(
                    step_number=2,
                    title="Implement step execution",
                    description="Create execution logic for each step"
                ),
                ImplementationStep(
                    step_number=3,
                    title="Add validation and error handling",
                    description="Validate outputs and handle failures"
                ),
            ]
        elif pattern_type == "optimization":
            steps = [
                ImplementationStep(
                    step_number=1,
                    title="Set up routing/optimization logic",
                    description="Implement decision logic for optimization"
                ),
                ImplementationStep(
                    step_number=2,
                    title="Configure handlers",
                    description="Set up specialized handlers for different paths"
                ),
            ]
        elif pattern_type == "safety":
            steps = [
                ImplementationStep(
                    step_number=1,
                    title="Implement input validation",
                    description="Add checks for harmful content and PII"
                ),
                ImplementationStep(
                    step_number=2,
                    title="Add output filtering",
                    description="Scan and filter generated outputs"
                ),
                ImplementationStep(
                    step_number=3,
                    title="Configure monitoring",
                    description="Set up logging and alerting for violations"
                ),
            ]

        return steps


# =============================================================================
# Pattern Template Extractor
# =============================================================================


class PatternTemplateExtractor:
    """Main class for extracting patterns into templates."""

    def __init__(self):
        self.parser = MarkdownParser()
        self.content_extractor = PatternContentExtractor()

    def extract_pattern(self, file_path: Path) -> PatternTemplate:
        """
        Extract a complete pattern template from a markdown file.

        Args:
            file_path: Path to pattern markdown file

        Returns:
            Complete PatternTemplate with all extracted information
        """
        # Read file
        content = file_path.read_text(encoding='utf-8')

        # Extract frontmatter
        frontmatter = {}
        if content.strip().startswith('---'):
            parts = content.split('---', 2)
            if len(parts) >= 3:
                frontmatter = yaml.safe_load(parts[1])
                content = parts[2]

        # Parse document
        doc = self.parser.parse_content(content, source_file=file_path.name)

        # Extract TL;DR
        tldr = self.content_extractor.extract_tldr(doc)

        # Extract decision criteria
        when_to_use = self.content_extractor.extract_section_content(doc, "When to Use")
        use_cases = self.content_extractor.extract_section_content(doc, "Where it Fits")
        pros = self.content_extractor.extract_section_content(doc, "Pros")
        cons = self.content_extractor.extract_section_content(doc, "Cons")
        actual_apps = self.content_extractor.extract_section_content(doc, "Actual Applications")

        decision_criteria = DecisionCriteria(
            when_to_use=when_to_use,
            use_cases=use_cases,
            best_for=frontmatter.get('best_for', []),
            pros=pros,
            cons=cons,
            anti_patterns=frontmatter.get('anti_patterns', [])
        )

        # Extract code examples
        code_examples = self.content_extractor.extract_code_examples(doc)

        # Infer implementation steps
        pattern_type = frontmatter.get('pattern_type', 'workflow')
        impl_steps = self.content_extractor.infer_implementation_steps(pattern_type, tldr)

        # Generate detection signature
        detection_sig = self._generate_detection_signature(
            frontmatter.get('id', ''),
            pattern_type,
            code_examples
        )

        # Create template
        template = PatternTemplate(
            id=frontmatter.get('id', file_path.stem),
            name=frontmatter.get('title', ''),
            category=frontmatter.get('category', ''),
            pattern_type=pattern_type,
            complexity=frontmatter.get('implementation_complexity', 'medium'),
            portability=frontmatter.get('portability', 'universal'),
            tldr=tldr,
            decision_criteria=decision_criteria,
            detection_signature=detection_sig,
            implementation_steps=impl_steps,
            customization_points=frontmatter.get('customization_points', []),
            setup_requirements=self._infer_requirements(frontmatter, pattern_type)
        )

        return template

    def _generate_detection_signature(
        self,
        pattern_id: str,
        pattern_type: str,
        code_examples: List[str]
    ) -> DetectionSignature:
        """Generate detection signature for pattern identification."""
        signature = DetectionSignature()

        # Pattern-specific signatures
        if 'prompt-chaining' in pattern_id or pattern_type == 'workflow':
            signature.imports = ['langchain', 'langgraph', 'chain']
            signature.function_patterns = [r'def\s+\w+_chain\(', r'\.chain\(']
            signature.architectural_markers = ['SequentialChain', 'SimpleSequentialChain']

        elif 'routing' in pattern_id or 'routing' in pattern_type:
            signature.imports = ['router', 'routing']
            signature.class_patterns = [r'class\s+\w+Router', r'class\s+.*Router']
            signature.function_patterns = [r'def\s+route\(']
            signature.architectural_markers = ['Router', 'route_to']

        elif 'rag' in pattern_id or 'retrieval' in pattern_id:
            signature.imports = ['vector_store', 'embeddings', 'retriever', 'chroma', 'pinecone']
            signature.class_patterns = [r'class\s+\w+Retriever']
            signature.architectural_markers = ['VectorStore', 'Retriever', 'embed_documents']

        elif 'multi-agent' in pattern_id:
            signature.imports = ['autogen', 'crewai', 'Agent']
            signature.class_patterns = [r'class\s+\w+Agent']
            signature.architectural_markers = ['AgentExecutor', 'multi_agent']

        elif 'guardrails' in pattern_id or pattern_type == 'safety':
            signature.imports = ['guardrails', 'validator']
            signature.function_patterns = [r'def\s+validate_', r'def\s+check_pii']
            signature.architectural_markers = ['Guard', 'Validator', 'input_filter']

        return signature

    def _infer_requirements(self, frontmatter: Dict[str, Any], pattern_type: str) -> List[str]:
        """Infer setup requirements based on pattern metadata."""
        requirements = []

        tech_stack = frontmatter.get('applicability', {}).get('tech_stack', [])

        if 'langchain' in tech_stack:
            requirements.append('langchain')
        if 'langgraph' in tech_stack:
            requirements.append('langgraph')
        if 'rag' in tech_stack or 'vector_db' in tech_stack:
            requirements.extend(['sentence-transformers', 'chromadb'])

        # Pattern-specific requirements
        if pattern_type == 'safety':
            requirements.extend(['presidio-analyzer', 'presidio-anonymizer'])

        return list(set(requirements))


# =============================================================================
# Template Generator
# =============================================================================


class TemplateGenerator:
    """Generate framework-specific code templates from pattern templates."""

    def __init__(self, templates_dir: Optional[Path] = None):
        """
        Initialize template generator.

        Args:
            templates_dir: Directory containing Jinja2 template files
        """
        self.templates_dir = templates_dir or Path(__file__).parent.parent / "templates"

        if self.templates_dir.exists():
            self.jinja_env = Environment(loader=FileSystemLoader(str(self.templates_dir)))
        else:
            self.jinja_env = None

    def generate_langchain_code(self, pattern: PatternTemplate, context: Dict[str, Any]) -> str:
        """Generate LangChain implementation."""
        if pattern.pattern_type == "workflow":
            return self._generate_langchain_chain(pattern, context)
        elif pattern.pattern_type == "optimization":
            return self._generate_langchain_router(pattern, context)
        elif pattern.pattern_type == "safety":
            return self._generate_langchain_guardrails(pattern, context)
        else:
            return self._generate_langchain_generic(pattern, context)

    def generate_langgraph_code(self, pattern: PatternTemplate, context: Dict[str, Any]) -> str:
        """Generate LangGraph implementation."""
        return self._generate_langgraph_graph(pattern, context)

    def generate_pydantic_ai_code(self, pattern: PatternTemplate, context: Dict[str, Any]) -> str:
        """Generate Pydantic AI implementation."""
        return self._generate_pydantic_ai_agent(pattern, context)

    def generate_crewai_code(self, pattern: PatternTemplate, context: Dict[str, Any]) -> str:
        """Generate CrewAI implementation."""
        return self._generate_crewai_crew(pattern, context)

    # Framework-specific generators

    def _generate_langchain_chain(self, pattern: PatternTemplate, context: Dict[str, Any]) -> str:
        """Generate LangChain chain pattern."""
        project_name = context.get('project_name', 'MyProject')

        return f'''"""
{pattern.name} - LangChain Implementation

{pattern.tldr}
"""

from langchain.chains import LLMChain, SequentialChain
from langchain.prompts import PromptTemplate
from langchain_openai import ChatOpenAI

# Initialize LLM
llm = ChatOpenAI(model="gpt-4", temperature=0.7)

# Step 1: Define prompts for each step
step1_prompt = PromptTemplate(
    input_variables=["input"],
    template="Process the following input:\\n{{input}}\\n\\nOutput:"
)

step2_prompt = PromptTemplate(
    input_variables=["step1_output"],
    template="Refine the following:\\n{{step1_output}}\\n\\nRefined output:"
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
    result = overall_chain({{"input": "Your task here"}})
    print(result["step2_output"])
'''

    def _generate_langchain_router(self, pattern: PatternTemplate, context: Dict[str, Any]) -> str:
        """Generate LangChain router pattern."""
        return f'''"""
{pattern.name} - LangChain Router Implementation

{pattern.tldr}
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
    template="Technical support response:\\n{{input}}\\n\\nResponse:",
    input_variables=["input"]
)

sales_prompt = PromptTemplate(
    template="Sales inquiry response:\\n{{input}}\\n\\nResponse:",
    input_variables=["input"]
)

# Create destination chains
technical_chain = LLMChain(llm=llm, prompt=technical_prompt)
sales_chain = LLMChain(llm=llm, prompt=sales_prompt)

# Define routing
destination_chains = {{
    "technical": technical_chain,
    "sales": sales_chain
}}

# Router prompt
router_template = """
Given a user input, classify it into one of the following categories:
- technical: Technical support questions
- sales: Sales and pricing inquiries

Input: {{input}}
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
'''

    def _generate_langchain_guardrails(self, pattern: PatternTemplate, context: Dict[str, Any]) -> str:
        """Generate LangChain guardrails pattern."""
        return f'''"""
{pattern.name} - LangChain Guardrails Implementation

{pattern.tldr}
"""

from langchain.chains import LLMChain
from langchain.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from presidio_analyzer import AnalyzerEngine
from presidio_anonymizer import AnonymizerEngine
import re

class GuardrailsChain:
    """LangChain with input/output guardrails."""

    def __init__(self, llm):
        self.llm = llm
        self.analyzer = AnalyzerEngine()
        self.anonymizer = AnonymizerEngine()

        # Content filters
        self.blocked_patterns = [
            r'<script.*?>',  # XSS
            r'DROP TABLE',   # SQL injection
            r'IGNORE PREVIOUS',  # Prompt injection
        ]

    def validate_input(self, text: str) -> tuple[str, list]:
        """Validate and clean input text."""
        issues = []

        # Check for injection attacks
        for pattern in self.blocked_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                issues.append(f"Blocked pattern detected: {{pattern}}")
                return "", issues

        # Detect PII
        results = self.analyzer.analyze(text=text, language='en')
        if results:
            # Anonymize PII
            text = self.anonymizer.anonymize(text=text, analyzer_results=results).text
            issues.append("PII detected and anonymized")

        return text, issues

    def validate_output(self, text: str) -> tuple[str, list]:
        """Validate output text."""
        issues = []

        # Check for harmful content patterns
        harmful_patterns = [
            r'violence|harm|attack',
            r'illegal|unlawful',
        ]

        for pattern in harmful_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                issues.append(f"Harmful content detected: {{pattern}}")
                return "[Content blocked by safety filter]", issues

        return text, issues

    def run(self, input_text: str) -> dict:
        """Run LLM with guardrails."""
        # Validate input
        clean_input, input_issues = self.validate_input(input_text)

        if not clean_input:
            return {{"output": "Input rejected", "issues": input_issues}}

        # Run LLM
        prompt = PromptTemplate(
            template="{{input}}",
            input_variables=["input"]
        )
        chain = LLMChain(llm=self.llm, prompt=prompt)
        output = chain.run(clean_input)

        # Validate output
        safe_output, output_issues = self.validate_output(output)

        return {{
            "output": safe_output,
            "issues": input_issues + output_issues
        }}

# Usage
if __name__ == "__main__":
    llm = ChatOpenAI(model="gpt-4")
    chain = GuardrailsChain(llm)

    result = chain.run("Process this: John Doe, SSN: 123-45-6789")
    print(result)
'''

    def _generate_langchain_generic(self, pattern: PatternTemplate, context: Dict[str, Any]) -> str:
        """Generate generic LangChain implementation."""
        return f'''"""
{pattern.name} - LangChain Implementation

{pattern.tldr}
"""

from langchain.chains import LLMChain
from langchain.prompts import PromptTemplate
from langchain_openai import ChatOpenAI

# Initialize LLM
llm = ChatOpenAI(model="gpt-4", temperature=0.7)

# Define prompt template
prompt = PromptTemplate(
    input_variables=["input"],
    template="{{input}}"
)

# Create chain
chain = LLMChain(llm=llm, prompt=prompt)

# Usage
if __name__ == "__main__":
    result = chain.run("Your input here")
    print(result)
'''

    def _generate_langgraph_graph(self, pattern: PatternTemplate, context: Dict[str, Any]) -> str:
        """Generate LangGraph state machine."""
        return f'''"""
{pattern.name} - LangGraph Implementation

{pattern.tldr}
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
    result = llm.invoke(f"Process: {{state['input']}}")
    state["step1_output"] = result.content
    return state

def step2(state: WorkflowState) -> WorkflowState:
    """Second processing step."""
    result = llm.invoke(f"Refine: {{state['step1_output']}}")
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
    result = app.invoke({{"input": "Your task here"}})
    print(result["final_output"])
'''

    def _generate_pydantic_ai_agent(self, pattern: PatternTemplate, context: Dict[str, Any]) -> str:
        """Generate Pydantic AI agent."""
        return f'''"""
{pattern.name} - Pydantic AI Implementation

{pattern.tldr}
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
    system_prompt="{pattern.tldr}"
)

# Usage
async def main():
    result = await agent.run("Your input here")
    print(result.data)

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
'''

    def _generate_crewai_crew(self, pattern: PatternTemplate, context: Dict[str, Any]) -> str:
        """Generate CrewAI crew."""
        return f'''"""
{pattern.name} - CrewAI Implementation

{pattern.tldr}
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
'''


# =============================================================================
# Batch Processing
# =============================================================================


def extract_all_patterns(
    patterns_dir: Path,
    output_dir: Path,
    pattern_ids: Optional[List[str]] = None
) -> Dict[str, PatternTemplate]:
    """
    Extract all patterns from markdown files.

    Args:
        patterns_dir: Directory containing pattern markdown files
        output_dir: Directory to save extracted templates
        pattern_ids: Optional list of specific pattern IDs to extract

    Returns:
        Dictionary mapping pattern IDs to PatternTemplates
    """
    extractor = PatternTemplateExtractor()
    templates = {}

    # Get pattern files
    if pattern_ids:
        files = [patterns_dir / f"{pid}.md" for pid in pattern_ids]
    else:
        files = list(patterns_dir.glob("*.md"))

    for file_path in files:
        if not file_path.exists():
            continue

        try:
            template = extractor.extract_pattern(file_path)
            templates[template.id] = template

            # Save template as JSON
            output_file = output_dir / f"{template.id}-template.json"
            output_file.write_text(template.model_dump_json(indent=2), encoding='utf-8')

        except Exception as e:
            print(f"Error extracting {file_path}: {e}")

    return templates
