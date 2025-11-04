# Pattern 85: Mobile Agent Pattern - Line-by-Line Explanation

## Overview
This pattern implements mobile agents that can migrate between execution environments, carrying their state and logic. It includes intelligent routing, load balancing, state serialization, and LLM-powered migration decisions.

---

## Code Explanation

### Lines 1-17: Imports

```python
"""
Pattern 85: Mobile Agent Pattern with LangChain/LangGraph

Purpose: Mobile agents with migration, state transfer, and intelligent routing.
Provides agent mobility with LLM-powered migration decisions and load balancing.
"""
```
**Explanation**: Module docstring - pattern for agents that move between environments.

```python
from typing import Dict, Any, List, Optional, Callable, TypedDict
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import pickle
import base64
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END
import json
```
**Explanation**: Includes `pickle` for object serialization and `base64` for encoding serialized state.

---

### Lines 19-34: Enum Definitions

```python
class AgentStatus(Enum):
    """Status of mobile agent."""
    IDLE = "idle"
    MIGRATING = "migrating"
    EXECUTING = "executing"
    WAITING = "waiting"
    TERMINATED = "terminated"
```
**Explanation**: Five agent lifecycle states.

```python
class MigrationStrategy(Enum):
    """Strategy for agent migration."""
    LOAD_BALANCED = "load_balanced"  # Migrate to least loaded
    PROXIMITY = "proximity"           # Migrate to closest
    CAPABILITY = "capability"         # Migrate to most capable
    COST = "cost"                     # Migrate to cheapest
    INTELLIGENT = "intelligent"       # LLM decides
```
**Explanation**: Five migration strategies:
- **LOAD_BALANCED**: Choose environment with lowest load (CPU, memory, queue size)
- **PROXIMITY**: Choose geographically closest (minimize latency)
- **CAPABILITY**: Choose environment with best resources (GPU, special hardware)
- **COST**: Choose cheapest environment (cloud cost optimization)
- **INTELLIGENT**: Use LLM to analyze requirements and choose best environment

---

### Lines 36-92: Dataclasses

```python
@dataclass
class Environment:
    """Execution environment for mobile agents."""
    id: str
    name: str
    capabilities: List[str]
    load: float = 0.0  # 0.0 to 1.0
    cost_per_hour: float = 0.0
    location: str = "unknown"
    active_agents: List[str] = field(default_factory=list)
```
**Explanation**: Represents an execution environment:
- **capabilities**: What this environment can do (e.g., ["gpu", "high_memory", "python3.11"])
- **load**: Current utilization (0.0 = idle, 1.0 = maxed out)
- **cost_per_hour**: For cloud environments (e.g., $0.05/hour)
- **location**: Geographic location (e.g., "us-east-1", "europe-west")
- **active_agents**: List of agent IDs currently running

```python
@dataclass
class AgentTask:
    """Task for mobile agent."""
    id: str
    code: Callable
    data: Dict[str, Any]
    requirements: List[str] = field(default_factory=list)
```
**Explanation**: Task agent will execute:
- **code**: Actual function to run
- **data**: Input data
- **requirements**: Required capabilities (e.g., ["gpu", "tensorflow"])

```python
@dataclass
class MigrationDecision:
    """Decision about agent migration."""
    should_migrate: bool
    target_environment: Optional[str]
    reasoning: str
    strategy: MigrationStrategy
    confidence: float
```
**Explanation**: Migration decision made by system or LLM:
- **should_migrate**: Yes/no decision
- **target_environment**: Destination environment ID
- **reasoning**: Why this decision was made
- **strategy**: Which strategy was used
- **confidence**: 0.0-1.0 confidence in decision

```python
@dataclass
class MigrationRecord:
    """Record of agent migration."""
    agent_id: str
    from_environment: str
    to_environment: str
    timestamp: datetime = field(default_factory=datetime.now)
    state_size_bytes: int = 0
    migration_time_ms: float = 0.0
    success: bool = True
```
**Explanation**: Historical record of migration event. Used for analysis and optimization.

---

### Lines 94-110: TypedDict State

```python
class MobileAgentState(TypedDict):
    """State for mobile agent workflow."""
    agent_id: str
    current_environment: str
    task: AgentTask
    agent_state: Dict[str, Any]
    serialized_state: Optional[str]
    migration_decision: Optional[MigrationDecision]
    target_environment: Optional[str]
    status: AgentStatus
    execution_result: Any
    insights: List[str]
```
**Explanation**: Workflow state tracking agent identity, location, state, and migration decisions.

