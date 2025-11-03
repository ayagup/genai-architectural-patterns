"""
Pattern 191: Prompt Engineering Pattern

Systematic design and optimization of prompts for LLMs.
Implements multiple prompt engineering techniques for effective LLM interaction.
"""

from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from langchain_core.prompts import ChatPromptTemplate, PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_openai import ChatOpenAI


class PromptTechnique(Enum):
    """Prompt engineering techniques."""
    ZERO_SHOT = "zero_shot"
    FEW_SHOT = "few_shot"
    CHAIN_OF_THOUGHT = "chain_of_thought"
    ROLE_BASED = "role_based"
    TEMPLATE = "template"
    STRUCTURED = "structured"


@dataclass
class PromptExample:
    """Example for few-shot learning."""
    input: str
    output: str
    explanation: Optional[str] = None


@dataclass
class PromptTemplate:
    """Prompt template with variables."""
    name: str
    technique: PromptTechnique
    system_message: str
    user_template: str
    variables: List[str]
    examples: List[PromptExample] = field(default_factory=list)
    output_format: Optional[str] = None


@dataclass
class PromptResult:
    """Result of prompt execution."""
    prompt_used: str
    technique: PromptTechnique
    response: str
    metadata: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)


class PromptEngineer:
    """Engineer with multiple prompt techniques."""
    
    def __init__(self, model_name: str = "gpt-4", temperature: float = 0.7):
        self.llm = ChatOpenAI(model=model_name, temperature=temperature)
        self.templates: Dict[str, PromptTemplate] = {}
        self.results: List[PromptResult] = []
    
    def create_zero_shot_prompt(self, task: str, context: Optional[str] = None) -> str:
        """Create zero-shot prompt."""
        if context:
            return f"Context: {context}\n\nTask: {task}\n\nProvide a clear and comprehensive answer."
        return f"Task: {task}\n\nProvide a clear and comprehensive answer."
    
    def create_few_shot_prompt(self, task: str, examples: List[PromptExample]) -> str:
        """Create few-shot prompt with examples."""
        prompt_parts = ["Here are some examples:\n"]
        
        for i, ex in enumerate(examples, 1):
            prompt_parts.append(f"\nExample {i}:")
            prompt_parts.append(f"Input: {ex.input}")
            prompt_parts.append(f"Output: {ex.output}")
            if ex.explanation:
                prompt_parts.append(f"Why: {ex.explanation}")
        
        prompt_parts.append(f"\n\nNow, apply the same pattern:")
        prompt_parts.append(f"Input: {task}")
        prompt_parts.append("Output:")
        
        return "\n".join(prompt_parts)
    
    def create_chain_of_thought_prompt(self, task: str) -> str:
        """Create chain-of-thought prompt."""
        return (f"{task}\n\n"
                f"Let's approach this step-by-step:\n"
                f"1. First, identify the key components\n"
                f"2. Then, analyze the relationships\n"
                f"3. Finally, synthesize the answer\n\n"
                f"Think through each step carefully:")
    
    def create_role_based_prompt(self, task: str, role: str, expertise: List[str]) -> str:
        """Create role-based prompt."""
        expertise_text = ", ".join(expertise)
        return (f"You are a {role} with expertise in {expertise_text}. "
                f"Use your specialized knowledge to address this:\n\n{task}")
    
    def execute_prompt(self, prompt: str, technique: PromptTechnique, 
                      system_message: Optional[str] = None) -> PromptResult:
        """Execute prompt and return result."""
        messages = []
        
        if system_message:
            messages.append(("system", system_message))
        
        messages.append(("human", prompt))
        
        chat_prompt = ChatPromptTemplate.from_messages(messages)
        chain = chat_prompt | self.llm | StrOutputParser()
        
        response = chain.invoke({})
        
        result = PromptResult(
            prompt_used=prompt,
            technique=technique,
            response=response,
            metadata={"system_message": system_message}
        )
        
        self.results.append(result)
        return result
    
    def register_template(self, template: PromptTemplate):
        """Register a reusable prompt template."""
        self.templates[template.name] = template
    
    def use_template(self, template_name: str, **kwargs) -> PromptResult:
        """Use a registered template with variables."""
        if template_name not in self.templates:
            raise ValueError(f"Template '{template_name}' not found")
        
        template = self.templates[template_name]
        
        # Substitute variables
        prompt = template.user_template
        for var in template.variables:
            if var in kwargs:
                prompt = prompt.replace(f"{{{var}}}", str(kwargs[var]))
        
        # Add examples if few-shot
        if template.technique == PromptTechnique.FEW_SHOT and template.examples:
            prompt = self.create_few_shot_prompt(prompt, template.examples)
        
        # Add output format if specified
        if template.output_format:
            prompt += f"\n\nOutput format: {template.output_format}"
        
        return self.execute_prompt(prompt, template.technique, template.system_message)


