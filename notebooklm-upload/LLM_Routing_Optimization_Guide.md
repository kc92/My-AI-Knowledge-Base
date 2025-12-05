---
id: llm_routing_optimization_guide
title: LLM Routing & Optimization Guide
category: meta_analysis
portability: conditional
applicability:
  project_types:
  - agent
  - rag
  - chatbot
  - analysis
  tech_stack:
  - openai
  - anthropic
  - python
  maturity_level: advanced
  use_cases:
  - queries
  - for risk factors
  - for risk",
reusability:
  universal: false
  conditional:
  - depends on project type
  customization_points: []
implementation_complexity: high
best_for:
- queries
- for risk factors
- for risk",
dependencies: []
related_patterns:
- routing
anti_patterns: []
tags:
- llm
- meta_analysis
- context
- embeddings
- prompt
last_updated: '2025-12-04T20:49:03.410711'
---

# LLM Routing & Optimization Guide

Dynamic model selection and routing strategies to optimize cost, latency, and quality in AI applications.

---

## Overview

LLM routing dynamically selects between models based on query complexity, cost constraints, and quality requirements. Well-implemented routing can reduce costs by 75-85% while maintaining 95%+ quality compared to always using the most capable model.

**Key Insight:** Not every query needs your most expensive model. Route simple queries to efficient models, complex ones to capable models.

---

## Routing Strategies

### 1. Threshold-Based Routing

Route based on predicted complexity score.

```python
class ThresholdRouter:
    """Route queries based on complexity threshold."""

    def __init__(
        self,
        classifier,
        simple_model: str,
        complex_model: str,
        threshold: float = 0.5
    ):
        self.classifier = classifier
        self.simple_model = simple_model
        self.complex_model = complex_model
        self.threshold = threshold

    async def route(self, query: str) -> str:
        """Determine which model to use."""
        complexity = await self.classifier.predict_complexity(query)

        if complexity < self.threshold:
            return self.simple_model
        else:
            return self.complex_model

# Usage
router = ThresholdRouter(
    classifier=complexity_classifier,
    simple_model="llama-3.1-8b",
    complex_model="llama-3.1-70b",
    threshold=0.6
)

model = await router.route("What are your hours?")  # → llama-3.1-8b
model = await router.route("Analyze this loan application for risk factors...")  # → llama-3.1-70b
```

### 2. Cascade Routing

Try cheaper model first, escalate if confidence is low.

```python
class CascadeRouter:
    """Try simple model first, escalate if needed."""

    def __init__(self, models: list, confidence_threshold: float = 0.8):
        self.models = models  # Ordered by cost (cheapest first)
        self.confidence_threshold = confidence_threshold

    async def generate(self, query: str) -> dict:
        for model in self.models:
            response = await model.generate(query)

            # Check if model is confident in its answer
            if response.confidence >= self.confidence_threshold:
                return {
                    "response": response.text,
                    "model": model.name,
                    "escalated": model != self.models[0]
                }

        # Return last model's response if none confident
        return {
            "response": response.text,
            "model": self.models[-1].name,
            "escalated": True
        }

# Usage
router = CascadeRouter(
    models=[llama_8b, llama_70b],
    confidence_threshold=0.85
)
```

### 3. Semantic Routing

Route based on query type/intent.

```python
from sentence_transformers import SentenceTransformer
import numpy as np

class SemanticRouter:
    """Route based on semantic similarity to query types."""

    def __init__(self):
        self.encoder = SentenceTransformer('all-MiniLM-L6-v2')
        self.routes = {}

    def add_route(
        self,
        name: str,
        examples: list,
        model: str
    ):
        """Add a route with example queries."""
        embeddings = self.encoder.encode(examples)
        self.routes[name] = {
            "embeddings": embeddings,
            "model": model
        }

    def route(self, query: str) -> str:
        """Find best matching route."""
        query_embedding = self.encoder.encode([query])[0]

        best_match = None
        best_score = -1

        for name, route in self.routes.items():
            similarities = np.dot(route["embeddings"], query_embedding)
            max_sim = np.max(similarities)

            if max_sim > best_score:
                best_score = max_sim
                best_match = route["model"]

        return best_match

# Setup routes
router = SemanticRouter()

router.add_route(
    name="simple_questions",
    examples=[
        "What are your hours?",
        "Where is the nearest branch?",
        "What's my balance?"
    ],
    model="llama-3.1-8b"
)

router.add_route(
    name="complex_analysis",
    examples=[
        "Analyze this loan application",
        "What are the risk factors?",
        "Compare these investment options"
    ],
    model="llama-3.1-70b"
)
```

