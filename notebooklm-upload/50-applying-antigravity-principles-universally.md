---
id: 50-applying-antigravity-principles-universally
title: Applying Antigravity Principles to Universal Agentic Workflows
category: comprehensive_guide
portability: universal
applicability:
  project_types:
  - agent
  - rag
  - chatbot
  - automation
  - analysis
  tech_stack:
  - langgraph
  - crewai
  - anthropic
  - python
  - typescript
  - fastapi
  maturity_level: advanced
  use_cases:
  - research
  - 'async def main():'
  - '```'
  - code
reusability:
  universal: true
  conditional: []
  customization_points:
  - Changes
  - '**Key Functions**:'
  - File
  - as complete or provide feedback
  - '"Review implementation plan"'
implementation_complexity: high
best_for:
- research
- 'async def main():'
- '```'
dependencies: []
related_patterns:
- planning
- multi-agent
- human-in-the-loop
anti_patterns: []
tags:
- llm
- rag
- tools
- context
- workflow
- comprehensive_guide
- agent
- prompt
last_updated: '2025-12-04T20:49:02.659632'
---

# Applying Antigravity Principles to Universal Agentic Workflows

## Overview

While Antigravity provides native implementations of orchestration-first development, its core principles can be applied to any agentic workflow system. This guide shows how to implement Antigravity's seven key concepts in Claude Code, Cursor, custom agent frameworks, and general AI workflows.

---

## 1. Multi-Agent Orchestration (Agent Manager Alternative)

### The Principle
Run multiple specialized agents in parallel, each focused on different aspects of a project, with centralized monitoring.

### Implementation in Claude Code

**Using Multiple Chat Sessions**:
```
Session Management Strategy:
├─ Session 1: "Research Agent" - Investigation & documentation
├─ Session 2: "Frontend Agent" - UI implementation
├─ Session 3: "Backend Agent" - API development
└─ Session 4: "Testing Agent" - QA and validation
```

**Practical Workflow**:
```markdown
# Project: E-commerce Platform

## Agent Assignments
1. Open 4 separate Claude Code sessions
2. Name each session clearly (use /rename command if available)
3. Give each agent specific context and constraints

### Research Agent (Session 1)
Prompt: "You are the research agent. Your only job is to investigate
best practices for payment processing integration. Do not write code.
Document findings in research-notes.md"

### Frontend Agent (Session 2)
Prompt: "You are the frontend agent. Focus only on UI components in
/src/components. Follow the design system in /docs/design-system.md"

### Backend Agent (Session 3)
Prompt: "You are the backend agent. Work only in /api directory.
Follow RESTful conventions documented in /docs/api-standards.md"

### Testing Agent (Session 4)
Prompt: "You are the testing agent. Review code from other sessions
and write tests. Do not modify application code."
```

**Coordination Mechanism**:
```bash
# Create a coordination file
touch .agent-coordination/status.md

# Each agent updates their section
## Research Agent Status
- [ ] Payment gateway research
- [x] Security compliance review
- [ ] Cost comparison

## Frontend Agent Status
- [x] Checkout form component
- [ ] Payment method selector
- [ ] Error handling UI

## Backend Agent Status
- [ ] Payment endpoint
- [x] Webhook handler
- [ ] Transaction logging

## Testing Agent Status
- [ ] Unit tests for payment flow
- [ ] Integration tests
- [ ] Security testing
```

### Implementation in Cursor

**Tab-Based Multi-Agent Pattern**:
```
Strategy: Use Cursor's composer feature with different tabs

Tab 1: research.md (Research mode)
Tab 2: frontend-work/ (Implementation mode)
Tab 3: backend-work/ (Implementation mode)
Tab 4: tests/ (Validation mode)

Coordination:
- Use composer to coordinate across tabs
- Reference files from other tabs explicitly
- Maintain shared context document
```

### Implementation in Custom Frameworks

**Using LangGraph or Similar**:
```python
from langgraph.graph import StateGraph, END
from typing import TypedDict, List

class ProjectState(TypedDict):
    research_findings: str
    frontend_code: str
    backend_code: str
    test_results: str
    current_agent: str

# Define specialized agents
research_agent = create_agent("research", research_tools)
frontend_agent = create_agent("frontend", frontend_tools)
backend_agent = create_agent("backend", backend_tools)
testing_agent = create_agent("testing", testing_tools)

# Create workflow graph
workflow = StateGraph(ProjectState)

# Add nodes (agents)
workflow.add_node("research", research_agent)
workflow.add_node("frontend", frontend_agent)
workflow.add_node("backend", backend_agent)
workflow.add_node("testing", testing_agent)

# Define parallel execution
workflow.add_edge("research", "frontend")  # Can run in parallel
workflow.add_edge("research", "backend")   # Can run in parallel
workflow.add_edge("frontend", "testing")   # Sequential dependency
workflow.add_edge("backend", "testing")    # Sequential dependency

# Set entry point
workflow.set_entry_point("research")
workflow.add_edge("testing", END)

# Compile and run
app = workflow.compile()
result = app.invoke({
    "research_findings": "",
    "frontend_code": "",
    "backend_code": "",
    "test_results": "",
    "current_agent": "research"
})
```

**Using CrewAI**:
```python
from crewai import Agent, Task, Crew, Process

# Define specialized agents
researcher = Agent(
    role='Research Specialist',
    goal='Investigate technical approaches and document findings',
    backstory='Expert at finding best practices and evaluating options',
    allow_delegation=False,
    verbose=True
)

frontend_dev = Agent(
    role='Frontend Developer',
    goal='Build user interfaces following design system',
    backstory='Specialized in React and modern UI frameworks',
    allow_delegation=False,
    verbose=True
)

backend_dev = Agent(
    role='Backend Developer',
    goal='Implement robust APIs and business logic',
    backstory='Expert in scalable backend architecture',
    allow_delegation=False,
    verbose=True
)

qa_engineer = Agent(
    role='QA Engineer',
    goal='Ensure code quality through comprehensive testing',
    backstory='Specialist in test automation and quality assurance',
    allow_delegation=False,
    verbose=True
)

# Define tasks
research_task = Task(
    description='Research payment gateway options and security requirements',
    agent=researcher,
    expected_output='Detailed research document with recommendations'
)

frontend_task = Task(
    description='Build checkout UI components',
    agent=frontend_dev,
    expected_output='Functional checkout interface',
    context=[research_task]  # Depends on research
)

backend_task = Task(
    description='Implement payment processing API',
    agent=backend_dev,
    expected_output='Working payment API endpoints',
    context=[research_task]  # Depends on research
)

testing_task = Task(
    description='Create comprehensive test suite',
    agent=qa_engineer,
    expected_output='Complete test coverage report',
    context=[frontend_task, backend_task]  # Depends on implementation
)

# Create crew with parallel process
crew = Crew(
    agents=[researcher, frontend_dev, backend_dev, qa_engineer],
    tasks=[research_task, frontend_task, backend_task, testing_task],
    process=Process.hierarchical,  # Or Process.sequential
    verbose=True
)

# Execute
result = crew.kickoff()
```

### DIY Inbox System

**Create a Centralized Dashboard**:
```markdown
# .agent-status/dashboard.md

Last Updated: 2025-12-04 15:30:00

## Active Agents

### 🔬 Research Agent
**Status**: ✅ Completed
**Progress**: 100%
**Last Update**: 15:25:00
**Output**: research-findings.md
**Next Action**: None

### 🎨 Frontend Agent
**Status**: 🔄 In Progress
**Progress**: 65%
**Last Update**: 15:28:00
**Current Task**: Implementing payment form validation
**Blockers**: None
**Next Action**: Error state handling

### ⚙️ Backend Agent
**Status**: 🔄 In Progress
**Progress**: 45%
**Last Update**: 15:30:00
**Current Task**: Setting up webhook endpoints
**Blockers**: Waiting for payment provider credentials
**Next Action**: Complete authentication logic

### 🧪 Testing Agent
**Status**: ⏸️ Waiting
**Progress**: 0%
**Dependencies**: Frontend Agent (65%), Backend Agent (45%)
**Next Action**: Begin unit tests when implementations reach 80%

## Notifications
- ⚠️ Backend Agent blocked on credentials (15:30:00)
- ✅ Research Agent completed analysis (15:25:00)
- 📝 Frontend Agent needs review at 80% (estimated 16:00:00)
```

**Automated Updates Script**:
```bash
#!/bin/bash
# update-agent-status.sh

AGENT_NAME=$1
STATUS=$2
PROGRESS=$3
MESSAGE=$4

TIMESTAMP=$(date "+%H:%M:%S")
DASHBOARD=".agent-status/dashboard.md"

# Update specific agent section
sed -i "/$AGENT_NAME/,/###/{
    s/\*\*Status\*\*:.*/\*\*Status\*\*: $STATUS/
    s/\*\*Progress\*\*:.*/\*\*Progress\*\*: $PROGRESS%/
    s/\*\*Last Update\*\*:.*/\*\*Last Update\*\*: $TIMESTAMP/
}" $DASHBOARD

# Add notification if important
if [ "$STATUS" == "⚠️ Blocked" ] || [ "$PROGRESS" -ge 80 ]; then
    echo "- $STATUS $AGENT_NAME: $MESSAGE ($TIMESTAMP)" >> $DASHBOARD
fi
```

**Usage**:
```bash
# Frontend agent updates status
./update-agent-status.sh "Frontend Agent" "🔄 In Progress" 65 "Implementing validation"

# Backend agent reports blocker
./update-agent-status.sh "Backend Agent" "⚠️ Blocked" 45 "Need credentials"
```

---

## 2. Asynchronous Feedback System

### The Principle
Provide feedback to agents without stopping execution, allowing for continuous refinement without context loss.

### Implementation in Claude Code

**Strategy 1: Comment-Driven Development**:
```markdown
# implementation-plan.md

## Phase 1: Authentication Setup
<!-- FEEDBACK: Use JWT instead of sessions for stateless auth -->
- Set up user authentication system
- Implement session management
<!-- FEEDBACK: Add OAuth2 support for Google/GitHub -->
- Create login/logout endpoints
- Build password reset flow

## Phase 2: Database Schema
- Design user table
<!-- FEEDBACK: Add soft delete column for GDPR compliance -->
- Create migrations
- Set up relationships
<!-- FEEDBACK: Missing: audit log table for security -->

## Phase 3: API Development
- Build REST endpoints
<!-- FEEDBACK: Consider GraphQL for complex queries -->
- Implement validation
- Add error handling
<!-- FEEDBACK: APPROVED - looks good -->
```

