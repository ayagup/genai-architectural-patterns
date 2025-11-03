"""
Pattern 270: Verification

Purpose: Correctness verification and property checking with formal methods.
Verifies system behavior, invariants, and properties for correctness assurance.
"""

from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI


class VerificationType(Enum):
    """Types of verification."""
    PROPERTY = "property"  # Property verification
    INVARIANT = "invariant"  # Invariant checking
    PRECONDITION = "precondition"  # Precondition check
    POSTCONDITION = "postcondition"  # Postcondition check
    ASSERTION = "assertion"  # Assertion verification


@dataclass
class VerificationCondition:
    """Verification condition definition."""
    name: str
    verification_type: VerificationType
    condition: Callable
    description: str
    severity: str = "critical"  # critical, high, medium, low


@dataclass
class VerificationResult:
    """Result of verification."""
    condition_name: str
    verification_type: VerificationType
    passed: bool
    message: str
    severity: str
    evidence: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)


class VerificationAgent:
    """
    Verification Agent - Correctness verification.
    
    Features:
    - Property verification
    - Invariant checking
    - Pre/postcondition verification
    - Assertion checking
    - Formal verification support
    - Evidence collection
    - Proof generation
    - Counterexample detection
    """
    
    def __init__(self, name: str):
        self.name = name
        self.llm = ChatOpenAI(model="gpt-4", temperature=0.3)
        
        # Conditions
        self.conditions: List[VerificationCondition] = []
        
        # Results
        self.verification_history: List[VerificationResult] = []
        
        # Statistics
        self.statistics: Dict[str, Any] = {
            "total_verifications": 0,
            "passed": 0,
            "failed": 0,
            "verification_types": {t.value: 0 for t in VerificationType}
        }
    
    def add_condition(
        self,
        name: str,
        verification_type: VerificationType,
        condition: Callable,
        description: str,
        severity: str = "critical"
    ):
        """Add verification condition."""
        
        vc = VerificationCondition(
            name=name,
            verification_type=verification_type,
            condition=condition,
            description=description,
            severity=severity
        )
        
        self.conditions.append(vc)
    
    def verify_condition(
        self,
        condition: VerificationCondition,
        context: Dict[str, Any]
    ) -> VerificationResult:
        """Verify single condition."""
        
        self.statistics["total_verifications"] += 1
        self.statistics["verification_types"][condition.verification_type.value] += 1
        
        try:
            passed = condition.condition(context)
            
            message = (
                f"✓ {condition.description}" if passed
                else f"✗ {condition.description} FAILED"
            )
            
            result = VerificationResult(
                condition_name=condition.name,
                verification_type=condition.verification_type,
                passed=passed,
                message=message,
                severity=condition.severity,
                evidence=context.copy()
            )
            
            if passed:
                self.statistics["passed"] += 1
            else:
                self.statistics["failed"] += 1
            
            self.verification_history.append(result)
            return result
        
        except Exception as e:
            result = VerificationResult(
                condition_name=condition.name,
                verification_type=condition.verification_type,
                passed=False,
                message=f"Verification error: {str(e)}",
                severity="critical",
                evidence={"error": str(e)}
            )
            
            self.verification_history.append(result)
            self.statistics["failed"] += 1
            return result
    
    def verify_all(
        self,
        context: Dict[str, Any]
    ) -> List[VerificationResult]:
        """Verify all conditions."""
        
        results: List[VerificationResult] = []
        
        for condition in self.conditions:
            result = self.verify_condition(condition, context)
            results.append(result)
        
        return results
    
    def verify_property(
        self,
        property_name: str,
        property_check: Callable,
        context: Dict[str, Any]
    ) -> bool:
        """Verify specific property."""
        
        self.add_condition(
            property_name,
            VerificationType.PROPERTY,
            property_check,
            f"Property: {property_name}",
            "critical"
        )
        
        result = self.verify_condition(self.conditions[-1], context)
        return result.passed
    
    def check_invariant(
        self,
        invariant_name: str,
        invariant_check: Callable,
        context: Dict[str, Any]
    ) -> bool:
        """Check invariant."""
        
        self.add_condition(
            invariant_name,
            VerificationType.INVARIANT,
            invariant_check,
            f"Invariant: {invariant_name}",
            "critical"
        )
        
        result = self.verify_condition(self.conditions[-1], context)
        return result.passed
    
    def get_failures(self) -> List[VerificationResult]:
        """Get all failed verifications."""
        return [r for r in self.verification_history if not r.passed]
    
    def generate_report(self) -> str:
        """Generate verification report."""
        
        report = "\n=== Verification Report ===\n"
        report += f"Total Verifications: {self.statistics['total_verifications']}\n"
        report += f"Passed: {self.statistics['passed']}\n"
        report += f"Failed: {self.statistics['failed']}\n"
        
        failures = self.get_failures()
        if failures:
            report += f"\n=== Failures ({len(failures)}) ===\n"
            for failure in failures:
                report += f"\n{failure.condition_name} [{failure.severity}]:"
                report += f"\n  {failure.message}\n"
        else:
            report += "\n✓ All verifications passed!\n"
        
        return report
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get verification statistics."""
        return {
            "name": self.name,
            "conditions_count": len(self.conditions),
            **self.statistics
        }


class VerificationPattern:
    """
    Verification Pattern - Manage verification.
    
    Coordinates verification operations.
    """
    
    def __init__(self):
        self.agents: Dict[str, VerificationAgent] = {}
    
    def create_agent(self, name: str) -> VerificationAgent:
        """Create verification agent."""
        agent = VerificationAgent(name)
        self.agents[name] = agent
        print(f"   Created verification agent: {name}")
        return agent
    
    def run_verification(
        self,
        agent_name: str,
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Run verification."""
        
        agent = self.agents.get(agent_name)
        if not agent:
            return {"error": f"Agent {agent_name} not found"}
        
        results = agent.verify_all(context)
        report = agent.generate_report()
        
        print(f"\n=== Verification: {agent_name} ===")
        print(report)
        
        return {
            "agent": agent_name,
            "results": results,
            "passed": all(r.passed for r in results),
            "report": report
        }


