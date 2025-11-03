"""
Pattern 112: Forward Planning Pattern

Forward planning starts from the initial state and applies actions to reach the goal state.
Plans by progressively building toward the goal through valid state transitions.
"""

from typing import Dict, Any, List, Optional, Set
from dataclasses import dataclass, field
from datetime import datetime
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI


@dataclass
class State:
    """World state representation."""
    facts: Set[str]
    timestamp: datetime = field(default_factory=datetime.now)
    
    def __hash__(self):
        return hash(frozenset(self.facts))
    
    def __eq__(self, other):
        return self.facts == other.facts
    
    def satisfies(self, conditions: Set[str]) -> bool:
        """Check if state satisfies conditions."""
        return conditions.issubset(self.facts)


@dataclass
class Action:
    """Planning action."""
    name: str
    preconditions: Set[str]
    add_effects: Set[str]
    delete_effects: Set[str]
    cost: float = 1.0
    
    def is_applicable(self, state: State) -> bool:
        """Check if action can be applied in given state."""
        return state.satisfies(self.preconditions)
    
    def apply(self, state: State) -> State:
        """Apply action to state, producing new state."""
        new_facts = (state.facts - self.delete_effects) | self.add_effects
        return State(facts=new_facts)


@dataclass
class PlanStep:
    """Step in a plan."""
    action: Action
    state_before: State
    state_after: State
    step_number: int


@dataclass
class Plan:
    """Complete plan from initial to goal state."""
    steps: List[PlanStep]
    total_cost: float
    success: bool
    nodes_explored: int = 0


