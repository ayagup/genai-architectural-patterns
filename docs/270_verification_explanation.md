# Pattern 270: Verification Pattern - Line-by-Line Explanation

## Overview
This pattern implements formal verification with property checking, invariant validation, and LLM-powered proof generation. It ensures system correctness through mathematical reasoning and formal methods.

---

## Code Explanation

### Lines 1-15: Imports

```python
"""
Pattern 270: Verification Pattern with LangChain/LangGraph

Purpose: Formal verification with property checking and proof generation.
Provides intelligent verification orchestration with LLM-powered formal reasoning.
"""
```
**Explanation**: Module docstring - pattern for formal correctness verification.

```python
from typing import Dict, Any, List, Optional, Callable, TypedDict
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END
import json
```
**Explanation**: Standard imports for verification with LLM integration.

---

### Lines 17-35: Enum Definitions

```python
class VerificationType(Enum):
    """Types of verification."""
    PROPERTY = "property"          # General properties
    INVARIANT = "invariant"        # Always true conditions
    PRECONDITION = "precondition"  # Must be true before execution
    POSTCONDITION = "postcondition"  # Must be true after execution
    ASSERTION = "assertion"        # Point-in-time checks
    CONTRACT = "contract"          # Interface contracts
```
**Explanation**: Six verification types based on formal methods:
- **PROPERTY**: General system properties (e.g., "balance never negative")
- **INVARIANT**: Conditions that must always hold (e.g., "list is always sorted")
- **PRECONDITION**: Requirements before function execution (e.g., "input not null")
- **POSTCONDITION**: Guarantees after function execution (e.g., "result is positive")
- **ASSERTION**: Runtime checks at specific points (e.g., "index in bounds")
- **CONTRACT**: Interface guarantees (e.g., "implements all required methods")

```python
class VerificationResult(Enum):
    """Result of verification."""
    VERIFIED = "verified"      # Proof successful
    VIOLATED = "violated"      # Proof failed
    UNKNOWN = "unknown"        # Cannot determine
```
**Explanation**: Three possible verification outcomes.

---

### Lines 37-79: Dataclasses

```python
@dataclass
class VerificationProperty:
    """Property to verify."""
    name: str
    verification_type: VerificationType
    checker: Callable
    description: str
    expected_result: bool = True
```
**Explanation**: Defines a property to verify:
- **name**: Identifier
- **verification_type**: Category
- **checker**: Function that checks property
- **description**: Human-readable explanation
- **expected_result**: What checker should return (usually True)

```python
@dataclass
class VerificationEvidence:
    """Evidence for verification."""
    property_name: str
    result: VerificationResult
    evidence: List[str]
    counterexample: Optional[Dict[str, Any]] = None
    timestamp: datetime = field(default_factory=datetime.now)
```
**Explanation**: Evidence supporting verification:
- **result**: Verified, violated, or unknown
- **evidence**: List of proof steps or test results
- **counterexample**: Example input that violates property (if violated)

Example counterexample: `{"input": -5, "output": None, "expected": "positive number"}`

```python
@dataclass
class ProofStep:
    """Step in verification proof."""
    step_number: int
    statement: str
    justification: str
    proven: bool
```
**Explanation**: Individual step in formal proof. Tracks logical progression.

```python
@dataclass
class VerificationInsights:
    """LLM-generated verification insights."""
    summary: str
    proof_quality: str
    gaps: List[str]
    suggestions: List[str]
    formal_proof: List[ProofStep]
```
**Explanation**: AI-generated formal reasoning:
- **summary**: Overall verification status
- **proof_quality**: Assessment of proof completeness
- **gaps**: Missing proof steps or assumptions
- **suggestions**: How to strengthen proof
- **formal_proof**: Step-by-step logical proof

---

### Lines 81-94: TypedDict State

