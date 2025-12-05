---
id: enhanced_8b_model_guide
title: 'Enhanced 8B Model Guide: Adapting IntelliAgent-8B for Credit Union Operations'
category: agentic_pattern
pattern_type: optimization
portability: conditional
applicability:
  project_types:
  - agent
  - rag
  - chatbot
  - automation
  - analysis
  tech_stack:
  - pydantic
  - openai
  - anthropic
  - python
  - rag
  - vector_db
  maturity_level: advanced
  use_cases:
  - High-volume production (>500 docs/day)
  - document processing
  - Loan Document Extraction
  - research
  - Loan approval → Fair Lending → ECOA → Disparate Impact
reusability:
  universal: false
  conditional:
  - depends on project type
  customization_points: []
implementation_complexity: high
best_for:
- High-volume production (>500 docs/day)
- document processing
- Loan Document Extraction
dependencies: []
related_patterns:
- Multi-Agent Orchestration Guide
- RAG Implementation Guide
- Production Operations Guide
- Human-in-the-Loop Guide
- Guardrails Implementation Guide
anti_patterns: []
code_template_id: enhanced_8b_model_guide-template
tags:
- llm
- rag
- agentic_pattern
- context
- memory
- workflow
- vector
- agent
- prompt
last_updated: '2025-12-04T20:49:03.274525'
---

# Enhanced 8B Model Guide: Adapting IntelliAgent-8B for Credit Union Operations

How to make 8B models perform like larger models through information enhancement and verification loops.

---

## Core Concept

IntelliAgent-8B demonstrated that **small models + good information retrieval + verification loops** can match larger models' performance. We adapt this pattern for credit union operations by replacing web search with internal knowledge bases.

### The Enhancement Pattern

```
Traditional 8B Model:
  User Input → 8B Model → Output (often inaccurate, hallucinates)

Enhanced 8B Model (IntelliAgent approach):
  User Input → Intent Detection → Information Retrieval → 8B Model → Verification → Correction Loop → Output
```

**Key insight:** The model doesn't need to "know" everything—it needs to know how to **retrieve, verify, and correct** its outputs.

---

## What We Adapted from IntelliAgent-8B

### 1. **Intent Classification** ✅
**Original:** Classifies queries as RESEARCH, MATH, CODING, CHAT
**Adapted:** Classifies as FILE_PROCESSING, FINANCIAL_OPERATION, IT_TICKET, MEMBER_INQUIRY

**Why it works:**
- Routes to specialized handlers
- Uses appropriate context for each task type
- Determines urgency and approval requirements

```python
# Original IntelliAgent-8B
task_type = "RESEARCH"  # For general web queries

# TrueCore adaptation
task_type = "FILE_PROCESSING"  # For loan document extraction
sub_category = "loan_doc_extraction"
requires_human_approval = True  # For compliance
```

### 2. **Multi-Source Information Retrieval** ✅
**Original:** Searches DuckDuckGo + news sites + web scraping
**Adapted:** Searches internal RAG system (policies, procedures, regulations, historical data)

**Why it works:**
- Reduces hallucinations by grounding in verified sources
- Provides domain-specific context (lending policies, BSA/AML rules)
- Citations for compliance/audit trail

```python
# Original IntelliAgent-8B
sources = search_duckduckgo("Ethiopia volcano eruption")
sources += search_news_sources("Ethiopia volcano")

# TrueCore adaptation
sources = knowledge_base.search_policies(
    query="loan approval criteria",
    collection="lending_policies",
    top_k=5
)
sources += knowledge_base.search_policies(
    query="BSA reporting thresholds",
    collection="bsa_aml_rules"
)
```

### 3. **Verification and Correction Loop** ✅ (MOST IMPORTANT)
**Original:** Compares output against web sources, retries if inaccurate
**Adapted:** Compares output against policies/regulations, corrects for compliance

**Why it works:**
- Catches policy violations before they reach production
- Automatically corrects based on authoritative sources
- Confidence scoring for human escalation

