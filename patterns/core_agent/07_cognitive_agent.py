"""
Pattern 07: Cognitive Agent Pattern
Agent with cognitive processes: perception, memory, learning, reasoning, and decision-making.
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langchain.memory import ConversationBufferMemory


@dataclass
class CognitiveState:
    """Cognitive state of the agent."""
    attention_focus: Optional[str] = None
    working_memory: List[str] = field(default_factory=list)
    emotional_state: str = "neutral"
    cognitive_load: float = 0.0  # 0.0 to 1.0
    timestamp: datetime = field(default_factory=datetime.now)


class CognitiveAgentPattern:
    """
    Cognitive Agent with:
    - Attention mechanisms
    - Working and long-term memory
    - Learning from experience
    - Metacognition (thinking about thinking)
    - Emotional processing
    """
    
    def __init__(self, name: str = "CognitiveAgent", model_name: str = "gpt-4"):
        self.name = name
        self.llm = ChatOpenAI(model=model_name, temperature=0.7)
        self.cognitive_state = CognitiveState()
        self.long_term_memory = ConversationBufferMemory()
        self.learned_patterns: Dict[str, int] = {}  # Pattern -> frequency
        self.metacognitive_insights: List[str] = []
        
    def perceive(self, input_data: str, priority: int = 5):
        """Perceive input with attention mechanism."""
        # Attention: focus on high priority items
        if priority >= 7 or not self.cognitive_state.attention_focus:
            self.cognitive_state.attention_focus = input_data
            print(f"👁️ Attention focused on: {input_data[:50]}...")
        
        # Add to working memory (limited capacity)
        self.cognitive_state.working_memory.append(input_data)
        if len(self.cognitive_state.working_memory) > 5:  # Working memory limit
            self.cognitive_state.working_memory.pop(0)
        
        # Update cognitive load
        self.cognitive_state.cognitive_load = min(1.0, len(self.cognitive_state.working_memory) / 5)
    
    def process_cognitively(self, task: str) -> str:
        """Process task using cognitive capabilities."""
        prompt = ChatPromptTemplate.from_messages([
            ("system", f"""You are {self.name}, a cognitive agent.
            
            Current cognitive state:
            - Attention: {self.cognitive_state.attention_focus}
            - Working memory: {self.cognitive_state.working_memory}
            - Emotional state: {self.cognitive_state.emotional_state}
            - Cognitive load: {self.cognitive_state.cognitive_load:.1%}
            
            Learned patterns: {self.learned_patterns}
            
            Use your cognitive processes to handle this task."""),
            ("human", "{task}")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({"task": task})
        result = str(response.content)
        
        # Store in long-term memory
        self.long_term_memory.save_context(
            {"input": task},
            {"output": result}
        )
        
        return result
    
    def learn_from_experience(self, experience: str):
        """Learn patterns from experiences."""
        # Simple pattern learning: track what we see frequently
        words = experience.lower().split()
        for word in words:
            if len(word) > 3:  # Ignore short words
                self.learned_patterns[word] = self.learned_patterns.get(word, 0) + 1
        
        print(f"📚 Learned from experience. Total patterns: {len(self.learned_patterns)}")
    
    def metacognitive_reflection(self) -> str:
        """Reflect on own cognitive processes."""
        prompt = ChatPromptTemplate.from_messages([
            ("system", f"""You are {self.name}. Engage in metacognition.
            Reflect on your own thinking processes.
            
            Your cognitive state:
            - Cognitive load: {self.cognitive_state.cognitive_load:.1%}
            - Working memory items: {len(self.cognitive_state.working_memory)}
            - Learned patterns: {len(self.learned_patterns)}
            - Previous insights: {self.metacognitive_insights[-3:]}"""),
            ("human", "Reflect: How effectively am I thinking? What can I improve?")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({})
        insight = str(response.content)
        
        self.metacognitive_insights.append(insight)
        return insight
    
    def adjust_emotional_state(self, event: str):
        """Process emotional response to events."""
        prompt = ChatPromptTemplate.from_messages([
            ("system", f"Determine emotional response to event. Current state: {self.cognitive_state.emotional_state}"),
            ("human", "Event: {event}\nNew emotional state (one word):")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({"event": event})
        self.cognitive_state.emotional_state = str(response.content).strip().split()[0].lower()
        print(f"💭 Emotional state: {self.cognitive_state.emotional_state}")
    
    def run(self, task: str, experiences: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Run cognitive agent on a task.
        
        Args:
            task: Main task to process
            experiences: Optional prior experiences to learn from
            
        Returns:
            Results with cognitive state
        """
        # Learn from experiences
        if experiences:
            for exp in experiences:
                self.learn_from_experience(exp)
        
        # Perceive task
        self.perceive(task, priority=8)
        
        # Process cognitively
        result = self.process_cognitively(task)
        
        # Emotional processing
        self.adjust_emotional_state(task)
        
        # Metacognitive reflection
        reflection = self.metacognitive_reflection()
        
        return {
            "agent": self.name,
            "task": task,
            "result": result,
            "cognitive_state": {
                "attention": self.cognitive_state.attention_focus,
                "working_memory_size": len(self.cognitive_state.working_memory),
                "cognitive_load": f"{self.cognitive_state.cognitive_load:.1%}",
                "emotional_state": self.cognitive_state.emotional_state
            },
            "learning": {
                "patterns_learned": len(self.learned_patterns),
                "top_patterns": sorted(self.learned_patterns.items(), key=lambda x: x[1], reverse=True)[:5]
            },
            "metacognition": reflection
        }


# Example usage
if __name__ == "__main__":
    print("\n=== Cognitive Agent Example ===")
    
    agent = CognitiveAgentPattern(name="CognitiveBot")
    
    # Provide experiences to learn from
    experiences = [
        "Users often ask about weather and temperature",
        "System performance issues need quick attention",
        "Data analysis requires careful attention to detail"
    ]
    
    # Run cognitive processing
    result = agent.run(
        task="Analyze the system performance data and provide recommendations",
        experiences=experiences
    )
    
    print(f"\nAgent: {result['agent']}")
    print(f"Task: {result['task']}")
    print(f"\nResult: {result['result'][:200]}...")
    print(f"\nCognitive State:")
    for key, value in result['cognitive_state'].items():
        print(f"  {key}: {value}")
    print(f"\nLearning:")
    print(f"  Patterns learned: {result['learning']['patterns_learned']}")
    print(f"  Top patterns: {result['learning']['top_patterns']}")
    print(f"\nMetacognition:")
    print(f"  {result['metacognition'][:150]}...")
