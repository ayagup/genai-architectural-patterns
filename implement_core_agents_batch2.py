"""
Implement remaining Core Agent Patterns (06-10)
"""

from pathlib import Path


def implement_pattern_06_hybrid_agent():
    """Implement Pattern 06: Hybrid Agent"""
    code = '''"""
Pattern 06: Hybrid Agent Pattern
Combines reactive and deliberative approaches for balanced performance.
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI


@dataclass
class Stimulus:
    """Input stimulus."""
    type: str
    data: Any
    urgency: int  # 1-10
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class Plan:
    """Deliberated plan."""
    goal: str
    steps: List[str]
    created_at: datetime = field(default_factory=datetime.now)


class HybridAgentPattern:
    """
    Hybrid Agent combining:
    - Reactive layer: Fast responses to urgent stimuli
    - Deliberative layer: Planning for complex tasks
    - Intelligent switching between modes
    """
    
    def __init__(self, name: str = "HybridAgent", model_name: str = "gpt-4"):
        self.name = name
        self.llm = ChatOpenAI(model=model_name, temperature=0.5)
        self.reactive_threshold = 7  # Urgency >= 7 triggers reactive mode
        self.beliefs: Dict[str, Any] = {}
        self.plans: List[Plan] = []
        self.mode_history: List[str] = []
        
    def process(self, stimulus: Stimulus) -> Dict[str, Any]:
        """Process stimulus using hybrid approach."""
        # Decide mode based on urgency
        if stimulus.urgency >= self.reactive_threshold:
            mode = "reactive"
            response = self._react(stimulus)
        else:
            mode = "deliberative"
            response = self._deliberate(stimulus)
        
        self.mode_history.append(mode)
        
        return {
            "stimulus": stimulus.type,
            "mode": mode,
            "urgency": stimulus.urgency,
            "response": response
        }
    
    def _react(self, stimulus: Stimulus) -> str:
        """Reactive response - fast and direct."""
        prompt = ChatPromptTemplate.from_messages([
            ("system", f"You are {self.name} in REACTIVE mode. Respond quickly!"),
            ("human", "URGENT ({urgency}/10): {type} - {data}\\nImmediate action:")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({
            "urgency": stimulus.urgency,
            "type": stimulus.type,
            "data": stimulus.data
        })
        return f"[REACTIVE] {response.content}"
    
    def _deliberate(self, stimulus: Stimulus) -> str:
        """Deliberative response - planned and reasoned."""
        prompt = ChatPromptTemplate.from_messages([
            ("system", f"""You are {self.name} in DELIBERATIVE mode.
            Think carefully and plan your response.
            Current beliefs: {{beliefs}}"""),
            ("human", "Stimulus: {type} ({urgency}/10)\\nData: {data}\\n\\nPlanned response:")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({
            "urgency": stimulus.urgency,
            "type": stimulus.type,
            "data": stimulus.data,
            "beliefs": str(self.beliefs)
        })
        return f"[DELIBERATIVE] {response.content}"
    
    def update_belief(self, key: str, value: Any):
        """Update agent's beliefs (deliberative layer)."""
        self.beliefs[key] = value
    
    def create_plan(self, goal: str, steps: List[str]):
        """Create a plan (deliberative layer)."""
        plan = Plan(goal=goal, steps=steps)
        self.plans.append(plan)
    
    def run(self, stimuli: List[Stimulus]) -> Dict[str, Any]:
        """
        Process multiple stimuli using hybrid approach.
        
        Args:
            stimuli: List of stimuli to process
            
        Returns:
            Results showing mode switching
        """
        results = []
        
        for stimulus in stimuli:
            result = self.process(stimulus)
            results.append(result)
        
        # Calculate mode usage
        reactive_count = self.mode_history.count("reactive")
        deliberative_count = self.mode_history.count("deliberative")
        
        return {
            "agent": self.name,
            "total_stimuli": len(stimuli),
            "results": results,
            "mode_usage": {
                "reactive": reactive_count,
                "deliberative": deliberative_count
            },
            "reactive_threshold": self.reactive_threshold
        }


# Example usage
if __name__ == "__main__":
    print("\\n=== Hybrid Agent Example ===")
    
    agent = HybridAgentPattern(name="HybridBot")
    
    # Set some beliefs for deliberative mode
    agent.update_belief("environment", "office")
    agent.update_belief("time_of_day", "morning")
    
    # Various stimuli with different urgencies
    stimuli = [
        Stimulus(type="meeting_reminder", data="Meeting in 1 hour", urgency=3),
        Stimulus(type="fire_alarm", data="Fire detected on floor 3!", urgency=10),
        Stimulus(type="email", data="New message from colleague", urgency=2),
        Stimulus(type="system_failure", data="Critical service down", urgency=9),
        Stimulus(type="question", data="What's the weather?", urgency=1),
    ]
    
    result = agent.run(stimuli)
    
    print(f"\\nAgent: {result['agent']}")
    print(f"Reactive Threshold: {result['reactive_threshold']}/10")
    print(f"\\nMode Usage:")
    print(f"  Reactive: {result['mode_usage']['reactive']}")
    print(f"  Deliberative: {result['mode_usage']['deliberative']}")
    print(f"\\nProcessing Results:")
    for r in result['results']:
        print(f"\\n  {r['stimulus']} (urgency: {r['urgency']}/10)")
        print(f"  Mode: {r['mode']}")
        print(f"  Response: {r['response'][:100]}...")
'''
    
    path = Path("patterns/core_agent/06_hybrid_agent.py")
    path.write_text(code, encoding='utf-8')
    print(f"✅ Implemented: {path}")


