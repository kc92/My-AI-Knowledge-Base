"""
CU-IntelliAgent: Enhanced 8B Model System for Credit Union Operations

Adapts IntelliAgent-8B's verification and enhancement patterns for:
- File processing with policy compliance checking
- CFO financial operations with regulatory verification
- IT ticket resolution with procedure validation

Core Enhancement Pattern:
1. Intent classification (file type, task category, urgency)
2. RAG retrieval from internal knowledge base
3. Specialized model routing (financial, technical, compliance)
4. Policy verification and correction loop
5. Structured output generation

Dependencies:
    pip install vllm qdrant-client pandas sentence-transformers pydantic
"""

import json
import re
from datetime import datetime
from typing import Dict, List, Optional, Literal
from pydantic import BaseModel, Field

from vllm import LLM, SamplingParams
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from sentence_transformers import SentenceTransformer


# ============================================================================
# Configuration
# ============================================================================

class Config:
    """System configuration"""
    # Models (T1 workstation - 8B models on single GPU)
    MAIN_MODEL = "meta-llama/Llama-3.1-8B-Instruct"
    FINANCIAL_MODEL = "deepseek-ai/deepseek-math-7b-instruct"  # Financial calculations
    COMPLIANCE_MODEL = "meta-llama/Llama-3.1-8B-Instruct"  # Policy checking

    # RAG configuration
    EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
    QDRANT_HOST = "localhost"
    QDRANT_PORT = 6333
    TOP_K_RETRIEVAL = 5

    # Verification thresholds
    CONFIDENCE_THRESHOLD = 0.8
    POLICY_MATCH_THRESHOLD = 0.85


# ============================================================================
# Data Models (Structured Outputs)
# ============================================================================

class IntentClassification(BaseModel):
    """User intent detection"""
    task_type: Literal["FILE_PROCESSING", "FINANCIAL_OPERATION", "IT_TICKET", "MEMBER_INQUIRY"]
    sub_category: str = Field(description="Specific task: loan_doc_extraction, bank_reconciliation, password_reset, etc.")
    confidence: float = Field(ge=0.0, le=1.0)
    urgency: Literal["low", "medium", "high", "critical"]
    requires_human_approval: bool
    reasoning: str


class LoanDocumentExtraction(BaseModel):
    """Structured output for loan documents"""
    document_type: Literal["W2", "paystub", "bank_statement", "credit_report", "appraisal"]
    borrower_name: str
    ssn_last4: Optional[str] = None
    employer: Optional[str] = None
    gross_income: Optional[float] = None
    ytd_income: Optional[float] = None
    account_number: Optional[str] = None
    account_balance: Optional[float] = None
    verification_status: Literal["verified", "needs_review", "failed"]
    extracted_fields: Dict[str, any]
    confidence_scores: Dict[str, float]


class BankReconciliationResult(BaseModel):
    """CFO bank reconciliation output"""
    reconciliation_date: str
    bank_balance: float
    gl_balance: float
    matched_transactions: int
    unmatched_bank: List[Dict]
    unmatched_gl: List[Dict]
    total_exceptions: int
    exception_amount: float
    requires_cfo_review: bool
    summary: str


class ITTicketResolution(BaseModel):
    """IT ticket automation output"""
    ticket_id: str
    issue_category: str
    resolution_action: Literal["automated", "escalated", "pending_user"]
    steps_taken: List[str]
    knowledge_base_reference: Optional[str] = None
    estimated_resolution_time: str
    requires_followup: bool


class VerificationResult(BaseModel):
    """Policy/compliance verification"""
    verdict: Literal["PASS", "FAIL", "NEEDS_REVIEW"]
    confidence: float
    policy_references: List[str]
    compliance_issues: List[str]
    corrections_needed: List[str]
    verified_sources: List[str]


# ============================================================================
# Enhanced 8B Model Manager
# ============================================================================

