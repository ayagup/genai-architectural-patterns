"""
Pattern 193: Zero-Shot Learning Pattern

LLM performs tasks without any training examples, relying solely on pre-trained knowledge.
Demonstrates ability to generalize to new tasks using instructions alone.
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_openai import ChatOpenAI


class TaskCategory(Enum):
    """Categories of zero-shot tasks."""
    CLASSIFICATION = "classification"
    GENERATION = "generation"
    TRANSLATION = "translation"
    SUMMARIZATION = "summarization"
    QUESTION_ANSWERING = "question_answering"
    REASONING = "reasoning"
    EXTRACTION = "extraction"


@dataclass
class ZeroShotTask:
    """A task to be performed without examples."""
    task_name: str
    category: TaskCategory
    instruction: str
    expected_output_format: Optional[str] = None
    constraints: List[str] = field(default_factory=list)


@dataclass
class ZeroShotResult:
    """Result from zero-shot execution."""
    task_name: str
    category: TaskCategory
    input: str
    output: str
    instruction_used: str
    confidence_estimate: Optional[float] = None
    timestamp: datetime = field(default_factory=datetime.now)


class ZeroShotAgent:
    """Agent that performs tasks without examples."""
    
    def __init__(self, name: str, model_name: str = "gpt-4", temperature: float = 0.7):
        self.name = name
        self.llm = ChatOpenAI(model=model_name, temperature=temperature)
        self.task_registry: Dict[str, ZeroShotTask] = {}
        self.results: List[ZeroShotResult] = []
    
    def register_task(self, task: ZeroShotTask):
        """Register a task the agent can perform."""
        self.task_registry[task.task_name] = task
        print(f"📋 {self.name} registered task: {task.task_name} ({task.category.value})")
    
    def create_zero_shot_prompt(self, task: ZeroShotTask, input_text: str) -> str:
        """Create prompt for zero-shot execution."""
        prompt_parts = []
        
        # Task instruction
        prompt_parts.append(f"Task: {task.instruction}")
        
        # Output format if specified
        if task.expected_output_format:
            prompt_parts.append(f"\nExpected Output Format: {task.expected_output_format}")
        
        # Constraints if any
        if task.constraints:
            prompt_parts.append("\nConstraints:")
            for constraint in task.constraints:
                prompt_parts.append(f"- {constraint}")
        
        # The actual input
        prompt_parts.append(f"\nInput: {input_text}")
        prompt_parts.append("\nOutput:")
        
        return "\n".join(prompt_parts)
    
    def execute_task(self, task_name: str, input_text: str) -> ZeroShotResult:
        """Execute a registered task on input."""
        if task_name not in self.task_registry:
            raise ValueError(f"Task '{task_name}' not registered")
        
        task = self.task_registry[task_name]
        prompt_text = self.create_zero_shot_prompt(task, input_text)
        
        # Execute with LLM
        prompt = ChatPromptTemplate.from_messages([
            ("system", f"You are {self.name}, a capable AI assistant. "
                      f"Follow the instructions precisely and provide high-quality output."),
            ("human", "{prompt}")
        ])
        
        chain = prompt | self.llm | StrOutputParser()
        output = chain.invoke({"prompt": prompt_text})
        
        result = ZeroShotResult(
            task_name=task_name,
            category=task.category,
            input=input_text,
            output=output,
            instruction_used=task.instruction
        )
        
        self.results.append(result)
        return result
    
    def execute_adhoc(self, instruction: str, input_text: str, 
                     category: TaskCategory = TaskCategory.GENERATION) -> ZeroShotResult:
        """Execute an ad-hoc task without prior registration."""
        adhoc_task = ZeroShotTask(
            task_name=f"adhoc_{len(self.results)}",
            category=category,
            instruction=instruction
        )
        
        prompt_text = self.create_zero_shot_prompt(adhoc_task, input_text)
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", f"You are {self.name}. Follow instructions and provide quality output."),
            ("human", "{prompt}")
        ])
        
        chain = prompt | self.llm | StrOutputParser()
        output = chain.invoke({"prompt": prompt_text})
        
        result = ZeroShotResult(
            task_name=adhoc_task.task_name,
            category=category,
            input=input_text,
            output=output,
            instruction_used=instruction
        )
        
        self.results.append(result)
        return result
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get agent statistics."""
        category_counts = {}
        for result in self.results:
            cat = result.category.value
            category_counts[cat] = category_counts.get(cat, 0) + 1
        
        return {
            "name": self.name,
            "registered_tasks": len(self.task_registry),
            "total_executions": len(self.results),
            "tasks_by_category": category_counts
        }


