"""
Pattern 79: Self-Refinement Pattern

Agents iteratively refine outputs using self-feedback without external critique.
Automatically improves responses through multiple refinement iterations.
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI


class RefinementCriteria(Enum):
    """Criteria for refinement evaluation."""
    CLARITY = "clarity"
    ACCURACY = "accuracy"
    COMPLETENESS = "completeness"
    COHERENCE = "coherence"
    CONCISENESS = "conciseness"


@dataclass
class RefinementStep:
    """Single refinement iteration."""
    step_number: int
    original_text: str
    refined_text: str
    improvements_made: List[str]
    criteria_scores: Dict[RefinementCriteria, float]
    timestamp: datetime = field(default_factory=datetime.now)


class SelfRefiningAgent:
    """Agent with self-refinement capabilities."""
    
    def __init__(self, name: str, model_name: str = "gpt-4"):
        self.name = name
        self.llm = ChatOpenAI(model=model_name, temperature=0.7)
        self.refinement_history: List[RefinementStep] = []
    
    def generate_initial(self, task: str) -> str:
        """Generate initial response."""
        prompt = ChatPromptTemplate.from_messages([
            ("system", f"You are {self.name}. Provide your response to the task."),
            ("human", "{task}")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({"task": task})
        
        return str(response.content)
    
    def self_critique(self, text: str, criteria: List[RefinementCriteria]) -> tuple[List[str], Dict[RefinementCriteria, float]]:
        """Critique own output against criteria."""
        criteria_text = "\n".join([f"- {c.value.capitalize()}" for c in criteria])
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", f"You are {self.name} critiquing your own work. Be honest and specific."),
            ("human", f"Your text:\n{text}\n\n"
                     f"Evaluate your text on these criteria:\n{criteria_text}\n\n"
                     f"For each criterion:\n"
                     f"1. Rate it from 0.0 to 1.0\n"
                     f"2. Identify specific improvements needed\n\n"
                     f"Format: criterion_name: score | improvement")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({})
        
        # Parse response
        improvements = []
        scores = {}
        
        for line in str(response.content).split('\n'):
            line = line.strip()
            if '|' in line:
                parts = line.split('|')
                if len(parts) >= 2:
                    improvement = parts[1].strip()
                    if improvement:
                        improvements.append(improvement)
                    
                    # Try to extract score
                    score_part = parts[0].strip()
                    for criterion in criteria:
                        if criterion.value in score_part.lower():
                            import re
                            nums = re.findall(r'0\.\d+|1\.0|1', score_part)
                            if nums:
                                try:
                                    scores[criterion] = float(nums[0])
                                except:
                                    scores[criterion] = 0.5
        
        # Fill in missing scores
        for criterion in criteria:
            if criterion not in scores:
                scores[criterion] = 0.5
        
        return improvements[:5], scores
    
    def refine_text(self, original: str, improvements: List[str]) -> str:
        """Refine text based on identified improvements."""
        improvements_text = "\n".join([f"{i+1}. {imp}" for i, imp in enumerate(improvements)])
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", f"You are {self.name}. Improve your text based on self-critique."),
            ("human", f"Original text:\n{original}\n\n"
                     f"Improvements to make:\n{improvements_text}\n\n"
                     f"Provide the refined version that addresses these improvements.")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({})
        
        return str(response.content)


class SelfRefinementPattern:
    """
    Self-Refinement Pattern - Iterative self-improvement without external feedback.
    
    Agent generates output, self-critiques against criteria, and refines
    through multiple iterations until quality threshold is met.
    """
    
    def __init__(self, max_iterations: int = 3, 
                 criteria: Optional[List[RefinementCriteria]] = None):
        self.max_iterations = max_iterations
        self.criteria = criteria or [
            RefinementCriteria.CLARITY,
            RefinementCriteria.ACCURACY,
            RefinementCriteria.COMPLETENESS
        ]
        self.agent: Optional[SelfRefiningAgent] = None
    
    def set_agent(self, agent: SelfRefiningAgent):
        """Set the self-refining agent."""
        self.agent = agent
    
    def refine(self, task: str, quality_threshold: float = 0.8) -> tuple[str, List[RefinementStep]]:
        """Execute self-refinement process."""
        if not self.agent:
            raise ValueError("No agent set")
        
        print(f"\n🔄 Starting self-refinement: {task}\n")
        
        # Initial generation
        text = self.agent.generate_initial(task)
        print(f"📝 Initial output:\n   {text[:200]}...\n")
        
        steps = []
        
        # Refinement iterations
        for iteration in range(self.max_iterations):
            print(f"🔧 Refinement iteration {iteration + 1}:")
            
            # Self-critique
            improvements, scores = self.agent.self_critique(text, self.criteria)
            avg_score = sum(scores.values()) / len(scores) if scores else 0
            
            print(f"   Criteria scores:")
            for criterion, score in scores.items():
                print(f"   - {criterion.value}: {score:.2f}")
            print(f"   Average: {avg_score:.2f}")
            
            # Check if quality threshold met
            if avg_score >= quality_threshold:
                print(f"   ✅ Quality threshold reached: {avg_score:.2f} >= {quality_threshold}")
                break
            
            # Refine
            print(f"   Applying {len(improvements)} improvements...")
            refined = self.agent.refine_text(text, improvements)
            
            # Record step
            step = RefinementStep(
                step_number=iteration,
                original_text=text,
                refined_text=refined,
                improvements_made=improvements,
                criteria_scores=scores
            )
            steps.append(step)
            self.agent.refinement_history.append(step)
            
            text = refined
        
        print(f"\n✅ Final refined output:\n   {text[:200]}...\n")
        return text, steps
    
    def get_improvement_metrics(self, steps: List[RefinementStep]) -> Dict[str, Any]:
        """Calculate improvement metrics."""
        if not steps:
            return {"iterations": 0}
        
        initial_scores = steps[0].criteria_scores if steps else {}
        final_scores = steps[-1].criteria_scores if steps else {}
        
        improvements = {}
        for criterion in self.criteria:
            initial = initial_scores.get(criterion, 0)
            final = final_scores.get(criterion, 0)
            improvements[criterion.value] = final - initial
        
        total_improvements = sum(len(step.improvements_made) for step in steps)
        
        return {
            "iterations": len(steps),
            "total_improvements_applied": total_improvements,
            "score_improvements": improvements,
            "initial_avg_score": sum(initial_scores.values()) / len(initial_scores) if initial_scores else 0,
            "final_avg_score": sum(final_scores.values()) / len(final_scores) if final_scores else 0
        }


# Example usage
if __name__ == "__main__":
    print("=== Self-Refinement Pattern Demo ===\n")
    
    # Create self-refining agent
    print("1. Creating self-refining agent...")
    agent = SelfRefiningAgent("Refiner")
    
    # Create pattern with criteria
    pattern = SelfRefinementPattern(
        max_iterations=3,
        criteria=[
            RefinementCriteria.CLARITY,
            RefinementCriteria.ACCURACY,
            RefinementCriteria.COMPLETENESS,
            RefinementCriteria.COHERENCE
        ]
    )
    pattern.set_agent(agent)
    
    # Test tasks
    tasks = [
        "Explain blockchain technology",
        "Write a product description for a smart watch",
        "Describe the scientific method"
    ]
    
    all_metrics = []
    
    for i, task in enumerate(tasks, 1):
        print(f"\n{'='*70}")
        print(f"Task {i}/{len(tasks)}: {task}")
        print(f"{'='*70}")
        
        # Execute self-refinement
        final_text, steps = pattern.refine(task, quality_threshold=0.75)
        
        # Get metrics
        metrics = pattern.get_improvement_metrics(steps)
        all_metrics.append(metrics)
        
        print(f"📊 Refinement Metrics:")
        print(f"   Iterations: {metrics['iterations']}")
        print(f"   Total improvements: {metrics['total_improvements_applied']}")
        print(f"   Initial avg score: {metrics['initial_avg_score']:.2f}")
        print(f"   Final avg score: {metrics['final_avg_score']:.2f}")
        print(f"   Overall improvement: {metrics['final_avg_score'] - metrics['initial_avg_score']:+.2f}")
        
        print(f"\n   Score improvements by criterion:")
        for criterion, improvement in metrics['score_improvements'].items():
            print(f"   - {criterion}: {improvement:+.2f}")
    
    # Overall statistics
    print(f"\n\n{'='*70}")
    print("📈 Overall Statistics")
    print(f"{'='*70}")
    
    avg_iterations = sum(m['iterations'] for m in all_metrics) / len(all_metrics)
    avg_improvements = sum(m['total_improvements_applied'] for m in all_metrics) / len(all_metrics)
    avg_score_gain = sum(m['final_avg_score'] - m['initial_avg_score'] for m in all_metrics) / len(all_metrics)
    
    print(f"   Tasks processed: {len(tasks)}")
    print(f"   Avg iterations: {avg_iterations:.1f}")
    print(f"   Avg improvements per task: {avg_improvements:.1f}")
    print(f"   Avg score improvement: {avg_score_gain:+.2f}")
    
    # Show refinement progression for last task
    if agent.refinement_history:
        print(f"\n   Refinement progression (last task):")
        for step in agent.refinement_history[-3:]:
            avg = sum(step.criteria_scores.values()) / len(step.criteria_scores)
            print(f"   Step {step.step_number + 1}: {avg:.2f} -> {len(step.improvements_made)} improvements")
    
    print("\n✓ Self-refinement pattern enabled automatic quality improvement!")
