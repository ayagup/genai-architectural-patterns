# Quick Reference Guide - Agentic Architectural Patterns

## 🚀 Getting Started in 5 Minutes

### 1. Installation
```bash
pip install langchain langchain-openai langgraph faiss-cpu python-dotenv
```

### 2. Configuration
```bash
# Create .env file
echo "OPENAI_API_KEY=your-key-here" > .env
```

### 3. Run Your First Pattern
```python
from patterns.core_agent.single_agent import SingleAgentPattern

agent = SingleAgentPattern()
result = agent.run("Hello, analyze this text")
print(result)
```

---

## 📚 Pattern Categories Quick Reference

### 🤖 Core Agent Patterns (1-10)
**When to use**: Building basic autonomous agents
- **Single Agent**: Simple task execution
- **Multi-Agent System**: Collaborative agents
- **Reactive Agent**: Stimulus-response behavior
- **Deliberative Agent**: Planning and reasoning
- **Learning Agent**: Experience-based improvement

**Example**:
```python
from patterns.core_agent.multi_agent import MultiAgentPattern
pattern = MultiAgentPattern()
result = pattern.run("Complex task requiring multiple agents")
```

---

### 💬 Communication Patterns (11-20)
**When to use**: Agent-to-agent communication
- **Blackboard**: Shared knowledge space
- **Mediator**: Centralized communication
- **Publisher-Subscriber**: Event broadcasting
- **Message Passing**: Asynchronous messages
- **Request-Response**: Synchronous communication

**Example**:
```python
from patterns.communication.blackboard import BlackboardPattern
pattern = BlackboardPattern()
pattern.register_agent(agent1)
pattern.register_agent(agent2)
result = pattern.run()
```

---

### 🤝 Collaboration Patterns (21-30)
**When to use**: Multi-agent cooperation
- **Negotiation**: Bargaining between agents
- **Auction-Based**: Competitive bidding
- **Voting**: Democratic decision-making
- **Swarm Intelligence**: Collective behavior
- **Consensus**: Agreement reaching

**Example**:
```python
from patterns.collaboration.negotiation import NegotiationPattern
pattern = NegotiationPattern()
result = pattern.negotiate(agents, resource)
```

---

### 🏢 Organizational Patterns (31-40)
**When to use**: Structuring agent organizations
- **Hierarchical**: Chain of command
- **Flat Organization**: Equal peers
- **Matrix Organization**: Dual reporting
- **Holonic**: Recursive composition
- **Federated**: Autonomous units

**Example**:
```python
from patterns.organizational.hierarchical import HierarchicalPattern
pattern = HierarchicalPattern()
pattern.add_manager(manager_agent)
pattern.add_workers([worker1, worker2])
```

---

### 🧠 Decision-Making Patterns (41-50)
**When to use**: Intelligent decision making
- **BDI**: Belief-Desire-Intention
- **Planning Agent**: Goal-directed planning
- **Rule-Based**: If-then logic
- **Case-Based Reasoning**: Learning from examples
- **Probabilistic**: Uncertainty handling

**Example**:
```python
from patterns.decision_making.bdi import BDIPattern
agent = BDIPattern()
agent.add_belief("weather", "rainy")
agent.add_desire("stay_dry")
result = agent.decide()
```

---

### 📖 Memory & Knowledge Patterns (61-70)
**When to use**: Knowledge management
- **Episodic Memory**: Event sequences
- **Semantic Memory**: Facts and concepts
- **Vector Store**: Embedding-based retrieval
- **RAG**: Retrieval-augmented generation
- **Knowledge Base**: Structured knowledge

**Example**:
```python
from patterns.memory_knowledge.rag import RAGPattern
pattern = RAGPattern()
pattern.add_documents(documents)
result = pattern.query("Find relevant information")
```

---

### ⚙️ Execution & Control Patterns (71-80)
**When to use**: Workflow control
- **Chain-of-Thought**: Step-by-step reasoning
- **Tree-of-Thought**: Branching exploration
- **ReAct**: Reasoning + Acting
- **Reflection**: Self-improvement
- **Pipeline**: Sequential processing

**Example**:
```python
from patterns.execution_control.chain_of_thought import ChainOfThoughtPattern
pattern = ChainOfThoughtPattern()
result = pattern.reason("Complex problem", steps=5)
```

---

### 🔧 Tool & Resource Patterns (91-100)
**When to use**: External tool integration
- **Tool-Using Agent**: Function calling
- **API Integration**: External services
- **Plugin**: Extensible functionality
- **Resource Manager**: Resource allocation
- **Service-Oriented**: SOA architecture

**Example**:
```python
from patterns.tool_resource.tool_using_agent import ToolUsingAgentPattern
pattern = ToolUsingAgentPattern()
pattern.register_tool("calculator", calculator_func)
result = pattern.run("Calculate 25 * 4")
```

---

### 👁️ Perception & Sensing Patterns (101-110)
**When to use**: Environmental monitoring
- **Sensor Agent**: Data collection ⭐ NEW
- **Monitor Agent**: Continuous monitoring ⭐ NEW
- **Observer**: State change detection
- **Context-Aware**: Contextual adaptation

