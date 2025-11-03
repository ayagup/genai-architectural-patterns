"""
Pattern 207: Temporal Reasoning Pattern

Reasons about time, temporal sequences, durations, and temporal constraints.
Handles before/after relationships, concurrency, and time-based planning.
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI


class TemporalRelation(Enum):
    """Allen's interval algebra relations."""
    BEFORE = "before"
    AFTER = "after"
    MEETS = "meets"
    OVERLAPS = "overlaps"
    DURING = "during"
    STARTS = "starts"
    FINISHES = "finishes"
    EQUALS = "equals"


@dataclass
class TemporalEvent:
    """Event with temporal information."""
    name: str
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    duration: Optional[timedelta] = None
    description: str = ""


@dataclass
class TemporalConstraint:
    """Constraint between temporal events."""
    event1: str
    event2: str
    relation: TemporalRelation
    description: str = ""


class TemporalReasoningAgent:
    """Agent that performs temporal reasoning."""
    
    def __init__(self, name: str, model_name: str = "gpt-4"):
        self.name = name
        self.llm = ChatOpenAI(model=model_name, temperature=0.3)
        self.events: List[TemporalEvent] = []
        self.constraints: List[TemporalConstraint] = []
    
    def add_event(self, event: TemporalEvent):
        """Add temporal event."""
        self.events.append(event)
    
    def infer_temporal_order(self, events_description: str) -> List[str]:
        """Infer temporal ordering of events from description."""
        print(f"\n  {self.name}: Inferring temporal order...")
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", "Analyze text and determine temporal order of events."),
            ("human", """Text: {text}

List the events in chronological order (earliest to latest).
Format: one event per line.""")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({"text": events_description})
        
        ordered_events = [line.strip().lstrip("0123456789.-) ") 
                         for line in response.content.split("\n") 
                         if line.strip()]
        
        print(f"  Ordered {len(ordered_events)} events")
        return ordered_events
    
    def calculate_duration(self, event_description: str) -> timedelta:
        """Estimate duration of an event."""
        prompt = ChatPromptTemplate.from_messages([
            ("system", "Estimate typical duration in minutes for the event."),
            ("human", "Event: {event}\n\nTypical duration in minutes (just the number):")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({"event": event_description})
        
        try:
            minutes = int(response.content.strip().split()[0])
            return timedelta(minutes=minutes)
        except:
            return timedelta(hours=1)  # Default
    
    def check_temporal_consistency(self) -> Dict[str, Any]:
        """Check if temporal constraints are consistent."""
        print(f"\n  {self.name}: Checking temporal consistency...")
        
        if len(self.events) < 2:
            return {"consistent": True, "violations": []}
        
        # Build constraint description
        constraints_text = "\n".join([
            f"{c.event1} {c.relation.value} {c.event2}"
            for c in self.constraints
        ])
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", "Check if temporal constraints are logically consistent."),
            ("human", """Temporal Constraints:
{constraints}

Are these constraints consistent? List any violations or say CONSISTENT.""")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({"constraints": constraints_text})
        
        is_consistent = "CONSISTENT" in response.content.upper()
        violations = [] if is_consistent else [response.content]
        
        print(f"  Consistency: {'✓ Consistent' if is_consistent else '✗ Violations found'}")
        return {"consistent": is_consistent, "violations": violations}
    
    def plan_schedule(self, tasks: List[str], 
                     start_time: datetime) -> List[TemporalEvent]:
        """Plan schedule for tasks."""
        print(f"\n  {self.name}: Planning schedule for {len(tasks)} tasks...")
        
        schedule = []
        current_time = start_time
        
        for task in tasks:
            duration = self.calculate_duration(task)
            event = TemporalEvent(
                name=task,
                start_time=current_time,
                end_time=current_time + duration,
                duration=duration
            )
            schedule.append(event)
            self.events.append(event)
            current_time = event.end_time
            
            print(f"    {task}: {event.start_time.strftime('%H:%M')} - "
                  f"{event.end_time.strftime('%H:%M')} ({duration})")
        
        return schedule
    
    def reason_about_deadline(self, task: str, deadline: datetime,
                             current_time: datetime) -> Dict[str, Any]:
        """Reason about meeting a deadline."""
        time_remaining = deadline - current_time
        duration = self.calculate_duration(task)
        
        can_meet = time_remaining >= duration
        buffer = time_remaining - duration if can_meet else timedelta(0)
        
        return {
            "task": task,
            "deadline": deadline,
            "estimated_duration": duration,
            "time_remaining": time_remaining,
            "can_meet_deadline": can_meet,
            "buffer_time": buffer
        }


class TemporalReasoningPattern:
    """
    Temporal Reasoning Pattern - Reason about time.
    
    Handles temporal ordering, durations, constraints, scheduling,
    and deadline reasoning.
    """
    
    def __init__(self):
        self.agents: Dict[str, TemporalReasoningAgent] = {}
    
    def register_agent(self, agent: TemporalReasoningAgent):
        """Register temporal reasoning agent."""
        self.agents[agent.name] = agent
    
    def run(self, scenarios: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Execute temporal reasoning scenarios."""
        print("=== Temporal Reasoning Pattern ===\n")
        
        for agent in self.agents.values():
            for scenario in scenarios:
                scenario_type = scenario.get("type", "order")
                
                if scenario_type == "order":
                    agent.infer_temporal_order(scenario["text"])
                elif scenario_type == "schedule":
                    agent.plan_schedule(
                        scenario["tasks"],
                        scenario.get("start_time", datetime.now())
                    )
                elif scenario_type == "deadline":
                    result = agent.reason_about_deadline(
                        scenario["task"],
                        scenario["deadline"],
                        scenario.get("current_time", datetime.now())
                    )
                    print(f"\n  Deadline analysis:")
                    print(f"    Can meet: {result['can_meet_deadline']}")
                    print(f"    Buffer: {result['buffer_time']}")
        
        return {
            "pattern": "TemporalReasoning",
            "agents": len(self.agents),
            "scenarios_processed": len(scenarios),
            "events_tracked": sum(len(a.events) for a in self.agents.values())
        }


# Example usage
if __name__ == "__main__":
    print("=== Temporal Reasoning Pattern Demo ===\n")
    
    # Create pattern and agent
    pattern = TemporalReasoningPattern()
    agent = TemporalReasoningAgent("TimeKeeper")
    pattern.register_agent(agent)
    
    # Temporal reasoning scenarios
    print("1. Temporal ordering scenario...")
    scenarios = [
        {
            "type": "order",
            "text": "First, I woke up. Then I had breakfast. After that, I went to work. "
                   "During lunch, I met a friend. Finally, I came home in the evening."
        },
        {
            "type": "schedule",
            "tasks": ["Morning meeting", "Code review", "Lunch break", "Development work"],
            "start_time": datetime.now().replace(hour=9, minute=0, second=0, microsecond=0)
        },
        {
            "type": "deadline",
            "task": "Write project report",
            "deadline": datetime.now() + timedelta(hours=4),
            "current_time": datetime.now()
        }
    ]
    
    # Run temporal reasoning
    summary = pattern.run(scenarios)
    
    print(f"\n=== Summary ===")
    print(f"Scenarios processed: {summary['scenarios_processed']}")
    print(f"Events tracked: {summary['events_tracked']}")
    
    print("\n✓ Temporal reasoning: understanding time and sequences!")
