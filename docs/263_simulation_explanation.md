# Pattern 263: Simulation Pattern - Line-by-Line Explanation

## Overview
This pattern implements environment modeling and scenario simulation with intelligent analysis using LangChain/LangGraph. It supports Monte Carlo, discrete event, and agent-based simulations with LLM-powered insights.

---

## Code Explanation

### Lines 1-18: Imports and Setup

```python
"""
Pattern 263: Simulation Pattern with LangChain/LangGraph

Purpose: Environment modeling and scenario simulation with intelligent analysis.
Provides Monte Carlo, discrete event, agent-based simulations with LLM insights.
"""
```
**Explanation**: Module docstring describing the pattern's purpose - providing comprehensive simulation capabilities with AI-powered analysis.

```python
from typing import Dict, Any, List, Optional, TypedDict
```
**Explanation**: Import type hints for better code documentation and IDE support. `TypedDict` is crucial for LangGraph state definitions.

```python
from dataclasses import dataclass, field
```
**Explanation**: Import dataclass decorators for creating structured data classes with automatic `__init__`, `__repr__`, etc.

```python
from datetime import datetime
```
**Explanation**: Import datetime for timestamping simulation results.

```python
from enum import Enum
```
**Explanation**: Import Enum for creating type-safe enumeration classes.

```python
from langchain_core.prompts import ChatPromptTemplate
```
**Explanation**: Import LangChain's prompt template system for structured LLM interactions.

```python
from langchain_openai import ChatOpenAI
```
**Explanation**: Import OpenAI chat model integration from LangChain.

```python
from langgraph.graph import StateGraph, END
```
**Explanation**: Import LangGraph's state graph workflow system. `StateGraph` creates workflows, `END` marks terminal nodes.

```python
import random
import numpy as np
```
**Explanation**: Import libraries for random number generation and numerical operations (Monte Carlo simulations).

---

### Lines 20-36: Enums Definition

```python
class SimulationType(Enum):
    """Types of simulations."""
    MONTE_CARLO = "monte_carlo"
    DISCRETE_EVENT = "discrete_event"
    AGENT_BASED = "agent_based"
    SYSTEM_DYNAMICS = "system_dynamics"
```
**Explanation**: Enum defining four simulation types:
- **MONTE_CARLO**: Random sampling-based simulations
- **DISCRETE_EVENT**: Event-driven state transitions
- **AGENT_BASED**: Multi-agent interaction modeling
- **SYSTEM_DYNAMICS**: Continuous system behavior modeling

```python
class SimulationStatus(Enum):
    """Simulation execution status."""
    INITIALIZED = "initialized"
    RUNNING = "running"
    ANALYZING = "analyzing"
    COMPLETED = "completed"
    FAILED = "failed"
```
**Explanation**: Enum tracking simulation lifecycle states from initialization through completion or failure.

---

### Lines 38-72: Dataclasses

```python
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
```
**Explanation**: Dataclass defining simulation scenario configuration:
- `scenario_id`: Unique identifier
- `name`: Human-readable name
- `simulation_type`: Type from SimulationType enum
- `initial_state`: Starting values (e.g., {"price": 100.0})
- `steps`: Number of simulation steps per iteration
- `iterations`: How many times to run the simulation
- `parameters`: Additional configuration (default empty dict)

```python
@dataclass
class SimulationMetrics:
    """Metrics from simulation run."""
    execution_time: float
    total_steps: int
    total_iterations: int
    convergence_score: float
    variance: Dict[str, float]
    stability_index: float
```
**Explanation**: Dataclass storing simulation performance metrics:
- `execution_time`: How long simulation took (seconds)
- `convergence_score`: 0.0-1.0 score indicating if simulation converged
- `variance`: Variability of each state variable
- `stability_index`: Overall stability measure

```python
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
```
**Explanation**: Complete result package containing scenario, final state, full history, metrics, and LLM-generated insights.

---

