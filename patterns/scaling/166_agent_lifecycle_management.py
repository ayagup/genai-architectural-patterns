"""
Pattern 166: Agent Lifecycle Management Pattern

Purpose: Manage complete lifecycle of agents from creation to termination.
States: Created → Initialized → Active → Suspended → Terminated
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from langchain_openai import ChatOpenAI


class LifecycleState(Enum):
    """Agent lifecycle states."""
    CREATED = "created"
    INITIALIZED = "initialized"
    ACTIVE = "active"
    SUSPENDED = "suspended"
    TERMINATED = "terminated"


@dataclass
class LifecycleEvent:
    """Event in agent lifecycle."""
    from_state: LifecycleState
    to_state: LifecycleState
    reason: str
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class ManagedAgent:
    """Agent with lifecycle management."""
    id: str
    name: str
    state: LifecycleState = LifecycleState.CREATED
    created_at: datetime = field(default_factory=datetime.now)
    events: List[LifecycleEvent] = field(default_factory=list)


class AgentLifecycleManagementPattern:
    """
    Agent Lifecycle Management - Full lifecycle control.
    
    Features:
    - State machine for agent lifecycle
    - Event tracking
    - State transitions with validation
    - Cleanup on termination
    """
    
    def __init__(self):
        self.agents: Dict[str, ManagedAgent] = {}
        self.agent_llms: Dict[str, ChatOpenAI] = {}
    
    def create_agent(self, agent_id: str, name: str) -> bool:
        """Create new agent."""
        if agent_id in self.agents:
            return False
        
        agent = ManagedAgent(id=agent_id, name=name)
        self.agents[agent_id] = agent
        print(f"📦 Created agent: {agent_id}")
        return True
    
    def initialize_agent(self, agent_id: str, model: str = "gpt-4") -> bool:
        """Initialize agent resources."""
        agent = self.agents.get(agent_id)
        if not agent or agent.state != LifecycleState.CREATED:
            return False
        
        self.agent_llms[agent_id] = ChatOpenAI(model=model, temperature=0.7)
        self._transition(agent_id, LifecycleState.INITIALIZED, "Resources allocated")
        print(f"⚙️ Initialized agent: {agent_id}")
        return True
    
    def activate_agent(self, agent_id: str) -> bool:
        """Activate agent for work."""
        agent = self.agents.get(agent_id)
        if not agent or agent.state != LifecycleState.INITIALIZED:
            return False
        
        self._transition(agent_id, LifecycleState.ACTIVE, "Ready for tasks")
        print(f"✅ Activated agent: {agent_id}")
        return True
    
    def suspend_agent(self, agent_id: str, reason: str = "Manual suspension") -> bool:
        """Suspend active agent."""
        agent = self.agents.get(agent_id)
        if not agent or agent.state != LifecycleState.ACTIVE:
            return False
        
        self._transition(agent_id, LifecycleState.SUSPENDED, reason)
        print(f"⏸️ Suspended agent: {agent_id}")
        return True
    
    def resume_agent(self, agent_id: str) -> bool:
        """Resume suspended agent."""
        agent = self.agents.get(agent_id)
        if not agent or agent.state != LifecycleState.SUSPENDED:
            return False
        
        self._transition(agent_id, LifecycleState.ACTIVE, "Resumed")
        print(f"▶️ Resumed agent: {agent_id}")
        return True
    
    def terminate_agent(self, agent_id: str, reason: str = "Normal termination") -> bool:
        """Terminate agent and cleanup."""
        agent = self.agents.get(agent_id)
        if not agent or agent.state == LifecycleState.TERMINATED:
            return False
        
        self._transition(agent_id, LifecycleState.TERMINATED, reason)
        
        # Cleanup resources
        if agent_id in self.agent_llms:
            del self.agent_llms[agent_id]
        
        print(f"🔚 Terminated agent: {agent_id}")
        return True
    
    def _transition(self, agent_id: str, to_state: LifecycleState, reason: str):
        """Internal: Transition agent to new state."""
        agent = self.agents[agent_id]
        event = LifecycleEvent(
            from_state=agent.state,
            to_state=to_state,
            reason=reason
        )
        agent.events.append(event)
        agent.state = to_state
    
    def get_agent_history(self, agent_id: str) -> List[str]:
        """Get lifecycle history of agent."""
        agent = self.agents.get(agent_id)
        if not agent:
            return []
        
        return [
            f"{e.from_state.value} → {e.to_state.value}: {e.reason}"
            for e in agent.events
        ]
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get lifecycle statistics."""
        state_counts = {}
        for state in LifecycleState:
            state_counts[state.value] = sum(
                1 for a in self.agents.values() if a.state == state
            )
        
        return {
            "total_agents": len(self.agents),
            "state_distribution": state_counts
        }


if __name__ == "__main__":
    print("=== Agent Lifecycle Management Pattern Demo ===\n")
    
    manager = AgentLifecycleManagementPattern()
    
    # Create and manage agent through full lifecycle
    agent_id = "agent-001"
    
    manager.create_agent(agent_id, "TestAgent")
    manager.initialize_agent(agent_id)
    manager.activate_agent(agent_id)
    manager.suspend_agent(agent_id, "Maintenance")
    manager.resume_agent(agent_id)
    manager.terminate_agent(agent_id, "Task completed")
    
    # Show lifecycle history
    print("\n=== Lifecycle History ===")
    history = manager.get_agent_history(agent_id)
    for entry in history:
        print(f"  {entry}")
    
    # Statistics
    print("\n=== Statistics ===")
    stats = manager.get_statistics()
    for key, value in stats.items():
        print(f"{key}: {value}")
