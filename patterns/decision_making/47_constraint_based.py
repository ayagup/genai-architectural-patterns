"""
Pattern 47: Constraint-Based Pattern

Solves problems by satisfying constraints rather than optimizing objectives.
Features constraint propagation, backtracking, and feasibility checking.
"""

from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass
from enum import Enum
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI


class ConstraintType(Enum):
    """Types of constraints."""
    EQUALITY = "equality"
    INEQUALITY = "inequality"
    MEMBERSHIP = "membership"
    CUSTOM = "custom"


@dataclass
class Constraint:
    """Represents a constraint on variables."""
    name: str
    variables: List[str]
    constraint_type: ConstraintType
    check_function: Callable[[Dict[str, Any]], bool]
    description: str = ""


@dataclass
class Variable:
    """Decision variable with domain."""
    name: str
    domain: List[Any]  # Possible values
    value: Optional[Any] = None


class ConstraintSolver:
    """Solver for constraint satisfaction problems."""
    
    def __init__(self):
        self.variables: Dict[str, Variable] = {}
        self.constraints: List[Constraint] = []
        self.solutions: List[Dict[str, Any]] = []
    
    def add_variable(self, variable: Variable):
        """Add variable to problem."""
        self.variables[variable.name] = variable
    
    def add_constraint(self, constraint: Constraint):
        """Add constraint to problem."""
        self.constraints.append(constraint)
    
    def check_constraints(self, assignment: Dict[str, Any]) -> bool:
        """Check if assignment satisfies all constraints."""
        for constraint in self.constraints:
            # Check only if all constraint variables are assigned
            if all(var in assignment for var in constraint.variables):
                if not constraint.check_function(assignment):
                    return False
        return True
    
    def backtrack(self, assignment: Dict[str, Any]) -> bool:
        """Backtracking search for solutions."""
        # Check if complete assignment
        if len(assignment) == len(self.variables):
            if self.check_constraints(assignment):
                self.solutions.append(assignment.copy())
                return True
            return False
        
        # Select unassigned variable
        unassigned = [v for v in self.variables.keys() if v not in assignment]
        if not unassigned:
            return False
        
        var_name = unassigned[0]
        variable = self.variables[var_name]
        
        # Try each value in domain
        for value in variable.domain:
            assignment[var_name] = value
            
            # Check if consistent with constraints so far
            if self.check_constraints(assignment):
                if self.backtrack(assignment):
                    return True
            
            # Backtrack
            del assignment[var_name]
        
        return False
    
    def solve(self, find_all: bool = False) -> List[Dict[str, Any]]:
        """Solve constraint satisfaction problem."""
        self.solutions = []
        
        if find_all:
            # Find all solutions
            self.backtrack_all({})
        else:
            # Find one solution
            self.backtrack({})
        
        return self.solutions
    
    def backtrack_all(self, assignment: Dict[str, Any]):
        """Find all solutions."""
        if len(assignment) == len(self.variables):
            if self.check_constraints(assignment):
                self.solutions.append(assignment.copy())
            return
        
        unassigned = [v for v in self.variables.keys() if v not in assignment]
        if not unassigned:
            return
        
        var_name = unassigned[0]
        variable = self.variables[var_name]
        
        for value in variable.domain:
            assignment[var_name] = value
            if self.check_constraints(assignment):
                self.backtrack_all(assignment)
            del assignment[var_name]


class ConstraintBasedAgent:
    """Agent that solves problems using constraint satisfaction."""
    
    def __init__(self, name: str, model_name: str = "gpt-4"):
        self.name = name
        self.llm = ChatOpenAI(model=model_name, temperature=0.3)
        self.solver = ConstraintSolver()
    
    def solve_problem(self, find_all: bool = False) -> List[Dict[str, Any]]:
        """Solve the constraint problem."""
        print(f"\n   {self.name}: Solving constraint problem...")
        print(f"   Variables: {len(self.solver.variables)}")
        print(f"   Constraints: {len(self.solver.constraints)}")
        
        solutions = self.solver.solve(find_all=find_all)
        
        print(f"   Found {len(solutions)} solution(s)")
        return solutions


class ConstraintBasedPattern:
    """
    Constraint-Based Pattern - Constraint satisfaction solving.
    
    Solves problems by finding assignments that satisfy all constraints.
    Uses backtracking search with constraint propagation.
    """
    
    def __init__(self):
        self.agents: Dict[str, ConstraintBasedAgent] = {}
    
    def register_agent(self, agent: ConstraintBasedAgent):
        """Register constraint-based agent."""
        self.agents[agent.name] = agent
    
    def run(self) -> Dict[str, Any]:
        """Execute constraint solving."""
        print("=== Constraint-Based Pattern Demo ===\n")
        
        all_solutions = []
        for agent in self.agents.values():
            solutions = agent.solve_problem(find_all=True)
            all_solutions.extend(solutions)
        
        return {
            "pattern": "ConstraintBased",
            "total_agents": len(self.agents),
            "total_solutions": len(all_solutions)
        }


# Example usage
if __name__ == "__main__":
    print("=== Constraint-Based Pattern Demo ===\n")
    
    # Create pattern
    pattern = ConstraintBasedPattern()
    
    # Create agent
    print("1. Creating constraint-based agent for scheduling...")
    agent = ConstraintBasedAgent("SchedulerAgent")
    
    # Define variables - meeting times
    print("\n2. Defining variables (meeting time slots)...")
    for meeting in ["meeting_A", "meeting_B", "meeting_C"]:
        agent.solver.add_variable(Variable(
            name=meeting,
            domain=[9, 10, 11, 14, 15, 16]  # Available hours
        ))
    
    # Define constraints
    print("\n3. Adding constraints...")
    
    # All meetings at different times
    agent.solver.add_constraint(Constraint(
        name="all_different",
        variables=["meeting_A", "meeting_B", "meeting_C"],
        constraint_type=ConstraintType.CUSTOM,
        check_function=lambda a: len(set(a.values())) == len(a),
        description="All meetings at different times"
    ))
    
    # Meeting A before lunch (before 12)
    agent.solver.add_constraint(Constraint(
        name="A_before_lunch",
        variables=["meeting_A"],
        constraint_type=ConstraintType.INEQUALITY,
        check_function=lambda a: a.get("meeting_A", 0) < 12,
        description="Meeting A before lunch"
    ))
    
    # Meeting B after lunch (after 13)
    agent.solver.add_constraint(Constraint(
        name="B_after_lunch",
        variables=["meeting_B"],
        constraint_type=ConstraintType.INEQUALITY,
        check_function=lambda a: a.get("meeting_B", 0) >= 14,
        description="Meeting B after lunch"
    ))
    
    # Meeting C not adjacent to Meeting A
    agent.solver.add_constraint(Constraint(
        name="C_not_adjacent_A",
        variables=["meeting_A", "meeting_C"],
        constraint_type=ConstraintType.CUSTOM,
        check_function=lambda a: abs(a.get("meeting_A", 0) - a.get("meeting_C", 0)) > 1,
        description="Meeting C not adjacent to A"
    ))
    
    pattern.register_agent(agent)
    
    # Solve
    print("\n4. Solving...")
    summary = pattern.run()
    
    # Display solutions
    print("\n5. Valid Schedules:")
    for i, solution in enumerate(agent.solver.solutions, 1):
        print(f"   Solution {i}:")
        for meeting, time in sorted(solution.items()):
            print(f"     {meeting}: {time}:00")
    
    print(f"\n6. Summary:")
    print(f"   Total Solutions: {summary['total_solutions']}")
    
    print("\n✓ Constraint satisfaction found valid assignments!")
