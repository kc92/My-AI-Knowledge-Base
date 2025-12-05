---
id: production_operations_guide
title: Production Operations Guide (November 2025)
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
  - langchain
  - openai
  - anthropic
  - python
  - rag
  maturity_level: beginner
  use_cases:
  - '```bash'
  - '```python'
  - alert rules
reusability:
  universal: false
  conditional:
  - depends on project type
  customization_points:
  - '```python'
implementation_complexity: low
best_for:
- '```bash'
- '```python'
- alert rules
dependencies: []
related_patterns:
- Multi-Agent Orchestration Guide
- MCP Tool Integration Guide
- RAG Implementation Guide
- Consolidated AI Workflow Model
- routing
anti_patterns: []
code_template_id: production_operations_guide-template
tags:
- llm
- rag
- agentic_pattern
- tools
- context
- workflow
- agent
- embeddings
- prompt
last_updated: '2025-12-04T20:49:03.775766'
---

# Production Operations Guide (November 2025)

A comprehensive guide to observability, error handling, cost optimization, and operational best practices for production AI systems.

---

## Observability Platforms

### Platform Comparison

| Platform | Best For | License | Key Features |
|----------|----------|---------|--------------|
| **Langfuse** | Production monitoring | MIT (open-source) | Tracing, evaluations, metrics, self-hosted |
| **Arize Phoenix** | RAG apps | Open-source | OpenTelemetry-native, single Docker |
| **LangSmith** | LangChain users | Proprietary | Tight LangChain integration |
| **Helicone** | Cost tracking | Cloud | Simplest cost monitoring |
| **Weights & Biases** | ML experiments | Cloud | Experiment tracking |

### Recommendations

- **Open-source control:** Langfuse
- **RAG-heavy applications:** Arize Phoenix
- **LangChain ecosystem:** LangSmith
- **Quick cost visibility:** Helicone

---

## Tracing and Logging

### Three Pillars of LLM Observability

1. **Structured logs and tracing**
2. **Continuous evaluations**
3. **Regression tests in CI/CD**

### Trace Structure

```
Session (multi-turn) → Trace (end-to-end) → Span (logical unit) → Event (milestones)
```

**Best Practice:** Keep spans short and specific. Nest spans for:
- Tool calls
- Retrieval steps
- Generation phases

### What to Log

- Request/response with metadata (latency, tokens, cost)
- Prompt template versions
- Raw LLM response + parsed output
- Guardrail actions
- User feedback

### OpenTelemetry Integration

```python
# Using OpenLLMetry
from traceloop.sdk import Traceloop
Traceloop.init(app_name="my-agent")

# Key attributes
# gen_ai.system = "openai"
# gen_ai.request.model = "gpt-4"
# gen_ai.usage.input_tokens = 150
# gen_ai.usage.output_tokens = 50
```

---

## Error Handling Patterns

### 1. Retries with Exponential Backoff

```python
import asyncio
import random

async def retry_with_backoff(func, max_retries=3, base_delay=1.0):
    for attempt in range(max_retries):
        try:
            return await func()
        except (ConnectionError, TimeoutError) as e:
            if attempt == max_retries - 1:
                raise
            # Exponential backoff with jitter
            delay = base_delay * (2 ** attempt) + random.uniform(0, 0.1)
            await asyncio.sleep(delay)
```

**Rules:**
- Never retry non-idempotent operations
- Cap retries (typically 3-5 attempts)
- Parse Retry-After headers
- Use exponential backoff with jitter

### 2. Fallbacks

Fallback logic must be simpler than primary path:

```python
async def get_response(query: str) -> str:
    try:
        return await call_primary_model(query)
    except ModelUnavailableError:
        # Fall back to simpler model
        return await call_fallback_model(query)
    except Exception:
        # Static fallback
        return "I'm unable to process your request. Please try again."
```

**Fallback options:**
- Cached responses
- Simpler models (GPT-4 → GPT-3.5)
- Default responses
- Human escalation

### 3. Circuit Breakers