class ForwardPlanningPattern:
    """
    Forward Planning Pattern - State-space forward search.
    """
    
    def __init__(self, model_name: str = "gpt-4"):
        self.llm = ChatOpenAI(model=model_name, temperature=0.3)
        self.actions: List[Action] = []
        self.planning_history: List[Plan] = []
    
    def add_action(self, action: Action):
        """Register an action."""
        self.actions.append(action)
        print(f"Action registered: {action.name}")
    
    def get_applicable_actions(self, state: State) -> List[Action]:
        """Get all actions applicable in current state."""
        return [action for action in self.actions if action.is_applicable(state)]
    
    def forward_search(
        self,
        initial_state: State,
        goal_conditions: Set[str],
        max_depth: int = 10
    ) -> Optional[Plan]:
        """
        Forward search from initial state to goal.
        Uses breadth-first search.
        """
        from collections import deque
        
        # Queue: (current_state, path, cost, depth)
        queue = deque([(initial_state, [], 0.0, 0)])
        visited = {initial_state}
        nodes_explored = 0
        
        while queue:
            current_state, path, cost, depth = queue.popleft()
            nodes_explored += 1
            
            # Check if goal reached
            if current_state.satisfies(goal_conditions):
                return Plan(
                    steps=path,
                    total_cost=cost,
                    success=True,
                    nodes_explored=nodes_explored
                )
            
            # Check depth limit
            if depth >= max_depth:
                continue
            
            # Expand state
            for action in self.get_applicable_actions(current_state):
                new_state = action.apply(current_state)
                
                if new_state not in visited:
                    visited.add(new_state)
                    
                    new_step = PlanStep(
                        action=action,
                        state_before=current_state,
                        state_after=new_state,
                        step_number=len(path) + 1
                    )
                    
                    new_path = path + [new_step]
                    new_cost = cost + action.cost
                    
                    queue.append((new_state, new_path, new_cost, depth + 1))
        
        # No plan found
        return Plan(
            steps=[],
            total_cost=float('inf'),
            success=False,
            nodes_explored=nodes_explored
        )
    
    def run(
        self,
        initial_facts: Set[str],
        goal_facts: Set[str],
        max_depth: int = 10
    ) -> Dict[str, Any]:
        """Execute forward planning."""
        initial_state = State(facts=initial_facts)
        
        # Find plan
        plan = self.forward_search(initial_state, goal_facts, max_depth)
        
        # Analyze plan with LLM
        if plan.success:
            plan_description = "\n".join([
                f"Step {step.step_number}: {step.action.name}"
                for step in plan.steps
            ])
            
            prompt = ChatPromptTemplate.from_messages([
                ("system", "You are analyzing a planning solution. Provide insights about the plan."),
                ("human", "Initial state: {initial}\nGoal: {goal}\nPlan:\n{plan}\n\nAnalyze this plan:")
            ])
            
            chain = prompt | self.llm
            response = chain.invoke({
                "initial": ", ".join(initial_facts),
                "goal": ", ".join(goal_facts),
                "plan": plan_description
            })
            
            analysis = response.content
        else:
            analysis = "No valid plan found within depth limit"
        
        self.planning_history.append(plan)
        
        return {
            "initial_state": list(initial_facts),
            "goal": list(goal_facts),
            "plan": {
                "success": plan.success,
                "steps": [
                    {
                        "number": step.step_number,
                        "action": step.action.name,
                        "state_after": list(step.state_after.facts)
                    }
                    for step in plan.steps
                ],
                "total_cost": plan.total_cost,
                "nodes_explored": plan.nodes_explored
            },
            "analysis": analysis
        }
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get planning statistics."""
        return {
            "total_plans": len(self.planning_history),
            "successful_plans": sum(1 for p in self.planning_history if p.success),
            "average_nodes_explored": sum(p.nodes_explored for p in self.planning_history) / len(self.planning_history) if self.planning_history else 0
        }


# Example usage
if __name__ == "__main__":
    print("=== Forward Planning Pattern Demo ===\n")
    
    # Create planner
    planner = ForwardPlanningPattern()
    
    # Define actions for a simple blocks world
    planner.add_action(Action(
        name="pickup(A)",
        preconditions={"hand_empty", "on_table(A)", "clear(A)"},
        add_effects={"holding(A)"},
        delete_effects={"hand_empty", "on_table(A)", "clear(A)"},
        cost=1.0
    ))
    
    planner.add_action(Action(
        name="putdown(A)",
        preconditions={"holding(A)"},
        add_effects={"hand_empty", "on_table(A)", "clear(A)"},
        delete_effects={"holding(A)"},
        cost=1.0
    ))
    
    planner.add_action(Action(
        name="stack(A,B)",
        preconditions={"holding(A)", "clear(B)"},
        add_effects={"hand_empty", "on(A,B)", "clear(A)"},
        delete_effects={"holding(A)", "clear(B)"},
        cost=1.5
    ))
    
    planner.add_action(Action(
        name="unstack(A,B)",
        preconditions={"hand_empty", "on(A,B)", "clear(A)"},
        add_effects={"holding(A)", "clear(B)"},
        delete_effects={"hand_empty", "on(A,B)", "clear(A)"},
        cost=1.5
    ))
    
    # Problem: Stack A on B
    print("Problem: Stack block A on block B\n")
    result = planner.run(
        initial_facts={"hand_empty", "on_table(A)", "on_table(B)", "clear(A)", "clear(B)"},
        goal_facts={"on(A,B)"},
        max_depth=5
    )
    
    print(f"Initial State: {', '.join(result['initial_state'])}")
    print(f"Goal: {', '.join(result['goal'])}")
    print(f"\nPlan Found: {result['plan']['success']}")
    
    if result['plan']['success']:
        print(f"Steps: {len(result['plan']['steps'])}")
        print(f"Total Cost: {result['plan']['total_cost']}")
        print(f"Nodes Explored: {result['plan']['nodes_explored']}")
        print("\nPlan Steps:")
        for step in result['plan']['steps']:
            print(f"  {step['number']}. {step['action']}")
        print(f"\nAnalysis:\n{result['analysis'][:200]}...")
    
    # Show statistics
    print("\n=== Statistics ===")
    stats = planner.get_statistics()
    print(f"Total plans: {stats['total_plans']}")
    print(f"Successful: {stats['successful_plans']}")
    print(f"Avg nodes explored: {stats['average_nodes_explored']:.1f}")
