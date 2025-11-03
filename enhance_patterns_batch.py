"""
Batch Pattern Enhancement Script
Enhances minimal pattern implementations into full LangChain/LangGraph implementations.
"""

import os
import re
from pathlib import Path
from typing import Dict, List, Tuple

# Pattern enhancement templates with specific implementations
ENHANCEMENT_TEMPLATES = {
    'client_server': '''"""
Pattern {number}: Client-Server Pattern

Purpose: Request-response architecture with centralized service coordination
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END
from typing_extensions import TypedDict


class RequestType(Enum):
    """Types of client requests."""
    QUERY = "query"
    COMMAND = "command"
    STREAM = "stream"


@dataclass
class ClientRequest:
    """Client request to server."""
    client_id: str
    request_type: RequestType
    payload: Any
    request_id: str = field(default_factory=lambda: f"req_{datetime.now().timestamp()}")
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class ServerResponse:
    """Server response to client."""
    request_id: str
    status: str  # success, error, pending
    data: Any
    server_id: str
    processing_time: float = 0.0
    timestamp: datetime = field(default_factory=datetime.now)


class Client:
    """Client that sends requests to server."""
    
    def __init__(self, client_id: str, model_name: str = "gpt-4"):
        self.client_id = client_id
        self.llm = ChatOpenAI(model=model_name, temperature=0.7)
        self.requests_sent: List[ClientRequest] = []
        self.responses_received: List[ServerResponse] = []
    
    def send_request(self, request_type: RequestType, payload: Any) -> ClientRequest:
        """Send request to server."""
        request = ClientRequest(
            client_id=self.client_id,
            request_type=request_type,
            payload=payload
        )
        self.requests_sent.append(request)
        return request
    
    def receive_response(self, response: ServerResponse):
        """Receive response from server."""
        self.responses_received.append(response)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get client statistics."""
        success_count = sum(1 for r in self.responses_received if r.status == "success")
        return {
            "client_id": self.client_id,
            "requests_sent": len(self.requests_sent),
            "responses_received": len(self.responses_received),
            "success_rate": success_count / len(self.responses_received) if self.responses_received else 0.0
        }


class Server:
    """Central server that processes client requests."""
    
    def __init__(self, server_id: str, model_name: str = "gpt-4"):
        self.server_id = server_id
        self.llm = ChatOpenAI(model=model_name, temperature=0.7)
        self.requests_processed: List[ClientRequest] = []
        self.active_connections: Dict[str, Client] = {}
    
    def register_client(self, client: Client):
        """Register a client connection."""
        self.active_connections[client.client_id] = client
    
    def process_request(self, request: ClientRequest) -> ServerResponse:
        """Process client request."""
        start_time = datetime.now()
        
        # Use LLM to process request based on type
        prompt = ChatPromptTemplate.from_messages([
            ("system", f"You are a server processing {request.request_type.value} requests."),
            ("human", "Client {client_id} requests: {payload}")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({
            "client_id": request.client_id,
            "payload": str(request.payload)
        })
        
        end_time = datetime.now()
        processing_time = (end_time - start_time).total_seconds()
        
        self.requests_processed.append(request)
        
        return ServerResponse(
            request_id=request.request_id,
            status="success",
            data=response.content,
            server_id=self.server_id,
            processing_time=processing_time
        )
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get server statistics."""
        avg_processing_time = (
            sum(r.processing_time for r in self.requests_processed) / len(self.requests_processed)
            if self.requests_processed else 0.0
        )
        return {
            "server_id": self.server_id,
            "active_clients": len(self.active_connections),
            "requests_processed": len(self.requests_processed),
            "avg_processing_time": avg_processing_time
        }


class ClientServerPattern:
    """
    Client-Server Pattern - Centralized request-response architecture
    
    Implements client-server communication with request routing and response management.
    """
    
    def __init__(self):
        self.servers: Dict[str, Server] = {}
        self.clients: Dict[str, Client] = {}
        self.message_log: List[Dict[str, Any]] = []
    
    def register_server(self, server: Server):
        """Register a server."""
        self.servers[server.server_id] = server
    
    def register_client(self, client: Client):
        """Register a client."""
        self.clients[client.client_id] = client
    
    def route_request(self, client_id: str, server_id: str, 
                     request_type: RequestType, payload: Any) -> ServerResponse:
        """Route client request to server."""
        client = self.clients.get(client_id)
        server = self.servers.get(server_id)
        
        if not client or not server:
            raise ValueError("Invalid client or server ID")
        
        # Client sends request
        request = client.send_request(request_type, payload)
        
        # Server processes request
        response = server.process_request(request)
        
        # Client receives response
        client.receive_response(response)
        
        # Log the transaction
        self.message_log.append({
            "client_id": client_id,
            "server_id": server_id,
            "request_id": request.request_id,
            "request_type": request_type.value,
            "status": response.status,
            "timestamp": datetime.now()
        })
        
        return response
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get pattern statistics."""
        return {
            "total_servers": len(self.servers),
            "total_clients": len(self.clients),
            "total_requests": len(self.message_log),
            "servers": {sid: server.get_statistics() for sid, server in self.servers.items()},
            "clients": {cid: client.get_statistics() for cid, client in self.clients.items()}
        }


# Example usage
if __name__ == "__main__":
    print("=== Client-Server Pattern Demo ===\\n")
    
    # Create pattern
    pattern = ClientServerPattern()
    
    # Create server
    server = Server("MainServer")
    pattern.register_server(server)
    
    # Create clients
    client1 = Client("Client1")
    client2 = Client("Client2")
    pattern.register_client(client1)
    pattern.register_client(client2)
    
    # Register clients with server
    server.register_client(client1)
    server.register_client(client2)
    
    # Send requests
    print("Sending requests...\\n")
    
    response1 = pattern.route_request(
        "Client1", "MainServer", 
        RequestType.QUERY, 
        "Get user data for ID 123"
    )
    print(f"Response 1: {response1.status} (took {response1.processing_time:.2f}s)")
    
    response2 = pattern.route_request(
        "Client2", "MainServer",
        RequestType.COMMAND,
        "Update database record"
    )
    print(f"Response 2: {response2.status} (took {response2.processing_time:.2f}s)")
    
    response3 = pattern.route_request(
        "Client1", "MainServer",
        RequestType.QUERY,
        "Search for documents"
    )
    print(f"Response 3: {response3.status} (took {response3.processing_time:.2f}s)")
    
    # Show statistics
    print("\\n=== Statistics ===")
    stats = pattern.get_statistics()
    
    print(f"\\nServer Statistics:")
    for server_id, server_stats in stats["servers"].items():
        print(f"  {server_id}:")
        for key, value in server_stats.items():
            print(f"    {key}: {value}")
    
    print(f"\\nClient Statistics:")
    for client_id, client_stats in stats["clients"].items():
        print(f"  {client_id}:")
        for key, value in client_stats.items():
            print(f"    {key}: {value}")
''',
    
    'leader_follower': '''"""
Pattern {number}: Leader-Follower Pattern

Purpose: Dynamic leadership with follower coordination and leader election
"""

from typing import Dict, Any, List, Optional, Set
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI


class AgentRole(Enum):
    """Agent roles in leader-follower pattern."""
    LEADER = "leader"
    FOLLOWER = "follower"
    CANDIDATE = "candidate"


@dataclass
class Task:
    """Task to be executed."""
    task_id: str
    description: str
    priority: int = 1
    assigned_to: Optional[str] = None
    status: str = "pending"  # pending, in_progress, completed
    result: Optional[str] = None


@dataclass
class Vote:
    """Vote in leader election."""
    voter_id: str
    candidate_id: str
    term: int
    timestamp: datetime = field(default_factory=datetime.now)


class LeaderFollowerAgent:
    """Agent that can be leader or follower."""
    
    def __init__(self, agent_id: str, model_name: str = "gpt-4"):
        self.agent_id = agent_id
        self.role = AgentRole.FOLLOWER
        self.llm = ChatOpenAI(model=model_name, temperature=0.7)
        self.current_leader: Optional[str] = None
        self.term = 0
        self.votes_received: List[Vote] = []
        self.tasks_completed: List[Task] = []
        self.leadership_score = 0.0
    
    def become_leader(self, term: int):
        """Become the leader."""
        self.role = AgentRole.LEADER
        self.term = term
        self.leadership_score = 1.0
        print(f"  🔷 {self.agent_id} became LEADER for term {term}")
    
    def become_follower(self, leader_id: str):
        """Become a follower."""
        self.role = AgentRole.FOLLOWER
        self.current_leader = leader_id
        print(f"  ↳ {self.agent_id} following {leader_id}")
    
    def execute_task(self, task: Task) -> str:
        """Execute an assigned task."""
        prompt = ChatPromptTemplate.from_messages([
            ("system", f"You are {self.agent_id}, a {self.role.value} agent. Execute tasks efficiently."),
            ("human", "Task: {description}")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({"description": task.description})
        
        task.status = "completed"
        task.assigned_to = self.agent_id
        task.result = str(response.content)
        self.tasks_completed.append(task)
        
        return task.result
    
    def delegate_task(self, task: Task, follower_id: str) -> str:
        """Leader delegates task to follower."""
        if self.role != AgentRole.LEADER:
            raise ValueError("Only leader can delegate tasks")
        
        task.assigned_to = follower_id
        task.status = "delegated"
        return f"Task {task.task_id} delegated to {follower_id}"


class LeaderFollowerPattern:
    """
    Leader-Follower Pattern - Dynamic leadership with follower coordination
    
    Features:
    - Leader election
    - Task delegation from leader to followers
    - Failover and re-election
    """
    
    def __init__(self):
        self.agents: Dict[str, LeaderFollowerAgent] = {}
        self.current_leader: Optional[str] = None
        self.term = 0
        self.task_queue: List[Task] = []
    
    def register_agent(self, agent: LeaderFollowerAgent):
        """Register an agent."""
        self.agents[agent.agent_id] = agent
    
    def elect_leader(self) -> str:
        """Elect a new leader based on leadership scores."""
        if not self.agents:
            raise ValueError("No agents registered")
        
        self.term += 1
        
        # Simple election: agent with highest leadership score or first agent
        candidates = list(self.agents.values())
        leader = max(candidates, key=lambda a: (a.leadership_score, a.agent_id))
        
        # Update roles
        leader.become_leader(self.term)
        self.current_leader = leader.agent_id
        
        for agent in self.agents.values():
            if agent.agent_id != leader.agent_id:
                agent.become_follower(leader.agent_id)
        
        return leader.agent_id
    
    def submit_task(self, description: str, priority: int = 1) -> Task:
        """Submit a task to be executed."""
        task = Task(
            task_id=f"task_{len(self.task_queue) + 1}",
            description=description,
            priority=priority
        )
        self.task_queue.append(task)
        return task
    
    def process_tasks(self) -> List[Dict[str, Any]]:
        """Leader processes task queue by delegating to followers."""
        if not self.current_leader:
            self.elect_leader()
        
        leader = self.agents[self.current_leader]
        followers = [a for a in self.agents.values() if a.role == AgentRole.FOLLOWER]
        
        if not followers:
            # Leader executes all tasks if no followers
            results = []
            for task in self.task_queue:
                result = leader.execute_task(task)
                results.append({
                    "task_id": task.task_id,
                    "executed_by": leader.agent_id,
                    "status": task.status
                })
            self.task_queue.clear()
            return results
        
        # Delegate tasks to followers in round-robin fashion
        results = []
        for i, task in enumerate(self.task_queue):
            follower = followers[i % len(followers)]
            leader.delegate_task(task, follower.agent_id)
            result = follower.execute_task(task)
            results.append({
                "task_id": task.task_id,
                "delegated_by": leader.agent_id,
                "executed_by": follower.agent_id,
                "status": task.status
            })
        
        self.task_queue.clear()
        return results
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get pattern statistics."""
        leader_stats = None
        if self.current_leader:
            leader = self.agents[self.current_leader]
            leader_stats = {
                "id": leader.agent_id,
                "term": leader.term,
                "tasks_completed": len(leader.tasks_completed)
            }
        
        follower_stats = []
        for agent in self.agents.values():
            if agent.role == AgentRole.FOLLOWER:
                follower_stats.append({
                    "id": agent.agent_id,
                    "tasks_completed": len(agent.tasks_completed)
                })
        
        return {
            "current_term": self.term,
            "leader": leader_stats,
            "followers": follower_stats,
            "total_agents": len(self.agents),
            "pending_tasks": len(self.task_queue)
        }


# Example usage
if __name__ == "__main__":
    print("=== Leader-Follower Pattern Demo ===\\n")
    
    # Create pattern
    pattern = LeaderFollowerPattern()
    
    # Create agents
    agent1 = LeaderFollowerAgent("Agent1")
    agent2 = LeaderFollowerAgent("Agent2")
    agent3 = LeaderFollowerAgent("Agent3")
    
    # Set initial leadership scores
    agent1.leadership_score = 0.9
    agent2.leadership_score = 0.7
    agent3.leadership_score = 0.8
    
    pattern.register_agent(agent1)
    pattern.register_agent(agent2)
    pattern.register_agent(agent3)
    
    # Elect initial leader
    print("Initial Election:")
    leader_id = pattern.elect_leader()
    print(f"\\nCurrent leader: {leader_id}\\n")
    
    # Submit tasks
    print("Submitting tasks...")
    pattern.submit_task("Analyze market trends", priority=3)
    pattern.submit_task("Generate report", priority=2)
    pattern.submit_task("Review data quality", priority=1)
    
    # Process tasks
    print("\\nProcessing tasks...")
    results = pattern.process_tasks()
    
    print("\\nTask Results:")
    for result in results:
        print(f"  Task {result['task_id']}: {result['status']}")
        print(f"    Executed by: {result['executed_by']}")
    
    # Show statistics
    print("\\n=== Statistics ===")
    stats = pattern.get_statistics()
    print(f"Current Term: {stats['current_term']}")
    print(f"\\nLeader: {stats['leader']['id']}")
    print(f"  Tasks Completed: {stats['leader']['tasks_completed']}")
    print(f"\\nFollowers: {len(stats['followers'])}")
    for follower in stats['followers']:
        print(f"  {follower['id']}: {follower['tasks_completed']} tasks completed")
''',
}


