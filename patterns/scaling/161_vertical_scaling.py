"""
Pattern 161: Vertical Scaling Pattern

Purpose: Scale agent capabilities by upgrading to more powerful models/resources
within a single instance (CPU, memory, model size).
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI


class ResourceTier(Enum):
    """Resource tiers for vertical scaling."""
    BASIC = "gpt-3.5-turbo"
    STANDARD = "gpt-4"
    PREMIUM = "gpt-4-turbo-preview"
    ENTERPRISE = "gpt-4-32k"


@dataclass
class ScalingMetrics:
    """Metrics for scaling decisions."""
    load: float  # 0.0 to 1.0
    response_time: float  # seconds
    success_rate: float  # 0.0 to 1.0
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class ScalingEvent:
    """Record of scaling event."""
    from_tier: ResourceTier
    to_tier: ResourceTier
    reason: str
    metrics: ScalingMetrics
    timestamp: datetime = field(default_factory=datetime.now)


class VerticalScalingAgent:
    """Agent with vertical scaling capabilities."""
    
    def __init__(self, name: str, initial_tier: ResourceTier = ResourceTier.BASIC):
        self.name = name
        self.current_tier = initial_tier
        self.llm = ChatOpenAI(model=initial_tier.value, temperature=0.7)
        self.metrics_history: List[ScalingMetrics] = []
        self.scaling_events: List[ScalingEvent] = []
        
    def scale_up(self) -> bool:
        """Scale up to next tier."""
        tiers = [ResourceTier.BASIC, ResourceTier.STANDARD, 
                ResourceTier.PREMIUM, ResourceTier.ENTERPRISE]
        current_idx = tiers.index(self.current_tier)
        
        if current_idx < len(tiers) - 1:
            old_tier = self.current_tier
            self.current_tier = tiers[current_idx + 1]
            self.llm = ChatOpenAI(model=self.current_tier.value, temperature=0.7)
            
            event = ScalingEvent(
                from_tier=old_tier,
                to_tier=self.current_tier,
                reason="Manual scale up",
                metrics=self.metrics_history[-1] if self.metrics_history else ScalingMetrics(0, 0, 0)
            )
            self.scaling_events.append(event)
            return True
        return False
    
    def scale_down(self) -> bool:
        """Scale down to previous tier."""
        tiers = [ResourceTier.BASIC, ResourceTier.STANDARD, 
                ResourceTier.PREMIUM, ResourceTier.ENTERPRISE]
        current_idx = tiers.index(self.current_tier)
        
        if current_idx > 0:
            old_tier = self.current_tier
            self.current_tier = tiers[current_idx - 1]
            self.llm = ChatOpenAI(model=self.current_tier.value, temperature=0.7)
            
            event = ScalingEvent(
                from_tier=old_tier,
                to_tier=self.current_tier,
                reason="Manual scale down",
                metrics=self.metrics_history[-1] if self.metrics_history else ScalingMetrics(0, 0, 0)
            )
            self.scaling_events.append(event)
            return True
        return False
    
    def process(self, task: str) -> Dict[str, Any]:
        """Process task with current tier."""
        start_time = datetime.now()
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", f"You are {self.name} running on {self.current_tier.value}"),
            ("human", "{task}")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({"task": task})
        
        end_time = datetime.now()
        response_time = (end_time - start_time).total_seconds()
        
        # Record metrics
        metrics = ScalingMetrics(
            load=0.5,  # Simulated
            response_time=response_time,
            success_rate=1.0
        )
        self.metrics_history.append(metrics)
        
        return {
            "agent": self.name,
            "tier": self.current_tier.name,
            "result": response.content,
            "response_time": response_time
        }


class VerticalScalingPattern:
    """
    Vertical Scaling Pattern - Scale by upgrading resources/capabilities.
    
    Auto-scales based on load, response time, and success rate thresholds.
    """
    
    def __init__(self):
        self.agents: Dict[str, VerticalScalingAgent] = {}
        self.scale_up_threshold = 0.8  # Load threshold to scale up
        self.scale_down_threshold = 0.3  # Load threshold to scale down
        self.response_time_threshold = 5.0  # seconds
        
    def register_agent(self, agent: VerticalScalingAgent):
        """Register an agent for scaling management."""
        self.agents[agent.name] = agent
    
    def check_and_scale(self, agent_name: str) -> Optional[str]:
        """Check metrics and auto-scale if needed."""
        agent = self.agents.get(agent_name)
        if not agent or not agent.metrics_history:
            return None
        
        recent_metrics = agent.metrics_history[-5:]  # Last 5 metrics
        avg_load = sum(m.load for m in recent_metrics) / len(recent_metrics)
        avg_response_time = sum(m.response_time for m in recent_metrics) / len(recent_metrics)
        avg_success_rate = sum(m.success_rate for m in recent_metrics) / len(recent_metrics)
        
        # Scale up if overloaded or slow
        if avg_load > self.scale_up_threshold or avg_response_time > self.response_time_threshold:
            if agent.scale_up():
                return f"Scaled up {agent_name} to {agent.current_tier.name}"
        
        # Scale down if underutilized
        elif avg_load < self.scale_down_threshold and avg_success_rate > 0.95:
            if agent.scale_down():
                return f"Scaled down {agent_name} to {agent.current_tier.name}"
        
        return None
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get scaling statistics."""
        stats = {}
        for name, agent in self.agents.items():
            stats[name] = {
                "current_tier": agent.current_tier.name,
                "scaling_events": len(agent.scaling_events),
                "metrics_collected": len(agent.metrics_history),
                "recent_response_time": agent.metrics_history[-1].response_time if agent.metrics_history else 0
            }
        return stats


# Example usage
if __name__ == "__main__":
    print("=== Vertical Scaling Pattern Demo ===\n")
    
    # Create pattern
    pattern = VerticalScalingPattern()
    
    # Create agent starting at BASIC tier
    agent = VerticalScalingAgent("TaskAgent", ResourceTier.BASIC)
    pattern.register_agent(agent)
    
    print(f"Initial tier: {agent.current_tier.name}\n")
    
    # Process tasks
    tasks = [
        "Summarize this text",
        "Analyze complex data patterns",
        "Generate creative content"
    ]
    
    for i, task in enumerate(tasks, 1):
        print(f"Task {i}: {task}")
        result = agent.process(task)
        print(f"  Tier: {result['tier']}")
        print(f"  Response time: {result['response_time']:.2f}s")
        
        # Simulate increasing load
        if agent.metrics_history:
            agent.metrics_history[-1].load = 0.5 + (i * 0.2)
        
        # Check for auto-scaling
        scale_action = pattern.check_and_scale("TaskAgent")
        if scale_action:
            print(f"  ⚡ {scale_action}")
        print()
    
    # Show statistics
    print("\n=== Scaling Statistics ===")
    stats = pattern.get_statistics()
    for agent_name, agent_stats in stats.items():
        print(f"\n{agent_name}:")
        for key, value in agent_stats.items():
            print(f"  {key}: {value}")
    
    # Show scaling events
    print(f"\n=== Scaling Events ===")
    for event in agent.scaling_events:
        print(f"{event.from_tier.name} → {event.to_tier.name}: {event.reason}")