### 4. Preference-Based Routing (RouteLLM)

Learn from human preferences which model handles which queries better.

```python
from routellm import Router

# RouteLLM trains on preference data
router = Router(
    strong_model="llama-3.1-70b",
    weak_model="llama-3.1-8b",
    router_model="routellm-mf"  # Matrix factorization router
)

# Route automatically based on learned preferences
response = router.generate(
    query="Explain the benefits of a home equity loan",
    cost_threshold=0.5  # Balance between cost and quality
)
```

---

## Cost Optimization

### Model Cost Comparison

| Model | Input (per 1M tokens) | Output (per 1M tokens) | Speed |
|-------|----------------------|------------------------|-------|
| GPT-4 | $30.00 | $60.00 | Slow |
| Claude Opus | $15.00 | $75.00 | Slow |
| GPT-3.5 | $0.50 | $1.50 | Fast |
| Claude Haiku | $0.25 | $1.25 | Fast |
| Llama 70B (self-hosted) | ~$2-5 | ~$2-5 | Medium |
| Llama 8B (self-hosted) | ~$0.20 | ~$0.20 | Fast |

### Cost Calculation

```python
class CostTracker:
    """Track and optimize LLM costs."""

    def __init__(self, pricing: dict):
        self.pricing = pricing
        self.usage = defaultdict(lambda: {"input": 0, "output": 0, "cost": 0})

    def calculate_cost(
        self,
        model: str,
        input_tokens: int,
        output_tokens: int
    ) -> float:
        rates = self.pricing[model]
        cost = (
            input_tokens * rates["input"] / 1_000_000 +
            output_tokens * rates["output"] / 1_000_000
        )

        self.usage[model]["input"] += input_tokens
        self.usage[model]["output"] += output_tokens
        self.usage[model]["cost"] += cost

        return cost

    def get_savings_report(self) -> dict:
        """Compare actual cost to always-expensive model."""
        expensive_model = max(
            self.pricing.keys(),
            key=lambda m: self.pricing[m]["output"]
        )

        actual_cost = sum(u["cost"] for u in self.usage.values())

        hypothetical_cost = 0
        for model, usage in self.usage.items():
            hypothetical_cost += (
                usage["input"] * self.pricing[expensive_model]["input"] / 1_000_000 +
                usage["output"] * self.pricing[expensive_model]["output"] / 1_000_000
            )

        return {
            "actual_cost": actual_cost,
            "hypothetical_cost": hypothetical_cost,
            "savings": hypothetical_cost - actual_cost,
            "savings_percent": (1 - actual_cost / hypothetical_cost) * 100
        }
```

### Budget-Aware Routing

```python
class BudgetAwareRouter:
    """Route with budget constraints."""

    def __init__(self, daily_budget: float, pricing: dict):
        self.daily_budget = daily_budget
        self.pricing = pricing
        self.daily_spend = 0.0
        self.last_reset = datetime.now().date()

    async def route(self, query: str, estimated_tokens: int) -> str:
        # Reset daily budget
        if datetime.now().date() > self.last_reset:
            self.daily_spend = 0.0
            self.last_reset = datetime.now().date()

        remaining = self.daily_budget - self.daily_spend

        # Estimate costs for each model
        for model in ["llama-3.1-8b", "llama-3.1-70b"]:
            estimated_cost = self._estimate_cost(model, estimated_tokens)

            if estimated_cost <= remaining:
                # Check if query needs this model
                if await self._query_needs_model(query, model):
                    return model

        # Fall back to cheapest if over budget
        return "llama-3.1-8b"
```

---

## Quality Assurance

### A/B Testing Routes

```python
class ABTestRouter:
    """A/B test routing strategies."""

    def __init__(self, strategies: dict, weights: dict):
        self.strategies = strategies
        self.weights = weights
        self.results = defaultdict(list)

    def route(self, query: str) -> tuple[str, str]:
        """Route and return (model, strategy_name)."""
        # Select strategy based on weights
        strategy_name = random.choices(
            list(self.strategies.keys()),
            weights=list(self.weights.values())
        )[0]

        model = self.strategies[strategy_name].route(query)
        return model, strategy_name

    def record_outcome(
        self,
        strategy_name: str,
        model: str,
        quality_score: float,
        cost: float,
        latency: float
    ):
        """Record outcome for analysis."""
        self.results[strategy_name].append({
            "model": model,
            "quality": quality_score,
            "cost": cost,
            "latency": latency
        })

    def get_analysis(self) -> dict:
        """Analyze A/B test results."""
        analysis = {}
        for strategy, outcomes in self.results.items():
            analysis[strategy] = {
                "avg_quality": np.mean([o["quality"] for o in outcomes]),
                "avg_cost": np.mean([o["cost"] for o in outcomes]),
                "avg_latency": np.mean([o["latency"] for o in outcomes]),
                "count": len(outcomes)
            }
        return analysis
```