**Workflow**:
```
1. Agent generates plan → saves to implementation-plan.md
2. You review and add <!-- FEEDBACK: --> comments
3. Prompt agent: "Review implementation-plan.md and incorporate
   all FEEDBACK comments, then proceed with updated approach"
4. Agent adjusts plan and continues execution
```

**Strategy 2: Feedback Queue File**:
```markdown
# .feedback-queue.md

## Pending Feedback for Agent

### Frontend Development
- [ ] **Priority: HIGH** - Switch from CSS to Tailwind
      File: src/components/Button.tsx
      Reason: Consistency with design system

- [ ] **Priority: MEDIUM** - Add loading states to all async operations
      Files: src/components/*.tsx
      Reason: Better UX

- [ ] **Priority: LOW** - Extract magic numbers to constants
      File: src/utils/calculations.ts
      Reason: Maintainability

### Backend Development
- [ ] **Priority: HIGH** - Implement rate limiting on all public endpoints
      Files: src/api/*.ts
      Reason: Security requirement

- [ ] **Priority: MEDIUM** - Add request validation middleware
      File: src/middleware/validate.ts
      Reason: Data integrity

## Completed Feedback
- [x] ~~Switch to PostgreSQL from SQLite~~ (Implemented 15:45)
- [x] ~~Add TypeScript strict mode~~ (Implemented 14:30)
```

**Agent Prompt**:
```
Before starting each task:
1. Check .feedback-queue.md for HIGH priority items
2. Incorporate feedback into your approach
3. Mark items as completed when done
4. Continue with regular work
```

### Implementation in Cursor

**Using Inline TODOs**:
```typescript
// src/components/PaymentForm.tsx

export function PaymentForm() {
  // TODO-FEEDBACK: Add Stripe Elements instead of custom inputs
  const [cardNumber, setCardNumber] = useState('')

  // TODO-FEEDBACK: Implement client-side validation before API call
  const handleSubmit = async () => {
    // TODO-FEEDBACK: Add loading state and disable button
    await processPayment()
  }

  // FEEDBACK-APPROVED: Good error handling here
  try {
    // ...
  } catch (error) {
    // TODO-FEEDBACK: Use toast notifications instead of alerts
    alert('Payment failed')
  }
}
```

**Search & Apply Pattern**:
```bash
# Find all feedback items
grep -r "TODO-FEEDBACK" src/

# Agent prompt
"Search codebase for 'TODO-FEEDBACK' comments.
For each one, implement the suggested change and
replace the comment with 'FEEDBACK-IMPLEMENTED: [description]'"
```

### Implementation in Custom Systems

**Feedback Injection Middleware**:
```python
from typing import List, Dict, Callable
import json
from pathlib import Path

class FeedbackManager:
    def __init__(self, feedback_file: str = ".feedback/queue.json"):
        self.feedback_file = Path(feedback_file)
        self.feedback_file.parent.mkdir(exist_ok=True)

    def add_feedback(self,
                    agent_id: str,
                    task_id: str,
                    feedback: str,
                    priority: str = "MEDIUM"):
        """Add feedback without stopping agent execution"""
        queue = self._load_queue()

        queue.setdefault(agent_id, []).append({
            "task_id": task_id,
            "feedback": feedback,
            "priority": priority,
            "timestamp": datetime.now().isoformat(),
            "status": "pending"
        })

        self._save_queue(queue)

    def get_feedback(self, agent_id: str, task_id: str = None) -> List[Dict]:
        """Agent retrieves feedback at checkpoint"""
        queue = self._load_queue()
        agent_feedback = queue.get(agent_id, [])

        if task_id:
            agent_feedback = [f for f in agent_feedback if f["task_id"] == task_id]

        # Sort by priority
        priority_order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
        return sorted(agent_feedback,
                     key=lambda x: priority_order[x["priority"]])

    def mark_completed(self, agent_id: str, task_id: str):
        """Mark feedback as incorporated"""
        queue = self._load_queue()
        for feedback in queue.get(agent_id, []):
            if feedback["task_id"] == task_id:
                feedback["status"] = "completed"
                feedback["completed_at"] = datetime.now().isoformat()
        self._save_queue(queue)

    def _load_queue(self) -> Dict:
        if self.feedback_file.exists():
            return json.loads(self.feedback_file.read_text())
        return {}

    def _save_queue(self, queue: Dict):
        self.feedback_file.write_text(json.dumps(queue, indent=2))


# Agent execution with feedback checkpoints
class FeedbackAwareAgent:
    def __init__(self, agent_id: str, llm: Any):
        self.agent_id = agent_id
        self.llm = llm
        self.feedback_manager = FeedbackManager()

    async def execute_task(self, task_id: str, task_description: str):
        """Execute task with feedback checkpoints"""

        # Checkpoint 1: Check for feedback before starting
        feedback = self.feedback_manager.get_feedback(self.agent_id, task_id)
        if feedback:
            task_description = self._incorporate_feedback(task_description, feedback)

        # Execute task with checkpoints
        result = await self._execute_with_checkpoints(task_id, task_description)

        return result

    async def _execute_with_checkpoints(self, task_id: str, description: str):
        """Execute task with periodic feedback checks"""
        steps = self._plan_steps(description)
        results = []

        for i, step in enumerate(steps):
            # Execute step
            step_result = await self._execute_step(step)
            results.append(step_result)

            # Checkpoint: Check for new feedback every 3 steps
            if (i + 1) % 3 == 0:
                new_feedback = self.feedback_manager.get_feedback(
                    self.agent_id, task_id
                )
                if new_feedback:
                    # Adjust remaining steps based on feedback
                    steps = self._adjust_plan(steps[i+1:], new_feedback)

        return results

    def _incorporate_feedback(self, task: str, feedback: List[Dict]) -> str:
        """Modify task based on feedback"""
        feedback_text = "\n".join([
            f"- [{f['priority']}] {f['feedback']}"
            for f in feedback if f['status'] == 'pending'
        ])

        return f"{task}\n\nIncorporate this feedback:\n{feedback_text}"


# Usage example
async def main():
    agent = FeedbackAwareAgent("frontend_dev", llm)
    feedback_mgr = FeedbackManager()

    # Start task
    task = agent.execute_task(
        "task_001",
        "Build user authentication UI"
    )

    # While agent is running, add feedback asynchronously
    await asyncio.sleep(2)  # Simulate some time passing
    feedback_mgr.add_feedback(
        "frontend_dev",
        "task_001",
        "Use Tailwind instead of custom CSS",
        priority="HIGH"
    )

    # Agent will pick up feedback at next checkpoint
    result = await task
```

### Real-Time Feedback with Websockets

```python
# For truly asynchronous feedback during execution
from fastapi import FastAPI, WebSocket
from fastapi.websockets import WebSocketDisconnect

app = FastAPI()

class FeedbackBroadcaster:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}

    async def connect(self, agent_id: str, websocket: WebSocket):
        await websocket.accept()
        self.active_connections[agent_id] = websocket

    async def disconnect(self, agent_id: str):
        self.active_connections.pop(agent_id, None)

    async def send_feedback(self, agent_id: str, feedback: Dict):
        if agent_id in self.active_connections:
            ws = self.active_connections[agent_id]
            await ws.send_json(feedback)

broadcaster = FeedbackBroadcaster()

@app.websocket("/ws/agent/{agent_id}")
async def agent_websocket(websocket: WebSocket, agent_id: str):
    await broadcaster.connect(agent_id, websocket)
    try:
        while True:
            # Agent pings to check for feedback
            data = await websocket.receive_json()
            if data["type"] == "checkpoint":
                # Could send accumulated feedback here
                pass
    except WebSocketDisconnect:
        await broadcaster.disconnect(agent_id)

@app.post("/feedback/{agent_id}")
async def submit_feedback(agent_id: str, feedback: Dict):
    """Human submits feedback while agent is running"""
    await broadcaster.send_feedback(agent_id, feedback)
    return {"status": "sent"}
```

---

## 3. Artifact System Implementation

### The Principle
Create structured "proof of work" documents that enable systematic review at multiple stages of development.

### Implementation Across All Tools

**Artifact Type 1: Task List Artifact**:
```markdown
# .artifacts/task-{task-id}.md

## Task: Implement User Authentication
**Agent**: backend_dev
**Status**: In Progress
**Created**: 2025-12-04 14:00:00
**Last Updated**: 2025-12-04 15:30:00

### Subtasks
- [x] Research authentication approaches
  - Completion: 2025-12-04 14:15:00
  - Notes: JWT chosen over sessions for scalability

- [x] Design database schema
  - Completion: 2025-12-04 14:45:00
  - Output: migrations/001_create_users.sql
  - <!-- FEEDBACK: Add email verification table -->

- [ ] Implement authentication endpoints
  - Status: In Progress (60%)
  - Current: Working on password hashing
  - <!-- FEEDBACK: Use bcrypt with cost factor 12 -->

- [ ] Add middleware for route protection
  - Status: Not Started
  - Blocked By: Authentication endpoints

- [ ] Write tests
  - Status: Not Started
  - Blocked By: Implementation completion

### Dependencies
- Requires: Database setup (COMPLETED)
- Required By: User profile features (WAITING)

### Artifacts Generated
- migrations/001_create_users.sql
- src/auth/jwt.ts
- src/auth/password.ts (IN PROGRESS)
```

**Agent Prompt Template**:
```
For each major task:

1. Create artifact file: .artifacts/task-{id}.md
2. Include:
   - Task description
   - Subtask checklist with status
   - Dependencies
   - Generated files
   - Completion timestamps
3. Update artifact after each subtask
4. Pause after completing artifact for human review
5. Check artifact for <!-- FEEDBACK --> comments before proceeding
```