```python
# Original IntelliAgent-8B verification
def verify_output_with_google(answer, question):
    web_results = search_google(question)
    verdict = llm.check_accuracy(answer, web_results)
    if verdict == "FAIL":
        corrected = llm.regenerate(question, web_results)
    return corrected

# TrueCore adaptation
def verify_output_with_policies(output, task_type):
    policies = kb.search_policies(task_type)
    verification = llm.check_compliance(output, policies)
    if verification.verdict == "FAIL":
        corrected = llm.apply_corrections(output, verification)
    return corrected
```

### 4. **Multi-Model Routing** ✅
**Original:** Routes to Llama 3.1 8B (general), Qwen 3 8B (math), Qwen Coder 7B (coding)
**Adapted:** Routes to Llama 3.1 8B (general), DeepSeek-Math 7B (financial), Llama 3.1 8B (compliance)

**Why it works:**
- Specialist models for domain tasks (financial calculations need deterministic accuracy)
- Cost-effective (3x 8B models on single T1 GPU vs 1x 70B model)
- Parallel processing possible

```python
# Model routing logic
if intent.task_type == "FINANCIAL_OPERATION":
    model = get_financial_model()  # DeepSeek-Math for accuracy
elif intent.task_type == "FILE_PROCESSING":
    model = get_main_model()  # Llama 3.1 for extraction
elif intent.task_type == "COMPLIANCE_CHECK":
    model = get_compliance_model()  # Llama 3.1 with policy context
```

### 5. **Structured Outputs** ✅
**Original:** Returns freeform text, parses with regex
**Adapted:** Uses vLLM `guided_json` for guaranteed JSON schemas

**Why it works:**
- No parsing errors (guaranteed valid JSON)
- Type safety with Pydantic models
- Direct integration with downstream systems

```python
# Original IntelliAgent-8B (fragile)
response = llm.generate(prompt)
try:
    data = json.loads(response)
except:
    data = extract_json_with_regex(response)  # Fallback

# TrueCore adaptation (robust)
schema = LoanDocumentExtraction.model_json_schema()
sampling_params = SamplingParams(guided_json=schema)
response = llm.generate(prompt, sampling_params)
data = LoanDocumentExtraction.model_validate_json(response)  # Always valid
```

---

## How Information Feeding Improves 8B Models

### The Knowledge Enhancement Cycle

```
1. RETRIEVAL: Pull relevant policies/procedures from RAG
   ↓
2. CONTEXT INJECTION: Add to model prompt as "expert knowledge"
   ↓
3. GENERATION: Model generates output with grounded context
   ↓
4. VERIFICATION: Check output against authoritative sources
   ↓
5. CORRECTION: If verification fails, regenerate with corrections
   ↓
6. OUTPUT: Return verified, compliant result
```

### Example: Loan Document Extraction

**Without Enhancement:**
```python
# 8B model alone (prone to errors)
prompt = "Extract borrower info from this W2"
output = model.generate(prompt)
# Result: May hallucinate SSN, misread income, miss fields
```

**With Enhancement:**
```python
# Step 1: Retrieve lending policies
policies = kb.search("W2 extraction requirements")
# Returns: "Required fields: borrower name, SSN (last 4 only), employer, wages, YTD..."

# Step 2: Inject as context
prompt = f"""Lending Policy Requirements:
{policies}

Extract borrower info from this W2 following the policy requirements."""

output = model.generate(prompt)

# Step 3: Verify against policy
verification = verify_compliance(output, policies)

# Step 4: Correct if needed
if verification.verdict == "FAIL":
    corrections = f"Issues found: {verification.compliance_issues}"
    output = model.regenerate(prompt + f"\n\nCorrections needed: {corrections}")

# Result: Accurate, policy-compliant extraction
```

### Why This Works Better Than Fine-Tuning

| Approach | Cost | Flexibility | Accuracy | Time to Deploy |
|----------|------|-------------|----------|----------------|
| **Fine-tuning 8B model** | $2,000-5,000 | Low (need retrain for policy changes) | 85-90% | 2-4 weeks |
| **Enhancement pattern** | $0 (use existing model) | High (update KB instantly) | 90-95% | 1-2 days |

