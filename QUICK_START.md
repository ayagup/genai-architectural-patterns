# Quick Start Guide - Agentic Architectural Patterns

## 🚀 Get Started in 5 Minutes

### 1. Installation

```bash
# Install dependencies
pip install langchain langchain-openai python-dotenv faiss-cpu

# Set up environment
echo "OPENAI_API_KEY=your_key_here" > .env
```

### 2. Run Your First Pattern

```python
# Example: Case-Based Reasoning
from patterns.decision_making.case_based_reasoning import *

# Create agent
agent = CaseBasedReasoningAgent("MyAgent")

# Add a case
agent.store_case(
    problem="Issue description",
    solution="How it was solved",
    context={"type": "technical"}
)

# Solve similar problem
result = agent.retrieve_and_adapt(
    problem="Similar issue",
    context={"type": "technical"}
)
print(result)
```

## 📚 Pattern Categories

### ✅ Fully Implemented (90%+)

#### 1. Collaboration (10/10) 100%
```python
from patterns.collaboration.voting import VotingPattern
```
- Cooperative, Competitive, Negotiation
- Auction, Voting, Coalition Formation
- Team-Based, Swarm Intelligence
- Consensus, Coordination

#### 2. Communication (9/10) 90%
```python
from patterns.communication.blackboard import BlackboardPattern
```
- Blackboard, Contract Net, Mediator
- Broker, Pub-Sub, Message Passing
- Shared Memory, Tuple Space
- Event-Driven, Request-Response

#### 3. Decision-Making (9/10) 90%
```python
from patterns.decision_making.bdi import BDIPattern
```
- BDI, Planning, Reasoning
- Rule-Based, Case-Based, Model-Based
- Constraint, Optimization, Heuristic
- Probabilistic Reasoning

#### 4. Memory & Knowledge (9/10) 90%
```python
from patterns.memory_knowledge.episodic_memory import EpisodicMemoryPattern
```
- Episodic, Semantic, Working Memory
- Long-Term, Short-Term, Knowledge Base
- Graph-Based, Vector Store, RAG

### 🔄 In Progress (50-80%)

#### 5. Organizational (8/10) 80%
```python
from patterns.organizational.hierarchical_agent import HierarchicalPattern
```
- Hierarchical, Flat, Matrix
- Holonic, Federated, Market-Based
- Community, Society, Role-Based

#### 6. Learning & Adaptation (7/10) 70%
```python
from patterns.learning_adaptation.supervised_learning import SupervisedLearningAgent
```
- Reinforcement, Supervised, Unsupervised
- Transfer, Online, Offline
- Meta-Learning, Evolutionary
- Adaptive, Self-Organizing

#### 7. Execution & Control (7/10) 70%
```python
from patterns.execution_control.chain_of_thought import ChainOfThoughtPattern
```
- Sequential, Parallel, Pipeline
- Chain-of-Thought, Tree-of-Thought
- ReAct, Reflection, Self-Refinement

## 🎯 Common Use Cases

### Use Case 1: Multi-Agent System

```python
from patterns.collaboration.team_based import TeamBasedPattern
from patterns.communication.mediator import MediatorPattern

# Create team
team = TeamBasedPattern()
team.add_member("Researcher", role="research")
team.add_member("Analyst", role="analysis")
team.add_member("Writer", role="writing")

# Execute team task
result = team.execute_task("Write a research report")
```

### Use Case 2: Learning Agent

```python
from patterns.learning_adaptation.online_learning import OnlineLearningAgent

# Create learner
agent = OnlineLearningAgent("Learner", window_size=10)

# Process streaming data
for example in data_stream:
    agent.test_and_learn(example)
    print(f"Accuracy: {agent.get_accuracy():.1%}")
```

### Use Case 3: Decision System

```python
from patterns.decision_making.probabilistic_reasoning import ProbabilisticAgent

# Create decision agent
agent = ProbabilisticAgent("DecisionMaker")

# Add knowledge
agent.belief_network.add_prior(ProbabilityDistribution(
    variable="outcome",
    probabilities={"success": 0.7, "failure": 0.3}
))

# Make decision
decision = agent.make_decision("outcome", evidence=[
    Evidence("signal", "positive", confidence=0.8)
])
```

### Use Case 4: Optimization

```python
from patterns.decision_making.optimization import *

# Define problem
def objective(vars):
    return vars['x']**2 + vars['y']**2  # Minimize

problem = OptimizationProblem(objective, is_minimization=True)
problem.set_bounds('x', -10, 10)
problem.set_bounds('y', -10, 10)

# Optimize
agent = OptimizationAgent("Optimizer")
agent.add_problem(problem)
solution = agent.solve(algorithm="simulated_annealing")
```