class ZeroShotLearningPattern:
    """
    Zero-Shot Learning Pattern - Task execution without training examples.
    
    Leverages LLM's pre-trained knowledge to perform tasks based solely
    on natural language instructions, without any demonstration examples.
    """
    
    def __init__(self, model_name: str = "gpt-4"):
        self.model_name = model_name
        self.agents: Dict[str, ZeroShotAgent] = {}
        self.task_library: Dict[str, ZeroShotTask] = {}
    
    def create_agent(self, name: str) -> ZeroShotAgent:
        """Create a zero-shot capable agent."""
        agent = ZeroShotAgent(name, self.model_name)
        self.agents[name] = agent
        return agent
    
    def register_task_template(self, task: ZeroShotTask):
        """Register a task template in the library."""
        self.task_library[task.task_name] = task
        print(f"📚 Task template registered: {task.task_name}")
    
    def create_task(self, task_name: str, category: TaskCategory, 
                   instruction: str, **kwargs) -> ZeroShotTask:
        """Create and register a task template."""
        task = ZeroShotTask(
            task_name=task_name,
            category=category,
            instruction=instruction,
            expected_output_format=kwargs.get('expected_output_format'),
            constraints=kwargs.get('constraints', [])
        )
        self.register_task_template(task)
        return task
    
    def assign_task_to_agent(self, agent_name: str, task_name: str):
        """Assign a task from library to an agent."""
        if agent_name not in self.agents:
            raise ValueError(f"Agent '{agent_name}' not found")
        if task_name not in self.task_library:
            raise ValueError(f"Task '{task_name}' not in library")
        
        agent = self.agents[agent_name]
        task = self.task_library[task_name]
        agent.register_task(task)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get pattern statistics."""
        return {
            "total_agents": len(self.agents),
            "task_templates": len(self.task_library),
            "agents": {name: agent.get_statistics() for name, agent in self.agents.items()}
        }


# Example usage
if __name__ == "__main__":
    print("=== Zero-Shot Learning Pattern Demo ===\n")
    
    # Create pattern
    print("1. Creating zero-shot learning pattern...")
    pattern = ZeroShotLearningPattern()
    
    # Create agent
    agent = pattern.create_agent("ZeroShotMaster")
    
    # Task 1: Text Classification
    print(f"\n{'='*70}")
    print("📝 Task 1: Text Classification (Zero-Shot)")
    print(f"{'='*70}\n")
    
    classification_task = pattern.create_task(
        task_name="sentiment_classification",
        category=TaskCategory.CLASSIFICATION,
        instruction="Classify the sentiment of the given text as Positive, Negative, or Neutral.",
        expected_output_format="Single word: Positive, Negative, or Neutral",
        constraints=["Provide only the classification", "No explanation needed"]
    )
    
    pattern.assign_task_to_agent("ZeroShotMaster", "sentiment_classification")
    
    test_texts = [
        "This is absolutely fantastic! Best purchase ever!",
        "Completely disappointed. Waste of money.",
        "It's okay, does what it's supposed to do."
    ]
    
    print("Testing zero-shot classification:\n")
    for text in test_texts:
        result = agent.execute_task("sentiment_classification", text)
        print(f"Text: {result.input}")
        print(f"Classification: {result.output.strip()}\n")
    
    # Task 2: Question Answering
    print(f"\n{'='*70}")
    print("❓ Task 2: Question Answering (Zero-Shot)")
    print(f"{'='*70}\n")
    
    qa_task = pattern.create_task(
        task_name="question_answering",
        category=TaskCategory.QUESTION_ANSWERING,
        instruction="Answer the question concisely based on general knowledge.",
        expected_output_format="2-3 sentences maximum",
        constraints=["Be factual and accurate", "Cite key points only"]
    )
    
    pattern.assign_task_to_agent("ZeroShotMaster", "question_answering")
    
    questions = [
        "What is the capital of France?",
        "How does photosynthesis work?",
        "Who wrote Romeo and Juliet?"
    ]
    
    print("Testing zero-shot Q&A:\n")
    for question in questions:
        result = agent.execute_task("question_answering", question)
        print(f"Q: {result.input}")
        print(f"A: {result.output.strip()}\n")
    
    # Task 3: Ad-hoc Execution (no prior registration)
    print(f"\n{'='*70}")
    print("🚀 Task 3: Ad-hoc Execution (Zero-Shot)")
    print(f"{'='*70}\n")
    
    adhoc_result = agent.execute_adhoc(
        instruction="Extract all email addresses from the text",
        input_text="Contact us at support@example.com or sales@company.org for more info.",
        category=TaskCategory.EXTRACTION
    )
    
    print(f"Instruction: {adhoc_result.instruction_used}")
    print(f"Input: {adhoc_result.input}")
    print(f"Extracted: {adhoc_result.output.strip()}\n")
    
    # Task 4: Translation
    print(f"\n{'='*70}")
    print("🌍 Task 4: Translation (Zero-Shot)")
    print(f"{'='*70}\n")
    
    translation_task = pattern.create_task(
        task_name="english_to_spanish",
        category=TaskCategory.TRANSLATION,
        instruction="Translate the English text to Spanish.",
        expected_output_format="Spanish translation only"
    )
    
    pattern.assign_task_to_agent("ZeroShotMaster", "english_to_spanish")
    
    translate_texts = [
        "Hello, how are you?",
        "The weather is beautiful today.",
        "I love learning new things."
    ]
    
    print("Testing zero-shot translation:\n")
    for text in translate_texts:
        result = agent.execute_task("english_to_spanish", text)
        print(f"English: {result.input}")
        print(f"Spanish: {result.output.strip()}\n")
    
    # Statistics
    print(f"\n{'='*70}")
    print("📊 Zero-Shot Learning Statistics")
    print(f"{'='*70}")
    
    stats = pattern.get_statistics()
    
    print(f"   Total agents: {stats['total_agents']}")
    print(f"   Task templates: {stats['task_templates']}")
    
    for agent_name, agent_stats in stats['agents'].items():
        print(f"\n   Agent: {agent_name}")
        print(f"   - Registered tasks: {agent_stats['registered_tasks']}")
        print(f"   - Total executions: {agent_stats['total_executions']}")
        print(f"   - Tasks by category:")
        for category, count in agent_stats['tasks_by_category'].items():
            print(f"     * {category}: {count}")
    
    print("\n✓ Zero-shot learning enabled task execution without examples!")
