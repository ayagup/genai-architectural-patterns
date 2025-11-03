"""
Pattern 210: Counterfactual Reasoning Pattern

Reasons about "what if" scenarios and alternative possibilities.
Explores hypothetical situations contrary to actual facts.
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI


class CounterfactualType(Enum):
    """Types of counterfactual reasoning."""
    WHAT_IF = "what_if"  # What if X had happened?
    IF_ONLY = "if_only"  # If only X had been different
    ALTERNATIVE = "alternative"  # Alternative possible outcomes
    MINIMAL_CHANGE = "minimal_change"  # Minimal change for different outcome


@dataclass
class ActualWorld:
    """The actual state of affairs."""
    facts: List[str]
    outcome: str
    context: Dict[str, Any] = field(default_factory=dict)


@dataclass
class CounterfactualWorld:
    """A hypothetical alternative world."""
    change: str  # What's different from actual
    predicted_facts: List[str]
    predicted_outcome: str
    plausibility: float = 0.5  # 0.0 to 1.0
    reasoning: str = ""


@dataclass
class CounterfactualQuery:
    """Query about counterfactual scenario."""
    actual_world: ActualWorld
    counterfactual_change: str
    question: str


class CounterfactualReasoningAgent:
    """Agent that performs counterfactual reasoning."""
    
    def __init__(self, name: str, model_name: str = "gpt-4"):
        self.name = name
        self.llm = ChatOpenAI(model=model_name, temperature=0.7)
        self.scenarios: List[CounterfactualWorld] = []
    
    def generate_counterfactual(self, actual: ActualWorld, 
                               change: str) -> CounterfactualWorld:
        """Generate counterfactual scenario with change."""
        print(f"\n  {self.name}: Generating counterfactual: '{change}'...")
        
        actual_facts = "\n".join([f"- {fact}" for fact in actual.facts])
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a counterfactual reasoning expert. Imagine alternative "
                      "scenarios and predict consequences."),
            ("human", """Actual World:
Facts: 
{facts}
Outcome: {outcome}

Counterfactual Change: {change}

If this change had occurred, what would be different?
Provide:
1. New facts (what changes)
2. Alternative outcome
3. Plausibility (0.0-1.0)
4. Reasoning chain

Format:
FACTS: <list>
OUTCOME: <outcome>
PLAUSIBILITY: <number>
REASONING: <explanation>""")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({
            "facts": actual_facts,
            "outcome": actual.outcome,
            "change": change
        })
        
        # Parse response
        new_facts = []
        new_outcome = ""
        plausibility = 0.5
        reasoning = ""
        
        current_section = None
        for line in response.content.split("\n"):
            line = line.strip()
            if line.startswith("FACTS:"):
                current_section = "facts"
                continue
            elif line.startswith("OUTCOME:"):
                new_outcome = line.replace("OUTCOME:", "").strip()
                current_section = "outcome"
                continue
            elif line.startswith("PLAUSIBILITY:"):
                try:
                    plausibility = float(line.replace("PLAUSIBILITY:", "").strip())
                except:
                    plausibility = 0.5
                current_section = "plausibility"
                continue
            elif line.startswith("REASONING:"):
                current_section = "reasoning"
                reasoning = line.replace("REASONING:", "").strip()
                continue
            
            if current_section == "facts" and line.startswith("-"):
                new_facts.append(line.lstrip("- "))
            elif current_section == "reasoning" and line:
                reasoning += " " + line
        
        counterfactual = CounterfactualWorld(
            change=change,
            predicted_facts=new_facts if new_facts else ["Unknown changes"],
            predicted_outcome=new_outcome or "Unknown outcome",
            plausibility=plausibility,
            reasoning=reasoning.strip() or "Hypothetical alternative"
        )
        
        self.scenarios.append(counterfactual)
        
        print(f"  Predicted outcome: {counterfactual.predicted_outcome[:80]}...")
        print(f"  Plausibility: {counterfactual.plausibility}")
        
        return counterfactual
    
    def compare_worlds(self, actual: ActualWorld, 
                      counterfactual: CounterfactualWorld) -> Dict[str, Any]:
        """Compare actual and counterfactual worlds."""
        print(f"\n  {self.name}: Comparing worlds...")
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", "Compare actual and counterfactual scenarios."),
            ("human", """Actual Outcome: {actual_outcome}
Counterfactual Outcome: {counterfactual_outcome}

What are the key differences? What insights does this comparison reveal?""")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({
            "actual_outcome": actual.outcome,
            "counterfactual_outcome": counterfactual.predicted_outcome
        })
        
        comparison = {
            "actual": actual.outcome,
            "counterfactual": counterfactual.predicted_outcome,
            "analysis": response.content,
            "change": counterfactual.change
        }
        
        return comparison
    
    def identify_critical_factors(self, actual: ActualWorld) -> List[str]:
        """Identify factors critical to the actual outcome."""
        print(f"\n  {self.name}: Identifying critical factors...")
        
        facts_text = "\n".join(actual.facts)
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", "Identify which factors were most critical to the outcome."),
            ("human", """Facts:
{facts}