```python
import time

class CircuitBreaker:
    def __init__(self, failure_threshold=5, reset_timeout=60):
        self.failures = 0
        self.threshold = failure_threshold
        self.timeout = reset_timeout
        self.state = "closed"  # closed, open, half-open
        self.last_failure = None

    async def call(self, func, *args, **kwargs):
        if self.state == "open":
            if time.time() - self.last_failure > self.timeout:
                self.state = "half-open"
            else:
                raise CircuitOpenError("Service unavailable")

        try:
            result = await func(*args, **kwargs)
            if self.state == "half-open":
                self.state = "closed"
                self.failures = 0
            return result
        except Exception as e:
            self.failures += 1
            self.last_failure = time.time()
            if self.failures >= self.threshold:
                self.state = "open"
            raise
```

**Why critical for AI agents:**
- Each retry burns API quota/GPU cycles
- Multiple agents can hammer broken dependencies
- One failing tool stalls entire chains

---

## Graceful Degradation

1. **Model Cascading:** Route simple queries to cheaper/faster models
2. **Feature Degradation:** Disable non-essential features under load
3. **Cached Responses:** Serve cached results for common queries
4. **Simplified Outputs:** Return basic responses vs. rich formatting
5. **Queue Management:** Rate limit or queue requests during outages

---

## Cost Optimization

### Potential Savings

- **30-50% reduction** with prompt optimization and caching
- **Up to 98% reduction** with comprehensive strategies

### Key Techniques

#### 1. Prompt Optimization (20-40% savings)

```python
# Before: 500 tokens
prompt = f"""
You are a helpful assistant. Please analyze the following text
and provide a comprehensive summary including all key points,
main themes, and important details. The text is: {long_text}
"""

# After: 200 tokens
prompt = f"""
Summarize key points:
{long_text}
"""
```

#### 2. Caching (15-40% savings)

```python
from langchain.cache import RedisSemanticCache

# Semantic cache for similar queries
set_llm_cache(RedisSemanticCache(
    redis_url="redis://localhost:6379",
    embedding=embeddings,
    score_threshold=0.95
))
```

**Cache types:**
- Query-level cache (exact match)
- Semantic cache (similar queries)
- KV caching (model-level)
- Prompt prefix caching

#### 3. Model Routing

```python
def route_to_model(query: str) -> str:
    complexity = estimate_complexity(query)
    if complexity < 0.3:
        return "gpt-3.5-turbo"  # Simple queries
    elif complexity < 0.7:
        return "gpt-4o-mini"    # Medium
    else:
        return "gpt-4o"         # Complex
```

#### 4. Token Management

- Output tokens cost 3-5x more than input
- Specify output format to reduce verbosity
- Use structured outputs (JSON) for parsing

### Metrics to Track

- Tokens per request
- Cost per user/team/feature
- Cache hit ratio
- Model routing distribution
- Cost anomalies/spikes

---

## Latency Optimization

### Key Metrics

- **TTFT (Time to First Token):** Critical for streaming UX
- **Tokens per second:** Throughput measure
- **P50/P95/P99 latencies:** Distribution analysis

### Optimization Techniques

#### 1. Streaming

```python
async for chunk in client.chat.completions.create(
    model="gpt-4o",
    messages=messages,
    stream=True
):
    yield chunk.choices[0].delta.content
```

#### 2. Caching

- **KV Caching:** Reuse key-value pairs from previous tokens
- **Prompt Caching:** Reuse computations for identical prefixes (OpenAI/Anthropic)
- **PagedAttention:** Non-contiguous cache blocks (vLLM)

#### 3. Model Optimization

- Quantization (INT8, INT4)
- Pruning
- Distilled models
- Speculative decoding

#### 4. Hardware

- NVIDIA H100 GPUs
- Tensor parallelism for large models
- 2-10x speed improvements possible

---

## Prompt Caching

Prompt caching stores and reuses the model's internal state for repeated prompt prefixes, reducing latency by up to 80% and costs by 60-90%.

### How It Works