---

### Lines 112-160: MobileAgent Initialization

```python
class MobileAgent:
    """
    Mobile Agent with LangGraph workflow integration.
    
    Features:
    - Agent migration between environments
    - State serialization and transfer
    - Intelligent routing decisions
    - Load balancing
    - Capability-based placement
    - Cost optimization
    - Proximity awareness
    - Migration history tracking
    """
```
**Explanation**: Main mobile agent class with intelligent migration.

```python
def __init__(
    self,
    agent_id: str,
    initial_environment: str,
    model_name: str = "gpt-4",
    temperature: float = 0.5
):
    self.agent_id = agent_id
    self.current_environment = initial_environment
    self.llm = ChatOpenAI(model=model_name, temperature=temperature)
    
    # Agent state
    self.state: Dict[str, Any] = {}
    self.status = AgentStatus.IDLE
    
    # Migration history
    self.migration_history: List[MigrationRecord] = []
    
    # Build workflow
    self.workflow = self._build_workflow()
    
    # Statistics
    self.stats = {
        "total_migrations": 0,
        "successful_migrations": 0,
        "failed_migrations": 0,
        "total_execution_time_ms": 0.0
    }
```
**Explanation**: Initialize agent with ID, starting environment, LLM for decisions, state, and tracking.

---

### Lines 162-180: Workflow Building

```python
def _build_workflow(self) -> StateGraph:
    """Build LangGraph workflow."""
    workflow = StateGraph(MobileAgentState)
    
    workflow.add_node("analyze_requirements", self._analyze_requirements_node)
    workflow.add_node("decide_migration", self._decide_migration_node)
    workflow.add_node("serialize_state", self._serialize_state_node)
    workflow.add_node("migrate", self._migrate_node)
    workflow.add_node("execute_task", self._execute_task_node)
```
**Explanation**: Create 5-node workflow:
1. **Analyze requirements**: Check what task needs
2. **Decide migration**: Determine if/where to migrate
3. **Serialize state**: Package agent state for transfer
4. **Migrate**: Move agent to new environment
5. **Execute task**: Run the actual task

```python
    workflow.set_entry_point("analyze_requirements")
    workflow.add_edge("analyze_requirements", "decide_migration")
    workflow.add_edge("decide_migration", "serialize_state")
    workflow.add_edge("serialize_state", "migrate")
    workflow.add_edge("migrate", "execute_task")
    workflow.add_edge("execute_task", END)
    
    return workflow.compile()
```
**Explanation**: Linear flow through migration and execution.

---

### Lines 182-204: Analyze Requirements Node

```python
def _analyze_requirements_node(self, state: MobileAgentState) -> MobileAgentState:
    """Analyze task requirements."""
    task = state["task"]
    
    state["insights"] = []
    state["insights"].append(f"Analyzing requirements for task {task.id}")
    
    if task.requirements:
        state["insights"].append(f"Task requires: {', '.join(task.requirements)}")
    else:
        state["insights"].append("Task has no specific requirements")
    
    return state
```
**Explanation**: Extract and document task requirements. This informs migration decision.

---

### Lines 206-312: Decide Migration Node (LLM-Powered)

```python
def _decide_migration_node(
    self,
    state: MobileAgentState,
    environments: Dict[str, Environment],
    strategy: MigrationStrategy = MigrationStrategy.INTELLIGENT
) -> MobileAgentState:
    """Decide whether and where to migrate."""
    current_env_id = state["current_environment"]
    task = state["task"]
    current_env = environments.get(current_env_id)
```
**Explanation**: Extract current environment and task information.

```python
    if strategy == MigrationStrategy.LOAD_BALANCED:
        # Choose least loaded environment
        candidates = [(env_id, env) for env_id, env in environments.items()]
        candidates.sort(key=lambda x: x[1].load)
        
        if candidates and candidates[0][1].load < current_env.load:
            state["migration_decision"] = MigrationDecision(
                should_migrate=True,
                target_environment=candidates[0][0],
                reasoning=f"Target has lower load ({candidates[0][1].load:.2f} vs {current_env.load:.2f})",
                strategy=strategy,
                confidence=0.9
            )
        else:
            state["migration_decision"] = MigrationDecision(
                should_migrate=False,
                target_environment=None,
                reasoning="Current environment has best load",
                strategy=strategy,
                confidence=0.9
            )
```
**Explanation**: **LOAD_BALANCED** strategy - choose environment with lowest load. Migrate only if better option exists.