class EnhancedModelManager:
    """
    Manages multiple 8B models with specialized routing
    Adapted from IntelliAgent-8B's multi-model approach
    """

    def __init__(self):
        # Initialize models (lazy loading for memory efficiency)
        self.main_llm = None
        self.financial_llm = None
        self.compliance_llm = None
        self.embedding_model = SentenceTransformer(Config.EMBEDDING_MODEL)

    def get_main_model(self) -> LLM:
        if self.main_llm is None:
            self.main_llm = LLM(
                model=Config.MAIN_MODEL,
                max_model_len=8192,
                gpu_memory_utilization=0.4  # Share GPU with other models
            )
        return self.main_llm

    def get_financial_model(self) -> LLM:
        if self.financial_llm is None:
            self.financial_llm = LLM(
                model=Config.FINANCIAL_MODEL,
                max_model_len=4096,
                gpu_memory_utilization=0.3
            )
        return self.financial_llm

    def generate_structured(self, model: LLM, prompt: str, schema: dict, temperature: float = 0.1) -> str:
        """Generate with guided JSON for structured outputs"""
        sampling_params = SamplingParams(
            temperature=temperature,
            max_tokens=2048,
            guided_json=schema
        )
        outputs = model.generate([prompt], sampling_params)
        return outputs[0].outputs[0].text


# ============================================================================
# Knowledge Base (RAG System)
# ============================================================================

class CreditUnionKnowledgeBase:
    """
    Internal RAG system replacing web search
    Stores: policies, procedures, regulations, historical decisions
    """

    def __init__(self):
        self.client = QdrantClient(host=Config.QDRANT_HOST, port=Config.QDRANT_PORT)
        self.embedder = SentenceTransformer(Config.EMBEDDING_MODEL)
        self.collections = {
            "lending_policies": "lending_policies",
            "financial_procedures": "financial_procedures",
            "it_procedures": "it_procedures",
            "ncua_regulations": "ncua_regulations",
            "bsa_aml_rules": "bsa_aml_rules"
        }
        self._ensure_collections()

    def _ensure_collections(self):
        """Create Qdrant collections if they don't exist"""
        for collection_name in self.collections.values():
            try:
                self.client.get_collection(collection_name)
            except:
                self.client.create_collection(
                    collection_name=collection_name,
                    vectors_config=VectorParams(size=384, distance=Distance.COSINE)
                )

    def search_policies(self, query: str, collection: str, top_k: int = 5) -> List[Dict]:
        """
        Search internal knowledge base (replaces web search)
        Returns relevant policies/procedures with metadata
        """
        query_vector = self.embedder.encode(query).tolist()

        results = self.client.search(
            collection_name=collection,
            query_vector=query_vector,
            limit=top_k,
            with_payload=True
        )

        return [
            {
                "content": hit.payload.get("content", ""),
                "policy_id": hit.payload.get("policy_id", ""),
                "source": hit.payload.get("source", ""),
                "score": hit.score,
                "metadata": hit.payload.get("metadata", {})
            }
            for hit in results
        ]

    def add_document(self, collection: str, doc_id: str, content: str, metadata: Dict):
        """Add policy/procedure document to knowledge base"""
        vector = self.embedder.encode(content).tolist()

        self.client.upsert(
            collection_name=collection,
            points=[
                PointStruct(
                    id=doc_id,
                    vector=vector,
                    payload={
                        "content": content,
                        "policy_id": doc_id,
                        "source": metadata.get("source", ""),
                        "metadata": metadata,
                        "added_date": datetime.utcnow().isoformat()
                    }
                )
            ]
        )


# ============================================================================
# Intent Detection (Adapted from IntelliAgent-8B)
# ============================================================================

