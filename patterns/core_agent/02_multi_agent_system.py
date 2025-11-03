"""
Pattern 02: Multi-Agent System (MAS)
Multiple agents working together, coordinating and collaborating to achieve goals.
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END
from typing_extensions import TypedDict


@dataclass
class Message:
    """Message exchanged between agents."""
    sender: str
    receiver: str
    content: str
    timestamp: datetime = field(default_factory=datetime.now)


class AgentState(TypedDict):
    """State shared among agents."""
    messages: List[Message]
    current_agent: str
    task: str
    results: Dict[str, Any]
    iteration: int


class Agent:
    """Individual agent in the multi-agent system."""
    
    def __init__(self, name: str, role: str, model_name: str = "gpt-4"):
        self.name = name
        self.role = role
        self.llm = ChatOpenAI(model=model_name, temperature=0.7)
        self.memory: List[Message] = []
    
    def process(self, task: str, context: Dict[str, Any]) -> str:
        """Process a task with given context."""
        prompt = ChatPromptTemplate.from_messages([
            ("system", f"""You are {self.name}, a {self.role} agent.
            Your role is to {self.role}.
            Previous context: {context}"""),
            ("human", "{task}")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({"task": task})
        return str(response.content)
    
    def send_message(self, receiver: str, content: str) -> Message:
        """Send a message to another agent."""
        msg = Message(sender=self.name, receiver=receiver, content=content)
        self.memory.append(msg)
        return msg
    
    def receive_message(self, message: Message):
        """Receive a message from another agent."""
        self.memory.append(message)


class MultiAgentSystemPattern:
    """
    Multi-Agent System implementation using LangGraph.
    
    Features:
    - Multiple specialized agents
    - Agent communication and coordination
    - Shared state management
    - Sequential and parallel execution
    """
    
    def __init__(self):
        self.agents: Dict[str, Agent] = {}
        self.workflow = None
        self.message_history: List[Message] = []
    
    def add_agent(self, agent: Agent):
        """Add an agent to the system."""
        self.agents[agent.name] = agent
    
    def _agent_node(self, state: AgentState, agent_name: str) -> AgentState:
        """Node function for an agent in the workflow."""
        agent = self.agents[agent_name]
        
        # Get relevant messages for this agent
        relevant_msgs = [m for m in state["messages"] if m.receiver == agent_name or m.receiver == "all"]
        context = {
            "messages": [f"{m.sender}: {m.content}" for m in relevant_msgs],
            "results": state["results"]
        }
        
        # Process task
        result = agent.process(state["task"], context)
        
        # Update state
        state["results"][agent_name] = result
        state["current_agent"] = agent_name
        state["iteration"] += 1
        
        return state
    
    def build_workflow(self, agent_sequence: List[str]):
        """Build a sequential workflow through agents."""
        workflow = StateGraph(AgentState)
        
        # Add nodes for each agent
        for agent_name in agent_sequence:
            workflow.add_node(
                agent_name,
                lambda state, name=agent_name: self._agent_node(state, name)
            )
        
        # Add edges to connect agents sequentially
        for i in range(len(agent_sequence) - 1):
            workflow.add_edge(agent_sequence[i], agent_sequence[i + 1])
        
        # Set entry and exit points
        workflow.set_entry_point(agent_sequence[0])
        workflow.add_edge(agent_sequence[-1], END)
        
        self.workflow = workflow.compile()
    
    def broadcast(self, sender: str, content: str):
        """Broadcast a message to all agents."""
        msg = Message(sender=sender, receiver="all", content=content)
        self.message_history.append(msg)
        for agent in self.agents.values():
            if agent.name != sender:
                agent.receive_message(msg)
    
    def run(self, task: str, agent_sequence: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Execute the multi-agent system on a task.
        
        Args:
            task: The task for agents to work on
            agent_sequence: Optional sequence of agents to execute
            
        Returns:
            Dictionary with results from all agents
        """
        if agent_sequence is None:
            agent_sequence = list(self.agents.keys())
        
        if not self.workflow:
            self.build_workflow(agent_sequence)
        
        # Initialize state
        initial_state: AgentState = {
            "messages": [],
            "current_agent": "",
            "task": task,
            "results": {},
            "iteration": 0
        }
        
        # Execute workflow
        final_state = self.workflow.invoke(initial_state)
        
        return {
            "task": task,
            "agents": agent_sequence,
            "results": final_state["results"],
            "iterations": final_state["iteration"]
        }


# Example usage
if __name__ == "__main__":
    print("\n=== Multi-Agent System Example ===")
    
    # Create multi-agent system
    mas = MultiAgentSystemPattern()
    
    # Create specialized agents
    researcher = Agent("Researcher", "research and gather information")
    analyzer = Agent("Analyzer", "analyze data and identify patterns")
    writer = Agent("Writer", "write clear and comprehensive reports")
    
    # Add agents to system
    mas.add_agent(researcher)
    mas.add_agent(analyzer)
    mas.add_agent(writer)
    
    # Run a collaborative task
    task = "Create a report about the benefits of exercise"
    result = mas.run(task, ["Researcher", "Analyzer", "Writer"])
    
    print(f"\nTask: {result['task']}")
    print(f"\nAgent Sequence: {' -> '.join(result['agents'])}")
    print(f"\nResults from each agent:")
    for agent_name, output in result['results'].items():
        print(f"\n{agent_name}:")
        print(f"  {output[:200]}..." if len(output) > 200 else f"  {output}")
    
    print(f"\nTotal iterations: {result['iterations']}")
