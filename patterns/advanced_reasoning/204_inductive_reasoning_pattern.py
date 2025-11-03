"""
Pattern 204: Inductive Reasoning Pattern

Reasons from specific observations to general principles through pattern
recognition and generalization. Infers general rules from examples.
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI


@dataclass
class Observation:
    """Single observation/example."""
    description: str
    attributes: Dict[str, Any]
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class GeneralPrinciple:
    """Inferred general principle."""
    principle: str
    confidence: float  # 0.0 to 1.0
    supporting_observations: List[Observation]
    counter_examples: List[Observation] = field(default_factory=list)


class InductiveReasoningAgent:
    """Agent that performs inductive reasoning."""
    
    def __init__(self, name: str, model_name: str = "gpt-4"):
        self.name = name
        self.llm = ChatOpenAI(model=model_name, temperature=0.3)
        self.observations: List[Observation] = []
        self.principles: List[GeneralPrinciple] = []
    
    def add_observation(self, observation: Observation):
        """Add new observation."""
        self.observations.append(observation)
        print(f"  {self.name}: Added observation - {observation.description}")
    
    def induce_principles(self) -> List[GeneralPrinciple]:
        """Induce general principles from observations."""
        print(f"\n  {self.name}: Inducing principles from {len(self.observations)} observations...")
        
        if len(self.observations) < 2:
            print("  Need at least 2 observations to induce principles")
            return []
        
        # Format observations
        obs_text = "\n".join([
            f"{i+1}. {obs.description} (Attributes: {obs.attributes})"
            for i, obs in enumerate(self.observations)
        ])
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are an inductive reasoning expert. Analyze observations "
                      "and identify general patterns, rules, or principles."),
            ("human", """Observations:
{observations}

Identify 2-3 general principles or patterns that explain these observations.
For each principle, provide:
1. The general principle/rule
2. Confidence level (0.0-1.0)
3. Which observations support it

Format: PRINCIPLE | CONFIDENCE | SUPPORTING_INDICES""")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({"observations": obs_text})
        
        # Parse principles
        principles = []
        for line in response.content.strip().split("\n"):
            if "|" in line:
                try:
                    parts = line.split("|")
                    principle_text = parts[0].strip()
                    confidence = float(parts[1].strip())
                    indices_str = parts[2].strip() if len(parts) > 2 else ""
                    
                    # Parse supporting observation indices
                    supporting_obs = []
                    for idx_str in indices_str.split(","):
                        try:
                            idx = int(idx_str.strip()) - 1
                            if 0 <= idx < len(self.observations):
                                supporting_obs.append(self.observations[idx])
                        except:
                            continue
                    
                    if not supporting_obs:
                        supporting_obs = self.observations.copy()
                    
                    principle = GeneralPrinciple(
                        principle=principle_text,
                        confidence=confidence,
                        supporting_observations=supporting_obs
                    )
                    principles.append(principle)
                    print(f"  Principle: {principle_text[:60]}... (confidence: {confidence})")
                except Exception as e:
                    continue
        
        self.principles = principles
        return principles
    
    def test_principle(self, principle: GeneralPrinciple, 
                      test_observation: Observation) -> bool:
        """Test if principle applies to new observation."""
        prompt = ChatPromptTemplate.from_messages([
            ("system", "Determine if a general principle applies to a new observation."),
            ("human", """General Principle: {principle}

New Observation: {observation}
Attributes: {attributes}

Does this principle apply? Answer YES or NO with brief explanation.""")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({
            "principle": principle.principle,
            "observation": test_observation.description,
            "attributes": str(test_observation.attributes)
        })
        
        result = "YES" in response.content.upper()
        if result:
            principle.supporting_observations.append(test_observation)
        else:
            principle.counter_examples.append(test_observation)
        
        return result


class InductiveReasoningPattern:
    """
    Inductive Reasoning Pattern - From specific to general.
    
    Collects observations, identifies patterns, induces general principles,
    and tests them against new observations.
    """
    
    def __init__(self):
        self.agents: Dict[str, InductiveReasoningAgent] = {}
    
    def register_agent(self, agent: InductiveReasoningAgent):
        """Register inductive reasoning agent."""
        self.agents[agent.name] = agent
    
    def run(self, observations: List[Observation], 
            test_cases: Optional[List[Observation]] = None) -> Dict[str, Any]:
        """Execute inductive reasoning process."""
        print("=== Inductive Reasoning Pattern ===\n")
        
        for agent in self.agents.values():
            # Add observations
            print(f"{agent.name}: Collecting observations...")
            for obs in observations:
                agent.add_observation(obs)
            
            # Induce principles
            principles = agent.induce_principles()
            
            # Test principles if test cases provided
            if test_cases:
                print(f"\n  Testing principles with new observations...")
                for test_obs in test_cases:
                    print(f"\n  Test: {test_obs.description}")
                    for i, principle in enumerate(principles, 1):
                        result = agent.test_principle(principle, test_obs)
                        print(f"    Principle {i}: {'✓ Applies' if result else '✗ Does not apply'}")
        
        return {
            "pattern": "InductiveReasoning",
            "agents": len(self.agents),
            "total_observations": sum(len(a.observations) for a in self.agents.values()),
            "total_principles": sum(len(a.principles) for a in self.agents.values())
        }


# Example usage
if __name__ == "__main__":
    print("=== Inductive Reasoning Pattern Demo ===\n")
    
    # Create pattern and agent
    pattern = InductiveReasoningPattern()
    agent = InductiveReasoningAgent("Scientist")
    pattern.register_agent(agent)
    
    # Training observations (specific examples)
    print("1. Collecting specific observations...\n")
    observations = [
        Observation("The swan in the park is white", {"color": "white", "animal": "swan"}),
        Observation("Another swan at the lake is white", {"color": "white", "animal": "swan"}),
        Observation("The swan at the zoo is also white", {"color": "white", "animal": "swan"}),
        Observation("Swans in the book pictures are white", {"color": "white", "animal": "swan"}),
        Observation("Heated metal expands", {"temperature": "hot", "material": "metal", "state": "expanded"}),
        Observation("Heated water expands", {"temperature": "hot", "material": "water", "state": "expanded"}),
        Observation("Heated air expands", {"temperature": "hot", "material": "air", "state": "expanded"}),
    ]
    
    # Test cases (new observations)
    test_cases = [
        Observation("A black swan in Australia", {"color": "black", "animal": "swan"}),
        Observation("Heated plastic expands", {"temperature": "hot", "material": "plastic", "state": "expanded"}),
    ]
    
    # Run inductive reasoning
    summary = pattern.run(observations, test_cases)
    
    print(f"\n2. Summary:")
    print(f"   Total observations: {summary['total_observations']}")
    print(f"   Principles induced: {summary['total_principles']}")
    
    print(f"\n3. Induced Principles:")
    for i, principle in enumerate(agent.principles, 1):
        print(f"   {i}. {principle.principle}")
        print(f"      Confidence: {principle.confidence}")
        print(f"      Supported by: {len(principle.supporting_observations)} observations")
        print(f"      Counter-examples: {len(principle.counter_examples)}")
    
    print("\n✓ Inductive reasoning: specific observations → general principles!")