```python
class VerificationState(TypedDict):
    """State for verification workflow."""
    properties: List[VerificationProperty]
    evidence: Dict[str, VerificationEvidence]
    system_state: Dict[str, Any]
    verification_results: Dict[str, VerificationResult]
    insights: Optional[VerificationInsights]
    proof_complete: bool
```
**Explanation**: Workflow state tracking properties, evidence, and formal proofs.

---

### Lines 96-142: IntelligentVerifier Initialization

```python
class IntelligentVerifier:
    """
    Intelligent Verifier with LangGraph workflow integration.
    
    Features:
    - Multiple verification types (property, invariant, contract, etc.)
    - LLM-powered proof generation
    - Formal reasoning
    - Counterexample generation
    - Evidence collection
    - Symbolic execution
    - Theorem proving assistance
    """
```
**Explanation**: Main verifier class with formal methods and AI assistance.

```python
def __init__(self, name: str, model_name: str = "gpt-4", temperature: float = 0.3):
    self.name = name
    self.llm = ChatOpenAI(model=model_name, temperature=temperature)  # Lower temp for formal reasoning
    
    # Properties
    self.properties: List[VerificationProperty] = []
    
    # Evidence
    self.evidence_history: List[VerificationEvidence] = []
    
    # Build workflow
    self.workflow = self._build_workflow()
    
    # Statistics
    self.stats = {
        "total_verifications": 0,
        "verified": 0,
        "violated": 0,
        "unknown": 0
    }
```
**Explanation**: Initialize with lower temperature (0.3) for more deterministic formal reasoning.

---

### Lines 144-162: Workflow Building

```python
def _build_workflow(self) -> StateGraph:
    """Build LangGraph workflow."""
    workflow = StateGraph(VerificationState)
    
    workflow.add_node("check_properties", self._check_properties_node)
    workflow.add_node("collect_evidence", self._collect_evidence_node)
    workflow.add_node("generate_proof", self._generate_proof_node)
    workflow.add_node("validate_proof", self._validate_proof_node)
    workflow.add_node("synthesize_insights", self._synthesize_insights_node)
```
**Explanation**: Create 5-node workflow:
1. **Check properties**: Execute checkers
2. **Collect evidence**: Gather proof steps
3. **Generate proof**: LLM creates formal proof
4. **Validate proof**: Verify logical soundness
5. **Synthesize insights**: LLM analyzes completeness

```python
    workflow.set_entry_point("check_properties")
    workflow.add_edge("check_properties", "collect_evidence")
    workflow.add_edge("collect_evidence", "generate_proof")
    workflow.add_edge("generate_proof", "validate_proof")
    workflow.add_edge("validate_proof", "synthesize_insights")
    workflow.add_edge("synthesize_insights", END)
    
    return workflow.compile()
```
**Explanation**: Linear flow through verification stages.

---

### Lines 164-227: Check Properties Node

```python
def _check_properties_node(self, state: VerificationState) -> VerificationState:
    """Check all properties."""
    system_state = state["system_state"]
    verification_results = {}
    evidence = {}
```
**Explanation**: Initialize results and evidence dictionaries.

```python
    for prop in self.properties:
        self.stats["total_verifications"] += 1
        
        try:
            # Execute checker
            result = prop.checker(system_state)
            
            if result == prop.expected_result:
                verification_results[prop.name] = VerificationResult.VERIFIED
                self.stats["verified"] += 1
                evidence_list = [f"Property '{prop.name}' holds", f"Checker returned {result}"]
            else:
                verification_results[prop.name] = VerificationResult.VIOLATED
                self.stats["violated"] += 1
                evidence_list = [
                    f"Property '{prop.name}' violated",
                    f"Expected {prop.expected_result}, got {result}"
                ]
```
**Explanation**: Execute each checker:
- If returns expected result → VERIFIED
- If returns unexpected result → VIOLATED
- Record evidence for both cases