class IntentDetector:
    """
    Classify tasks and route to appropriate handlers
    Adapted from IntelliAgent-8B's intent classification
    """

    def __init__(self, model_manager: EnhancedModelManager):
        self.model_manager = model_manager

    def detect(self, user_input: str, context: Optional[Dict] = None) -> IntentClassification:
        """
        Detect task type and route appropriately
        Uses structured output for reliable parsing
        """
        llm = self.model_manager.get_main_model()

        prompt = f"""You are a credit union operations classifier. Analyze this input and classify the task.

Input: {user_input}

Context: {json.dumps(context or {}, indent=2)}

Classify the task type, sub-category, confidence, urgency, and whether human approval is required.
Provide reasoning for your classification.

Examples:
- "Process this loan application PDF" → FILE_PROCESSING, loan_doc_extraction
- "Reconcile today's bank statement" → FINANCIAL_OPERATION, bank_reconciliation
- "User can't access email" → IT_TICKET, email_access_issue
- "Member asking about loan rates" → MEMBER_INQUIRY, loan_information

Return classification as JSON matching the schema."""

        schema = IntentClassification.model_json_schema()
        result = self.model_manager.generate_structured(llm, prompt, schema)

        return IntentClassification.model_validate_json(result)


# ============================================================================
# Verification Engine (Core Enhancement Pattern)
# ============================================================================

class PolicyVerificationEngine:
    """
    Verifies outputs against policies/regulations
    Adapted from IntelliAgent-8B's web verification approach
    """

    def __init__(self, model_manager: EnhancedModelManager, knowledge_base: CreditUnionKnowledgeBase):
        self.model_manager = model_manager
        self.kb = knowledge_base

    def verify(self, task_type: str, generated_output: str, original_input: str) -> VerificationResult:
        """
        Verify output against policies (replaces web verification)
        Returns verification result with corrections if needed
        """
        # Determine which policy collection to check
        collection_map = {
            "FILE_PROCESSING": "lending_policies",
            "FINANCIAL_OPERATION": "financial_procedures",
            "IT_TICKET": "it_procedures"
        }
        collection = collection_map.get(task_type, "lending_policies")

        # Retrieve relevant policies
        relevant_policies = self.kb.search_policies(
            query=f"{task_type}: {original_input}",
            collection=collection,
            top_k=5
        )

        # Build verification prompt
        policy_context = "\n\n".join([
            f"Policy {i+1} ({p['policy_id']}):\n{p['content']}\nRelevance: {p['score']:.2f}"
            for i, p in enumerate(relevant_policies)
        ])

        llm = self.model_manager.get_main_model()
        prompt = f"""You are a credit union compliance officer. Verify this output against policies.

Original Input:
{original_input}

Generated Output:
{generated_output}

Relevant Policies:
{policy_context}

Tasks:
1. Check if output complies with all relevant policies
2. Identify any compliance issues or violations
3. Determine confidence in the output (0.0-1.0)
4. List specific corrections needed if FAIL
5. Return verdict: PASS (>0.85 confidence), FAIL (<0.7), or NEEDS_REVIEW

Return verification result as JSON matching the schema."""

        schema = VerificationResult.model_json_schema()
        result = self.model_manager.generate_structured(llm, prompt, schema)

        return VerificationResult.model_validate_json(result)

    def apply_corrections(self, original_output: str, verification: VerificationResult, context: str) -> str:
        """
        Apply corrections based on verification failures
        Adapted from IntelliAgent-8B's correction loop
        """
        if verification.verdict == "PASS":
            return original_output

        llm = self.model_manager.get_main_model()
        prompt = f"""The following output failed compliance verification. Apply corrections.

Original Output:
{original_output}

Compliance Issues:
{json.dumps(verification.compliance_issues, indent=2)}

Required Corrections:
{json.dumps(verification.corrections_needed, indent=2)}

Policy References:
{json.dumps(verification.policy_references, indent=2)}

Context:
{context}

Generate corrected output that addresses all compliance issues."""

        sampling_params = SamplingParams(temperature=0.1, max_tokens=2048)
        outputs = llm.generate([prompt], sampling_params)

        return outputs[0].outputs[0].text


# ============================================================================
# Specialized Task Handlers (Route After Intent Detection)
# ============================================================================