### Quality Monitoring

```python
class QualityMonitor:
    """Monitor routing quality over time."""

    def __init__(self):
        self.evaluator = LMJudgeEvaluator()

    async def evaluate_routing_decision(
        self,
        query: str,
        response: str,
        model_used: str,
        alternative_model: str
    ) -> dict:
        """Evaluate if routing decision was correct."""

        # Get alternative response
        alt_response = await alternative_model.generate(query)

        # Compare quality
        scores = await self.evaluator.compare(
            query=query,
            response_a=response,
            response_b=alt_response
        )

        return {
            "used_model": model_used,
            "used_score": scores["a"],
            "alternative_score": scores["b"],
            "routing_correct": scores["a"] >= scores["b"] - 0.1
        }
```

---

## Implementation Patterns

### LiteLLM Router

```python
from litellm import Router

router = Router(
    model_list=[
        {
            "model_name": "fast",
            "litellm_params": {
                "model": "ollama/llama3.1:8b",
                "api_base": "http://localhost:11434"
            }
        },
        {
            "model_name": "smart",
            "litellm_params": {
                "model": "ollama/llama3.1:70b",
                "api_base": "http://localhost:11434"
            }
        }
    ],
    routing_strategy="cost-based-routing"
)

# Use router
response = await router.acompletion(
    model="fast",  # Will route based on strategy
    messages=[{"role": "user", "content": query}]
)
```

### vLLM Multi-Model Serving

```python
# Serve multiple models with vLLM
# docker-compose.yml
services:
  llm-8b:
    image: vllm/vllm-openai
    command: --model meta-llama/Llama-3.1-8B-Instruct --port 8001
    deploy:
      resources:
        reservations:
          devices:
            - capabilities: [gpu]
              device_ids: ['0']

  llm-70b:
    image: vllm/vllm-openai
    command: --model meta-llama/Llama-3.1-70B-Instruct --tensor-parallel-size 2 --port 8002
    deploy:
      resources:
        reservations:
          devices:
            - capabilities: [gpu]
              device_ids: ['1', '2']
```

```python
class VLLMRouter:
    """Route between vLLM instances."""

    def __init__(self):
        self.endpoints = {
            "llama-3.1-8b": "http://localhost:8001/v1",
            "llama-3.1-70b": "http://localhost:8002/v1"
        }

    async def generate(self, model: str, messages: list) -> str:
        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"{self.endpoints[model]}/chat/completions",
                json={"model": model, "messages": messages}
            ) as resp:
                result = await resp.json()
                return result["choices"][0]["message"]["content"]
```

---

## Credit Union Routing Strategy

### Query Classification

```python
class CreditUnionRouter:
    """Routing optimized for credit union queries."""

    def __init__(self):
        self.query_types = {
            "simple_info": {
                "model": "llama-3.1-8b",
                "examples": [
                    "What are your hours?",
                    "Where is the nearest ATM?",
                    "What's the routing number?",
                    "How do I reset my password?"
                ]
            },
            "account_query": {
                "model": "llama-3.1-8b",
                "examples": [
                    "What's my balance?",
                    "Show my recent transactions",
                    "When is my payment due?"
                ]
            },
            "product_info": {
                "model": "llama-3.1-8b",
                "examples": [
                    "What loan types do you offer?",
                    "Tell me about savings accounts",
                    "What are CD rates?"
                ]
            },
            "complex_analysis": {
                "model": "llama-3.1-70b",
                "examples": [
                    "Analyze this loan application for risk",
                    "What factors affected my credit decision?",
                    "Compare refinancing options for my situation"
                ]
            },
            "compliance_sensitive": {
                "model": "llama-3.1-70b",
                "examples": [
                    "Why was my loan denied?",
                    "Explain the adverse action notice",
                    "What are my rights under ECOA?"
                ]
            },
            "financial_advice": {
                "model": "llama-3.1-70b",
                "examples": [
                    "Should I consolidate my debt?",
                    "How much house can I afford?",
                    "What's the best way to save for retirement?"
                ]
            }
        }

        self._build_router()

    def _build_router(self):
        """Build semantic router from examples."""
        self.router = SemanticRouter()
        for query_type, config in self.query_types.items():
            self.router.add_route(
                name=query_type,
                examples=config["examples"],
                model=config["model"]
            )

    def route(self, query: str) -> str:
        return self.router.route(query)
```