class PromptEngineeringPattern:
    """
    Prompt Engineering Pattern - Systematic prompt design and optimization.
    
    Provides multiple techniques for crafting effective prompts including
    zero-shot, few-shot, chain-of-thought, and role-based prompting.
    """
    
    def __init__(self, model_name: str = "gpt-4"):
        self.engineer = PromptEngineer(model_name)
        self.technique_usage: Dict[PromptTechnique, int] = {t: 0 for t in PromptTechnique}
    
    def zero_shot(self, task: str, context: Optional[str] = None) -> PromptResult:
        """Execute zero-shot prompting."""
        prompt = self.engineer.create_zero_shot_prompt(task, context)
        result = self.engineer.execute_prompt(prompt, PromptTechnique.ZERO_SHOT)
        self.technique_usage[PromptTechnique.ZERO_SHOT] += 1
        return result
    
    def few_shot(self, task: str, examples: List[PromptExample]) -> PromptResult:
        """Execute few-shot prompting."""
        prompt = self.engineer.create_few_shot_prompt(task, examples)
        result = self.engineer.execute_prompt(prompt, PromptTechnique.FEW_SHOT)
        self.technique_usage[PromptTechnique.FEW_SHOT] += 1
        return result
    
    def chain_of_thought(self, task: str) -> PromptResult:
        """Execute chain-of-thought prompting."""
        prompt = self.engineer.create_chain_of_thought_prompt(task)
        result = self.engineer.execute_prompt(
            prompt, 
            PromptTechnique.CHAIN_OF_THOUGHT,
            "You are a careful thinker who explains reasoning step-by-step."
        )
        self.technique_usage[PromptTechnique.CHAIN_OF_THOUGHT] += 1
        return result
    
    def role_based(self, task: str, role: str, expertise: List[str]) -> PromptResult:
        """Execute role-based prompting."""
        prompt = self.engineer.create_role_based_prompt(task, role, expertise)
        result = self.engineer.execute_prompt(prompt, PromptTechnique.ROLE_BASED)
        self.technique_usage[PromptTechnique.ROLE_BASED] += 1
        return result
    
    def create_template(self, name: str, technique: PromptTechnique, 
                       system_message: str, user_template: str, 
                       variables: List[str], **kwargs) -> PromptTemplate:
        """Create and register a prompt template."""
        template = PromptTemplate(
            name=name,
            technique=technique,
            system_message=system_message,
            user_template=user_template,
            variables=variables,
            examples=kwargs.get('examples', []),
            output_format=kwargs.get('output_format')
        )
        self.engineer.register_template(template)
        return template
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get usage statistics."""
        total = sum(self.technique_usage.values())
        
        return {
            "total_prompts": total,
            "techniques_used": {t.value: count for t, count in self.technique_usage.items() if count > 0},
            "unique_templates": len(self.engineer.templates),
            "avg_response_length": sum(len(r.response) for r in self.engineer.results) / max(len(self.engineer.results), 1)
        }


# Example usage
if __name__ == "__main__":
    print("=== Prompt Engineering Pattern Demo ===\n")
    
    # Create pattern
    print("1. Creating prompt engineering pattern...")
    pattern = PromptEngineeringPattern()
    
    # Test zero-shot
    print(f"\n{'='*70}")
    print("📝 Zero-Shot Prompting")
    print(f"{'='*70}\n")
    
    result = pattern.zero_shot(
        "Explain the concept of 'emergence' in complex systems",
        context="Focus on practical examples"
    )
    print(f"Task: Explain emergence")
    print(f"Technique: {result.technique.value}")
    print(f"Response: {result.response[:200]}...\n")
    
    # Test few-shot
    print(f"\n{'='*70}")
    print("📚 Few-Shot Prompting")
    print(f"{'='*70}\n")
    
    examples = [
        PromptExample(
            input="What is photosynthesis?",
            output="Photosynthesis is the process plants use to convert light energy into chemical energy (glucose).",
            explanation="Simple, clear definition with key components"
        ),
        PromptExample(
            input="What is mitosis?",
            output="Mitosis is cell division that produces two identical daughter cells from one parent cell.",
            explanation="Concise explanation of the core process"
        )
    ]
    
    result = pattern.few_shot("What is osmosis?", examples)
    print(f"Task: What is osmosis?")
    print(f"Technique: {result.technique.value}")
    print(f"Examples provided: {len(examples)}")
    print(f"Response: {result.response[:200]}...\n")
    
    # Test chain-of-thought
    print(f"\n{'='*70}")
    print("🔗 Chain-of-Thought Prompting")
    print(f"{'='*70}\n")
    
    result = pattern.chain_of_thought(
        "If a store has a 20% discount and then adds 8% sales tax, "
        "how much would a $50 item cost?"
    )
    print(f"Task: Calculate final price with discount and tax")
    print(f"Technique: {result.technique.value}")
    print(f"Response: {result.response[:300]}...\n")
    
    # Test role-based
    print(f"\n{'='*70}")
    print("🎭 Role-Based Prompting")
    print(f"{'='*70}\n")
    
    result = pattern.role_based(
        "How should I optimize database queries for a high-traffic application?",
        role="Senior Database Administrator",
        expertise=["SQL optimization", "indexing strategies", "query planning"]
    )
    print(f"Task: Database optimization advice")
    print(f"Technique: {result.technique.value}")
    print(f"Role: Senior Database Administrator")
    print(f"Response: {result.response[:200]}...\n")
    
    # Create and use template
    print(f"\n{'='*70}")
    print("📋 Template-Based Prompting")
    print(f"{'='*70}\n")
    
    template = pattern.create_template(
        name="code_review",
        technique=PromptTechnique.STRUCTURED,
        system_message="You are an expert code reviewer focusing on best practices.",
        user_template="Review this {language} code for {aspect}:\n\n{code}",
        variables=["language", "aspect", "code"],
        output_format="1. Issues found\n2. Recommendations\n3. Severity"
    )
    
    result = pattern.engineer.use_template(
        "code_review",
        language="Python",
        aspect="performance and readability",
        code="def calc(x):\n    return [i*2 for i in range(x)]"
    )
    
    print(f"Template: {template.name}")
    print(f"Response: {result.response[:200]}...\n")
    
    # Statistics
    print(f"\n{'='*70}")
    print("📊 Usage Statistics")
    print(f"{'='*70}")
    
    stats = pattern.get_statistics()
    
    print(f"   Total prompts executed: {stats['total_prompts']}")
    print(f"   Unique templates created: {stats['unique_templates']}")
    print(f"   Avg response length: {stats['avg_response_length']:.0f} chars")
    
    print(f"\n   Techniques used:")
    for technique, count in stats['techniques_used'].items():
        print(f"   - {technique}: {count} times")
    
    print("\n✓ Prompt engineering pattern demonstrated multiple techniques!")