**Example**:
```python
from patterns.perception_sensing.sensor_agent import SensorAgentPattern
pattern = SensorAgentPattern()
sensor = pattern.create_sensor("temperature", read_temp_func)
sensor.set_threshold("above", 25.0)
pattern.register_sensor(sensor)
```

---

### 📋 Planning & Strategy Patterns (111-120)
**When to use**: Strategic planning
- **HTN**: Hierarchical task networks ⭐ NEW
- **Forward Planning**: Goal-directed
- **Backward Planning**: Goal regression
- **Continuous Planning**: Dynamic replanning

**Example**:
```python
from patterns.planning_strategy.hierarchical_task_network import HTNPattern
pattern = HTNPattern()
task = Task("prepare_meal", TaskType.COMPOUND)
result = pattern.run(task, initial_state)
```

---

### 🌐 Distributed Agent Patterns (121-130)
**When to use**: Distributed systems
- **Peer-to-Peer**: Decentralized network ⭐ NEW
- **Client-Server**: Centralized architecture
- **Leader-Follower**: Leader election
- **Distributed Consensus**: Agreement protocol

**Example**:
```python
from patterns.distributed_agent.peer_to_peer import PeerToPeerPattern
pattern = PeerToPeerPattern()
pattern.register_peer(peer1)
pattern.register_peer(peer2)
pattern.network.broadcast(peer1.id, "message")
```

---

### 🔐 Security & Trust Patterns (131-140)
**When to use**: Security and trust
- **Trust Model**: Trust evaluation
- **Reputation System**: Reputation scoring
- **Authentication**: Identity verification
- **Authorization**: Access control

**Example**:
```python
from patterns.security_trust.trust_model import TrustModelPattern
pattern = TrustModelPattern()
pattern.evaluate_trust(agent_id, context)
```

---

### 📊 Workflow Patterns (141-150)
**When to use**: Process orchestration
- **Supervisor**: Worker coordination ⭐ NEW
- **Orchestrator**: Workflow management ⭐ NEW
- **Choreographer**: Decentralized workflow
- **State Machine**: State-based control
- **Task Decomposition**: Breaking down tasks

**Example**:
```python
from patterns.workflow.supervisor import SupervisorPattern
pattern = SupervisorPattern()
pattern.supervisor.register_worker(worker1)
pattern.supervisor.submit_task(task)
result = pattern.run(tasks)
```

---

### 🔬 Hybrid AI Patterns (151-160)
**When to use**: Advanced AI integration
- **Symbolic-Neural Hybrid**: Combined reasoning ⭐ NEW
- **Human-in-the-Loop**: Human collaboration ⭐ NEW
- **Neuro-Symbolic**: Neural + symbolic
- **Explainable Agent**: Interpretable AI

**Example**:
```python
from patterns.hybrid_ai.symbolic_neural_hybrid import SymbolicNeuralHybridPattern
pattern = SymbolicNeuralHybridPattern()
pattern.hybrid.symbolic.add_rule(rule)
pattern.hybrid.symbolic.add_fact(fact)
result = pattern.run(query, ReasoningMode.HYBRID)
```

---

### 📈 Scaling Patterns (161-170)
**When to use**: Performance scaling
- **Horizontal Scaling**: Multiple instances
- **Vertical Scaling**: Resource increase
- **Dynamic Agent Creation**: Runtime instantiation
- **Load Balancing**: Request distribution

---

### 🎯 Quality & Performance Patterns (171-180)
**When to use**: Optimization
- **Monitoring**: Metrics tracking
- **Caching**: Result caching
- **Batch Processing**: Bulk operations
- **Performance Optimization**: Speed improvements

---

### ⚠️ Error Handling Patterns (181-190)
**When to use**: Fault tolerance
- **Retry**: Automatic retry logic
- **Circuit Breaker**: Failure isolation
- **Fallback**: Alternative strategies
- **Graceful Degradation**: Partial functionality

---

### 🎨 LLM-Specific Patterns (191-200)
**When to use**: LLM optimization
- **Prompt Engineering**: Effective prompts
- **Few-Shot Learning**: Example-based
- **Chain Prompting**: Sequential prompts
- **Self-Consistency**: Multiple samples

---

### 🔍 Advanced Reasoning Patterns (201-210)
**When to use**: Complex reasoning
- **Analogical Reasoning**: By analogy
- **Abductive Reasoning**: Best explanation
- **Deductive Reasoning**: Logical inference
- **Causal Reasoning**: Cause-effect

---

### 🔄 Feedback & Improvement Patterns (211-220)
**When to use**: Continuous improvement
- **Feedback Loop**: Iterative refinement
- **Self-Evaluation**: Quality assessment
- **Critic Agent**: Quality control
- **A/B Testing**: Experimentation

---

