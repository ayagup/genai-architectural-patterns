"""
Pattern 06: Hybrid Agent Pattern
Combines reactive and deliberative approaches for balanced performance.
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI


@dataclass
class Stimulus:
    """Input stimulus."""
    type: str
    data: Any
    urgency: int  # 1-10
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class Plan:
    """Deliberated plan."""
    goal: str
    steps: List[str]
    created_at: datetime = field(default_factory=datetime.now)


class HybridAgentPattern:
    """
    Hybrid Agent combining:
    - Reactive layer: Fast responses to urgent stimuli
    - Deliberative layer: Planning for complex tasks
    - Intelligent switching between modes
    """
    
    def __init__(self, name: str = "HybridAgent", model_name: str = "gpt-4"):
        self.name = name
        self.llm = ChatOpenAI(model=model_name, temperature=0.5)
        self.reactive_threshold = 7  # Urgency >= 7 triggers reactive mode
        self.beliefs: Dict[str, Any] = {}
        self.plans: List[Plan] = []
        self.mode_history: List[str] = []
        
    def process(self, stimulus: Stimulus) -> Dict[str, Any]:
        """Process stimulus using hybrid approach."""
        # Decide mode based on urgency
        if stimulus.urgency >= self.reactive_threshold:
            mode = "reactive"
            response = self._react(stimulus)
        else:
            mode = "deliberative"
            response = self._deliberate(stimulus)
        
        self.mode_history.append(mode)
        
        return {
            "stimulus": stimulus.type,
            "mode": mode,
            "urgency": stimulus.urgency,
            "response": response
        }
    
    def _react(self, stimulus: Stimulus) -> str:
        """Reactive response - fast and direct."""
        prompt = ChatPromptTemplate.from_messages([
            ("system", f"You are {self.name} in REACTIVE mode. Respond quickly!"),
            ("human", "URGENT ({urgency}/10): {type} - {data}\nImmediate action:")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({
            "urgency": stimulus.urgency,
            "type": stimulus.type,
            "data": stimulus.data
        })
        return f"[REACTIVE] {response.content}"
    
    def _deliberate(self, stimulus: Stimulus) -> str:
        """Deliberative response - planned and reasoned."""
        prompt = ChatPromptTemplate.from_messages([
            ("system", f"""You are {self.name} in DELIBERATIVE mode.
            Think carefully and plan your response.
            Current beliefs: {{beliefs}}"""),
            ("human", "Stimulus: {type} ({urgency}/10)\nData: {data}\n\nPlanned response:")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({
            "urgency": stimulus.urgency,
            "type": stimulus.type,
            "data": stimulus.data,
            "beliefs": str(self.beliefs)
        })
        return f"[DELIBERATIVE] {response.content}"
    
    def update_belief(self, key: str, value: Any):
        """Update agent's beliefs (deliberative layer)."""
        self.beliefs[key] = value
    
    def create_plan(self, goal: str, steps: List[str]):
        """Create a plan (deliberative layer)."""
        plan = Plan(goal=goal, steps=steps)
        self.plans.append(plan)
    
    def run(self, stimuli: List[Stimulus]) -> Dict[str, Any]:
        """
        Process multiple stimuli using hybrid approach.
        
        Args:
            stimuli: List of stimuli to process
            
        Returns:
            Results showing mode switching
        """
        results = []
        
        for stimulus in stimuli:
            result = self.process(stimulus)
            results.append(result)
        
        # Calculate mode usage
        reactive_count = self.mode_history.count("reactive")
        deliberative_count = self.mode_history.count("deliberative")
        
        return {
            "agent": self.name,
            "total_stimuli": len(stimuli),
            "results": results,
            "mode_usage": {
                "reactive": reactive_count,
                "deliberative": deliberative_count
            },
            "reactive_threshold": self.reactive_threshold
        }


# Example usage
if __name__ == "__main__":
    print("\n=== Hybrid Agent Example ===")
    
    agent = HybridAgentPattern(name="HybridBot")
    
    # Set some beliefs for deliberative mode
    agent.update_belief("environment", "office")
    agent.update_belief("time_of_day", "morning")
    
    # Various stimuli with different urgencies
    stimuli = [
        Stimulus(type="meeting_reminder", data="Meeting in 1 hour", urgency=3),
        Stimulus(type="fire_alarm", data="Fire detected on floor 3!", urgency=10),
        Stimulus(type="email", data="New message from colleague", urgency=2),
        Stimulus(type="system_failure", data="Critical service down", urgency=9),
        Stimulus(type="question", data="What's the weather?", urgency=1),
    ]
    
    result = agent.run(stimuli)
    
    print(f"\nAgent: {result['agent']}")
    print(f"Reactive Threshold: {result['reactive_threshold']}/10")
    print(f"\nMode Usage:")
    print(f"  Reactive: {result['mode_usage']['reactive']}")
    print(f"  Deliberative: {result['mode_usage']['deliberative']}")
    print(f"\nProcessing Results:")
    for r in result['results']:
        print(f"\n  {r['stimulus']} (urgency: {r['urgency']}/10)")
        print(f"  Mode: {r['mode']}")
        print(f"  Response: {r['response'][:100]}...")
