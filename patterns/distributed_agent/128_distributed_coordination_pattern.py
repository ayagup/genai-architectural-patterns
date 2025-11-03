"""
Pattern 128: Distributed Coordination Pattern

Coordinates actions across distributed system
Implements distributed agent coordination using LangChain/LangGraph.
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END
from typing_extensions import TypedDict
import random


class AgentStatus(Enum):
    """Status of distributed agent."""
    ACTIVE = "active"
    IDLE = "idle"
    BUSY = "busy"
    FAILED = "failed"


@dataclass
class DistributedAgent:
    """Represents a distributed agent node."""
    agent_id: str
    status: AgentStatus = AgentStatus.IDLE
    load: float = 0.0  # 0.0 to 1.0
    capabilities: List[str] = field(default_factory=list)
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class Task:
    """Task to be executed."""
    task_id: str
    description: str
    assigned_to: Optional[str] = None
    status: str = "pending"
    result: Optional[str] = None


class DistributedcoordinationPattern:
    """
    Distributed Coordination Pattern - Coordinates actions across distributed system
    
    Coordinates multiple distributed agents for scalable and fault-tolerant
    execution of tasks across a distributed system.
    """
    
    def __init__(self, model_name: str = "gpt-4"):
        self.llm = ChatOpenAI(model=model_name, temperature=0.3)
        self.agents: Dict[str, DistributedAgent] = {}
        self.tasks: List[Task] = []
    
    def register_agent(self, agent_id: str, capabilities: List[str] = None):
        """Register a new distributed agent."""
        agent = DistributedAgent(
            agent_id=agent_id,
            capabilities=capabilities or ["general"],
            status=AgentStatus.IDLE
        )
        self.agents[agent_id] = agent
        return agent
    
    def select_agent(self, task: Task) -> Optional[str]:
        """Select best agent for task."""
        available = [
            (aid, agent) for aid, agent in self.agents.items()
            if agent.status in [AgentStatus.IDLE, AgentStatus.ACTIVE] and agent.load < 0.8
        ]
        
        if not available:
            return None
        
        # Select agent with lowest load
        selected_id, _ = min(available, key=lambda x: x[1].load)
        return selected_id
    
    def assign_task(self, task: Task) -> bool:
        """Assign task to an agent."""
        agent_id = self.select_agent(task)
        if not agent_id:
            return False
        
        task.assigned_to = agent_id
        task.status = "assigned"
        self.agents[agent_id].load += 0.2
        self.agents[agent_id].status = AgentStatus.BUSY
        
        return True
    
    def execute_task(self, task: Task) -> Dict[str, Any]:
        """Execute task on assigned agent."""
        if not task.assigned_to:
            if not self.assign_task(task):
                return {"status": "failed", "reason": "no_agent_available"}
        
        agent = self.agents[task.assigned_to]
        
        # Simulate task execution with LLM
        prompt = ChatPromptTemplate.from_messages([
            ("system", f"You are agent {agent.agent_id} in a Distributed Coordination system."),
            ("human", "{task_description}")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({"task_description": task.description})
        
        task.result = str(response.content)
        task.status = "completed"
        
        # Update agent status
        agent.load = max(0.0, agent.load - 0.2)
        if agent.load < 0.1:
            agent.status = AgentStatus.IDLE
        
        return {
            "task_id": task.task_id,
            "status": "completed",
            "agent_id": agent.agent_id,
            "result": task.result
        }
    
    def run(self, task_description: str) -> Dict[str, Any]:
        """Main execution method."""
        task = Task(
            task_id=f"task_{len(self.tasks) + 1}",
            description=task_description
        )
        self.tasks.append(task)
        
        result = self.execute_task(task)
        
        return {
            "pattern": "Distributed Coordination",
            "task_id": task.task_id,
            "assigned_to": task.assigned_to,
            "status": result["status"],
            "result": result.get("result", ""),
            "total_agents": len(self.agents),
            "active_agents": sum(1 for a in self.agents.values() if a.status == AgentStatus.ACTIVE or a.status == AgentStatus.BUSY)
        }


# Example usage
if __name__ == "__main__":
    print("=== Distributed Coordination Pattern Demo ===\n")
    
    pattern = DistributedcoordinationPattern()
    
    # Register agents
    for i in range(3):
        pattern.register_agent(f"agent_{i+1}", ["compute", "process"])
    
    print(f"Registered {len(pattern.agents)} agents")
    
    # Execute tasks
    tasks = [
        "Process data batch 1",
        "Analyze results",
        "Generate report"
    ]
    
    for task_desc in tasks:
        result = pattern.run(task_desc)
        print(f"\nTask: {task_desc}")
        print(f"  Assigned to: {result['assigned_to']}")
        print(f"  Status: {result['status']}")
        print(f"  Result: {result['result'][:100]}...")
    
    print(f"\nTotal tasks executed: {len(pattern.tasks)}")
    print(f"Active agents: {result['active_agents']}/{result['total_agents']}")
