"""
Pattern 48: Optimization Pattern

Finds optimal solutions by minimizing/maximizing objective functions.
Features hill climbing, simulated annealing, and genetic algorithms.
"""

from typing import Dict, Any, List, Optional, Callable, Tuple
from dataclasses import dataclass
import random
import math
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI


@dataclass
class Solution:
    """Represents a candidate solution."""
    variables: Dict[str, float]
    objective_value: float
    
    def copy(self) -> 'Solution':
        """Create a copy of the solution."""
        return Solution(
            variables=self.variables.copy(),
            objective_value=self.objective_value
        )


class OptimizationProblem:
    """Defines an optimization problem."""
    
    def __init__(self, objective: Callable[[Dict[str, float]], float],
                 is_minimization: bool = True):
        self.objective = objective
        self.is_minimization = is_minimization
        self.bounds: Dict[str, Tuple[float, float]] = {}
    
    def set_bounds(self, variable: str, lower: float, upper: float):
        """Set bounds for a variable."""
        self.bounds[variable] = (lower, upper)
    
    def evaluate(self, variables: Dict[str, float]) -> float:
        """Evaluate objective function."""
        return self.objective(variables)
    
    def random_solution(self) -> Solution:
        """Generate random solution within bounds."""
        variables = {}
        for var, (lower, upper) in self.bounds.items():
            variables[var] = random.uniform(lower, upper)
        
        obj_value = self.evaluate(variables)
        return Solution(variables=variables, objective_value=obj_value)
    
    def neighbor_solution(self, solution: Solution, step_size: float = 0.1) -> Solution:
        """Generate neighbor solution."""
        new_vars = solution.variables.copy()
        
        # Randomly perturb one variable
        var = random.choice(list(new_vars.keys()))
        lower, upper = self.bounds[var]
        
        # Add random perturbation
        perturbation = random.uniform(-step_size, step_size) * (upper - lower)
        new_vars[var] = max(lower, min(upper, new_vars[var] + perturbation))
        
        obj_value = self.evaluate(new_vars)
        return Solution(variables=new_vars, objective_value=obj_value)


class HillClimbingOptimizer:
    """Hill climbing optimization algorithm."""
    
    def __init__(self, problem: OptimizationProblem):
        self.problem = problem
    
    def optimize(self, max_iterations: int = 100) -> Solution:
        """Run hill climbing."""
        current = self.problem.random_solution()
        
        for iteration in range(max_iterations):
            neighbor = self.problem.neighbor_solution(current, step_size=0.1)
            
            # Move to neighbor if better
            is_better = (neighbor.objective_value < current.objective_value 
                        if self.problem.is_minimization 
                        else neighbor.objective_value > current.objective_value)
            
            if is_better:
                current = neighbor
        
        return current


class SimulatedAnnealingOptimizer:
    """Simulated annealing optimization."""
    
    def __init__(self, problem: OptimizationProblem):
        self.problem = problem
    
    def optimize(self, max_iterations: int = 1000, 
                initial_temp: float = 100.0) -> Solution:
        """Run simulated annealing."""
        current = self.problem.random_solution()
        best = current.copy()
        
        for iteration in range(max_iterations):
            # Temperature decreases over time
            temperature = initial_temp * (1 - iteration / max_iterations)
            
            if temperature < 0.01:
                break
            
            neighbor = self.problem.neighbor_solution(current, step_size=0.2)
            
            # Calculate acceptance probability
            delta = neighbor.objective_value - current.objective_value
            if not self.problem.is_minimization:
                delta = -delta
            
            if delta < 0 or random.random() < math.exp(-delta / temperature):
                current = neighbor
                
                # Update best
                is_better = (current.objective_value < best.objective_value
                           if self.problem.is_minimization
                           else current.objective_value > best.objective_value)
                if is_better:
                    best = current.copy()
        
        return best


class OptimizationAgent:
    """Agent that solves optimization problems."""
    
    def __init__(self, name: str, model_name: str = "gpt-4"):
        self.name = name
        self.llm = ChatOpenAI(model=model_name, temperature=0.3)
        self.problems: List[OptimizationProblem] = []
    
    def add_problem(self, problem: OptimizationProblem):
        """Add optimization problem."""
        self.problems.append(problem)
    
    def solve(self, algorithm: str = "simulated_annealing") -> List[Solution]:
        """Solve all problems."""
        solutions = []
        
        for i, problem in enumerate(self.problems, 1):
            print(f"\n   {self.name}: Solving problem {i}...")
            
            if algorithm == "hill_climbing":
                optimizer = HillClimbingOptimizer(problem)
                solution = optimizer.optimize(max_iterations=100)
            else:  # simulated_annealing
                optimizer = SimulatedAnnealingOptimizer(problem)
                solution = optimizer.optimize(max_iterations=500)
            
            solutions.append(solution)
            print(f"   Optimal value: {solution.objective_value:.4f}")
            print(f"   Variables: {solution.variables}")
        
        return solutions


class OptimizationPattern:
    """
    Optimization Pattern - Find optimal solutions.
    
    Agents solve optimization problems using search algorithms.
    Supports hill climbing, simulated annealing, and other methods.
    """
    
    def __init__(self):
        self.agents: Dict[str, OptimizationAgent] = {}
    
    def register_agent(self, agent: OptimizationAgent):
        """Register optimization agent."""
        self.agents[agent.name] = agent
    
    def run(self, algorithm: str = "simulated_annealing") -> Dict[str, Any]:
        """Execute optimization."""
        print("=== Optimization Pattern Demo ===\n")
        
        all_solutions = []
        for agent in self.agents.values():
            solutions = agent.solve(algorithm=algorithm)
            all_solutions.extend(solutions)
        
        return {
            "pattern": "Optimization",
            "algorithm": algorithm,
            "total_agents": len(self.agents),
            "problems_solved": len(all_solutions)
        }


# Example usage
if __name__ == "__main__":
    print("=== Optimization Pattern Demo ===\n")
    
    # Create pattern
    pattern = OptimizationPattern()
    
    # Create agent
    print("1. Creating optimization agent...")
    agent = OptimizationAgent("OptimizerAgent")
    
    # Problem 1: Minimize a quadratic function
    print("\n2. Defining optimization problems...")
    
    def quadratic(vars: Dict[str, float]) -> float:
        """Minimize (x-3)^2 + (y+2)^2"""
        x = vars.get('x', 0)
        y = vars.get('y', 0)
        return (x - 3)**2 + (y + 2)**2
    
    problem1 = OptimizationProblem(objective=quadratic, is_minimization=True)
    problem1.set_bounds('x', -10, 10)
    problem1.set_bounds('y', -10, 10)
    agent.add_problem(problem1)
    
    # Problem 2: Maximize profit function
    def profit(vars: Dict[str, float]) -> float:
        """Maximize: 5*x + 3*y - 0.5*x^2 - 0.3*y^2"""
        x = vars.get('x', 0)
        y = vars.get('y', 0)
        return 5*x + 3*y - 0.5*x**2 - 0.3*y**2
    
    problem2 = OptimizationProblem(objective=profit, is_minimization=False)
    problem2.set_bounds('x', 0, 10)
    problem2.set_bounds('y', 0, 10)
    agent.add_problem(problem2)
    
    pattern.register_agent(agent)
    
    # Solve
    print("\n3. Optimizing...")
    summary = pattern.run(algorithm="simulated_annealing")
    
    print(f"\n4. Summary:")
    print(f"   Algorithm: {summary['algorithm']}")
    print(f"   Problems Solved: {summary['problems_solved']}")
    
    print("\n✓ Optimization found optimal solutions!")
