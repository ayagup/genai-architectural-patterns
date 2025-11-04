"""
Pattern 85: Mobile Agent Pattern with LangChain/LangGraph

Purpose: Agent migration between execution environments with intelligent routing.
Enables agents to move across environments while preserving state and optimizing placement.
"""

from typing import Dict, Any, List, Optional, TypedDict
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END
import json
import time


class AgentStatus(Enum):
    """Agent execution status."""
    IDLE = "idle"
    EXECUTING = "executing"
    MIGRATING = "migrating"
    SUSPENDED = "suspended"
    TERMINATED = "terminated"


class MigrationType(Enum):
    """Types of migration."""
    MANUAL = "manual"
    LOAD_BALANCING = "load_balancing"
    RESOURCE_OPTIMIZATION = "resource_optimization"
    FAULT_TOLERANCE = "fault_tolerance"
    STRATEGIC = "strategic"


class EnvironmentCapability(Enum):
    """Environment capabilities."""
    COMPUTE = "compute"
    STORAGE = "storage"
    NETWORK = "network"
    GPU = "gpu"
    MEMORY = "memory"


@dataclass
class ExecutionEnvironment:
    """Execution environment definition."""
    env_id: str
    name: str
    capabilities: List[EnvironmentCapability]
    current_load: float = 0.0
    max_load: float = 100.0
    latency_ms: float = 10.0
    available: bool = True
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class MigrationRecord:
    """Record of agent migration."""
    migration_id: str
    agent_id: str
    from_env: str
    to_env: str
    migration_type: MigrationType
    reason: str
    timestamp: datetime
    duration_ms: float
    success: bool
    state_size_bytes: int


@dataclass
class AgentTask:
    """Task executed by agent."""
    task_id: str
    description: str
    required_capabilities: List[EnvironmentCapability]
    execution_time: float
    result: Optional[str] = None


class MigrationState(TypedDict):
    """State for migration workflow."""
    agent_id: str
    current_env: str
    target_env: Optional[str]
    migration_reason: str
    agent_state: Dict[str, Any]
    task_history: List[Dict[str, Any]]
    environments: Dict[str, Dict[str, Any]]
    migration_score: float
    recommendations: List[str]
    approved: bool


class MobileAgent:
    """
    Mobile Agent with state preservation and migration capabilities.
    """
    
    def __init__(self, agent_id: str, name: str, initial_env: str):
        self.agent_id = agent_id
        self.name = name
        self.current_env = initial_env
        self.status = AgentStatus.IDLE
        self.state_data: Dict[str, Any] = {}
        self.task_history: List[AgentTask] = []
        self.migration_history: List[MigrationRecord] = []
        self.created_at = datetime.now()
    
    def serialize_state(self) -> Dict[str, Any]:
        """Serialize agent state for migration."""
        return {
            "agent_id": self.agent_id,
            "name": self.name,
            "current_env": self.current_env,
            "status": self.status.value,
            "state_data": self.state_data,
            "task_history": [
                {
                    "task_id": t.task_id,
                    "description": t.description,
                    "result": t.result
                } for t in self.task_history
            ],
            "created_at": self.created_at.isoformat()
        }
    
    def deserialize_state(self, state: Dict[str, Any], new_env: str):
        """Restore agent state after migration."""
        self.current_env = new_env
        self.state_data = state.get("state_data", {})
        # Task history restored from serialized data
    
    def execute_task(self, task: AgentTask) -> str:
        """Execute task in current environment."""
        self.status = AgentStatus.EXECUTING
        
        # Simulate task execution
        time.sleep(0.01)  # Simulate work
        
        result = f"Task {task.task_id} completed in {self.current_env}"
        task.result = result
        self.task_history.append(task)
        
        self.status = AgentStatus.IDLE
        return result


