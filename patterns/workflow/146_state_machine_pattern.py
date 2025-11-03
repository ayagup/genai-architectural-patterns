"""
Pattern 146: State Machine Pattern

Agent behavior modeled as a state machine with defined states, transitions,
and actions. Perfect for workflows with clear state transitions.
"""

from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END
from typing_extensions import TypedDict


@dataclass
class State:
    """State in the state machine."""
    name: str
    is_initial: bool = False
    is_final: bool = False
    on_enter: Optional[Callable] = None
    on_exit: Optional[Callable] = None


@dataclass
class Transition:
    """Transition between states."""
    from_state: str
    to_state: str
    event: str
    condition: Optional[Callable] = None
    action: Optional[Callable] = None


@dataclass
class StateTransitionLog:
    """Log of state transitions."""
    from_state: str
    to_state: str
    event: str
    timestamp: datetime = field(default_factory=datetime.now)
    data: Dict[str, Any] = field(default_factory=dict)


class StateMachinePattern:
    """
    State Machine Pattern - Workflow as state transitions.
    """
    
    def __init__(self, model_name: str = "gpt-4"):
        self.llm = ChatOpenAI(model=model_name, temperature=0.3)
        self.states: Dict[str, State] = {}
        self.transitions: List[Transition] = []
        self.current_state: Optional[str] = None
        self.transition_log: List[StateTransitionLog] = []
        self.context: Dict[str, Any] = {}
    
    def add_state(self, state: State):
        """Add a state to the machine."""
        self.states[state.name] = state
        if state.is_initial and not self.current_state:
            self.current_state = state.name
    
    def add_transition(self, transition: Transition):
        """Add a transition rule."""
        self.transitions.append(transition)
    
    def trigger_event(self, event: str, data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Trigger an event that may cause a state transition."""
        if not self.current_state:
            return {"error": "No current state"}
        
        data = data or {}
        
        # Find applicable transition
        for transition in self.transitions:
            if transition.from_state == self.current_state and transition.event == event:
                # Check condition if specified
                if transition.condition and not transition.condition(self.context, data):
                    continue
                
                # Valid transition found
                old_state = self.current_state
                new_state = transition.to_state
                
                # Execute on_exit of current state
                if self.states[old_state].on_exit:
                    self.states[old_state].on_exit(self.context)
                
                # Execute transition action
                if transition.action:
                    transition.action(self.context, data)
                
                # Change state
                self.current_state = new_state
                
                # Execute on_enter of new state
                if self.states[new_state].on_enter:
                    self.states[new_state].on_enter(self.context)
                
                # Log transition
                log = StateTransitionLog(
                    from_state=old_state,
                    to_state=new_state,
                    event=event,
                    data=data
                )
                self.transition_log.append(log)
                
                return {
                    "transitioned": True,
                    "from": old_state,
                    "to": new_state,
                    "event": event,
                    "is_final": self.states[new_state].is_final
                }
        
        return {
            "transitioned": False,
            "current_state": self.current_state,
            "event": event,
            "reason": "No valid transition"
        }
    
    def reset(self):
        """Reset to initial state."""
        for state in self.states.values():
            if state.is_initial:
                self.current_state = state.name
                self.context = {}
                break
    
    def get_current_state(self) -> Optional[str]:
        """Get current state name."""
        return self.current_state
    
    def is_final_state(self) -> bool:
        """Check if in final state."""
        if self.current_state:
            return self.states[self.current_state].is_final
        return False
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get state machine statistics."""
        state_visits = {}
        for log in self.transition_log:
            state_visits[log.from_state] = state_visits.get(log.from_state, 0) + 1
            state_visits[log.to_state] = state_visits.get(log.to_state, 0) + 1
        
        return {
            "total_states": len(self.states),
            "total_transitions_defined": len(self.transitions),
            "total_transitions_executed": len(self.transition_log),
            "current_state": self.current_state,
            "state_visits": state_visits
        }


# Example usage
if __name__ == "__main__":
    print("=== State Machine Pattern Demo ===\n")
    print("Example: Order Processing State Machine\n")
    
    sm = StateMachinePattern()
    
    # Define states
    sm.add_state(State(name="pending", is_initial=True))
    sm.add_state(State(name="processing"))
    sm.add_state(State(name="shipped"))
    sm.add_state(State(name="delivered", is_final=True))
    sm.add_state(State(name="cancelled", is_final=True))
    
    # Define transitions
    sm.add_transition(Transition(
        from_state="pending",
        to_state="processing",
        event="start_processing"
    ))
    
    sm.add_transition(Transition(
        from_state="processing",
        to_state="shipped",
        event="ship_order"
    ))
    
    sm.add_transition(Transition(
        from_state="shipped",
        to_state="delivered",
        event="confirm_delivery"
    ))
    
    sm.add_transition(Transition(
        from_state="pending",
        to_state="cancelled",
        event="cancel_order"
    ))
    
    sm.add_transition(Transition(
        from_state="processing",
        to_state="cancelled",
        event="cancel_order"
    ))
    
    # Simulate order workflow
    print(f"Initial state: {sm.get_current_state()}\n")
    
    # Event 1: Start processing
    result = sm.trigger_event("start_processing")
    print(f"Event: start_processing")
    print(f"Transitioned: {result['transitioned']}")
    print(f"From '{result.get('from', 'N/A')}' to '{result.get('to', 'N/A')}'")
    print(f"Current state: {sm.get_current_state()}\n")
    
    # Event 2: Ship order
    result = sm.trigger_event("ship_order")
    print(f"Event: ship_order")
    print(f"Transitioned: {result['transitioned']}")
    print(f"From '{result.get('from', 'N/A')}' to '{result.get('to', 'N/A')}'")
    print(f"Current state: {sm.get_current_state()}\n")
    
    # Event 3: Confirm delivery
    result = sm.trigger_event("confirm_delivery")
    print(f"Event: confirm_delivery")
    print(f"Transitioned: {result['transitioned']}")
    print(f"From '{result.get('from', 'N/A')}' to '{result.get('to', 'N/A')}'")
    print(f"Current state: {sm.get_current_state()}")
    print(f"Is final state: {sm.is_final_state()}\n")
    
    # Statistics
    print("=== Statistics ===")
    stats = sm.get_statistics()
    for key, value in stats.items():
        print(f"{key}: {value}")
    
    # Demonstrate cancellation flow
    print("\n\n=== Alternative Flow: Cancellation ===\n")
    sm.reset()
    print(f"Reset to initial state: {sm.get_current_state()}\n")
    
    sm.trigger_event("start_processing")
    print(f"After start_processing: {sm.get_current_state()}")
    
    result = sm.trigger_event("cancel_order")
    print(f"After cancel_order: {sm.get_current_state()}")
    print(f"Is final state: {sm.is_final_state()}")