**Artifact Type 2: Implementation Plan Artifact**:
```markdown
# .artifacts/plan-{feature-name}.md

## Feature: Payment Processing Integration
**Planned**: 2025-12-04
**Status**: Under Review
**Estimated Complexity**: High

### Objective
Integrate Stripe payment processing for subscription management.

### Design Principles
1. Security first - PCI compliance required
2. Error handling for all failure modes
3. Idempotent operations
4. Comprehensive logging
<!-- FEEDBACK: Add retry logic with exponential backoff -->

### Architecture Decisions

#### Decision 1: Payment Provider
**Chosen**: Stripe
**Alternatives Considered**: PayPal, Square
**Rationale**: Best API, strong TypeScript support, lower fees
**Trade-offs**: Vendor lock-in, learning curve
<!-- FEEDBACK: APPROVED -->

#### Decision 2: Webhook Handling
**Chosen**: Queue-based processing
**Alternatives Considered**: Synchronous processing
**Rationale**: Better reliability, can handle spikes
**Trade-offs**: Added complexity, eventual consistency
<!-- FEEDBACK: Consider using BullMQ instead of custom queue -->

### Technical Approach

#### Files to Create
- `src/payments/stripe-client.ts` - Stripe SDK wrapper
- `src/payments/webhooks.ts` - Webhook handlers
- `src/payments/types.ts` - TypeScript types
<!-- FEEDBACK: Add src/payments/retry-logic.ts -->

#### Files to Modify
- `src/api/routes.ts` - Add payment routes
  - GET /payments/setup - Initialize payment
  - POST /payments/confirm - Confirm payment
  - POST /webhooks/stripe - Handle webhooks
  <!-- FEEDBACK: Add GET /payments/history endpoint -->

- `src/database/schema.ts` - Add payment tables
  - payments table
  - payment_methods table
  - subscriptions table
  <!-- FEEDBACK: Missing: invoices table -->

#### Files to Delete
- `src/legacy/payment-stub.ts` - Old placeholder
<!-- FEEDBACK: APPROVED -->

### Implementation Phases

#### Phase 1: Setup (Est. 2 hours)
1. Install Stripe SDK
2. Configure environment variables
3. Set up webhook endpoints
4. Create database migrations
<!-- FEEDBACK: Add: Set up Stripe test mode account -->

#### Phase 2: Core Logic (Est. 4 hours)
1. Implement payment creation
2. Handle payment confirmation
3. Process webhooks
4. Update database records
<!-- FEEDBACK: Break webhook processing into smaller steps -->

#### Phase 3: Error Handling (Est. 2 hours)
1. Add try-catch blocks
2. Implement retry logic
3. Set up error notifications
4. Add fallback mechanisms
<!-- FEEDBACK: APPROVED - thorough approach -->

#### Phase 4: Testing (Est. 3 hours)
1. Unit tests for each function
2. Integration tests with Stripe test mode
3. Webhook simulation tests
4. Load testing
<!-- FEEDBACK: Add: Security penetration testing -->

### Security Considerations
- Never log full credit card numbers
- Use Stripe's client-side tokenization
- Validate webhook signatures
- Implement rate limiting
<!-- FEEDBACK: Add: Set up fraud detection rules in Stripe -->

### Monitoring & Observability
- Log all payment attempts
- Track success/failure rates
- Monitor webhook processing time
- Alert on failed webhooks
<!-- FEEDBACK: Add Sentry integration for error tracking -->

### Rollback Plan
If issues arise:
1. Disable new payment processing
2. Let existing webhooks complete
3. Revert code changes
4. Notify affected users
<!-- FEEDBACK: APPROVED -->

---

## Review Checklist
- [ ] Architecture decisions reviewed
- [ ] Security considerations addressed
- [ ] All feedback incorporated
- [ ] Estimated timeline reasonable
- [ ] Testing strategy comprehensive

**Reviewed By**: _______________
**Date**: _______________
**Status**: ⏸️ AWAITING APPROVAL
```

**Artifact Type 3: Walkthrough Artifact**:
```markdown
# .artifacts/walkthrough-{task-id}.md

## Walkthrough: Payment Processing Implementation
**Completed**: 2025-12-04 18:30:00
**Duration**: 5.5 hours
**Status**: ✅ Completed

### Summary of Changes
Implemented Stripe payment processing with webhook handling,
database persistence, and comprehensive error handling.

### Files Created (8 files)

#### src/payments/stripe-client.ts (120 lines)
**Purpose**: Stripe SDK wrapper and configuration
**Key Functions**:
- `createPaymentIntent(amount, currency)` - Initialize payment
- `confirmPayment(paymentIntentId)` - Confirm payment
- `cancelPayment(paymentIntentId)` - Cancel payment

**Notable Implementation Details**:
- Uses singleton pattern for client instance
- Implements automatic retry with exponential backoff
- Comprehensive error handling and type safety

<!-- FEEDBACK: Consider adding payment method caching -->

#### src/payments/webhooks.ts (200 lines)
**Purpose**: Stripe webhook event handling
**Key Functions**:
- `handlePaymentSucceeded(event)` - Process successful payments
- `handlePaymentFailed(event)` - Handle failures
- `handleRefundProcessed(event)` - Process refunds
- `verifyWebhookSignature(payload, signature)` - Security

**Security Features**:
- Signature verification for all webhooks
- Idempotency key checking
- Request validation

<!-- FEEDBACK: Good security! Consider adding event replay protection -->

[... additional files ...]

### Files Modified (5 files)

#### src/api/routes.ts
**Changes**:
```diff
+ import { paymentRoutes } from './payments/routes'
+
+ app.use('/api/payments', paymentRoutes)
+ app.post('/webhooks/stripe', handleStripeWebhook)
```
**Impact**: Added 3 new endpoints
<!-- FEEDBACK: APPROVED -->

#### src/database/schema.ts
**Changes**: Added 4 new tables
- payments (stores payment records)
- payment_methods (stores customer payment methods)
- subscriptions (manages recurring payments)
- invoices (tracks billing history) <!-- FEEDBACK: Great - this was my suggestion -->

### Database Migrations

#### Migration: 001_add_payment_tables.sql
**Status**: ✅ Applied
**Tables Created**: 4
**Indexes Created**: 7
**Foreign Keys**: 5

**Schema Highlights**:
```sql
CREATE TABLE payments (
  id UUID PRIMARY KEY,
  user_id UUID REFERENCES users(id),
  stripe_payment_intent_id VARCHAR(255) UNIQUE,
  amount INTEGER NOT NULL,
  currency VARCHAR(3) NOT NULL,
  status VARCHAR(50) NOT NULL,
  created_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW()
);
```
<!-- FEEDBACK: Add index on (user_id, created_at) for user payment history -->

### Tests Added

#### Unit Tests (45 tests, 100% coverage)
- ✅ stripe-client.test.ts (15 tests)
- ✅ webhooks.test.ts (12 tests)
- ✅ payment-routes.test.ts (10 tests)
- ✅ validation.test.ts (8 tests)

#### Integration Tests (12 tests)
- ✅ end-to-end payment flow (5 tests)
- ✅ webhook processing (4 tests)
- ✅ error scenarios (3 tests)

<!-- FEEDBACK: Excellent test coverage! -->

### Configuration Changes

#### Environment Variables Added
```bash
STRIPE_SECRET_KEY=sk_test_...
STRIPE_WEBHOOK_SECRET=whsec_...
STRIPE_PUBLIC_KEY=pk_test_...
```

#### Package Dependencies Added
```json
{
  "stripe": "^14.10.0",
  "@types/stripe": "^8.0.417"
}
```

### API Documentation Updates

#### New Endpoints

**POST /api/payments/create-intent**
```typescript
Request: {
  amount: number,      // in cents
  currency: string,    // ISO currency code
  metadata?: object
}

Response: {
  clientSecret: string,
  paymentIntentId: string
}
```
<!-- FEEDBACK: Add rate limiting - 10 requests per minute per user -->

**POST /api/payments/confirm**
```typescript
Request: {
  paymentIntentId: string
}

Response: {
  status: 'succeeded' | 'failed',
  payment: Payment
}
```

[... additional endpoints ...]

### Performance Metrics

#### Endpoint Response Times (p95)
- POST /payments/create-intent: 120ms
- POST /payments/confirm: 250ms
- POST /webhooks/stripe: 180ms

<!-- FEEDBACK: Good performance. Monitor webhook time under load -->

#### Database Query Performance
- Payment lookup by ID: 5ms
- User payment history: 15ms
- Subscription status check: 8ms

### Security Audit Results

#### ✅ Passed Checks
- Webhook signature verification
- API key storage (environment variables)
- SQL injection prevention (parameterized queries)
- Rate limiting implemented
- HTTPS-only endpoints

#### ⚠️ Recommendations
- Add fraud detection rules in Stripe dashboard
- Implement stricter rate limiting for high-value payments
- Add additional monitoring for unusual patterns

<!-- FEEDBACK: Address the fraud detection rules before production -->

### Known Issues & Limitations

#### Minor Issues
1. Webhook retry logic could be more sophisticated
   - Current: 3 retries with exponential backoff
   - Suggested: Dead letter queue for failed webhooks
   <!-- FEEDBACK: Implement DLQ in next iteration -->

2. Payment history pagination could be optimized
   - Current: Works but could be faster for users with many payments
   - Suggested: Add database index
   <!-- FEEDBACK: I noted this above - please add index -->

#### Intentional Limitations
1. Only supports USD and EUR currently
   - Reason: MVP scope, can expand later
   - Effort to add: ~2 hours per currency
   <!-- FEEDBACK: APPROVED for MVP -->

2. Refunds require manual approval
   - Reason: Business requirement
   - Could automate in future
   <!-- FEEDBACK: APPROVED -->

### Deployment Checklist

#### Pre-Deployment
- [x] All tests passing
- [x] Code reviewed
- [x] Database migrations tested
- [x] Environment variables configured
- [ ] Stripe account verified <!-- FEEDBACK: Complete this before deploy -->
- [ ] Webhook endpoints registered in Stripe
- [ ] Rate limiting configured
- [ ] Monitoring dashboards set up

#### Post-Deployment Verification
- [ ] Test payment in production
- [ ] Verify webhook processing
- [ ] Check error logging
- [ ] Monitor performance metrics

### Rollback Procedure
If issues arise:
```bash
# 1. Disable payment routes
pm2 stop payment-service

# 2. Revert database migration
npm run migrate:down 001_add_payment_tables

