"""
Pattern 131: Trust Model Pattern

Manages trust relationships between agents based on reputation and behavior.
Features trust scoring, reputation tracking, and trust-based decision making.
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI


class TrustLevel(Enum):
    """Trust levels."""
    UNKNOWN = 0
    UNTRUSTED = 1
    LOW = 2
    MEDIUM = 3
    HIGH = 4
    VERIFIED = 5


@dataclass
class Interaction:
    """Records an interaction between agents."""
    from_agent: str
    to_agent: str
    action: str
    success: bool
    rating: float  # 0.0 to 1.0
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class TrustScore:
    """Trust score for an agent."""
    agent_id: str
    score: float  # 0.0 to 1.0
    level: TrustLevel
    interactions_count: int = 0
    positive_count: int = 0
    negative_count: int = 0
    last_updated: datetime = field(default_factory=datetime.now)


class TrustModel:
    """Manages trust scores and relationships."""
    
    def __init__(self, decay_factor: float = 0.95):
        self.trust_scores: Dict[str, TrustScore] = {}
        self.interactions: List[Interaction] = []
        self.decay_factor = decay_factor  # For time-based decay
    
    def initialize_agent(self, agent_id: str, initial_score: float = 0.5):
        """Initialize trust score for new agent."""
        self.trust_scores[agent_id] = TrustScore(
            agent_id=agent_id,
            score=initial_score,
            level=self._score_to_level(initial_score)
        )
    
    def record_interaction(self, interaction: Interaction):
        """Record an interaction and update trust."""
        self.interactions.append(interaction)
        
        # Update trust score for the agent
        if interaction.to_agent not in self.trust_scores:
            self.initialize_agent(interaction.to_agent)
        
        score = self.trust_scores[interaction.to_agent]
        score.interactions_count += 1
        
        if interaction.success and interaction.rating >= 0.5:
            score.positive_count += 1
            # Increase trust
            score.score = min(1.0, score.score + (1 - score.score) * interaction.rating * 0.1)
        else:
            score.negative_count += 1
            # Decrease trust
            score.score = max(0.0, score.score - score.score * (1 - interaction.rating) * 0.2)
        
        score.level = self._score_to_level(score.score)
        score.last_updated = datetime.now()
    
    def get_trust_score(self, agent_id: str) -> TrustScore:
        """Get trust score for an agent."""
        if agent_id not in self.trust_scores:
            self.initialize_agent(agent_id)
        return self.trust_scores[agent_id]
    
    def is_trustworthy(self, agent_id: str, min_level: TrustLevel = TrustLevel.MEDIUM) -> bool:
        """Check if agent meets minimum trust level."""
        score = self.get_trust_score(agent_id)
        return score.level.value >= min_level.value
    
    def _score_to_level(self, score: float) -> TrustLevel:
        """Convert numeric score to trust level."""
        if score >= 0.9:
            return TrustLevel.VERIFIED
        elif score >= 0.7:
            return TrustLevel.HIGH
        elif score >= 0.5:
            return TrustLevel.MEDIUM
        elif score >= 0.3:
            return TrustLevel.LOW
        elif score >= 0.1:
            return TrustLevel.UNTRUSTED
        else:
            return TrustLevel.UNKNOWN
    
    def get_top_trusted(self, n: int = 5) -> List[TrustScore]:
        """Get top N most trusted agents."""
        sorted_agents = sorted(
            self.trust_scores.values(),
            key=lambda s: s.score,
            reverse=True
        )
        return sorted_agents[:n]


class TrustAwareAgent:
    """Agent that makes trust-based decisions."""
    
    def __init__(self, name: str, trust_model: TrustModel, model_name: str = "gpt-4"):
        self.name = name
        self.trust_model = trust_model
        self.llm = ChatOpenAI(model=model_name, temperature=0.3)
        
        # Initialize self in trust model
        if name not in trust_model.trust_scores:
            trust_model.initialize_agent(name, initial_score=0.7)
    
    def evaluate_agent(self, other_agent: str) -> TrustScore:
        """Evaluate trust in another agent."""
        score = self.trust_model.get_trust_score(other_agent)
        print(f"   {self.name}: Evaluating trust in '{other_agent}'")
        print(f"   Trust Level: {score.level.name} (score: {score.score:.3f})")
        return score
    
    def decide_interaction(self, other_agent: str, action: str, 
                          min_trust: TrustLevel = TrustLevel.MEDIUM) -> bool:
        """Decide whether to interact based on trust."""
        score = self.trust_model.get_trust_score(other_agent)
        
        if score.level.value >= min_trust.value:
            print(f"   {self.name}: Trust sufficient for '{action}' with '{other_agent}'")
            return True
        else:
            print(f"   {self.name}: Trust insufficient for '{action}' with '{other_agent}'")
            return False
    
    def report_interaction(self, other_agent: str, action: str, 
                          success: bool, rating: float):
        """Report interaction outcome."""
        interaction = Interaction(
            from_agent=self.name,
            to_agent=other_agent,
            action=action,
            success=success,
            rating=rating
        )
        self.trust_model.record_interaction(interaction)
        print(f"   {self.name}: Reported interaction with '{other_agent}' "
              f"(success: {success}, rating: {rating:.2f})")


class TrustModelPattern:
    """
    Trust Model Pattern - Trust-based agent interactions.
    
    Manages trust relationships enabling agents to make decisions
    based on reputation and past interactions.
    """
    
    def __init__(self):
        self.trust_model = TrustModel()
        self.agents: Dict[str, TrustAwareAgent] = {}
    
    def register_agent(self, agent: TrustAwareAgent):
        """Register trust-aware agent."""
        self.agents[agent.name] = agent
    
    def run(self, scenarios: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Execute trust-based scenarios."""
        print("=== Trust Model Pattern Demo ===\n")
        
        for scenario in scenarios:
            print(f"\nScenario: {scenario.get('description', 'Unknown')}")
            
            agent_name = scenario.get("agent")
            if agent_name not in self.agents:
                continue
            
            agent = self.agents[agent_name]
            action_type = scenario.get("action_type")
            
            if action_type == "evaluate":
                target = scenario.get("target")
                agent.evaluate_agent(target)
            
            elif action_type == "interact":
                target = scenario.get("target")
                action = scenario.get("action")
                min_trust = TrustLevel[scenario.get("min_trust", "MEDIUM")]
                
                if agent.decide_interaction(target, action, min_trust):
                    # Simulate interaction outcome
                    success = scenario.get("success", True)
                    rating = scenario.get("rating", 0.8)
                    agent.report_interaction(target, action, success, rating)
        
        return {
            "pattern": "TrustModel",
            "total_agents": len(self.agents),
            "total_interactions": len(self.trust_model.interactions),
            "scenarios": len(scenarios)
        }


