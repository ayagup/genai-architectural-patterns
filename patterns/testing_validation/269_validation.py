"""
Pattern 269: Validation Pattern with LangChain/LangGraph

Purpose: Data validation with rule checking and constraint enforcement.
Provides intelligent validation orchestration with LLM-powered rule analysis.
"""

from typing import Dict, Any, List, Optional, Callable, TypedDict
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END
import json


class ValidationType(Enum):
    """Types of validation."""
    TYPE = "type"
    RANGE = "range"
    FORMAT = "format"
    SCHEMA = "schema"
    BUSINESS = "business"
    CUSTOM = "custom"


class ValidationSeverity(Enum):
    """Severity of validation issues."""
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


@dataclass
class ValidationRule:
    """Validation rule definition."""
    name: str
    validation_type: ValidationType
    validator: Callable
    error_message: str
    severity: ValidationSeverity = ValidationSeverity.ERROR
    field: Optional[str] = None


@dataclass
class ValidationResult:
    """Result of validation."""
    field: str
    rule: str
    passed: bool
    error_message: Optional[str] = None
    severity: ValidationSeverity = ValidationSeverity.ERROR
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class ValidationInsights:
    """LLM-generated validation insights."""
    overall_assessment: str
    critical_issues: List[str]
    recommendations: List[str]
    fix_suggestions: List[str]


class ValidationState(TypedDict):
    """State for validation workflow."""
    data: Dict[str, Any]
    rules: List[ValidationRule]
    field_results: Dict[str, List[ValidationResult]]
    all_passed: bool
    errors: List[str]
    warnings: List[str]
    insights: Optional[ValidationInsights]
    validation_summary: Dict[str, Any]


