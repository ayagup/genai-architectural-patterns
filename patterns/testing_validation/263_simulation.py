"""
Pattern 263: Simulation

Purpose: Environment modeling and scenario simulation with state transitions and outcome analysis.
Simulates complex systems and scenarios for testing and prediction.
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from collections import defaultdict
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
import random


class SimulationType(Enum):
    """Types of simulations."""
    MONTE_CARLO = "monte_carlo"  # Random sampling
    DISCRETE_EVENT = "discrete_event"  # Event-based
    AGENT_BASED = "agent_based"  # Multi-agent
    SYSTEM_DYNAMICS = "system_dynamics"  # System behavior
    SCENARIO = "scenario"  # What-if scenarios


@dataclass
class SimulationEnvironment:
    """Simulation environment configuration."""
    name: str
    variables: Dict[str, float]  # State variables
    parameters: Dict[str, Any]  # Fixed parameters
    constraints: List[str] = field(default_factory=list)


@dataclass
class SimulationScenario:
    """Simulation scenario."""
    name: str
    description: str
    simulation_type: SimulationType
    initial_state: Dict[str, float]
    steps: int = 100
    iterations: int = 1


@dataclass
class SimulationResult:
    """Simulation result."""
    scenario: SimulationScenario
    final_state: Dict[str, float]
    state_history: List[Dict[str, float]]
    metrics: Dict[str, Any]
    execution_time: float


class SimulationAgent:
    """
    Simulation Agent - Environment modeling and scenario testing.
    
    Features:
    - Monte Carlo simulation
    - Discrete event simulation
    - Agent-based modeling
    - System dynamics
    - Scenario analysis
    - State tracking
    - Outcome prediction
    - Statistical analysis
    """
    
    def __init__(self, name: str):
        self.name = name
        self.llm = ChatOpenAI(model="gpt-4", temperature=0.7)
        
        # Simulation registry
        self.environments: Dict[str, SimulationEnvironment] = {}
        self.scenarios: List[SimulationScenario] = []
        self.results: List[SimulationResult] = []
        
        # Statistics
        self.statistics: Dict[str, Any] = {
            "total_simulations": 0,
            "simulation_types": {t.value: 0 for t in SimulationType},
            "total_steps": 0,
            "avg_steps": 0.0
        }
    
    def create_environment(
        self,
        name: str,
        variables: Dict[str, float],
        parameters: Dict[str, Any] = None
    ) -> SimulationEnvironment:
        """Create a simulation environment."""
        
        env = SimulationEnvironment(
            name=name,
            variables=variables,
            parameters=parameters or {}
        )
        
        self.environments[name] = env
        
        return env
    
    def run_monte_carlo(
        self,
        scenario: SimulationScenario
    ) -> SimulationResult:
        """Run Monte Carlo simulation."""
        
        start_time = datetime.now()
        state_history = []
        final_states = []
        
        # Run multiple iterations
        for _ in range(scenario.iterations):
            state = scenario.initial_state.copy()
            iteration_history = []
            
            # Simulate steps
            for step in range(scenario.steps):
                # Apply random variations
                for key in state:
                    # Random walk with bounds
                    change = random.gauss(0, 0.1)  # Mean 0, std 0.1
                    state[key] = max(0, state[key] + change)
                
                iteration_history.append(state.copy())
            
            final_states.append(state.copy())
            if len(state_history) < scenario.steps:
                state_history = iteration_history
        
        # Calculate average final state
        avg_final_state = {}
        if final_states:
            for key in final_states[0].keys():
                avg_final_state[key] = sum(s[key] for s in final_states) / len(final_states)
        
        # Calculate metrics
        metrics = {
            "iterations": scenario.iterations,
            "convergence": self._calculate_convergence(final_states),
            "variance": self._calculate_variance(final_states)
        }
        
        execution_time = (datetime.now() - start_time).total_seconds()
        
        # Update statistics
        self.statistics["total_simulations"] += 1
        self.statistics["simulation_types"][scenario.simulation_type.value] += 1
        self.statistics["total_steps"] += scenario.steps * scenario.iterations
        
        result = SimulationResult(
            scenario=scenario,
            final_state=avg_final_state,
            state_history=state_history,
            metrics=metrics,
            execution_time=execution_time
        )
        
        self.results.append(result)
        
        return result
    
    def run_discrete_event(
        self,
        scenario: SimulationScenario,
        events: List[Dict[str, Any]]
    ) -> SimulationResult:
        """Run discrete event simulation."""
        
        start_time = datetime.now()
        state = scenario.initial_state.copy()
        state_history = [state.copy()]
        
        # Sort events by time
        sorted_events = sorted(events, key=lambda e: e.get("time", 0))
        
        current_time = 0
        for event in sorted_events:
            event_time = event.get("time", current_time)
            
            # Apply event effects
            if "effects" in event:
                for key, value in event["effects"].items():
                    if key in state:
                        state[key] += value
            
            state_history.append(state.copy())
            current_time = event_time
        
        metrics = {
            "events_processed": len(events),
            "final_time": current_time
        }
        
        execution_time = (datetime.now() - start_time).total_seconds()
        
        self.statistics["total_simulations"] += 1
        self.statistics["simulation_types"][scenario.simulation_type.value] += 1
        
        result = SimulationResult(
            scenario=scenario,
            final_state=state,
            state_history=state_history,
            metrics=metrics,
            execution_time=execution_time
        )
        
        self.results.append(result)
        
        return result
    
    def run_agent_based(
        self,
        scenario: SimulationScenario,
        num_agents: int = 10
    ) -> SimulationResult:
        """Run agent-based simulation."""
        
        start_time = datetime.now()
        
        # Initialize agents
        agents = [scenario.initial_state.copy() for _ in range(num_agents)]
        state_history = []
        
        # Simulate interactions
        for step in range(scenario.steps):
            # Agent interactions
            for i, agent in enumerate(agents):
                # Simple interaction: influenced by neighbors
                if i > 0:
                    for key in agent:
                        agent[key] = (agent[key] + agents[i-1][key]) / 2
            
            # Record aggregate state
            aggregate_state = {}
            for key in agents[0].keys():
                aggregate_state[key] = sum(a[key] for a in agents) / len(agents)
            
            state_history.append(aggregate_state.copy())
        
        metrics = {
            "num_agents": num_agents,
            "steps": scenario.steps
        }
        
        execution_time = (datetime.now() - start_time).total_seconds()
        
        self.statistics["total_simulations"] += 1
        self.statistics["simulation_types"][scenario.simulation_type.value] += 1
        self.statistics["total_steps"] += scenario.steps
        
        result = SimulationResult(
            scenario=scenario,
            final_state=state_history[-1] if state_history else {},
            state_history=state_history,
            metrics=metrics,
            execution_time=execution_time
        )
        
        self.results.append(result)
        
        return result
    
    def _calculate_convergence(self, states: List[Dict[str, float]]) -> float:
        """Calculate convergence score."""
        if len(states) < 2:
            return 1.0
        
        # Simple convergence: variance of final values
        variances = []
        for key in states[0].keys():
            values = [s[key] for s in states]
            if values:
                variance = sum((v - sum(values)/len(values))**2 for v in values) / len(values)
                variances.append(variance)
        
        # Lower variance = higher convergence
        avg_variance = sum(variances) / len(variances) if variances else 0
        return max(0, 1 - avg_variance)
    
    def _calculate_variance(self, states: List[Dict[str, float]]) -> Dict[str, float]:
        """Calculate variance for each variable."""
        if not states:
            return {}
        
        variance = {}
        for key in states[0].keys():
            values = [s[key] for s in states]
            mean = sum(values) / len(values)
            var = sum((v - mean)**2 for v in values) / len(values)
            variance[key] = var
        
        return variance
    
    def analyze_sensitivity(
        self,
        scenario: SimulationScenario,
        variable: str,
        range_values: List[float]
    ) -> Dict[str, Any]:
        """Perform sensitivity analysis."""
        
        results = []
        
        for value in range_values:
            # Create modified scenario
            modified_initial = scenario.initial_state.copy()
            modified_initial[variable] = value
            
            modified_scenario = SimulationScenario(
                name=f"{scenario.name}_sensitivity",
                description=f"Sensitivity test for {variable}={value}",
                simulation_type=scenario.simulation_type,
                initial_state=modified_initial,
                steps=scenario.steps,
                iterations=scenario.iterations
            )
            
            # Run simulation
            result = self.run_monte_carlo(modified_scenario)
            results.append({
                "input_value": value,
                "output_state": result.final_state
            })
        
        return {
            "variable": variable,
            "test_range": range_values,
            "results": results
        }
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get simulation statistics."""
        
        if self.statistics["total_simulations"] > 0:
            self.statistics["avg_steps"] = (
                self.statistics["total_steps"] / self.statistics["total_simulations"]
            )
        
        return {
            "name": self.name,
            **self.statistics
        }


