"""
Pattern 263: Simulation Pattern with LangChain/LangGraph

Purpose: Environment modeling and scenario simulation with intelligent analysis.
Provides Monte Carlo, discrete event, agent-based simulations with LLM insights.
"""

from typing import Dict, Any, List, Optional, TypedDict
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END
import random
import statistics
import time


class SimulationType(Enum):
    """Types of simulations."""
    MONTE_CARLO = "monte_carlo"
    DISCRETE_EVENT = "discrete_event"
    AGENT_BASED = "agent_based"
    SYSTEM_DYNAMICS = "system_dynamics"


class SimulationStatus(Enum):
    """Simulation execution status."""
    INITIALIZED = "initialized"
    RUNNING = "running"
    ANALYZING = "analyzing"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class SimulationScenario:
    """Simulation scenario configuration."""
    scenario_id: str
    name: str
    simulation_type: SimulationType
    initial_state: Dict[str, float]
    steps: int = 100
    iterations: int = 10
    parameters: Dict[str, Any] = field(default_factory=dict)


@dataclass
class SimulationMetrics:
    """Metrics from simulation run."""
    execution_time: float
    total_steps: int
    total_iterations: int
    convergence_score: float
    variance: Dict[str, float]
    stability_index: float


@dataclass
class SimulationResult:
    """Complete simulation result."""
    scenario: SimulationScenario
    final_state: Dict[str, float]
    state_history: List[Dict[str, float]]
    metrics: SimulationMetrics
    insights: List[str]
    anomalies: List[str]
    recommendations: List[str]


class SimulationState(TypedDict):
    """State for simulation workflow."""
    scenario_id: str
    simulation_type: str
    initial_state: Dict[str, float]
    steps: int
    iterations: int
    parameters: Dict[str, Any]
    final_state: Dict[str, float]
    state_history: List[Dict[str, float]]
    metrics: Dict[str, Any]
    insights: List[str]
    anomalies: List[str]
    recommendations: List[str]