# 3. Revert code
git revert <commit-hash>

# 4. Redeploy
git push && pm2 restart all
```

### Next Steps

#### Immediate (Before Production)
1. Add database index for payment history
2. Set up fraud detection rules
3. Complete Stripe account verification
4. Implement dead letter queue

#### Future Enhancements
1. Add support for additional currencies
2. Implement automatic refund processing
3. Build admin dashboard for payment management
4. Add analytics and reporting

---

## Self-Grading

### Implementation Quality: 8.5/10
**Strengths**:
- Comprehensive error handling
- Excellent test coverage
- Good security practices
- Well-documented code

**Areas for Improvement**:
- Could optimize database queries
- Webhook retry logic could be more robust
- Missing fraud detection rules

### Code Quality: 9/10
**Strengths**:
- TypeScript types throughout
- Consistent coding style
- Good separation of concerns

**Areas for Improvement**:
- Some functions could be broken down further
- Could use more descriptive variable names in places

### Documentation: 9/10
**Strengths**:
- Comprehensive inline comments
- API documentation complete
- Walkthrough detailed

### Overall: 8.5/10
<!-- FEEDBACK: Looks great! Address the pre-deployment items and we're good to go -->

---

**Reviewed By**: _______________
**Review Date**: _______________
**Approval Status**: ⏸️ APPROVED PENDING FIXES
```

### Automated Artifact Generation

**Claude Code / Cursor Implementation**:
```markdown
# .claude/commands/create-artifact.md

When completing any significant task:

1. Create artifact file in .artifacts/ directory
2. Use appropriate template based on task phase:
   - task-{id}.md for ongoing work
   - plan-{feature}.md before implementation
   - walkthrough-{id}.md after completion

3. Include all required sections
4. Mark file as ready for review with: <!-- STATUS: READY_FOR_REVIEW -->
5. Pause and notify human to review
6. After review, check for feedback comments
7. Update artifact with <!-- FEEDBACK-INCORPORATED --> markers

Example:
```

### Custom Framework Artifact System

```python
from dataclasses import dataclass
from typing import List, Dict, Optional
from datetime import datetime
from pathlib import Path
import json

@dataclass
class Artifact:
    artifact_id: str
    artifact_type: str  # 'task', 'plan', 'walkthrough'
    title: str
    status: str
    created_at: datetime
    updated_at: datetime
    content: Dict
    feedback: List[Dict] = None

    def __post_init__(self):
        if self.feedback is None:
            self.feedback = []

class ArtifactManager:
    def __init__(self, artifacts_dir: str = ".artifacts"):
        self.artifacts_dir = Path(artifacts_dir)
        self.artifacts_dir.mkdir(exist_ok=True)

    def create_task_artifact(self, task_id: str, title: str, subtasks: List[str]) -> Artifact:
        """Create task tracking artifact"""
        artifact = Artifact(
            artifact_id=task_id,
            artifact_type='task',
            title=title,
            status='in_progress',
            created_at=datetime.now(),
            updated_at=datetime.now(),
            content={
                'subtasks': [
                    {'description': st, 'status': 'pending', 'completed_at': None}
                    for st in subtasks
                ],
                'dependencies': [],
                'artifacts_generated': []
            }
        )
        self._save_artifact(artifact)
        return artifact

    def create_plan_artifact(self,
                            feature_name: str,
                            objective: str,
                            architecture_decisions: List[Dict],
                            implementation_phases: List[Dict]) -> Artifact:
        """Create implementation plan artifact"""
        artifact = Artifact(
            artifact_id=f"plan-{feature_name}",
            artifact_type='plan',
            title=f"Implementation Plan: {feature_name}",
            status='awaiting_review',
            created_at=datetime.now(),
            updated_at=datetime.now(),
            content={
                'objective': objective,
                'architecture_decisions': architecture_decisions,
                'files_to_create': [],
                'files_to_modify': [],
                'files_to_delete': [],
                'implementation_phases': implementation_phases,
                'security_considerations': [],
                'monitoring_plan': []
            }
        )
        self._save_artifact(artifact)
        return artifact

    def create_walkthrough_artifact(self,
                                   task_id: str,
                                   title: str,
                                   changes_summary: str,
                                   files_created: List[Dict],
                                   files_modified: List[Dict],
                                   tests_added: List[Dict]) -> Artifact:
        """Create completion walkthrough artifact"""
        artifact = Artifact(
            artifact_id=f"walkthrough-{task_id}",
            artifact_type='walkthrough',
            title=title,
            status='completed',
            created_at=datetime.now(),
            updated_at=datetime.now(),
            content={
                'summary': changes_summary,
                'files_created': files_created,
                'files_modified': files_modified,
                'files_deleted': [],
                'tests_added': tests_added,
                'performance_metrics': {},
                'security_audit': {},
                'known_issues': [],
                'deployment_checklist': [],
                'self_grading': {}
            }
        )
        self._save_artifact(artifact)
        return artifact

    def add_feedback(self, artifact_id: str, section: str, feedback: str, priority: str = "MEDIUM"):
        """Add feedback to artifact"""
        artifact = self.load_artifact(artifact_id)
        artifact.feedback.append({
            'section': section,
            'feedback': feedback,
            'priority': priority,
            'timestamp': datetime.now().isoformat(),
            'status': 'pending'
        })
        artifact.updated_at = datetime.now()
        self._save_artifact(artifact)

    def get_pending_feedback(self, artifact_id: str) -> List[Dict]:
        """Get all pending feedback for artifact"""
        artifact = self.load_artifact(artifact_id)
        return [f for f in artifact.feedback if f['status'] == 'pending']

    def mark_feedback_incorporated(self, artifact_id: str, feedback_index: int):
        """Mark feedback as incorporated"""
        artifact = self.load_artifact(artifact_id)
        artifact.feedback[feedback_index]['status'] = 'incorporated'
        artifact.feedback[feedback_index]['incorporated_at'] = datetime.now().isoformat()
        self._save_artifact(artifact)

    def update_status(self, artifact_id: str, new_status: str):
        """Update artifact status"""
        artifact = self.load_artifact(artifact_id)
        artifact.status = new_status
        artifact.updated_at = datetime.now()
        self._save_artifact(artifact)

    def load_artifact(self, artifact_id: str) -> Artifact:
        """Load artifact from disk"""
        file_path = self.artifacts_dir / f"{artifact_id}.json"
        if not file_path.exists():
            raise FileNotFoundError(f"Artifact {artifact_id} not found")

        data = json.loads(file_path.read_text())
        data['created_at'] = datetime.fromisoformat(data['created_at'])
        data['updated_at'] = datetime.fromisoformat(data['updated_at'])
        return Artifact(**data)

    def _save_artifact(self, artifact: Artifact):
        """Save artifact to disk"""
        file_path = self.artifacts_dir / f"{artifact.artifact_id}.json"
        data = {
            'artifact_id': artifact.artifact_id,
            'artifact_type': artifact.artifact_type,
            'title': artifact.title,
            'status': artifact.status,
            'created_at': artifact.created_at.isoformat(),
            'updated_at': artifact.updated_at.isoformat(),
            'content': artifact.content,
            'feedback': artifact.feedback
        }
        file_path.write_text(json.dumps(data, indent=2))

    def export_to_markdown(self, artifact_id: str) -> str:
        """Export artifact to markdown format"""
        artifact = self.load_artifact(artifact_id)

        if artifact.artifact_type == 'task':
            return self._export_task_markdown(artifact)
        elif artifact.artifact_type == 'plan':
            return self._export_plan_markdown(artifact)
        elif artifact.artifact_type == 'walkthrough':
            return self._export_walkthrough_markdown(artifact)

    def _export_task_markdown(self, artifact: Artifact) -> str:
        """Export task artifact to markdown"""
        md = f"# Task: {artifact.title}\n\n"
        md += f"**Status**: {artifact.status}\n"
        md += f"**Created**: {artifact.created_at}\n\n"
        md += "## Subtasks\n\n"

        for subtask in artifact.content['subtasks']:
            checkbox = '[x]' if subtask['status'] == 'completed' else '[ ]'
            md += f"- {checkbox} {subtask['description']}\n"
            if subtask['completed_at']:
                md += f"  - Completed: {subtask['completed_at']}\n"

        if artifact.feedback:
            md += "\n## Pending Feedback\n\n"
            for fb in artifact.feedback:
                if fb['status'] == 'pending':
                    md += f"- **[{fb['priority']}]** {fb['feedback']}\n"

        return md


# Usage example
async def agent_workflow_with_artifacts():
    artifact_mgr = ArtifactManager()

    # Phase 1: Create plan artifact
    plan = artifact_mgr.create_plan_artifact(
        feature_name="user-authentication",
        objective="Implement secure user authentication",
        architecture_decisions=[
            {
                'decision': 'Use JWT for auth',
                'rationale': 'Stateless, scalable',
                'trade_offs': 'Token management complexity'
            }
        ],
        implementation_phases=[
            {'phase': 'Setup', 'tasks': ['Install dependencies', 'Configure']},
            {'phase': 'Implementation', 'tasks': ['Build endpoints', 'Add middleware']},
        ]
    )

    # Human reviews and adds feedback
    artifact_mgr.add_feedback(
        plan.artifact_id,
        section='architecture_decisions',
        feedback='Add OAuth2 support',
        priority='HIGH'
    )

    # Agent checks for feedback before proceeding
    feedback = artifact_mgr.get_pending_feedback(plan.artifact_id)
    if feedback:
        print(f"Incorporating feedback: {feedback}")
        # Adjust implementation...
        artifact_mgr.mark_feedback_incorporated(plan.artifact_id, 0)

    # Update status
    artifact_mgr.update_status(plan.artifact_id, 'approved')

    # Phase 2: Create task artifact for execution
    task = artifact_mgr.create_task_artifact(
        task_id="task-001",
        title="Implement JWT Authentication",
        subtasks=[
            "Install JWT library",
            "Create token generation function",
            "Add middleware for verification",
            "Write tests"
        ]
    )

    # Execute and update task...

    # Phase 3: Create walkthrough artifact
    walkthrough = artifact_mgr.create_walkthrough_artifact(
        task_id="task-001",
        title="JWT Authentication Implementation",
        changes_summary="Added JWT-based authentication with middleware",
        files_created=[
            {'path': 'src/auth/jwt.ts', 'lines': 150, 'purpose': 'JWT utilities'}
        ],
        files_modified=[
            {'path': 'src/api/routes.ts', 'changes': 'Added auth middleware'}
        ],
        tests_added=[
            {'file': 'src/auth/jwt.test.ts', 'count': 15, 'coverage': '100%'}
        ]
    )

    # Export artifacts to markdown
    plan_md = artifact_mgr.export_to_markdown(plan.artifact_id)
    Path(f".artifacts/{plan.artifact_id}.md").write_text(plan_md)
```

