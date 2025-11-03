"""
Pattern 28: Swarm Intelligence Pattern

Emergent collective behavior from simple agent interactions.
Inspired by natural swarms (bees, ants, birds) - local interactions lead to global solutions.
"""

from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
import random
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI


@dataclass
class SwarmAgent:
    """Individual agent in the swarm."""
    agent_id: str
    position: Tuple[float, float]  # 2D position
    velocity: Tuple[float, float]  # Current velocity
    best_position: Tuple[float, float]  # Personal best
    best_score: float = float('-inf')
    neighbors: List[str] = field(default_factory=list)


@dataclass
class SwarmProblem:
    """Problem to be solved by swarm."""
    problem_id: str
    description: str
    search_space: Tuple[Tuple[float, float], Tuple[float, float]]  # ((x_min, x_max), (y_min, y_max))
    goal: str


@dataclass
class SwarmSolution:
    """Solution found by swarm."""
    problem_id: str
    best_position: Tuple[float, float]
    best_score: float
    iterations: int
    convergence_history: List[float]


class SwarmIntelligencePattern:
    """
    Swarm Intelligence Pattern - Emergent collective optimization.
    
    Multiple simple agents follow local rules and interact with neighbors.
    Global optimal solutions emerge from collective behavior.
    Inspired by Particle Swarm Optimization (PSO).
    """
    
    def __init__(self, num_agents: int = 20, inertia: float = 0.7, 
                 cognitive: float = 1.5, social: float = 1.5, model_name: str = "gpt-4"):
        self.num_agents = num_agents
        self.inertia = inertia  # Weight for current velocity
        self.cognitive = cognitive  # Weight for personal best
        self.social = social  # Weight for global best
        self.llm = ChatOpenAI(model=model_name, temperature=0.7)
        
        self.swarm: List[SwarmAgent] = []
        self.global_best_position: Optional[Tuple[float, float]] = None
        self.global_best_score: float = float('-inf')
    
    def initialize_swarm(self, search_space: Tuple[Tuple[float, float], Tuple[float, float]]):
        """Initialize swarm agents in search space."""
        self.swarm = []
        (x_min, x_max), (y_min, y_max) = search_space
        
        for i in range(self.num_agents):
            position = (
                random.uniform(x_min, x_max),
                random.uniform(y_min, y_max)
            )
            velocity = (
                random.uniform(-1, 1),
                random.uniform(-1, 1)
            )
            
            agent = SwarmAgent(
                agent_id=f"agent_{i}",
                position=position,
                velocity=velocity,
                best_position=position
            )
            self.swarm.append(agent)
    
    def evaluate_position(self, position: Tuple[float, float], problem: SwarmProblem) -> float:
        """
        Evaluate fitness of position for problem.
        Uses LLM to score position quality.
        """
        x, y = position
        
        # For demo: simple optimization function (can be replaced with LLM evaluation)
        # Maximize: -(x^2 + y^2) (peak at origin)
        score = -(x**2 + y**2)
        
        return score
    
    def update_velocity(self, agent: SwarmAgent) -> Tuple[float, float]:
        """Update agent velocity based on personal and global best."""
        if not self.global_best_position:
            return agent.velocity
        
        vx, vy = agent.velocity
        x, y = agent.position
        pbx, pby = agent.best_position
        gbx, gby = self.global_best_position
        
        # PSO velocity update formula
        r1, r2 = random.random(), random.random()
        
        new_vx = (self.inertia * vx + 
                  self.cognitive * r1 * (pbx - x) + 
                  self.social * r2 * (gbx - x))
        
        new_vy = (self.inertia * vy + 
                  self.cognitive * r1 * (pby - y) + 
                  self.social * r2 * (gby - y))
        
        # Limit velocity
        max_velocity = 2.0
        new_vx = max(-max_velocity, min(max_velocity, new_vx))
        new_vy = max(-max_velocity, min(max_velocity, new_vy))
        
        return (new_vx, new_vy)
    
    def update_position(self, agent: SwarmAgent, search_space: Tuple[Tuple[float, float], Tuple[float, float]]):
        """Update agent position based on velocity."""
        (x_min, x_max), (y_min, y_max) = search_space
        
        x, y = agent.position
        vx, vy = agent.velocity
        
        new_x = x + vx
        new_y = y + vy
        
        # Keep in bounds
        new_x = max(x_min, min(x_max, new_x))
        new_y = max(y_min, min(y_max, new_y))
        
        agent.position = (new_x, new_y)
    
    def solve(self, problem: SwarmProblem, max_iterations: int = 30) -> SwarmSolution:
        """Solve problem using swarm intelligence."""
        print(f"\n   Problem: {problem.description}")
        print(f"   Swarm size: {self.num_agents} agents")
        print(f"   Search space: {problem.search_space}")
        
        # Initialize swarm
        self.initialize_swarm(problem.search_space)
        convergence_history = []
        
        # Optimize over iterations
        for iteration in range(max_iterations):
            # Evaluate all agents
            for agent in self.swarm:
                score = self.evaluate_position(agent.position, problem)
                
                # Update personal best
                if score > agent.best_score:
                    agent.best_score = score
                    agent.best_position = agent.position
                
                # Update global best
                if score > self.global_best_score:
                    self.global_best_score = score
                    self.global_best_position = agent.position
            
            # Update velocities and positions
            for agent in self.swarm:
                agent.velocity = self.update_velocity(agent)
                self.update_position(agent, problem.search_space)
            
            convergence_history.append(self.global_best_score)
            
            if iteration % 10 == 0:
                print(f"   Iteration {iteration}: Best score = {self.global_best_score:.4f}")
        
        print(f"   ✓ Final best position: {self.global_best_position}")
        print(f"   ✓ Final best score: {self.global_best_score:.4f}")
        
        solution = SwarmSolution(
            problem_id=problem.problem_id,
            best_position=self.global_best_position or (0, 0),
            best_score=self.global_best_score,
            iterations=max_iterations,
            convergence_history=convergence_history
        )
        
        return solution
    
    def run(self, scenario: str) -> Dict[str, Any]:
        """Execute swarm intelligence pattern."""
        return {
            "pattern": "SwarmIntelligence",
            "swarm_size": self.num_agents,
            "inertia": self.inertia,
            "cognitive_weight": self.cognitive,
            "social_weight": self.social,
            "global_best_score": self.global_best_score,
            "scenario": scenario
        }