**Key advantage:** Policy updates don't require retraining—just update the knowledge base.

---

## Implementation Strategy for TrueCore

### Phase 1: Knowledge Base Setup (Week 1)

```python
# 1. Initialize knowledge base
kb = CreditUnionKnowledgeBase()

# 2. Load lending policies
with open("lending_policies.json") as f:
    policies = json.load(f)
    for policy in policies:
        kb.add_document(
            collection="lending_policies",
            doc_id=policy["id"],
            content=policy["content"],
            metadata={"source": "Lending Manual v2.3"}
        )

# 3. Load NCUA regulations
with open("ncua_regulations.json") as f:
    regulations = json.load(f)
    for reg in regulations:
        kb.add_document(
            collection="ncua_regulations",
            doc_id=reg["id"],
            content=reg["content"],
            metadata={"source": f"NCUA {reg['regulation_number']}"}
        )

# 4. Load IT procedures
with open("it_procedures.json") as f:
    procedures = json.load(f)
    for proc in procedures:
        kb.add_document(
            collection="it_procedures",
            doc_id=proc["id"],
            content=proc["content"],
            metadata={"source": "IT Operations Manual"}
        )
```

### Phase 2: Model Testing (Week 2)

**Test the enhancement pattern on T1 workstation:**

```python
# Initialize agent
agent = CUIntelliAgent()

# Test 1: Loan document extraction
test_cases = [
    {"type": "W2", "expected_fields": ["name", "ssn_last4", "income"]},
    {"type": "paystub", "expected_fields": ["employer", "gross_pay", "ytd"]},
    {"type": "bank_statement", "expected_fields": ["account", "balance"]}
]

for test in test_cases:
    result = agent.process(
        user_input=f"Extract data from {test['type']}",
        context={"document_text": load_test_document(test['type'])}
    )

    # Verify all expected fields extracted
    assert all(field in result for field in test["expected_fields"])

    # Verify compliance passed
    assert result["verification_status"] in ["verified", "needs_review"]
```

### Phase 3: Automation Deployment (Weeks 3-4)

**Deploy in order of risk:**

1. **IT tickets** (lowest risk)
   - Password resets
   - Software installation
   - Knowledge base queries

2. **File processing** (medium risk)
   - Document classification
   - Data extraction with human review
   - Batch processing overnight

3. **CFO operations** (requires approval)
   - Bank reconciliation with CFO review
   - Invoice processing with approval workflow
   - Report generation with validation

---

## Measuring Enhancement Effectiveness

### Key Metrics

**1. Accuracy Improvement**
```python
# Baseline (8B model alone)
baseline_accuracy = 0.75  # 75% correct extractions

# Enhanced (8B + RAG + verification)
enhanced_accuracy = 0.92  # 92% correct extractions

improvement = (enhanced_accuracy - baseline_accuracy) / baseline_accuracy
print(f"Accuracy improvement: {improvement:.1%}")  # 22.7%
```

**2. Hallucination Reduction**
```python
# Baseline: 15% hallucination rate
# Enhanced: 3% hallucination rate (due to grounded retrieval)
reduction = (0.15 - 0.03) / 0.15  # 80% reduction
```

**3. Compliance Pass Rate**
```python
# Track verification results
pass_rate = successful_verifications / total_verifications
print(f"First-pass compliance rate: {pass_rate:.1%}")

# Target: >85% pass rate on first attempt
```

**4. Time Savings**
```python
# Manual processing: 15 minutes per loan document
# Automated (enhanced 8B): 30 seconds + 2 minutes human review

time_saved_per_document = 15 - 2.5  # 12.5 minutes
documents_per_day = 50
annual_hours_saved = (12.5 / 60) * 50 * 250  # 2,604 hours/year
```

---

## Cost Analysis: Enhanced 8B vs Alternatives

### Option 1: Enhanced 8B Model (Recommended)
```
Hardware: T1 workstation (already owned)
Models: Free (Llama 3.1 8B, DeepSeek-Math 7B)
Setup: 2-4 weeks
Annual Cost: $0 (uses existing hardware)
Accuracy: 90-95% with verification
```