When an LLM processes a prompt, it computes internal representations (key-value pairs in attention layers). Prompt caching saves these computations for identical prompt prefixes, so subsequent requests with the same prefix skip reprocessing.

### Provider Implementations

| Provider | Cache Lifetime | Min Tokens | Cost Reduction | Latency Reduction |
|----------|----------------|------------|----------------|-------------------|
| **Anthropic** | 5 minutes | 1,024 | 90% (input) | 85% |
| **OpenAI** | ~1 hour | 1,024 | 50% (input) | 80% |
| **Google Gemini** | Variable | 32,768 | 75% | 70% |

### Implementation

```python
# Anthropic - Explicit cache control
from anthropic import Anthropic

client = Anthropic()

response = client.messages.create(
    model="claude-3-5-sonnet-20241022",
    max_tokens=1024,
    system=[
        {
            "type": "text",
            "text": "You are a credit union assistant...",  # Large system prompt
            "cache_control": {"type": "ephemeral"}  # Cache this block
        }
    ],
    messages=[
        {"role": "user", "content": user_query}  # Only this changes
    ]
)

# Check cache usage
print(f"Cache read tokens: {response.usage.cache_read_input_tokens}")
print(f"Cache creation tokens: {response.usage.cache_creation_input_tokens}")
```

```python
# OpenAI - Automatic caching
from openai import OpenAI

client = OpenAI()

# OpenAI automatically caches prompts > 1024 tokens
# Place static content at beginning, dynamic at end
response = client.chat.completions.create(
    model="gpt-4o",
    messages=[
        {
            "role": "system",
            "content": large_static_system_prompt  # Cached automatically
        },
        {
            "role": "user",
            "content": dynamic_user_query  # Not cached
        }
    ]
)

# Cached requests show in usage stats
print(f"Cached tokens: {response.usage.prompt_tokens_details.cached_tokens}")
```

### Best Practices

#### 1. Structure Prompts for Caching

```python
# Good: Static content first, dynamic last
prompt = f"""
{large_system_instructions}  # Cached
{knowledge_base_context}     # Cached
{few_shot_examples}          # Cached

User question: {user_query}  # Not cached
"""

# Bad: Dynamic content interspersed
prompt = f"""
User {user_name} asks:       # Breaks cache
{system_instructions}
Question: {user_query}
"""
```

#### 2. Cache Warming

```python
async def warm_cache(system_prompt: str):
    """Pre-warm cache before parallel requests."""
    await client.messages.create(
        model="claude-3-5-sonnet-20241022",
        max_tokens=1,  # Minimal response
        system=[{
            "type": "text",
            "text": system_prompt,
            "cache_control": {"type": "ephemeral"}
        }],
        messages=[{"role": "user", "content": "Initialize"}]
    )

# Warm cache, then run parallel requests
await warm_cache(large_system_prompt)
results = await asyncio.gather(*[
    process_query(query, large_system_prompt)
    for query in queries
])
```

#### 3. Monitor Cache Performance

```python
class CacheMetrics:
    def __init__(self):
        self.cache_hits = 0
        self.cache_misses = 0
        self.tokens_saved = 0

    def record(self, response):
        cached = response.usage.cache_read_input_tokens
        if cached > 0:
            self.cache_hits += 1
            self.tokens_saved += cached
        else:
            self.cache_misses += 1

    def hit_rate(self):
        total = self.cache_hits + self.cache_misses
        return self.cache_hits / total if total > 0 else 0
```

### Use Cases

- **RAG systems:** Cache document chunks that are frequently retrieved
- **Conversational agents:** Cache system prompts and member context
- **Batch processing:** Warm cache before processing document batches
- **Multi-turn conversations:** Cache conversation history prefix

### Cost Savings Example

```python
# Without caching: 100K queries/month
# - System prompt: 2,000 tokens
# - User query: 100 tokens average
# - Total input: 210M tokens/month
# - Cost at $3/1M tokens: $630/month

# With 90% cache hit rate:
# - First query: 2,100 tokens (full processing)
# - Subsequent: 100 tokens (only query) + 2,000 cached at 10%
# - Effective input: 10M regular + 200M cached
# - Cost: $30 + $60 = $90/month
# - Savings: 86%
```