## 📖 Pattern Quick Reference

### Decision-Making Patterns

| Pattern | When to Use | Example |
|---------|-------------|---------|
| **Rule-Based** | Clear IF-THEN rules | Business logic, validation |
| **Case-Based** | Similar problems solved before | Help desk, diagnostics |
| **Model-Based** | Predict outcomes needed | Planning, simulation |
| **Constraint** | Multiple constraints to satisfy | Scheduling, resource allocation |
| **Optimization** | Find best solution | Route planning, tuning |
| **Heuristic** | Fast approximate decisions | Search, pathfinding |
| **Probabilistic** | Handle uncertainty | Risk assessment, diagnosis |

### Learning Patterns

| Pattern | When to Use | Example |
|---------|-------------|---------|
| **Supervised** | Labeled training data | Classification, regression |
| **Unsupervised** | Find patterns in data | Clustering, anomaly detection |
| **Transfer** | Leverage existing knowledge | Domain adaptation |
| **Online** | Streaming/continuous data | Real-time learning |
| **Offline** | Batch training | Model deployment |
| **Meta-Learning** | Learn across tasks | Few-shot learning |
| **Evolutionary** | Optimization via evolution | Parameter tuning |

### Communication Patterns

| Pattern | When to Use | Example |
|---------|-------------|---------|
| **Blackboard** | Shared knowledge space | Collaborative problem-solving |
| **Mediator** | Centralized coordination | Multi-agent orchestration |
| **Broker** | Service discovery | Load balancing |
| **Pub-Sub** | Broadcast messages | Event notification |
| **Message Passing** | Direct agent communication | Task coordination |

## 🛠️ Advanced Usage

### Custom Pattern

```python
from langchain_openai import ChatOpenAI
from dataclasses import dataclass

@dataclass
class MyData:
    value: str
    score: float

class MyCustomAgent:
    def __init__(self, name: str):
        self.name = name
        self.llm = ChatOpenAI(temperature=0.7)
    
    def process(self, data: MyData) -> str:
        # Your logic here
        prompt = f"Process: {data.value}"
        response = self.llm.invoke(prompt)
        return response.content

# Use it
agent = MyCustomAgent("Custom")
result = agent.process(MyData("test", 0.9))
```

### Combining Patterns

```python
# Combine learning + decision-making
from patterns.learning_adaptation.supervised_learning import *
from patterns.decision_making.probabilistic_reasoning import *

# Train first
learner = SupervisedLearningAgent("Learner", "classify")
learner.train(training_data)

# Then decide
decider = ProbabilisticAgent("Decider")
decision = decider.make_decision("action", evidence)
```

## 🐛 Troubleshooting

### Issue: ModuleNotFoundError

```bash
pip install langchain langchain-openai
```

### Issue: OpenAI API Error

```python
# Check .env file
OPENAI_API_KEY=sk-...  # Your actual key
```

### Issue: Pattern Not Found

```python
# Use absolute imports
from patterns.category.pattern_name import PatternClass
```

## 📊 Performance Tips

1. **Lower Temperature**: Use 0.3-0.5 for consistent results
2. **Batch Operations**: Combine multiple requests
3. **Cache Results**: Store LLM responses
4. **Async Calls**: Use LangChain async for parallel operations
5. **Smaller Context**: Keep prompts concise

## 🔗 Resources

- **Full Documentation**: See `IMPLEMENTATION_STATUS.md`
- **Progress Report**: See `PROGRESS_REPORT.md`
- **Session Summary**: See `SESSION_SUMMARY_NOV2.md`
- **Pattern List**: See `agentic_architectural_patterns_list.md`

## 💡 Tips

- **Start Simple**: Begin with single-agent patterns
- **Build Up**: Combine patterns for complex behaviors
- **Experiment**: Modify parameters and prompts
- **Monitor**: Use logging/statistics features
- **Iterate**: Patterns are starting points, customize them

## 🎓 Learning Path

1. **Beginner**: Start with Communication patterns
2. **Intermediate**: Explore Decision-Making patterns
3. **Advanced**: Combine Learning + Optimization
4. **Expert**: Custom multi-agent systems

## ✅ Next Steps

1. Pick a pattern from your use case
2. Copy the example code
3. Customize for your needs
4. Run and iterate
5. Combine patterns for complex behaviors

---

**Ready to build intelligent agent systems!** 🚀

For questions or contributions, see the main documentation.