# Example usage
if __name__ == "__main__":
    print("=== Swarm Intelligence Pattern Demo ===\n")
    
    # Create swarm pattern
    print("1. Creating swarm...")
    pattern = SwarmIntelligencePattern(
        num_agents=25,
        inertia=0.7,
        cognitive=1.5,
        social=1.5
    )
    
    # Define optimization problem
    print("\n2. Defining optimization problem...")
    problem = SwarmProblem(
        problem_id="optimize1",
        description="Find maximum point in 2D space (minimize distance from origin)",
        search_space=((-10, 10), (-10, 10)),
        goal="Find position closest to origin (0, 0)"
    )
    
    # Solve using swarm
    print("\n3. Solving with swarm intelligence...")
    solution = pattern.solve(problem, max_iterations=30)
    
    # Summary
    print("\n4. Solution Summary:")
    print(f"   Best Position: ({solution.best_position[0]:.4f}, {solution.best_position[1]:.4f})")
    print(f"   Best Score: {solution.best_score:.4f}")
    print(f"   Iterations: {solution.iterations}")
    print(f"   Improvement: {solution.convergence_history[-1] - solution.convergence_history[0]:.4f}")
    
    summary = pattern.run("2D optimization via swarm")
    print(f"\n5. Pattern Configuration:")
    print(f"   Swarm Size: {summary['swarm_size']}")
    print(f"   Inertia: {summary['inertia']}")
    print(f"   Cognitive: {summary['cognitive_weight']}")
    print(f"   Social: {summary['social_weight']}")
    
    print("\n✓ Swarm intelligence found optimal solution through emergent behavior!")