class IntelligentSimulator:
    """
    Intelligent Simulator with LangGraph workflow integration.
    
    Features:
    - Monte Carlo simulation
    - Discrete event simulation
    - Agent-based modeling
    - LLM-powered pattern detection
    - Anomaly detection
    - Predictive insights
    """
    
    def __init__(self, model_name: str = "gpt-4", temperature: float = 0.5):
        self.llm = ChatOpenAI(model=model_name, temperature=temperature)
        self.results: Dict[str, SimulationResult] = {}
        self.workflow = self._build_workflow()
        
        # Statistics
        self.stats = {
            "total_simulations": 0,
            "simulations_by_type": {t.value: 0 for t in SimulationType},
            "total_steps": 0,
            "total_iterations": 0,
            "avg_execution_time": 0.0
        }
    
    def _build_workflow(self) -> StateGraph:
        """Build LangGraph workflow."""
        workflow = StateGraph(SimulationState)
        
        workflow.add_node("initialize", self._initialize_node)
        workflow.add_node("run_simulation", self._run_simulation_node)
        workflow.add_node("calculate_metrics", self._calculate_metrics_node)
        workflow.add_node("detect_anomalies", self._detect_anomalies_node)
        workflow.add_node("generate_insights", self._generate_insights_node)
        
        workflow.set_entry_point("initialize")
        workflow.add_edge("initialize", "run_simulation")
        workflow.add_edge("run_simulation", "calculate_metrics")
        workflow.add_edge("calculate_metrics", "detect_anomalies")
        workflow.add_edge("detect_anomalies", "generate_insights")
        workflow.add_edge("generate_insights", END)
        
        return workflow.compile()
    
    def _initialize_node(self, state: SimulationState) -> SimulationState:
        """Initialize simulation state."""
        state["final_state"] = {}
        state["state_history"] = []
        state["metrics"] = {}
        state["insights"] = []
        state["anomalies"] = []
        state["recommendations"] = []
        return state
    
    def _run_simulation_node(self, state: SimulationState) -> SimulationState:
        """Run the simulation."""
        sim_type = state["simulation_type"]
        
        if sim_type == SimulationType.MONTE_CARLO.value:
            result = self._run_monte_carlo(state)
        elif sim_type == SimulationType.AGENT_BASED.value:
            result = self._run_agent_based(state)
        elif sim_type == SimulationType.DISCRETE_EVENT.value:
            result = self._run_discrete_event(state)
        else:
            result = self._run_monte_carlo(state)
        
        state["final_state"] = result["final_state"]
        state["state_history"] = result["state_history"]
        
        return state
    
    def _run_monte_carlo(self, state: SimulationState) -> Dict[str, Any]:
        """Run Monte Carlo simulation."""
        initial = state["initial_state"]
        steps = state["steps"]
        iterations = state["iterations"]
        
        all_final_states = []
        state_history = []
        
        for _ in range(iterations):
            current_state = initial.copy()
            iteration_history = [current_state.copy()]
            
            for step in range(steps):
                # Apply random variations
                for key in current_state:
                    variation = random.gauss(0, 0.05)  # 5% std dev
                    current_state[key] = max(0, current_state[key] * (1 + variation))
                
                iteration_history.append(current_state.copy())
            
            all_final_states.append(current_state.copy())
            if not state_history:
                state_history = iteration_history
        
        # Calculate average final state
        final_state = {}
        for key in initial.keys():
            values = [s[key] for s in all_final_states]
            final_state[key] = statistics.mean(values)
        
        return {
            "final_state": final_state,
            "state_history": state_history,
            "all_final_states": all_final_states
        }
    
    def _run_agent_based(self, state: SimulationState) -> Dict[str, Any]:
        """Run agent-based simulation."""
        initial = state["initial_state"]
        steps = state["steps"]
        num_agents = state["parameters"].get("num_agents", 10)
        
        # Initialize agents
        agents = [initial.copy() for _ in range(num_agents)]
        state_history = []
        
        for step in range(steps):
            # Agent interactions
            for i in range(len(agents)):
                # Influence from neighbors
                if i > 0 and i < len(agents) - 1:
                    for key in agents[i]:
                        neighbor_avg = (agents[i-1][key] + agents[i+1][key]) / 2
                        agents[i][key] = (agents[i][key] + neighbor_avg) / 2
            
            # Record aggregate state
            aggregate = {}
            for key in initial.keys():
                aggregate[key] = statistics.mean(a[key] for a in agents)
            state_history.append(aggregate)
        
        final_state = state_history[-1] if state_history else initial.copy()
        
        return {
            "final_state": final_state,
            "state_history": state_history
        }
    
    def _run_discrete_event(self, state: SimulationState) -> Dict[str, Any]:
        """Run discrete event simulation."""
        current_state = state["initial_state"].copy()
        events = state["parameters"].get("events", [])
        state_history = [current_state.copy()]
        
        # Sort events by time
        sorted_events = sorted(events, key=lambda e: e.get("time", 0))
        
        for event in sorted_events:
            # Apply event effects
            if "effects" in event:
                for key, delta in event["effects"].items():
                    if key in current_state:
                        current_state[key] += delta
            
            state_history.append(current_state.copy())
        
        return {
            "final_state": current_state,
            "state_history": state_history
        }
    
    def _calculate_metrics_node(self, state: SimulationState) -> SimulationState:
        """Calculate simulation metrics."""
        history = state["state_history"]
        
        if not history:
            return state
        
        # Calculate variance
        variance = {}
        for key in state["initial_state"].keys():
            values = [s[key] for s in history if key in s]
            if values:
                variance[key] = statistics.variance(values) if len(values) > 1 else 0.0
        
        # Calculate convergence (lower variance at end = higher convergence)
        if len(history) > 10:
            recent_variance = {}
            for key in state["initial_state"].keys():
                recent_values = [s[key] for s in history[-10:] if key in s]
                if recent_values:
                    recent_variance[key] = statistics.variance(recent_values) if len(recent_values) > 1 else 0.0
            
            avg_variance = statistics.mean(recent_variance.values()) if recent_variance else 0
            convergence = max(0, 1 - min(avg_variance, 1.0))
        else:
            convergence = 0.5
        
        # Stability index
        stability = convergence
        
        state["metrics"] = {
            "variance": variance,
            "convergence_score": convergence,
            "stability_index": stability,
            "total_steps": len(history),
            "total_iterations": state["iterations"]
        }
        
        return state
    
    def _detect_anomalies_node(self, state: SimulationState) -> SimulationState:
        """Detect anomalies in simulation results."""
        history = state["state_history"]
        anomalies = []
        
        if len(history) < 5:
            state["anomalies"] = anomalies
            return state
        
        # Detect sudden changes
        for key in state["initial_state"].keys():
            values = [s[key] for s in history if key in s]
            
            for i in range(1, len(values)):
                change_pct = abs(values[i] - values[i-1]) / values[i-1] if values[i-1] != 0 else 0
                if change_pct > 0.5:  # 50% change
                    anomalies.append(f"Sudden change in {key} at step {i}: {change_pct*100:.1f}%")
        
        # Detect extreme values
        for key in state["initial_state"].keys():
            values = [s[key] for s in history if key in s]
            if values:
                mean_val = statistics.mean(values)
                std_val = statistics.stdev(values) if len(values) > 1 else 0
                
                for i, val in enumerate(values):
                    if std_val > 0 and abs(val - mean_val) > 3 * std_val:
                        anomalies.append(f"Outlier in {key} at step {i}: {val:.2f}")
        
        state["anomalies"] = anomalies[:5]  # Limit to 5
        return state
    
    def _generate_insights_node(self, state: SimulationState) -> SimulationState:
        """Generate AI insights from simulation."""
        final_state = state["final_state"]
        initial_state = state["initial_state"]
        metrics = state["metrics"]
        anomalies = state["anomalies"]
        
        # Use LLM for insights
        prompt = ChatPromptTemplate.from_template(
            "Analyze this simulation result:\n"
            "Type: {sim_type}\n"
            "Initial State: {initial}\n"
            "Final State: {final}\n"
            "Convergence: {convergence:.2f}\n"
            "Anomalies: {anomalies}\n\n"
            "Provide 3 key insights about the simulation behavior."
        )
        
        chain = prompt | self.llm
        response = chain.invoke({
            "sim_type": state["simulation_type"],
            "initial": str(initial_state),
            "final": str(final_state),
            "convergence": metrics.get("convergence_score", 0),
            "anomalies": str(anomalies)
        })
        
        insights_text = str(response.content)
        insights = [insights_text[:200]]
        
        # Generate recommendations
        recommendations = []
        
        if metrics.get("convergence_score", 0) < 0.5:
            recommendations.append("Consider increasing iterations for better convergence")
        
        if len(anomalies) > 3:
            recommendations.append("High number of anomalies detected - review simulation parameters")
        
        for key, var in metrics.get("variance", {}).items():
            if var > 1.0:
                recommendations.append(f"High variance in {key} - consider stabilization measures")
        
        state["insights"] = insights
        state["recommendations"] = recommendations
        
        return state
    
    def simulate(self, scenario: SimulationScenario) -> SimulationResult:
        """Run simulation with workflow."""
        start_time = time.time()
        
        initial_state: SimulationState = {
            "scenario_id": scenario.scenario_id,
            "simulation_type": scenario.simulation_type.value,
            "initial_state": scenario.initial_state,
            "steps": scenario.steps,
            "iterations": scenario.iterations,
            "parameters": scenario.parameters,
            "final_state": {},
            "state_history": [],
            "metrics": {},
            "insights": [],
            "anomalies": [],
            "recommendations": []
        }
        
        # Run workflow
        result_state = self.workflow.invoke(initial_state)
        
        execution_time = time.time() - start_time
        
        # Create result
        metrics = SimulationMetrics(
            execution_time=execution_time,
            total_steps=result_state["metrics"].get("total_steps", 0),
            total_iterations=result_state["metrics"].get("total_iterations", 0),
            convergence_score=result_state["metrics"].get("convergence_score", 0.0),
            variance=result_state["metrics"].get("variance", {}),
            stability_index=result_state["metrics"].get("stability_index", 0.0)
        )
        
        result = SimulationResult(
            scenario=scenario,
            final_state=result_state["final_state"],
            state_history=result_state["state_history"],
            metrics=metrics,
            insights=result_state["insights"],
            anomalies=result_state["anomalies"],
            recommendations=result_state["recommendations"]
        )
        
        self.results[scenario.scenario_id] = result
        
        # Update stats
        self.stats["total_simulations"] += 1
        self.stats["simulations_by_type"][scenario.simulation_type.value] += 1
        self.stats["total_steps"] += scenario.steps
        self.stats["total_iterations"] += scenario.iterations
        
        if self.stats["total_simulations"] > 0:
            total_time = self.stats["avg_execution_time"] * (self.stats["total_simulations"] - 1) + execution_time
            self.stats["avg_execution_time"] = total_time / self.stats["total_simulations"]
        
        return result
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get simulation statistics."""
        return {
            **self.stats,
            "total_results_stored": len(self.results)
        }


class SimulationPattern:
    """
    Comprehensive Simulation Pattern coordinator with LangChain/LangGraph.
    """
    
    def __init__(self, model_name: str = "gpt-4"):
        self.simulator = IntelligentSimulator(model_name=model_name)
    
    def create_scenario(
        self,
        scenario_id: str,
        name: str,
        simulation_type: SimulationType,
        initial_state: Dict[str, float],
        steps: int = 100,
        iterations: int = 10,
        parameters: Optional[Dict[str, Any]] = None
    ) -> SimulationScenario:
        """Create simulation scenario."""
        return SimulationScenario(
            scenario_id=scenario_id,
            name=name,
            simulation_type=simulation_type,
            initial_state=initial_state,
            steps=steps,
            iterations=iterations,
            parameters=parameters or {}
        )
    
    def run_simulation(self, scenario: SimulationScenario) -> SimulationResult:
        """Run simulation."""
        return self.simulator.simulate(scenario)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics."""
        return self.simulator.get_statistics()