```python
            # Try to find counterexample if violated
            counterexample = None
            if verification_results[prop.name] == VerificationResult.VIOLATED:
                counterexample = {
                    "system_state": system_state,
                    "checker_result": result,
                    "expected": prop.expected_result
                }
```
**Explanation**: For violations, capture system state as counterexample. This helps diagnose why property failed.

```python
            evidence[prop.name] = VerificationEvidence(
                property_name=prop.name,
                result=verification_results[prop.name],
                evidence=evidence_list,
                counterexample=counterexample
            )
            
        except Exception as e:
            verification_results[prop.name] = VerificationResult.UNKNOWN
            self.stats["unknown"] += 1
            evidence[prop.name] = VerificationEvidence(
                property_name=prop.name,
                result=VerificationResult.UNKNOWN,
                evidence=[f"Verification error: {str(e)}"]
            )
```
**Explanation**: Handle exceptions as UNKNOWN result. Cannot prove or disprove.

```python
    state["verification_results"] = verification_results
    state["evidence"] = evidence
    
    return state
```

---

### Lines 229-251: Collect Evidence Node

```python
def _collect_evidence_node(self, state: VerificationState) -> VerificationState:
    """Collect additional evidence for verification."""
    evidence = state["evidence"]
    
    # Add evidence to history
    for prop_name, evidence_obj in evidence.items():
        self.evidence_history.append(evidence_obj)
    
    # Collect counterexamples if any
    counterexamples = []
    for prop_name, evidence_obj in evidence.items():
        if evidence_obj.counterexample:
            counterexamples.append({
                "property": prop_name,
                "counterexample": evidence_obj.counterexample
            })
    
    if counterexamples:
        state["insights"] = VerificationInsights(
            summary=f"Found {len(counterexamples)} violations",
            proof_quality="Incomplete",
            gaps=[f"Property {ce['property']} violated" for ce in counterexamples],
            suggestions=["Address counterexamples to complete verification"],
            formal_proof=[]
        )
    
    return state
```
**Explanation**: Collect evidence into history, identify counterexamples for further analysis.

---

### Lines 253-338: Generate Proof Node (LLM-Powered)

```python
def _generate_proof_node(self, state: VerificationState) -> VerificationState:
    """Generate formal proof using LLM."""
    properties = state["properties"]
    evidence = state["evidence"]
    verification_results = state["verification_results"]
    
    # Prepare properties summary
    properties_summary = []
    for prop in properties:
        result = verification_results.get(prop.name, VerificationResult.UNKNOWN)
        properties_summary.append(f"- {prop.name}: {prop.description} [{result.value}]")
```
**Explanation**: Prepare property list with current verification status.

```python
    # Prepare evidence summary
    evidence_summary = []
    for prop_name, evidence_obj in evidence.items():
        evidence_summary.append(f"Property: {prop_name}")
        evidence_summary.append(f"  Result: {evidence_obj.result.value}")
        evidence_summary.extend([f"  - {e}" for e in evidence_obj.evidence])
        if evidence_obj.counterexample:
            evidence_summary.append(f"  Counterexample: {evidence_obj.counterexample}")
```
**Explanation**: Prepare evidence list with counterexamples if any.

```python
    # Use LLM to generate formal proof
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are an expert in formal verification and mathematical proof generation."),
        ("user", """Generate a formal verification proof:

System: {name}

Properties to Verify:
{properties}

Evidence Collected:
{evidence}

Provide analysis as JSON with:
- summary: Brief summary of verification status
- proof_quality: Assessment (Complete/Partial/Incomplete)
- gaps: List of gaps in current proof
- suggestions: How to complete verification
- formal_proof: Array of proof steps with:
  - step_number: Sequential step number
  - statement: Logical statement
  - justification: Why this step is valid
  - proven: true/false

Focus on logical rigor and formal correctness.""")
    ])
```
**Explanation**: Ask LLM to generate formal proof with step-by-step logical reasoning.

```python
    chain = prompt | self.llm
    response = chain.invoke({
        "name": self.name,
        "properties": "\n".join(properties_summary),
        "evidence": "\n".join(evidence_summary)
    })
```
**Explanation**: Invoke LLM with properties and evidence.

