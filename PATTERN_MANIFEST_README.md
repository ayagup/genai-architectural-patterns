# Pattern Manifest

## Overview
This repository contains a comprehensive collection of **300 agentic architectural patterns** organized across 29 categories.

## Manifest File
The `pattern_manifest.json` file contains a complete index of all patterns with the following structure:

```json
{
  "title": "Agentic Architectural Patterns",
  "description": "Comprehensive collection of agentic architectural patterns with documentation",
  "total_patterns": 300,
  "patterns": [
    {
      "pattern_number": "01",
      "pattern_name": "Single Agent",
      "code_file": "patterns/core_agent/01_single_agent.py",
      "doc_file": "docs/01_explanation.md"
    },
    ...
  ]
}
```

## Pattern Structure
Each pattern object contains:
- **pattern_number**: Sequential pattern identifier (01-300)
- **pattern_name**: Human-readable pattern name
- **code_file**: Relative path to Python implementation
- **doc_file**: Relative path to markdown documentation

## Categories (29 total)

### Core Patterns
1. **core_agent** (10 patterns): Foundation agent types
   - Single Agent, Multi-Agent System, Autonomous, Reactive, Deliberative, Hybrid, Cognitive, Goal-Oriented, Utility-Based, Learning

2. **communication** (10 patterns): Inter-agent communication
   - Blackboard, Contract Net, Mediator, Broker, Pub-Sub, Message Passing, Shared Memory, Tuple Space, Event-Driven, Request-Response

3. **collaboration** (10 patterns): Multi-agent collaboration
   - Cooperative, Competitive, Negotiation, Auction-Based, Voting, Coalition Formation, Team-Based, Swarm Intelligence, Consensus, Coordination

### Organizational Patterns
4. **organizational** (10 patterns): Agent structures
   - Hierarchical, Flat, Matrix, Holonic, Federated, Market-Based, Community, Society, Organization-Centered, Role-Based

5. **workflow** (10 patterns): Workflow orchestration
   - Supervisor, Manager, Orchestrator, Choreographer, Workflow Engine, State Machine, Petri Net, Business Process, Task Decomposition, Subtask Delegation

### Intelligence & Decision Making
6. **decision_making** (10 patterns): Decision approaches
   - BDI, Planning, Reasoning, Rule-Based, Case-Based Reasoning, Model-Based, Constraint-Based, Optimization, Heuristic-Based, Probabilistic Reasoning

7. **learning_adaptation** (10 patterns): Learning behaviors
   - Reinforcement Learning, Supervised, Unsupervised, Transfer, Online, Offline, Meta-Learning, Evolutionary, Adaptive, Self-Organizing

8. **memory_knowledge** (10 patterns): Memory systems
   - Episodic Memory, Semantic Memory, Working Memory, Long-Term Memory, Short-Term Memory, Knowledge Base, Ontology-Based, Graph-Based Knowledge, Vector Store, RAG

9. **advanced_reasoning** (10 patterns): Reasoning types
   - Analogical, Abductive, Deductive, Inductive, Commonsense, Causal, Temporal, Spatial, Logical, Counterfactual

### Execution & Control
10. **execution_control** (10 patterns): Execution flow
    - Sequential, Parallel, Pipeline, Chain of Thought, Tree of Thought, Graph of Thought, ReAct, Reflection, Self-Refinement, Iterative Refinement

11. **error_handling** (10 patterns): Error management
    - Retry, Circuit Breaker, Fallback, Timeout, Error Recovery, Exception Handling, Graceful Degradation, Fail-Safe, Fail-Fast, Compensation

### Perception & Sensing
12. **perception_sensing** (10 patterns): Sensing mechanisms
    - Sensor Agent, Monitor Agent, Observer, Perception-Action Loop, Situational Awareness, Context-Aware, Environment Model, World Model, State Estimation, Sensor Fusion

13. **planning_strategy** (10 patterns): Planning algorithms
    - HTN, Forward Planning, Backward Planning, Partial Order Planning, Continuous Planning, Replanning, Multi-Agent Planning, Distributed Planning, Temporal Planning, Resource-Constrained Planning

### Distributed Systems
14. **distributed_agent** (10 patterns): Distributed patterns
    - Peer-to-Peer, Client-Server, Master-Slave, Leader-Follower, Distributed Consensus, Fault-Tolerant, Load Balancing, Distributed Coordination, Edge Agent, Cloud Agent

15. **scaling** (10 patterns): Scaling strategies
    - Vertical Scaling, Horizontal Scaling, Elastic Agent, Dynamic Agent Creation, Agent Pool, Agent Lifecycle Management, Resource Allocation, Load Distribution, Sharding, Partitioning

### Security & Trust
16. **security_trust** (10 patterns): Security mechanisms
    - Trust Model, Reputation System, Authentication, Authorization, Secure Communication, Privacy-Preserving, Encrypted Agent, Sandboxed Agent, Verification, Audit

### Quality & Performance
17. **quality_performance** (10 patterns): Performance optimization
    - Monitoring, Logging, Telemetry, Performance Optimization, Caching, Lazy Evaluation, Eager Evaluation, Batch Processing, Stream Processing, Real-Time Processing

18. **feedback_improvement** (10 patterns): Feedback loops
    - Feedback Loop, Self-Evaluation, Peer Review, Critic Agent, Validator, Quality Assurance, Continuous Improvement, A/B Testing, Experimentation, Optimization Loop

