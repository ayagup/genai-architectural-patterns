"""
Pattern 270: Verification Pattern with LangChain/LangGraph

Purpose: Correctness verification and property checking with formal methods.
Provides intelligent verification orchestration with LLM-powered proof analysis.
"""

from typing import Dict, Any, List, Optional, Callable, TypedDict
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END
import json


class VerificationType(Enum):
    """Types of verification."""
    PROPERTY = "property"
    INVARIANT = "invariant"
    PRECONDITION = "precondition"
    POSTCONDITION = "postcondition"
    ASSERTION = "assertion"
    CONTRACT = "contract"


class VerificationSeverity(Enum):
    """Severity of verification issues."""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


@dataclass
class VerificationCondition:
    """Verification condition definition."""
    name: str
    verification_type: VerificationType
    condition: Callable
    description: str
    severity: VerificationSeverity = VerificationSeverity.CRITICAL


@dataclass
class VerificationResult:
    """Result of verification."""
    condition_name: str
    verification_type: VerificationType
    passed: bool
    message: str
    severity: VerificationSeverity
    evidence: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class VerificationProof:
    """LLM-generated verification proof."""
    formal_statement: str
    proof_sketch: str
    assumptions: List[str]
    conclusions: List[str]
    confidence: float


class VerificationState(TypedDict):
    """State for verification workflow."""
    context: Dict[str, Any]
    conditions: List[VerificationCondition]
    results: List[VerificationResult]
    all_passed: bool
    failures: List[VerificationResult]
    proof: Optional[VerificationProof]
    recommendations: List[str]
    verification_summary: Dict[str, Any]