Outcome: {outcome}

Which factors were most critical? List 2-3 key factors.""")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({
            "facts": facts_text,
            "outcome": actual.outcome
        })
        
        factors = [line.strip().lstrip("0123456789.-) ")
                  for line in response.content.split("\n")
                  if line.strip()]
        
        print(f"  Identified {len(factors)} critical factors")
        return factors[:3]
    
    def explore_minimal_changes(self, actual: ActualWorld, 
                               desired_outcome: str) -> CounterfactualWorld:
        """Find minimal change needed for desired outcome."""
        print(f"\n  {self.name}: Finding minimal change for desired outcome...")
        
        facts_text = "\n".join(actual.facts)
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", "Find the minimal change that would lead to desired outcome."),
            ("human", """Current Facts:
{facts}

Current Outcome: {current_outcome}
Desired Outcome: {desired_outcome}

What is the SMALLEST change that would lead to the desired outcome?
Explain the change and why it would work.""")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({
            "facts": facts_text,
            "current_outcome": actual.outcome,
            "desired_outcome": desired_outcome
        })
        
        minimal_change = CounterfactualWorld(
            change=response.content.split("\n")[0],
            predicted_facts=[],
            predicted_outcome=desired_outcome,
            plausibility=0.7,
            reasoning=response.content
        )
        
        print(f"  Minimal change: {minimal_change.change[:80]}...")
        
        return minimal_change


class CounterfactualReasoningPattern:
    """
    Counterfactual Reasoning Pattern - Explore "what if" scenarios.
    
    Generates alternative scenarios, compares outcomes, identifies
    critical factors, and explores minimal changes.
    """
    
    def __init__(self):
        self.agents: Dict[str, CounterfactualReasoningAgent] = {}
    
    def register_agent(self, agent: CounterfactualReasoningAgent):
        """Register counterfactual reasoning agent."""
        self.agents[agent.name] = agent
    
    def run(self, queries: List[CounterfactualQuery]) -> Dict[str, Any]:
        """Execute counterfactual reasoning queries."""
        print("=== Counterfactual Reasoning Pattern ===\n")
        
        comparisons = []
        for agent in self.agents.values():
            for query in queries:
                # Generate counterfactual
                counterfactual = agent.generate_counterfactual(
                    query.actual_world,
                    query.counterfactual_change
                )
                
                # Compare worlds
                comparison = agent.compare_worlds(
                    query.actual_world,
                    counterfactual
                )
                comparisons.append(comparison)
        
        return {
            "pattern": "CounterfactualReasoning",
            "agents": len(self.agents),
            "queries_processed": len(queries),
            "scenarios_explored": sum(len(a.scenarios) for a in self.agents.values()),
            "comparisons": comparisons
        }


# Example usage
if __name__ == "__main__":
    print("=== Counterfactual Reasoning Pattern Demo ===\n")
    
    # Create pattern and agent
    pattern = CounterfactualReasoningPattern()
    agent = CounterfactualReasoningAgent("WhatIfAnalyst")
    pattern.register_agent(agent)
    
    # Actual world scenarios
    print("1. Defining actual world scenarios...\n")
    
    # Scenario 1: Historical event
    actual1 = ActualWorld(
        facts=[
            "Columbus sailed west in 1492",
            "He had support from Spanish monarchy",
            "Navigation technology was available"
        ],
        outcome="European discovery of the Americas in 1492"
    )
    
    # Scenario 2: Business decision
    actual2 = ActualWorld(
        facts=[
            "Company invested heavily in mobile apps",
            "Market shifted to mobile-first",
            "Competitors were slow to adapt"
        ],
        outcome="Company became market leader in mobile space"
    )
    
    # Counterfactual queries
    print("2. Exploring counterfactual scenarios...\n")
    queries = [
        CounterfactualQuery(
            actual_world=actual1,
            counterfactual_change="What if the Spanish monarchy had refused funding?",
            question="Would the Americas still be discovered in 1492?"
        ),
        CounterfactualQuery(
            actual_world=actual2,
            counterfactual_change="What if the company had focused on desktop instead?",
            question="Would they still be market leader?"
        )
    ]
    
    # Run counterfactual reasoning
    summary = pattern.run(queries)
    
    print(f"\n=== Summary ===")
    print(f"Queries processed: {summary['queries_processed']}")
    print(f"Scenarios explored: {summary['scenarios_explored']}")
    
    print(f"\n=== Counterfactual Analysis ===")
    for i, comp in enumerate(summary['comparisons'], 1):
        print(f"\nScenario {i}:")
        print(f"  Change: {comp['change'][:60]}...")
        print(f"  Actual: {comp['actual'][:60]}...")
        print(f"  Counterfactual: {comp['counterfactual'][:60]}...")
    
    # Additional: Identify critical factors
    print(f"\n=== Critical Factors ===")
    critical = agent.identify_critical_factors(actual1)
    for factor in critical:
        print(f"  - {factor}")
    
    print("\n✓ Counterfactual reasoning: exploring alternative realities!")