# Example usage
if __name__ == "__main__":
    print("=== Trust Model Pattern Demo ===\n")
    
    # Create pattern
    pattern = TrustModelPattern()
    
    # Create agents
    print("1. Creating trust-aware agents...")
    alice = TrustAwareAgent("Alice", pattern.trust_model)
    bob = TrustAwareAgent("Bob", pattern.trust_model)
    charlie = TrustAwareAgent("Charlie", pattern.trust_model)
    
    pattern.register_agent(alice)
    pattern.register_agent(bob)
    pattern.register_agent(charlie)
    
    # Initialize trust for external agents
    pattern.trust_model.initialize_agent("ExternalAgent1", 0.3)
    pattern.trust_model.initialize_agent("ExternalAgent2", 0.8)
    
    # Test scenarios
    print("\n2. Running trust-based interactions...")
    
    scenarios = [
        {
            "description": "Alice evaluates Bob",
            "agent": "Alice",
            "action_type": "evaluate",
            "target": "Bob"
        },
        {
            "description": "Alice interacts with trusted Bob",
            "agent": "Alice",
            "action_type": "interact",
            "target": "Bob",
            "action": "share_data",
            "min_trust": "MEDIUM",
            "success": True,
            "rating": 0.9
        },
        {
            "description": "Bob interacts with Alice (successful)",
            "agent": "Bob",
            "action_type": "interact",
            "target": "Alice",
            "action": "collaborate",
            "success": True,
            "rating": 0.85
        },
        {
            "description": "Charlie tries to interact with untrusted external agent",
            "agent": "Charlie",
            "action_type": "interact",
            "target": "ExternalAgent1",
            "action": "transfer_funds",
            "min_trust": "HIGH",
            "success": False,
            "rating": 0.3
        },
        {
            "description": "Alice interacts with trusted external agent",
            "agent": "Alice",
            "action_type": "interact",
            "target": "ExternalAgent2",
            "action": "exchange_info",
            "min_trust": "MEDIUM",
            "success": True,
            "rating": 0.95
        },
        {
            "description": "Bob has failed interaction with Charlie",
            "agent": "Bob",
            "action_type": "interact",
            "target": "Charlie",
            "action": "delegate_task",
            "success": False,
            "rating": 0.2
        }
    ]
    
    summary = pattern.run(scenarios)
    
    print(f"\n3. Summary:")
    print(f"   Total Interactions: {summary['total_interactions']}")
    print(f"   Scenarios Processed: {summary['scenarios']}")
    
    print("\n4. Trust Rankings:")
    top_trusted = pattern.trust_model.get_top_trusted(5)
    for i, score in enumerate(top_trusted, 1):
        print(f"   {i}. {score.agent_id}: {score.level.name} "
              f"({score.score:.3f}) - {score.positive_count}+ / {score.negative_count}-")
    
    print("\n✓ Trust model successfully managed agent relationships!")
