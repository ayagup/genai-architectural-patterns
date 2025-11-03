"""
Pattern 266: Stub

Purpose: Minimal test implementations with controlled, predetermined responses.
Provides simple, predictable implementations for testing without real dependencies.
"""

from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from collections import defaultdict
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI


class StubType(Enum):
    """Stub implementation types."""
    SIMPLE = "simple"  # Return fixed value
    SEQUENCE = "sequence"  # Return values in sequence
    CONDITIONAL = "conditional"  # Return based on input
    EXCEPTION = "exception"  # Raise exception
    NULL = "null"  # Return None


@dataclass
class StubResponse:
    """Stub response configuration."""
    method_name: str
    stub_type: StubType
    return_value: Any = None
    return_sequence: List[Any] = field(default_factory=list)
    condition: Optional[Callable] = None
    exception: Optional[Exception] = None


class StubAgent:
    """
    Stub Agent - Minimal test implementations.
    
    Features:
    - Simple fixed responses
    - Sequence-based responses
    - Conditional responses
    - Exception simulation
    - Call counting
    - Response history
    - Easy configuration
    - Test isolation
    """
    
    def __init__(self, name: str, target_class: str = ""):
        self.name = name
        self.target_class = target_class
        self.llm = ChatOpenAI(model="gpt-4", temperature=0.3)
        
        # Stub configurations
        self.stubs: Dict[str, StubResponse] = {}
        
        # State tracking
        self.call_counts: Dict[str, int] = defaultdict(int)
        self.sequence_indices: Dict[str, int] = defaultdict(int)
        self.response_history: List[Dict[str, Any]] = []
        
        # Statistics
        self.statistics: Dict[str, Any] = {
            "total_calls": 0,
            "stub_types": {t.value: 0 for t in StubType}
        }
    
    def register_stub(
        self,
        method_name: str,
        stub_type: StubType = StubType.SIMPLE,
        return_value: Any = None,
        return_sequence: List[Any] = None,
        condition: Optional[Callable] = None,
        exception: Optional[Exception] = None
    ):
        """Register a stub for a method."""
        
        stub = StubResponse(
            method_name=method_name,
            stub_type=stub_type,
            return_value=return_value,
            return_sequence=return_sequence or [],
            condition=condition,
            exception=exception
        )
        
        self.stubs[method_name] = stub
    
    def call(
        self,
        method_name: str,
        *args,
        **kwargs
    ) -> Any:
        """Execute stub method call."""
        
        self.call_counts[method_name] += 1
        self.statistics["total_calls"] += 1
        
        # Check if stub is registered
        if method_name not in self.stubs:
            return None
        
        stub = self.stubs[method_name]
        self.statistics["stub_types"][stub.stub_type.value] += 1
        
        result = None
        
        try:
            # Execute based on stub type
            if stub.stub_type == StubType.EXCEPTION:
                if stub.exception:
                    raise stub.exception
                raise Exception(f"Stub exception for {method_name}")
            
            elif stub.stub_type == StubType.NULL:
                result = None
            
            elif stub.stub_type == StubType.SIMPLE:
                result = stub.return_value
            
            elif stub.stub_type == StubType.SEQUENCE:
                if stub.return_sequence:
                    idx = self.sequence_indices[method_name]
                    result = stub.return_sequence[idx % len(stub.return_sequence)]
                    self.sequence_indices[method_name] += 1
                else:
                    result = stub.return_value
            
            elif stub.stub_type == StubType.CONDITIONAL:
                if stub.condition and stub.condition(*args, **kwargs):
                    result = stub.return_value
                else:
                    result = None
            
            # Record response
            self.response_history.append({
                "method": method_name,
                "args": args,
                "kwargs": kwargs,
                "result": result,
                "call_count": self.call_counts[method_name],
                "timestamp": datetime.now()
            })
            
            return result
        
        except Exception as e:
            # Record exception
            self.response_history.append({
                "method": method_name,
                "args": args,
                "kwargs": kwargs,
                "error": str(e),
                "call_count": self.call_counts[method_name],
                "timestamp": datetime.now()
            })
            raise
    
    def reset(self):
        """Reset all stub state."""
        self.call_counts.clear()
        self.sequence_indices.clear()
        self.response_history.clear()
        self.statistics["total_calls"] = 0
        self.statistics["stub_types"] = {t.value: 0 for t in StubType}
    
    def get_call_count(self, method_name: str) -> int:
        """Get call count for method."""
        return self.call_counts[method_name]
    
    def get_responses(self, method_name: str = None) -> List[Dict[str, Any]]:
        """Get response history."""
        if method_name:
            return [r for r in self.response_history if r["method"] == method_name]
        return self.response_history
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get stub statistics."""
        return {
            "name": self.name,
            "target_class": self.target_class,
            "registered_stubs": len(self.stubs),
            **self.statistics
        }


class StubPattern:
    """
    Stub Pattern - Manage test stubs.
    
    Coordinates multiple stub agents for testing.
    """
    
    def __init__(self):
        self.agents: Dict[str, StubAgent] = {}
    
    def create_agent(
        self,
        name: str,
        target_class: str = ""
    ) -> StubAgent:
        """Create a new stub agent."""
        agent = StubAgent(name, target_class)
        self.agents[name] = agent
        print(f"   Created stub agent: {name} (stubbing {target_class or 'generic'})")
        return agent
    
    def run(
        self,
        agent_name: str,
        method_name: str,
        *args,
        **kwargs
    ) -> Dict[str, Any]:
        """Execute stub method call."""
        if agent_name not in self.agents:
            return {"error": f"Agent {agent_name} not found"}
        
        agent = self.agents[agent_name]
        
        try:
            result = agent.call(method_name, *args, **kwargs)
            
            print(f"\n=== Stub Call by {agent_name} ===")
            print(f"Method: {method_name}")
            print(f"Args: {args}")
            print(f"Kwargs: {kwargs}")
            print(f"Result: {result}")
            print(f"Call Count: {agent.get_call_count(method_name)}")
            
            return {
                "agent": agent_name,
                "method": method_name,
                "result": result,
                "call_count": agent.get_call_count(method_name)
            }
        
        except Exception as e:
            print(f"\n=== Stub Exception in {agent_name} ===")
            print(f"Method: {method_name}")
            print(f"Error: {str(e)}")
            
            return {
                "agent": agent_name,
                "method": method_name,
                "error": str(e)
            }


# Example usage
if __name__ == "__main__":
    print("=== Stub Pattern Demo ===\n")
    
    # Create pattern
    pattern = StubPattern()
    
    # Create stub agents
    print("1. Setting up stub agents...")
    
    database_stub = pattern.create_agent("DatabaseStub", "Database")
    api_stub = pattern.create_agent("APIStub", "ExternalAPI")
    
    # Register stubs
    print("\n2. Registering stubs...")
    
    # Simple stub
    database_stub.register_stub(
        "get_user",
        stub_type=StubType.SIMPLE,
        return_value={"id": 1, "name": "Stub User"}
    )
    
    # Sequence stub
    database_stub.register_stub(
        "get_orders",
        stub_type=StubType.SEQUENCE,
        return_sequence=[
            [{"order_id": 1}],
            [{"order_id": 2}],
            [{"order_id": 3}]
        ]
    )
    
    # Conditional stub
    api_stub.register_stub(
        "fetch_data",
        stub_type=StubType.CONDITIONAL,
        return_value={"status": "success", "data": "test"},
        condition=lambda status: status == "active"
    )
    
    # Exception stub
    api_stub.register_stub(
        "dangerous_operation",
        stub_type=StubType.EXCEPTION,
        exception=Exception("Operation not allowed in test")
    )
    
    # Execute stub calls
    print("\n3. Executing stub calls...")
    
    result1 = pattern.run("DatabaseStub", "get_user", user_id=1)
    
    print("\n" + "="*60 + "\n")
    
    # Sequence calls
    result2 = pattern.run("DatabaseStub", "get_orders")
    print("\n" + "="*60 + "\n")
    
    result3 = pattern.run("DatabaseStub", "get_orders")
    print("\n" + "="*60 + "\n")
    
    result4 = pattern.run("DatabaseStub", "get_orders")
    
    print("\n" + "="*60 + "\n")
    
    # Conditional call
    result5 = pattern.run("APIStub", "fetch_data", status="active")
    
    print("\n" + "="*60 + "\n")
    
    # Exception call
    result6 = pattern.run("APIStub", "dangerous_operation")
    
    # Print statistics
    print("\n" + "="*60)
    print("\n4. Final Statistics:")
    
    db_stats = database_stub.get_statistics()
    api_stats = api_stub.get_statistics()
    
    print(f"\nDatabase Stub:")
    for key, value in db_stats.items():
        print(f"   {key}: {value}")
    
    print(f"\nAPI Stub:")
    for key, value in api_stats.items():
        print(f"   {key}: {value}")
    
    print("\n✓ Comprehensive stub with minimal implementations complete!")