```python
    elif strategy == MigrationStrategy.CAPABILITY:
        # Choose environment with required capabilities
        suitable = []
        for env_id, env in environments.items():
            if all(req in env.capabilities for req in task.requirements):
                suitable.append((env_id, env))
        
        if suitable:
            # Prefer environment with most capabilities
            suitable.sort(key=lambda x: len(x[1].capabilities), reverse=True)
            
            if suitable[0][0] != current_env_id:
                state["migration_decision"] = MigrationDecision(
                    should_migrate=True,
                    target_environment=suitable[0][0],
                    reasoning=f"Target has required capabilities: {suitable[0][1].capabilities}",
                    strategy=strategy,
                    confidence=0.95
                )
            else:
                state["migration_decision"] = MigrationDecision(
                    should_migrate=False,
                    target_environment=None,
                    reasoning="Current environment has required capabilities",
                    strategy=strategy,
                    confidence=0.95
                )
        else:
            state["migration_decision"] = MigrationDecision(
                should_migrate=False,
                target_environment=None,
                reasoning="No suitable environments found",
                strategy=strategy,
                confidence=0.5
            )
```
**Explanation**: **CAPABILITY** strategy - find environments that meet task requirements. Choose one with most capabilities.

```python
    elif strategy == MigrationStrategy.INTELLIGENT:
        # Use LLM to decide
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are an expert in distributed systems and agent placement optimization."),
            ("user", """Analyze this mobile agent migration scenario:

Agent ID: {agent_id}
Current Environment: {current_env}
  - Capabilities: {current_capabilities}
  - Load: {current_load:.2f}
  - Cost: ${current_cost:.2f}/hour

Task Requirements: {requirements}

Available Environments:
{environments}

Provide migration decision as JSON with:
- should_migrate: true/false
- target_environment: ID of target (or null)
- reasoning: Detailed explanation
- confidence: 0.0-1.0 confidence score

Consider: capabilities, load, cost, and migration overhead.""")
        ])
        
        # Format environments
        env_list = []
        for env_id, env in environments.items():
            if env_id != current_env_id:
                env_list.append(
                    f"  - {env_id}: {env.name}\n"
                    f"    Capabilities: {env.capabilities}\n"
                    f"    Load: {env.load:.2f}\n"
                    f"    Cost: ${env.cost_per_hour:.2f}/hour"
                )
```
**Explanation**: **INTELLIGENT** strategy - prepare comprehensive context for LLM.

```python
        chain = prompt | self.llm
        response = chain.invoke({
            "agent_id": state["agent_id"],
            "current_env": current_env.name,
            "current_capabilities": current_env.capabilities,
            "current_load": current_env.load,
            "current_cost": current_env.cost_per_hour,
            "requirements": task.requirements,
            "environments": "\n".join(env_list)
        })
```
**Explanation**: Invoke LLM with full context about current and available environments.

```python
        try:
            decision_data = json.loads(response.content)
            
            state["migration_decision"] = MigrationDecision(
                should_migrate=decision_data.get("should_migrate", False),
                target_environment=decision_data.get("target_environment"),
                reasoning=decision_data.get("reasoning", "LLM decision"),
                strategy=strategy,
                confidence=decision_data.get("confidence", 0.5)
            )
        
        except Exception as e:
            # Fallback to staying
            state["migration_decision"] = MigrationDecision(
                should_migrate=False,
                target_environment=None,
                reasoning=f"LLM decision failed: {str(e)}",
                strategy=strategy,
                confidence=0.0
            )
```
**Explanation**: Parse LLM response. Fallback to staying if parsing fails.

```python
    state["target_environment"] = state["migration_decision"].target_environment
    return state
```

---

### Lines 314-355: Serialize State Node

```python
def _serialize_state_node(self, state: MobileAgentState) -> MobileAgentState:
    """Serialize agent state for migration."""
    decision = state["migration_decision"]
    
    if not decision or not decision.should_migrate:
        state["serialized_state"] = None
        state["insights"].append("No migration needed, skipping serialization")
        return state
```
**Explanation**: Skip serialization if not migrating.

