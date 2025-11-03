# Quick Start Guide

## Installation

### 1. Clone or Navigate to Project
```bash
cd c:\Users\Lenovo\Documents\code\python\agentic_architectural_patterns
```

### 2. Create Virtual Environment (if not already created)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies
```powershell
pip install -r requirements.txt
```

### 4. Set Up Environment Variables
```powershell
# Copy example environment file
cp .env.example .env

# Edit .env and add your API key
# OPENAI_API_KEY=your_key_here
```

## Running Patterns

### Example 1: Single Agent
```python
from patterns.core_agent.01_single_agent import SingleAgentPattern

agent = SingleAgentPattern()
result = agent.run("Explain machine learning")
print(result)
```

### Example 2: Multi-Agent System
```python
from patterns.core_agent.02_multi_agent_system import MultiAgentSystem

mas = MultiAgentSystem()
result = mas.run("Research renewable energy solutions")
print(result)
```

### Example 3: Hybrid Agent
```python
from patterns.core_agent.06_hybrid_agent import HybridAgentPattern

agent = HybridAgentPattern()
result = agent.run("Design a complete mobile app architecture")
print(f"Approach: {result['approach']}")
print(f"Response: {result['response']}")
```

### Example 4: Chain-of-Thought
```python
from patterns.execution_control.74_chain_of_thought import ChainOfThoughtPattern

agent = ChainOfThoughtPattern()
result = agent.run("Calculate compound interest: $1000 at 5% for 3 years")
for thought in result['thoughts']:
    print(f"- {thought}")
print(f"Answer: {result['answer']}")
```

## Pattern Categories

### 🎯 Core Agent Patterns (1-10)
Fundamental agent architectures - **ALL FULLY IMPLEMENTED**
```python
from patterns.core_agent import *
```

### 💬 Communication Patterns (11-20)
Inter-agent communication protocols - **TEMPLATES READY**
```python
from patterns.communication.11_blackboard import BlackboardPattern
```

### 🤝 Collaboration Patterns (21-30)
Multi-agent cooperation - **TEMPLATES READY**
```python
from patterns.collaboration import *
```

### 🏢 Organizational Patterns (31-40)
Agent organization structures - **TEMPLATES READY**
```python
from patterns.organizational import *
```

### 🧠 Decision-Making Patterns (41-50)
Reasoning and planning - **TEMPLATES READY**
```python
from patterns.decision_making import *
```

### 📚 Learning Patterns (51-60)
Adaptive mechanisms - **TEMPLATES READY**
```python
from patterns.learning_adaptation import *
```

### 💾 Memory Patterns (61-70)
Knowledge storage - **TEMPLATES READY**
```python
from patterns.memory_knowledge import *
```

### ⚡ Execution Patterns (71-80)
Control flow strategies - **TEMPLATES READY**
```python
from patterns.execution_control import *
```

## Common Use Cases

### Use Case 1: Build a Research Assistant
```python
# Combine multiple patterns
from patterns.core_agent.02_multi_agent_system import MultiAgentSystem
from patterns.memory_knowledge.70_rag import RAGPattern

# Create multi-agent research system
mas = MultiAgentSystem()
result = mas.run("Research topic")
```

### Use Case 2: Create an Autonomous Task Planner
```python
from patterns.core_agent.08_goal_oriented_agent import GoalOrientedAgentPattern

agent = GoalOrientedAgentPattern()
agent.add_goal("Complete project documentation", priority=8)
agent.add_goal("Review code quality", priority=7)
results = agent.run_until_complete(max_cycles=5)
```

### Use Case 3: Build a Learning System
```python
from patterns.core_agent.10_learning_agent import LearningAgentPattern

agent = LearningAgentPattern()

# Provide training experiences
agent.receive_feedback("situation", "action", "outcome", reward=8.0)

# Use learned knowledge
result = agent.run_learning_cycle("new situation")
```

## Customizing Patterns

Each pattern template has TODO markers for customization:

```python
class YourPattern:
    def __init__(self, model_name: str = "gpt-4"):
        self.llm = ChatOpenAI(model=model_name, temperature=0.7)
        # TODO: Add your custom initialization
    
    def run(self, input_data: Any) -> Dict[str, Any]:
        # TODO: Implement your pattern logic
        pass
```

## Project Structure
```
patterns/
├── core_agent/          # 10 fundamental patterns ✅
├── communication/       # 10 communication patterns ✅
├── collaboration/       # 10 collaboration patterns ✅
├── organizational/      # 10 organizational patterns ✅
├── decision_making/     # 10 decision patterns ✅
├── learning_adaptation/ # 10 learning patterns ✅
├── memory_knowledge/    # 10 memory patterns ✅
├── execution_control/   # 10 execution patterns ✅
├── specialized_agent/   # 10 specialized patterns ✅
├── tool_resource/       # 10 tool patterns ✅
├── perception_sensing/  # 10 perception patterns ✅
├── planning_strategy/   # 10 planning patterns ✅
├── distributed_agent/   # 10 distributed patterns ✅
├── security_trust/      # 10 security patterns ✅
├── workflow/            # 10 workflow patterns ✅
├── hybrid_ai/           # 10 hybrid patterns ✅
├── llm_specific/        # 10 LLM patterns ✅
└── advanced_reasoning/  # 10 reasoning patterns ✅
```

## Troubleshooting

### Import Errors
```python
# If you get import errors, ensure you're in the project directory
import sys
sys.path.append('path/to/agentic_architectural_patterns')
```

### API Key Issues
```python
# Check if .env file exists and has your key
import os
from dotenv import load_dotenv

load_dotenv()
print(os.getenv('OPENAI_API_KEY'))  # Should not be None
```

### Package Not Found
```bash
# Reinstall requirements
pip install -r requirements.txt --upgrade
```

## Next Steps

1. **Explore Implemented Patterns**: Start with core_agent patterns (1-10)
2. **Customize Templates**: Modify pattern templates for your use case
3. **Combine Patterns**: Build complex systems using multiple patterns
4. **Add Tests**: Create unit tests for your implementations
5. **Contribute**: Implement additional patterns and share

## Resources

- **LangChain Docs**: https://python.langchain.com/docs/get_started/introduction
- **LangGraph Docs**: https://langchain-ai.github.io/langgraph/
- **OpenAI API**: https://platform.openai.com/docs/api-reference

## Support

For issues or questions:
1. Check IMPLEMENTATION_STATUS.md for current status
2. Review pattern_index.py for pattern reference
3. Examine examples/ directory for usage examples
4. Refer to individual pattern files for documentation

---

**Happy Building! 🚀**