def implement_pattern_07_cognitive_agent():
    """Implement Pattern 07: Cognitive Agent"""
    code = '''"""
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
            ("human", "Event: {event}\\nNew emotional state (one word):")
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
    print("\\n=== Cognitive Agent Example ===")
    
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
    
    print(f"\\nAgent: {result['agent']}")
    print(f"Task: {result['task']}")
    print(f"\\nResult: {result['result'][:200]}...")
    print(f"\\nCognitive State:")
    for key, value in result['cognitive_state'].items():
        print(f"  {key}: {value}")
    print(f"\\nLearning:")
    print(f"  Patterns learned: {result['learning']['patterns_learned']}")
    print(f"  Top patterns: {result['learning']['top_patterns']}")
    print(f"\\nMetacognition:")
    print(f"  {result['metacognition'][:150]}...")
'''
    
    path = Path("patterns/core_agent/07_cognitive_agent.py")
    path.write_text(code, encoding='utf-8')
    print(f"✅ Implemented: {path}")


def implement_pattern_08_goal_oriented():
    """Implement Pattern 08: Goal-Oriented Agent"""
    code = '''"""
Pattern 08: Goal-Oriented Agent Pattern
Agent that explicitly pursues and manages goals.
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI


class GoalStatus(Enum):
    """Status of a goal."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    ABANDONED = "abandoned"


@dataclass
class Goal:
    """A goal the agent pursues."""
    id: str
    description: str
    priority: int  # 1-10
    status: GoalStatus = GoalStatus.PENDING
    sub_goals: List[str] = field(default_factory=list)
    progress: float = 0.0  # 0.0 to 1.0
    created_at: datetime = field(default_factory=datetime.now)
    deadline: Optional[datetime] = None


class GoalOrientedAgentPattern:
    """
    Goal-Oriented Agent that:
    - Maintains explicit goals
    - Prioritizes goals
    - Decomposes goals into sub-goals
    - Tracks progress
    - Adapts when goals fail
    """
    
    def __init__(self, name: str = "GoalAgent", model_name: str = "gpt-4"):
        self.name = name
        self.llm = ChatOpenAI(model=model_name, temperature=0.6)
        self.goals: Dict[str, Goal] = {}
        self.goal_counter = 0
        
    def add_goal(self, description: str, priority: int = 5, deadline: Optional[datetime] = None) -> str:
        """Add a new goal."""
        goal_id = f"goal_{self.goal_counter}"
        self.goal_counter += 1
        
        goal = Goal(
            id=goal_id,
            description=description,
            priority=priority,
            deadline=deadline
        )
        self.goals[goal_id] = goal
        
        print(f"🎯 New goal: {description} (priority: {priority})")
        return goal_id
    
    def decompose_goal(self, goal_id: str) -> List[str]:
        """Decompose a goal into sub-goals."""
        goal = self.goals[goal_id]
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", f"You are {self.name}. Decompose goals into achievable sub-goals."),
            ("human", "Goal: {goal}\\n\\nBreak this down into 3-5 concrete sub-goals:")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({"goal": goal.description})
        
        # Parse sub-goals (simplified)
        sub_goals_text = str(response.content)
        sub_goals = [line.strip() for line in sub_goals_text.split("\\n") if line.strip() and any(c.isdigit() for c in line)]
        
        # Create sub-goal IDs
        sub_goal_ids = []
        for sub_goal_desc in sub_goals[:5]:  # Limit to 5
            sub_id = self.add_goal(sub_goal_desc, priority=goal.priority - 1)
            sub_goal_ids.append(sub_id)
        
        goal.sub_goals = sub_goal_ids
        print(f"📋 Decomposed into {len(sub_goal_ids)} sub-goals")
        
        return sub_goal_ids
    
    def select_next_goal(self) -> Optional[Goal]:
        """Select the next goal to work on."""
        active_goals = [g for g in self.goals.values() 
                       if g.status in [GoalStatus.PENDING, GoalStatus.IN_PROGRESS]]
        
        if not active_goals:
            return None
        
        # Sort by priority, then by deadline
        active_goals.sort(key=lambda g: (
            -g.priority,  # Higher priority first
            g.deadline if g.deadline else datetime.max  # Earlier deadline first
        ))
        
        return active_goals[0]
    
    def work_on_goal(self, goal_id: str) -> Dict[str, Any]:
        """Work on achieving a goal."""
        goal = self.goals[goal_id]
        goal.status = GoalStatus.IN_PROGRESS
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", f"You are {self.name} working on a goal."),
            ("human", """Goal: {goal}
            Priority: {priority}
            Current progress: {progress:.0%}
            
            What actions should I take to make progress on this goal?""")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({
            "goal": goal.description,
            "priority": goal.priority,
            "progress": goal.progress
        })
        
        actions = str(response.content)
        
        # Simulate progress
        goal.progress = min(1.0, goal.progress + 0.3)
        
        if goal.progress >= 1.0:
            goal.status = GoalStatus.COMPLETED
            print(f"✅ Goal completed: {goal.description}")
        
        return {
            "goal_id": goal_id,
            "actions": actions,
            "progress": goal.progress,
            "status": goal.status.value
        }
    
    def run(self, initial_goals: List[Dict[str, Any]], cycles: int = 3) -> Dict[str, Any]:
        """
        Run goal-oriented agent.
        
        Args:
            initial_goals: List of dicts with 'description' and 'priority'
            cycles: Number of work cycles
            
        Returns:
            Results of goal pursuit
        """
        # Add initial goals
        for goal_spec in initial_goals:
            goal_id = self.add_goal(
                goal_spec['description'],
                goal_spec.get('priority', 5)
            )
            # Optionally decompose complex goals
            if goal_spec.get('decompose', False):
                self.decompose_goal(goal_id)
        
        # Work on goals
        results = []
        for cycle in range(cycles):
            print(f"\\n--- Cycle {cycle + 1}/{cycles} ---")
            goal = self.select_next_goal()
            if not goal:
                print("No active goals remaining")
                break
            
            result = self.work_on_goal(goal.id)
            results.append(result)
        
        # Summary
        completed = sum(1 for g in self.goals.values() if g.status == GoalStatus.COMPLETED)
        in_progress = sum(1 for g in self.goals.values() if g.status == GoalStatus.IN_PROGRESS)
        
        return {
            "agent": self.name,
            "total_goals": len(self.goals),
            "completed": completed,
            "in_progress": in_progress,
            "cycles_executed": len(results),
            "work_results": results
        }


# Example usage
if __name__ == "__main__":
    print("\\n=== Goal-Oriented Agent Example ===")
    
    agent = GoalOrientedAgentPattern(name="GoalBot")
    
    initial_goals = [
        {"description": "Learn a new programming language", "priority": 8, "decompose": True},
        {"description": "Improve physical fitness", "priority": 6},
        {"description": "Complete project documentation", "priority": 7}
    ]
    
    result = agent.run(initial_goals, cycles=4)
    
    print("\\n=== Results ===")
    print(f"Agent: {result['agent']}")
    print(f"Total goals created: {result['total_goals']}")
    print(f"Completed: {result['completed']}")
    print(f"In progress: {result['in_progress']}")
    print(f"Cycles executed: {result['cycles_executed']}")
    print("\\nWork done:")
    for i, work in enumerate(result['work_results'], 1):
        print(f"\\n  Cycle {i}: {work['goal_id']}")
        print(f"    Progress: {work['progress']:.0%}")
        print(f"    Status: {work['status']}")
'''
    
    path = Path("patterns/core_agent/08_goal_oriented_agent.py")
    path.write_text(code, encoding='utf-8')
    print(f"✅ Implemented: {path}")


def run_all_implementations():
    """Run all implementations."""
    print("=" * 70)
    print("Implementing Core Agent Patterns 06-08")
    print("=" * 70)
    
    implement_pattern_06_hybrid_agent()
    implement_pattern_07_cognitive_agent()
    implement_pattern_08_goal_oriented()
    
    print("\\n" + "=" * 70)
    print("✅ Implemented 3 more patterns (06-08)")
    print("=" * 70)
    print("\\nProgress: 8/10 Core Agent Patterns complete")
    print("\\nRemaining: 09-10")


if __name__ == "__main__":
    run_all_implementations()
