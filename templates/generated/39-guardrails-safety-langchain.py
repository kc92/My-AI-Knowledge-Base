"""
39. Guardrails & Safety - LangChain Guardrails Implementation

Implement checks for all inputs and outputs to detect and mitigate harmful content, personal identifiable information (PII), and injection attacks. Classify risk levels and apply appropriate controls like redaction, blocking, or sandboxing.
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
                issues.append(f"Blocked pattern detected: {pattern}")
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
                issues.append(f"Harmful content detected: {pattern}")
                return "[Content blocked by safety filter]", issues

        return text, issues

    def run(self, input_text: str) -> dict:
        """Run LLM with guardrails."""
        # Validate input
        clean_input, input_issues = self.validate_input(input_text)

        if not clean_input:
            return {"output": "Input rejected", "issues": input_issues}

        # Run LLM
        prompt = PromptTemplate(
            template="{input}",
            input_variables=["input"]
        )
        chain = LLMChain(llm=self.llm, prompt=prompt)
        output = chain.run(clean_input)

        # Validate output
        safe_output, output_issues = self.validate_output(output)

        return {
            "output": safe_output,
            "issues": input_issues + output_issues
        }

# Usage
if __name__ == "__main__":
    llm = ChatOpenAI(model="gpt-4")
    chain = GuardrailsChain(llm)

    result = chain.run("Process this: John Doe, SSN: 123-45-6789")
    print(result)