### Lines 74-87: TypedDict State Definition

```python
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
```
**Explanation**: TypedDict defining the structure of state passed between workflow nodes. This is required by LangGraph to type-check workflow state transitions. Contains all information needed throughout the simulation workflow.

---

### Lines 89-116: IntelligentSimulator Class Initialization

```python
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
```
**Explanation**: Main simulator class docstring listing all capabilities.

```python
def __init__(self, model_name: str = "gpt-4", temperature: float = 0.5):
    self.llm = ChatOpenAI(model=model_name, temperature=temperature)
    self.results: Dict[str, SimulationResult] = {}
    self.workflow = self._build_workflow()
```
**Explanation**: Initialize simulator with:
- LLM for generating insights (temperature 0.5 balances creativity and consistency)
- Results dictionary to store simulation outputs
- Compiled workflow graph

```python
    # Statistics
    self.stats = {
        "total_simulations": 0,
        "simulations_by_type": {t.value: 0 for t in SimulationType},
        "total_steps": 0,
        "total_iterations": 0,
        "avg_execution_time": 0.0
    }
```
**Explanation**: Initialize statistics tracking dictionary with counters for each simulation type and aggregate metrics.

---

### Lines 118-136: Workflow Building

```python
def _build_workflow(self) -> StateGraph:
    """Build LangGraph workflow."""
    workflow = StateGraph(SimulationState)
```
**Explanation**: Create a new StateGraph with SimulationState as the state type. This enforces type safety.

```python
    workflow.add_node("initialize", self._initialize_node)
    workflow.add_node("run_simulation", self._run_simulation_node)
    workflow.add_node("calculate_metrics", self._calculate_metrics_node)
    workflow.add_node("detect_anomalies", self._detect_anomalies_node)
    workflow.add_node("generate_insights", self._generate_insights_node)
```
**Explanation**: Add 5 nodes to the workflow graph, each pointing to a method that processes the state.

```python
    workflow.set_entry_point("initialize")
    workflow.add_edge("initialize", "run_simulation")
    workflow.add_edge("run_simulation", "calculate_metrics")
    workflow.add_edge("calculate_metrics", "detect_anomalies")
    workflow.add_edge("detect_anomalies", "generate_insights")
    workflow.add_edge("generate_insights", END)
```
**Explanation**: Define workflow execution order:
1. Start at "initialize"
2. Flow through run → metrics → anomalies → insights
3. End after insights generation

```python
    return workflow.compile()
```
**Explanation**: Compile the workflow into an executable graph. This validates the graph structure.

---

### Lines 138-146: Initialize Node

```python
def _initialize_node(self, state: SimulationState) -> SimulationState:
    """Initialize simulation state."""
    state["final_state"] = {}
    state["state_history"] = []
    state["metrics"] = {}
    state["insights"] = []
    state["anomalies"] = []
    state["recommendations"] = []
    return state
```
**Explanation**: First workflow node - initializes empty containers for results. Takes state dict, modifies it, returns modified state. This pattern is standard for all nodes.

---

### Lines 148-162: Run Simulation Node (Dispatcher)

```python
def _run_simulation_node(self, state: SimulationState) -> SimulationState:
    """Run the simulation."""
    sim_type = state["simulation_type"]
    
    if sim_type == "monte_carlo":
        result = self._run_monte_carlo(state)
    elif sim_type == "agent_based":
        result = self._run_agent_based(state)
    elif sim_type == "discrete_event":
        result = self._run_discrete_event(state)
    else:
        result = {"final_state": state["initial_state"], "history": []}
```
**Explanation**: Dispatcher node that routes to appropriate simulation method based on type. Returns simulation result dict.

```python
    state["final_state"] = result["final_state"]
    state["state_history"] = result["history"]
    return state
```
**Explanation**: Update state with simulation results and return.

---

### Lines 164-198: Monte Carlo Simulation

