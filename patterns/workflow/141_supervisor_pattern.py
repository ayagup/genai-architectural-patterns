"""
Pattern 141: Supervisor Pattern

A supervisor agent oversees and coordinates multiple worker agents,
deciding which agent should handle each task and managing the workflow.
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END
from typing_extensions import TypedDict


class WorkerStatus(Enum):
    """Worker status."""
    IDLE = "idle"
    BUSY = "busy"
    OFFLINE = "offline"


@dataclass
class WorkerAgent:
    """Worker agent managed by supervisor."""
    name: str
    capabilities: List[str]
    status: WorkerStatus = WorkerStatus.IDLE
    tasks_completed: int = 0
    current_task: Optional[str] = None


@dataclass
class Task:
    """Task to be executed."""
    task_id: str
    description: str
    required_capability: str
    assigned_to: Optional[str] = None
    status: str = "pending"
    result: Optional[str] = None
    timestamp: datetime = field(default_factory=datetime.now)


class SupervisorState(TypedDict):
    """State for supervisor workflow."""
    task: str
    selected_worker: Optional[str]
    result: Optional[str]
    workers: List[str]


class SupervisorPattern:
    """
    Supervisor Pattern - Coordinates multiple worker agents.
    """
    
    def __init__(self, model_name: str = "gpt-4"):
        self.supervisor_llm = ChatOpenAI(model=model_name, temperature=0)
        self.worker_llm = ChatOpenAI(model=model_name, temperature=0.7)
        self.workers: Dict[str, WorkerAgent] = {}
        self.task_history: List[Task] = []
    
    def add_worker(self, worker: WorkerAgent):
        """Add a worker to the team."""
        self.workers[worker.name] = worker
    
    def _select_worker(self, state: SupervisorState) -> SupervisorState:
        """Supervisor selects appropriate worker."""
        task = state["task"]
        worker_info = "\n".join([
            f"- {name}: {', '.join(worker.capabilities)} (status: {worker.status.value})"
            for name, worker in self.workers.items()
        ])
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", f"You are a supervisor. Select the best worker for the task.\n\nAvailable workers:\n{worker_info}\n\nRespond with just the worker name."),
            ("human", "Task: {task}")
        ])
        
        chain = prompt | self.supervisor_llm
        response = chain.invoke({"task": task})
        selected = str(response.content).strip()
        
        # Find matching worker
        for name in self.workers.keys():
            if name.lower() in selected.lower():
                state["selected_worker"] = name
                break
        
        return state
    
    def _execute_task(self, state: SupervisorState) -> SupervisorState:
        """Worker executes the task."""
        worker_name = state["selected_worker"]
        task = state["task"]
        
        if not worker_name or worker_name not in self.workers:
            state["result"] = "Error: No valid worker selected"
            return state
        
        worker = self.workers[worker_name]
        worker.status = WorkerStatus.BUSY
        
        # Worker executes task
        prompt = ChatPromptTemplate.from_messages([
            ("system", f"You are {worker_name} with capabilities: {', '.join(worker.capabilities)}. Complete the task."),
            ("human", "{task}")
        ])
        
        chain = prompt | self.worker_llm
        response = chain.invoke({"task": task})
        
        worker.status = WorkerStatus.IDLE
        worker.tasks_completed += 1
        state["result"] = str(response.content)
        
        return state
    
    def run(self, task_description: str) -> Dict[str, Any]:
        """Execute task through supervisor workflow."""
        if not self.workers:
            return {"error": "No workers available"}
        
        # Build workflow
        workflow = StateGraph(SupervisorState)
        
        # Add nodes
        workflow.add_node("select_worker", self._select_worker)
        workflow.add_node("execute_task", self._execute_task)
        
        # Add edges
        workflow.set_entry_point("select_worker")
        workflow.add_edge("select_worker", "execute_task")
        workflow.add_edge("execute_task", END)
        
        # Compile and run
        app = workflow.compile()
        
        result = app.invoke({
            "task": task_description,
            "selected_worker": None,
            "result": None,
            "workers": list(self.workers.keys())
        })
        
        # Track task
        task = Task(
            task_id=f"task_{len(self.task_history) + 1}",
            description=task_description,
            required_capability="",
            assigned_to=result.get("selected_worker"),
            status="completed",
            result=result.get("result")
        )
        self.task_history.append(task)
        
        return {
            "task": task_description,
            "assigned_to": result.get("selected_worker"),
            "result": result.get("result"),
            "workflow_complete": True
        }
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get supervisor statistics."""
        return {
            "total_workers": len(self.workers),
            "total_tasks": len(self.task_history),
            "worker_stats": {
                name: {
                    "tasks_completed": worker.tasks_completed,
                    "status": worker.status.value,
                    "capabilities": worker.capabilities
                }
                for name, worker in self.workers.items()
            }
        }


# Example usage
if __name__ == "__main__":
    print("=== Supervisor Pattern Demo ===\n")
    
    pattern = SupervisorPattern()
    
    # Add workers
    pattern.add_worker(WorkerAgent(
        name="ResearchAgent",
        capabilities=["research", "data_gathering", "analysis"]
    ))
    
    pattern.add_worker(WorkerAgent(
        name="WriterAgent",
        capabilities=["writing", "editing", "content_creation"]
    ))
    
    pattern.add_worker(WorkerAgent(
        name="CoderAgent",
        capabilities=["coding", "debugging", "code_review"]
    ))
    
    # Execute tasks
    tasks = [
        "Research the latest trends in AI",
        "Write a blog post about machine learning",
        "Debug a Python function"
    ]
    
    for task in tasks:
        result = pattern.run(task)
        print(f"Task: {result['task']}")
        print(f"Assigned to: {result['assigned_to']}")
        print(f"Result: {result['result'][:100]}...")
        print()
    
    # Statistics
    stats = pattern.get_statistics()
    print("=== Statistics ===")
    print(f"Total workers: {stats['total_workers']}")
    print(f"Total tasks: {stats['total_tasks']}")
    print("\nWorker Performance:")
    for name, info in stats['worker_stats'].items():
        print(f"  {name}: {info['tasks_completed']} tasks ({info['status']})")
