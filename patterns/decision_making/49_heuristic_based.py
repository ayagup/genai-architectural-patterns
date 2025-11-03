"""
Pattern 49: Heuristic-Based Pattern

Makes decisions using domain-specific rules of thumb and shortcuts.
Features heuristic evaluation, greedy search, and practical approximations.
"""

from typing import Dict, Any, List, Optional, Callable, Tuple
from dataclasses import dataclass, field
from heapq import heappush, heappop
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI


@dataclass
class SearchNode:
    """Node in search space."""
    state: Any
    cost: float
    heuristic: float
    parent: Optional['SearchNode'] = None
    
    def __lt__(self, other):
        """Compare by f-score for heap."""
        return (self.cost + self.heuristic) < (other.cost + other.heuristic)


@dataclass
class Heuristic:
    """Represents a heuristic function."""
    name: str
    evaluate: Callable[[Any], float]
    description: str = ""
    usage_count: int = 0


class HeuristicAgent:
    """Agent that uses heuristics for decision-making."""
    
    def __init__(self, name: str, model_name: str = "gpt-4"):
        self.name = name
        self.llm = ChatOpenAI(model=model_name, temperature=0.3)
        self.heuristics: Dict[str, Heuristic] = {}
    
    def register_heuristic(self, heuristic: Heuristic):
        """Register a heuristic."""
        self.heuristics[heuristic.name] = heuristic
    
    def evaluate_options(self, options: List[Any], 
                        heuristic_name: str) -> List[Tuple[Any, float]]:
        """Evaluate options using heuristic."""
        if heuristic_name not in self.heuristics:
            print(f"   Warning: Heuristic '{heuristic_name}' not found")
            return [(opt, 0.0) for opt in options]
        
        heuristic = self.heuristics[heuristic_name]
        heuristic.usage_count += 1
        
        scored_options = []
        for option in options:
            score = heuristic.evaluate(option)
            scored_options.append((option, score))
        
        # Sort by score (lower is better)
        scored_options.sort(key=lambda x: x[1])
        return scored_options
    
    def greedy_selection(self, options: List[Any], 
                        heuristic_name: str) -> Any:
        """Select best option using greedy heuristic."""
        scored = self.evaluate_options(options, heuristic_name)
        if scored:
            best_option, best_score = scored[0]
            print(f"   {self.name}: Selected option with score {best_score:.2f}")
            return best_option
        return None
    
    def a_star_search(self, start_state: Any, goal_test: Callable[[Any], bool],
                     get_neighbors: Callable[[Any], List[Tuple[Any, float]]],
                     heuristic_name: str, max_iterations: int = 100) -> Optional[List[Any]]:
        """A* search using heuristic."""
        if heuristic_name not in self.heuristics:
            return None
        
        heuristic_fn = self.heuristics[heuristic_name]
        
        # Priority queue
        open_set = []
        start_node = SearchNode(
            state=start_state,
            cost=0,
            heuristic=heuristic_fn.evaluate(start_state)
        )
        heappush(open_set, start_node)
        
        closed_set = set()
        iterations = 0
        
        while open_set and iterations < max_iterations:
            iterations += 1
            current = heappop(open_set)
            
            if goal_test(current.state):
                # Reconstruct path
                path = []
                node = current
                while node:
                    path.append(node.state)
                    node = node.parent
                path.reverse()
                print(f"   {self.name}: Found path in {iterations} iterations")
                return path
            
            state_key = str(current.state)
            if state_key in closed_set:
                continue
            
            closed_set.add(state_key)
            
            # Expand neighbors
            for next_state, edge_cost in get_neighbors(current.state):
                next_node = SearchNode(
                    state=next_state,
                    cost=current.cost + edge_cost,
                    heuristic=heuristic_fn.evaluate(next_state),
                    parent=current
                )
                heappush(open_set, next_node)
        
        print(f"   {self.name}: No path found after {iterations} iterations")
        return None