if __name__ == "__main__":
    print("=== Simulation Pattern with LangChain/LangGraph Demo ===\n")
    
    print("Scenario 1: Monte Carlo Simulation")
    print("-" * 50)
    pattern = SimulationPattern(model_name="gpt-4")
    
    # Create Monte Carlo scenario
    mc_scenario = pattern.create_scenario(
        scenario_id="mc-001",
        name="Market Price Simulation",
        simulation_type=SimulationType.MONTE_CARLO,
        initial_state={"price": 100.0, "volume": 1000.0, "volatility": 0.2},
        steps=50,
        iterations=100
    )
    
    print(f"Running {mc_scenario.name}...")
    result1 = pattern.run_simulation(mc_scenario)
    
    print(f"\nFinal State:")
    for key, value in result1.final_state.items():
        print(f"  {key}: {value:.2f}")
    
    print(f"\nMetrics:")
    print(f"  Execution Time: {result1.metrics.execution_time:.3f}s")
    print(f"  Convergence Score: {result1.metrics.convergence_score:.3f}")
    print(f"  Stability Index: {result1.metrics.stability_index:.3f}")
    
    if result1.anomalies:
        print(f"\nAnomalies Detected: {len(result1.anomalies)}")
        for anomaly in result1.anomalies[:3]:
            print(f"  - {anomaly}")
    
    if result1.insights:
        print(f"\nAI Insights:")
        for insight in result1.insights:
            print(f"  {insight}")
    
    if result1.recommendations:
        print(f"\nRecommendations:")
        for rec in result1.recommendations:
            print(f"  - {rec}")
    
    print("\n" + "=" * 50)
    print("\nScenario 2: Agent-Based Simulation")
    print("-" * 50)
    
    ab_scenario = pattern.create_scenario(
        scenario_id="ab-001",
        name="Opinion Dynamics",
        simulation_type=SimulationType.AGENT_BASED,
        initial_state={"opinion": 0.5, "confidence": 0.8},
        steps=30,
        iterations=1,
        parameters={"num_agents": 20}
    )
    
    print(f"Running {ab_scenario.name}...")
    result2 = pattern.run_simulation(ab_scenario)
    
    print(f"\nFinal State:")
    for key, value in result2.final_state.items():
        print(f"  {key}: {value:.2f}")
    
    print(f"\nMetrics:")
    print(f"  Execution Time: {result2.metrics.execution_time:.3f}s")
    print(f"  Total Steps: {result2.metrics.total_steps}")
    
    print("\n" + "=" * 50)
    print("\nScenario 3: Discrete Event Simulation")
    print("-" * 50)
    
    events = [
        {"time": 5, "effects": {"queue_length": 10}},
        {"time": 10, "effects": {"queue_length": -5}},
        {"time": 15, "effects": {"queue_length": 8}},
        {"time": 20, "effects": {"queue_length": -12}}
    ]
    
    de_scenario = pattern.create_scenario(
        scenario_id="de-001",
        name="Queue Management",
        simulation_type=SimulationType.DISCRETE_EVENT,
        initial_state={"queue_length": 0.0, "throughput": 100.0},
        steps=25,
        iterations=1,
        parameters={"events": events}
    )
    
    print(f"Running {de_scenario.name}...")
    result3 = pattern.run_simulation(de_scenario)
    
    print(f"\nFinal State:")
    for key, value in result3.final_state.items():
        print(f"  {key}: {value:.2f}")
    
    print("\n" + "=" * 50)
    print("\nStatistics")
    print("-" * 50)
    
    stats = pattern.get_statistics()
    print(f"Total Simulations: {stats['total_simulations']}")
    print(f"Total Steps Simulated: {stats['total_steps']}")
    print(f"Total Iterations: {stats['total_iterations']}")
    print(f"Average Execution Time: {stats['avg_execution_time']:.3f}s")
    
    print(f"\nSimulations by Type:")
    for sim_type, count in stats['simulations_by_type'].items():
        if count > 0:
            print(f"  {sim_type}: {count}")
    
    print("\n" + "=" * 50)
    print("Simulation pattern demonstration complete!")
    print("=" * 50)