### Specialized Agents
19. **specialized_agent** (10 patterns): Domain-specific types
    - Interface Agent, Information Agent, Task Agent, Service Agent, Mobile Agent, Stationary Agent, Gateway Agent, Wrapper Agent, Proxy Agent, Delegate Agent

20. **tool_resource** (10 patterns): Tool usage
    - Tool-Using Agent, Tool-Augmented, Function Calling, API Integration, Plugin, Extension, Adapter, Resource Manager, Capability-Based, Service-Oriented

21. **domain_specific** (10 patterns): Domain applications
    - Conversational Agent, Chatbot, Virtual Assistant, Recommendation Agent, Search Agent, Summarization Agent, Translation Agent, Code Generation Agent, Data Analysis Agent, Decision Support Agent

### AI & Integration
22. **hybrid_ai** (10 patterns): Hybrid approaches
    - Symbolic-Neural Hybrid, Neuro-Symbolic, Knowledge-Guided, Human-in-the-Loop, Human-Agent Collaboration, Explainable Agent, Transparent Agent, Interpretable Agent, Causality-Based, Logic-Based

23. **llm_specific** (10 patterns): LLM-focused
    - Prompt Engineering, Few-Shot Learning, Zero-Shot Learning, Chain Prompting, Prompt Chaining, Constitutional AI, Self-Consistency, Ensemble, Multi-Model, Model Router

24. **multi_modal** (10 patterns): Multi-modal integration
    - Vision-Language, Audio-Text, Multi-Modal Fusion, Cross-Modal, Sensor Integration, Embodied Agent, Robotic Agent, Virtual Agent, Avatar, Digital Twin

25. **integration** (10 patterns): Integration patterns
    - Microservices, Serverless, Container-Based, Event Sourcing, CQRS, Gateway, Aggregator, Scatter-Gather, Saga, Two-Phase Commit

### Testing & Deployment
26. **testing_validation** (10 patterns): Testing approaches
    - Unit Testing, Integration Testing, Simulation, Emulation, Mock Agent, Stub, Test Double, Benchmarking, Validation, Verification

27. **deployment** (10 patterns): Deployment strategies
    - Blue-Green Deployment, Canary Deployment, Rolling Update, Shadow Deployment, Feature Toggle, Version Control, Release Management, Configuration Management, Environment Management, Dependency Management

### Emerging & Advanced
28. **emerging** (10 patterns): Emerging technologies
    - Constitutional Agent, Value-Aligned, Ethical Agent, Responsible AI, Sustainable Agent, Green AI, Quantum Agent, Neuromorphic, Bio-Inspired, Cognitive Architecture

29. **additional_advanced** (20 patterns): Advanced patterns
    - Meta-Agent, Agent Factory, Agent Registry, Agent Discovery, Service Registry, Service Discovery, Health Check, Heartbeat, Watchdog, Guardian, Sidecar, Ambassador, Anti-Corruption Layer, Strangler Fig, Backend for Frontend, Bulkhead, Throttling, Rate Limiting, Backpressure, Debouncing

## Documentation Coverage
- **Total Patterns**: 300
- **Documented Patterns**: 293
- **Coverage**: 97%

## Usage

### Loading the Manifest (Python)
```python
import json

with open('pattern_manifest.json', 'r') as f:
    manifest = json.load(f)

print(f"Total patterns: {manifest['total_patterns']}")

# Find a specific pattern
pattern_01 = next(p for p in manifest['patterns'] if p['pattern_number'] == '01')
print(f"Pattern 01: {pattern_01['pattern_name']}")
print(f"Code: {pattern_01['code_file']}")
print(f"Docs: {pattern_01['doc_file']}")
```

### Loading the Manifest (JavaScript/Node.js)
```javascript
const fs = require('fs');

const manifest = JSON.parse(fs.readFileSync('pattern_manifest.json', 'utf8'));

console.log(`Total patterns: ${manifest.total_patterns}`);

// Filter patterns by category
const coreAgents = manifest.patterns.filter(p => 
  p.code_file.includes('core_agent')
);
console.log(`Core agent patterns: ${coreAgents.length}`);
```

### Filtering Patterns
```python
# Get all patterns in a specific category
category = 'core_agent'
core_patterns = [
    p for p in manifest['patterns'] 
    if category in p['code_file']
]

# Get all patterns with documentation
documented = [
    p for p in manifest['patterns'] 
    if p['doc_file'] is not None
]

# Get patterns by number range
patterns_1_to_50 = [
    p for p in manifest['patterns'] 
    if 1 <= int(p['pattern_number']) <= 50
]
```

## Files
- **pattern_manifest.json**: Complete pattern index (1,807 lines)
- **generate_pattern_manifest.py**: Script to regenerate the manifest
- **patterns/**: Source code for all 300 patterns
- **docs/**: Markdown documentation for 293 patterns

## Regenerating the Manifest
To regenerate the manifest after adding new patterns:

```bash
python generate_pattern_manifest.py
```

This will:
1. Scan the `patterns/` directory recursively
2. Extract pattern numbers and names
3. Match with documentation files in `docs/`
4. Generate updated `pattern_manifest.json`
5. Display statistics and coverage report

## Contributing
When adding new patterns:
1. Place Python implementation in appropriate `patterns/[category]/` folder
2. Name file as `{number}_{name}.py` (e.g., `301_new_pattern.py`)
3. Generate documentation in `docs/{number}_explanation.md`
4. Run `python generate_pattern_manifest.py` to update manifest

## License
See main repository LICENSE file for details.