### Cost Projections

```python
def project_routing_savings(
    monthly_queries: int,
    simple_ratio: float = 0.7,  # 70% simple queries
    avg_tokens: int = 500
) -> dict:
    """Project cost savings from routing."""

    # Without routing (all 70B)
    without_routing = monthly_queries * avg_tokens * 2 * 0.003  # $3/1M tokens

    # With routing
    simple_queries = monthly_queries * simple_ratio
    complex_queries = monthly_queries * (1 - simple_ratio)

    simple_cost = simple_queries * avg_tokens * 2 * 0.0002  # $0.20/1M
    complex_cost = complex_queries * avg_tokens * 2 * 0.003  # $3/1M

    with_routing = simple_cost + complex_cost

    return {
        "monthly_queries": monthly_queries,
        "without_routing": without_routing,
        "with_routing": with_routing,
        "monthly_savings": without_routing - with_routing,
        "annual_savings": (without_routing - with_routing) * 12,
        "savings_percent": (1 - with_routing / without_routing) * 100
    }

# Example: 100K queries/month
savings = project_routing_savings(100000)
# Annual savings: ~$25,000 (70%+ reduction)
```

---

## Latency Optimization

### Parallel Model Warmup

```python
class WarmRouter:
    """Keep models warm for fast first response."""

    def __init__(self, models: list):
        self.models = models
        self.last_used = {}

    async def warmup(self):
        """Send warmup queries to all models."""
        warmup_prompt = "Hello"

        tasks = [
            model.generate(warmup_prompt)
            for model in self.models
        ]

        await asyncio.gather(*tasks)

        for model in self.models:
            self.last_used[model.name] = datetime.utcnow()

    async def ensure_warm(self, model_name: str):
        """Ensure model is warm before use."""
        last = self.last_used.get(model_name)

        if not last or (datetime.utcnow() - last).seconds > 300:
            # Model cold, send warmup
            model = next(m for m in self.models if m.name == model_name)
            await model.generate("Hello")
            self.last_used[model_name] = datetime.utcnow()
```

### Speculative Execution

```python
class SpeculativeRouter:
    """Start with fast model, fall back if needed."""

    async def generate(self, query: str) -> str:
        # Start fast model immediately
        fast_task = asyncio.create_task(
            self.fast_model.generate(query)
        )

        # Classify query complexity
        complexity = await self.classifier.predict(query)

        if complexity < 0.5:
            # Simple query, use fast model result
            return await fast_task
        else:
            # Complex query, cancel fast and use slow
            fast_task.cancel()
            return await self.slow_model.generate(query)
```

---

## Monitoring & Observability

### Metrics to Track

```python
from prometheus_client import Counter, Histogram, Gauge

routing_decisions = Counter(
    'llm_routing_decisions_total',
    'Routing decisions by model',
    ['model', 'query_type']
)

routing_latency = Histogram(
    'llm_routing_latency_seconds',
    'Time to route query',
    buckets=[0.01, 0.05, 0.1, 0.5, 1.0]
)

model_costs = Counter(
    'llm_model_cost_dollars',
    'Cumulative cost by model',
    ['model']
)

routing_accuracy = Gauge(
    'llm_routing_accuracy',
    'Routing decision accuracy'
)
```

### Dashboards

Track these metrics in Grafana:
- Routing distribution by model
- Cost per query over time
- Quality scores by route
- Latency percentiles
- Budget utilization

---

## Best Practices

### 1. Start Conservative

Route more to capable models initially, then tune thresholds based on quality data.

### 2. Monitor Quality Continuously

Regularly sample and evaluate routing decisions to catch drift.

### 3. Consider Context

Some queries need context that only larger models handle well.

### 4. Handle Failures Gracefully

If preferred model fails, fall back to alternative.

### 5. Cache Similar Queries

Use semantic caching to avoid re-routing identical queries.

### 6. Update Routes Regularly

Query patterns change; retrain classifiers periodically.

---

## Sources

- [RouteLLM Paper](https://arxiv.org/abs/2406.18665)
- [RouteLLM GitHub](https://github.com/lm-sys/RouteLLM)
- [AWS Multi-LLM Routing](https://aws.amazon.com/blogs/machine-learning/multi-llm-routing-strategies-for-generative-ai-applications-on-aws/)
- [OptiRoute Paper](https://arxiv.org/abs/2502.16696)
- [Red Hat Semantic Router](https://developers.redhat.com/articles/2025/05/20/llm-semantic-router-intelligent-request-routing)
- [LangDB Dynamic Routing](https://blog.langdb.ai/choosing-the-right-llm-for-the-job-with-langdb)
