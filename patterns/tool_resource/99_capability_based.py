"""
Pattern 99: Capability-Based Pattern

Agents declare and discover capabilities dynamically. Tasks are matched to agents
based on their declared capabilities, enabling flexible task distribution.
"""

from typing import Dict, Any, List, Optional, Set
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI


class CapabilityLevel(Enum):
    """Proficiency level for capabilities."""
    BASIC = 1
    INTERMEDIATE = 2
    ADVANCED = 3
    EXPERT = 4


@dataclass
class Capability:
    """Agent capability definition."""
    name: str
    description: str
    level: CapabilityLevel
    parameters: Dict[str, Any] = field(default_factory=dict)
    
    def __hash__(self):
        return hash(self.name)
    
    def __eq__(self, other):
        return self.name == other.name


@dataclass
class Task:
    """Task requiring specific capabilities."""
    id: str
    description: str
    required_capabilities: Set[str]
    priority: int = 1
    assigned_to: Optional[str] = None


class CapableAgent:
    """Agent with declared capabilities."""
    
    def __init__(self, name: str, model_name: str = "gpt-4"):
        self.name = name
        self.llm = ChatOpenAI(model=model_name, temperature=0.7)
        self.capabilities: Dict[str, Capability] = {}
        self.tasks_completed: int = 0
    
    def declare_capability(self, capability: Capability):
        """Declare a capability."""
        self.capabilities[capability.name] = capability
        print(f"{self.name} declared capability: {capability.name} ({capability.level.name})")
    
    def has_capability(self, capability_name: str) -> bool:
        """Check if agent has a capability."""
        return capability_name in self.capabilities
    
    def has_all_capabilities(self, capability_names: Set[str]) -> bool:
        """Check if agent has all required capabilities."""
        return all(self.has_capability(cap) for cap in capability_names)
    
    def get_capability_level(self, capability_name: str) -> Optional[CapabilityLevel]:
        """Get capability level."""
        if capability_name in self.capabilities:
            return self.capabilities[capability_name].level
        return None
    
    def execute_task(self, task: Task) -> str:
        """Execute a task using capabilities."""
        if not self.has_all_capabilities(task.required_capabilities):
            return f"Cannot execute - missing capabilities: {task.required_capabilities - set(self.capabilities.keys())}"
        
        # Use LLM to execute
        prompt = ChatPromptTemplate.from_messages([
            ("system", f"You are {self.name} with capabilities: {', '.join(self.capabilities.keys())}"),
            ("human", "Execute this task: {task}")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({"task": task.description})
        self.tasks_completed += 1
        
        return str(response.content)


class CapabilityBasedPattern:
    """
    Capability-Based Pattern - Match tasks to agents by capabilities.
    """
    
    def __init__(self, model_name: str = "gpt-4"):
        self.model_name = model_name
        self.agents: Dict[str, CapableAgent] = {}
        self.tasks: List[Task] = []
        self.assignments: List[Dict[str, Any]] = []
    
    def register_agent(self, agent: CapableAgent):
        """Register an agent."""
        self.agents[agent.name] = agent
        print(f"Agent registered: {agent.name}")
    
    def find_capable_agents(self, required_capabilities: Set[str]) -> List[CapableAgent]:
        """Find all agents with required capabilities."""
        return [
            agent for agent in self.agents.values()
            if agent.has_all_capabilities(required_capabilities)
        ]
    
    def find_best_agent(self, task: Task) -> Optional[CapableAgent]:
        """Find best agent for task based on capability levels."""
        capable_agents = self.find_capable_agents(task.required_capabilities)
        
        if not capable_agents:
            return None
        
        # Score agents by capability levels
        def score_agent(agent: CapableAgent) -> float:
            return sum(
                agent.get_capability_level(cap).value 
                for cap in task.required_capabilities
            )
        
        return max(capable_agents, key=score_agent)
    
    def assign_task(self, task: Task) -> Dict[str, Any]:
        """Assign task to best agent."""
        agent = self.find_best_agent(task)
        
        if not agent:
            return {
                "success": False,
                "task_id": task.id,
                "message": f"No agent found with capabilities: {task.required_capabilities}"
            }
        
        task.assigned_to = agent.name
        self.tasks.append(task)
        
        # Execute task
        result = agent.execute_task(task)
        
        assignment = {
            "task_id": task.id,
            "agent": agent.name,
            "capabilities_used": list(task.required_capabilities),
            "result": result,
            "timestamp": datetime.now()
        }
        self.assignments.append(assignment)
        
        return {
            "success": True,
            "task_id": task.id,
            "assigned_to": agent.name,
            "result": result
        }
    
    def get_capability_matrix(self) -> Dict[str, List[str]]:
        """Get matrix of agents and their capabilities."""
        return {
            agent_name: list(agent.capabilities.keys())
            for agent_name, agent in self.agents.items()
        }
    
    def run(self, task_description: str, 
            required_capabilities: Set[str]) -> Dict[str, Any]:
        """Execute capability-based task assignment."""
        task = Task(
            id=f"task_{len(self.tasks) + 1}",
            description=task_description,
            required_capabilities=required_capabilities
        )
        
        result = self.assign_task(task)
        
        return {
            "task": task_description,
            "required_capabilities": list(required_capabilities),
            "assignment": result,
            "capability_matrix": self.get_capability_matrix()
        }
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get pattern statistics."""
        return {
            "total_agents": len(self.agents),
            "total_tasks": len(self.tasks),
            "successful_assignments": sum(1 for a in self.assignments if a),
            "agent_performance": {
                name: agent.tasks_completed
                for name, agent in self.agents.items()
            }
        }


# Example usage
if __name__ == "__main__":
    # Create pattern
    pattern = CapabilityBasedPattern()
    
    # Create agents with capabilities
    agent1 = CapableAgent("DataScientist")
    agent1.declare_capability(Capability("data_analysis", "Analyze datasets", CapabilityLevel.EXPERT))
    agent1.declare_capability(Capability("visualization", "Create visualizations", CapabilityLevel.ADVANCED))
    agent1.declare_capability(Capability("python", "Python programming", CapabilityLevel.EXPERT))
    
    agent2 = CapableAgent("WebDeveloper")
    agent2.declare_capability(Capability("web_development", "Build web applications", CapabilityLevel.EXPERT))
    agent2.declare_capability(Capability("javascript", "JavaScript programming", CapabilityLevel.ADVANCED))
    agent2.declare_capability(Capability("api_design", "Design REST APIs", CapabilityLevel.INTERMEDIATE))
    
    agent3 = CapableAgent("DevOps")
    agent3.declare_capability(Capability("deployment", "Deploy applications", CapabilityLevel.EXPERT))
    agent3.declare_capability(Capability("monitoring", "Monitor systems", CapabilityLevel.ADVANCED))
    agent3.declare_capability(Capability("python", "Python programming", CapabilityLevel.INTERMEDIATE))
    
    # Register agents
    pattern.register_agent(agent1)
    pattern.register_agent(agent2)
    pattern.register_agent(agent3)
    
    print("\n=== Capability-Based Pattern Demo ===\n")
    
    # Task 1: Data analysis
    print("1. Task: Analyze customer data")
    result1 = pattern.run(
        "Analyze customer purchase patterns and create visualizations",
        {"data_analysis", "visualization"}
    )
    print(f"   Assigned to: {result1['assignment']['assigned_to']}")
    print(f"   Result: {result1['assignment']['result'][:100]}...\n")
    
    # Task 2: Web development
    print("2. Task: Build dashboard API")
    result2 = pattern.run(
        "Create REST API for dashboard application",
        {"web_development", "api_design"}
    )
    print(f"   Assigned to: {result2['assignment']['assigned_to']}")
    print(f"   Result: {result2['assignment']['result'][:100]}...\n")
    
    # Task 3: Multi-capability
    print("3. Task: Deploy monitoring solution")
    result3 = pattern.run(
        "Deploy and monitor the application",
        {"deployment", "monitoring"}
    )
    print(f"   Assigned to: {result3['assignment']['assigned_to']}")
    print(f"   Result: {result3['assignment']['result'][:100]}...\n")
    
    # Show capability matrix
    print("\n=== Capability Matrix ===")
    for agent_name, capabilities in pattern.get_capability_matrix().items():
        print(f"{agent_name}: {', '.join(capabilities)}")
    
    # Show statistics
    print("\n=== Statistics ===")
    stats = pattern.get_statistics()
    print(f"Total agents: {stats['total_agents']}")
    print(f"Total tasks: {stats['total_tasks']}")
    print(f"Agent performance: {stats['agent_performance']}")