---

## Durable Execution

Durable execution ensures AI agent workflows survive failures, restarts, and long-running operations by persisting state at each step.

### Why It Matters

- AI agents can run for hours or days
- Network failures, timeouts, and restarts are inevitable
- Without durability, failed workflows must restart from scratch
- Human-in-the-loop approvals can take 24+ hours

### Core Concepts

**Workflow:** A series of steps that must complete reliably
**Step:** An atomic unit of work with persisted result
**Checkpoint:** Saved state that enables resume after failure

### Implementation with Temporal

```python
from temporalio import workflow, activity
from temporalio.client import Client

@activity.defn
async def analyze_loan(application_id: str) -> dict:
    """Durable activity - retried on failure."""
    return await loan_analyzer.analyze(application_id)

@activity.defn
async def request_approval(application_id: str, analysis: dict) -> dict:
    """Wait for human approval - can take hours."""
    return await approval_service.request_and_wait(
        application_id,
        analysis,
        timeout_hours=48
    )

@activity.defn
async def book_loan(application_id: str, approval: dict) -> str:
    """Book in PowerOn - must not duplicate."""
    return await poweron_client.book_loan(application_id, approval)

@workflow.defn
class LoanProcessingWorkflow:
    @workflow.run
    async def run(self, application_id: str) -> str:
        # Step 1: Analyze (retried automatically on failure)
        analysis = await workflow.execute_activity(
            analyze_loan,
            application_id,
            start_to_close_timeout=timedelta(minutes=5),
            retry_policy=RetryPolicy(maximum_attempts=3)
        )

        # Step 2: Human approval (survives worker restarts)
        approval = await workflow.execute_activity(
            request_approval,
            application_id,
            analysis,
            start_to_close_timeout=timedelta(hours=48)
        )

        if not approval["approved"]:
            return "rejected"

        # Step 3: Book loan (exactly-once execution)
        loan_id = await workflow.execute_activity(
            book_loan,
            application_id,
            approval,
            start_to_close_timeout=timedelta(minutes=2)
        )

        return loan_id

# Start workflow
async def process_application(application_id: str):
    client = await Client.connect("localhost:7233")

    result = await client.execute_workflow(
        LoanProcessingWorkflow.run,
        application_id,
        id=f"loan-{application_id}",
        task_queue="loan-processing"
    )

    return result
```

### DBOS Approach

```python
from dbos import DBOS

@DBOS.step()
def analyze_application(app_id: str) -> dict:
    """Each step is automatically persisted."""
    return analyzer.analyze(app_id)

@DBOS.step()
def request_human_approval(app_id: str, analysis: dict) -> dict:
    """Workflow survives restarts while waiting."""
    return approval_service.wait_for_approval(app_id, analysis)

@DBOS.workflow()
def loan_workflow(app_id: str) -> str:
    analysis = analyze_application(app_id)
    approval = request_human_approval(app_id, analysis)

    if approval["approved"]:
        return book_loan(app_id, approval)
    return "rejected"
```

### Key Patterns

#### 1. Idempotent Activities

```python
@activity.defn
async def book_loan_idempotent(application_id: str, approval: dict) -> str:
    """Ensure exactly-once booking even with retries."""

    # Check if already booked
    existing = await db.loans.find_one({"application_id": application_id})
    if existing:
        return existing["loan_id"]

    # Book with idempotency key
    loan_id = await poweron_client.book_loan(
        application_id,
        approval,
        idempotency_key=f"book-{application_id}"
    )

    # Record completion
    await db.loans.insert_one({
        "application_id": application_id,
        "loan_id": loan_id
    })

    return loan_id
```

#### 2. Long-Running Timers