```python
def _run_monte_carlo(self, state: SimulationState) -> Dict[str, Any]:
    """Run Monte Carlo simulation."""
    initial = state["initial_state"]
    steps = state["steps"]
    iterations = state["iterations"]
```
**Explanation**: Extract parameters from state.

```python
    all_histories = []
    
    for _ in range(iterations):
        current = initial.copy()
        history = [current.copy()]
```
**Explanation**: Run multiple iterations, each starting from initial state. Track history for each iteration.

```python
        for _ in range(steps):
            new_state = {}
            for key, value in current.items():
                # Random walk with small variance
                change = random.gauss(0, value * 0.02)
                new_state[key] = max(0, value + change)
            
            current = new_state
            history.append(current.copy())
```
**Explanation**: For each step, apply random changes to each state variable using Gaussian distribution (mean=0, std=2% of current value). Ensure non-negative values.

```python
        all_histories.append(history)
```
**Explanation**: Store this iteration's history.

```python
    # Average across all iterations
    final_state = {}
    for key in initial.keys():
        values = [h[-1][key] for h in all_histories]
        final_state[key] = sum(values) / len(values)
```
**Explanation**: Calculate final state as average of all iterations' final values.

```python
    # Use history from first iteration for display
    return {
        "final_state": final_state,
        "history": all_histories[0]
    }
```
**Explanation**: Return averaged final state and first iteration's history for visualization.

---

### Lines 200-230: Agent-Based Simulation

```python
def _run_agent_based(self, state: SimulationState) -> Dict[str, Any]:
    """Run agent-based simulation."""
    initial = state["initial_state"]
    steps = state["steps"]
    num_agents = state["parameters"].get("num_agents", 10)
```
**Explanation**: Extract parameters, including number of agents from parameters dict (default 10).

```python
    # Initialize agents
    agents = [{key: value for key, value in initial.items()} for _ in range(num_agents)]
```
**Explanation**: Create list of agents, each with a copy of initial state.

```python
    history = [initial.copy()]
    
    for _ in range(steps):
        # Agents interact and influence each other
        for i, agent in enumerate(agents):
            for key in agent.keys():
                # Average with neighbors
                neighbors = [agents[j][key] for j in range(num_agents) if j != i]
                if neighbors:
                    influence = sum(neighbors) / len(neighbors)
                    agent[key] = 0.7 * agent[key] + 0.3 * influence
```
**Explanation**: Each step, each agent updates its state by averaging with all other agents (70% own state, 30% average of others). This simulates social influence or opinion dynamics.

```python
        # Aggregate state
        aggregate = {}
        for key in initial.keys():
            aggregate[key] = sum(a[key] for a in agents) / num_agents
        
        history.append(aggregate.copy())
```
**Explanation**: Calculate aggregate state across all agents and add to history.

```python
    return {
        "final_state": history[-1],
        "history": history
    }
```
**Explanation**: Return final aggregate state and full history.

---

### Lines 232-253: Discrete Event Simulation

```python
def _run_discrete_event(self, state: SimulationState) -> Dict[str, Any]:
    """Run discrete event simulation."""
    current = state["initial_state"].copy()
    steps = state["steps"]
    events = state["parameters"].get("events", [])
```
**Explanation**: Extract events list from parameters. Events are predefined changes at specific times.

```python
    history = [current.copy()]
    
    for step in range(steps):
        # Apply events at this step
        for event in events:
            if event.get("time") == step:
                effects = event.get("effects", {})
                for key, value in effects.items():
                    if key in current:
                        current[key] = max(0, current[key] + value)
```
**Explanation**: For each step, check if any events occur. If so, apply their effects by modifying state values.

```python
        history.append(current.copy())
```
**Explanation**: Record state after events applied.

```python
    return {
        "final_state": current,
        "history": history
    }
```
**Explanation**: Return final state and complete history.

---

### Lines 255-293: Calculate Metrics Node