---

## 4. Browser Automation & Self-Healing UI

### The Principle
Automatically test UI implementations, capture screenshots, and enable agents to self-grade and improve their work.

### Implementation with Playwright (Cross-Platform)

**Setup**:
```bash
npm install -D @playwright/test
npx playwright install
```

**Self-Healing UI Script**:
```typescript
// scripts/self-healing-ui.ts
import { chromium, Page } from 'playwright';
import Anthropic from '@anthropic-ai/sdk';
import * as fs from 'fs';
import * as path from 'path';

interface UIRequirement {
  requirement: string;
  priority: 'high' | 'medium' | 'low';
}

interface UIAuditResult {
  screenshot: string;
  pageName: string;
  score: number;
  issues: string[];
  recommendations: string[];
}

class SelfHealingUIAgent {
  private client: Anthropic;
  private browser: any;
  private page: Page;

  constructor(apiKey: string) {
    this.client = new Anthropic({ apiKey });
  }

  async initialize() {
    this.browser = await chromium.launch({ headless: false });
    this.page = await this.browser.newPage();
  }

  async auditUI(
    url: string,
    requirements: UIRequirement[],
    pages: string[]
  ): Promise<UIAuditResult[]> {
    const results: UIAuditResult[] = [];

    for (const pageName of pages) {
      // Navigate to page
      await this.page.goto(`${url}/${pageName}`);
      await this.page.waitForLoadState('networkidle');

      // Take screenshot
      const screenshotPath = path.join('.screenshots', `${pageName}.png`);
      await this.page.screenshot({
        path: screenshotPath,
        fullPage: true
      });

      // Read screenshot as base64
      const screenshotBase64 = fs.readFileSync(screenshotPath).toString('base64');

      // Send to Claude for analysis
      const audit = await this.analyzeUIWithClaude(
        screenshotBase64,
        pageName,
        requirements
      );

      results.push({
        screenshot: screenshotPath,
        pageName,
        ...audit
      });
    }

    return results;
  }

  async analyzeUIWithClaude(
    screenshotBase64: string,
    pageName: string,
    requirements: UIRequirement[]
  ): Promise<{ score: number; issues: string[]; recommendations: string[] }> {
    const requirementsText = requirements
      .map(r => `- [${r.priority.toUpperCase()}] ${r.requirement}`)
      .join('\n');

    const response = await this.client.messages.create({
      model: 'claude-sonnet-4-5-20250929',
      max_tokens: 2000,
      messages: [{
        role: 'user',
        content: [
          {
            type: 'image',
            source: {
              type: 'base64',
              media_type: 'image/png',
              data: screenshotBase64
            }
          },
          {
            type: 'text',
            text: `Analyze this UI (${pageName}) against these requirements:

${requirementsText}

Provide:
1. Overall score (1-10)
2. List of issues found
3. Specific recommendations for improvement

Format as JSON:
{
  "score": 8,
  "issues": ["List of issues"],
  "recommendations": ["List of recommendations"]
}`
          }
        ]
      }]
    });

    const textContent = response.content.find(block => block.type === 'text');
    if (!textContent || textContent.type !== 'text') {
      throw new Error('No text response from Claude');
    }

    // Extract JSON from response
    const jsonMatch = textContent.text.match(/\{[\s\S]*\}/);
    if (!jsonMatch) {
      throw new Error('Could not parse JSON from response');
    }

    return JSON.parse(jsonMatch[0]);
  }

  async generateImprovementPlan(results: UIAuditResult[]): Promise<string> {
    const lowScorePages = results.filter(r => r.score < 8);

    if (lowScorePages.length === 0) {
      return "All pages meet requirements! No improvements needed.";
    }

    let plan = "# UI Improvement Plan\n\n";

    for (const page of lowScorePages) {
      plan += `## ${page.pageName} (Score: ${page.score}/10)\n\n`;
      plan += `### Issues\n`;
      page.issues.forEach(issue => {
        plan += `- ${issue}\n`;
      });
      plan += `\n### Recommendations\n`;
      page.recommendations.forEach(rec => {
        plan += `- ${rec}\n`;
      });
      plan += '\n---\n\n';
    }

    return plan;
  }

  async cleanup() {
    await this.browser.close();
  }
}

// Usage
async function main() {
  const agent = new SelfHealingUIAgent(process.env.ANTHROPIC_API_KEY!);

  await agent.initialize();

  const requirements: UIRequirement[] = [
    { requirement: 'Uses consistent color scheme from design system', priority: 'high' },
    { requirement: 'Has proper spacing and white space', priority: 'high' },
    { requirement: 'Responsive on mobile devices', priority: 'high' },
    { requirement: 'Follows accessibility guidelines', priority: 'medium' },
    { requirement: 'Has smooth animations', priority: 'low' }
  ];

  const results = await agent.auditUI(
    'http://localhost:3000',
    requirements,
    ['/', '/dashboard', '/profile', '/settings']
  );

  // Generate improvement plan
  const plan = await agent.generateImprovementPlan(results);

  // Save plan to artifact
  fs.writeFileSync('.artifacts/ui-improvement-plan.md', plan);

  console.log('UI Audit Complete!');
  console.log(`Results saved to .screenshots/`);
  console.log(`Improvement plan: .artifacts/ui-improvement-plan.md`);

  await agent.cleanup();
}

main();
```

**Integration with Claude Code**:
```markdown
# .claude/commands/audit-ui.md

Run the self-healing UI audit:

1. Start the development server if not running
2. Run: `npm run audit-ui`
3. Review screenshots in .screenshots/
4. Review improvement plan in .artifacts/ui-improvement-plan.md
5. For any page scoring below 8:
   - Read the recommendations
   - Implement the suggested changes
   - Re-run audit to verify improvements
6. Repeat until all pages score 8 or above
```

**package.json script**:
```json
{
  "scripts": {
    "audit-ui": "tsx scripts/self-healing-ui.ts"
  }
}
```

### Simpler Screenshot-Based Review

**For tools without native browser automation**:

```typescript
// scripts/screenshot-review.ts
import { chromium } from 'playwright';
import * as fs from 'fs';

async function captureScreenshots(urls: string[]) {
  const browser = await chromium.launch();
  const page = await browser.newPage();

  for (const url of urls) {
    const pageName = url.replace('http://localhost:3000/', '') || 'home';
    await page.goto(url);
    await page.screenshot({
      path: `.screenshots/${pageName}.png`,
      fullPage: true
    });
    console.log(`Captured: ${pageName}`);
  }

  await browser.close();

  // Generate review template
  const template = `# UI Review

Please review these screenshots and provide feedback:

${urls.map(url => {
  const name = url.replace('http://localhost:3000/', '') || 'home';
  return `## ${name}
![${name}](.screenshots/${name}.png)

<!-- FEEDBACK: Add your feedback here -->
`;
}).join('\n')}
`;

  fs.writeFileSync('.artifacts/ui-review.md', template);
  console.log('\nReview template created: .artifacts/ui-review.md');
}

captureScreenshots([
  'http://localhost:3000/',
  'http://localhost:3000/dashboard',
  'http://localhost:3000/settings'
]);
```

**Agent Workflow**:
```
1. Agent completes UI implementation
2. Runs: npm run capture-screenshots
3. Pauses for human review
4. Human adds <!-- FEEDBACK: --> comments to ui-review.md
5. Agent reads feedback and makes adjustments
6. Process repeats until approved
```

---

## 5. Custom Workflows / Reusable Prompts

### Implementation in Claude Code

**Using Skills (.claude/skills/)**:
```markdown
# .claude/skills/debug-root-cause.md

# Root Cause Debugging Workflow

You will debug issues using a systematic four-phase approach.

## Phase 1: Investigation
1. Gather all symptoms and error messages
2. Identify patterns in failures
3. Collect relevant logs and stack traces
4. Document reproduction steps

Output: Create .debug/investigation.md with findings

## Phase 2: Root Cause Analysis
1. Trace error origins through codebase
2. Identify all contributing factors
3. Map dependencies that may be involved
4. Form hypothesis about root cause

Output: Add analysis section to .debug/investigation.md

## Phase 3: Solution Design
1. Propose fix for root cause (not symptoms)
2. Consider potential side effects
3. Plan implementation approach
4. Identify files that need changes

Output: Create .debug/solution-plan.md

## Phase 4: Implementation & Verification
1. Implement the fix
2. Write tests to prevent regression
3. Verify fix resolves original issue
4. Check for unintended consequences

Output: Create .debug/verification-report.md

After each phase, pause for human review before proceeding.
```

**Usage**:
```
/debug-root-cause The image upload feature is failing intermittently
```

### Implementation in Cursor

**Using .cursorrules**:
```
# .cursorrules

## Custom Workflows

### @debug-root-cause
When user types @debug-root-cause:
1. Create .debug/ directory if needed
2. Follow four-phase debugging process:
   - Investigation
   - Root cause analysis
   - Solution design
   - Implementation & verification
3. Create artifact for each phase
4. Pause between phases for human review

### @refactor-safe
When user types @refactor-safe:
1. Analyze code to be refactored
2. Create comprehensive test coverage first
3. Perform refactoring in small steps
4. Run tests after each step
5. Document all changes in .artifacts/refactor-walkthrough.md

### @feature-complete
When user types @feature-complete:
1. Create implementation plan artifact
2. Wait for approval
3. Implement feature with test-driven development
4. Create walkthrough artifact
5. Run self-audit (code quality, test coverage, documentation)
6. Generate deployment checklist
```

### Universal Implementation (Any Tool)

**Workflow Registry Pattern**:
```python
# workflows/registry.py
from typing import Dict, List, Callable
from dataclasses import dataclass