```python
    try:
        # Serialize agent state
        agent_state = state["agent_state"]
        serialized = pickle.dumps(agent_state)
        encoded = base64.b64encode(serialized).decode('utf-8')
        
        state["serialized_state"] = encoded
        state["insights"].append(f"State serialized: {len(encoded)} bytes")
    
    except Exception as e:
        state["insights"].append(f"Serialization failed: {str(e)}")
        state["serialized_state"] = None
        # Cancel migration
        state["migration_decision"].should_migrate = False
    
    return state
```
**Explanation**: Serialize state using pickle, encode as base64 string for transfer. If serialization fails, cancel migration.

**Why pickle + base64?**
- Pickle: Python object serialization (preserves types, nested structures)
- Base64: Encode binary as text (safe for JSON, network transfer)

---

### Lines 357-420: Migrate Node

```python
def _migrate_node(
    self,
    state: MobileAgentState,
    environments: Dict[str, Environment]
) -> MobileAgentState:
    """Migrate agent to new environment."""
    decision = state["migration_decision"]
    
    if not decision or not decision.should_migrate:
        state["insights"].append("Staying in current environment")
        return state
```
**Explanation**: Skip migration if decision says stay.

```python
    target_env_id = decision.target_environment
    current_env_id = state["current_environment"]
    
    if target_env_id not in environments:
        state["insights"].append(f"Target environment {target_env_id} not found")
        return state
```
**Explanation**: Validate target environment exists.

```python
    try:
        start_time = datetime.now()
        
        # Update environment tracking
        current_env = environments[current_env_id]
        target_env = environments[target_env_id]
        
        # Remove from current
        if state["agent_id"] in current_env.active_agents:
            current_env.active_agents.remove(state["agent_id"])
        
        # Add to target
        target_env.active_agents.append(state["agent_id"])
        
        # Update state
        state["current_environment"] = target_env_id
        state["status"] = AgentStatus.IDLE
        
        # Deserialize state in new environment
        if state["serialized_state"]:
            decoded = base64.b64decode(state["serialized_state"])
            deserialized_state = pickle.loads(decoded)
            state["agent_state"] = deserialized_state
```
**Explanation**: Perform migration:
1. Remove agent from current environment's active list
2. Add agent to target environment's active list
3. Update agent's current_environment
4. Deserialize state in new environment

```python
        # Record migration
        end_time = datetime.now()
        migration_time = (end_time - start_time).total_seconds() * 1000
        
        record = MigrationRecord(
            agent_id=state["agent_id"],
            from_environment=current_env_id,
            to_environment=target_env_id,
            state_size_bytes=len(state["serialized_state"]) if state["serialized_state"] else 0,
            migration_time_ms=migration_time,
            success=True
        )
        
        self.migration_history.append(record)
        self.stats["total_migrations"] += 1
        self.stats["successful_migrations"] += 1
        
        state["insights"].append(
            f"Migrated from {current_env.name} to {target_env.name} in {migration_time:.2f}ms"
        )
    
    except Exception as e:
        state["insights"].append(f"Migration failed: {str(e)}")
        self.stats["failed_migrations"] += 1
    
    return state
```
**Explanation**: Record migration metrics, update statistics, handle failures.

---

### Lines 422-457: Execute Task Node

```python
def _execute_task_node(self, state: MobileAgentState) -> MobileAgentState:
    """Execute agent task in current environment."""
    task = state["task"]
    
    state["status"] = AgentStatus.EXECUTING
    
    try:
        start_time = datetime.now()
        
        # Execute task code
        result = task.code(task.data)
        
        end_time = datetime.now()
        execution_time = (end_time - start_time).total_seconds() * 1000
        
        state["execution_result"] = result
        state["status"] = AgentStatus.IDLE
        
        self.stats["total_execution_time_ms"] += execution_time
        
        state["insights"].append(f"Task executed in {execution_time:.2f}ms")
    
    except Exception as e:
        state["execution_result"] = {"error": str(e)}
        state["status"] = AgentStatus.IDLE
        state["insights"].append(f"Execution failed: {str(e)}")
    
    return state
```
**Explanation**: Execute task code with data, measure execution time, handle errors.

---

### Lines 482-640: Demo Code

**Scenario 1: Setup Environments**
```python
# Create environments
environments = {
    "env1": Environment(
        id="env1",
        name="Standard Compute",
        capabilities=["python", "basic"],
        load=0.3,
        cost_per_hour=0.05,
        location="us-east-1"
    ),
    "env2": Environment(
        id="env2",
        name="GPU Compute",
        capabilities=["python", "gpu", "tensorflow"],
        load=0.6,
        cost_per_hour=0.50,
        location="us-west-2"
    ),
    "env3": Environment(
        id="env3",
        name="High Memory",
        capabilities=["python", "high_memory"],
        load=0.2,
        cost_per_hour=0.15,
        location="europe-west"
    )
}
```
**Explanation**: Define three diverse environments with different capabilities, loads, costs, and locations.