```python
def _calculate_metrics_node(self, state: SimulationState) -> SimulationState:
    """Calculate simulation metrics."""
    history = state["state_history"]
    
    if not history:
        return state
```
**Explanation**: Extract history, return early if empty.

```python
    # Calculate variance for each variable
    variance = {}
    for key in state["initial_state"].keys():
        values = [h[key] for h in history if key in h]
        if len(values) > 1:
            mean_val = sum(values) / len(values)
            variance[key] = sum((v - mean_val) ** 2 for v in values) / len(values)
```
**Explanation**: Calculate variance for each state variable across all history steps. Variance measures how much values fluctuate.

```python
    # Convergence score (how stable is final state)
    if len(history) >= 10:
        recent = history[-10:]
        recent_variance = {}
        for key in state["initial_state"].keys():
            values = [h[key] for h in recent if key in h]
            if len(values) > 1:
                mean_val = sum(values) / len(values)
                recent_variance[key] = sum((v - mean_val) ** 2 for v in values) / len(values)
        
        # Lower recent variance = higher convergence
        avg_recent_var = sum(recent_variance.values()) / len(recent_variance) if recent_variance else 1.0
        convergence_score = 1.0 / (1.0 + avg_recent_var)
    else:
        convergence_score = 0.5
```
**Explanation**: Calculate convergence score (0.0-1.0) by looking at last 10 steps. Lower variance in recent history = higher convergence (system is stabilizing).

```python
    # Stability index
    avg_variance = sum(variance.values()) / len(variance) if variance else 0.0
    stability_index = 1.0 / (1.0 + avg_variance)
```
**Explanation**: Calculate overall stability as inverse of average variance. Higher stability = lower variance.

```python
    state["metrics"] = {
        "variance": variance,
        "convergence_score": convergence_score,
        "stability_index": stability_index
    }
    
    return state
```
**Explanation**: Store calculated metrics in state and return.

---

### Lines 295-325: Detect Anomalies Node

```python
def _detect_anomalies_node(self, state: SimulationState) -> SimulationState:
    """Detect anomalies in simulation results."""
    history = state["state_history"]
    anomalies = []
    
    if len(history) < 2:
        state["anomalies"] = anomalies
        return state
```
**Explanation**: Initialize anomalies list, return early if insufficient history.

```python
    # Detect sudden changes
    for i in range(1, len(history)):
        prev = history[i-1]
        curr = history[i]
        
        for key in curr.keys():
            if key in prev:
                change_pct = abs(curr[key] - prev[key]) / (prev[key] + 1e-10)
                if change_pct > 0.5:  # 50% change
                    anomalies.append(
                        f"Large change in {key} at step {i}: {prev[key]:.2f} → {curr[key]:.2f}"
                    )
```
**Explanation**: Detect anomalies by checking for large percentage changes (>50%) between consecutive steps. The `1e-10` prevents division by zero.

```python
    # Detect outliers in final state
    for key, value in state["final_state"].items():
        initial_value = state["initial_state"].get(key, 0)
        if initial_value > 0:
            final_ratio = value / initial_value
            if final_ratio > 10 or final_ratio < 0.1:
                anomalies.append(
                    f"Extreme final value for {key}: {initial_value:.2f} → {value:.2f}"
                )
```
**Explanation**: Detect outliers by comparing final values to initial values. Flag if final is >10x or <0.1x initial.

```python
    state["anomalies"] = anomalies
    return state
```
**Explanation**: Store detected anomalies and return state.

---

### Lines 327-373: Generate Insights Node (LLM-Powered)

```python
def _generate_insights_node(self, state: SimulationState) -> SimulationState:
    """Generate insights using LLM."""
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are an expert in simulation analysis and predictive modeling."),
        ("user", """Analyze this simulation result:

Simulation Type: {sim_type}
Initial State: {initial}
Final State: {final}
Convergence Score: {convergence}
Stability Index: {stability}
Anomalies: {anomalies}

Provide 3-5 key insights about the simulation behavior, patterns, and recommendations.""")
    ])
```
**Explanation**: Create LLM prompt template with system role and user message containing simulation data.

