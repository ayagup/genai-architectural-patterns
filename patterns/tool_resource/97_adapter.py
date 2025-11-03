"""
Pattern 97: Adapter Pattern

Adapt incompatible interfaces between agents or systems, allowing them to work together.
Translates data formats, protocols, and communication patterns.
"""

from typing import Dict, Any, List, Optional, Protocol
from dataclasses import dataclass, field
from datetime import datetime
from abc import ABC, abstractmethod
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
import json


class AgentInterface(ABC):
    """Standard agent interface."""
    
    @abstractmethod
    def process(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Process data in standard format."""
        pass


class LegacySystemA:
    """Legacy system with incompatible interface."""
    
    def execute_command(self, cmd: str, params: List[str]) -> str:
        """Legacy method with string-based interface."""
        return f"LegacyA executed: {cmd} with {params}"


class LegacySystemB:
    """Another legacy system with different interface."""
    
    def run_task(self, task_id: int, config: str) -> tuple:
        """Legacy method returning tuple."""
        return (task_id, f"Task {task_id} completed", config)


@dataclass
class AdaptedRequest:
    """Standardized request format."""
    action: str
    parameters: Dict[str, Any]
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class AdaptedResponse:
    """Standardized response format."""
    success: bool
    data: Any
    message: str
    timestamp: datetime = field(default_factory=datetime.now)


class LegacySystemAAdapter(AgentInterface):
    """Adapter for LegacySystemA."""
    
    def __init__(self):
        self.system = LegacySystemA()
    
    def process(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Adapt standard format to LegacySystemA format."""
        # Convert standard format to legacy format
        cmd = data.get("action", "default")
        params = data.get("parameters", {})
        params_list = [f"{k}={v}" for k, v in params.items()]
        
        # Call legacy method
        result = self.system.execute_command(cmd, params_list)
        
        # Convert result back to standard format
        return {
            "success": True,
            "data": result,
            "message": "LegacySystemA adapted successfully"
        }


class LegacySystemBAdapter(AgentInterface):
    """Adapter for LegacySystemB."""
    
    def __init__(self):
        self.system = LegacySystemB()
    
    def process(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Adapt standard format to LegacySystemB format."""
        # Convert standard format to legacy format
        task_id = hash(data.get("action", "")) % 10000
        config = json.dumps(data.get("parameters", {}))
        
        # Call legacy method
        result_tuple = self.system.run_task(task_id, config)
        
        # Convert tuple result back to standard format
        return {
            "success": True,
            "data": {
                "task_id": result_tuple[0],
                "message": result_tuple[1],
                "config": result_tuple[2]
            },
            "message": "LegacySystemB adapted successfully"
        }


class ModernAgent(AgentInterface):
    """Modern agent with standard interface."""
    
    def __init__(self, name: str, model_name: str = "gpt-4"):
        self.name = name
        self.llm = ChatOpenAI(model=model_name, temperature=0.5)
    
    def process(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Process with LLM."""
        prompt = ChatPromptTemplate.from_messages([
            ("system", f"You are {self.name}. Process the request and provide a response."),
            ("human", "Action: {action}\nParameters: {parameters}")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({
            "action": data.get("action", ""),
            "parameters": str(data.get("parameters", {}))
        })
        
        return {
            "success": True,
            "data": response.content,
            "message": f"Processed by {self.name}"
        }


class AdapterPattern:
    """
    Adapter Pattern - Manage adapters for different systems.
    """
    
    def __init__(self, model_name: str = "gpt-4"):
        self.model_name = model_name
        self.adapters: Dict[str, AgentInterface] = {}
        self.call_history: List[Dict[str, Any]] = []
    
    def register_adapter(self, name: str, adapter: AgentInterface):
        """Register an adapter."""
        self.adapters[name] = adapter
        print(f"Adapter registered: {name}")
    
    def process_request(self, adapter_name: str, request: AdaptedRequest) -> AdaptedResponse:
        """Process request through specified adapter."""
        if adapter_name not in self.adapters:
            return AdaptedResponse(
                success=False,
                data=None,
                message=f"Adapter {adapter_name} not found"
            )
        
        adapter = self.adapters[adapter_name]
        
        # Convert request to dict
        request_data = {
            "action": request.action,
            "parameters": request.parameters
        }
        
        # Process through adapter
        result = adapter.process(request_data)
        
        # Track call
        self.call_history.append({
            "adapter": adapter_name,
            "request": request_data,
            "response": result,
            "timestamp": datetime.now()
        })
        
        # Convert to standard response
        return AdaptedResponse(
            success=result.get("success", False),
            data=result.get("data"),
            message=result.get("message", "")
        )
    
    def run(self, adapter_name: str, action: str, 
            parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Execute through adapter."""
        request = AdaptedRequest(action=action, parameters=parameters)
        response = self.process_request(adapter_name, request)
        
        return {
            "adapter": adapter_name,
            "request": {
                "action": action,
                "parameters": parameters
            },
            "response": {
                "success": response.success,
                "data": response.data,
                "message": response.message
            }
        }
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get adapter usage statistics."""
        return {
            "total_adapters": len(self.adapters),
            "total_calls": len(self.call_history),
            "calls_by_adapter": {
                name: sum(1 for call in self.call_history if call["adapter"] == name)
                for name in self.adapters.keys()
            }
        }


# Example usage
if __name__ == "__main__":
    # Create pattern
    pattern = AdapterPattern()
    
    # Register adapters
    pattern.register_adapter("legacy_a", LegacySystemAAdapter())
    pattern.register_adapter("legacy_b", LegacySystemBAdapter())
    pattern.register_adapter("modern", ModernAgent("ModernProcessor"))
    
    print("\n=== Adapter Pattern Demo ===\n")
    
    # Test LegacySystemA adapter
    print("1. Testing LegacySystemA Adapter:")
    result1 = pattern.run(
        "legacy_a",
        action="deploy",
        parameters={"env": "production", "version": "2.0"}
    )
    print(f"   Action: {result1['request']['action']}")
    print(f"   Response: {result1['response']['data']}")
    print(f"   Message: {result1['response']['message']}\n")
    
    # Test LegacySystemB adapter
    print("2. Testing LegacySystemB Adapter:")
    result2 = pattern.run(
        "legacy_b",
        action="backup",
        parameters={"database": "users", "incremental": True}
    )
    print(f"   Action: {result2['request']['action']}")
    print(f"   Response Data: {result2['response']['data']}")
    print(f"   Message: {result2['response']['message']}\n")
    
    # Test Modern agent
    print("3. Testing Modern Agent:")
    result3 = pattern.run(
        "modern",
        action="analyze",
        parameters={"dataset": "sales_q4", "metric": "revenue"}
    )
    print(f"   Action: {result3['request']['action']}")
    print(f"   Response: {result3['response']['data'][:100]}...")
    print(f"   Message: {result3['response']['message']}\n")
    
    # Show statistics
    print("=== Statistics ===")
    stats = pattern.get_statistics()
    print(f"Total adapters: {stats['total_adapters']}")
    print(f"Total calls: {stats['total_calls']}")
    print(f"Calls by adapter: {stats['calls_by_adapter']}")