**Scenario 2: Load Balanced Migration**
```python
agent1 = pattern.create_agent("agent1", "env1")

def simple_task(data: Dict) -> Dict:
    return {"result": data.get("value", 0) * 2}

task1 = AgentTask(
    id="task1",
    code=simple_task,
    data={"value": 10},
    requirements=[]
)

result1 = pattern.execute_with_migration(
    "agent1",
    task1,
    strategy=MigrationStrategy.LOAD_BALANCED
)
```
**Explanation**: Execute task with load balancing. Agent migrates from env1 (load=0.3) to env3 (load=0.2) since it's less loaded.

**Scenario 3: Capability-Based Migration**
```python
agent2 = pattern.create_agent("agent2", "env1")

def gpu_task(data: Dict) -> Dict:
    # Simulated GPU computation
    return {"processed": True, "gpu_accelerated": True}

task2 = AgentTask(
    id="task2",
    code=gpu_task,
    data={"matrix": "large"},
    requirements=["gpu", "tensorflow"]
)

result2 = pattern.execute_with_migration(
    "agent2",
    task2,
    strategy=MigrationStrategy.CAPABILITY
)
```
**Explanation**: Task requires GPU. Agent migrates from env1 (no GPU) to env2 (has GPU + TensorFlow).

**Scenario 4: Intelligent LLM-Based Migration**
```python
agent3 = pattern.create_agent("agent3", "env2")

def memory_intensive_task(data: Dict) -> Dict:
    return {"memory_used": "high", "completed": True}

task3 = AgentTask(
    id="task3",
    code=memory_intensive_task,
    data={"large_dataset": True},
    requirements=["high_memory"]
)

result3 = pattern.execute_with_migration(
    "agent3",
    task3,
    strategy=MigrationStrategy.INTELLIGENT
)
```
**Explanation**: LLM analyzes:
- Current: env2 (GPU, expensive $0.50/hour, high load 0.6)
- Task needs: high memory
- env3 has high_memory, lower cost ($0.15/hour), lower load (0.2)
- **Decision**: Migrate to env3 (better match, cheaper, less loaded)

---

## Migration Strategy Comparison

| Strategy | Decision Basis | Use Case |
|----------|----------------|----------|
| **LOAD_BALANCED** | Current load | Distribute work evenly |
| **PROXIMITY** | Geographic location | Minimize network latency |
| **CAPABILITY** | Required features | Match task to hardware |
| **COST** | Price per hour | Optimize cloud spending |
| **INTELLIGENT** | LLM analysis | Complex multi-factor decisions |

## Key Design Patterns

1. **Strategy Pattern**: Different migration strategies
2. **State Pattern**: Agent status management
3. **Memento Pattern**: State serialization for migration
4. **Proxy Pattern**: Agent acts as proxy in remote environment
5. **Observer Pattern**: Migration history tracking

## Performance Considerations

- **Serialization**: O(state_size) - pickle is fast but grows with state
- **Migration**: O(network_latency + deserialization) - typically 10-100ms
- **Decision (Rule-Based)**: O(environments) - scan all options
- **Decision (LLM)**: O(LLM) - ~1-2 seconds
- **Execution**: O(task_complexity) - depends on task

**Best Practices**:
- Minimize agent state size (only essentials)
- Use compression for large states (gzip before base64)
- Batch migrate multiple agents to same destination
- Cache LLM decisions for similar scenarios
- Consider migration cost vs execution time savings
- Use load balancing for homogeneous tasks
- Use capability matching for specialized tasks

**When to Migrate**:
- Migration time << execution time savings
- Task requires unavailable capabilities
- Current environment overloaded
- Cost savings justify overhead

## Extension Points

1. Add checkpointing during long-running tasks
2. Implement secure migration with encryption
3. Add fault tolerance (retry, rollback)
4. Support partial migration (leave state, move code)
5. Add network-aware routing (bandwidth, latency)
6. Implement agent cloning for parallel execution
7. Add environment auto-scaling based on agent demand
8. Support heterogeneous code (not just Python)