```python
    chain = prompt | self.llm
    response = chain.invoke({
        "sim_type": state["simulation_type"],
        "initial": str(state["initial_state"]),
        "final": str(state["final_state"]),
        "convergence": state["metrics"].get("convergence_score", 0),
        "stability": state["metrics"].get("stability_index", 0),
        "anomalies": ", ".join(state["anomalies"]) if state["anomalies"] else "None"
    })
```
**Explanation**: Create chain (prompt → LLM) and invoke with simulation data. LLM generates natural language insights.

```python
    # Parse response into insights
    insights_text = response.content
    insights = [line.strip() for line in insights_text.split('\n') if line.strip()]
    
    state["insights"] = insights[:5]  # Limit to 5 insights
```
**Explanation**: Parse LLM response by splitting into lines, removing empty lines, and limiting to 5 insights.

```python
    # Generate recommendations
    state["recommendations"] = [
        "Review anomalies" if state["anomalies"] else "No anomalies detected",
        f"Convergence score: {state['metrics'].get('convergence_score', 0):.2f}",
        f"System stability: {state['metrics'].get('stability_index', 0):.2f}"
    ]
    
    return state
```
**Explanation**: Generate simple recommendations based on detected anomalies and metrics, then return state.

---

### Lines 375-431: Simulate Method (Main Entry Point)

```python
def simulate(self, scenario: SimulationScenario) -> SimulationResult:
    """Run simulation through workflow."""
    start_time = time.time()
```
**Explanation**: Main method to run simulation. Start timing.

```python
    # Create initial state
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
```
**Explanation**: Create initial state dict from scenario parameters. This is the starting state for the workflow.

```python
    # Run workflow
    final_state = self.workflow.invoke(initial_state)
```
**Explanation**: Execute the workflow graph. This runs through all nodes: initialize → run → metrics → anomalies → insights.

```python
    execution_time = time.time() - start_time
```
**Explanation**: Calculate total execution time.

```python
    # Create result object
    metrics = SimulationMetrics(
        execution_time=execution_time,
        total_steps=scenario.steps,
        total_iterations=scenario.iterations,
        convergence_score=final_state["metrics"].get("convergence_score", 0.0),
        variance=final_state["metrics"].get("variance", {}),
        stability_index=final_state["metrics"].get("stability_index", 0.0)
    )
```
**Explanation**: Create metrics dataclass from workflow output and timing data.

```python
    result = SimulationResult(
        scenario=scenario,
        final_state=final_state["final_state"],
        state_history=final_state["state_history"],
        metrics=metrics,
        insights=final_state["insights"],
        anomalies=final_state["anomalies"],
        recommendations=final_state["recommendations"]
    )
```
**Explanation**: Create complete result object with all simulation data.

```python
    # Store result
    self.results[scenario.scenario_id] = result
    
    # Update statistics
    self.stats["total_simulations"] += 1
    self.stats["simulations_by_type"][scenario.simulation_type.value] += 1
    self.stats["total_steps"] += scenario.steps
    self.stats["total_iterations"] += scenario.iterations
    self.stats["avg_execution_time"] = (
        (self.stats["avg_execution_time"] * (self.stats["total_simulations"] - 1) + execution_time)
        / self.stats["total_simulations"]
    )
```
**Explanation**: Store result and update running statistics, including rolling average execution time.

```python
    return result
```
**Explanation**: Return complete simulation result.

---

### Lines 433-475: SimulationPattern Coordinator

```python
class SimulationPattern:
    """
    Comprehensive Simulation Pattern coordinator with LangChain/LangGraph.
    """
    
    def __init__(self, model_name: str = "gpt-4"):
        self.simulator = IntelligentSimulator(model_name)
```
**Explanation**: Coordinator class that wraps the simulator. Simplifies API for end users.