class IntelligentValidator:
    """
    Intelligent Validator with LangGraph workflow integration.
    
    Features:
    - Multiple validation types
    - LLM-powered rule analysis
    - Intelligent fix suggestions
    - Severity classification
    - Batch validation
    - Custom validators
    - Pattern detection
    - Compliance checking
    """
    
    def __init__(self, name: str, model_name: str = "gpt-4", temperature: float = 0.5):
        self.name = name
        self.llm = ChatOpenAI(model=model_name, temperature=temperature)
        
        # Rules
        self.rules: Dict[str, List[ValidationRule]] = {}
        
        # History
        self.validation_history: List[ValidationResult] = []
        
        # Build workflow
        self.workflow = self._build_workflow()
        
        # Statistics
        self.stats = {
            "total_validations": 0,
            "passed": 0,
            "failed": 0,
            "validation_types": {t.value: 0 for t in ValidationType}
        }
    
    def _build_workflow(self) -> StateGraph:
        """Build LangGraph workflow."""
        workflow = StateGraph(ValidationState)
        
        workflow.add_node("parse_rules", self._parse_rules_node)
        workflow.add_node("validate_fields", self._validate_fields_node)
        workflow.add_node("aggregate_results", self._aggregate_results_node)
        workflow.add_node("generate_insights", self._generate_insights_node)
        workflow.add_node("recommend_fixes", self._recommend_fixes_node)
        
        workflow.set_entry_point("parse_rules")
        workflow.add_edge("parse_rules", "validate_fields")
        workflow.add_edge("validate_fields", "aggregate_results")
        workflow.add_edge("aggregate_results", "generate_insights")
        workflow.add_edge("generate_insights", "recommend_fixes")
        workflow.add_edge("recommend_fixes", END)
        
        return workflow.compile()
    
    def _parse_rules_node(self, state: ValidationState) -> ValidationState:
        """Parse and organize validation rules."""
        # Organize rules by field
        all_rules = []
        for field, rules in self.rules.items():
            all_rules.extend(rules)
        
        state["rules"] = all_rules
        state["field_results"] = {}
        
        return state
    
    def _validate_fields_node(self, state: ValidationState) -> ValidationState:
        """Validate all fields."""
        data = state["data"]
        field_results = {}
        
        # Validate each field
        for field, value in data.items():
            if field not in self.rules:
                continue
            
            field_results[field] = []
            
            for rule in self.rules[field]:
                self.stats["total_validations"] += 1
                self.stats["validation_types"][rule.validation_type.value] += 1
                
                try:
                    passed = rule.validator(value)
                    
                    result = ValidationResult(
                        field=field,
                        rule=rule.name,
                        passed=passed,
                        error_message=None if passed else rule.error_message,
                        severity=rule.severity
                    )
                    
                    if passed:
                        self.stats["passed"] += 1
                    else:
                        self.stats["failed"] += 1
                    
                    field_results[field].append(result)
                    self.validation_history.append(result)
                
                except Exception as e:
                    result = ValidationResult(
                        field=field,
                        rule=rule.name,
                        passed=False,
                        error_message=f"Validation error: {str(e)}",
                        severity=ValidationSeverity.ERROR
                    )
                    field_results[field].append(result)
                    self.validation_history.append(result)
                    self.stats["failed"] += 1
        
        state["field_results"] = field_results
        return state
    
    def _aggregate_results_node(self, state: ValidationState) -> ValidationState:
        """Aggregate validation results."""
        field_results = state["field_results"]
        
        errors = []
        warnings = []
        all_passed = True
        
        for field, results in field_results.items():
            for result in results:
                if not result.passed:
                    if result.severity == ValidationSeverity.ERROR:
                        errors.append(f"{field}: {result.error_message}")
                        all_passed = False
                    elif result.severity == ValidationSeverity.WARNING:
                        warnings.append(f"{field}: {result.error_message}")
        
        state["errors"] = errors
        state["warnings"] = warnings
        state["all_passed"] = all_passed
        
        # Create summary
        state["validation_summary"] = {
            "total_fields": len(state["data"]),
            "validated_fields": len(field_results),
            "total_rules": sum(len(results) for results in field_results.values()),
            "errors": len(errors),
            "warnings": len(warnings),
            "passed": all_passed
        }
        
        return state
    
    def _generate_insights_node(self, state: ValidationState) -> ValidationState:
        """Generate validation insights using LLM."""
        errors = state["errors"]
        warnings = state["warnings"]
        summary = state["validation_summary"]
        
        if not errors and not warnings:
            state["insights"] = ValidationInsights(
                overall_assessment="All validations passed successfully",
                critical_issues=[],
                recommendations=["Data is valid and ready for processing"],
                fix_suggestions=[]
            )
            return state
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are an expert in data validation and quality assurance."),
            ("user", """Analyze these validation results and provide insights:

Validation Summary:
- Total Fields: {total_fields}
- Validated Fields: {validated_fields}
- Total Rules: {total_rules}
- Errors: {error_count}
- Warnings: {warning_count}

Errors:
{errors}

Warnings:
{warnings}

Provide analysis as JSON with:
- overall_assessment: Brief assessment of data quality
- critical_issues: List of most critical issues (2-3 items)
- recommendations: List of recommendations (2-3 items)
- fix_suggestions: List of specific fixes (2-3 items)

Focus on actionable insights.""")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({
            "total_fields": summary["total_fields"],
            "validated_fields": summary["validated_fields"],
            "total_rules": summary["total_rules"],
            "error_count": summary["errors"],
            "warning_count": summary["warnings"],
            "errors": "\n".join(errors) if errors else "None",
            "warnings": "\n".join(warnings) if warnings else "None"
        })
        
        try:
            insights_data = json.loads(response.content)
            state["insights"] = ValidationInsights(
                overall_assessment=insights_data.get("overall_assessment", "Analysis complete"),
                critical_issues=insights_data.get("critical_issues", []),
                recommendations=insights_data.get("recommendations", []),
                fix_suggestions=insights_data.get("fix_suggestions", [])
            )
        except:
            state["insights"] = ValidationInsights(
                overall_assessment="Validation completed with issues",
                critical_issues=errors[:3] if errors else [],
                recommendations=["Review validation errors", "Fix data issues"],
                fix_suggestions=["Check field values", "Ensure correct data types"]
            )
        
        return state
    
    def _recommend_fixes_node(self, state: ValidationState) -> ValidationState:
        """Generate fix recommendations."""
        # Insights already contain fix suggestions from LLM
        return state
    
    def add_rule(
        self,
        field: str,
        name: str,
        validation_type: ValidationType,
        validator: Callable,
        error_message: str,
        severity: ValidationSeverity = ValidationSeverity.ERROR
    ):
        """Add validation rule."""
        rule = ValidationRule(
            name=name,
            validation_type=validation_type,
            validator=validator,
            error_message=error_message,
            severity=severity,
            field=field
        )
        
        if field not in self.rules:
            self.rules[field] = []
        
        self.rules[field].append(rule)
    
    def validate(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate data through workflow."""
        initial_state: ValidationState = {
            "data": data,
            "rules": [],
            "field_results": {},
            "all_passed": True,
            "errors": [],
            "warnings": [],
            "insights": None,
            "validation_summary": {}
        }
        
        final_state = self.workflow.invoke(initial_state)
        
        return {
            "valid": final_state["all_passed"],
            "errors": final_state["errors"],
            "warnings": final_state["warnings"],
            "summary": final_state["validation_summary"],
            "insights": final_state["insights"],
            "field_results": final_state["field_results"]
        }
    
    def is_valid(self, data: Dict[str, Any]) -> bool:
        """Check if data is valid."""
        result = self.validate(data)
        return result["valid"]
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get validation statistics."""
        return {
            "name": self.name,
            "rules_count": sum(len(rules) for rules in self.rules.values()),
            **self.stats
        }


class ValidationPattern:
    """
    Comprehensive Validation Pattern coordinator with LangChain/LangGraph.
    """
    
    def __init__(self, model_name: str = "gpt-4"):
        self.validators: Dict[str, IntelligentValidator] = {}
        self.model_name = model_name
    
    def create_validator(self, name: str) -> IntelligentValidator:
        """Create a validator."""
        validator = IntelligentValidator(name, model_name=self.model_name)
        self.validators[name] = validator
        return validator
    
    def validate(
        self,
        validator_name: str,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Run validation."""
        if validator_name not in self.validators:
            return {"error": f"Validator {validator_name} not found"}
        
        validator = self.validators[validator_name]
        result = validator.validate(data)
        
        return {
            "validator": validator_name,
            **result
        }
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get overall statistics."""
        total_validations = sum(v.stats["total_validations"] for v in self.validators.values())
        total_passed = sum(v.stats["passed"] for v in self.validators.values())
        total_failed = sum(v.stats["failed"] for v in self.validators.values())
        
        return {
            "total_validators": len(self.validators),
            "total_validations": total_validations,
            "total_passed": total_passed,
            "total_failed": total_failed
        }


if __name__ == "__main__":
    print("=== Validation Pattern with LangChain/LangGraph Demo ===\n")
    
    print("Scenario 1: User Data Validation")
    print("-" * 50)
    pattern = ValidationPattern(model_name="gpt-4")
    
    user_validator = pattern.create_validator("UserValidator")
    
    # Add validation rules
    print("\nAdding validation rules...")
    
    # Type validation
    user_validator.add_rule(
        "age",
        "type_check",
        ValidationType.TYPE,
        lambda x: isinstance(x, int),
        "Age must be an integer",
        ValidationSeverity.ERROR
    )
    
    # Range validation
    user_validator.add_rule(
        "age",
        "range_check",
        ValidationType.RANGE,
        lambda x: 0 <= x <= 120,
        "Age must be between 0 and 120",
        ValidationSeverity.ERROR
    )
    
    # Format validation
    user_validator.add_rule(
        "email",
        "format_check",
        ValidationType.FORMAT,
        lambda x: isinstance(x, str) and "@" in x and "." in x,
        "Invalid email format",
        ValidationSeverity.ERROR
    )
    
    # Business rule
    user_validator.add_rule(
        "status",
        "business_rule",
        ValidationType.BUSINESS,
        lambda x: x in ["active", "inactive", "pending"],
        "Status must be active, inactive, or pending",
        ValidationSeverity.ERROR
    )
    
    print("\nValidation 1: Valid user data")
    result1 = pattern.validate("UserValidator", {
        "age": 25,
        "email": "user@example.com",
        "status": "active"
    })
    
    print(f"Valid: {result1['valid']}")
    print(f"Summary: {result1['summary']}")
    if result1['insights']:
        print(f"Assessment: {result1['insights'].overall_assessment}")
    
    print("\n" + "=" * 50)
    print("\nValidation 2: Invalid user data")
    result2 = pattern.validate("UserValidator", {
        "age": 150,  # Invalid range
        "email": "invalid-email",  # Invalid format
        "status": "unknown"  # Invalid value
    })
    
    print(f"Valid: {result2['valid']}")
    print(f"Summary: {result2['summary']}")
    print(f"\nErrors:")
    for error in result2['errors']:
        print(f"  - {error}")
    
    if result2['insights']:
        print(f"\nAssessment: {result2['insights'].overall_assessment}")
        print(f"\nCritical Issues:")
        for issue in result2['insights'].critical_issues:
            print(f"  - {issue}")
        print(f"\nFix Suggestions:")
        for fix in result2['insights'].fix_suggestions:
            print(f"  - {fix}")
    
    print("\n" + "=" * 50)
    print("\nScenario 2: Product Validation")
    print("-" * 50)
    
    product_validator = pattern.create_validator("ProductValidator")
    
    # Product validation rules
    product_validator.add_rule(
        "price",
        "price_positive",
        ValidationType.RANGE,
        lambda x: x > 0,
        "Price must be positive",
        ValidationSeverity.ERROR
    )
    
    product_validator.add_rule(
        "price",
        "price_reasonable",
        ValidationType.BUSINESS,
        lambda x: x < 1000000,
        "Price seems unreasonably high",
        ValidationSeverity.WARNING
    )
    
    product_validator.add_rule(
        "quantity",
        "quantity_valid",
        ValidationType.RANGE,
        lambda x: x >= 0,
        "Quantity cannot be negative",
        ValidationSeverity.ERROR
    )
    
    product_validator.add_rule(
        "sku",
        "sku_format",
        ValidationType.FORMAT,
        lambda x: isinstance(x, str) and len(x) >= 3,
        "SKU must be at least 3 characters",
        ValidationSeverity.ERROR
    )
    
    print("\nValidation 3: Valid product")
    result3 = pattern.validate("ProductValidator", {
        "price": 29.99,
        "quantity": 100,
        "sku": "PROD-001"
    })
    
    print(f"Valid: {result3['valid']}")
    print(f"Summary: {result3['summary']}")
    
    print("\n" + "=" * 50)
    print("\nValidation 4: Product with warnings")
    result4 = pattern.validate("ProductValidator", {
        "price": 999999.99,  # High price (warning)
        "quantity": 50,
        "sku": "LUXURY-001"
    })
    
    print(f"Valid: {result4['valid']}")
    print(f"Summary: {result4['summary']}")
    if result4['warnings']:
        print(f"\nWarnings:")
        for warning in result4['warnings']:
            print(f"  - {warning}")
    
    print("\n" + "=" * 50)
    print("\nScenario 3: Transaction Validation")
    print("-" * 50)
    
    transaction_validator = pattern.create_validator("TransactionValidator")
    
    # Transaction rules
    transaction_validator.add_rule(
        "amount",
        "amount_positive",
        ValidationType.RANGE,
        lambda x: x > 0,
        "Transaction amount must be positive",
        ValidationSeverity.ERROR
    )
    
    transaction_validator.add_rule(
        "currency",
        "currency_valid",
        ValidationType.FORMAT,
        lambda x: x in ["USD", "EUR", "GBP", "JPY"],
        "Invalid currency code",
        ValidationSeverity.ERROR
    )
    
    transaction_validator.add_rule(
        "account_id",
        "account_format",
        ValidationType.SCHEMA,
        lambda x: isinstance(x, str) and len(x) == 10,
        "Account ID must be 10 characters",
        ValidationSeverity.ERROR
    )
    
    print("\nValidation 5: Valid transaction")
    result5 = pattern.validate("TransactionValidator", {
        "amount": 100.50,
        "currency": "USD",
        "account_id": "ACC1234567"
    })
    
    print(f"Valid: {result5['valid']}")
    print(f"Summary: {result5['summary']}")
    
    print("\n" + "=" * 50)
    print("\nStatistics")
    print("-" * 50)
    
    overall_stats = pattern.get_statistics()
    print(f"\nOverall Statistics:")
    print(f"  Total Validators: {overall_stats['total_validators']}")
    print(f"  Total Validations: {overall_stats['total_validations']}")
    print(f"  Total Passed: {overall_stats['total_passed']}")
    print(f"  Total Failed: {overall_stats['total_failed']}")
    
    print(f"\nUser Validator Statistics:")
    user_stats = user_validator.get_statistics()
    for key, value in user_stats.items():
        print(f"  {key}: {value}")
    
    print(f"\nProduct Validator Statistics:")
    product_stats = product_validator.get_statistics()
    for key, value in product_stats.items():
        print(f"  {key}: {value}")
    
    print("\n" + "=" * 50)
    print("Validation pattern demonstration complete!")
    print("=" * 50)
