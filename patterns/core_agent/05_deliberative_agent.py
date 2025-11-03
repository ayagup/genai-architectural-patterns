"""
Pattern 05: Deliberative Agent Pattern
An agent that plans and reasons before acting, using symbolic representations.
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI


@dataclass
class BeliefState:
    """Symbolic representation of agent's beliefs."""
    facts: Dict[str, Any] = field(default_factory=dict)
    rules: List[str] = field(default_factory=list)
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class Plan:
    """A deliberated plan of actions."""
    goal: str
    steps: List[str]
    expected_outcome: str
    confidence: float
    created_at: datetime = field(default_factory=datetime.now)


class DeliberativeAgentPattern:
    """
    Deliberative Agent that:
    - Maintains symbolic world model
    - Plans before acting
    - Reasons about consequences
    - Uses explicit representation of knowledge
    """
    
    def __init__(self, name: str = "DeliberativeAgent", model_name: str = "gpt-4"):
        self.name = name
        self.llm = ChatOpenAI(model=model_name, temperature=0.2)
        self.beliefs = BeliefState()
        self.plans: List[Plan] = []
        self.execution_history: List[Dict[str, Any]] = []
        
    def update_beliefs(self, fact_key: str, fact_value: Any):
        """Update the agent's belief state."""
        self.beliefs.facts[fact_key] = fact_value
        self.beliefs.timestamp = datetime.now()
        print(f"💭 Belief updated: {fact_key} = {fact_value}")
    
    def add_rule(self, rule: str):
        """Add a reasoning rule."""
        self.beliefs.rules.append(rule)
        print(f"📜 Rule added: {rule}")
    
    def deliberate(self, goal: str) -> Plan:
        """Deliberate and create a plan to achieve a goal."""
        print(f"\n🤔 Deliberating on goal: {goal}")
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", f"""You are {self.name}, a deliberative agent.
            Carefully reason and plan before acting.
            
            Current beliefs:
            Facts: {{facts}}
            Rules: {{rules}}
            
            Create a detailed, step-by-step plan."""),
            ("human", "Goal: {goal}\n\nProvide a deliberated plan with steps and expected outcome:")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({
            "facts": str(self.beliefs.facts),
            "rules": str(self.beliefs.rules),
            "goal": goal
        })
        
        # Parse response into plan (simplified)
        plan_text = str(response.content)
        steps = [line.strip() for line in plan_text.split("\n") if line.strip() and any(char.isdigit() for char in line)]
        
        plan = Plan(
            goal=goal,
            steps=steps if steps else [plan_text],
            expected_outcome="Goal achieved through deliberate action",
            confidence=0.8
        )
        
        self.plans.append(plan)
        print(f"✅ Plan created with {len(plan.steps)} steps")
        return plan
    
    def reason_about_action(self, action: str) -> Dict[str, Any]:
        """Reason about the consequences of an action."""
        prompt = ChatPromptTemplate.from_messages([
            ("system", f"""You are {self.name}. Reason about action consequences.
            Beliefs: {{beliefs}}
            Rules: {{rules}}"""),
            ("human", "Action: {action}\n\nAnalyze: What are the likely consequences?")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({
            "action": action,
            "beliefs": str(self.beliefs.facts),
            "rules": str(self.beliefs.rules)
        })
        
        return {
            "action": action,
            "reasoning": str(response.content),
            "beliefs_considered": len(self.beliefs.facts)
        }
    
    def execute_plan(self, plan: Plan) -> Dict[str, Any]:
        """Execute a deliberated plan."""
        print(f"\n🎯 Executing plan for: {plan.goal}")
        results = []
        
        for i, step in enumerate(plan.steps, 1):
            print(f"  Step {i}: {step}")
            # In real implementation, this would actually execute the step
            # Here we simulate with reasoning
            reasoning = self.reason_about_action(step)
            results.append(reasoning)
        
        execution = {
            "plan": plan.goal,
            "steps_executed": len(plan.steps),
            "results": results,
            "success": True
        }
        
        self.execution_history.append(execution)
        return execution
    
    def run(self, goal: str, initial_beliefs: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Main execution: deliberate and execute a plan for a goal.
        
        Args:
            goal: The goal to achieve
            initial_beliefs: Optional initial beliefs to set
            
        Returns:
            Dictionary with deliberation and execution results
        """
        # Set initial beliefs
        if initial_beliefs:
            for key, value in initial_beliefs.items():
                self.update_beliefs(key, value)
        
        # Deliberate
        plan = self.deliberate(goal)
        
        # Execute
        execution = self.execute_plan(plan)
        
        return {
            "agent": self.name,
            "goal": goal,
            "plan": {
                "steps": plan.steps,
                "confidence": plan.confidence
            },
            "execution": execution,
            "beliefs": self.beliefs.facts
        }


# Example usage
if __name__ == "__main__":
    print("\n=== Deliberative Agent Example ===")
    
    # Create deliberative agent
    agent = DeliberativeAgentPattern(name="ThinkBot")
    
    # Add reasoning rules
    agent.add_rule("If weather is rainy, take umbrella")
    agent.add_rule("If traffic is heavy, leave early")
    agent.add_rule("If meeting is important, prepare materials")
    
    # Set initial beliefs
    initial_beliefs = {
        "weather": "rainy",
        "traffic": "heavy",
        "meeting_time": "10:00 AM",
        "current_time": "8:30 AM",
        "meeting_importance": "high"
    }
    
    # Run deliberative process
    result = agent.run(
        goal="Attend the important meeting on time",
        initial_beliefs=initial_beliefs
    )
    
    print("\n=== Deliberation Results ===")
    print(f"Agent: {result['agent']}")
    print(f"Goal: {result['goal']}")
    print(f"\nPlan (Confidence: {result['plan']['confidence']}):")
    for i, step in enumerate(result['plan']['steps'], 1):
        print(f"  {i}. {step}")
    print(f"\nExecution: {result['execution']['steps_executed']} steps completed")