def enhance_pattern_file(file_path: Path, pattern_number: str, pattern_name: str, template_key: str = None):
    """Enhance a pattern file with full implementation."""
    
    # If we have a specific template for this pattern, use it
    if template_key and template_key in ENHANCEMENT_TEMPLATES:
        # Replace {number} placeholder without using .format() to avoid brace conflicts
        enhanced_content = ENHANCEMENT_TEMPLATES[template_key].replace("{number}", pattern_number)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(enhanced_content)
        return True, "specific_template"
    
    # Otherwise, generate an enhanced generic template (placeholder for now)
    return False, "no_template"


def main():
    """Main enhancement process."""
    print("=== Pattern Enhancement Script ===\n")
    
    # Patterns to enhance in this batch
    enhancements = [
        ("patterns/distributed_agent/122_client_server.py", "122", "Client-Server", "client_server"),
        ("patterns/distributed_agent/124_leader_follower.py", "124", "Leader-Follower", "leader_follower"),
    ]
    
    enhanced_count = 0
    for file_path, number, name, template in enhancements:
        path = Path(file_path)
        if path.exists():
            success, method = enhance_pattern_file(path, number, name, template)
            if success:
                enhanced_count += 1
                print(f"✅ Enhanced: {file_path} (using {method})")
            else:
                print(f"⏭️  Skipped: {file_path} ({method})")
        else:
            print(f"❌ Not found: {file_path}")
    
    print(f"\n=== Enhancement Complete ===")
    print(f"Enhanced {enhanced_count} patterns")


if __name__ == "__main__":
    main()