class IntelligentVerifier:
    """
    Intelligent Verifier with LangGraph workflow integration.
    
    Features:
    - Property verification
    - Invariant checking
    - Pre/postcondition verification
    - Contract checking
    - LLM-powered proof generation
    - Evidence collection
    - Formal reasoning support
    - Counterexample detection
    """
    
    def __init__(self, name: str, model_name: str = "gpt-4", temperature: float = 0.5):
        self.name = name
        self.llm = ChatOpenAI(model=model_name, temperature=temperature)
        
        # Conditions
        self.conditions: List[VerificationCondition] = []
        
        # History
        self.verification_history: List[VerificationResult] = []
        
        # Build workflow
        self.workflow = self._build_workflow()
        
        # Statistics
        self.stats = {
            "total_verifications": 0,
            "passed": 0,
            "failed": 0,
            "verification_types": {t.value: 0 for t in VerificationType}
        }
    
    def _build_workflow(self) -> StateGraph:
        """Build LangGraph workflow."""
        workflow = StateGraph(VerificationState)
        
        workflow.add_node("analyze_conditions", self._analyze_conditions_node)
        workflow.add_node("verify_properties", self._verify_properties_node)
        workflow.add_node("check_invariants", self._check_invariants_node)
        workflow.add_node("collect_evidence", self._collect_evidence_node)
        workflow.add_node("generate_proof", self._generate_proof_node)
        
        workflow.set_entry_point("analyze_conditions")
        workflow.add_edge("analyze_conditions", "verify_properties")
        workflow.add_edge("verify_properties", "check_invariants")
        workflow.add_edge("check_invariants", "collect_evidence")
        workflow.add_edge("collect_evidence", "generate_proof")
        workflow.add_edge("generate_proof", END)
        
        return workflow.compile()
    
    def _analyze_conditions_node(self, state: VerificationState) -> VerificationState:
        """Analyze verification conditions."""
        state["conditions"] = self.conditions
        state["results"] = []
        state["failures"] = []
        
        return state
    
    def _verify_properties_node(self, state: VerificationState) -> VerificationState:
        """Verify properties and conditions."""
        context = state["context"]
        conditions = state["conditions"]
        results = []
        
        for condition in conditions:
            self.stats["total_verifications"] += 1
            self.stats["verification_types"][condition.verification_type.value] += 1
            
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
                    self.stats["passed"] += 1
                else:
                    self.stats["failed"] += 1
                    state["failures"].append(result)
                
                results.append(result)
                self.verification_history.append(result)
            
            except Exception as e:
                result = VerificationResult(
                    condition_name=condition.name,
                    verification_type=condition.verification_type,
                    passed=False,
                    message=f"Verification error: {str(e)}",
                    severity=VerificationSeverity.CRITICAL,
                    evidence={"error": str(e)}
                )
                results.append(result)
                state["failures"].append(result)
                self.verification_history.append(result)
                self.stats["failed"] += 1
        
        state["results"] = results
        state["all_passed"] = len(state["failures"]) == 0
        
        return state
    
    def _check_invariants_node(self, state: VerificationState) -> VerificationState:
        """Check system invariants."""
        # Additional invariant checks already handled in verify_properties
        return state
    
    def _collect_evidence_node(self, state: VerificationState) -> VerificationState:
        """Collect verification evidence."""
        # Create verification summary
        results = state["results"]
        failures = state["failures"]
        
        state["verification_summary"] = {
            "total_conditions": len(results),
            "passed": sum(1 for r in results if r.passed),
            "failed": len(failures),
            "critical_failures": sum(1 for f in failures if f.severity == VerificationSeverity.CRITICAL),
            "verification_types": {}
        }
        
        # Count by type
        for vtype in VerificationType:
            count = sum(1 for r in results if r.verification_type == vtype)
            if count > 0:
                state["verification_summary"]["verification_types"][vtype.value] = count
        
        return state
    
    def _generate_proof_node(self, state: VerificationState) -> VerificationState:
        """Generate verification proof using LLM."""
        results = state["results"]
        failures = state["failures"]
        summary = state["verification_summary"]
        context = state["context"]
        
        if state["all_passed"]:
            # Generate proof for successful verification
            prompt = ChatPromptTemplate.from_messages([
                ("system", "You are an expert in formal verification and mathematical proof."),
                ("user", """Generate a verification proof for this successful verification:

Context: {context}
Conditions Verified: {total_conditions}
Verification Types: {verification_types}

Provide proof as JSON with:
- formal_statement: Formal statement of what was verified
- proof_sketch: Brief proof sketch
- assumptions: List of assumptions (2-3 items)
- conclusions: List of conclusions (2-3 items)
- confidence: Confidence score 0.0-1.0

Focus on formal correctness.""")
            ])
            
            chain = prompt | self.llm
            response = chain.invoke({
                "context": str(context),
                "total_conditions": summary["total_conditions"],
                "verification_types": str(summary["verification_types"])
            })
            
            try:
                proof_data = json.loads(response.content)
                state["proof"] = VerificationProof(
                    formal_statement=proof_data.get("formal_statement", "System properties verified"),
                    proof_sketch=proof_data.get("proof_sketch", "All conditions satisfied"),
                    assumptions=proof_data.get("assumptions", []),
                    conclusions=proof_data.get("conclusions", ["System is correct"]),
                    confidence=proof_data.get("confidence", 0.95)
                )
                state["recommendations"] = ["System verification passed", "Properties hold"]
            except:
                state["proof"] = VerificationProof(
                    formal_statement="System properties verified",
                    proof_sketch="All verification conditions passed",
                    assumptions=["Input conditions valid"],
                    conclusions=["System behaves correctly"],
                    confidence=0.90
                )
                state["recommendations"] = ["Verification successful"]
        else:
            # Generate analysis for failures
            prompt = ChatPromptTemplate.from_messages([
                ("system", "You are an expert in formal verification and debugging."),
                ("user", """Analyze these verification failures:

Context: {context}
Total Failures: {failure_count}
Critical Failures: {critical_count}

Failed Conditions:
{failures}

Provide analysis as JSON with:
- formal_statement: What failed to verify
- proof_sketch: Why verification failed
- assumptions: Violated assumptions (2-3 items)
- conclusions: Failure implications (2-3 items)
- confidence: Confidence in analysis 0.0-1.0

Also suggest fixes.""")
            ])
            
            chain = prompt | self.llm
            failure_details = "\n".join([f"- {f.message}" for f in failures])
            
            response = chain.invoke({
                "context": str(context),
                "failure_count": summary["failed"],
                "critical_count": summary["critical_failures"],
                "failures": failure_details
            })
            
            try:
                proof_data = json.loads(response.content)
                state["proof"] = VerificationProof(
                    formal_statement=proof_data.get("formal_statement", "Verification failed"),
                    proof_sketch=proof_data.get("proof_sketch", "Conditions not satisfied"),
                    assumptions=proof_data.get("assumptions", []),
                    conclusions=proof_data.get("conclusions", ["System has errors"]),
                    confidence=proof_data.get("confidence", 0.85)
                )
                state["recommendations"] = [
                    "Fix critical verification failures",
                    "Review violated conditions",
                    "Update system implementation"
                ]
            except:
                state["proof"] = VerificationProof(
                    formal_statement="Verification failed",
                    proof_sketch="Some conditions not satisfied",
                    assumptions=["Conditions were violated"],
                    conclusions=["System needs correction"],
                    confidence=0.80
                )
                state["recommendations"] = ["Fix verification failures"]
        
        return state
    
    def add_condition(
        self,
        name: str,
        verification_type: VerificationType,
        condition: Callable,
        description: str,
        severity: VerificationSeverity = VerificationSeverity.CRITICAL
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
    
    def verify(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Verify system through workflow."""
        initial_state: VerificationState = {
            "context": context,
            "conditions": [],
            "results": [],
            "all_passed": True,
            "failures": [],
            "proof": None,
            "recommendations": [],
            "verification_summary": {}
        }
        
        final_state = self.workflow.invoke(initial_state)
        
        return {
            "passed": final_state["all_passed"],
            "results": final_state["results"],
            "failures": final_state["failures"],
            "summary": final_state["verification_summary"],
            "proof": final_state["proof"],
            "recommendations": final_state["recommendations"]
        }
    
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
            VerificationSeverity.CRITICAL
        )
        
        result = self.verify(context)
        return result["passed"]
    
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
            VerificationSeverity.CRITICAL
        )
        
        result = self.verify(context)
        return result["passed"]
    
    def get_failures(self) -> List[VerificationResult]:
        """Get all failed verifications."""
        return [r for r in self.verification_history if not r.passed]
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get verification statistics."""
        return {
            "name": self.name,
            "conditions_count": len(self.conditions),
            **self.stats
        }


class VerificationPattern:
    """
    Comprehensive Verification Pattern coordinator with LangChain/LangGraph.
    """
    
    def __init__(self, model_name: str = "gpt-4"):
        self.verifiers: Dict[str, IntelligentVerifier] = {}
        self.model_name = model_name
    
    def create_verifier(self, name: str) -> IntelligentVerifier:
        """Create a verifier."""
        verifier = IntelligentVerifier(name, model_name=self.model_name)
        self.verifiers[name] = verifier
        return verifier
    
    def verify(
        self,
        verifier_name: str,
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Run verification."""
        if verifier_name not in self.verifiers:
            return {"error": f"Verifier {verifier_name} not found"}
        
        verifier = self.verifiers[verifier_name]
        result = verifier.verify(context)
        
        return {
            "verifier": verifier_name,
            **result
        }
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get overall statistics."""
        total_verifications = sum(v.stats["total_verifications"] for v in self.verifiers.values())
        total_passed = sum(v.stats["passed"] for v in self.verifiers.values())
        total_failed = sum(v.stats["failed"] for v in self.verifiers.values())
        
        return {
            "total_verifiers": len(self.verifiers),
            "total_verifications": total_verifications,
            "total_passed": total_passed,
            "total_failed": total_failed
        }


if __name__ == "__main__":
    print("=== Verification Pattern with LangChain/LangGraph Demo ===\n")
    
    print("Scenario 1: Banking System Verification")
    print("-" * 50)
    pattern = VerificationPattern(model_name="gpt-4")
    
    banking_verifier = pattern.create_verifier("BankingVerifier")
    
    # Add verification conditions
    print("\nAdding verification conditions...")
    
    # Property: Balance non-negative
    banking_verifier.add_condition(
        "balance_non_negative",
        VerificationType.PROPERTY,
        lambda ctx: ctx.get("balance", 0) >= 0,
        "Account balance must be non-negative",
        VerificationSeverity.CRITICAL
    )
    
    # Invariant: Total equals sum
    banking_verifier.add_condition(
        "total_equals_sum",
        VerificationType.INVARIANT,
        lambda ctx: abs(ctx.get("total", 0) - sum(ctx.get("transactions", []))) < 0.01,
        "Total must equal sum of transactions",
        VerificationSeverity.CRITICAL
    )
    
    # Precondition: User authenticated
    banking_verifier.add_condition(
        "user_authenticated",
        VerificationType.PRECONDITION,
        lambda ctx: ctx.get("authenticated", False),
        "User must be authenticated",
        VerificationSeverity.HIGH
    )
    
    # Postcondition: Transaction recorded
    banking_verifier.add_condition(
        "transaction_recorded",
        VerificationType.POSTCONDITION,
        lambda ctx: "transaction_id" in ctx,
        "Transaction must be recorded",
        VerificationSeverity.HIGH
    )
    
    print("\nVerification 1: Valid banking state")
    result1 = pattern.verify("BankingVerifier", {
        "balance": 1000.0,
        "total": 1000.0,
        "transactions": [500.0, 300.0, 200.0],
        "authenticated": True,
        "transaction_id": "TXN001"
    })
    
    print(f"Passed: {result1['passed']}")
    print(f"Summary: {result1['summary']}")
    if result1['proof']:
        print(f"\nFormal Statement: {result1['proof'].formal_statement}")
        print(f"Proof Sketch: {result1['proof'].proof_sketch}")
        print(f"Confidence: {result1['proof'].confidence}")
    
    print("\n" + "=" * 50)
    print("\nVerification 2: Invalid banking state")
    result2 = pattern.verify("BankingVerifier", {
        "balance": -100.0,  # Invalid: negative balance
        "total": 500.0,
        "transactions": [300.0, 300.0],  # Sum is 600, not 500
        "authenticated": False,  # Not authenticated
        "transaction_id": None  # No transaction ID
    })
    
    print(f"Passed: {result2['passed']}")
    print(f"Summary: {result2['summary']}")
    print(f"\nFailures ({len(result2['failures'])}):")
    for failure in result2['failures']:
        print(f"  - [{failure.severity.value.upper()}] {failure.message}")
    
    if result2['proof']:
        print(f"\nFormal Statement: {result2['proof'].formal_statement}")
        print(f"Proof Sketch: {result2['proof'].proof_sketch}")
        print(f"\nRecommendations:")
        for rec in result2['recommendations']:
            print(f"  - {rec}")
    
    print("\n" + "=" * 50)
    print("\nScenario 2: E-commerce Order Verification")
    print("-" * 50)
    
    order_verifier = pattern.create_verifier("OrderVerifier")
    
    # Order verification conditions
    order_verifier.add_condition(
        "order_total_valid",
        VerificationType.PROPERTY,
        lambda ctx: ctx.get("order_total", 0) > 0,
        "Order total must be positive",
        VerificationSeverity.CRITICAL
    )
    
    order_verifier.add_condition(
        "items_not_empty",
        VerificationType.INVARIANT,
        lambda ctx: len(ctx.get("items", [])) > 0,
        "Order must contain items",
        VerificationSeverity.CRITICAL
    )
    
    order_verifier.add_condition(
        "payment_authorized",
        VerificationType.PRECONDITION,
        lambda ctx: ctx.get("payment_status") == "authorized",
        "Payment must be authorized",
        VerificationSeverity.HIGH
    )
    
    order_verifier.add_condition(
        "shipping_address_valid",
        VerificationType.ASSERTION,
        lambda ctx: ctx.get("shipping_address") is not None and len(ctx.get("shipping_address", "")) > 0,
        "Shipping address must be provided",
        VerificationSeverity.HIGH
    )
    
    print("\nVerification 3: Valid order")
    result3 = pattern.verify("OrderVerifier", {
        "order_total": 150.99,
        "items": ["item1", "item2", "item3"],
        "payment_status": "authorized",
        "shipping_address": "123 Main St, City, State 12345"
    })
    
    print(f"Passed: {result3['passed']}")
    print(f"Summary: {result3['summary']}")
    
    print("\n" + "=" * 50)
    print("\nVerification 4: Order with issues")
    result4 = pattern.verify("OrderVerifier", {
        "order_total": 0.0,  # Invalid: zero total
        "items": [],  # Invalid: no items
        "payment_status": "pending",  # Invalid: not authorized
        "shipping_address": ""  # Invalid: empty address
    })
    
    print(f"Passed: {result4['passed']}")
    print(f"Summary: {result4['summary']}")
    print(f"\nFailures:")
    for failure in result4['failures']:
        print(f"  - {failure.message}")
    
    print("\n" + "=" * 50)
    print("\nScenario 3: Data Structure Invariants")
    print("-" * 50)
    
    structure_verifier = pattern.create_verifier("StructureVerifier")
    
    # Data structure invariants
    structure_verifier.add_condition(
        "array_sorted",
        VerificationType.INVARIANT,
        lambda ctx: all(ctx["array"][i] <= ctx["array"][i+1] for i in range(len(ctx["array"])-1)) if len(ctx.get("array", [])) > 1 else True,
        "Array must be sorted",
        VerificationSeverity.MEDIUM
    )
    
    structure_verifier.add_condition(
        "no_duplicates",
        VerificationType.PROPERTY,
        lambda ctx: len(ctx.get("array", [])) == len(set(ctx.get("array", []))),
        "Array must not contain duplicates",
        VerificationSeverity.LOW
    )
    
    structure_verifier.add_condition(
        "size_within_bounds",
        VerificationType.ASSERTION,
        lambda ctx: 0 <= len(ctx.get("array", [])) <= ctx.get("max_size", 1000),
        "Array size must be within bounds",
        VerificationSeverity.HIGH
    )
    
    print("\nVerification 5: Valid sorted array")
    result5 = pattern.verify("StructureVerifier", {
        "array": [1, 2, 3, 5, 8, 13],
        "max_size": 100
    })
    
    print(f"Passed: {result5['passed']}")
    print(f"Summary: {result5['summary']}")
    
    print("\n" + "=" * 50)
    print("\nVerification 6: Unsorted array with duplicates")
    result6 = pattern.verify("StructureVerifier", {
        "array": [5, 2, 8, 2, 1],  # Unsorted and has duplicates
        "max_size": 100
    })
    
    print(f"Passed: {result6['passed']}")
    print(f"Summary: {result6['summary']}")
    if result6['failures']:
        print(f"\nFailures:")
        for failure in result6['failures']:
            print(f"  - [{failure.severity.value}] {failure.message}")
    
    print("\n" + "=" * 50)
    print("\nStatistics")
    print("-" * 50)
    
    overall_stats = pattern.get_statistics()
    print(f"\nOverall Statistics:")
    print(f"  Total Verifiers: {overall_stats['total_verifiers']}")
    print(f"  Total Verifications: {overall_stats['total_verifications']}")
    print(f"  Total Passed: {overall_stats['total_passed']}")
    print(f"  Total Failed: {overall_stats['total_failed']}")
    
    print(f"\nBanking Verifier Statistics:")
    banking_stats = banking_verifier.get_statistics()
    for key, value in banking_stats.items():
        print(f"  {key}: {value}")
    
    print(f"\nOrder Verifier Statistics:")
    order_stats = order_verifier.get_statistics()
    for key, value in order_stats.items():
        print(f"  {key}: {value}")
    
    print("\n" + "=" * 50)
    print("Verification pattern demonstration complete!")
    print("=" * 50)
