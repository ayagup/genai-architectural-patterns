"""
Implement remaining Core Agent Patterns (03-10)
"""

from pathlib import Path


def implement_pattern_03_autonomous_agent():
    """Implement Pattern 03: Autonomous Agent"""
    code = '''"""
Pattern 03: Autonomous Agent Pattern
An agent that operates independently without external control, making its own decisions.
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain_core.tools import Tool


@dataclass
class AutonomousGoal:
    """A goal the agent pursues autonomously."""
    description: str
    priority: int  # 1-10, higher is more important
    status: str = "pending"  # pending, in_progress, completed, abandoned
    created_at: datetime = field(default_factory=datetime.now)


class AutonomousAgentPattern:
    """
    Autonomous Agent that:
    - Sets and pursues its own goals
    - Makes independent decisions
    - Adapts to changing circumstances
    - Operates without external control
    """
    
    def __init__(self, name: str = "AutonomousAgent", model_name: str = "gpt-4"):
        self.name = name
        self.llm = ChatOpenAI(model=model_name, temperature=0.8)
        self.goals: List[AutonomousGoal] = []
        self.tools: List[Tool] = []
        self.knowledge_base: Dict[str, Any] = {}
        self.action_history: List[str] = []
        self.agent_executor = None
        
    def add_tool(self, tool: Tool):
        """Add a tool for autonomous use."""
        self.tools.append(tool)
        self._rebuild_agent()
    
    def _rebuild_agent(self):
        """Rebuild agent with current tools."""
        if not self.tools:
            return
            
        prompt = ChatPromptTemplate.from_messages([
            ("system", f"""You are {self.name}, an autonomous agent.
            You operate independently and make your own decisions.
            
            Your current goals (prioritized):
            {{goals}}
            
            Your knowledge:
            {{knowledge}}
            
            Make decisions autonomously to achieve your goals."""),
            ("human", "{input}"),
            ("placeholder", "{agent_scratchpad}"),
        ])
        
        agent = create_openai_tools_agent(self.llm, self.tools, prompt)
        self.agent_executor = AgentExecutor(agent=agent, tools=self.tools, verbose=True)
    
    def set_goal(self, description: str, priority: int = 5):
        """Set a new goal autonomously."""
        goal = AutonomousGoal(description=description, priority=priority)
        self.goals.append(goal)
        self.goals.sort(key=lambda g: g.priority, reverse=True)
        print(f"🎯 Goal set: {description} (priority: {priority})")
    
    def get_active_goals(self) -> List[AutonomousGoal]:
        """Get currently active goals."""
        return [g for g in self.goals if g.status in ["pending", "in_progress"]]
    
    def decide_next_action(self) -> str:
        """Autonomously decide the next action."""
        active_goals = self.get_active_goals()
        if not active_goals:
            return "No active goals"
        
        goals_str = "\\n".join([f"- {g.description} (priority: {g.priority})" 
                               for g in active_goals])
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", f"""You are {self.name}. Decide the next best action.
            Goals: {goals_str}
            Knowledge: {self.knowledge_base}
            Recent actions: {self.action_history[-3:]}"""),
            ("human", "What should I do next to make progress on my highest priority goal?")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({})
        return str(response.content)
    
    def execute_autonomous_cycle(self) -> Dict[str, Any]:
        """Execute one autonomous decision-action cycle."""
        # Decide next action
        action = self.decide_next_action()
        
        # Execute if we have tools
        if self.agent_executor and self.get_active_goals():
            highest_goal = self.get_active_goals()[0]
            highest_goal.status = "in_progress"
            
            result = self.agent_executor.invoke({
                "input": action,
                "goals": str([g.description for g in self.get_active_goals()]),
                "knowledge": str(self.knowledge_base)
            })
            
            self.action_history.append(action)
            return {"action": action, "result": result, "goal": highest_goal.description}
        else:
            return {"action": action, "result": "No tools available", "goal": "None"}
    
    def learn(self, key: str, value: Any):
        """Add knowledge to the agent's knowledge base."""
        self.knowledge_base[key] = value
        print(f"📚 Learned: {key} = {value}")
    
    def complete_goal(self, goal_description: str):
        """Mark a goal as completed."""
        for goal in self.goals:
            if goal.description == goal_description:
                goal.status = "completed"
                print(f"✅ Goal completed: {goal_description}")
                break
    
    def run(self, initial_context: Optional[str] = None, cycles: int = 3) -> Dict[str, Any]:
        """
        Run the autonomous agent for specified cycles.
        
        Args:
            initial_context: Optional context to start with
            cycles: Number of autonomous cycles to execute
            
        Returns:
            Dictionary with execution results
        """
        if initial_context:
            self.learn("initial_context", initial_context)
        
        results = []
        for i in range(cycles):
            print(f"\\n--- Cycle {i+1}/{cycles} ---")
            cycle_result = self.execute_autonomous_cycle()
            results.append(cycle_result)
        
        return {
            "agent": self.name,
            "cycles_executed": cycles,
            "results": results,
            "goals_status": [(g.description, g.status) for g in self.goals],
            "knowledge_acquired": len(self.knowledge_base)
        }


# Example usage
if __name__ == "__main__":
    print("\\n=== Autonomous Agent Example ===")
    
    # Create autonomous agent
    agent = AutonomousAgentPattern(name="AutoBot")
    
    # Set autonomous goals
    agent.set_goal("Learn about the environment", priority=8)
    agent.set_goal("Optimize my performance", priority=6)
    agent.set_goal("Help users effectively", priority=9)
    
    # Provide tools
    def search_tool(query: str) -> str:
        """Simulate a search tool."""
        return f"Search results for '{query}': Found relevant information..."
    
    agent.add_tool(Tool(
        name="Search",
        func=search_tool,
        description="Search for information"
    ))
    
    # Give initial knowledge
    agent.learn("environment", "collaborative workspace")
    agent.learn("users", ["Alice", "Bob", "Carol"])
    
    # Run autonomous cycles
    result = agent.run(initial_context="I'm in a team workspace", cycles=2)
    
    print("\\n=== Autonomous Agent Results ===")
    print(f"Agent: {result['agent']}")
    print(f"Cycles: {result['cycles_executed']}")
    print(f"\\nGoals Status:")
    for goal_desc, status in result['goals_status']:
        print(f"  - {goal_desc}: {status}")
    print(f"\\nKnowledge Items: {result['knowledge_acquired']}")
'''
    
    path = Path("patterns/core_agent/03_autonomous_agent.py")
    path.write_text(code, encoding='utf-8')
    print(f"✅ Implemented: {path}")


