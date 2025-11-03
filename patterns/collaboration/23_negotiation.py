"""
Pattern 23: Negotiation Pattern

Agents negotiate to reach mutually beneficial agreements.
Supports offers, counteroffers, concessions, and conflict resolution.
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI


class NegotiationStatus(Enum):
    """Status of negotiation."""
    INITIATED = "initiated"
    IN_PROGRESS = "in_progress"
    AGREEMENT_REACHED = "agreement_reached"
    FAILED = "failed"
    DEADLOCK = "deadlock"


@dataclass
class NegotiationOffer:
    """Offer made during negotiation."""
    offer_id: str
    from_agent: str
    to_agent: str
    round_number: int
    terms: Dict[str, Any]
    reasoning: str
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class NegotiationIssue:
    """Issue being negotiated."""
    issue_id: str
    description: str
    proposer: str
    initial_terms: Dict[str, Any]
    priority: int = 5  # 1-10


@dataclass
class NegotiationResult:
    """Final result of negotiation."""
    issue_id: str
    status: NegotiationStatus
    participants: List[str]
    rounds: int
    final_terms: Optional[Dict[str, Any]]
    all_offers: List[NegotiationOffer]
    concessions_made: Dict[str, int]


class NegotiationAgent:
    """Agent that negotiates with others."""
    
    def __init__(self, name: str, role: str, interests: Dict[str, int], 
                 flexibility: float = 0.5, model_name: str = "gpt-4"):
        self.name = name
        self.role = role
        self.interests = interests  # e.g., {"price": 8, "timeline": 6, "quality": 9}
        self.flexibility = flexibility  # 0.0-1.0, higher = more willing to compromise
        self.llm = ChatOpenAI(model=model_name, temperature=0.7)
        self.concessions_made = 0
    
    def make_offer(self, issue: NegotiationIssue, round_number: int, 
                   previous_offer: Optional[NegotiationOffer] = None) -> NegotiationOffer:
        """Generate negotiation offer."""
        
        context = f"You are {self.name}, a {self.role}.\n"
        context += f"Your interests (1-10 priority): {self.interests}\n"
        context += f"Your flexibility level: {self.flexibility:.1f}\n"
        context += f"Negotiating: {issue.description}\n"
        
        if previous_offer:
            context += f"\nPrevious offer from {previous_offer.from_agent}:\n"
            context += f"Terms: {previous_offer.terms}\n"
            context += f"Their reasoning: {previous_offer.reasoning}\n"
        else:
            context += f"\nInitial terms proposed: {issue.initial_terms}\n"
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a skilled negotiator. Make offers that balance your interests "
                      "with reaching agreement. Be specific about terms."),
            ("human", f"{context}\n\n"
                     f"Round {round_number} - Provide:\n"
                     f"1. Your proposed terms (be specific)\n"
                     f"2. Brief reasoning for your position\n"
                     f"Format: TERMS: [your terms] | REASONING: [your reasoning]")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({})
        content = str(response.content)
        
        # Parse response
        terms_dict = issue.initial_terms.copy()
        reasoning = content[:150]
        
        if "TERMS:" in content and "REASONING:" in content:
            parts = content.split("REASONING:")
            reasoning = parts[1].strip()[:150] if len(parts) > 1 else reasoning
        
        # Adjust terms based on flexibility and concessions
        if previous_offer and self.flexibility > 0.3:
            self.concessions_made += 1
        
        offer = NegotiationOffer(
            offer_id=f"offer_{round_number}_{self.name}",
            from_agent=self.name,
            to_agent=previous_offer.from_agent if previous_offer else "all",
            round_number=round_number,
            terms=terms_dict,
            reasoning=reasoning
        )
        
        return offer
    
    def evaluate_offer(self, offer: NegotiationOffer) -> bool:
        """Evaluate if offer is acceptable."""
        # Simple evaluation: accept with probability based on flexibility and rounds
        import random
        acceptance_threshold = 0.5 + (self.flexibility * 0.3) + (self.concessions_made * 0.05)
        return random.random() < acceptance_threshold


class NegotiationPattern:
    """
    Negotiation Pattern - Multi-agent negotiation and conflict resolution.
    
    Agents make offers and counteroffers to reach mutually acceptable agreements.
    Supports multiple negotiation rounds and concession tracking.
    """
    
    def __init__(self, max_rounds: int = 5):
        self.max_rounds = max_rounds
        self.agents: Dict[str, NegotiationAgent] = {}
        self.negotiations: List[NegotiationResult] = []
    
    def register_agent(self, agent: NegotiationAgent):
        """Register agent for negotiations."""
        self.agents[agent.name] = agent
    
    def negotiate(self, issue: NegotiationIssue, participants: List[str]) -> NegotiationResult:
        """Conduct negotiation between participants."""
        print(f"\n   Negotiating: {issue.description}")
        print(f"   Participants: {', '.join(participants)}")
        
        participant_agents = [self.agents[name] for name in participants if name in self.agents]
        if len(participant_agents) < 2:
            print("   ✗ Need at least 2 participants")
            return NegotiationResult(
                issue_id=issue.issue_id,
                status=NegotiationStatus.FAILED,
                participants=participants,
                rounds=0,
                final_terms=None,
                all_offers=[],
                concessions_made={}
            )
        
        all_offers: List[NegotiationOffer] = []
        status = NegotiationStatus.IN_PROGRESS
        
        # Negotiation rounds
        for round_num in range(1, self.max_rounds + 1):
            print(f"\n   Round {round_num}:")
            
            # Each agent makes an offer
            for i, agent in enumerate(participant_agents):
                previous_offer = all_offers[-1] if all_offers else None
                offer = agent.make_offer(issue, round_num, previous_offer)
                all_offers.append(offer)
                
                print(f"   - {agent.name}: {offer.reasoning[:80]}...")
            
            # Check if any offer is accepted by all parties
            latest_offer = all_offers[-1]
            acceptances = []
            
            for agent in participant_agents:
                if agent.name != latest_offer.from_agent:
                    accepted = agent.evaluate_offer(latest_offer)
                    acceptances.append(accepted)
            
            # If all accept, agreement reached
            if acceptances and all(acceptances):
                status = NegotiationStatus.AGREEMENT_REACHED
                print(f"   ✓ Agreement reached in round {round_num}!")
                break
            
            # Check for deadlock
            if round_num >= 3:
                recent_concessions = sum(a.concessions_made for a in participant_agents)
                if recent_concessions == 0:
                    status = NegotiationStatus.DEADLOCK
                    print(f"   ✗ Deadlock detected - no progress")
                    break
        
        if status == NegotiationStatus.IN_PROGRESS:
            status = NegotiationStatus.FAILED
            print(f"   ✗ No agreement after {self.max_rounds} rounds")
        
        result = NegotiationResult(
            issue_id=issue.issue_id,
            status=status,
            participants=participants,
            rounds=round_num,
            final_terms=latest_offer.terms if status == NegotiationStatus.AGREEMENT_REACHED else None,
            all_offers=all_offers,
            concessions_made={a.name: a.concessions_made for a in participant_agents}
        )
        
        self.negotiations.append(result)
        return result
    
    def run(self, scenario: str) -> Dict[str, Any]:
        """Execute negotiation pattern."""
        successful = sum(1 for n in self.negotiations 
                        if n.status == NegotiationStatus.AGREEMENT_REACHED)
        
        return {
            "pattern": "Negotiation",
            "total_negotiations": len(self.negotiations),
            "successful": successful,
            "failed": len(self.negotiations) - successful,
            "average_rounds": sum(n.rounds for n in self.negotiations) / len(self.negotiations) 
                            if self.negotiations else 0,
            "scenario": scenario
        }


# Example usage
if __name__ == "__main__":
    print("=== Negotiation Pattern Demo ===\n")
    
    # Create pattern
    pattern = NegotiationPattern(max_rounds=4)
    
    # Register agents with different interests
    print("1. Registering negotiating agents...")
    
    buyer = NegotiationAgent(
        "BuyerCorp", 
        "purchasing manager",
        interests={"price": 10, "quality": 7, "timeline": 5},
        flexibility=0.6
    )
    
    seller = NegotiationAgent(
        "SellerInc",
        "sales representative", 
        interests={"price": 9, "timeline": 8, "quality": 6},
        flexibility=0.5
    )
    
    consultant = NegotiationAgent(
        "ConsultantLLC",
        "business consultant",
        interests={"price": 5, "quality": 9, "timeline": 7},
        flexibility=0.7
    )
    
    for agent in [buyer, seller, consultant]:
        pattern.register_agent(agent)
    
    # Negotiate issues
    print("\n2. Conducting negotiations...")
    
    issue1 = NegotiationIssue(
        issue_id="contract1",
        description="Software development contract terms",
        proposer="BuyerCorp",
        initial_terms={
            "price": "$50,000",
            "timeline": "6 months", 
            "quality": "enterprise-grade"
        },
        priority=8
    )
    
    issue2 = NegotiationIssue(
        issue_id="partnership1",
        description="Strategic partnership agreement",
        proposer="ConsultantLLC",
        initial_terms={
            "revenue_split": "60-40",
            "duration": "2 years",
            "exclusivity": "non-exclusive"
        },
        priority=7
    )
    
    # Run negotiations
    result1 = pattern.negotiate(issue1, ["BuyerCorp", "SellerInc"])
    result2 = pattern.negotiate(issue2, ["SellerInc", "ConsultantLLC"])
    
    # Summary
    print("\n3. Negotiation Summary:")
    summary = pattern.run("Multi-party contract negotiations")
    print(f"   Total Negotiations: {summary['total_negotiations']}")
    print(f"   Successful: {summary['successful']}")
    print(f"   Failed: {summary['failed']}")
    print(f"   Average Rounds: {summary['average_rounds']:.1f}")
    
    print("\n✓ Negotiation pattern facilitated multi-agent conflict resolution!")
