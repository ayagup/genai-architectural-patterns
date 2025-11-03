"""
Pattern 267: Test Double

Purpose: Comprehensive test double implementations (dummy, fake, spy, mock, stub).
Provides various testing utilities to replace dependencies with controlled implementations.
"""

from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from collections import defaultdict
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI


class DoubleType(Enum):
    """Types of test doubles."""
    DUMMY = "dummy"  # No logic, just fills parameter
    FAKE = "fake"  # Working implementation, simplified
    SPY = "spy"  # Records calls to real object
    MOCK = "mock"  # Pre-programmed expectations
    STUB = "stub"  # Pre-programmed responses


@dataclass
class DoubleConfiguration:
    """Configuration for test double."""
    name: str
    double_type: DoubleType
    return_value: Any = None
    real_implementation: Optional[Callable] = None
    verify_calls: bool = False


@dataclass
class CallRecord:
    """Record of method call."""
    method: str
    args: tuple
    kwargs: Dict[str, Any]
    result: Any
    timestamp: datetime = field(default_factory=datetime.now)


class TestDouble:
    """
    Test Double - Replace dependencies with test versions.
    
    Features:
    - Multiple double types
    - Call recording
    - Verification
    - Configurable behavior
    - Real implementation wrapping
    - Fake implementations
    - Spy capabilities
    """
    
    def __init__(self, name: str, double_type: DoubleType):
        self.name = name
        self.double_type = double_type
        self.llm = ChatOpenAI(model="gpt-4", temperature=0.3)
        
        # Configuration
        self.methods: Dict[str, DoubleConfiguration] = {}
        
        # Tracking
        self.calls: List[CallRecord] = []
        self.call_counts: Dict[str, int] = defaultdict(int)
        
        # Statistics
        self.statistics: Dict[str, Any] = {
            "type": double_type.value,
            "total_calls": 0,
            "methods_configured": 0
        }
    
    def configure_method(
        self,
        method_name: str,
        return_value: Any = None,
        real_implementation: Optional[Callable] = None,
        verify_calls: bool = False
    ):
        """Configure behavior for a method."""
        
        config = DoubleConfiguration(
            name=method_name,
            double_type=self.double_type,
            return_value=return_value,
            real_implementation=real_implementation,
            verify_calls=verify_calls
        )
        
        self.methods[method_name] = config
        self.statistics["methods_configured"] = len(self.methods)
    
    def call_method(
        self,
        method_name: str,
        *args,
        **kwargs
    ) -> Any:
        """Execute double method call."""
        
        self.call_counts[method_name] += 1
        self.statistics["total_calls"] += 1
        
        result = None
        
        # Execute based on double type
        if self.double_type == DoubleType.DUMMY:
            # Dummy: do nothing, return None
            result = None
        
        elif self.double_type == DoubleType.STUB:
            # Stub: return configured value
            if method_name in self.methods:
                result = self.methods[method_name].return_value
        
        elif self.double_type == DoubleType.FAKE:
            # Fake: working but simplified
            if method_name in self.methods:
                config = self.methods[method_name]
                if config.real_implementation:
                    result = config.real_implementation(*args, **kwargs)
                else:
                    result = config.return_value
            else:
                result = f"Fake {method_name} result"
        
        elif self.double_type == DoubleType.SPY:
            # Spy: record and call real
            if method_name in self.methods:
                config = self.methods[method_name]
                if config.real_implementation:
                    result = config.real_implementation(*args, **kwargs)
        
        elif self.double_type == DoubleType.MOCK:
            # Mock: return expected value
            if method_name in self.methods:
                result = self.methods[method_name].return_value
        
        # Record call
        record = CallRecord(
            method=method_name,
            args=args,
            kwargs=kwargs,
            result=result
        )
        self.calls.append(record)
        
        return result
    
    def verify(self, method_name: str, times: int = None) -> bool:
        """Verify method was called expected times."""
        
        actual_calls = self.call_counts[method_name]
        
        if times is None:
            return actual_calls > 0
        
        return actual_calls == times
    
    def verify_called_with(
        self,
        method_name: str,
        *args,
        **kwargs
    ) -> bool:
        """Verify method was called with specific arguments."""
        
        for call in self.calls:
            if (call.method == method_name and 
                call.args == args and 
                call.kwargs == kwargs):
                return True
        
        return False
    
    def get_calls(self, method_name: str = None) -> List[CallRecord]:
        """Get call records."""
        if method_name:
            return [c for c in self.calls if c.method == method_name]
        return self.calls
    
    def reset(self):
        """Reset all records."""
        self.calls.clear()
        self.call_counts.clear()
        self.statistics["total_calls"] = 0
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get double statistics."""
        return {
            "name": self.name,
            **self.statistics
        }


class TestDoublePattern:
    """
    Test Double Pattern - Manage test doubles.
    
    Factory for creating and managing various test doubles.
    """
    
    def __init__(self):
        self.doubles: Dict[str, TestDouble] = {}
    
    def create_dummy(self, name: str) -> TestDouble:
        """Create a dummy double."""
        double = TestDouble(name, DoubleType.DUMMY)
        self.doubles[name] = double
        print(f"   Created dummy: {name}")
        return double
    
    def create_stub(self, name: str) -> TestDouble:
        """Create a stub double."""
        double = TestDouble(name, DoubleType.STUB)
        self.doubles[name] = double
        print(f"   Created stub: {name}")
        return double
    
    def create_fake(self, name: str) -> TestDouble:
        """Create a fake double."""
        double = TestDouble(name, DoubleType.FAKE)
        self.doubles[name] = double
        print(f"   Created fake: {name}")
        return double
    
    def create_spy(self, name: str) -> TestDouble:
        """Create a spy double."""
        double = TestDouble(name, DoubleType.SPY)
        self.doubles[name] = double
        print(f"   Created spy: {name}")
        return double
    
    def create_mock(self, name: str) -> TestDouble:
        """Create a mock double."""
        double = TestDouble(name, DoubleType.MOCK)
        self.doubles[name] = double
        print(f"   Created mock: {name}")
        return double
    
    def get_double(self, name: str) -> Optional[TestDouble]:
        """Get a double by name."""
        return self.doubles.get(name)
    
    def run(
        self,
        double_name: str,
        method_name: str,
        *args,
        **kwargs
    ) -> Dict[str, Any]:
        """Execute method on double."""
        
        double = self.doubles.get(double_name)
        if not double:
            return {"error": f"Double {double_name} not found"}
        
        result = double.call_method(method_name, *args, **kwargs)
        
        print(f"\n=== Test Double Call: {double_name} ===")
        print(f"Type: {double.double_type.value}")
        print(f"Method: {method_name}")
        print(f"Args: {args}")
        print(f"Kwargs: {kwargs}")
        print(f"Result: {result}")
        
        return {
            "double": double_name,
            "type": double.double_type.value,
            "method": method_name,
            "result": result
        }


# Example usage
if __name__ == "__main__":
    print("=== Test Double Pattern Demo ===\n")
    
    # Create pattern
    pattern = TestDoublePattern()
    
    # Create various test doubles
    print("1. Creating test doubles...")
    
    dummy = pattern.create_dummy("DummyLogger")
    stub = pattern.create_stub("StubDatabase")
    fake = pattern.create_fake("FakeEmailService")
    spy = pattern.create_spy("SpyMetrics")
    mock = pattern.create_mock("MockPayment")
    
    # Configure doubles
    print("\n2. Configuring test doubles...")
    
    stub.configure_method("query", return_value=[{"id": 1, "name": "Test"}])
    
    fake.configure_method(
        "send_email",
        real_implementation=lambda to, subject: f"Fake sent to {to}: {subject}"
    )
    
    spy.configure_method(
        "track_event",
        real_implementation=lambda event: f"Tracked: {event}"
    )
    
    mock.configure_method(
        "process_payment",
        return_value={"status": "success", "transaction_id": "MOCK123"}
    )
    
    # Execute calls
    print("\n3. Executing test double calls...")
    
    result1 = pattern.run("DummyLogger", "log", message="Test message")
    
    print("\n" + "="*60 + "\n")
    
    result2 = pattern.run("StubDatabase", "query", table="users")
    
    print("\n" + "="*60 + "\n")
    
    result3 = pattern.run("FakeEmailService", "send_email", 
                         to="test@example.com", subject="Hello")
    
    print("\n" + "="*60 + "\n")
    
    result4 = pattern.run("SpyMetrics", "track_event", event="user_login")
    
    print("\n" + "="*60 + "\n")
    
    result5 = pattern.run("MockPayment", "process_payment", amount=100.0)
    
    # Verification
    print("\n" + "="*60)
    print("\n4. Verification:")
    
    print(f"Spy verified 'track_event' called: {spy.verify('track_event')}")
    print(f"Mock verified 'process_payment' called once: {mock.verify('process_payment', times=1)}")
    
    # Statistics
    print("\n5. Final Statistics:")
    
    for name, double in pattern.doubles.items():
        stats = double.get_statistics()
        print(f"\n{name}:")
        for key, value in stats.items():
            print(f"   {key}: {value}")
    
    print("\n✓ Comprehensive test double with multiple types complete!")