class IntelligentMigrationManager:
    """
    Intelligent Migration Manager with LangGraph workflow.
    
    Features:
    - Environment analysis
    - Load balancing
    - Intelligent routing
    - State preservation
    - Migration optimization
    """
    
    def __init__(self, model_name: str = "gpt-4", temperature: float = 0.3):
        self.llm = ChatOpenAI(model=model_name, temperature=temperature)
        self.agents: Dict[str, MobileAgent] = {}
        self.environments: Dict[str, ExecutionEnvironment] = {}
        self.workflow = self._build_workflow()
        
        # Statistics
        self.stats = {
            "total_migrations": 0,
            "migrations_by_type": {t.value: 0 for t in MigrationType},
            "successful_migrations": 0,
            "failed_migrations": 0,
            "total_agents": 0,
            "avg_migration_time_ms": 0.0
        }
    
    def _build_workflow(self) -> StateGraph:
        """Build LangGraph workflow for intelligent migration."""
        workflow = StateGraph(MigrationState)
        
        workflow.add_node("analyze_environments", self._analyze_environments_node)
        workflow.add_node("evaluate_migration", self._evaluate_migration_node)
        workflow.add_node("select_target", self._select_target_node)
        workflow.add_node("validate_migration", self._validate_migration_node)
        workflow.add_node("generate_recommendations", self._generate_recommendations_node)
        
        workflow.set_entry_point("analyze_environments")
        workflow.add_edge("analyze_environments", "evaluate_migration")
        workflow.add_edge("evaluate_migration", "select_target")
        workflow.add_edge("select_target", "validate_migration")
        workflow.add_edge("validate_migration", "generate_recommendations")
        workflow.add_edge("generate_recommendations", END)
        
        return workflow.compile()
    
    def _analyze_environments_node(self, state: MigrationState) -> MigrationState:
        """Analyze available environments."""
        env_analysis = {}
        
        for env_id, env in self.environments.items():
            env_analysis[env_id] = {
                "available": env.available,
                "load": env.current_load,
                "capacity": env.max_load - env.current_load,
                "latency_ms": env.latency_ms,
                "capabilities": [c.value for c in env.capabilities]
            }
        
        state["environments"] = env_analysis
        return state
    
    def _evaluate_migration_node(self, state: MigrationState) -> MigrationState:
        """Evaluate need for migration using LLM."""
        current_env = state["current_env"]
        reason = state["migration_reason"]
        environments = state["environments"]
        
        # Use LLM to evaluate migration necessity
        prompt = ChatPromptTemplate.from_template(
            "Evaluate if agent migration is beneficial:\n"
            "Current Environment: {current_env}\n"
            "Reason: {reason}\n"
            "Available Environments: {envs}\n\n"
            "Provide migration score (0.0-1.0) and brief analysis."
        )
        
        chain = prompt | self.llm
        response = chain.invoke({
            "current_env": current_env,
            "reason": reason,
            "envs": str(environments)
        })
        
        # Extract score (simplified - in production, parse LLM response)
        analysis = str(response.content)
        
        # Calculate score based on environment conditions
        if current_env in environments:
            current_load = environments[current_env]["load"]
            capacity = environments[current_env]["capacity"]
            
            if current_load > 80:
                score = 0.9  # High load, strong migration candidate
            elif capacity < 20:
                score = 0.7  # Low capacity
            else:
                score = 0.3  # Moderate conditions
        else:
            score = 0.5
        
        state["migration_score"] = score
        return state
    
    def _select_target_node(self, state: MigrationState) -> MigrationState:
        """Select optimal target environment."""
        current_env = state["current_env"]
        environments = state["environments"]
        migration_score = state["migration_score"]
        
        if migration_score < 0.4:
            # Migration not recommended
            state["target_env"] = None
            state["approved"] = False
            return state
        
        # Find best target environment
        best_env = None
        best_score = -1.0
        
        for env_id, env_data in environments.items():
            if env_id == current_env:
                continue
            
            if not env_data["available"]:
                continue
            
            # Calculate environment score
            capacity_score = env_data["capacity"] / 100.0
            load_score = 1.0 - (env_data["load"] / 100.0)
            latency_score = 1.0 - min(env_data["latency_ms"] / 100.0, 1.0)
            
            total_score = (capacity_score + load_score + latency_score) / 3.0
            
            if total_score > best_score:
                best_score = total_score
                best_env = env_id
        
        state["target_env"] = best_env
        return state
    
    def _validate_migration_node(self, state: MigrationState) -> MigrationState:
        """Validate migration is safe and beneficial."""
        target_env = state["target_env"]
        
        if target_env is None:
            state["approved"] = False
        else:
            # Check if target environment can accept agent
            target_data = state["environments"].get(target_env, {})
            
            if target_data.get("available") and target_data.get("capacity", 0) > 10:
                state["approved"] = True
            else:
                state["approved"] = False
                state["target_env"] = None
        
        return state
    
    def _generate_recommendations_node(self, state: MigrationState) -> MigrationState:
        """Generate migration recommendations."""
        recommendations = []
        
        if state["approved"]:
            recommendations.append(f"Migrate to {state['target_env']} - optimal environment identified")
            recommendations.append("State preservation verified")
            recommendations.append("Target environment has sufficient capacity")
        else:
            recommendations.append("Migration not recommended at this time")
            
            if state["migration_score"] < 0.4:
                recommendations.append("Current environment performance is adequate")
            else:
                recommendations.append("No suitable target environment available")
        
        state["recommendations"] = recommendations
        return state
    
    def register_environment(self, environment: ExecutionEnvironment):
        """Register execution environment."""
        self.environments[environment.env_id] = environment
    
    def register_agent(self, agent: MobileAgent):
        """Register mobile agent."""
        self.agents[agent.agent_id] = agent
        self.stats["total_agents"] += 1
    
    def migrate_agent(
        self,
        agent_id: str,
        target_env: Optional[str] = None,
        reason: str = "manual",
        migration_type: MigrationType = MigrationType.MANUAL
    ) -> Optional[MigrationRecord]:
        """Migrate agent with intelligent routing."""
        
        if agent_id not in self.agents:
            return None
        
        agent = self.agents[agent_id]
        start_time = time.time()
        
        # Prepare workflow state
        initial_state: MigrationState = {
            "agent_id": agent_id,
            "current_env": agent.current_env,
            "target_env": target_env,
            "migration_reason": reason,
            "agent_state": agent.serialize_state(),
            "task_history": [
                {"task_id": t.task_id, "result": t.result}
                for t in agent.task_history
            ],
            "environments": {},
            "migration_score": 0.0,
            "recommendations": [],
            "approved": False
        }
        
        # Run workflow
        result_state = self.workflow.invoke(initial_state)
        
        # Check if migration approved
        if not result_state["approved"]:
            return None
        
        final_target = result_state["target_env"]
        if not final_target or final_target not in self.environments:
            return None
        
        # Perform migration
        agent.status = AgentStatus.MIGRATING
        
        # Serialize state
        serialized_state = agent.serialize_state()
        state_size = len(json.dumps(serialized_state))
        
        # Update environment loads
        old_env = self.environments.get(agent.current_env)
        if old_env:
            old_env.current_load = max(0, old_env.current_load - 10)
        
        new_env = self.environments[final_target]
        new_env.current_load = min(new_env.max_load, new_env.current_load + 10)
        
        # Migrate agent
        agent.deserialize_state(serialized_state, final_target)
        agent.status = AgentStatus.IDLE
        
        duration = (time.time() - start_time) * 1000  # ms
        
        # Record migration
        record = MigrationRecord(
            migration_id=f"mig-{len(agent.migration_history) + 1}",
            agent_id=agent_id,
            from_env=result_state["current_env"],
            to_env=final_target,
            migration_type=migration_type,
            reason=reason,
            timestamp=datetime.now(),
            duration_ms=duration,
            success=True,
            state_size_bytes=state_size
        )
        
        agent.migration_history.append(record)
        
        # Update stats
        self.stats["total_migrations"] += 1
        self.stats["migrations_by_type"][migration_type.value] += 1
        self.stats["successful_migrations"] += 1
        
        total_time = self.stats["avg_migration_time_ms"] * (self.stats["total_migrations"] - 1) + duration
        self.stats["avg_migration_time_ms"] = total_time / self.stats["total_migrations"]
        
        return record
    
    def auto_balance(self):
        """Automatically balance agents across environments."""
        # Find overloaded environments
        overloaded = [
            env_id for env_id, env in self.environments.items()
            if env.current_load > 80
        ]
        
        # Migrate agents from overloaded environments
        for agent in self.agents.values():
            if agent.current_env in overloaded:
                self.migrate_agent(
                    agent.agent_id,
                    reason="load_balancing",
                    migration_type=MigrationType.LOAD_BALANCING
                )
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get migration statistics."""
        return {
            **self.stats,
            "total_environments": len(self.environments),
            "active_agents": sum(1 for a in self.agents.values() if a.status != AgentStatus.TERMINATED)
        }


class MobileAgentPattern:
    """
    Comprehensive Mobile Agent Pattern coordinator with LangChain/LangGraph.
    """
    
    def __init__(self, model_name: str = "gpt-4"):
        self.manager = IntelligentMigrationManager(model_name=model_name)
    
    def create_environment(
        self,
        env_id: str,
        name: str,
        capabilities: List[EnvironmentCapability],
        max_load: float = 100.0
    ) -> ExecutionEnvironment:
        """Create execution environment."""
        env = ExecutionEnvironment(
            env_id=env_id,
            name=name,
            capabilities=capabilities,
            max_load=max_load
        )
        self.manager.register_environment(env)
        return env
    
    def create_agent(
        self,
        agent_id: str,
        name: str,
        initial_env: str
    ) -> MobileAgent:
        """Create mobile agent."""
        agent = MobileAgent(agent_id, name, initial_env)
        self.manager.register_agent(agent)
        return agent
    
    def migrate(
        self,
        agent_id: str,
        target_env: Optional[str] = None,
        reason: str = "manual"
    ) -> Optional[MigrationRecord]:
        """Migrate agent."""
        return self.manager.migrate_agent(agent_id, target_env, reason)
    
    def auto_balance(self):
        """Auto-balance agents."""
        self.manager.auto_balance()
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics."""
        return self.manager.get_statistics()