class HeuristicBasedPattern:
    """
    Heuristic-Based Pattern - Fast approximate decisions.
    
    Agents use domain-specific heuristics for efficient decision-making.
    Supports greedy selection and A* search.
    """
    
    def __init__(self):
        self.agents: Dict[str, HeuristicAgent] = {}
    
    def register_agent(self, agent: HeuristicAgent):
        """Register heuristic agent."""
        self.agents[agent.name] = agent
    
    def run(self, scenarios: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Execute heuristic-based decisions."""
        print("=== Heuristic-Based Pattern Demo ===\n")
        
        for scenario in scenarios:
            scenario_type = scenario.get("type", "greedy")
            print(f"\nScenario: {scenario.get('description', 'Unknown')}")
            
            for agent in self.agents.values():
                if scenario_type == "greedy":
                    options = scenario.get("options", [])
                    heuristic = scenario.get("heuristic", "default")
                    result = agent.greedy_selection(options, heuristic)
                    print(f"   Selected: {result}")
                
                elif scenario_type == "search":
                    start = scenario.get("start")
                    goal_test = scenario.get("goal_test")
                    neighbors = scenario.get("get_neighbors")
                    heuristic = scenario.get("heuristic", "default")
                    path = agent.a_star_search(start, goal_test, neighbors, heuristic)
                    if path:
                        print(f"   Path: {' -> '.join(map(str, path))}")
        
        # Statistics
        total_heuristics = sum(
            len(agent.heuristics) for agent in self.agents.values()
        )
        
        return {
            "pattern": "HeuristicBased",
            "total_agents": len(self.agents),
            "total_heuristics": total_heuristics,
            "scenarios": len(scenarios)
        }


# Example usage
if __name__ == "__main__":
    print("=== Heuristic-Based Pattern Demo ===\n")
    
    # Create pattern
    pattern = HeuristicBasedPattern()
    
    # Create agent
    print("1. Creating heuristic-based agent...")
    agent = HeuristicAgent("RouteFinderAgent")
    
    # Define heuristics
    print("\n2. Registering heuristics...")
    
    # Manhattan distance heuristic
    def manhattan_distance(state):
        """Manhattan distance to goal (5, 5)."""
        x, y = state
        return abs(x - 5) + abs(y - 5)
    
    agent.register_heuristic(Heuristic(
        name="manhattan",
        evaluate=manhattan_distance,
        description="Manhattan distance to goal"
    ))
    
    # Distance heuristic for travel
    def distance_heuristic(option):
        """Prefer shorter distances."""
        return option.get("distance", 0)
    
    agent.register_heuristic(Heuristic(
        name="distance",
        evaluate=distance_heuristic,
        description="Minimize distance"
    ))
    
    # Cost heuristic
    def cost_heuristic(option):
        """Prefer lower cost."""
        return option.get("cost", 0)
    
    agent.register_heuristic(Heuristic(
        name="cost",
        evaluate=cost_heuristic,
        description="Minimize cost"
    ))
    
    pattern.register_agent(agent)
    
    # Scenario 1: Greedy selection
    print("\n3. Running scenarios...")
    
    scenarios = [
        {
            "type": "greedy",
            "description": "Choose delivery route",
            "options": [
                {"route": "A", "distance": 10, "cost": 50},
                {"route": "B", "distance": 8, "cost": 60},
                {"route": "C", "distance": 12, "cost": 45},
            ],
            "heuristic": "distance"
        },
        {
            "type": "greedy",
            "description": "Choose service provider",
            "options": [
                {"provider": "FastCo", "distance": 5, "cost": 100},
                {"provider": "CheapCo", "distance": 15, "cost": 50},
                {"provider": "BalanceCo", "distance": 8, "cost": 75},
            ],
            "heuristic": "cost"
        },
        {
            "type": "search",
            "description": "Find path in grid",
            "start": (0, 0),
            "goal_test": lambda state: state == (5, 5),
            "get_neighbors": lambda state: [
                ((state[0]+1, state[1]), 1),
                ((state[0], state[1]+1), 1),
                ((state[0]-1, state[1]), 1),
                ((state[0], state[1]-1), 1),
            ],
            "heuristic": "manhattan"
        }
    ]
    
    summary = pattern.run(scenarios)
    
    print(f"\n4. Summary:")
    print(f"   Total Heuristics: {summary['total_heuristics']}")
    print(f"   Scenarios Executed: {summary['scenarios']}")
    
    print("\n5. Heuristic Usage:")
    for h_name, heuristic in agent.heuristics.items():
        print(f"   {h_name}: used {heuristic.usage_count} times")
    
    print("\n✓ Heuristics enabled fast approximate decisions!")
