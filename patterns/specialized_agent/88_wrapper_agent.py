"""
Pattern 88: Wrapper Agent Pattern

Wraps legacy systems providing modern interfaces while maintaining backward compatibility.
Features interface adaptation, protocol translation, and behavior enhancement.
"""

from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI


class InterfaceType(Enum):
    """Types of interfaces."""
    LEGACY = "legacy"
    MODERN = "modern"
    REST_API = "rest_api"
    CLI = "cli"
    GUI = "gui"


@dataclass
class LegacySystem:
    """Represents a legacy system."""
    name: str
    interface_type: InterfaceType
    operations: List[str]
    limitations: List[str] = field(default_factory=list)
    
    def execute_legacy_operation(self, operation: str, params: Dict[str, Any]) -> str:
        """Simulate legacy system operation."""
        return f"Legacy {operation} executed with {params}"


@dataclass
class WrapperCall:
    """Records a wrapper invocation."""
    operation: str
    modern_params: Dict[str, Any]
    legacy_params: Dict[str, Any]
    result: Any
    timestamp: datetime = field(default_factory=datetime.now)


class WrapperAgent:
    """Agent that wraps legacy systems with modern interfaces."""
    
    def __init__(self, name: str, legacy_system: LegacySystem, model_name: str = "gpt-4"):
        self.name = name
        self.legacy_system = legacy_system
        self.llm = ChatOpenAI(model=model_name, temperature=0.3)
        self.call_history: List[WrapperCall] = []
        self.modern_operations: Dict[str, Callable] = {}
        self.parameter_mappings: Dict[str, Dict[str, str]] = {}
    
    def register_modern_operation(self, modern_name: str, legacy_name: str, 
                                   param_mapping: Optional[Dict[str, str]] = None):
        """Register a modern operation that wraps a legacy one."""
        self.parameter_mappings[modern_name] = param_mapping or {}
        
        def wrapper(**modern_params):
            return self.invoke_legacy(modern_name, legacy_name, modern_params)
        
        self.modern_operations[modern_name] = wrapper
        print(f"   {self.name}: Registered '{modern_name}' -> '{legacy_name}'")
    
    def invoke_legacy(self, modern_op: str, legacy_op: str, 
                      modern_params: Dict[str, Any]) -> Any:
        """Invoke legacy operation with parameter translation."""
        print(f"\n   {self.name}: Wrapping call to '{modern_op}'")
        
        # Translate parameters
        legacy_params = self._translate_parameters(modern_op, modern_params)
        print(f"   Translated parameters: {legacy_params}")
        
        # Call legacy system
        result = self.legacy_system.execute_legacy_operation(legacy_op, legacy_params)
        
        # Enhance result with LLM
        enhanced_result = self._enhance_result(result, modern_op)
        
        # Record call
        self.call_history.append(WrapperCall(
            operation=modern_op,
            modern_params=modern_params,
            legacy_params=legacy_params,
            result=enhanced_result
        ))
        
        print(f"   Result: {enhanced_result[:80]}...")
        return enhanced_result
    
    def _translate_parameters(self, operation: str, modern_params: Dict[str, Any]) -> Dict[str, Any]:
        """Translate modern parameters to legacy format."""
        mapping = self.parameter_mappings.get(operation, {})
        legacy_params = {}
        
        for modern_key, value in modern_params.items():
            legacy_key = mapping.get(modern_key, modern_key)
            legacy_params[legacy_key] = value
        
        return legacy_params
    
    def _enhance_result(self, legacy_result: str, operation: str) -> str:
        """Enhance legacy result with modern formatting."""
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are enhancing legacy system output for modern applications. "
                      "Format the result in a more user-friendly way."),
            ("human", "Operation: {operation}\nLegacy Result: {result}\n\n"
                     "Provide an enhanced, user-friendly version.")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({
            "operation": operation,
            "result": legacy_result
        })
        
        return response.content
    
    def call(self, operation: str, **params) -> Any:
        """Call a modern operation."""
        if operation not in self.modern_operations:
            raise ValueError(f"Operation '{operation}' not found")
        
        return self.modern_operations[operation](**params)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get wrapper statistics."""
        operation_counts = {}
        for call in self.call_history:
            operation_counts[call.operation] = operation_counts.get(call.operation, 0) + 1
        
        return {
            "total_calls": len(self.call_history),
            "operation_counts": operation_counts,
            "wrapped_system": self.legacy_system.name,
            "modern_operations": list(self.modern_operations.keys())
        }


class WrapperAgentPattern:
    """
    Wrapper Agent Pattern - Legacy system integration.
    
    Wrapper agents provide modern interfaces to legacy systems,
    enabling integration without modifying the legacy code.
    """
    
    def __init__(self):
        self.agents: Dict[str, WrapperAgent] = {}
    
    def register_agent(self, agent: WrapperAgent):
        """Register wrapper agent."""
        self.agents[agent.name] = agent
    
    def run(self, scenarios: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Execute wrapper scenarios."""
        print("=== Wrapper Agent Pattern Demo ===\n")
        
        for scenario in scenarios:
            print(f"\nScenario: {scenario.get('description', 'Unknown')}")
            
            agent_name = scenario.get("agent")
            if agent_name not in self.agents:
                continue
            
            agent = self.agents[agent_name]
            operation = scenario.get("operation")
            params = scenario.get("params", {})
            
            try:
                result = agent.call(operation, **params)
            except Exception as e:
                print(f"   Error: {e}")
        
        # Statistics
        total_calls = sum(
            len(agent.call_history)
            for agent in self.agents.values()
        )
        
        return {
            "pattern": "WrapperAgent",
            "total_agents": len(self.agents),
            "total_calls": total_calls,
            "scenarios": len(scenarios)
        }


