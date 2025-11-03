"""
Pattern 104: Perception-Action Loop Pattern

Continuous cycle of perceiving environment, processing information,
deciding actions, executing, and repeating. Core pattern for embodied agents.
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END
from typing_extensions import TypedDict


class LoopPhase(Enum):
    """Phases in perception-action loop."""
    PERCEIVE = "perceive"
    PROCESS = "process"
    DECIDE = "decide"
    ACT = "act"


@dataclass
class Percept:
    """Perceived information from environment."""
    sensor_type: str
    data: Any
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class Decision:
    """Decision made by agent."""
    action_type: str
    parameters: Dict[str, Any]
    reasoning: str


@dataclass
class ActionResult:
    """Result of action execution."""
    success: bool
    outcome: str
    new_state: Any


class PerceptionActionAgent:
    """Agent that operates in perception-action loop."""
    
    def __init__(self, name: str, model_name: str = "gpt-4"):
        self.name = name
        self.llm = ChatOpenAI(model=model_name, temperature=0.7)
        self.current_phase = LoopPhase.PERCEIVE
        self.loop_count = 0
        self.percepts: List[Percept] = []
        self.decisions: List[Decision] = []
        self.action_results: List[ActionResult] = []
        
    def perceive(self, environment: Dict[str, Any]) -> Percept:
        """Perceive environment through sensors."""
        self.current_phase = LoopPhase.PERCEIVE
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", f"You are {self.name}'s perception system. "
                      "Extract relevant information from environment data."),
            ("human", "Environment: {env}\n\nWhat do you perceive?")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({"env": str(environment)})
        
        percept = Percept(
            sensor_type="multi_sensor",
            data=response.content
        )
        self.percepts.append(percept)
        
        return percept
    
    def process(self, percept: Percept) -> str:
        """Process perceived information."""
        self.current_phase = LoopPhase.PROCESS
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", "Process and interpret sensory data. "
                      "Identify patterns, threats, opportunities."),
            ("human", "Percept: {percept}\n\nAnalysis:")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({"percept": str(percept.data)})
        
        return response.content
    
    def decide(self, processed_info: str, context: Dict[str, Any]) -> Decision:
        """Decide what action to take."""
        self.current_phase = LoopPhase.DECIDE
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", f"You are {self.name}'s decision system. "
                      "Choose the best action based on processed information."),
            ("human", """Processed Info: {info}
Context: {context}

Decision (format: action_type | parameters | reasoning):""")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({
            "info": processed_info,
            "context": str(context)
        })
        
        # Parse decision (simplified)
        parts = response.content.split('|') if '|' in response.content else [response.content, "{}", ""]
        
        decision = Decision(
            action_type=parts[0].strip() if len(parts) > 0 else "no_action",
            parameters={},
            reasoning=parts[2].strip() if len(parts) > 2 else response.content
        )
        self.decisions.append(decision)
        
        return decision
    
    def act(self, decision: Decision, environment: Dict[str, Any]) -> ActionResult:
        """Execute decided action in environment."""
        self.current_phase = LoopPhase.ACT
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", "Execute the action and describe the outcome."),
            ("human", """Action: {action}
Reasoning: {reasoning}
Environment: {env}

Execution result:""")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({
            "action": decision.action_type,
            "reasoning": decision.reasoning,
            "env": str(environment)
        })
        
        result = ActionResult(
            success=True,
            outcome=response.content,
            new_state=environment
        )
        self.action_results.append(result)
        
        return result
    
    def run_loop(self, environment: Dict[str, Any], context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Execute one complete perception-action loop cycle."""
        self.loop_count += 1
        context = context or {}
        
        print(f"\n--- Loop Cycle {self.loop_count} ---")
        
        # 1. Perceive
        print(f"1. Perceiving...")
        percept = self.perceive(environment)
        print(f"   {percept.data[:80]}...")
        
        # 2. Process
        print(f"2. Processing...")
        processed = self.process(percept)
        print(f"   {processed[:80]}...")
        
        # 3. Decide
        print(f"3. Deciding...")
        decision = self.decide(processed, context)
        print(f"   Action: {decision.action_type}")
        print(f"   Reasoning: {decision.reasoning[:80]}...")
        
        # 4. Act
        print(f"4. Acting...")
        result = self.act(decision, environment)
        print(f"   Outcome: {result.outcome[:80]}...")
        
        return {
            "cycle": self.loop_count,
            "percept": percept.data,
            "decision": decision.action_type,
            "outcome": result.outcome
        }


class PerceptionActionLoopPattern:
    """
    Perception-Action Loop Pattern - Continuous sense-think-act cycle.
    
    Features:
    - Continuous operation
    - Environment sensing
    - Real-time processing
    - Action execution
    - Feedback integration
    """
    
    def __init__(self):
        self.agents: Dict[str, PerceptionActionAgent] = {}
        
    def create_agent(self, name: str) -> PerceptionActionAgent:
        """Create perception-action agent."""
        agent = PerceptionActionAgent(name)
        self.agents[name] = agent
        return agent
    
    def run(self, agent_name: str, environment_sequence: List[Dict[str, Any]], 
            cycles: int = 3) -> Dict[str, Any]:
        """Run perception-action loops."""
        print(f"=== Perception-Action Loop Pattern: {agent_name} ===")
        
        agent = self.agents.get(agent_name)
        if not agent:
            return {"error": f"Agent {agent_name} not found"}
        
        cycle_results = []
        
        for i in range(min(cycles, len(environment_sequence))):
            environment = environment_sequence[i]
            result = agent.run_loop(environment)
            cycle_results.append(result)
        
        return {
            "pattern": "PerceptionActionLoop",
            "agent": agent_name,
            "cycles_completed": agent.loop_count,
            "total_percepts": len(agent.percepts),
            "total_decisions": len(agent.decisions),
            "total_actions": len(agent.action_results)
        }


# Example usage
if __name__ == "__main__":
    print("=== Perception-Action Loop Pattern Demo ===\n")
    
    # Create pattern
    pattern = PerceptionActionLoopPattern()
    
    # Create agent
    agent = pattern.create_agent("RobotAgent")
    
    # Define changing environment states
    environments = [
        {
            "location": "room_A",
            "objects": ["desk", "chair", "laptop"],
            "temperature": 22,
            "light_level": "bright"
        },
        {
            "location": "room_A",
            "objects": ["desk", "chair", "laptop"],
            "temperature": 28,
            "light_level": "bright",
            "alert": "temperature_high"
        },
        {
            "location": "hallway",
            "objects": ["door", "fire_extinguisher"],
            "temperature": 24,
            "light_level": "dim",
            "movement_detected": True
        }
    ]
    
    # Run loops
    summary = pattern.run("RobotAgent", environments, cycles=3)
    
    print(f"\n=== Summary ===")
    print(f"Agent: {summary['agent']}")
    print(f"Cycles Completed: {summary['cycles_completed']}")
    print(f"Total Percepts: {summary['total_percepts']}")
    print(f"Total Decisions: {summary['total_decisions']}")
    print(f"Total Actions: {summary['total_actions']}")
    
    print("\n✓ Agent operated in continuous perception-action loop!")
