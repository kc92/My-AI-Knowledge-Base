"""
LM-as-Judge Evaluation Template (November 2025)
===============================================
Implements the 2x2 eval matrix pattern for evaluating AI agent outputs.

This template demonstrates:
- Objective evaluations (with ground truth)
- Subjective evaluations (LM as judge)
- Evaluation rubrics and scoring
- Batch evaluation with metrics

Requires: pip install openai

For production use, consider DeepEval (pip install deepeval):
- Pytest-like syntax for LLM testing
- Built-in metrics: G-Eval, hallucination, answer relevancy
- Integration with CI/CD pipelines
- Documentation: https://github.com/confident-ai/deepeval

Also recommended:
- Arize Phoenix: Multi-step agent trace evaluation
- Langfuse: Open-source observability and evaluation
- LangSmith: LangChain ecosystem integration

NOTE: 2025 research shows chain-of-thought reasoning can be "fragile" -
models may produce plausible reasoning that leads to incorrect answers.
Don't treat reasoning traces as reliable audit trails without verification.
"""

import json
from typing import Optional
from dataclasses import dataclass
from openai import OpenAI

# =============================================================================
# CONFIGURATION
# =============================================================================

client = OpenAI(
    base_url="http://localhost:11434/v1",  # Or OpenAI endpoint
    api_key="ollama"
)

JUDGE_MODEL = "qwen2.5:14b"  # Use a capable model for judging (Nov 2025 recommendation)


# =============================================================================
# EVALUATION DATA STRUCTURES
# =============================================================================

@dataclass
class EvalCase:
    """A single evaluation test case."""
    input: str
    expected_output: Optional[str] = None  # For objective evals
    actual_output: str = ""
    rubric: Optional[str] = None  # For subjective evals
    category: str = "general"


@dataclass
class EvalResult:
    """Result of an evaluation."""
    case: EvalCase
    passed: bool
    score: float  # 0.0 to 1.0
    feedback: str
    eval_type: str  # "objective" or "subjective"


# =============================================================================
# OBJECTIVE EVALUATIONS (With Ground Truth)
# =============================================================================

def eval_exact_match(case: EvalCase) -> EvalResult:
    """
    Objective eval: Check if output exactly matches expected.
    Use for: Data extraction, code output, specific formats.
    """
    passed = case.actual_output.strip() == case.expected_output.strip()

    return EvalResult(
        case=case,
        passed=passed,
        score=1.0 if passed else 0.0,
        feedback="Exact match" if passed else f"Expected: {case.expected_output}",
        eval_type="objective"
    )


def eval_contains(case: EvalCase, required_elements: list[str]) -> EvalResult:
    """
    Objective eval: Check if output contains required elements.
    Use for: Checking key facts, required sections, mandatory info.
    """
    output_lower = case.actual_output.lower()
    found = [elem for elem in required_elements if elem.lower() in output_lower]
    missing = [elem for elem in required_elements if elem.lower() not in output_lower]

    score = len(found) / len(required_elements) if required_elements else 1.0
    passed = score == 1.0

    return EvalResult(
        case=case,
        passed=passed,
        score=score,
        feedback=f"Found {len(found)}/{len(required_elements)}. Missing: {missing}" if missing else "All elements found",
        eval_type="objective"
    )


def eval_format(case: EvalCase, format_check: callable) -> EvalResult:
    """
    Objective eval: Check if output matches required format.
    Use for: JSON validation, markdown structure, length limits.
    """
    try:
        passed = format_check(case.actual_output)
        return EvalResult(
            case=case,
            passed=passed,
            score=1.0 if passed else 0.0,
            feedback="Format valid" if passed else "Format invalid",
            eval_type="objective"
        )
    except Exception as e:
        return EvalResult(
            case=case,
            passed=False,
            score=0.0,
            feedback=f"Format check error: {str(e)}",
            eval_type="objective"
        )


# =============================================================================
# SUBJECTIVE EVALUATIONS (LM as Judge)
# =============================================================================

