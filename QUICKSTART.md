# Quickstart: Local AI Setup (November 2025)

Get a complete local AI stack running in under 30 minutes. This guide prioritizes privacy and uses the latest open-source models.

---

## Prerequisites

- **Docker Desktop** installed and running
- **Git** installed
- **16GB+ RAM** (32GB recommended for larger models)
- **GPU** (optional but recommended): NVIDIA with 8GB+ VRAM, or Apple Silicon M1+

---

## Step 1: Install Ollama

Ollama is the engine that runs local LLMs.

### macOS/Linux
```bash
curl -fsSL https://ollama.com/install.sh | sh
```

### Windows
Download from [ollama.com/download](https://ollama.com/download)

### Verify Installation
```bash
ollama --version
```

---

## Step 2: Pull Recommended Models

Choose models based on your hardware and use case:

### Starter (8GB VRAM / 16GB RAM)
```bash
# Fast, capable general-purpose model
ollama pull qwen2.5:7b

# Good for code
ollama pull deepseek-coder:6.7b
```

### Intermediate (16GB VRAM / 32GB RAM)
```bash
# Excellent reasoning and coding
ollama pull qwen2.5:14b

# Competitive with GPT-4 on many tasks
ollama pull mistral-small:22b
```

### Advanced (24GB+ VRAM)
```bash
# Reasoning on par with o1-mini
ollama pull deepseek-r1:32b

# Best open-source coding performance
ollama pull qwen2.5:32b
```

### Massive Context (10M tokens - requires significant resources)
```bash
# If you have the hardware for it
ollama pull llama4-scout
```

---

## Step 3: Configure Ollama (Important!)

Set these environment variables to avoid common issues:

### macOS/Linux
Add to `~/.bashrc` or `~/.zshrc`:
```bash
export OLLAMA_FLASH_ATTENTION=1
export OLLAMA_KV_CACHE_TYPE=q8_0
export OLLAMA_NUM_PARALLEL=2
export OLLAMA_MAX_CONTEXT=8192  # Increase for longer conversations
```

Then reload: `source ~/.bashrc`

### Windows
Set in System Environment Variables or PowerShell:
```powershell
[Environment]::SetEnvironmentVariable("OLLAMA_FLASH_ATTENTION", "1", "User")
[Environment]::SetEnvironmentVariable("OLLAMA_KV_CACHE_TYPE", "q8_0", "User")
[Environment]::SetEnvironmentVariable("OLLAMA_NUM_PARALLEL", "2", "User")
[Environment]::SetEnvironmentVariable("OLLAMA_MAX_CONTEXT", "8192", "User")
```

Restart Ollama after setting variables.

---

## Step 4: Test Your Setup

### Start Ollama Server
```bash
ollama serve
```

### Test in Another Terminal
```bash
ollama run qwen2.5:7b "What are the components of an AI agent?"
```

### Test API Access
```bash
curl http://localhost:11434/api/generate -d '{
  "model": "qwen2.5:7b",
  "prompt": "Hello, world!",
  "stream": false
}'
```

---

## Step 5: Run the Full Stack (Optional)

For a complete local AI infrastructure with UI and workflow automation:

### Clone and Configure
```bash
# Clone the Local AI Package (or use the docker-compose from examples/)
git clone https://github.com/your-local-ai-stack.git
cd local-ai-stack

# Copy environment template
cp .env.example .env

# Edit .env with your settings
nano .env
```

### Start Services
```bash
docker-compose up -d
```

### Access Services
- **Open WebUI** (Chat): http://localhost:3000
- **N8N** (Workflows): http://localhost:5678
- **Langfuse** (Observability): http://localhost:3001
- **Qdrant** (Vector DB): http://localhost:6333

---

## Step 6: Connect Your Agent

Use the Pydantic AI template from `examples/python-agent-template.py`:

```python
from pydantic_ai import Agent

# Connect to local Ollama
agent = Agent(
    model="ollama:qwen2.5",  # Your pulled model
    system_prompt="You are a helpful assistant."
)

# Run the agent
result = await agent.run("What is the capital of France?")
print(result.data)
```

---

## Model Recommendations by Use Case

| Use Case | Recommended Model | Min VRAM |
|----------|-------------------|----------|
| General chat | qwen2.5:7b | 6GB |
| Code generation | qwen2.5-coder:7b | 6GB |
| Complex reasoning | deepseek-r1:32b | 20GB |
| Document analysis | qwen2.5:14b | 10GB |
| Vision/multimodal | llava:13b | 10GB |
| Maximum context | llama4-scout | 24GB+ |

---

## Troubleshooting

### "Model not found"
```bash
ollama list  # Check installed models
ollama pull <model-name>  # Pull the model
```

### Out of Memory
- Use a smaller model or quantization (e.g., `qwen2.5:7b-q4`)
- Reduce `OLLAMA_NUM_PARALLEL` to 1
- Close other GPU-intensive applications

### Slow Performance
- Ensure GPU is being used: check `nvidia-smi` or Activity Monitor
- Enable flash attention: `OLLAMA_FLASH_ATTENTION=1`
- Use quantized models for speed

### Context Too Short
- Increase `OLLAMA_MAX_CONTEXT` (costs more VRAM)
- Note: Context rot affects accuracy at very long contexts

### Docker Network Issues
When connecting from inside Docker containers:
- Use service names (`ollama`, not `localhost`)
- Or use `host.docker.internal` for host-machine services

---

## Next Steps

1. **Read the full guide**: [Local_AI_Masterclass_Summary.md](Local_AI_Masterclass_Summary.md)
2. **Try the agent template**: [examples/python-agent-template.py](examples/python-agent-template.py)
3. **Set up evals**: [examples/eval-lm-judge.py](examples/eval-lm-judge.py)
4. **Deploy to cloud**: See deployment section in the Masterclass

---

## Resources

- [Ollama Documentation](https://ollama.com)
- [Ollama Model Library](https://ollama.com/library)
- [Pydantic AI Documentation](https://ai.pydantic.dev/)
- [Open WebUI GitHub](https://github.com/open-webui/open-webui)

---

## Hardware Upgrade Path

If you're serious about local AI, here's the recommended upgrade path:

1. **Start**: Any modern CPU with 16GB RAM (can run 7B models)
2. **Better**: NVIDIA RTX 3060/4060 (12GB) for 14B models
3. **Good**: NVIDIA RTX 3090/4090 (24GB) for 32B models
4. **Best**: Dual RTX 4090 or A100/H100 for 70B+ models

Apple Silicon M1 Pro/Max/Ultra are also excellent for local AI with unified memory.
