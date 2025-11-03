"""
Pattern 103: Observer Pattern
Subscribe to and react to state changes in observed subjects.
"""

from typing import Dict, Any, List, Optional, Protocol
from dataclasses import dataclass, field
from datetime import datetime
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate


@dataclass
class StateChange:
    """Represents a state change event."""
    subject_id: str
    property_name: str
    old_value: Any
    new_value: Any
    timestamp: datetime = field(default_factory=datetime.now)


class Observer(Protocol):
    """Observer interface."""
    def update(self, change: StateChange) -> None:
        """Called when observed subject changes."""
        ...


class Subject:
    """Subject that can be observed."""
    
    def __init__(self, subject_id: str):
        self.subject_id = subject_id
        self._observers: List[Observer] = []
        self._state: Dict[str, Any] = {}
    
    def attach(self, observer: Observer):
        """Attach an observer."""
        if observer not in self._observers:
            self._observers.append(observer)
    
    def detach(self, observer: Observer):
        """Detach an observer."""
        if observer in self._observers:
            self._observers.remove(observer)
    
    def set_state(self, property_name: str, value: Any):
        """Set state and notify observers."""
        old_value = self._state.get(property_name)
        if old_value != value:
            self._state[property_name] = value
            change = StateChange(
                subject_id=self.subject_id,
                property_name=property_name,
                old_value=old_value,
                new_value=value
            )
            self._notify(change)
    
    def get_state(self, property_name: str) -> Any:
        """Get state property."""
        return self._state.get(property_name)
    
    def _notify(self, change: StateChange):
        """Notify all observers of state change."""
        for observer in self._observers:
            observer.update(change)


class ObserverAgent:
    """Agent that observes subjects and reacts to changes."""
    
    def __init__(self, name: str, model_name: str = "gpt-4o-mini"):
        self.name = name
        self.llm = ChatOpenAI(model=model_name, temperature=0.7)
        self.observations: List[StateChange] = []
    
    def update(self, change: StateChange):
        """React to state change."""
        self.observations.append(change)
        reaction = self._generate_reaction(change)
        print(f"[{self.name}] Observed: {change.subject_id}.{change.property_name} "
              f"changed from {change.old_value} to {change.new_value}")
        print(f"[{self.name}] Reaction: {reaction}\n")
    
    def _generate_reaction(self, change: StateChange) -> str:
        """Generate intelligent reaction to state change."""
        prompt = ChatPromptTemplate.from_messages([
            ("system", f"You are {self.name}, an observer agent. "
                      "React to state changes with appropriate actions or insights."),
            ("human", 
             f"Subject: {change.subject_id}\n"
             f"Property: {change.property_name}\n"
             f"Old value: {change.old_value}\n"
             f"New value: {change.new_value}\n"
             f"Provide a brief, actionable reaction (1 sentence).")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({})
        return str(response.content)
    
    def get_observation_count(self) -> int:
        """Get number of observations made."""
        return len(self.observations)


class ObserverPattern:
    """Observer Pattern - Subscribe and react to state changes."""
    
    def __init__(self):
        self.subjects: Dict[str, Subject] = {}
        self.observers: Dict[str, ObserverAgent] = {}
    
    def create_subject(self, subject_id: str) -> Subject:
        """Create an observable subject."""
        subject = Subject(subject_id)
        self.subjects[subject_id] = subject
        return subject
    
    def create_observer(self, name: str) -> ObserverAgent:
        """Create an observer agent."""
        observer = ObserverAgent(name)
        self.observers[name] = observer
        return observer
    
    def run(self, scenario: str) -> Dict[str, Any]:
        """Execute observer pattern scenario."""
        return {
            "pattern": "Observer",
            "scenario": scenario,
            "subjects": list(self.subjects.keys()),
            "observers": {
                name: observer.get_observation_count()
                for name, observer in self.observers.items()
            }
        }


# Example usage
if __name__ == "__main__":
    print("=== Observer Pattern Demo ===\n")
    
    pattern = ObserverPattern()
    
    # Create observable subjects
    server = pattern.create_subject("WebServer")
    database = pattern.create_subject("Database")
    
    # Create observers
    logger = pattern.create_observer("Logger")
    alert_manager = pattern.create_observer("AlertManager")
    analyst = pattern.create_observer("PerformanceAnalyst")
    
    # Subscribe observers to subjects
    server.attach(logger)
    server.attach(alert_manager)
    
    database.attach(logger)
    database.attach(analyst)
    
    print("Simulating state changes...\n")
    
    # Simulate state changes
    server.set_state("status", "running")
    server.set_state("cpu_usage", 45.0)
    
    database.set_state("connection_count", 100)
    database.set_state("status", "healthy")
    
    server.set_state("cpu_usage", 85.0)
    database.set_state("query_time_ms", 250.0)
    
    # Display results
    print("=== Final Statistics ===")
    result = pattern.run("System monitoring")
    print(f"Pattern: {result['pattern']}")
    print(f"Subjects: {result['subjects']}")
    print(f"Observer observation counts: {result['observers']}")