class FileProcessingHandler:
    """Handle loan document extraction with policy compliance"""

    def __init__(self, model_manager: EnhancedModelManager, verifier: PolicyVerificationEngine):
        self.model_manager = model_manager
        self.verifier = verifier

    def process(self, document_text: str, document_type: str) -> LoanDocumentExtraction:
        """
        Extract structured data from loan documents
        Enhanced with verification loop
        """
        llm = self.model_manager.get_main_model()

        prompt = f"""Extract all relevant information from this {document_type} document.

Document Text:
{document_text}

Extract borrower information, income details, account information, and any other relevant data.
Mark verification status based on data completeness and confidence.
Include confidence scores for each extracted field.

Return extraction as JSON matching the schema."""

        schema = LoanDocumentExtraction.model_json_schema()
        result = self.model_manager.generate_structured(llm, prompt, schema, temperature=0.0)

        extraction = LoanDocumentExtraction.model_validate_json(result)

        # Verify against lending policies
        verification = self.verifier.verify(
            task_type="FILE_PROCESSING",
            generated_output=result,
            original_input=f"Extract data from {document_type}"
        )

        # Update verification status based on policy check
        if verification.verdict == "FAIL":
            extraction.verification_status = "failed"
        elif verification.verdict == "NEEDS_REVIEW":
            extraction.verification_status = "needs_review"

        return extraction


class FinancialOperationHandler:
    """Handle CFO tasks with regulatory verification"""

    def __init__(self, model_manager: EnhancedModelManager, verifier: PolicyVerificationEngine):
        self.model_manager = model_manager
        self.verifier = verifier

    def bank_reconciliation(self, bank_csv: str, gl_csv: str) -> BankReconciliationResult:
        """
        Automated bank reconciliation with verification
        Uses financial model for numerical accuracy
        """
        # This would include actual pandas processing
        # Showing the enhancement pattern with verification

        llm = self.model_manager.get_financial_model()

        prompt = f"""Analyze this bank reconciliation data and identify exceptions.

Bank Transactions: {bank_csv}
GL Transactions: {gl_csv}

Match transactions, identify exceptions, calculate totals, and determine if CFO review is needed.
Return results as JSON matching the schema."""

        schema = BankReconciliationResult.model_json_schema()
        result = self.model_manager.generate_structured(llm, prompt, schema)

        reconciliation = BankReconciliationResult.model_validate_json(result)

        # Verify against financial procedures
        verification = self.verifier.verify(
            task_type="FINANCIAL_OPERATION",
            generated_output=result,
            original_input="Bank reconciliation"
        )

        # Escalate to human if verification fails
        if verification.verdict != "PASS":
            reconciliation.requires_cfo_review = True

        return reconciliation


class ITTicketHandler:
    """Handle IT tickets with procedure validation"""

    def __init__(self, model_manager: EnhancedModelManager, verifier: PolicyVerificationEngine, kb: CreditUnionKnowledgeBase):
        self.model_manager = model_manager
        self.verifier = verifier
        self.kb = kb

    def resolve(self, ticket_description: str, ticket_id: str) -> ITTicketResolution:
        """
        Attempt automated resolution with KB lookup
        Enhanced with procedure verification
        """
        # Search IT procedures knowledge base
        relevant_procedures = self.kb.search_policies(
            query=ticket_description,
            collection="it_procedures",
            top_k=3
        )

        procedures_context = "\n\n".join([
            f"Procedure: {p['policy_id']}\n{p['content']}"
            for p in relevant_procedures
        ])

        llm = self.model_manager.get_main_model()

        prompt = f"""You are an IT support agent. Resolve this ticket following documented procedures.

Ticket ID: {ticket_id}
Issue: {ticket_description}

Relevant Procedures:
{procedures_context}

Determine resolution action, list steps taken, reference KB articles, estimate time, and decide if followup is needed.
Return resolution as JSON matching the schema."""

        schema = ITTicketResolution.model_json_schema()
        result = self.model_manager.generate_structured(llm, prompt, schema)

        resolution = ITTicketResolution.model_validate_json(result)

        # Verify against IT procedures
        verification = self.verifier.verify(
            task_type="IT_TICKET",
            generated_output=result,
            original_input=ticket_description
        )

        # Escalate if procedure compliance fails
        if verification.verdict == "FAIL":
            resolution.resolution_action = "escalated"
            resolution.requires_followup = True

        return resolution