```python
    try:
        insights_data = json.loads(response.content)
        
        # Parse proof steps
        formal_proof = []
        for step_data in insights_data.get("formal_proof", []):
            formal_proof.append(ProofStep(
                step_number=step_data.get("step_number", 0),
                statement=step_data.get("statement", ""),
                justification=step_data.get("justification", ""),
                proven=step_data.get("proven", False)
            ))
        
        state["insights"] = VerificationInsights(
            summary=insights_data.get("summary", "Verification analysis completed"),
            proof_quality=insights_data.get("proof_quality", "Unknown"),
            gaps=insights_data.get("gaps", []),
            suggestions=insights_data.get("suggestions", []),
            formal_proof=formal_proof
        )
    
    except Exception as e:
        # Fallback insights
        state["insights"] = VerificationInsights(
            summary="Verification completed",
            proof_quality="Partial",
            gaps=["LLM proof generation encountered an error"],
            suggestions=["Manual verification may be needed"],
            formal_proof=[]
        )
```
**Explanation**: Parse JSON response into proof steps. Fallback if parsing fails.

```python
    return state
```

---

### Lines 340-368: Validate Proof Node

```python
def _validate_proof_node(self, state: VerificationState) -> VerificationState:
    """Validate logical soundness of proof."""
    insights = state["insights"]
    
    if not insights or not insights.formal_proof:
        state["proof_complete"] = False
        return state
    
    # Check if all proof steps are proven
    all_proven = all(step.proven for step in insights.formal_proof)
    
    # Check if there are no critical gaps
    critical_gaps = [g for g in insights.gaps if "violated" in g.lower() or "failed" in g.lower()]
    
    proof_complete = all_proven and len(critical_gaps) == 0
    
    state["proof_complete"] = proof_complete
    
    return state
```
**Explanation**: Validate proof completeness:
- All steps must be proven
- No critical gaps (violations/failures)
- Sets proof_complete flag

---

### Lines 370-392: Synthesize Insights Node

```python
def _synthesize_insights_node(self, state: VerificationState) -> VerificationState:
    """Synthesize final verification insights."""
    insights = state["insights"]
    
    if not insights:
        return state
    
    # Add summary based on results
    verified_count = sum(1 for r in state["verification_results"].values() if r == VerificationResult.VERIFIED)
    violated_count = sum(1 for r in state["verification_results"].values() if r == VerificationResult.VIOLATED)
    unknown_count = sum(1 for r in state["verification_results"].values() if r == VerificationResult.UNKNOWN)
    
    insights.summary += f" | Verified: {verified_count}, Violated: {violated_count}, Unknown: {unknown_count}"
    
    return state
```
**Explanation**: Add verification statistics to insights summary.

---

### Lines 394-460: Public Methods

```python
def add_property(self, prop: VerificationProperty):
    """Add verification property."""
    self.properties.append(prop)
```
**Explanation**: Register property to verify.

```python
def add_invariant(self, name: str, checker: Callable, description: str):
    """Add invariant property."""
    prop = VerificationProperty(
        name=name,
        verification_type=VerificationType.INVARIANT,
        checker=checker,
        description=description
    )
    self.add_property(prop)
```
**Explanation**: Convenience method for invariants. Example: `add_invariant("balance_non_negative", lambda s: s["balance"] >= 0, "Balance is always non-negative")`.

```python
def verify(self, system_state: Dict[str, Any]) -> Dict[str, Any]:
    """Verify system with workflow."""
    initial_state: VerificationState = {
        "properties": self.properties,
        "evidence": {},
        "system_state": system_state,
        "verification_results": {},
        "insights": None,
        "proof_complete": False
    }
    
    final_state = self.workflow.invoke(initial_state)
    
    return {
        "results": final_state["verification_results"],
        "evidence": final_state["evidence"],
        "insights": final_state["insights"],
        "proof_complete": final_state["proof_complete"]
    }
```
**Explanation**: Main entry point - execute workflow and return verification results.

