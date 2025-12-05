---
id: human_in_the_loop_guide
title: Human-in-the-Loop Guide for AI Agents
category: meta_analysis
portability: conditional
applicability:
  project_types:
  - agent
  - chatbot
  - automation
  - analysis
  tech_stack:
  - langgraph
  - pydantic
  - pydantic_ai
  - crewai
  - python
  maturity_level: intermediate
  use_cases:
  - '#12345")'
  - 'dict):'
  - research
  - '{app_id}",'
reusability:
  universal: false
  conditional:
  - depends on project type
  customization_points: []
implementation_complexity: medium
best_for:
- '#12345")'
- 'dict):'
- research
dependencies: []
related_patterns:
- routing
- human-in-the-loop
anti_patterns: []
tags:
- meta_analysis
- tools
- context
- workflow
- agent
- memory
last_updated: '2025-12-04T20:49:03.378798'
---

# Human-in-the-Loop Guide for AI Agents

Patterns, frameworks, and implementation strategies for incorporating human oversight into AI agent workflows.

---

## Overview

Human-in-the-Loop (HITL) refers to systems where AI agents can pause execution, request human input or approval, and resume based on human decisions. As AI agents gain precision, HITL shifts from routine oversight to strategic judgment calls.

**Key Use Cases:**
- High-stakes decisions (loan approvals, compliance reviews)
- Ambiguous situations requiring human judgment
- Actions with irreversible consequences
- Regulatory compliance checkpoints

---

## HITL Patterns

### 1. Approval Gates

Agent pauses before executing high-risk actions and waits for explicit approval.

```python
from langgraph.types import interrupt

def loan_decision_node(state):
    decision = analyze_loan_application(state["application"])

    if decision["risk_score"] > 0.7:
        # High risk - require human approval
        human_decision = interrupt({
            "type": "approval_required",
            "reason": "High risk score",
            "application": state["application"],
            "ai_recommendation": decision
        })

        if not human_decision["approved"]:
            return {"status": "rejected", "reason": human_decision["reason"]}

    return {"status": "approved", "decision": decision}
```

### 2. Parameter Modification

Human can modify agent's proposed parameters before execution.

```python
# Amazon Bedrock Return of Control (ROC) pattern
def transfer_funds(state):
    proposed_transfer = {
        "from_account": state["source"],
        "to_account": state["destination"],
        "amount": state["amount"]
    }

    # Human can modify amount, accounts, or reject
    modified = interrupt({
        "type": "parameter_review",
        "proposed": proposed_transfer,
        "allow_modification": True
    })

    return execute_transfer(modified)
```

### 3. Escalation Routing

Route to appropriate human based on decision type or expertise needed.

```python
def route_to_human(state):
    if state["issue_type"] == "compliance":
        return interrupt({
            "route_to": "compliance_officer",
            "channel": "email",
            "priority": "high"
        })
    elif state["amount"] > 50000:
        return interrupt({
            "route_to": "senior_underwriter",
            "channel": "slack",
            "priority": "medium"
        })
    else:
        return interrupt({
            "route_to": "loan_officer_queue",
            "channel": "dashboard",
            "priority": "normal"
        })
```

### 4. Feedback Collection

Gather human feedback for model improvement without blocking execution.

```python
def collect_feedback(state):
    result = execute_action(state)

    # Non-blocking feedback request
    request_feedback({
        "action": state["action"],
        "result": result,
        "feedback_type": "quality_rating"
    })

    return result
```

---

## Framework Implementations

### LangGraph

LangGraph's `interrupt()` function provides the most control over pause/resume workflows.

```python
from langgraph.graph import StateGraph
from langgraph.types import interrupt
from langgraph.checkpoint.memory import MemorySaver

def human_review_node(state):
    """Node that pauses for human review."""
    review_result = interrupt({
        "message": "Please review this loan application",
        "data": state["application"],
        "options": ["approve", "reject", "request_info"]
    })

    return {"human_decision": review_result}

# Build graph
graph = StateGraph(LoanState)
graph.add_node("analyze", analyze_application)
graph.add_node("human_review", human_review_node)
graph.add_node("process_decision", process_decision)

graph.add_edge("analyze", "human_review")
graph.add_edge("human_review", "process_decision")

# Compile with checkpointing for resume capability
app = graph.compile(checkpointer=MemorySaver())

# Execute until interrupt
config = {"configurable": {"thread_id": "loan-123"}}
result = app.invoke(initial_state, config)

# Later, resume with human input
app.invoke(
    {"human_decision": "approve"},
    config,
    interrupt_resume=True
)
```

### HumanLayer SDK