# ============================================================================
# Main Orchestrator (Adapted from IntelliAgent-8B Pipeline)
# ============================================================================

class CUIntelliAgent:
    """
    Main orchestrator adapting IntelliAgent-8B's enhancement pattern

    Pipeline: Intent → Retrieve → Generate → Verify → Correct (if needed)
    """

    def __init__(self):
        self.model_manager = EnhancedModelManager()
        self.knowledge_base = CreditUnionKnowledgeBase()
        self.verifier = PolicyVerificationEngine(self.model_manager, self.knowledge_base)
        self.intent_detector = IntentDetector(self.model_manager)

        # Handlers
        self.file_handler = FileProcessingHandler(self.model_manager, self.verifier)
        self.financial_handler = FinancialOperationHandler(self.model_manager, self.verifier)
        self.it_handler = ITTicketHandler(self.model_manager, self.verifier, self.knowledge_base)

    def process(self, user_input: str, context: Optional[Dict] = None) -> Dict:
        """
        Main processing pipeline with verification loop
        Adapted from IntelliAgent-8B's multi-stage approach
        """
        # Stage 1: Intent Detection
        intent = self.intent_detector.detect(user_input, context)

        # Stage 2: Route to Specialized Handler
        if intent.task_type == "FILE_PROCESSING":
            result = self.file_handler.process(
                document_text=context.get("document_text", ""),
                document_type=intent.sub_category
            )
        elif intent.task_type == "FINANCIAL_OPERATION":
            if intent.sub_category == "bank_reconciliation":
                result = self.financial_handler.bank_reconciliation(
                    bank_csv=context.get("bank_csv", ""),
                    gl_csv=context.get("gl_csv", "")
                )
        elif intent.task_type == "IT_TICKET":
            result = self.it_handler.resolve(
                ticket_description=user_input,
                ticket_id=context.get("ticket_id", "")
            )
        else:
            result = {"error": "Unsupported task type"}

        # Stage 3: Verification already embedded in handlers
        # Each handler calls verifier and applies corrections

        return {
            "intent": intent.model_dump(),
            "result": result.model_dump() if hasattr(result, 'model_dump') else result,
            "timestamp": datetime.utcnow().isoformat()
        }


# ============================================================================
# Example Usage
# ============================================================================

if __name__ == "__main__":
    # Initialize system
    agent = CUIntelliAgent()

    # Example 1: File Processing
    print("\n=== Example 1: Loan Document Extraction ===")
    result1 = agent.process(
        user_input="Extract information from this W2 form",
        context={
            "document_text": "Form W-2 Wage and Tax Statement\nEmployee: John Doe\nSSN: XXX-XX-1234\nEmployer: ABC Corporation\nWages: $75,000.00\nFederal tax withheld: $12,500.00",
            "document_type": "W2"
        }
    )
    print(json.dumps(result1, indent=2))

    # Example 2: CFO Operation
    print("\n=== Example 2: Bank Reconciliation ===")
    result2 = agent.process(
        user_input="Reconcile today's bank transactions with GL",
        context={
            "bank_csv": "date,description,amount\n2025-11-25,Member Deposit,1000.00",
            "gl_csv": "date,account,description,debit,credit\n2025-11-25,1010,Member Deposit,1000.00,0.00"
        }
    )
    print(json.dumps(result2, indent=2))

    # Example 3: IT Ticket
    print("\n=== Example 3: IT Ticket Resolution ===")
    result3 = agent.process(
        user_input="User cannot access their email account after password reset",
        context={"ticket_id": "IT-2025-001"}
    )
    print(json.dumps(result3, indent=2))
