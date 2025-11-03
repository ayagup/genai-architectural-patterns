"""
Pattern 81: Interface Agent Pattern
Purpose: Agent that provides interface to external systems
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate


@dataclass
class InterfaceRequest:
    """A request through interface."""
    id: str
    system: str
    operation: str
    parameters: Dict[str, Any]
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class InterfaceResponse:
    """Response from interface."""
    request_id: str
    status: str
    data: Any
    error: Optional[str] = None
    timestamp: datetime = field(default_factory=datetime.now)


class InterfaceAgent:
    """
    Interface Agent - Bridges AI agents and external systems
    
    Provides standardized interface to external systems,
    handles protocol translation, and manages communication.
    """
    
    def __init__(self, name: str, systems: List[str], model_name: str = "gpt-4"):
        self.name = name
        self.systems = systems
        self.llm = ChatOpenAI(model=model_name, temperature=0.5)
        self.requests: List[InterfaceRequest] = []
        self.responses: List[InterfaceResponse] = []
        
    def can_interface(self, system: str) -> bool:
        """Check if agent can interface with system."""
        return system in self.systems
    
    def send_request(self, request: InterfaceRequest) -> InterfaceResponse:
        """Send request to external system."""
        self.requests.append(request)
        
        if not self.can_interface(request.system):
            response = InterfaceResponse(
                request_id=request.id,
                status="error",
                data=None,
                error=f"Cannot interface with {request.system}"
            )
            self.responses.append(response)
            return response
        
        # Simulate interfacing with LLM
        prompt = ChatPromptTemplate.from_messages([
            ("system", f"You are interfacing with {request.system}. Translate and execute request."),
            ("human", "Operation: {operation}\nParameters: {parameters}")
        ])
        
        chain = prompt | self.llm
        result = chain.invoke({
            "operation": request.operation,
            "parameters": str(request.parameters)
        })
        
        response = InterfaceResponse(
            request_id=request.id,
            status="success",
            data=str(result.content)
        )
        
        self.responses.append(response)
        return response
    
    def get_stats(self) -> Dict[str, Any]:
        """Get interface statistics."""
        success_count = sum(1 for r in self.responses if r.status == "success")
        
        return {
            "agent": self.name,
            "systems": self.systems,
            "total_requests": len(self.requests),
            "successful": success_count,
            "success_rate": success_count / len(self.responses) if self.responses else 0
        }


class InterfaceAgentPattern:
    """Interface Agent Pattern - Manages interface agents."""
    
    def __init__(self):
        self.agents: Dict[str, InterfaceAgent] = {}
        
    def register_agent(self, agent: InterfaceAgent):
        """Register interface agent."""
        self.agents[agent.name] = agent
        print(f"✓ Registered: {agent.name} (systems: {', '.join(agent.systems)})")
    
    def find_agent_for_system(self, system: str) -> Optional[InterfaceAgent]:
        """Find agent that can interface with system."""
        for agent in self.agents.values():
            if agent.can_interface(system):
                return agent
        return None
    
    def execute_request(self, system: str, operation: str, parameters: Dict[str, Any]) -> InterfaceResponse:
        """Execute request on external system."""
        agent = self.find_agent_for_system(system)
        
        if not agent:
            return InterfaceResponse(
                request_id="no_agent",
                status="error",
                data=None,
                error=f"No agent for system {system}"
            )
        
        request = InterfaceRequest(
            id=f"req_{len(agent.requests) + 1}",
            system=system,
            operation=operation,
            parameters=parameters
        )
        
        return agent.send_request(request)
    
    def run(self, requests: List[tuple]) -> Dict[str, Any]:
        """Execute multiple interface requests."""
        results = []
        
        for system, operation, parameters in requests:
            response = self.execute_request(system, operation, parameters)
            results.append({
                "system": system,
                "operation": operation,
                "status": response.status,
                "data": response.data[:100] if response.data else None,
                "error": response.error
            })
        
        return {
            "pattern": "InterfaceAgent",
            "total_requests": len(requests),
            "results": results
        }


if __name__ == "__main__":
    print("=== Interface Agent Pattern Demo ===\n")
    
    pattern = InterfaceAgentPattern()
    
    # Register interface agents
    pattern.register_agent(InterfaceAgent("DatabaseAgent", ["PostgreSQL", "MongoDB"]))
    pattern.register_agent(InterfaceAgent("APIAgent", ["REST", "GraphQL"]))
    pattern.register_agent(InterfaceAgent("FileAgent", ["S3", "FileSystem"]))
    
    print("\nExecuting requests...\n")
    requests = [
        ("PostgreSQL", "query", {"sql": "SELECT * FROM users"}),
        ("REST", "get", {"endpoint": "/api/users"}),
        ("S3", "upload", {"bucket": "data", "file": "report.pdf"}),
    ]
    
    summary = pattern.run(requests)
    
    print(f"Pattern: {summary['pattern']}")
    print(f"Total Requests: {summary['total_requests']}\n")
    
    print("Results:")
    for result in summary['results']:
        status_icon = "✓" if result['status'] == "success" else "✗"
        print(f"  {status_icon} {result['system']}.{result['operation']}: {result['data'] or result['error']}")