class SimulationPattern:
    """
    Simulation Pattern - Manage simulation agents.
    
    Coordinates multiple simulation agents for complex modeling.
    """
    
    def __init__(self):
        self.agents: Dict[str, SimulationAgent] = {}
    
    def create_agent(self, name: str) -> SimulationAgent:
        """Create a new simulation agent."""
        agent = SimulationAgent(name)
        self.agents[name] = agent
        print(f"   Created simulation agent: {name}")
        return agent
    
    def run(
        self,
        agent_name: str,
        scenario: SimulationScenario,
        **kwargs
    ) -> Dict[str, Any]:
        """Run simulation."""
        if agent_name not in self.agents:
            return {"error": f"Agent {agent_name} not found"}
        
        agent = self.agents[agent_name]
        
        # Run appropriate simulation type
        if scenario.simulation_type == SimulationType.MONTE_CARLO:
            result = agent.run_monte_carlo(scenario)
        elif scenario.simulation_type == SimulationType.DISCRETE_EVENT:
            events = kwargs.get("events", [])
            result = agent.run_discrete_event(scenario, events)
        elif scenario.simulation_type == SimulationType.AGENT_BASED:
            num_agents = kwargs.get("num_agents", 10)
            result = agent.run_agent_based(scenario, num_agents)
        else:
            result = agent.run_monte_carlo(scenario)
        
        print(f"\n=== Simulation by {agent_name} ===")
        print(f"Scenario: {result.scenario.name}")
        print(f"Type: {result.scenario.simulation_type.value}")
        print(f"Steps: {result.scenario.steps}")
        print(f"Execution Time: {result.execution_time:.3f}s\n")
        
        print("Final State:")
        for key, value in result.final_state.items():
            print(f"  {key}: {value:.4f}")
        
        print(f"\nMetrics:")
        for key, value in result.metrics.items():
            print(f"  {key}: {value}")
        
        return {
            "agent": agent_name,
            "scenario": result.scenario.name,
            "final_state": result.final_state,
            "metrics": result.metrics,
            "statistics": agent.get_statistics()
        }


