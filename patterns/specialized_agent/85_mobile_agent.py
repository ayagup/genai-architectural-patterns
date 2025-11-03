"""
Pattern 85: Mobile Agent - Agent that can migrate between execution environments
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from langchain_openai import ChatOpenAI
import json


class AgentState(Enum):
    """Agent lifecycle states."""
    IDLE = "idle"
    EXECUTING = "executing"
    MIGRATING = "migrating"
    SUSPENDED = "suspended"


@dataclass
class ExecutionEnvironment:
    """Execution environment definition."""
    name: str
    capabilities: List[str]
    load: int = 0
    max_load: int = 100


@dataclass
class MigrationRecord:
    """Record of agent migration."""
    from_env: str
    to_env: str
    reason: str
    timestamp: datetime = field(default_factory=datetime.now)
    success: bool = True


class MobileAgent:
    """
    Mobile Agent - Can migrate between environments while preserving state.
    
    Features:
    - State serialization
    - Environment migration
    - State preservation
    - Migration history
    - Load balancing awareness
    """
    
    def __init__(self, name: str, initial_env: str):
        self.name = name
        self.llm = ChatOpenAI(model="gpt-4", temperature=0.7)
        self.current_env = initial_env
        self.state = AgentState.IDLE
        self.data: Dict[str, Any] = {}
        self.migration_history: List[MigrationRecord] = []
        self.task_results: List[str] = []
    
    def serialize_state(self) -> str:
        """Serialize agent state for migration."""
        state_dict = {
            "name": self.name,
            "current_env": self.current_env,
            "state": self.state.value,
            "data": self.data,
            "task_results": self.task_results
        }
        return json.dumps(state_dict)
    
    @classmethod
    def deserialize_state(cls, state_str: str, new_env: str) -> 'MobileAgent':
        """Deserialize agent state after migration."""
        state_dict = json.loads(state_str)
        agent = cls(state_dict["name"], new_env)
        agent.data = state_dict["data"]
        agent.task_results = state_dict["task_results"]
        return agent
    
    def migrate(self, target_env: str, reason: str = "manual"):
        """Migrate agent to target environment."""
        if target_env == self.current_env:
            return
        
        print(f"  🚀 {self.name} migrating: {self.current_env} -> {target_env}")
        
        old_env = self.current_env
        self.state = AgentState.MIGRATING
        
        # Serialize state
        state = self.serialize_state()
        
        # Simulate migration
        self.current_env = target_env
        self.state = AgentState.IDLE
        
        # Record migration
        record = MigrationRecord(
            from_env=old_env,
            to_env=target_env,
            reason=reason
        )
        self.migration_history.append(record)
        
        print(f"  ✅ Migration complete")
    
    def execute_task(self, task: str) -> str:
        """Execute task in current environment."""
        self.state = AgentState.EXECUTING
        print(f"  {self.name} executing '{task}' in {self.current_env}")
        
        result = f"Task '{task}' completed in {self.current_env}"
        self.task_results.append(result)
        
        self.state = AgentState.IDLE
        return result
    
    def get_stats(self) -> Dict[str, Any]:
        """Get agent statistics."""
        return {
            "name": self.name,
            "current_env": self.current_env,
            "state": self.state.value,
            "migrations": len(self.migration_history),
            "tasks_completed": len(self.task_results)
        }


class MobileAgentPattern:
    """
    Mobile Agent Pattern - Manages mobile agents and environments.
    """
    
    def __init__(self):
        self.environments: Dict[str, ExecutionEnvironment] = {}
        self.agents: Dict[str, MobileAgent] = {}
        self.stats = {"total_migrations": 0, "total_tasks": 0}
    
    def register_environment(self, env: ExecutionEnvironment):
        """Register execution environment."""
        self.environments[env.name] = env
        print(f"✅ Registered environment: {env.name}")
    
    def register_agent(self, agent: MobileAgent):
        """Register mobile agent."""
        self.agents[agent.name] = agent
        print(f"✅ Registered agent: {agent.name}")
    
    def migrate_agent(self, agent_name: str, target_env: str, reason: str = "manual"):
        """Migrate agent to target environment."""
        if agent_name not in self.agents:
            print(f"❌ Agent {agent_name} not found")
            return
        
        if target_env not in self.environments:
            print(f"❌ Environment {target_env} not found")
            return
        
        agent = self.agents[agent_name]
        agent.migrate(target_env, reason)
        self.stats["total_migrations"] += 1
    
    def balance_load(self):
        """Migrate agents for load balancing."""
        print("\n⚖️  Balancing load across environments...")
        
        # Find overloaded and underloaded environments
        envs_by_load = sorted(
            self.environments.values(),
            key=lambda e: e.load
        )
        
        # Simple load balancing logic
        for agent in list(self.agents.values()):
            current_env = self.environments.get(agent.current_env)
            lightest_env = envs_by_load[0]
            
            if current_env and current_env.load > lightest_env.load + 20:
                self.migrate_agent(agent.name, lightest_env.name, "load_balancing")
                current_env.load -= 10
                lightest_env.load += 10
    
    def get_stats(self) -> Dict[str, Any]:
        """Get pattern statistics."""
        return {
            **self.stats,
            "total_agents": len(self.agents),
            "total_environments": len(self.environments)
        }


if __name__ == "__main__":
    print("=== Mobile Agent Pattern Demo ===\n")
    
    pattern = MobileAgentPattern()
    
    # Register environments
    pattern.register_environment(ExecutionEnvironment("Server-A", ["compute", "storage"], load=80))
    pattern.register_environment(ExecutionEnvironment("Server-B", ["compute"], load=30))
    pattern.register_environment(ExecutionEnvironment("Edge-1", ["sensors"], load=50))
    
    # Create and register mobile agents
    agent1 = MobileAgent("Worker-1", "Server-A")
    agent2 = MobileAgent("Worker-2", "Server-A")
    agent3 = MobileAgent("Sensor-Agent", "Edge-1")
    
    pattern.register_agent(agent1)
    pattern.register_agent(agent2)
    pattern.register_agent(agent3)
    
    print("\n--- Initial Tasks ---")
    agent1.execute_task("process_data")
    agent2.execute_task("analyze_results")
    
    print("\n--- Manual Migration ---")
    pattern.migrate_agent("Worker-1", "Server-B", "resource_optimization")
    
    print("\n--- Post-Migration Tasks ---")
    agent1.execute_task("continue_processing")
    
    print("\n--- Load Balancing ---")
    pattern.balance_load()
    
    print("\n\n=== Agent Statistics ===")
    for agent in pattern.agents.values():
        stats = agent.get_stats()
        print(f"\n{stats['name']}:")
        print(f"  Current environment: {stats['current_env']}")
        print(f"  State: {stats['state']}")
        print(f"  Migrations: {stats['migrations']}")
        print(f"  Tasks completed: {stats['tasks_completed']}")
    
    print("\n=== Pattern Statistics ===")
    stats = pattern.get_stats()
    print(f"Total agents: {stats['total_agents']}")
    print(f"Total environments: {stats['total_environments']}")
    print(f"Total migrations: {stats['total_migrations']}")