### 🎭 Multi-Modal Patterns (221-230)
**When to use**: Multiple modalities
- **Vision-Language**: Image + text
- **Multi-Modal Fusion**: Combining modalities
- **Embodied Agent**: Physical grounding

---

### 🎯 Domain-Specific Patterns (231-240)
**When to use**: Specific applications
- **Conversational Agent**: Dialogue systems
- **Recommendation Agent**: Personalization
- **Code Generation**: Programming assistance
- **Data Analysis**: Analytics tasks

---

## 🛠️ Common Use Cases

### 1. Data Processing Pipeline
```python
from patterns.workflow.orchestrator import OrchestratorPattern
from patterns.tool_resource.api_integration import APIIntegrationPattern

orchestrator = OrchestratorPattern()
# Add workflow steps...
result = orchestrator.run(workflow_id)
```

### 2. Intelligent Assistant
```python
from patterns.domain_specific.conversational_agent import ConversationalPattern
from patterns.memory_knowledge.rag import RAGPattern

agent = ConversationalAgent("Assistant")
pattern = ConversationalPattern(agent)
result = pattern.run_conversation(user_id, conv_id, messages)
```

### 3. Multi-Agent System
```python
from patterns.core_agent.multi_agent import MultiAgentPattern
from patterns.communication.mediator import MediatorPattern

mas = MultiAgentPattern()
mas.add_agent(agent1)
mas.add_agent(agent2)
result = mas.collaborate(task)
```

### 4. Planning & Execution
```python
from patterns.planning_strategy.hierarchical_task_network import HTNPattern
from patterns.execution_control.react import ReActPattern

planner = HTNPattern()
plan = planner.plan(root_task)
executor = ReActPattern()
result = executor.execute(plan)
```

---

## 📖 Pattern Selection Guide

### For Simple Tasks:
- Use **Single Agent Pattern**
- Add **Tool-Using Agent** if tools needed

### For Complex Tasks:
- Use **Multi-Agent System**
- Add **Orchestrator** for coordination
- Consider **HTN** for planning

### For Learning:
- Use **Learning Agent Pattern**
- Add **Feedback Loop** for improvement
- Consider **Reinforcement Learning**

### For Conversation:
- Use **Conversational Agent**
- Add **Memory Patterns** for context
- Consider **RAG** for knowledge

### For Decision Making:
- Use **BDI Pattern** for rational agents
- Add **Planning Agent** for complex goals
- Consider **Probabilistic Reasoning** for uncertainty

---

## 🎓 Learning Path

### Beginner:
1. Start with **Core Agent Patterns** (1-10)
2. Learn **Communication Patterns** (11-20)
3. Try **Execution Control** (71-80)

### Intermediate:
4. Study **Decision-Making** (41-50)
5. Explore **Memory & Knowledge** (61-70)
6. Practice **Workflow Patterns** (141-150)

### Advanced:
7. Master **Planning & Strategy** (111-120)
8. Deep dive into **Hybrid AI** (151-160)
9. Build **Distributed Systems** (121-130)

---

## 💡 Best Practices

### 1. Start Simple
Begin with basic patterns and compose them as needed.

### 2. Use Type Hints
All patterns use type hints for better IDE support.

### 3. Handle Errors
Implement proper error handling and fallbacks.

### 4. Monitor Performance
Use monitoring patterns to track agent behavior.

### 5. Test Thoroughly
Each pattern includes example usage - use them as tests.

---

## 🆘 Troubleshooting

### Pattern Not Working?
1. Check `.env` file has `OPENAI_API_KEY`
2. Verify dependencies are installed
3. Run the pattern's `main()` function first
4. Check example usage in pattern file

### Import Error?
```python
# Make sure you're in the project root
import sys
sys.path.append('.')

from patterns.category.pattern_name import PatternClass
```

### API Error?
- Verify OpenAI API key is valid
- Check internet connection
- Consider rate limiting

---

## 📞 Quick Commands

```bash
# Run a pattern demo
python patterns/core_agent/single_agent.py

# Run batch implementation
python implement_next_batch.py

# Count patterns
python -c "from pathlib import Path; print(len(list(Path('patterns').rglob('[0-9]*_*.py'))))"

# Test imports
python -c "from patterns.core_agent.single_agent import SingleAgentPattern; print('✅ Works!')"
```

---

## 🌟 Featured Patterns

### Most Used:
1. Single Agent (Core)
2. Chain-of-Thought (Reasoning)
3. RAG (Knowledge)
4. Tool-Using Agent (Integration)
5. Supervisor (Workflow)

### Most Powerful:
1. Orchestrator (Complex workflows)
2. HTN (Planning)
3. Symbolic-Neural Hybrid (Reasoning)
4. Multi-Agent System (Collaboration)
5. Human-in-the-Loop (Interactive)

### Best for Production:
1. Supervisor (Reliable)
2. Circuit Breaker (Fault tolerance)
3. Monitoring (Observability)
4. Caching (Performance)
5. Fallback (Resilience)

---

*Last Updated: November 2, 2025*  
*Total Patterns: 322*  
*Status: Production Ready ✅*