Provides decorators for seamless approval logic across communication channels.

```python
from humanlayer import HumanLayer, require_approval, human_as_tool

hl = HumanLayer(
    slack_channel="#loan-approvals",
    email_recipients=["underwriting@truecore.org"]
)

@require_approval(hl, "Approve loan booking?")
def book_loan(application_id: str, amount: float) -> str:
    """Book the loan in PowerOn."""
    return poweron_client.book_loan(application_id, amount)

@human_as_tool(hl)
def get_underwriter_guidance(question: str) -> str:
    """Ask underwriter for guidance on edge case."""
    pass  # HumanLayer handles the interaction

# Agent can call these functions naturally
agent.run("Process loan application #12345")
```

### CrewAI

Role-based teams with human input integration.

```python
from crewai import Agent, Task, Crew
from crewai.tools import HumanTool

human_tool = HumanTool()

underwriter_agent = Agent(
    role="Loan Underwriter",
    goal="Analyze loan applications for risk",
    tools=[human_tool],
    human_input=True  # Can request human input
)

review_task = Task(
    description="Review loan application {app_id}",
    agent=underwriter_agent,
    human_input=True  # Require human confirmation of output
)

crew = Crew(
    agents=[underwriter_agent],
    tasks=[review_task]
)
```

### Pydantic AI with Durable Execution

Type-safe HITL with persistence.

```python
from pydantic_ai import Agent
from pydantic import BaseModel

class ApprovalRequest(BaseModel):
    action: str
    context: dict
    risk_level: str

class ApprovalResponse(BaseModel):
    approved: bool
    comments: str | None
    modified_params: dict | None

async def request_human_approval(request: ApprovalRequest) -> ApprovalResponse:
    """Persist request and wait for human response."""
    # Save to database
    approval_id = await db.save_approval_request(request)

    # Notify human via preferred channel
    await notify_human(approval_id, request)

    # Wait for response (with timeout)
    response = await db.wait_for_approval(
        approval_id,
        timeout_hours=24
    )

    return response

agent = Agent(
    'llama-3.1-70b',
    tools=[request_human_approval]
)
```

---

## Asynchronous HITL

For non-blocking workflows where agents continue while waiting for human input.

### Pattern: Deferred Approval

```python
import asyncio
from typing import Optional

class AsyncApprovalManager:
    def __init__(self, db, notifier):
        self.db = db
        self.notifier = notifier

    async def request_approval(
        self,
        action: str,
        context: dict,
        timeout_hours: int = 24
    ) -> str:
        """Request approval without blocking."""
        approval_id = await self.db.create_approval_request({
            "action": action,
            "context": context,
            "status": "pending",
            "expires_at": datetime.now() + timedelta(hours=timeout_hours)
        })

        await self.notifier.send(
            channel="slack",
            message=f"Approval needed: {action}",
            approval_id=approval_id
        )

        return approval_id

    async def check_approval(self, approval_id: str) -> Optional[dict]:
        """Check if approval has been granted."""
        return await self.db.get_approval_status(approval_id)

    async def wait_for_approval(
        self,
        approval_id: str,
        poll_interval: int = 60
    ) -> dict:
        """Poll until approval is received or expired."""
        while True:
            status = await self.check_approval(approval_id)

            if status["status"] != "pending":
                return status

            if datetime.now() > status["expires_at"]:
                return {"status": "expired"}

            await asyncio.sleep(poll_interval)
```

### Pattern: Parallel Processing with Gates

```python
async def process_loan_batch(applications: list):
    """Process multiple applications with human gates."""

    # Phase 1: AI analysis (parallel)
    analysis_tasks = [
        analyze_application(app) for app in applications
    ]
    analyses = await asyncio.gather(*analysis_tasks)

    # Phase 2: Request approvals for high-risk (parallel, non-blocking)
    approval_requests = []
    for app, analysis in zip(applications, analyses):
        if analysis["risk_score"] > 0.7:
            approval_id = await approval_manager.request_approval(
                action="approve_high_risk_loan",
                context={"application": app, "analysis": analysis}
            )
            approval_requests.append((app["id"], approval_id))

    # Phase 3: Continue with auto-approved, wait for others
    results = []
    for app, analysis in zip(applications, analyses):
        if analysis["risk_score"] <= 0.7:
            # Auto-approve low risk
            result = await book_loan(app)
            results.append(result)

    # Phase 4: Process human-approved loans as approvals come in
    for app_id, approval_id in approval_requests:
        approval = await approval_manager.wait_for_approval(approval_id)
        if approval["status"] == "approved":
            result = await book_loan(app_id)
            results.append(result)

    return results
```