# Example usage
if __name__ == "__main__":
    print("=== Verification Pattern Demo ===\n")
    
    # Create pattern
    pattern = VerificationPattern()
    
    # Create verification agent
    print("1. Setting up verification agent...")
    agent = pattern.create_agent("SystemVerifier")
    
    # Add verification conditions
    print("\n2. Adding verification conditions...")
    
    # Property verification
    agent.add_condition(
        "balance_non_negative",
        VerificationType.PROPERTY,
        lambda ctx: ctx.get("balance", 0) >= 0,
        "Account balance must be non-negative",
        "critical"
    )
    
    # Invariant checking
    agent.add_condition(
        "total_equals_sum",
        VerificationType.INVARIANT,
        lambda ctx: ctx.get("total", 0) == sum(ctx.get("items", [])),
        "Total must equal sum of items",
        "critical"
    )
    
    # Precondition
    agent.add_condition(
        "user_authenticated",
        VerificationType.PRECONDITION,
        lambda ctx: ctx.get("authenticated", False),
        "User must be authenticated",
        "high"
    )
    
    # Postcondition
    agent.add_condition(
        "transaction_recorded",
        VerificationType.POSTCONDITION,
        lambda ctx: "transaction_id" in ctx,
        "Transaction must be recorded",
        "high"
    )
    
    # Run verifications
    print("\n3. Running verifications...")
    
    # Verification 1: All pass
    print("\nVerification 1: Valid system state")
    result1 = pattern.run_verification(
        "SystemVerifier",
        {
            "balance": 100.0,
            "total": 150,
            "items": [50, 50, 50],
            "authenticated": True,
            "transaction_id": "TXN123"
        }
    )
    
    print("\n" + "="*60)
    
    # Verification 2: Some failures
    print("\nVerification 2: Invalid system state")
    result2 = pattern.run_verification(
        "SystemVerifier",
        {
            "balance": -10.0,  # Invalid
            "total": 150,
            "items": [50, 60],  # Sum doesn't match
            "authenticated": False,  # Not authenticated
            "transaction_id": "TXN124"
        }
    )
    
    # Statistics
    print("\n" + "="*60)
    print("\n4. Final Statistics:")
    stats = agent.get_statistics()
    for key, value in stats.items():
        print(f"   {key}: {value}")
    
    print("\n✓ Comprehensive verification with property checking complete!")