@dataclass
class WorkflowStep:
    description: str
    action: str
    pause_for_review: bool = False

@dataclass
class Workflow:
    name: str
    description: str
    steps: List[WorkflowStep]
    artifacts: List[str]

class WorkflowRegistry:
    def __init__(self):
        self.workflows: Dict[str, Workflow] = {}
        self._register_default_workflows()

    def register(self, workflow: Workflow):
        """Register a new workflow"""
        self.workflows[workflow.name] = workflow

    def get(self, name: str) -> Workflow:
        """Get workflow by name"""
        return self.workflows.get(name)

    def list_workflows(self) -> List[str]:
        """List all available workflows"""
        return list(self.workflows.keys())

    def _register_default_workflows(self):
        """Register built-in workflows"""

        # Debug Root Cause Workflow
        self.register(Workflow(
            name='debug-root-cause',
            description='Systematic root cause debugging',
            steps=[
                WorkflowStep(
                    description='Phase 1: Investigation',
                    action='gather_symptoms_and_errors',
                    pause_for_review=True
                ),
                WorkflowStep(
                    description='Phase 2: Root Cause Analysis',
                    action='analyze_root_cause',
                    pause_for_review=True
                ),
                WorkflowStep(
                    description='Phase 3: Solution Design',
                    action='design_solution',
                    pause_for_review=True
                ),
                WorkflowStep(
                    description='Phase 4: Implementation',
                    action='implement_and_verify',
                    pause_for_review=True
                )
            ],
            artifacts=[
                '.debug/investigation.md',
                '.debug/solution-plan.md',
                '.debug/verification-report.md'
            ]
        ))

        # Feature Implementation Workflow
        self.register(Workflow(
            name='feature-complete',
            description='Complete feature implementation with quality gates',
            steps=[
                WorkflowStep(
                    description='Create implementation plan',
                    action='create_implementation_plan',
                    pause_for_review=True
                ),
                WorkflowStep(
                    description='Implement with TDD',
                    action='implement_with_tests',
                    pause_for_review=False
                ),
                WorkflowStep(
                    description='Create walkthrough artifact',
                    action='create_walkthrough',
                    pause_for_review=True
                ),
                WorkflowStep(
                    description='Self-audit',
                    action='run_self_audit',
                    pause_for_review=True
                ),
                WorkflowStep(
                    description='Generate deployment checklist',
                    action='create_deployment_checklist',
                    pause_for_review=True
                )
            ],
            artifacts=[
                '.artifacts/plan-{feature}.md',
                '.artifacts/walkthrough-{feature}.md',
                '.artifacts/audit-{feature}.md',
                '.artifacts/deployment-{feature}.md'
            ]
        ))

        # Safe Refactoring Workflow
        self.register(Workflow(
            name='refactor-safe',
            description='Safe refactoring with comprehensive testing',
            steps=[
                WorkflowStep(
                    description='Analyze code to be refactored',
                    action='analyze_refactor_scope',
                    pause_for_review=True
                ),
                WorkflowStep(
                    description='Create comprehensive test coverage',
                    action='create_test_coverage',
                    pause_for_review=True
                ),
                WorkflowStep(
                    description='Refactor in small steps',
                    action='incremental_refactor',
                    pause_for_review=False
                ),
                WorkflowStep(
                    description='Verify no regressions',
                    action='verify_no_regressions',
                    pause_for_review=True
                )
            ],
            artifacts=[
                '.artifacts/refactor-plan.md',
                '.artifacts/refactor-walkthrough.md'
            ]
        ))

# Create global registry
workflow_registry = WorkflowRegistry()

# Usage in agent system
def execute_workflow(workflow_name: str, context: Dict):
    workflow = workflow_registry.get(workflow_name)

    if not workflow:
        raise ValueError(f"Unknown workflow: {workflow_name}")

    print(f"Executing workflow: {workflow.description}")

    for i, step in enumerate(workflow.steps):
        print(f"\nStep {i+1}: {step.description}")

        # Execute step action
        result = execute_action(step.action, context)

        # Pause for review if needed
        if step.pause_for_review:
            print("⏸️  Pausing for human review...")
            input("Press Enter to continue...")

    print(f"\n✅ Workflow complete!")
    print(f"Generated artifacts:")
    for artifact in workflow.artifacts:
        print(f"  - {artifact}")
```

**Prompt Template for Any Agent**:
```markdown
# System Prompt Addition

You have access to predefined workflows that encode best practices.
When a user invokes a workflow with `@workflow-name`, follow these rules:

1. Load the workflow definition
2. Execute each step in sequence
3. Create all required artifacts
4. Pause at checkpoints marked pause_for_review=True
5. Check for human feedback before proceeding
6. Generate all specified artifacts

Available workflows:
- @debug-root-cause: Systematic debugging process
- @feature-complete: Full feature implementation with quality gates
- @refactor-safe: Safe refactoring with testing
- @security-review: Comprehensive security audit
- @performance-optimize: Performance optimization workflow

Example:
User: "@debug-root-cause Image upload failing randomly"
Assistant: "Starting root cause debugging workflow...

Phase 1: Investigation
Creating .debug/investigation.md...
[gathers symptoms, logs, error messages]

Investigation complete. Please review .debug/investigation.md
Ready to proceed to Phase 2: Root Cause Analysis?"
```

### Workflow Configuration File

```yaml
# .ai-workflows.yaml

workflows:
  debug-root-cause:
    description: "Systematic root cause debugging"
    phases:
      - name: "Investigation"
        pause: true
        outputs:
          - ".debug/investigation.md"
        checklist:
          - "Gather all symptoms and error messages"
          - "Identify patterns in failures"
          - "Collect relevant logs"
          - "Document reproduction steps"

      - name: "Root Cause Analysis"
        pause: true
        outputs:
          - ".debug/analysis.md"
        checklist:
          - "Trace error origins"
          - "Identify contributing factors"
          - "Map dependencies"
          - "Form hypothesis"

      - name: "Solution Design"
        pause: true
        outputs:
          - ".debug/solution.md"
        checklist:
          - "Propose fix for root cause"
          - "Consider side effects"
          - "Plan implementation"

      - name: "Implementation"
        pause: true
        outputs:
          - ".debug/verification.md"
        checklist:
          - "Implement fix"
          - "Write regression tests"
          - "Verify resolution"

  feature-complete:
    description: "Complete feature implementation"
    phases:
      - name: "Planning"
        pause: true
        outputs:
          - ".artifacts/plan-{feature}.md"
        checklist:
          - "Define objectives"
          - "Identify architecture decisions"
          - "List files to create/modify"
          - "Plan testing strategy"

      - name: "Implementation"
        pause: false
        outputs:
          - "Source files"
          - "Test files"
        checklist:
          - "Implement with TDD"
          - "Follow coding standards"
          - "Add inline documentation"

      - name: "Review"
        pause: true
        outputs:
          - ".artifacts/walkthrough-{feature}.md"
        checklist:
          - "Document all changes"
          - "Run self-audit"
          - "Check test coverage"
          - "Verify security"

      - name: "Deployment Prep"
        pause: true
        outputs:
          - ".artifacts/deployment-{feature}.md"
        checklist:
          - "Create deployment checklist"
          - "Document rollback procedure"
          - "List monitoring requirements"
```

**Loader for any AI tool**:
```python
import yaml

def load_workflow_config(config_path: str = '.ai-workflows.yaml'):
    with open(config_path) as f:
        config = yaml.safe_load(f)
    return config

def format_workflow_prompt(workflow_name: str, **kwargs) -> str:
    config = load_workflow_config()
    workflow = config['workflows'][workflow_name]

    prompt = f"# Workflow: {workflow['description']}\n\n"

    for phase in workflow['phases']:
        prompt += f"## Phase: {phase['name']}\n"
        prompt += f"**Pause for review**: {phase['pause']}\n\n"
        prompt += "### Checklist:\n"
        for item in phase['checklist']:
            prompt += f"- [ ] {item}\n"
        prompt += "\n### Outputs:\n"
        for output in phase['outputs']:
            # Replace placeholders
            output_formatted = output.format(**kwargs)
            prompt += f"- {output_formatted}\n"
        prompt += "\n---\n\n"

    return prompt

# Usage
workflow_prompt = format_workflow_prompt('debug-root-cause')
# Send to Claude/GPT/etc as system prompt or user message
```

---

## 6. Review Policy / Human-in-the-Loop Checkpoints

### The Principle
Configure agent autonomy levels to ensure appropriate human oversight without sacrificing velocity.

### Implementation Strategy

**Three-Tier Approach**:
```
Tier 1: Always Review (Maximum Safety)
  Use for:
    - Production deployments
    - Database migrations
    - Security changes
    - Critical business logic
    - Large refactors

Tier 2: Conditional Review (Balanced)
  Use for:
    - New features
    - API changes
    - Performance optimizations
  Review triggers:
    - Before implementation (plan review)
    - After completion (walkthrough review)
    - When confidence < 80%

Tier 3: Minimal Review (Maximum Speed)
  Use for:
    - Documentation updates
    - Code formatting
    - Routine maintenance
    - Test writing
  Review triggers:
    - Only on errors
    - Final verification
```

### Implementation in Claude Code

**Using TodoWrite for Checkpoints**:
```markdown
# Agent instructions

Use the TodoWrite tool to create checkpoints. Mark as "pending"
and wait for human approval before proceeding.

Example:
1. Create implementation plan
2. Add todo: "Review implementation plan"
3. Pause
4. Wait for user to mark todo as complete or provide feedback
5. Proceed with implementation
```

**Explicit Checkpoint Pattern**:
```markdown
# Checkpoint System

After completing each major section:

1. Create checkpoint file: .checkpoints/checkpoint-{id}.md
2. Include:
   - What was completed
   - What's next
   - Any concerns or questions
   - Files modified
3. Add marker: <!-- CHECKPOINT: AWAITING_APPROVAL -->
4. STOP and wait for human response
5. Check for feedback before proceeding

Never proceed past a checkpoint without explicit approval.
```

### Implementation in Cursor

**Approval Comments Pattern**:
```typescript
// Implementation code here...