---

## Communication Channels

### Slack Integration

```python
from slack_sdk import WebClient
from slack_sdk.socket_mode import SocketModeClient

class SlackApprovalHandler:
    def __init__(self, bot_token: str, app_token: str):
        self.client = WebClient(token=bot_token)
        self.socket = SocketModeClient(app_token=app_token)

    def send_approval_request(self, channel: str, request: dict):
        """Send interactive approval message."""
        self.client.chat_postMessage(
            channel=channel,
            blocks=[
                {
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": f"*Approval Required*\n{request['description']}"
                    }
                },
                {
                    "type": "actions",
                    "elements": [
                        {
                            "type": "button",
                            "text": {"type": "plain_text", "text": "Approve"},
                            "style": "primary",
                            "action_id": f"approve_{request['id']}"
                        },
                        {
                            "type": "button",
                            "text": {"type": "plain_text", "text": "Reject"},
                            "style": "danger",
                            "action_id": f"reject_{request['id']}"
                        }
                    ]
                }
            ]
        )
```

### Email Integration

```python
from email.mime.text import MIMEText
import smtplib

class EmailApprovalHandler:
    def send_approval_request(self, to: str, request: dict):
        """Send email with approval links."""
        approve_url = f"{BASE_URL}/approve/{request['id']}?token={request['token']}"
        reject_url = f"{BASE_URL}/reject/{request['id']}?token={request['token']}"

        html = f"""
        <h2>Approval Required</h2>
        <p>{request['description']}</p>
        <p>
            <a href="{approve_url}" style="background: green; color: white; padding: 10px;">
                Approve
            </a>
            <a href="{reject_url}" style="background: red; color: white; padding: 10px;">
                Reject
            </a>
        </p>
        """

        msg = MIMEText(html, 'html')
        msg['Subject'] = f"Approval Required: {request['title']}"
        msg['To'] = to

        with smtplib.SMTP('smtp.server.com') as server:
            server.send_message(msg)
```

---

## Credit Union Use Cases

### Loan Approval Workflow

```python
class LoanApprovalWorkflow:
    """HITL workflow for loan approvals at TrueCore."""

    def __init__(self, poweron_client, approval_manager):
        self.poweron = poweron_client
        self.approvals = approval_manager

    async def process_application(self, application: dict):
        # Step 1: AI analysis
        analysis = await self.analyze_application(application)

        # Step 2: Determine approval path
        if analysis["auto_approve"]:
            return await self.book_loan(application, analysis)

        elif analysis["auto_decline"]:
            return await self.generate_adverse_action(application, analysis)

        else:
            # Step 3: Human review required
            approval = await self.approvals.request_approval(
                action="loan_approval",
                context={
                    "application": application,
                    "analysis": analysis,
                    "ai_recommendation": analysis["recommendation"],
                    "risk_factors": analysis["risk_factors"]
                },
                route_to=self.determine_reviewer(analysis),
                timeout_hours=48
            )

            if approval["status"] == "approved":
                # Human may have modified terms
                final_terms = approval.get("modified_terms", analysis["terms"])
                return await self.book_loan(application, final_terms)
            else:
                return await self.generate_adverse_action(
                    application,
                    analysis,
                    human_reasons=approval.get("reasons")
                )

    def determine_reviewer(self, analysis: dict) -> str:
        """Route to appropriate reviewer based on loan type and risk."""
        if analysis["loan_type"] == "mortgage":
            return "mortgage_underwriter"
        elif analysis["amount"] > 50000:
            return "senior_loan_officer"
        elif analysis["risk_score"] > 0.8:
            return "risk_committee"
        else:
            return "loan_officer_queue"
```

### BSA/AML Alert Review

```python
class BSAAlertWorkflow:
    """HITL for BSA/AML alert disposition."""

    async def process_alert(self, alert: dict):
        # AI triage
        triage = await self.ai_triage(alert)

        if triage["confidence"] > 0.95 and triage["recommendation"] == "clear":
            # High confidence false positive - auto-clear with audit
            return await self.auto_clear(alert, triage)

        # Route to BSA analyst
        disposition = await self.approvals.request_approval(
            action="bsa_alert_disposition",
            context={
                "alert": alert,
                "ai_analysis": triage,
                "member_history": await self.get_member_history(alert["member_id"]),
                "similar_alerts": await self.find_similar_alerts(alert)
            },
            route_to="bsa_analyst",
            require_documentation=True
        )

        if disposition["action"] == "sar":
            # Generate SAR with AI assistance
            sar_draft = await self.generate_sar_narrative(alert, disposition)

            # BSA Officer must approve SAR
            sar_approval = await self.approvals.request_approval(
                action="sar_filing_approval",
                context={"sar": sar_draft, "alert": alert},
                route_to="bsa_officer"
            )

            if sar_approval["approved"]:
                return await self.file_sar(sar_draft)

        return await self.close_alert(alert, disposition)
```