### Option 2: Fine-Tuned 8B Model
```
Hardware: T1 workstation
Fine-tuning: $2,000-5,000 (data labeling + compute)
Retraining: Every 3-6 months for policy updates
Annual Cost: $8,000-20,000
Accuracy: 85-90% (degrades between retraining)
```

### Option 3: API Services (OpenAI, Anthropic)
```
Hardware: None
API Costs: $0.50-2.00 per 1K tokens
Annual Cost: $50,000-150,000 (50K documents @ $1-3 each)
Accuracy: 95-98% (best)
Trade-off: Data sent to third party
```

### Option 4: 70B Model (T3 Infrastructure)
```
Hardware: T3 infrastructure ($170K-210K one-time)
Models: Free (Llama 3.1 70B)
Annual Cost: $25K-35K (power, cooling, maintenance)
Accuracy: 95-98%
Use Case: High-volume production (>500 docs/day)
```

**Recommendation:** Start with Enhanced 8B (Option 1) on T1 workstation. If handling >500 documents/day or need >95% accuracy, scale to Option 4 (70B on T3).

---

## Advanced Enhancement Techniques

### 1. **Multi-Hop Retrieval**

For complex queries requiring multiple policy references:

```python
def multi_hop_retrieval(query: str, max_hops: int = 3) -> List[str]:
    """
    Iteratively retrieve related policies
    Example: Loan approval → Fair Lending → ECOA → Disparate Impact
    """
    retrieved = []
    current_query = query

    for hop in range(max_hops):
        results = kb.search_policies(current_query, top_k=3)
        retrieved.extend(results)

        # Extract references to other policies
        references = extract_policy_references(results)
        if not references:
            break
        current_query = " ".join(references)

    return retrieved
```

### 2. **Confidence-Based Routing**

Route to larger model only when small model is uncertain:

```python
def smart_routing(query: str, context: dict) -> str:
    """Route based on confidence thresholds"""
    # Try 8B model first
    result_8b, confidence = enhanced_8b_model.generate(query, context)

    if confidence > 0.9:
        return result_8b  # High confidence, use 8B
    elif confidence > 0.7:
        # Medium confidence, verify with policies
        verification = verify_with_policies(result_8b)
        if verification.verdict == "PASS":
            return result_8b

    # Low confidence or failed verification, escalate to 70B
    return large_model_70b.generate(query, context)
```

**Cost savings:** 75%+ reduction by routing most queries to 8B model.

### 3. **Self-Consistency Checking**

Generate multiple outputs and verify consistency:

```python
def self_consistency_check(query: str, context: dict, n: int = 3) -> str:
    """Generate multiple responses and select most consistent"""
    responses = []

    for i in range(n):
        response = model.generate(query, context, temperature=0.7)
        responses.append(response)

    # Use model to judge which response is most consistent with policies
    best_response = model.select_best(responses, policies)
    return best_response
```

### 4. **Historical Decision Learning**

Learn from past decisions to improve future responses:

```python
class HistoricalDecisionMemory:
    """Store approved decisions for future reference"""

    def store_decision(self, query: str, decision: str, approval: bool):
        """Store human-approved decisions"""
        if approval:
            embedding = embedder.encode(query)
            kb.add_document(
                collection="historical_decisions",
                doc_id=generate_id(),
                content=f"Query: {query}\nDecision: {decision}",
                metadata={"approved_by": "CFO", "date": datetime.now()}
            )

    def retrieve_similar_decisions(self, query: str) -> List[str]:
        """Find similar past decisions"""
        return kb.search_policies(query, "historical_decisions", top_k=3)
```

---

## Integration with Existing Systems

### Document Processing Pipeline

