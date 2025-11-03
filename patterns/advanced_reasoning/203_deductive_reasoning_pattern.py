"""
Pattern 203: Deductive Reasoning Pattern

Applies general rules to specific cases to draw logical conclusions.
If premises are true, conclusion must be true (valid deduction).
"""

from typing import Dict, Any, List
from dataclasses import dataclass
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI


@dataclass
class Premise:
    """A premise in deductive reasoning."""
    statement: str
    premise_type: str = "general"  # general, specific, conditional


@dataclass
class DeductiveArgument:
    """A deductive argument."""
    premises: List[Premise]
    conclusion: str
    is_valid: bool = False
    explanation: str = ""


class DeductiveReasoningPattern:
    """
    Deductive Reasoning Pattern - Logical inference from premises.
    
    Applies formal logic: given premises, deduce valid conclusions.
    Checks validity of arguments.
    """
    
    def __init__(self, model_name: str = "gpt-4"):
        self.llm = ChatOpenAI(model=model_name, temperature=0.3)
        self.arguments: List[DeductiveArgument] = []
    
    def apply_modus_ponens(self, conditional: str, antecedent: str) -> str:
        """Apply modus ponens: If P then Q, P is true, therefore Q."""
        prompt = ChatPromptTemplate.from_messages([
            ("system", "Apply modus ponens deduction: If P then Q, and P is true, then Q must be true."),
            ("human", """Conditional: {conditional}
Antecedent: {antecedent}

What can we deduce? Provide the conclusion:""")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({"conditional": conditional, "antecedent": antecedent})
        return response.content
    
    def validate_argument(self, premises: List[str], conclusion: str) -> DeductiveArgument:
        """Validate a deductive argument."""
        print(f"\n=== Validating Deductive Argument ===")
        print(f"Premises: {len(premises)}")
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", "Analyze if the conclusion logically follows from the premises. "
                      "Check for validity using formal logic rules."),
            ("human", """Premises:
{premises}

Proposed Conclusion: {conclusion}

Is this argument valid? Respond: VALID or INVALID|explanation""")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({
            "premises": "\n".join([f"{i+1}. {p}" for i, p in enumerate(premises)]),
            "conclusion": conclusion
        })
        
        # Parse validity
        content = response.content.strip()
        is_valid = content.startswith("VALID")
        
        parts = content.split('|')
        explanation = parts[1].strip() if len(parts) > 1 else content
        
        argument = DeductiveArgument(
            premises=[Premise(p) for p in premises],
            conclusion=conclusion,
            is_valid=is_valid,
            explanation=explanation
        )
        
        self.arguments.append(argument)
        
        print(f"Validity: {'VALID' if is_valid else 'INVALID'}")
        return argument
    
    def run(self, premises: List[str], conclusion: str) -> Dict[str, Any]:
        """Perform deductive reasoning."""
        print(f"\n=== Deductive Reasoning Pattern ===")
        
        argument = self.validate_argument(premises, conclusion)
        
        return {
            "pattern": "DeductiveReasoning",
            "premises": premises,
            "conclusion": conclusion,
            "is_valid": argument.is_valid,
            "explanation": argument.explanation
        }


# Example usage
if __name__ == "__main__":
    print("=== Deductive Reasoning Pattern Demo ===\n")
    
    pattern = DeductiveReasoningPattern()
    
    # Classic syllogism
    print("Example 1: Classic Syllogism")
    result1 = pattern.run(
        premises=[
            "All humans are mortal",
            "Socrates is a human"
        ],
        conclusion="Socrates is mortal"
    )
    print(f"Valid: {result1['is_valid']}")
    print(f"Explanation: {result1['explanation']}")
    
    # Modus ponens
    print("\n" + "="*60)
    print("Example 2: Modus Ponens")
    result2 = pattern.run(
        premises=[
            "If it rains, the ground gets wet",
            "It is raining"
        ],
        conclusion="The ground is wet"
    )
    print(f"Valid: {result2['is_valid']}")
    
    # Invalid argument
    print("\n" + "="*60)
    print("Example 3: Invalid Argument (Affirming the consequent)")
    result3 = pattern.run(
        premises=[
            "If it rains, the ground gets wet",
            "The ground is wet"
        ],
        conclusion="It rained"
    )
    print(f"Valid: {result3['is_valid']}")
    print(f"Explanation: {result3['explanation']}")
    
    print("\n✓ Deductive reasoning completed!")