/*
 * CHECKPOINT: Database Migration
 *
 * I've created the migration file to add the 'subscriptions' table.
 * This will modify the production database schema.
 *
 * Files created:
 * - migrations/003_add_subscriptions.sql
 *
 * Please review the migration and reply with:
 * - APPROVED to proceed with implementation
 * - FEEDBACK: [your feedback] to request changes
 *
 * I will wait for your response before proceeding.
 */
```

### Implementation in Custom Frameworks

**Checkpoint Decorator Pattern**:
```python
from functools import wraps
from typing import Callable, Any
import json
from pathlib import Path

class CheckpointManager:
    def __init__(self, checkpoints_dir: str = ".checkpoints"):
        self.checkpoints_dir = Path(checkpoints_dir)
        self.checkpoints_dir.mkdir(exist_ok=True)
        self.approval_file = self.checkpoints_dir / "approvals.json"

    def create_checkpoint(self,
                         checkpoint_id: str,
                         description: str,
                         context: Dict,
                         approval_required: bool = True) -> bool:
        """Create checkpoint and wait for approval if required"""

        checkpoint = {
            'id': checkpoint_id,
            'description': description,
            'context': context,
            'created_at': datetime.now().isoformat(),
            'status': 'pending' if approval_required else 'approved'
        }

        # Save checkpoint
        checkpoint_file = self.checkpoints_dir / f"{checkpoint_id}.json"
        checkpoint_file.write_text(json.dumps(checkpoint, indent=2))

        if not approval_required:
            return True

        # Wait for approval
        print(f"\n⏸️  CHECKPOINT: {description}")
        print(f"Review: {checkpoint_file}")
        print("Waiting for approval...")

        # Check for existing approval
        approvals = self._load_approvals()
        if checkpoint_id in approvals:
            return approvals[checkpoint_id]['approved']

        # In production, this would check a file/database/API
        # For demo, we'll simulate
        return self._wait_for_approval(checkpoint_id)

    def approve_checkpoint(self, checkpoint_id: str, feedback: str = None):
        """Approve a checkpoint"""
        approvals = self._load_approvals()
        approvals[checkpoint_id] = {
            'approved': True,
            'feedback': feedback,
            'approved_at': datetime.now().isoformat()
        }
        self._save_approvals(approvals)

    def reject_checkpoint(self, checkpoint_id: str, feedback: str):
        """Reject a checkpoint with feedback"""
        approvals = self._load_approvals()
        approvals[checkpoint_id] = {
            'approved': False,
            'feedback': feedback,
            'rejected_at': datetime.now().isoformat()
        }
        self._save_approvals(approvals)

    def _load_approvals(self) -> Dict:
        if self.approval_file.exists():
            return json.loads(self.approval_file.read_text())
        return {}

    def _save_approvals(self, approvals: Dict):
        self.approval_file.write_text(json.dumps(approvals, indent=2))

    def _wait_for_approval(self, checkpoint_id: str, timeout: int = 300) -> bool:
        """Poll for approval (with timeout)"""
        import time
        start = time.time()

        while time.time() - start < timeout:
            approvals = self._load_approvals()
            if checkpoint_id in approvals:
                return approvals[checkpoint_id]['approved']
            time.sleep(2)

        raise TimeoutError(f"Checkpoint {checkpoint_id} approval timeout")