# Example usage
if __name__ == "__main__":
    print("=== Simulation Agent Pattern Demo ===\n")
    
    # Create pattern
    pattern = SimulationPattern()
    
    # Create agent
    print("1. Setting up simulation agent...")
    simulator = pattern.create_agent("SystemSimulator")
    
    # Create Monte Carlo scenario
    print("\n2. Running Monte Carlo simulation...")
    
    mc_scenario = SimulationScenario(
        name="Market Price Simulation",
        description="Simulate market price fluctuations",
        simulation_type=SimulationType.MONTE_CARLO,
        initial_state={"price": 100.0, "volume": 1000.0},
        steps=50,
        iterations=100
    )
    
    result1 = pattern.run("SystemSimulator", mc_scenario)
    
    print("\n" + "="*60 + "\n")
    
    # Run agent-based simulation
    print("3. Running agent-based simulation...")
    
    ab_scenario = SimulationScenario(
        name="Opinion Dynamics",
        description="Simulate opinion spread in population",
        simulation_type=SimulationType.AGENT_BASED,
        initial_state={"opinion": 0.5, "confidence": 0.8},
        steps=30,
        iterations=1
    )
    
    result2 = pattern.run("SystemSimulator", ab_scenario, num_agents=20)
    
    # Print final statistics
    print("\n" + "="*60)
    print("\n4. Final Statistics:")
    stats = result2["statistics"]
    for key, value in stats.items():
        print(f"   {key}: {value}")
    
    print("\n✓ Comprehensive simulation with environment modeling complete!")