```python
@workflow.defn
class CollectionsWorkflow:
    @workflow.run
    async def run(self, account_id: str):
        for day in [1, 7, 14, 30]:
            # Wait survives worker restarts
            await workflow.sleep(timedelta(days=day))

            # Check if paid
            account = await workflow.execute_activity(
                check_account_status,
                account_id
            )

            if account["status"] == "current":
                return "resolved"

            # Send reminder
            await workflow.execute_activity(
                send_collection_message,
                account_id,
                day
            )

        return "escalate"
```

#### 3. Parallel Processing with Joins

```python
@workflow.defn
class BatchLoanWorkflow:
    @workflow.run
    async def run(self, application_ids: list) -> list:
        # Process in parallel, wait for all
        tasks = [
            workflow.execute_activity(
                process_single_loan,
                app_id,
                start_to_close_timeout=timedelta(hours=1)
            )
            for app_id in application_ids
        ]

        results = await asyncio.gather(*tasks)
        return results
```

### Monitoring Durable Workflows

```python
# Check workflow status
async def get_workflow_status(workflow_id: str) -> dict:
    client = await Client.connect("localhost:7233")
    handle = client.get_workflow_handle(workflow_id)

    desc = await handle.describe()

    return {
        "id": workflow_id,
        "status": desc.status.name,
        "start_time": desc.start_time,
        "execution_time": desc.execution_time,
        "task_queue": desc.task_queue
    }

# List pending approvals
async def get_pending_approvals() -> list:
    client = await Client.connect("localhost:7233")

    workflows = []
    async for wf in client.list_workflows(
        query="WorkflowType='LoanProcessingWorkflow' AND ExecutionStatus='Running'"
    ):
        workflows.append(wf)

    return workflows
```

### Best Practices

1. **Make activities idempotent** - They may be retried
2. **Use appropriate timeouts** - Balance between responsiveness and allowing completion
3. **Design for visibility** - Log workflow progress for debugging
4. **Handle signals for updates** - Allow external inputs to running workflows
5. **Test failure scenarios** - Simulate crashes during each step

---

## A/B Testing and Canary Deployments

### Canary Deployment Process

1. **Deploy** new version alongside stable (5-10% traffic)
2. **Monitor** metrics, logs, errors
3. **Compare** against baseline
4. **Rollout** gradually if successful OR **Rollback** if issues

### Implementation

```yaml
# Kubernetes with Istio
apiVersion: networking.istio.io/v1alpha3
kind: VirtualService
spec:
  http:
  - route:
    - destination:
        host: agent-service
        subset: stable
      weight: 90
    - destination:
        host: agent-service
        subset: canary
      weight: 10
```

### Best Practices

- Enable automatic rollback on error threshold
- Ensure sticky sessions (users hit same version)
- Track model-specific metrics (quality, hallucination rate)

---

## Rollback Procedures

### Strategy

1. Keep previous version deployable at all times
2. Reroute traffic back to old version on issues
3. Investigate and fix before re-deploying

### Automated Triggers

- Error rate exceeds threshold (e.g., >5%)
- Latency degradation (e.g., p95 > 2x baseline)
- Quality score drops (e.g., <0.7)
- Cost spike detected (e.g., >150% of budget)

### Kubernetes Example

```bash
# Rollback to previous version
kubectl rollout undo deployment/llm-agent

# Rollback to specific revision
kubectl rollout undo deployment/llm-agent --to-revision=2
```

---

## Prompt Versioning

### Why It Matters

LLMs are non-deterministic—track every variable:
- Prompt template
- Model settings
- Temperature
- System messages

### Best Practices

1. **Semantic Versioning** (X.Y.Z) for prompts
2. Store prompts in version control alongside code
3. Decouple prompt deploys from code releases
4. Enable rollback without redeployment

### Tools

- **PromptLayer:** Version, test, monitor prompts
- **Langfuse:** Open-source prompt management
- **Latitude:** "CMS for prompts" with versioning
- **Agenta:** Integrated engineering + evaluation

### Workflow

```
Edit prompt → Test with evaluations → Deploy to staging →
Monitor metrics by version → Promote to production →
Track performance → Rollback if needed
```

---

