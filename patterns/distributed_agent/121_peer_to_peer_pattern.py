"""
Pattern 121: Peer-to-Peer Pattern

Decentralized network where agents are equals, communicating directly
with each other without a central coordinator.
"""

from typing import Dict, Any, List, Optional, Set
from dataclasses import dataclass, field
from datetime import datetime
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI


@dataclass
class Peer:
    """Peer agent in P2P network."""
    peer_id: str
    capabilities: List[str]
    connections: Set[str] = field(default_factory=set)
    messages_sent: int = 0
    messages_received: int = 0


@dataclass
class Message:
    """P2P message."""
    from_peer: str
    to_peer: str
    content: str
    timestamp: datetime = field(default_factory=datetime.now)


class PeerToPeerPattern:
    """
    Peer-to-Peer Pattern - Decentralized agent communication.
    """
    
    def __init__(self, model_name: str = "gpt-4"):
        self.llm = ChatOpenAI(model=model_name, temperature=0.7)
        self.peers: Dict[str, Peer] = {}
        self.message_history: List[Message] = []
    
    def add_peer(self, peer: Peer):
        """Add a peer to the network."""
        self.peers[peer.peer_id] = peer
    
    def connect_peers(self, peer1_id: str, peer2_id: str):
        """Establish bidirectional connection between peers."""
        if peer1_id in self.peers and peer2_id in self.peers:
            self.peers[peer1_id].connections.add(peer2_id)
            self.peers[peer2_id].connections.add(peer1_id)
    
    def send_message(self, from_peer: str, to_peer: str, content: str) -> Dict[str, Any]:
        """Send message from one peer to another."""
        if from_peer not in self.peers or to_peer not in self.peers:
            return {"error": "Invalid peer"}
        
        # Check if peers are connected
        if to_peer not in self.peers[from_peer].connections:
            return {"error": "Peers not connected"}
        
        # Create message
        msg = Message(from_peer=from_peer, to_peer=to_peer, content=content)
        self.message_history.append(msg)
        
        # Update stats
        self.peers[from_peer].messages_sent += 1
        self.peers[to_peer].messages_received += 1
        
        return {"status": "sent", "message": msg}
    
    def broadcast(self, from_peer: str, content: str) -> Dict[str, Any]:
        """Broadcast message to all connected peers."""
        if from_peer not in self.peers:
            return {"error": "Invalid peer"}
        
        peer = self.peers[from_peer]
        sent_count = 0
        
        for connected_peer in peer.connections:
            self.send_message(from_peer, connected_peer, content)
            sent_count += 1
        
        return {"status": "broadcast", "sent_to": sent_count}
    
    def run(self, scenario: str) -> Dict[str, Any]:
        """Execute P2P scenario."""
        # Use LLM to coordinate P2P interaction
        prompt = ChatPromptTemplate.from_messages([
            ("system", f"You are coordinating a P2P network with peers: {list(self.peers.keys())}. Describe the interaction."),
            ("human", "{scenario}")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({"scenario": scenario})
        
        return {
            "scenario": scenario,
            "network_size": len(self.peers),
            "total_connections": sum(len(p.connections) for p in self.peers.values()) // 2,
            "description": response.content
        }
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get network statistics."""
        return {
            "total_peers": len(self.peers),
            "total_messages": len(self.message_history),
            "peer_stats": {
                peer_id: {
                    "connections": len(peer.connections),
                    "messages_sent": peer.messages_sent,
                    "messages_received": peer.messages_received
                }
                for peer_id, peer in self.peers.items()
            }
        }


# Example usage
if __name__ == "__main__":
    print("=== Peer-to-Peer Pattern Demo ===\n")
    
    pattern = PeerToPeerPattern()
    
    # Add peers
    pattern.add_peer(Peer(peer_id="peer1", capabilities=["compute", "storage"]))
    pattern.add_peer(Peer(peer_id="peer2", capabilities=["compute", "network"]))
    pattern.add_peer(Peer(peer_id="peer3", capabilities=["storage", "network"]))
    pattern.add_peer(Peer(peer_id="peer4", capabilities=["compute"]))
    
    # Connect peers
    pattern.connect_peers("peer1", "peer2")
    pattern.connect_peers("peer1", "peer3")
    pattern.connect_peers("peer2", "peer3")
    pattern.connect_peers("peer2", "peer4")
    pattern.connect_peers("peer3", "peer4")
    
    print("Network topology established\n")
    
    # Send messages
    pattern.send_message("peer1", "peer2", "Hello from peer1!")
    pattern.send_message("peer2", "peer1", "Hello back from peer2!")
    pattern.broadcast("peer3", "Broadcasting to all connected peers!")
    
    # Run scenario
    result = pattern.run("Distributed file sharing across the P2P network")
    print(f"Scenario: {result['scenario']}")
    print(f"Network size: {result['network_size']} peers")
    print(f"Total connections: {result['total_connections']}")
    print(f"\nDescription: {result['description']}\n")
    
    # Statistics
    print("=== Network Statistics ===")
    stats = pattern.get_statistics()
    print(f"Total peers: {stats['total_peers']}")
    print(f"Total messages: {stats['total_messages']}")
    print("\nPeer Details:")
    for peer_id, info in stats['peer_stats'].items():
        print(f"  {peer_id}: {info['connections']} connections, "
              f"{info['messages_sent']} sent, {info['messages_received']} received")
