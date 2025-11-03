"""
Pattern 269: Validation

Purpose: Data validation with rule checking and constraint enforcement.
Validates inputs, outputs, and states against defined rules and schemas.
"""

from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI


class ValidationType(Enum):
    """Types of validation."""
    TYPE = "type"  # Type checking
    RANGE = "range"  # Range validation
    FORMAT = "format"  # Format validation
    SCHEMA = "schema"  # Schema validation
    BUSINESS = "business"  # Business rules


@dataclass
class ValidationRule:
    """Validation rule definition."""
    name: str
    validation_type: ValidationType
    validator: Callable
    error_message: str
    severity: str = "error"  # error, warning


@dataclass
class ValidationResult:
    """Result of validation."""
    field: str
    rule: str
    passed: bool
    error_message: Optional[str] = None
    severity: str = "error"
    timestamp: datetime = field(default_factory=datetime.now)


class ValidationAgent:
    """
    Validation Agent - Data and rule validation.
    
    Features:
    - Type validation
    - Range checking
    - Format validation
    - Schema validation
    - Business rule enforcement
    - Custom validators
    - Error collection
    - Severity levels
    """
    
    def __init__(self, name: str):
        self.name = name
        self.llm = ChatOpenAI(model="gpt-4", temperature=0.3)
        
        # Rules
        self.rules: Dict[str, List[ValidationRule]] = {}
        
        # Results
        self.validation_history: List[ValidationResult] = []
        
        # Statistics
        self.statistics: Dict[str, Any] = {
            "total_validations": 0,
            "passed": 0,
            "failed": 0,
            "validation_types": {t.value: 0 for t in ValidationType}
        }
    
    def add_rule(
        self,
        field: str,
        name: str,
        validation_type: ValidationType,
        validator: Callable,
        error_message: str,
        severity: str = "error"
    ):
        """Add validation rule."""
        
        rule = ValidationRule(
            name=name,
            validation_type=validation_type,
            validator=validator,
            error_message=error_message,
            severity=severity
        )
        
        if field not in self.rules:
            self.rules[field] = []
        
        self.rules[field].append(rule)
    
    def validate_field(
        self,
        field: str,
        value: Any
    ) -> List[ValidationResult]:
        """Validate single field."""
        
        results: List[ValidationResult] = []
        
        if field not in self.rules:
            return results
        
        for rule in self.rules[field]:
            self.statistics["total_validations"] += 1
            self.statistics["validation_types"][rule.validation_type.value] += 1
            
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
                    self.statistics["passed"] += 1
                else:
                    self.statistics["failed"] += 1
                
                results.append(result)
                self.validation_history.append(result)
            
            except Exception as e:
                result = ValidationResult(
                    field=field,
                    rule=rule.name,
                    passed=False,
                    error_message=f"Validation error: {str(e)}",
                    severity="error"
                )
                results.append(result)
                self.validation_history.append(result)
                self.statistics["failed"] += 1
        
        return results
    
    def validate(
        self,
        data: Dict[str, Any]
    ) -> Dict[str, List[ValidationResult]]:
        """Validate entire data object."""
        
        all_results: Dict[str, List[ValidationResult]] = {}
        
        for field, value in data.items():
            results = self.validate_field(field, value)
            if results:
                all_results[field] = results
        
        return all_results
    
    def is_valid(
        self,
        data: Dict[str, Any]
    ) -> bool:
        """Check if data is valid."""
        
        results = self.validate(data)
        
        for field_results in results.values():
            for result in field_results:
                if not result.passed and result.severity == "error":
                    return False
        
        return True
    
    def get_errors(
        self,
        data: Dict[str, Any]
    ) -> List[str]:
        """Get all error messages."""
        
        errors: List[str] = []
        results = self.validate(data)
        
        for field, field_results in results.items():
            for result in field_results:
                if not result.passed and result.severity == "error":
                    errors.append(f"{field}: {result.error_message}")
        
        return errors
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get validation statistics."""
        return {
            "name": self.name,
            "rules_count": sum(len(rules) for rules in self.rules.values()),
            **self.statistics
        }


class ValidationPattern:
    """
    Validation Pattern - Manage validation.
    
    Coordinates validation operations.
    """
    
    def __init__(self):
        self.agents: Dict[str, ValidationAgent] = {}
    
    def create_agent(self, name: str) -> ValidationAgent:
        """Create validation agent."""
        agent = ValidationAgent(name)
        self.agents[name] = agent
        print(f"   Created validation agent: {name}")
        return agent
    
    def run_validation(
        self,
        agent_name: str,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Run validation."""
        
        agent = self.agents.get(agent_name)
        if not agent:
            return {"error": f"Agent {agent_name} not found"}
        
        results = agent.validate(data)
        is_valid = agent.is_valid(data)
        errors = agent.get_errors(data)
        
        print(f"\n=== Validation: {agent_name} ===")
        print(f"Valid: {is_valid}")
        if errors:
            print(f"Errors:")
            for error in errors:
                print(f"  - {error}")
        else:
            print("No errors found")
        
        return {
            "agent": agent_name,
            "valid": is_valid,
            "errors": errors,
            "results": results
        }


# Example usage
if __name__ == "__main__":
    print("=== Validation Pattern Demo ===\n")
    
    # Create pattern
    pattern = ValidationPattern()
    
    # Create validation agent
    print("1. Setting up validation agent...")
    agent = pattern.create_agent("DataValidator")
    
    # Add validation rules
    print("\n2. Adding validation rules...")
    
    # Type validation
    agent.add_rule(
        "age",
        "type_check",
        ValidationType.TYPE,
        lambda x: isinstance(x, int),
        "Age must be an integer"
    )
    
    # Range validation
    agent.add_rule(
        "age",
        "range_check",
        ValidationType.RANGE,
        lambda x: 0 <= x <= 120,
        "Age must be between 0 and 120"
    )
    
    # Format validation
    agent.add_rule(
        "email",
        "format_check",
        ValidationType.FORMAT,
        lambda x: isinstance(x, str) and "@" in x and "." in x,
        "Invalid email format"
    )
    
    # Business rule
    agent.add_rule(
        "status",
        "business_rule",
        ValidationType.BUSINESS,
        lambda x: x in ["active", "inactive", "pending"],
        "Status must be active, inactive, or pending"
    )
    
    # Run validations
    print("\n3. Running validations...")
    
    # Valid data
    print("\nValidation 1: Valid data")
    result1 = pattern.run_validation(
        "DataValidator",
        {
            "age": 25,
            "email": "test@example.com",
            "status": "active"
        }
    )
    
    print("\n" + "="*60)
    
    # Invalid data
    print("\nValidation 2: Invalid data")
    result2 = pattern.run_validation(
        "DataValidator",
        {
            "age": 150,  # Invalid range
            "email": "invalid-email",  # Invalid format
            "status": "unknown"  # Invalid value
        }
    )
    
    # Statistics
    print("\n" + "="*60)
    print("\n4. Final Statistics:")
    stats = agent.get_statistics()
    for key, value in stats.items():
        print(f"   {key}: {value}")
    
    print("\n✓ Comprehensive validation with rule enforcement complete!")
