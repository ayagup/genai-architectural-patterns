"""
Pattern 84: Service Agent Pattern
Purpose: Agent that provides services to other agents
"""

from typing import Dict, Any, List, Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate


class ServiceType(Enum):
    """Types of services."""
    COMPUTATION = "computation"
    INFORMATION = "information"
    TRANSLATION = "translation"
    VALIDATION = "validation"
    TRANSFORMATION = "transformation"


@dataclass
class ServiceRequest:
    """A request for service."""
    id: str
    service_type: ServiceType
    payload: Any
    requester: str
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class ServiceResponse:
    """A response from service."""
    request_id: str
    result: Any
    success: bool
    error: str = None
    completed_at: datetime = field(default_factory=datetime.now)


class ServiceAgent:
    """
    Service Agent - Provides services to other agents
    
    Offers specialized services that other agents can consume.
    Maintains service catalog and handles requests.
    """
    
    def __init__(self, name: str, services: List[ServiceType], model_name: str = "gpt-4"):
        self.name = name
        self.services = services
        self.llm = ChatOpenAI(model=model_name, temperature=0.5)
        self.request_history: List[ServiceRequest] = []
        self.response_history: List[ServiceResponse] = []
        
    def provides_service(self, service_type: ServiceType) -> bool:
        """Check if agent provides this service."""
        return service_type in self.services
    
    def process_request(self, request: ServiceRequest) -> ServiceResponse:
        """Process a service request."""
        self.request_history.append(request)
        
        if not self.provides_service(request.service_type):
            response = ServiceResponse(
                request_id=request.id,
                result=None,
                success=False,
                error=f"Service {request.service_type.value} not provided"
            )
            self.response_history.append(response)
            return response
        
        try:
            # Process using LLM
            prompt = ChatPromptTemplate.from_messages([
                ("system", f"You are {self.name}, providing {request.service_type.value} service"),
                ("human", "Process this request: {payload}")
            ])
            
            chain = prompt | self.llm
            result = chain.invoke({"payload": str(request.payload)})
            
            response = ServiceResponse(
                request_id=request.id,
                result=str(result.content),
                success=True
            )
        except Exception as e:
            response = ServiceResponse(
                request_id=request.id,
                result=None,
                success=False,
                error=str(e)
            )
        
        self.response_history.append(response)
        return response
    
    def get_service_catalog(self) -> Dict[str, Any]:
        """Get catalog of provided services."""
        return {
            "agent": self.name,
            "services": [s.value for s in self.services],
            "requests_handled": len(self.request_history),
            "success_rate": sum(1 for r in self.response_history if r.success) / len(self.response_history) if self.response_history else 0
        }


class ServiceAgentPattern:
    """
    Service Agent Pattern - Manages service agents and routing
    """
    
    def __init__(self):
        self.agents: Dict[str, ServiceAgent] = {}
        self.service_registry: Dict[ServiceType, List[str]] = {}
        
    def register_agent(self, agent: ServiceAgent):
        """Register a service agent."""
        self.agents[agent.name] = agent
        
        # Update service registry
        for service in agent.services:
            if service not in self.service_registry:
                self.service_registry[service] = []
            self.service_registry[service].append(agent.name)
        
        print(f"✓ Registered: {agent.name} - Services: {[s.value for s in agent.services]}")
    
    def find_provider(self, service_type: ServiceType) -> ServiceAgent:
        """Find agent that provides service."""
        if service_type in self.service_registry:
            agent_name = self.service_registry[service_type][0]
            return self.agents[agent_name]
        return None
    
    def request_service(self, service_type: ServiceType, payload: Any, requester: str = "client") -> ServiceResponse:
        """Request a service."""
        provider = self.find_provider(service_type)
        
        if not provider:
            return ServiceResponse(
                request_id="no_provider",
                result=None,
                success=False,
                error=f"No provider for {service_type.value}"
            )
        
        request = ServiceRequest(
            id=f"req_{len(provider.request_history) + 1}",
            service_type=service_type,
            payload=payload,
            requester=requester
        )
        
        return provider.process_request(request)
    
    def run(self, requests: List[tuple]) -> Dict[str, Any]:
        """Process multiple service requests."""
        results = []
        
        for service_type, payload in requests:
            response = self.request_service(service_type, payload)
            results.append({
                "service": service_type.value,
                "success": response.success,
                "result": response.result[:100] if response.result else None,
                "error": response.error
            })
        
        return {
            "pattern": "ServiceAgent",
            "total_requests": len(requests),
            "successful": sum(1 for r in results if r['success']),
            "results": results
        }


if __name__ == "__main__":
    print("=== Service Agent Pattern Demo ===\n")
    
    pattern = ServiceAgentPattern()
    
    # Register service providers
    pattern.register_agent(ServiceAgent(
        "ComputeService", 
        [ServiceType.COMPUTATION, ServiceType.VALIDATION]
    ))
    pattern.register_agent(ServiceAgent(
        "DataService",
        [ServiceType.INFORMATION, ServiceType.TRANSFORMATION]
    ))
    pattern.register_agent(ServiceAgent(
        "LinguisticsService",
        [ServiceType.TRANSLATION]
    ))
    
    # Make service requests
    print("\nRequesting services...\n")
    requests = [
        (ServiceType.COMPUTATION, "Calculate fibonacci(10)"),
        (ServiceType.TRANSLATION, "Translate 'hello' to Spanish"),
        (ServiceType.INFORMATION, "Get user data for ID 12345"),
        (ServiceType.VALIDATION, "Validate email: user@example.com")
    ]
    
    summary = pattern.run(requests)
    
    print(f"\nPattern: {summary['pattern']}")
    print(f"Total Requests: {summary['total_requests']}")
    print(f"Successful: {summary['successful']}/{summary['total_requests']}")
    
    print("\nService Results:")
    for result in summary['results']:
        status = "✓" if result['success'] else "✗"
        print(f"  {status} {result['service']}: {result['result'] or result['error']}")
