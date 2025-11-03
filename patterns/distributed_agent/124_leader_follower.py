"""
Pattern 124: Leader-Follower Pattern

Purpose: Dynamic leadership with follower coordination and leader election
"""

from typing import Dict, Any, List, Optional, Set
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI


class AgentRole(Enum):
    """Agent roles in leader-follower pattern."""
    LEADER = "leader"
    FOLLOWER = "follower"
    CANDIDATE = "candidate"


@dataclass
class Task:
    """Task to be executed."""
    task_id: str
    description: str
    priority: int = 1
    assigned_to: Optional[str] = None
    status: str = "pending"  # pending, in_progress, completed
    result: Optional[str] = None


@dataclass
class Vote:
    """Vote in leader election."""
    voter_id: str
    candidate_id: str
    term: int
    timestamp: datetime = field(default_factory=datetime.now)


class LeaderFollowerAgent:
    """Agent that can be leader or follower."""
    
    def __init__(self, agent_id: str, model_name: str = "gpt-4"):
        self.agent_id = agent_id
        self.role = AgentRole.FOLLOWER
        self.llm = ChatOpenAI(model=model_name, temperature=0.7)
        self.current_leader: Optional[str] = None
        self.term = 0
        self.votes_received: List[Vote] = []
        self.tasks_completed: List[Task] = []
        self.leadership_score = 0.0
    
    def become_leader(self, term: int):
        """Become the leader."""
        self.role = AgentRole.LEADER
        self.term = term
        self.leadership_score = 1.0
        print(f"  🔷 {self.agent_id} became LEADER for term {term}")
    
    def become_follower(self, leader_id: str):
        """Become a follower."""
        self.role = AgentRole.FOLLOWER
        self.current_leader = leader_id
        print(f"  ↳ {self.agent_id} following {leader_id}")
    
    def execute_task(self, task: Task) -> str:
        """Execute an assigned task."""
        prompt = ChatPromptTemplate.from_messages([
            ("system", f"You are {self.agent_id}, a {self.role.value} agent. Execute tasks efficiently."),
            ("human", "Task: {description}")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({"description": task.description})
        
        task.status = "completed"
        task.assigned_to = self.agent_id
        task.result = str(response.content)
        self.tasks_completed.append(task)
        
        return task.result
    
    def delegate_task(self, task: Task, follower_id: str) -> str:
        """Leader delegates task to follower."""
        if self.role != AgentRole.LEADER:
            raise ValueError("Only leader can delegate tasks")
        
        task.assigned_to = follower_id
        task.status = "delegated"
        return f"Task {task.task_id} delegated to {follower_id}"


class LeaderFollowerPattern:
    """
    Leader-Follower Pattern - Dynamic leadership with follower coordination
    
    Features:
    - Leader election
    - Task delegation from leader to followers
    - Failover and re-election
    """
    
    def __init__(self):
        self.agents: Dict[str, LeaderFollowerAgent] = {}
        self.current_leader: Optional[str] = None
        self.term = 0
        self.task_queue: List[Task] = []
    
    def register_agent(self, agent: LeaderFollowerAgent):
        """Register an agent."""
        self.agents[agent.agent_id] = agent
    
    def elect_leader(self) -> str:
        """Elect a new leader based on leadership scores."""
        if not self.agents:
            raise ValueError("No agents registered")
        
        self.term += 1
        
        # Simple election: agent with highest leadership score or first agent
        candidates = list(self.agents.values())
        leader = max(candidates, key=lambda a: (a.leadership_score, a.agent_id))
        
        # Update roles
        leader.become_leader(self.term)
        self.current_leader = leader.agent_id
        
        for agent in self.agents.values():
            if agent.agent_id != leader.agent_id:
                agent.become_follower(leader.agent_id)
        
        return leader.agent_id
    
    def submit_task(self, description: str, priority: int = 1) -> Task:
        """Submit a task to be executed."""
        task = Task(
            task_id=f"task_{len(self.task_queue) + 1}",
            description=description,
            priority=priority
        )
        self.task_queue.append(task)
        return task
    
    def process_tasks(self) -> List[Dict[str, Any]]:
        """Leader processes task queue by delegating to followers."""
        if not self.current_leader:
            self.elect_leader()
        
        leader = self.agents[self.current_leader]
        followers = [a for a in self.agents.values() if a.role == AgentRole.FOLLOWER]
        
        if not followers:
            # Leader executes all tasks if no followers
            results = []
            for task in self.task_queue:
                result = leader.execute_task(task)
                results.append({
                    "task_id": task.task_id,
                    "executed_by": leader.agent_id,
                    "status": task.status
                })
            self.task_queue.clear()
            return results
        
        # Delegate tasks to followers in round-robin fashion
        results = []
        for i, task in enumerate(self.task_queue):
            follower = followers[i % len(followers)]
            leader.delegate_task(task, follower.agent_id)
            result = follower.execute_task(task)
            results.append({
                "task_id": task.task_id,
                "delegated_by": leader.agent_id,
                "executed_by": follower.agent_id,
                "status": task.status
            })
        
        self.task_queue.clear()
        return results
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get pattern statistics."""
        leader_stats = None
        if self.current_leader:
            leader = self.agents[self.current_leader]
            leader_stats = {
                "id": leader.agent_id,
                "term": leader.term,
                "tasks_completed": len(leader.tasks_completed)
            }
        
        follower_stats = []
        for agent in self.agents.values():
            if agent.role == AgentRole.FOLLOWER:
                follower_stats.append({
                    "id": agent.agent_id,
                    "tasks_completed": len(agent.tasks_completed)
                })
        
        return {
            "current_term": self.term,
            "leader": leader_stats,
            "followers": follower_stats,
            "total_agents": len(self.agents),
            "pending_tasks": len(self.task_queue)
        }


# Example usage
if __name__ == "__main__":
    print("=== Leader-Follower Pattern Demo ===\n")
    
    # Create pattern
    pattern = LeaderFollowerPattern()
    
    # Create agents
    agent1 = LeaderFollowerAgent("Agent1")
    agent2 = LeaderFollowerAgent("Agent2")
    agent3 = LeaderFollowerAgent("Agent3")
    
    # Set initial leadership scores
    agent1.leadership_score = 0.9
    agent2.leadership_score = 0.7
    agent3.leadership_score = 0.8
    
    pattern.register_agent(agent1)
    pattern.register_agent(agent2)
    pattern.register_agent(agent3)
    
    # Elect initial leader
    print("Initial Election:")
    leader_id = pattern.elect_leader()
    print(f"\nCurrent leader: {leader_id}\n")
    
    # Submit tasks
    print("Submitting tasks...")
    pattern.submit_task("Analyze market trends", priority=3)
    pattern.submit_task("Generate report", priority=2)
    pattern.submit_task("Review data quality", priority=1)
    
    # Process tasks
    print("\nProcessing tasks...")
    results = pattern.process_tasks()
    
    print("\nTask Results:")
    for result in results:
        print(f"  Task {result['task_id']}: {result['status']}")
        print(f"    Executed by: {result['executed_by']}")
    
    # Show statistics
    print("\n=== Statistics ===")
    stats = pattern.get_statistics()
    print(f"Current Term: {stats['current_term']}")
    print(f"\nLeader: {stats['leader']['id']}")
    print(f"  Tasks Completed: {stats['leader']['tasks_completed']}")
    print(f"\nFollowers: {len(stats['followers'])}")
    for follower in stats['followers']:
        print(f"  {follower['id']}: {follower['tasks_completed']} tasks completed")