```python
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
        """Create a simulation scenario."""
        return SimulationScenario(
            scenario_id=scenario_id,
            name=name,
            simulation_type=simulation_type,
            initial_state=initial_state,
            steps=steps,
            iterations=iterations,
            parameters=parameters or {}
        )
```
**Explanation**: Factory method to create scenario objects with proper defaults.

```python
    def run_simulation(self, scenario: SimulationScenario) -> SimulationResult:
        """Run a simulation."""
        return self.simulator.simulate(scenario)
```
**Explanation**: Delegate to simulator's simulate method.

```python
    def get_statistics(self) -> Dict[str, Any]:
        """Get simulation statistics."""
        return self.simulator.get_statistics()
```
**Explanation**: Expose simulator's statistics.

---

### Lines 477-592: Demo Code

```python
if __name__ == "__main__":
    print("=== Simulation Pattern with LangChain/LangGraph Demo ===\n")
```
**Explanation**: Demo section only runs when file is executed directly (not imported).

```python
    print("Scenario 1: Monte Carlo Simulation")
    print("-" * 50)
    pattern = SimulationPattern(model_name="gpt-4")
```
**Explanation**: Create pattern instance with GPT-4 model.

```python
    # Create Monte Carlo scenario
    mc_scenario = pattern.create_scenario(
        scenario_id="mc-001",
        name="Market Price Simulation",
        simulation_type=SimulationType.MONTE_CARLO,
        initial_state={"price": 100.0, "volume": 1000.0, "volatility": 0.2},
        steps=50,
        iterations=100
    )
```
**Explanation**: Create Monte Carlo scenario simulating market prices with initial price $100, volume 1000, volatility 0.2. Run 50 steps, 100 iterations.

```python
    print(f"Running {mc_scenario.name}...")
    result1 = pattern.run_simulation(mc_scenario)
```
**Explanation**: Execute simulation and get results.

```python
    print(f"\nFinal State:")
    for key, value in result1.final_state.items():
        print(f"  {key}: {value:.2f}")
```
**Explanation**: Display final state values formatted to 2 decimal places.

```python
    print(f"\nMetrics:")
    print(f"  Execution Time: {result1.metrics.execution_time:.3f}s")
    print(f"  Convergence Score: {result1.metrics.convergence_score:.3f}")
    print(f"  Stability Index: {result1.metrics.stability_index:.3f}")
```
**Explanation**: Display key metrics.

```python
    if result1.anomalies:
        print(f"\nAnomalies Detected:")
        for anomaly in result1.anomalies:
            print(f"  - {anomaly}")
```
**Explanation**: Display any detected anomalies.

```python
    if result1.insights:
        print(f"\nLLM Insights:")
        for insight in result1.insights:
            print(f"  - {insight}")
```
**Explanation**: Display LLM-generated insights.

The demo continues with two more scenarios (agent-based opinion dynamics and discrete event queue management), demonstrating different simulation types, then displays aggregate statistics showing total simulations run, steps simulated, and average execution time.

---

## Key Design Patterns

1. **State Machine Pattern**: Workflow progresses through defined states
2. **Strategy Pattern**: Different simulation algorithms selected at runtime
3. **Chain of Responsibility**: Workflow nodes process state sequentially
4. **Observer Pattern**: Statistics tracking observes all simulations
5. **Template Method**: Common workflow structure with variable implementations

## Performance Considerations

- **Monte Carlo**: O(iterations × steps × variables) complexity
- **Agent-Based**: O(steps × agents²) due to pairwise interactions
- **Discrete Event**: O(steps × events) - most efficient for sparse events
- **Memory**: Stores full history - O(steps × variables)

## Extension Points

1. Add new simulation types by implementing `_run_<type>` method
2. Customize metrics in `_calculate_metrics_node`
3. Enhance anomaly detection in `_detect_anomalies_node`
4. Modify LLM prompts for domain-specific insights
5. Add visualization nodes to workflow
