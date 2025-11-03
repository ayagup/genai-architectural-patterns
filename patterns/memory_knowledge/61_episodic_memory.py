"""
Pattern 61: Episodic Memory Pattern

Agents store and recall specific experiences/episodes with temporal context.
Like human episodic memory: "I remember when X happened at time Y."
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage


@dataclass
class Episode:
    """Single episode in memory."""
    episode_id: str
    description: str
    context: Dict[str, Any]
    participants: List[str]
    location: Optional[str] = None
    outcome: Optional[str] = None
    emotional_valence: float = 0.0  # -1 (negative) to +1 (positive)
    importance: float = 0.5  # 0 to 1
    timestamp: datetime = field(default_factory=datetime.now)
    tags: List[str] = field(default_factory=list)


@dataclass
class MemoryRecall:
    """Result of memory recall."""
    query: str
    recalled_episodes: List[Episode]
    relevance_scores: Dict[str, float]
    recall_time: datetime = field(default_factory=datetime.now)


class EpisodicMemoryAgent:
    """Agent with episodic memory capabilities."""
    
    def __init__(self, name: str, model_name: str = "gpt-4"):
        self.name = name
        self.llm = ChatOpenAI(model=model_name, temperature=0.7)
        self.episodes: List[Episode] = []
        self.recall_history: List[MemoryRecall] = []
    
    def store_episode(self, episode: Episode):
        """Store new episode in memory."""
        self.episodes.append(episode)
        print(f"   📝 {self.name} stored: {episode.description}")
    
    def recall_by_time(self, start_time: datetime, end_time: datetime) -> List[Episode]:
        """Recall episodes within time range."""
        return [ep for ep in self.episodes 
                if start_time <= ep.timestamp <= end_time]
    
    def recall_by_context(self, context_key: str, context_value: Any) -> List[Episode]:
        """Recall episodes with specific context."""
        return [ep for ep in self.episodes 
                if ep.context.get(context_key) == context_value]
    
    def recall_by_participant(self, participant: str) -> List[Episode]:
        """Recall episodes involving specific participant."""
        return [ep for ep in self.episodes 
                if participant in ep.participants]
    
    def recall_similar(self, query: str, top_k: int = 5) -> MemoryRecall:
        """Recall episodes similar to query using LLM."""
        if not self.episodes:
            return MemoryRecall(query, [], {})
        
        # Create episode descriptions
        episodes_text = "\n".join([
            f"{i+1}. [{ep.timestamp.strftime('%Y-%m-%d %H:%M')}] {ep.description} "
            f"(Participants: {', '.join(ep.participants)})"
            for i, ep in enumerate(self.episodes)
        ])
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", f"You are {self.name} recalling past experiences. "
                      f"Review your episodic memories and identify which ones are most relevant to the query."),
            ("human", f"Your episodic memories:\n{episodes_text}\n\n"
                     f"Query: {query}\n\n"
                     f"List the episode numbers (1-{len(self.episodes)}) most relevant to this query, "
                     f"in order of relevance. Format: just the numbers separated by commas.")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({})
        
        # Parse episode numbers
        content = str(response.content)
        try:
            import re
            numbers = re.findall(r'\d+', content)
            indices = [int(n) - 1 for n in numbers if 0 < int(n) <= len(self.episodes)][:top_k]
            
            recalled = [self.episodes[i] for i in indices if i < len(self.episodes)]
            scores = {ep.episode_id: 1.0 - (i * 0.1) for i, ep in enumerate(recalled)}
            
            result = MemoryRecall(query, recalled, scores)
            self.recall_history.append(result)
            
            return result
        except:
            return MemoryRecall(query, [], {})
    
    def reflect_on_experience(self, episode: Episode) -> str:
        """Reflect on stored episode using LLM."""
        prompt = ChatPromptTemplate.from_messages([
            ("system", f"You are {self.name} reflecting on a past experience."),
            ("human", f"Experience: {episode.description}\n"
                     f"When: {episode.timestamp.strftime('%Y-%m-%d %H:%M')}\n"
                     f"Context: {episode.context}\n"
                     f"Outcome: {episode.outcome}\n\n"
                     f"What did you learn from this experience? (2-3 sentences)")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({})
        
        return str(response.content)[:200]


class EpisodicMemoryPattern:
    """
    Episodic Memory Pattern - Experience-based memory system.
    
    Agents store specific experiences with temporal and contextual information,
    enabling recall of "what happened when" and learning from past experiences.
    """
    
    def __init__(self):
        self.agents: Dict[str, EpisodicMemoryAgent] = {}
    
    def register_agent(self, agent: EpisodicMemoryAgent):
        """Register agent with episodic memory."""
        self.agents[agent.name] = agent
    
    def create_shared_episode(self, episode: Episode):
        """Create episode shared by all agents."""
        for agent in self.agents.values():
            agent.store_episode(episode)
    
    def run(self, scenario: str) -> Dict[str, Any]:
        """Execute episodic memory pattern."""
        total_episodes = sum(len(agent.episodes) for agent in self.agents.values())
        total_recalls = sum(len(agent.recall_history) for agent in self.agents.values())
        
        return {
            "pattern": "EpisodicMemory",
            "total_agents": len(self.agents),
            "total_episodes": total_episodes,
            "total_recalls": total_recalls,
            "scenario": scenario
        }


# Example usage
if __name__ == "__main__":
    print("=== Episodic Memory Pattern Demo ===\n")
    
    # Create pattern
    pattern = EpisodicMemoryPattern()
    
    # Create agent with episodic memory
    print("1. Creating agent with episodic memory...")
    agent = EpisodicMemoryAgent("Alice")
    pattern.register_agent(agent)
    
    # Store episodes
    print("\n2. Storing episodic memories...")
    
    episodes = [
        Episode(
            "ep1",
            "First meeting with project team",
            context={"project": "AI Platform", "phase": "kickoff"},
            participants=["Alice", "Bob", "Carol"],
            location="Conference Room A",
            outcome="Agreed on project timeline",
            emotional_valence=0.8,
            importance=0.9,
            tags=["meeting", "project", "team"]
        ),
        Episode(
            "ep2",
            "Debugged critical production issue",
            context={"project": "AI Platform", "phase": "deployment"},
            participants=["Alice", "Dave"],
            location="Remote",
            outcome="Fixed database connection bug",
            emotional_valence=-0.3,
            importance=0.95,
            tags=["debugging", "production", "urgent"]
        ),
        Episode(
            "ep3",
            "Celebrated successful product launch",
            context={"project": "AI Platform", "phase": "launch"},
            participants=["Alice", "Bob", "Carol", "Dave", "Eve"],
            location="Office",
            outcome="Product launched successfully",
            emotional_valence=1.0,
            importance=1.0,
            tags=["celebration", "launch", "success"]
        ),
        Episode(
            "ep4",
            "Code review session with junior developer",
            context={"project": "AI Platform", "phase": "development"},
            participants=["Alice", "Frank"],
            location="Video call",
            outcome="Improved code quality and mentored junior dev",
            emotional_valence=0.6,
            importance=0.7,
            tags=["code_review", "mentoring", "learning"]
        ),
    ]
    
    for episode in episodes:
        agent.store_episode(episode)
    
    # Recall by different criteria
    print("\n3. Recalling memories by participant...")
    bob_episodes = agent.recall_by_participant("Bob")
    print(f"   Episodes with Bob: {len(bob_episodes)}")
    for ep in bob_episodes:
        print(f"   - {ep.description}")
    
    print("\n4. Recalling memories by context...")
    launch_episodes = agent.recall_by_context("phase", "launch")
    print(f"   Episodes in launch phase: {len(launch_episodes)}")
    for ep in launch_episodes:
        print(f"   - {ep.description}")
    
    print("\n5. Recalling similar memories (semantic search)...")
    queries = [
        "Tell me about times when we had problems",
        "What were our team celebrations?",
        "Experiences with code and development"
    ]
    
    for query in queries:
        print(f"\n   Query: {query}")
        recall = agent.recall_similar(query, top_k=2)
        for ep in recall.recalled_episodes:
            print(f"   - {ep.description} (relevance: {recall.relevance_scores.get(ep.episode_id, 0):.1f})")
    
    # Reflection
    print("\n6. Reflecting on experience...")
    important_ep = max(agent.episodes, key=lambda e: e.importance)
    reflection = agent.reflect_on_experience(important_ep)
    print(f"   Reflecting on: {important_ep.description}")
    print(f"   Reflection: {reflection}")
    
    # Summary
    print("\n7. Memory Statistics:")
    summary = pattern.run("Personal experience tracking")
    print(f"   Total Episodes: {summary['total_episodes']}")
    print(f"   Total Recalls: {summary['total_recalls']}")
    print(f"   Average importance: {sum(ep.importance for ep in agent.episodes) / len(agent.episodes):.2f}")
    print(f"   Average emotional valence: {sum(ep.emotional_valence for ep in agent.episodes) / len(agent.episodes):.2f}")
    
    print("\n✓ Episodic memory pattern enabled experience-based recall!")