def eval_with_lm_judge(
    case: EvalCase,
    criteria: list[str],
    rubric: Optional[str] = None
) -> EvalResult:
    """
    Subjective eval: Use LM to judge output quality.
    Use for: Writing quality, reasoning, helpfulness, accuracy.

    The 2x2 matrix position:
    - Subjective + Per-example ground truth: Use expected_output as reference
    - Subjective + Universal standard: Use rubric only
    """

    # Build the judge prompt
    criteria_text = "\n".join(f"- {c}" for c in criteria)

    if case.expected_output:
        # Subjective with reference answer
        judge_prompt = f"""You are an impartial judge evaluating AI outputs.

<task>
Evaluate the actual output against the reference answer using the given criteria.
</task>

<input>
{case.input}
</input>

<reference_answer>
{case.expected_output}
</reference_answer>

<actual_output>
{case.actual_output}
</actual_output>

<criteria>
{criteria_text}
</criteria>

<instructions>
1. Compare the actual output to the reference answer
2. Score each criterion from 0-10
3. Provide specific feedback
4. Give an overall score from 0-10

Respond in JSON format:
{{
    "criterion_scores": {{"criterion_name": score, ...}},
    "overall_score": <0-10>,
    "feedback": "specific feedback",
    "strengths": ["..."],
    "weaknesses": ["..."]
}}
</instructions>"""
    else:
        # Subjective with universal rubric
        rubric_text = rubric or "Use professional standards for the task type."
        judge_prompt = f"""You are an impartial judge evaluating AI outputs.

<task>
Evaluate the output quality using the given criteria and rubric.
</task>

<input>
{case.input}
</input>

<actual_output>
{case.actual_output}
</actual_output>

<criteria>
{criteria_text}
</criteria>

<rubric>
{rubric_text}
</rubric>

<instructions>
1. Evaluate the output against each criterion
2. Score each criterion from 0-10
3. Provide specific, actionable feedback
4. Give an overall score from 0-10

Respond in JSON format:
{{
    "criterion_scores": {{"criterion_name": score, ...}},
    "overall_score": <0-10>,
    "feedback": "specific feedback",
    "strengths": ["..."],
    "weaknesses": ["..."]
}}
</instructions>"""

    # Call the judge model
    try:
        response = client.chat.completions.create(
            model=JUDGE_MODEL,
            messages=[{"role": "user", "content": judge_prompt}],
            temperature=0.3,  # Lower temperature for consistent judging
            max_tokens=1000
        )

        judge_response = response.choices[0].message.content

        # Parse JSON response
        # Find JSON in response (handle markdown code blocks)
        json_start = judge_response.find('{')
        json_end = judge_response.rfind('}') + 1
        if json_start != -1 and json_end > json_start:
            judge_data = json.loads(judge_response[json_start:json_end])
        else:
            raise ValueError("No JSON found in judge response")

        overall_score = judge_data.get("overall_score", 5) / 10.0
        feedback = judge_data.get("feedback", "No feedback provided")

        return EvalResult(
            case=case,
            passed=overall_score >= 0.7,  # 70% threshold
            score=overall_score,
            feedback=feedback,
            eval_type="subjective"
        )

    except Exception as e:
        return EvalResult(
            case=case,
            passed=False,
            score=0.0,
            feedback=f"Judge error: {str(e)}",
            eval_type="subjective"
        )


# =============================================================================
# EVALUATION RUNNER
# =============================================================================

def run_eval_suite(
    cases: list[EvalCase],
    eval_function: callable
) -> dict:
    """
    Run evaluation suite and compute metrics.
    """
    results = []

    for case in cases:
        result = eval_function(case)
        results.append(result)

    # Compute metrics
    total = len(results)
    passed = sum(1 for r in results if r.passed)
    avg_score = sum(r.score for r in results) / total if total > 0 else 0

    return {
        "total_cases": total,
        "passed": passed,
        "failed": total - passed,
        "pass_rate": passed / total if total > 0 else 0,
        "average_score": avg_score,
        "results": results
    }


def print_eval_report(suite_results: dict):
    """Print a formatted evaluation report."""
    print("\n" + "=" * 60)
    print("EVALUATION REPORT")
    print("=" * 60)

    print(f"\nTotal Cases: {suite_results['total_cases']}")
    print(f"Passed: {suite_results['passed']}")
    print(f"Failed: {suite_results['failed']}")
    print(f"Pass Rate: {suite_results['pass_rate']:.1%}")
    print(f"Average Score: {suite_results['average_score']:.2f}")

    print("\n" + "-" * 60)
    print("DETAILED RESULTS")
    print("-" * 60)

    for i, result in enumerate(suite_results['results'], 1):
        status = "PASS" if result.passed else "FAIL"
        print(f"\nCase {i}: [{status}] Score: {result.score:.2f}")
        print(f"  Input: {result.case.input[:50]}...")
        print(f"  Feedback: {result.feedback}")


# =============================================================================
# EXAMPLE USAGE
# =============================================================================

def main():
    """
    Example: Evaluate a summarization task.
    """

    # Example test cases
    test_cases = [
        EvalCase(
            input="Summarize the key benefits of AI agents",
            actual_output="""AI agents offer several key benefits:
1. 24/7 availability for continuous operation
2. Cost-effectiveness at scale
3. Consistent performance without fatigue
4. Ability to process large amounts of data quickly
5. Hyper-personalization for individual users""",
            category="summarization"
        ),
        EvalCase(
            input="What are the 6 components of an AI agent?",
            expected_output="Model, Tools, Knowledge & Memory, Audio & Speech, Guardrails, Orchestration",
            actual_output="The six components are: Model, Tools, Memory, Speech, Guardrails, and Orchestration",
            category="factual"
        ),
    ]

    # Define evaluation criteria
    criteria = [
        "Accuracy: Information is factually correct",
        "Completeness: All key points are covered",
        "Clarity: Easy to understand",
        "Conciseness: No unnecessary information"
    ]

    rubric = """
    10: Excellent - Complete, accurate, clear, well-structured
    7-9: Good - Minor omissions or clarity issues
    4-6: Fair - Missing key points or unclear
    1-3: Poor - Significant errors or missing information
    0: Fail - Completely wrong or off-topic
    """

    # Run subjective evaluation
    print("Running LM-as-Judge Evaluation...")

    def eval_func(case):
        return eval_with_lm_judge(case, criteria, rubric)

    results = run_eval_suite(test_cases, eval_func)
    print_eval_report(results)

    # Example of objective evaluation
    print("\n" + "=" * 60)
    print("OBJECTIVE EVALUATION EXAMPLE")
    print("=" * 60)

    # Check if response contains required elements
    required = ["Model", "Tools", "Memory", "Guardrails", "Orchestration"]
    obj_result = eval_contains(test_cases[1], required)
    print(f"\nContains check: {obj_result.feedback}")
    print(f"Score: {obj_result.score:.2f}")


if __name__ == "__main__":
    main()