# Decorator for automatic checkpoints
def checkpoint(description: str,
               approval_required: bool = True,
               review_policy: str = 'balanced'):
    """
    Decorator to add checkpoint to function

    Args:
        description: Human-readable checkpoint description
        approval_required: Whether to wait for approval
        review_policy: 'strict', 'balanced', or 'minimal'
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def wrapper(*args, **kwargs) -> Any:
            checkpoint_mgr = CheckpointManager()
            checkpoint_id = f"checkpoint-{func.__name__}-{int(time.time())}"

            # Adjust approval requirement based on policy
            requires_approval = approval_required
            if review_policy == 'minimal':
                requires_approval = False
            elif review_policy == 'balanced':
                # Could add logic to determine if approval needed
                pass  # Use default

            # Create checkpoint
            context = {
                'function': func.__name__,
                'args': str(args),
                'kwargs': str(kwargs)
            }

            approved = checkpoint_mgr.create_checkpoint(
                checkpoint_id,
                description,
                context,
                requires_approval
            )

            if not approved:
                # Get feedback
                approvals = checkpoint_mgr._load_approvals()
                feedback = approvals[checkpoint_id].get('feedback', 'No feedback provided')
                raise ValueError(f"Checkpoint rejected: {feedback}")

            # Proceed with function execution
            result = await func(*args, **kwargs)

            return result

        return wrapper
    return decorator


# Usage example
class FeatureImplementationAgent:

    @checkpoint(
        description="Review implementation plan before coding",
        approval_required=True,
        review_policy='strict'
    )
    async def create_implementation_plan(self, feature_spec: str):
        """Create detailed implementation plan"""
        plan = {
            'objective': feature_spec,
            'files_to_create': ['src/feature.ts', 'tests/feature.test.ts'],
            'files_to_modify': ['src/index.ts'],
            'architecture_decisions': ['Use MVC pattern'],
        }

        # Save plan
        Path('.artifacts/plan.json').write_text(json.dumps(plan, indent=2))

        return plan

    @checkpoint(
        description="Review database migration before applying",
        approval_required=True,
        review_policy='strict'
    )
    async def apply_database_migration(self, migration_file: str):
        """Apply database migration"""
        # This is critical, so always require approval
        print(f"Applying migration: {migration_file}")
        # ... apply migration ...
        return {'status': 'applied'}

    @checkpoint(
        description="Verify implementation completeness",
        approval_required=True,
        review_policy='balanced'
    )
    async def complete_implementation(self, plan: Dict):
        """Implement the feature"""
        # ... implementation ...
        return {'status': 'complete'}

    @checkpoint(
        description="Format code for consistency",
        approval_required=False,
        review_policy='minimal'
    )
    async def format_code(self):
        """Format code - no approval needed"""
        # ... run formatter ...
        return {'status': 'formatted'}


# CLI for managing checkpoints
import argparse

def main():
    parser = argparse.ArgumentParser(description='Manage agent checkpoints')
    subparsers = parser.add_subparsers(dest='command')

    # List command
    subparsers.add_parser('list', help='List pending checkpoints')

    # Approve command
    approve_parser = subparsers.add_parser('approve', help='Approve checkpoint')
    approve_parser.add_argument('checkpoint_id')
    approve_parser.add_argument('--feedback', default=None)

    # Reject command
    reject_parser = subparsers.add_parser('reject', help='Reject checkpoint')
    reject_parser.add_argument('checkpoint_id')
    reject_parser.add_argument('feedback')

    args = parser.parse_args()
    checkpoint_mgr = CheckpointManager()

    if args.command == 'list':
        checkpoints_dir = Path('.checkpoints')
        for f in checkpoints_dir.glob('checkpoint-*.json'):
            checkpoint = json.loads(f.read_text())
            if checkpoint['status'] == 'pending':
                print(f"{checkpoint['id']}: {checkpoint['description']}")

    elif args.command == 'approve':
        checkpoint_mgr.approve_checkpoint(args.checkpoint_id, args.feedback)
        print(f"✅ Approved: {args.checkpoint_id}")

    elif args.command == 'reject':
        checkpoint_mgr.reject_checkpoint(args.checkpoint_id, args.feedback)
        print(f"❌ Rejected: {args.checkpoint_id}")

if __name__ == '__main__':
    main()
```

**Usage**:
```bash
# Agent creates checkpoints automatically
python agent.py

# In another terminal, manage checkpoints
python checkpoint_cli.py list
# Output: checkpoint-create_implementation_plan-1234: Review implementation plan before coding

python checkpoint_cli.py approve checkpoint-create_implementation_plan-1234 --feedback "Looks good"
# Agent automatically proceeds
```

### Risk-Based Review Policy

```python
from enum import Enum
from typing import List

class RiskLevel(Enum):
    CRITICAL = "critical"    # Always review
    HIGH = "high"           # Review in balanced mode
    MEDIUM = "medium"       # Review in strict mode only
    LOW = "low"            # Rarely review

class RiskAssessment:
    @staticmethod
    def assess_operation(operation_type: str, files: List[str]) -> RiskLevel:
        """Assess risk level of operation"""

        # Critical operations always high risk
        critical_operations = [
            'database_migration',
            'production_deployment',
            'security_update',
            'dependency_update'
        ]
        if operation_type in critical_operations:
            return RiskLevel.CRITICAL

        # Check file patterns
        high_risk_patterns = [
            'migrations/',
            '.env',
            'docker-compose',
            'terraform/',
            'auth/',
            'payment/'
        ]

        for file in files:
            if any(pattern in file for pattern in high_risk_patterns):
                return RiskLevel.HIGH

        # Medium risk for source code changes
        if any(f.endswith(('.ts', '.js', '.py')) for f in files):
            return RiskLevel.MEDIUM

        # Low risk for docs, tests, configs
        return RiskLevel.LOW

class AdaptiveCheckpointManager(CheckpointManager):
    def __init__(self, review_policy: str = 'balanced'):
        super().__init__()
        self.review_policy = review_policy

    def should_require_approval(self,
                                operation_type: str,
                                files: List[str]) -> bool:
        """Determine if approval required based on risk and policy"""

        risk = RiskAssessment.assess_operation(operation_type, files)

        if self.review_policy == 'strict':
            # Strict: Review everything except low risk
            return risk != RiskLevel.LOW

        elif self.review_policy == 'balanced':
            # Balanced: Review high and critical only
            return risk in [RiskLevel.CRITICAL, RiskLevel.HIGH]

        elif self.review_policy == 'minimal':
            # Minimal: Review critical only
            return risk == RiskLevel.CRITICAL

        return True  # Default to requiring approval

# Usage
mgr = AdaptiveCheckpointManager(review_policy='balanced')

# Documentation update - low risk
if mgr.should_require_approval('update_docs', ['README.md']):
    # Won't require approval in balanced mode
    pass

# Database migration - critical risk
if mgr.should_require_approval('database_migration', ['migrations/001.sql']):
    # Will always require approval
    mgr.create_checkpoint(...)
```

---

## 7. Strategic Model Selection

### The Principle
Use different AI models based on task complexity, tool integration, and cost optimization.

### Decision Framework

```python
from enum import Enum
from dataclasses import dataclass
from typing import Optional

class ModelTier(Enum):
    PREMIUM = "premium"      # Opus, GPT-4, Gemini 3.0 Pro
    STANDARD = "standard"    # Sonnet, GPT-4 Turbo
    EFFICIENT = "efficient"  # Haiku, GPT-3.5

class TaskComplexity(Enum):
    SIMPLE = "simple"
    MODERATE = "moderate"
    COMPLEX = "complex"
    VERY_COMPLEX = "very_complex"

@dataclass
class ModelRecommendation:
    model: str
    rationale: str
    estimated_cost: str
    alternatives: List[str]

class ModelSelector:

    # Model definitions
    MODELS = {
        'claude-opus-4': {
            'tier': ModelTier.PREMIUM,
            'strengths': ['complex_reasoning', 'long_context', 'multi_step'],
            'cost_per_1m_tokens': 15.00
        },
        'claude-sonnet-4-5': {
            'tier': ModelTier.STANDARD,
            'strengths': ['debugging', 'code_analysis', 'balanced_performance'],
            'cost_per_1m_tokens': 3.00
        },
        'claude-haiku': {
            'tier': ModelTier.EFFICIENT,
            'strengths': ['speed', 'simple_tasks', 'cost_effective'],
            'cost_per_1m_tokens': 0.25
        },
        'gemini-3-pro': {
            'tier': ModelTier.PREMIUM,
            'strengths': ['multimodal', 'native_tools', 'orchestration'],
            'cost_per_1m_tokens': 12.50
        },
        'gpt-4-turbo': {
            'tier': ModelTier.STANDARD,
            'strengths': ['general_purpose', 'balanced'],
            'cost_per_1m_tokens': 10.00
        },
        'gpt-3.5-turbo': {
            'tier': ModelTier.EFFICIENT,
            'strengths': ['speed', 'simple_tasks'],
            'cost_per_1m_tokens': 0.50
        }
    }

    @staticmethod
    def select_model(
        task_type: str,
        complexity: TaskComplexity,
        tool_context: Optional[str] = None,
        files_to_modify: int = 0
    ) -> ModelRecommendation:
        """Select optimal model for task"""

        # Rule 1: Tool-specific optimizations
        if tool_context == 'antigravity':
            if complexity in [TaskComplexity.COMPLEX, TaskComplexity.VERY_COMPLEX]:
                return ModelRecommendation(
                    model='gemini-3-pro',
                    rationale='Native Antigravity integration, complex task',
                    estimated_cost='high',
                    alternatives=['claude-opus-4']
                )

        # Rule 2: Debugging tasks favor Sonnet
        if task_type == 'debugging':
            return ModelRecommendation(
                model='claude-sonnet-4-5',
                rationale='Superior debugging capabilities',
                estimated_cost='medium',
                alternatives=['claude-opus-4']
            )

        # Rule 3: Multi-file operations
        if files_to_modify > 10:
            return ModelRecommendation(
                model='claude-opus-4',
                rationale='Large refactor requires strong context management',
                estimated_cost='high',
                alternatives=['gemini-3-pro']
            )

        # Rule 4: Simple administrative tasks
        if complexity == TaskComplexity.SIMPLE:
            return ModelRecommendation(
                model='gpt-3.5-turbo',
                rationale='Simple task, optimize for cost and speed',
                estimated_cost='low',
                alternatives=['claude-haiku']
            )

        # Rule 5: Complex orchestration
        if task_type == 'orchestration' and complexity == TaskComplexity.VERY_COMPLEX:
            return ModelRecommendation(
                model='gemini-3-pro',
                rationale='Excellent at multi-agent coordination',
                estimated_cost='high',
                alternatives=['claude-opus-4']
            )

        # Rule 6: Moderate complexity - Sonnet is sweet spot
        if complexity == TaskComplexity.MODERATE:
            return ModelRecommendation(
                model='claude-sonnet-4-5',
                rationale='Best balance of capability and cost',
                estimated_cost='medium',
                alternatives=['gpt-4-turbo']
            )

        # Default: Use standard tier
        return ModelRecommendation(
            model='claude-sonnet-4-5',
            rationale='General purpose default',
            estimated_cost='medium',
            alternatives=['gpt-4-turbo']
        )

    @staticmethod
    def suggest_escalation(current_model: str, failure_reason: str) -> str:
        """Suggest model escalation if current model fails"""

        escalation_paths = {
            'claude-haiku': 'claude-sonnet-4-5',
            'gpt-3.5-turbo': 'gpt-4-turbo',
            'claude-sonnet-4-5': 'claude-opus-4',
            'gpt-4-turbo': 'claude-opus-4',
            'gemini-3-pro': 'claude-opus-4'
        }

        if 'too complex' in failure_reason.lower():
            return escalation_paths.get(current_model, 'claude-opus-4')

        if 'debugging' in failure_reason.lower():
            return 'claude-sonnet-4-5'

        return escalation_paths.get(current_model, current_model)


# Usage example
selector = ModelSelector()

# Example 1: Simple documentation update
rec = selector.select_model(
    task_type='documentation',
    complexity=TaskComplexity.SIMPLE,
    files_to_modify=1
)
print(f"Use {rec.model}: {rec.rationale}")
# Output: Use gpt-3.5-turbo: Simple task, optimize for cost and speed

# Example 2: Complex debugging
rec = selector.select_model(
    task_type='debugging',
    complexity=TaskComplexity.COMPLEX,
    files_to_modify=5
)
print(f"Use {rec.model}: {rec.rationale}")
# Output: Use claude-sonnet-4-5: Superior debugging capabilities

# Example 3: Large refactor
rec = selector.select_model(
    task_type='refactor',
    complexity=TaskComplexity.VERY_COMPLEX,
    files_to_modify=25
)
print(f"Use {rec.model}: {rec.rationale}")
# Output: Use claude-opus-4: Large refactor requires strong context management

# Example 4: Model escalation
better_model = selector.suggest_escalation(
    'claude-sonnet-4-5',
    'Task too complex for current model'
)
print(f"Escalate to: {better_model}")
# Output: Escalate to: claude-opus-4
```

### Implementation in Claude Code

```markdown
# .claude/commands/select-model.md

Based on the task, I will select the optimal model:

**Decision Criteria:**

1. **Debugging** → Use my Sonnet mode (superior debugging)
2. **Simple admin** (docs, formatting) → Use Haiku mode (cost-effective)
3. **Complex multi-file** → Use Opus mode (best context handling)
4. **If I fail** → Escalate to Opus mode

Current task: {describe task}

Recommended model: {model and rationale}
```

### Automated Model Selection

```python
# For custom agent frameworks
class AdaptiveAgent:
    def __init__(self):
        self.model_selector = ModelSelector()
        self.current_model = 'claude-sonnet-4-5'
        self.attempt_count = 0

    async def execute_task(self, task: Dict):
        """Execute task with automatic model selection"""

        # Analyze task complexity
        complexity = self._analyze_complexity(task)

        # Select optimal model
        recommendation = self.model_selector.select_model(
            task_type=task['type'],
            complexity=complexity,
            files_to_modify=len(task.get('files', []))
        )

        self.current_model = recommendation.model
        print(f"Using {self.current_model}: {recommendation.rationale}")

        try:
            # Execute with selected model
            result = await self._execute_with_model(task, self.current_model)
            return result

        except Exception as e:
            # Escalate if failed
            if self.attempt_count < 2:
                self.attempt_count += 1
                better_model = self.model_selector.suggest_escalation(
                    self.current_model,
                    str(e)
                )
                print(f"Escalating to {better_model}")
                self.current_model = better_model
                return await self._execute_with_model(task, better_model)
            raise

    def _analyze_complexity(self, task: Dict) -> TaskComplexity:
        """Analyze task complexity"""
        files_count = len(task.get('files', []))

        if files_count > 15:
            return TaskComplexity.VERY_COMPLEX
        elif files_count > 5:
            return TaskComplexity.COMPLEX
        elif files_count > 1:
            return TaskComplexity.MODERATE
        else:
            return TaskComplexity.SIMPLE
```

---

## Summary: Universal Orchestration-First Principles

### The Core Philosophy

Regardless of which tool you're using, these principles apply:

1. **Think Orchestration, Not Implementation**
   - Manage agents, don't write code
   - Focus on what, not how
   - Stay at the architecture level

2. **Plan → Review → Execute → Verify**
   - Always create plans first
   - Review before implementation
   - Verify after execution
   - Iterate based on feedback

3. **Artifacts Are Your Paper Trail**
   - Document everything
   - Create reviewable checkpoints
   - Enable informed decision-making
   - Facilitate knowledge transfer

4. **Human-in-the-Loop Is Non-Negotiable**
   - Frequent checkpoints
   - Risk-based review policies
   - Continuous feedback integration
   - Never fully autonomous for critical tasks

5. **Right Tool for Right Job**
   - Select models strategically
   - Escalate when needed
   - Optimize for cost and quality
   - Leverage native integrations

### Implementation Checklist

To apply Antigravity principles to any agentic workflow:

- [ ] Set up multi-agent coordination system
- [ ] Implement feedback queue mechanism
- [ ] Create artifact templates (task, plan, walkthrough)
- [ ] Add browser automation for UI testing
- [ ] Build workflow registry for common processes
- [ ] Define review policy and checkpoints
- [ ] Implement model selection strategy
- [ ] Create centralized dashboard/inbox
- [ ] Set up automated screenshot capture
- [ ] Document all workflows

### Quick Start for Different Tools

**Claude Code**:
1. Use multiple chat sessions for agents
2. Create `.artifacts/` directory structure
3. Add custom skills in `.claude/skills/`
4. Use TodoWrite for checkpoints
5. Add `<!-- FEEDBACK -->` comments

**Cursor**:
1. Use tab-based multi-agent pattern
2. Implement `.artifacts/` system
3. Create `.cursorrules` for workflows
4. Use `TODO-FEEDBACK` comments
5. Configure composer for coordination

**Custom Frameworks**:
1. Implement `AgentManager` class
2. Build `FeedbackManager` system
3. Create `ArtifactManager` class
4. Add `CheckpointManager` with decorators
5. Integrate `ModelSelector` logic

The key is adapting these patterns to your environment while maintaining the core orchestration-first philosophy.