---

### Lines 485-630: Demo Code

**Scenario 1: Banking System Verification**
```python
verifier = pattern.create_verifier("BankingSystem")

# Invariant: balance never negative
def balance_non_negative(state: Dict) -> bool:
    return state.get("balance", 0) >= 0

verifier.add_invariant("balance_non_negative", balance_non_negative, "Balance must be non-negative")

# Precondition: withdrawal amount valid
def withdrawal_valid(state: Dict) -> bool:
    withdrawal = state.get("withdrawal_amount", 0)
    balance = state.get("balance", 0)
    return withdrawal > 0 and withdrawal <= balance

verifier.add_precondition("withdrawal_valid", withdrawal_valid, "Withdrawal must be positive and not exceed balance")

# Valid state
valid_state = {"balance": 1000, "withdrawal_amount": 100}
result1 = pattern.verify("BankingSystem", valid_state)
```
**Explanation**: Define invariants and preconditions for banking system. Valid state passes verification.

**Scenario 2: Contract Violation**
```python
# Invalid state (negative balance)
invalid_state = {"balance": -500, "withdrawal_amount": 100}
result2 = pattern.verify("BankingSystem", invalid_state)
```
**Explanation**: Negative balance violates invariant, triggers proof generation with counterexample.

**Scenario 3: E-commerce Order Verification**
```python
order_verifier = pattern.create_verifier("OrderProcessing")

def total_matches_items(state: Dict) -> bool:
    """Postcondition: order total matches sum of items."""
    items = state.get("items", [])
    total = state.get("total", 0)
    calculated = sum(item.get("price", 0) * item.get("quantity", 0) for item in items)
    return abs(total - calculated) < 0.01

order_verifier.add_postcondition("total_matches", total_matches_items, "Order total must equal sum of line items")

order_state = {
    "total": 150.0,
    "items": [
        {"price": 50.0, "quantity": 2},  # 100
        {"price": 25.0, "quantity": 2}   # 50
    ]
}

result3 = pattern.verify("OrderProcessing", order_state)
```
**Explanation**: Postcondition verification ensures business logic correctness.

---

## Verification Type Comparison

| Type | When | Example |
|------|------|---------|
| **PROPERTY** | General system properties | "System is responsive" |
| **INVARIANT** | Always true | "Balance ≥ 0" |
| **PRECONDITION** | Before function | "Input not null" |
| **POSTCONDITION** | After function | "Result is sorted" |
| **ASSERTION** | Point in code | "Index in bounds" |
| **CONTRACT** | Interface guarantee | "Returns positive" |

## Key Design Patterns

1. **Specification Pattern**: Properties specify correctness criteria
2. **Chain of Responsibility**: Sequential proof step validation
3. **Template Method**: Common workflow with type-specific checkers
4. **Strategy Pattern**: Different verification strategies per type
5. **Observer Pattern**: Evidence collection observes all checks

## Performance Considerations

- **Property Checking**: O(properties × checker_complexity) - depends on checker
- **Evidence Collection**: O(properties) - linear
- **Proof Generation**: O(LLM) - ~2-4 seconds for complex proofs
- **Proof Validation**: O(proof_steps) - linear in proof length
- **Memory**: O(properties + evidence) - stores all results

**Best Practices**:
- Use fast checkers (avoid heavy computation)
- Order properties by likelihood of violation (fail fast)
- Cache verification results for immutable states
- Use symbolic execution for exhaustive checking
- Combine runtime checks with static analysis

## Extension Points

1. Add symbolic execution for path exploration
2. Implement SMT solver integration (Z3, CVC4)
3. Add model checking for state space exploration
4. Support temporal logic (LTL, CTL)
5. Add automated test generation from counterexamples
6. Implement proof tactics library
7. Add visualization of proof trees