### Collections Strategy Approval

```python
class CollectionsWorkflow:
    """HITL for collections strategy decisions."""

    async def determine_strategy(self, account: dict):
        # AI recommends strategy
        recommendation = await self.ai_recommend_strategy(account)

        # Certain strategies require approval
        if recommendation["strategy"] in ["legal_action", "charge_off", "settlement"]:
            approval = await self.approvals.request_approval(
                action=f"collections_{recommendation['strategy']}",
                context={
                    "account": account,
                    "recommendation": recommendation,
                    "member_profile": await self.get_member_profile(account),
                    "contact_history": await self.get_contact_history(account)
                },
                route_to="collections_supervisor"
            )

            if not approval["approved"]:
                # Use fallback strategy
                recommendation = {"strategy": "standard_outreach"}

        return await self.execute_strategy(account, recommendation)
```

---

## Best Practices

### 1. Design for Async-First

Assume humans won't respond immediately. Design workflows that can wait hours or days.

```python
# Bad: Blocking wait
result = wait_for_human(timeout=300)  # 5 minute timeout

# Good: Async with persistence
approval_id = await request_approval(...)
# Workflow state saved, can resume anytime
```

### 2. Provide Rich Context

Give humans everything they need to make a decision without additional research.

```python
# Bad: Minimal context
interrupt({"message": "Approve loan?"})

# Good: Full context
interrupt({
    "message": "Approve high-risk loan",
    "application": full_application_data,
    "ai_analysis": {
        "risk_score": 0.78,
        "risk_factors": ["high_dti", "short_employment"],
        "recommendation": "approve_with_conditions"
    },
    "member_history": member_relationship_data,
    "similar_loans": comparable_loan_outcomes,
    "suggested_conditions": ["lower_amount", "higher_rate"]
})
```

### 3. Implement Timeouts and Escalation

Don't let requests sit indefinitely.

```python
async def request_with_escalation(request: dict):
    approval_id = await request_approval(request, timeout_hours=24)

    # Check at intervals
    for hours in [4, 8, 16, 24]:
        await asyncio.sleep(hours * 3600)
        status = await check_approval(approval_id)

        if status["status"] != "pending":
            return status

        # Escalate if not responded
        if hours == 8:
            await send_reminder(approval_id)
        elif hours == 16:
            await escalate_to_supervisor(approval_id)

    # Timeout - apply default action or escalate further
    return {"status": "timeout", "action": "escalate_to_manager"}
```

### 4. Maintain Audit Trails

Log all human decisions for compliance and model improvement.

```python
async def log_human_decision(
    approval_id: str,
    decision: dict,
    user_id: str
):
    await audit_log.insert({
        "timestamp": datetime.utcnow(),
        "approval_id": approval_id,
        "user_id": user_id,
        "decision": decision["action"],
        "reasoning": decision.get("reasoning"),
        "modifications": decision.get("modifications"),
        "time_to_decision": calculate_duration(approval_id)
    })
```

### 5. Enable Decision Delegation

Allow humans to delegate decisions back to AI with parameters.

```python
# Human can respond with delegation
{
    "action": "delegate",
    "conditions": {
        "max_amount": 25000,
        "require_conditions": ["proof_of_income"]
    }
}
```

---

## Metrics to Track

| Metric | Description | Target |
|--------|-------------|--------|
| Time to Decision | How long humans take to respond | <4 hours |
| Approval Rate | % of AI recommendations approved | Track trend |
| Override Rate | % where human overrides AI | <20% |
| Escalation Rate | % requiring escalation | <10% |
| Decision Quality | Outcomes of human decisions | Compare to AI |

---

## Sources

- [Permit.io HITL Guide](https://www.permit.io/blog/human-in-the-loop-for-ai-agents-best-practices-frameworks-use-cases-and-demo)
- [Microsoft Agent Framework HITL](https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/building-human-in-the-loop-ai-workflows-with-microsoft-agent-framework/4460342)
- [AWS Bedrock HITL](https://aws.amazon.com/blogs/machine-learning/implement-human-in-the-loop-confirmation-with-amazon-bedrock-agents/)
- [Auth0 Secure HITL](https://auth0.com/blog/secure-human-in-the-loop-interactions-for-ai-agents/)
- [Built In - HITL Evolution](https://builtin.com/articles/human-in-the-loop-evolution)