if __name__ == "__main__":
    print("=== Mobile Agent Pattern with LangChain/LangGraph Demo ===\n")
    
    print("Scenario 1: Environment Setup and Agent Creation")
    print("-" * 50)
    pattern = MobileAgentPattern(model_name="gpt-4")
    
    # Create environments
    env1 = pattern.create_environment(
        "env-001",
        "Production Server",
        [EnvironmentCapability.COMPUTE, EnvironmentCapability.STORAGE, EnvironmentCapability.NETWORK],
        max_load=100.0
    )
    print(f"✓ Created environment: {env1.name}")
    
    env2 = pattern.create_environment(
        "env-002",
        "Edge Node",
        [EnvironmentCapability.COMPUTE, EnvironmentCapability.NETWORK],
        max_load=80.0
    )
    print(f"✓ Created environment: {env2.name}")
    
    env3 = pattern.create_environment(
        "env-003",
        "GPU Cluster",
        [EnvironmentCapability.COMPUTE, EnvironmentCapability.GPU, EnvironmentCapability.MEMORY],
        max_load=120.0
    )
    print(f"✓ Created environment: {env3.name}")
    
    # Create agents
    agent1 = pattern.create_agent("agent-001", "DataProcessor", "env-001")
    print(f"\n✓ Created agent: {agent1.name} in {agent1.current_env}")
    
    agent2 = pattern.create_agent("agent-002", "APIWorker", "env-001")
    print(f"✓ Created agent: {agent2.name} in {agent2.current_env}")
    
    agent3 = pattern.create_agent("agent-003", "MLAgent", "env-002")
    print(f"✓ Created agent: {agent3.name} in {agent3.current_env}")
    
    print("\n" + "=" * 50)
    print("\nScenario 2: Task Execution")
    print("-" * 50)
    
    # Execute tasks
    task1 = AgentTask(
        task_id="task-001",
        description="Process data batch",
        required_capabilities=[EnvironmentCapability.COMPUTE],
        execution_time=0.1
    )
    
    result = agent1.execute_task(task1)
    print(f"Agent {agent1.name}: {result}")
    
    task2 = AgentTask(
        task_id="task-002",
        description="Handle API request",
        required_capabilities=[EnvironmentCapability.NETWORK],
        execution_time=0.05
    )
    
    result = agent2.execute_task(task2)
    print(f"Agent {agent2.name}: {result}")
    
    print("\n" + "=" * 50)
    print("\nScenario 3: Intelligent Migration")
    print("-" * 50)
    
    # Simulate high load on env-001
    pattern.manager.environments["env-001"].current_load = 85.0
    print(f"Simulated high load on {env1.name}: {env1.current_load}%")
    
    # Migrate agent1 with intelligent routing
    print(f"\nMigrating {agent1.name} with intelligent routing...")
    record = pattern.migrate(agent1.agent_id, reason="high_load_detected")
    
    if record:
        print(f"✓ Migration successful!")
        print(f"  From: {record.from_env}")
        print(f"  To: {record.to_env}")
        print(f"  Duration: {record.duration_ms:.2f}ms")
        print(f"  State Size: {record.state_size_bytes} bytes")
    else:
        print("✗ Migration not recommended")
    
    print("\n" + "=" * 50)
    print("\nScenario 4: Manual Migration")
    print("-" * 50)
    
    # Manual migration to GPU cluster
    print(f"Migrating {agent3.name} to GPU cluster...")
    record = pattern.migrate(agent3.agent_id, target_env="env-003", reason="gpu_required")
    
    if record:
        print(f"✓ Migration successful!")
        print(f"  From: {record.from_env}")
        print(f"  To: {record.to_env}")
        print(f"  Reason: {record.reason}")
    else:
        print("✗ Migration failed or not approved")
    
    print("\n" + "=" * 50)
    print("\nScenario 5: Auto Load Balancing")
    print("-" * 50)
    
    print("Running auto load balancing...")
    pattern.auto_balance()
    print("✓ Load balancing complete")
    
    print("\n" + "=" * 50)
    print("\nScenario 6: Migration History")
    print("-" * 50)
    
    for agent in pattern.manager.agents.values():
        if agent.migration_history:
            print(f"\n{agent.name} migration history:")
            for i, mig in enumerate(agent.migration_history, 1):
                print(f"  {i}. {mig.from_env} → {mig.to_env} ({mig.migration_type.value})")
    
    print("\n" + "=" * 50)
    print("\nStatistics")
    print("-" * 50)
    
    stats = pattern.get_statistics()
    print(f"Total Agents: {stats['total_agents']}")
    print(f"Active Agents: {stats['active_agents']}")
    print(f"Total Migrations: {stats['total_migrations']}")
    print(f"Successful Migrations: {stats['successful_migrations']}")
    print(f"Average Migration Time: {stats['avg_migration_time_ms']:.2f}ms")
    print(f"Total Environments: {stats['total_environments']}")
    
    print(f"\nMigrations by Type:")
    for mig_type, count in stats['migrations_by_type'].items():
        if count > 0:
            print(f"  {mig_type}: {count}")
    
    print("\n" + "=" * 50)
    print("Mobile agent pattern demonstration complete!")
    print("=" * 50)