# Example usage
if __name__ == "__main__":
    print("=== Wrapper Agent Pattern Demo ===\n")
    
    # Create pattern
    pattern = WrapperAgentPattern()
    
    # Create legacy system
    print("1. Defining legacy system...")
    legacy = LegacySystem(
        name="MainframeDB",
        interface_type=InterfaceType.CLI,
        operations=["FETCH_REC", "UPD_REC", "DEL_REC", "INS_REC"],
        limitations=["Fixed-width fields", "No JSON support", "Cryptic error codes"]
    )
    print(f"   Legacy system: {legacy.name}")
    print(f"   Operations: {', '.join(legacy.operations)}")
    
    # Create wrapper agent
    print("\n2. Creating wrapper agent...")
    wrapper = WrapperAgent("ModernDBWrapper", legacy)
    
    # Register modern operations
    print("\n3. Registering modern operations...")
    wrapper.register_modern_operation(
        modern_name="get_user",
        legacy_name="FETCH_REC",
        param_mapping={"user_id": "REC_ID", "fields": "FLD_LIST"}
    )
    
    wrapper.register_modern_operation(
        modern_name="update_user",
        legacy_name="UPD_REC",
        param_mapping={"user_id": "REC_ID", "data": "FLD_DATA"}
    )
    
    wrapper.register_modern_operation(
        modern_name="delete_user",
        legacy_name="DEL_REC",
        param_mapping={"user_id": "REC_ID"}
    )
    
    pattern.register_agent(wrapper)
    
    # Test scenarios
    print("\n4. Executing modern operations...")
    
    scenarios = [
        {
            "description": "Get user by ID",
            "agent": "ModernDBWrapper",
            "operation": "get_user",
            "params": {"user_id": "12345", "fields": ["name", "email", "age"]}
        },
        {
            "description": "Update user data",
            "agent": "ModernDBWrapper",
            "operation": "update_user",
            "params": {"user_id": "12345", "data": {"email": "new@example.com"}}
        },
        {
            "description": "Delete user",
            "agent": "ModernDBWrapper",
            "operation": "delete_user",
            "params": {"user_id": "67890"}
        }
    ]
    
    summary = pattern.run(scenarios)
    
    print(f"\n5. Summary:")
    print(f"   Total Calls: {summary['total_calls']}")
    print(f"   Scenarios Executed: {summary['scenarios']}")
    
    print("\n6. Wrapper Statistics:")
    stats = wrapper.get_statistics()
    print(f"   Wrapped System: {stats['wrapped_system']}")
    print(f"   Modern Operations: {', '.join(stats['modern_operations'])}")
    print(f"   Operation Counts:")
    for op, count in stats['operation_counts'].items():
        print(f"     {op}: {count}")
    
    print("\n✓ Wrapper agent successfully modernized legacy system!")
