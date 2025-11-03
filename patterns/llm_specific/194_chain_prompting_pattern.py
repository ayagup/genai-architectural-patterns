"""
Pattern 194: Chain Prompting Pattern

Breaks complex tasks into a sequence of simpler prompts where each
prompt builds on previous outputs. Creates dependency chain of prompts.
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI


@dataclass
class PromptStep:
    """Single step in prompt chain."""
    name: str
    prompt_template: str
    depends_on: List[str] = field(default_factory=list)
    output: Optional[str] = None
    timestamp: Optional[datetime] = None


@dataclass
class ChainExecution:
    """Execution trace of prompt chain."""
    steps: List[PromptStep]
    inputs: Dict[str, Any]
    outputs: Dict[str, str]
    execution_order: List[str]
    total_time: float = 0.0


class ChainPromptingAgent:
    """Agent that executes prompt chains."""
    
    def __init__(self, name: str, model_name: str = "gpt-4"):
        self.name = name
        self.llm = ChatOpenAI(model=model_name, temperature=0.7)
        self.steps: Dict[str, PromptStep] = {}
        self.executions: List[ChainExecution] = []
    
    def add_step(self, step: PromptStep):
        """Add step to chain."""
        self.steps[step.name] = step
        print(f"  Added step: {step.name}")
    
    def _resolve_dependencies(self) -> List[str]:
        """Resolve execution order based on dependencies."""
        executed = set()
        execution_order = []
        
        def can_execute(step_name: str) -> bool:
            step = self.steps[step_name]
            return all(dep in executed for dep in step.depends_on)
        
        while len(executed) < len(self.steps):
            made_progress = False
            for step_name in self.steps:
                if step_name not in executed and can_execute(step_name):
                    execution_order.append(step_name)
                    executed.add(step_name)
                    made_progress = True
            
            if not made_progress:
                raise ValueError("Circular dependency detected in prompt chain")
        
        return execution_order
    
    def execute_chain(self, initial_input: Dict[str, Any]) -> ChainExecution:
        """Execute the prompt chain."""
        print(f"\n  {self.name}: Executing prompt chain...")
        start_time = datetime.now()
        
        # Resolve execution order
        execution_order = self._resolve_dependencies()
        print(f"  Execution order: {' → '.join(execution_order)}")
        
        # Execute steps in order
        outputs = {}
        executed_steps = []
        
        for step_name in execution_order:
            step = self.steps[step_name]
            print(f"\n  Executing: {step_name}")
            
            # Prepare input by gathering dependencies
            step_input = initial_input.copy()
            for dep in step.depends_on:
                if dep in outputs:
                    step_input[dep] = outputs[dep]
            
            # Execute step
            prompt = ChatPromptTemplate.from_messages([
                ("system", "You are part of a multi-step reasoning chain."),
                ("human", step.prompt_template)
            ])
            
            chain = prompt | self.llm
            response = chain.invoke(step_input)
            
            output = response.content
            outputs[step_name] = output
            
            step.output = output
            step.timestamp = datetime.now()
            executed_steps.append(step)
            
            print(f"  Output: {output[:100]}...")
        
        end_time = datetime.now()
        execution = ChainExecution(
            steps=executed_steps,
            inputs=initial_input,
            outputs=outputs,
            execution_order=execution_order,
            total_time=(end_time - start_time).total_seconds()
        )
        
        self.executions.append(execution)
        return execution


class ChainPromptingPattern:
    """
    Chain Prompting Pattern - Sequential prompt dependencies.
    
    Breaks complex tasks into dependent steps where each step
    uses outputs from previous steps.
    """
    
    def __init__(self):
        self.agents: Dict[str, ChainPromptingAgent] = {}
    
    def register_agent(self, agent: ChainPromptingAgent):
        """Register chain prompting agent."""
        self.agents[agent.name] = agent
    
    def run(self, initial_inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Execute prompt chains."""
        print("=== Chain Prompting Pattern ===\n")
        
        results = {}
        for agent in self.agents.values():
            execution = agent.execute_chain(initial_inputs)
            results[agent.name] = execution.outputs
        
        return {
            "pattern": "ChainPrompting",
            "agents": len(self.agents),
            "results": results,
            "total_steps": sum(len(a.steps) for a in self.agents.values())
        }


# Example usage
if __name__ == "__main__":
    print("=== Chain Prompting Pattern Demo ===\n")
    
    # Create pattern and agent
    pattern = ChainPromptingPattern()
    agent = ChainPromptingAgent("ArticleWriter")
    
    # Build prompt chain for article writing
    print("1. Building prompt chain...\n")
    
    # Step 1: Research (no dependencies)
    agent.add_step(PromptStep(
        name="research",
        prompt_template="Research key facts about: {topic}. List 5 important facts.",
        depends_on=[]
    ))
    
    # Step 2: Outline (depends on research)
    agent.add_step(PromptStep(
        name="outline",
        prompt_template="Create an article outline about {topic} using these facts:\n{research}",
        depends_on=["research"]
    ))
    
    # Step 3: Introduction (depends on outline)
    agent.add_step(PromptStep(
        name="introduction",
        prompt_template="Write an engaging introduction for this article:\nTopic: {topic}\nOutline: {outline}",
        depends_on=["outline"]
    ))
    
    # Step 4: Body (depends on outline and research)
    agent.add_step(PromptStep(
        name="body",
        prompt_template="Write the main body using:\nOutline: {outline}\nFacts: {research}",
        depends_on=["outline", "research"]
    ))
    
    # Step 5: Conclusion (depends on all previous)
    agent.add_step(PromptStep(
        name="conclusion",
        prompt_template="Write a conclusion that ties together:\nIntro: {introduction}\nBody: {body}",
        depends_on=["introduction", "body"]
    ))
    
    pattern.register_agent(agent)
    
    # Execute chain
    print("\n2. Executing chain...\n")
    summary = pattern.run({"topic": "Artificial Intelligence in Healthcare"})
    
    print(f"\n3. Summary:")
    print(f"   Total steps: {summary['total_steps']}")
    print(f"   Steps executed: {len(agent.executions[0].execution_order)}")
    
    print(f"\n4. Chain Outputs:")
    for step_name, output in agent.executions[0].outputs.items():
        print(f"\n   {step_name}:")
        print(f"   {output[:150]}...")
    
    print(f"\n   Total execution time: {agent.executions[0].total_time:.2f}s")
    
    print("\n✓ Chain prompting: sequential dependent prompts!")