def implement_pattern_04_reactive_agent():
    """Implement Pattern 04: Reactive Agent"""
    code = '''"""
Pattern 04: Reactive Agent Pattern
An agent that directly reacts to stimuli without internal state or planning.
"""

from typing import Dict, Any, Callable, List
from dataclasses import dataclass, field
from datetime import datetime
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI


@dataclass
class Stimulus:
    """Environmental stimulus that triggers a reaction."""
    type: str
    data: Any
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class Reaction:
    """Agent's reaction to a stimulus."""
    stimulus_type: str
    action: str
    timestamp: datetime = field(default_factory=datetime.now)


class ReactiveAgentPattern:
    """
    Reactive Agent that:
    - Responds directly to environmental stimuli
    - Uses stimulus-response rules
    - No internal state or planning
    - Fast, reflex-like behavior
    """
    
    def __init__(self, name: str = "ReactiveAgent", model_name: str = "gpt-4"):
        self.name = name
        self.llm = ChatOpenAI(model=model_name, temperature=0.3)
        self.reaction_rules: Dict[str, Callable] = {}
        self.reaction_history: List[Reaction] = []
        
    def add_reaction_rule(self, stimulus_type: str, reaction_func: Callable[[Any], str]):
        """Add a stimulus-response rule."""
        self.reaction_rules[stimulus_type] = reaction_func
        print(f"📋 Rule added: {stimulus_type} -> reaction")
    
    def perceive(self, stimulus: Stimulus) -> str:
        """Perceive a stimulus and react immediately."""
        print(f"👁️ Perceived: {stimulus.type}")
        
        # Check for explicit rule
        if stimulus.type in self.reaction_rules:
            action = self.reaction_rules[stimulus.type](stimulus.data)
        else:
            # Use LLM for reactive response
            action = self._llm_react(stimulus)
        
        # Record reaction
        reaction = Reaction(stimulus_type=stimulus.type, action=action)
        self.reaction_history.append(reaction)
        
        return action
    
    def _llm_react(self, stimulus: Stimulus) -> str:
        """Use LLM to generate a quick reactive response."""
        prompt = ChatPromptTemplate.from_messages([
            ("system", f"""You are {self.name}, a reactive agent.
            React quickly and directly to stimuli.
            Do NOT plan or reason deeply - just react immediately."""),
            ("human", "Stimulus type: {type}\\nData: {data}\\n\\nYour immediate reaction:")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({"type": stimulus.type, "data": stimulus.data})
        return str(response.content)
    
    def run(self, stimuli: List[Stimulus]) -> Dict[str, Any]:
        """
        Process a sequence of stimuli reactively.
        
        Args:
            stimuli: List of stimuli to react to
            
        Returns:
            Dictionary with reactions
        """
        reactions = []
        
        for stimulus in stimuli:
            action = self.perceive(stimulus)
            reactions.append({
                "stimulus": stimulus.type,
                "data": stimulus.data,
                "reaction": action
            })
        
        return {
            "agent": self.name,
            "stimuli_processed": len(stimuli),
            "reactions": reactions,
            "total_rules": len(self.reaction_rules)
        }


# Example usage
if __name__ == "__main__":
    print("\\n=== Reactive Agent Example ===")
    
    # Create reactive agent
    agent = ReactiveAgentPattern(name="ReactBot")
    
    # Add reaction rules
    def react_to_danger(data: str) -> str:
        return f"⚠️ ALERT! Immediate evasive action for: {data}"
    
    def react_to_greeting(data: str) -> str:
        return f"👋 Hello! Nice to meet you, {data}!"
    
    def react_to_question(data: str) -> str:
        return f"🤔 Quick answer: Let me help with {data}"
    
    agent.add_reaction_rule("danger", react_to_danger)
    agent.add_reaction_rule("greeting", react_to_greeting)
    agent.add_reaction_rule("question", react_to_question)
    
    # Create stimuli
    stimuli = [
        Stimulus(type="greeting", data="Alice"),
        Stimulus(type="danger", data="fire detected"),
        Stimulus(type="question", data="what time is it?"),
        Stimulus(type="unknown", data="random event"),
    ]
    
    # Run reactive processing
    result = agent.run(stimuli)
    
    print("\\n=== Reaction Results ===")
    print(f"Agent: {result['agent']}")
    print(f"Stimuli processed: {result['stimuli_processed']}")
    print(f"\\nReactions:")
    for r in result['reactions']:
        print(f"\\n  Stimulus: {r['stimulus']}")
        print(f"  Reaction: {r['reaction']}")
'''
    
    path = Path("patterns/core_agent/04_reactive_agent.py")
    path.write_text(code, encoding='utf-8')
    print(f"✅ Implemented: {path}")


