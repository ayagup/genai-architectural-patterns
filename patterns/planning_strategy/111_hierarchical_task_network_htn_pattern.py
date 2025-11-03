"""
Pattern 111: Hierarchical Task Network (HTN) Pattern

Planning approach that decomposes high-level tasks into subtasks recursively
until primitive actions are reached. Uses methods to define decompositions.
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from enum import Enum
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI


class TaskType(Enum):
    """Type of task in HTN."""
    COMPOUND = "compound"  # Can be decomposed
    PRIMITIVE = "primitive"  # Cannot be decomposed further


@dataclass
class Task:
    """Task in HTN."""
    name: str
    task_type: TaskType
    parameters: Dict[str, Any] = field(default_factory=dict)
    preconditions: List[str] = field(default_factory=list)
    effects: List[str] = field(default_factory=list)


@dataclass
class Method:
    """Method for decomposing compound tasks."""
    name: str
    task_name: str  # Which compound task this method decomposes
    preconditions: List[str]
    subtasks: List[str]  # Ordered list of subtask names
    

@dataclass
class TaskNetwork:
    """Network of tasks to execute."""
    tasks: List[Task]
    ordering: List[tuple[str, str]] = field(default_factory=list)  # (task1, task2) means task1 before task2


class HTNPattern:
    """
    Hierarchical Task Network Pattern - Recursive task decomposition.
    """
    
    def __init__(self, model_name: str = "gpt-4"):
        self.llm = ChatOpenAI(model=model_name, temperature=0.3)
        self.tasks: Dict[str, Task] = {}
        self.methods: Dict[str, List[Method]] = {}  # task_name -> list of methods
        self.execution_trace: List[str] = []
    
    def add_task(self, task: Task):
        """Register a task."""
        self.tasks[task.name] = task
        if task.task_type == TaskType.COMPOUND and task.name not in self.methods:
            self.methods[task.name] = []
    
    def add_method(self, method: Method):
        """Register a decomposition method."""
        if method.task_name not in self.methods:
            self.methods[method.task_name] = []
        self.methods[method.task_name].append(method)
    
    def decompose(self, task_name: str, state: Dict[str, Any]) -> List[str]:
        """Decompose a compound task into subtasks."""
        if task_name not in self.tasks:
            return []
        
        task = self.tasks[task_name]
        
        # If primitive, return as is
        if task.task_type == TaskType.PRIMITIVE:
            return [task_name]
        
        # If compound, find applicable method
        if task_name not in self.methods:
            return [task_name]  # No decomposition available
        
        # Find first applicable method (could use LLM to choose best method)
        for method in self.methods[task_name]:
            if self._check_preconditions(method.preconditions, state):
                # Recursively decompose subtasks
                result = []
                for subtask in method.subtasks:
                    result.extend(self.decompose(subtask, state))
                return result
        
        return [task_name]  # No applicable method
    
    def _check_preconditions(self, preconditions: List[str], state: Dict[str, Any]) -> bool:
        """Check if preconditions are met."""
        for precond in preconditions:
            if precond not in state or not state[precond]:
                return False
        return True
    
    def plan(self, goal_task: str, initial_state: Dict[str, Any]) -> Dict[str, Any]:
        """Create a plan by decomposing the goal task."""
        print(f"\n=== Planning for: {goal_task} ===")
        print(f"Initial state: {initial_state}\n")
        
        # Decompose recursively
        primitive_tasks = self.decompose(goal_task, initial_state)
        
        return {
            "goal": goal_task,
            "initial_state": initial_state,
            "plan": primitive_tasks,
            "plan_length": len(primitive_tasks)
        }
    
    def execute_plan(self, plan: List[str]) -> Dict[str, Any]:
        """Execute the primitive tasks in the plan."""
        print("\n=== Executing Plan ===")
        self.execution_trace = []
        
        for i, task_name in enumerate(plan, 1):
            print(f"Step {i}: {task_name}")
            self.execution_trace.append(task_name)
            
            # Simulate execution
            if task_name in self.tasks:
                task = self.tasks[task_name]
                print(f"  Effects: {task.effects}")
        
        return {
            "executed_tasks": len(plan),
            "trace": self.execution_trace
        }


# Example usage
if __name__ == "__main__":
    print("=== Hierarchical Task Network (HTN) Pattern Demo ===")
    
    htn = HTNPattern()
    
    # Define primitive tasks
    htn.add_task(Task(
        name="drive_to_store",
        task_type=TaskType.PRIMITIVE,
        preconditions=["has_car"],
        effects=["at_store"]
    ))
    
    htn.add_task(Task(
        name="walk_to_store",
        task_type=TaskType.PRIMITIVE,
        preconditions=[],
        effects=["at_store"]
    ))
    
    htn.add_task(Task(
        name="buy_items",
        task_type=TaskType.PRIMITIVE,
        preconditions=["at_store", "has_money"],
        effects=["has_items"]
    ))
    
    htn.add_task(Task(
        name="drive_home",
        task_type=TaskType.PRIMITIVE,
        preconditions=["has_car", "at_store"],
        effects=["at_home"]
    ))
    
    htn.add_task(Task(
        name="walk_home",
        task_type=TaskType.PRIMITIVE,
        preconditions=["at_store"],
        effects=["at_home"]
    ))
    
    # Define compound tasks
    htn.add_task(Task(
        name="travel_to_store",
        task_type=TaskType.COMPOUND
    ))
    
    htn.add_task(Task(
        name="travel_home",
        task_type=TaskType.COMPOUND
    ))
    
    htn.add_task(Task(
        name="get_groceries",
        task_type=TaskType.COMPOUND
    ))
    
    # Define methods for decomposition
    htn.add_method(Method(
        name="drive_method",
        task_name="travel_to_store",
        preconditions=["has_car"],
        subtasks=["drive_to_store"]
    ))
    
    htn.add_method(Method(
        name="walk_method",
        task_name="travel_to_store",
        preconditions=[],
        subtasks=["walk_to_store"]
    ))
    
    htn.add_method(Method(
        name="drive_home_method",
        task_name="travel_home",
        preconditions=["has_car"],
        subtasks=["drive_home"]
    ))
    
    htn.add_method(Method(
        name="walk_home_method",
        task_name="travel_home",
        preconditions=[],
        subtasks=["walk_home"]
    ))
    
    htn.add_method(Method(
        name="shopping_method",
        task_name="get_groceries",
        preconditions=["has_money"],
        subtasks=["travel_to_store", "buy_items", "travel_home"]
    ))
    
    # Plan with car
    print("\n" + "="*60)
    print("Scenario 1: Has car and money")
    print("="*60)
    state1 = {"has_car": True, "has_money": True}
    plan1 = htn.plan("get_groceries", state1)
    print(f"\nGenerated plan ({plan1['plan_length']} steps): {plan1['plan']}")
    htn.execute_plan(plan1['plan'])
    
    # Plan without car
    print("\n" + "="*60)
    print("Scenario 2: No car, has money")
    print("="*60)
    state2 = {"has_car": False, "has_money": True}
    plan2 = htn.plan("get_groceries", state2)
    print(f"\nGenerated plan ({plan2['plan_length']} steps): {plan2['plan']}")
    htn.execute_plan(plan2['plan'])