```python
# Integration example: Loan document workflow
class LoanDocumentWorkflow:
    def __init__(self):
        self.agent = CUIntelliAgent()
        self.ocr = PaddleOCR()

    def process_loan_application(self, pdf_path: str) -> dict:
        # Step 1: OCR
        text = self.ocr.ocr(pdf_path)

        # Step 2: Enhanced extraction with verification
        extraction = self.agent.process(
            user_input="Extract loan application data",
            context={
                "document_text": text,
                "document_type": "loan_application"
            }
        )

        # Step 3: Route based on verification
        if extraction["result"]["verification_status"] == "verified":
            # Auto-approve for underwriter review
            self.send_to_underwriter(extraction)
        elif extraction["result"]["verification_status"] == "needs_review":
            # Flag for manual review
            self.send_to_manual_review(extraction)
        else:
            # Failed verification, request re-upload
            self.request_resubmission(extraction)

        return extraction
```

### CFO Operations Integration

```python
# Integration example: Bank reconciliation
from temporal import workflow

@workflow.defn
class BankReconciliationWorkflow:
    def __init__(self):
        self.agent = CUIntelliAgent()

    @workflow.run
    async def run(self, bank_csv_path: str, gl_csv_path: str):
        # Step 1: Enhanced reconciliation
        result = self.agent.process(
            user_input="Reconcile bank and GL",
            context={
                "bank_csv": load_csv(bank_csv_path),
                "gl_csv": load_csv(gl_csv_path)
            }
        )

        # Step 2: Human approval if needed
        if result["result"]["requires_cfo_review"]:
            approval = await workflow.execute_activity(
                request_cfo_approval,
                result
            )
            if not approval["approved"]:
                return {"status": "rejected", "reason": approval["reason"]}

        # Step 3: Post transactions to GL
        await workflow.execute_activity(
            post_to_general_ledger,
            result["result"]["matched_transactions"]
        )

        return {"status": "completed", "result": result}
```

---

## Troubleshooting Common Issues

### Issue 1: Low Verification Pass Rate (<70%)

**Cause:** Insufficient or outdated policy documents in knowledge base

**Solution:**
```python
# Audit knowledge base coverage
def audit_kb_coverage():
    test_queries = [
        "loan approval criteria",
        "fair lending requirements",
        "BSA reporting thresholds"
    ]

    for query in test_queries:
        results = kb.search_policies(query, "lending_policies")
        if not results or results[0]["score"] < 0.7:
            print(f"WARNING: Insufficient coverage for '{query}'")
            print(f"Add more documents covering this topic")
```

### Issue 2: High Latency (>5s per request)

**Cause:** Too many retrieval hops or slow model inference

**Solution:**
```python
# Optimize retrieval
Config.TOP_K_RETRIEVAL = 3  # Reduce from 5 to 3
Config.MAX_CONTEXT_LENGTH = 4096  # Limit context size

# Use KV cache for repeated queries
model = LLM(model="meta-llama/Llama-3.1-8B-Instruct", enable_prefix_caching=True)
```

### Issue 3: Inconsistent Structured Outputs

**Cause:** Model not following JSON schema

**Solution:**
```python
# Enable guided decoding (guaranteed valid JSON)
sampling_params = SamplingParams(
    guided_json=schema,
    temperature=0.1,  # Lower temperature for more deterministic outputs
    max_tokens=2048
)
```

---

## Next Steps

1. **Deploy knowledge base** (Week 1)
   - Load lending policies
   - Load NCUA regulations
   - Load IT procedures

2. **Test enhancement pattern** (Week 2)
   - Run on 50 test documents
   - Measure accuracy improvement
   - Benchmark latency

3. **Pilot automation** (Weeks 3-4)
   - Start with IT tickets (lowest risk)
   - Add file processing with human review
   - Gradually expand to CFO operations

4. **Monitor and optimize** (Ongoing)
   - Track verification pass rates
   - Update knowledge base as policies change
   - Fine-tune retrieval parameters

---

## Related Documents

- [Multi-Agent Orchestration Guide](Multi_Agent_Orchestration_Guide.md) - Multi-agent patterns
- [RAG Implementation Guide](RAG_Implementation_Guide.md) - Vector database and retrieval optimization
- [Production Operations Guide](Production_Operations_Guide.md) - Observability and monitoring
- [Human-in-the-Loop Guide](Human_in_the_Loop_Guide.md) - Approval workflows
- [Guardrails Implementation Guide](Guardrails_Implementation_Guide.md) - Compliance enforcement