def implement_pattern_05_deliberative_agent():
    """Implement Pattern 05: Deliberative Agent"""
    code = '''"""
Pattern 05: Deliberative Agent Pattern
An agent that plans and reasons before acting, using symbolic representations.
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI


@dataclass
class BeliefState:
    """Symbolic representation of agent's beliefs."""
    facts: Dict[str, Any] = field(default_factory=dict)
    rules: List[str] = field(default_factory=list)
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class Plan:
    """A deliberated plan of actions."""
    goal: str
    steps: List[str]
    expected_outcome: str
    confidence: float
    created_at: datetime = field(default_factory=datetime.now)


class DeliberativeAgentPattern:
    """
    Deliberative Agent that:
    - Maintains symbolic world model
    - Plans before acting
    - Reasons about consequences
    - Uses explicit representation of knowledge
    """
    
    def __init__(self, name: str = "DeliberativeAgent", model_name: str = "gpt-4"):
        self.name = name
        self.llm = ChatOpenAI(model=model_name, temperature=0.2)
        self.beliefs = BeliefState()
        self.plans: List[Plan] = []
        self.execution_history: List[Dict[str, Any]] = []
        
    def update_beliefs(self, fact_key: str, fact_value: Any):
        """Update the agent's belief state."""
        self.beliefs.facts[fact_key] = fact_value
        self.beliefs.timestamp = datetime.now()
        print(f"💭 Belief updated: {fact_key} = {fact_value}")
    
    def add_rule(self, rule: str):
        """Add a reasoning rule."""
        self.beliefs.rules.append(rule)
        print(f"📜 Rule added: {rule}")
    
    def deliberate(self, goal: str) -> Plan:
        """Deliberate and create a plan to achieve a goal."""
        print(f"\\n🤔 Deliberating on goal: {goal}")
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", f"""You are {self.name}, a deliberative agent.
            Carefully reason and plan before acting.
            
            Current beliefs:
            Facts: {{facts}}
            Rules: {{rules}}
            
            Create a detailed, step-by-step plan."""),
            ("human", "Goal: {goal}\\n\\nProvide a deliberated plan with steps and expected outcome:")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({
            "facts": str(self.beliefs.facts),
            "rules": str(self.beliefs.rules),
            "goal": goal
        })
        
        # Parse response into plan (simplified)
        plan_text = str(response.content)
        steps = [line.strip() for line in plan_text.split("\\n") if line.strip() and any(char.isdigit() for char in line)]
        
        plan = Plan(
            goal=goal,
            steps=steps if steps else [plan_text],
            expected_outcome="Goal achieved through deliberate action",
            confidence=0.8
        )
        
        self.plans.append(plan)
        print(f"✅ Plan created with {len(plan.steps)} steps")
        return plan
    
    def reason_about_action(self, action: str) -> Dict[str, Any]:
        """Reason about the consequences of an action."""
        prompt = ChatPromptTemplate.from_messages([
            ("system", f"""You are {self.name}. Reason about action consequences.
            Beliefs: {{beliefs}}
            Rules: {{rules}}"""),
            ("human", "Action: {action}\\n\\nAnalyze: What are the likely consequences?")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({
            "action": action,
            "beliefs": str(self.beliefs.facts),
            "rules": str(self.beliefs.rules)
        })
        
        return {
            "action": action,
            "reasoning": str(response.content),
            "beliefs_considered": len(self.beliefs.facts)
        }
    
    def execute_plan(self, plan: Plan) -> Dict[str, Any]:
        """Execute a deliberated plan."""
        print(f"\\n🎯 Executing plan for: {plan.goal}")
        results = []
        
        for i, step in enumerate(plan.steps, 1):
            print(f"  Step {i}: {step}")
            # In real implementation, this would actually execute the step
            # Here we simulate with reasoning
            reasoning = self.reason_about_action(step)
            results.append(reasoning)
        
        execution = {
            "plan": plan.goal,
            "steps_executed": len(plan.steps),
            "results": results,
            "success": True
        }
        
        self.execution_history.append(execution)
        return execution
    
    def run(self, goal: str, initial_beliefs: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Main execution: deliberate and execute a plan for a goal.
        
        Args:
            goal: The goal to achieve
            initial_beliefs: Optional initial beliefs to set
            
        Returns:
            Dictionary with deliberation and execution results
        """
        # Set initial beliefs
        if initial_beliefs:
            for key, value in initial_beliefs.items():
                self.update_beliefs(key, value)
        
        # Deliberate
        plan = self.deliberate(goal)
        
        # Execute
        execution = self.execute_plan(plan)
        
        return {
            "agent": self.name,
            "goal": goal,
            "plan": {
                "steps": plan.steps,
                "confidence": plan.confidence
            },
            "execution": execution,
            "beliefs": self.beliefs.facts
        }


# Example usage
if __name__ == "__main__":
    print("\\n=== Deliberative Agent Example ===")
    
    # Create deliberative agent
    agent = DeliberativeAgentPattern(name="ThinkBot")
    
    # Add reasoning rules
    agent.add_rule("If weather is rainy, take umbrella")
    agent.add_rule("If traffic is heavy, leave early")
    agent.add_rule("If meeting is important, prepare materials")
    
    # Set initial beliefs
    initial_beliefs = {
        "weather": "rainy",
        "traffic": "heavy",
        "meeting_time": "10:00 AM",
        "current_time": "8:30 AM",
        "meeting_importance": "high"
    }
    
    # Run deliberative process
    result = agent.run(
        goal="Attend the important meeting on time",
        initial_beliefs=initial_beliefs
    )
    
    print("\\n=== Deliberation Results ===")
    print(f"Agent: {result['agent']}")
    print(f"Goal: {result['goal']}")
    print(f"\\nPlan (Confidence: {result['plan']['confidence']}):")
    for i, step in enumerate(result['plan']['steps'], 1):
        print(f"  {i}. {step}")
    print(f"\\nExecution: {result['execution']['steps_executed']} steps completed")
'''
    
    path = Path("patterns/core_agent/05_deliberative_agent.py")
    path.write_text(code, encoding='utf-8')
    print(f"✅ Implemented: {path}")


def run_all_implementations():
    """Run all implementations."""
    print("=" * 70)
    print("Implementing Core Agent Patterns 03-05")
    print("=" * 70)
    
    implement_pattern_03_autonomous_agent()
    implement_pattern_04_reactive_agent()
    implement_pattern_05_deliberative_agent()
    
    print("\\n" + "=" * 70)
    print("✅ Implemented 3 more patterns (03-05)")
    print("=" * 70)
    print("\\nProgress: 5/10 Core Agent Patterns complete")
    print("\\nRemaining: 06-10")


if __name__ == "__main__":
    run_all_implementations()