## Alert and Anomaly Detection

### What to Monitor

- Gradual hallucination rate increases
- Semantic drift in responses
- Retrieval quality degradation
- Cost spikes
- Token usage anomalies
- Error rate changes

### Alerting Configuration

```python
# Example alert rules
alerts = {
    "high_error_rate": {
        "condition": "error_rate > 0.05",
        "severity": "critical",
        "notify": ["pagerduty", "slack"]
    },
    "cost_spike": {
        "condition": "daily_cost > budget * 1.5",
        "severity": "warning",
        "notify": ["slack"]
    },
    "latency_degradation": {
        "condition": "p95_latency > baseline * 2",
        "severity": "warning",
        "notify": ["slack"]
    }
}
```

### Quality Metrics Pipeline

```
Live LLM requests → Log (prompts, responses, metadata) →
Evaluation service → Score/flag → Monitoring dashboard → Alerts
```

---

## Debugging AI Agents

### 10 Common Failure Modes

1. **Hallucinations** - Model generates false information
2. **Tool call failures** - Wrong parameters, missing tools
3. **Context overflow** - Exceeds token limits
4. **Retrieval misses** - RAG returns irrelevant content
5. **Output format errors** - Invalid JSON, wrong structure
6. **Infinite loops** - Agent stuck in reasoning cycle
7. **Cost runaway** - Excessive token usage
8. **Latency spikes** - Slow responses
9. **Model drift** - Quality degradation over time
10. **Security violations** - Prompt injection, data leaks

### Prevention Tactics

- Fact-checking unit tests
- Lower sampling temperature for consistency
- Retrieval quality filters
- Guardrail metrics in production
- Content drift detection

---

## Implementation Checklist

### Minimum Viable Observability
- [ ] Instrument with OpenTelemetry or platform SDK
- [ ] Log prompts, responses, tokens, latency
- [ ] Set up cost tracking
- [ ] Configure basic alerts (error rate, latency)
- [ ] Implement retry with backoff

### Production-Ready
- [ ] Circuit breakers on all external calls
- [ ] Fallback strategies defined
- [ ] Prompt versioning system
- [ ] Quality evaluation pipeline
- [ ] Anomaly detection enabled
- [ ] Runbook for common incidents
- [ ] Canary deployment pipeline
- [ ] Rollback procedures tested

### Enterprise Scale
- [ ] Multi-team cost attribution
- [ ] RBAC and audit trails
- [ ] Self-hosted/VPC deployment
- [ ] CI/CD with regression tests
- [ ] A/B testing infrastructure
- [ ] ML-based alerting

---

## Related Documents

- [Multi-Agent Orchestration Guide](Multi_Agent_Orchestration_Guide.md) - Agent patterns
- [MCP Tool Integration Guide](MCP_Tool_Integration_Guide.md) - Tool error handling
- [RAG Implementation Guide](RAG_Implementation_Guide.md) - RAG cost optimization
- [Consolidated AI Workflow Model](Consolidated_AI_Workflow_Model.md) - Phase 5: Monitor

---

## Sources

- [8 AI Observability Platforms Compared](https://softcery.com/lab/top-8-observability-platforms-for-ai-agents-in-2025)
- [LLM Observability Best Practices 2025](https://www.getmaxim.ai/articles/llm-observability-best-practices-for-2025/)
- [Retries, Fallbacks, Circuit Breakers - Portkey](https://portkey.ai/blog/retries-fallbacks-and-circuit-breakers-in-llm-apps/)
- [Monitor and Optimize LLM Costs - Helicone](https://www.helicone.ai/blog/monitor-and-optimize-llm-costs)
- [Latency Optimization in LLM Streaming](https://latitude-blog.ghost.io/blog/latency-optimization-in-llm-streaming-key-techniques/)
- [Prompt Versioning Best Practices](https://latitude-blog.ghost.io/blog/prompt-versioning-best-practices/)
- [Debug AI Agents: 10 Failure Modes - Galileo](https://galileo.ai/blog/debug-ai-agents)
