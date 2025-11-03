"""
Pattern 185: Error Recovery Pattern
Purpose: Automatic error recovery strategies
"""

from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate


class RecoveryStrategy(Enum):
    """Error recovery strategies."""
    RETRY = "retry"
    FALLBACK = "fallback"
    COMPENSATE = "compensate"
    IGNORE = "ignore"
    ESCALATE = "escalate"


@dataclass
class RecoveryAction:
    """Recovery action definition."""
    strategy: RecoveryStrategy
    max_attempts: int = 3
    backoff_seconds: float = 1.0
    fallback_func: Optional[Callable] = None


@dataclass
class ErrorRecord:
    """Record of error and recovery."""
    error_type: str
    error_message: str
    recovery_strategy: RecoveryStrategy
    recovery_successful: bool
    attempts: int
    timestamp: datetime = field(default_factory=datetime.now)


class ErrorRecoveryPattern:
    """
    Error Recovery - Automatic error recovery with multiple strategies.
    
    Features:
    - Multiple recovery strategies
    - Exponential backoff
    - Fallback functions
    - Compensation actions
    - Error history
    - Recovery metrics
    """
    
    def __init__(self):
        self.llm = ChatOpenAI(model="gpt-4", temperature=0.7)
        self.recovery_actions: Dict[type, RecoveryAction] = {}
        self.error_history: List[ErrorRecord] = []
        self.stats = {
            "total_errors": 0,
            "recovered": 0,
            "failed": 0,
            "by_strategy": {s.value: 0 for s in RecoveryStrategy}
        }
    
    def register_recovery(self, error_type: type, action: RecoveryAction):
        """Register recovery action for error type."""
        self.recovery_actions[error_type] = action
    
    def execute_with_recovery(
        self,
        func: Callable,
        *args,
        **kwargs
    ) -> Any:
        """Execute function with automatic error recovery."""
        last_error = None
        
        for attempt in range(1, 4):  # Default 3 attempts
            try:
                return func(*args, **kwargs)
                
            except Exception as e:
                self.stats["total_errors"] += 1
                last_error = e
                error_type = type(e)
                
                # Check if recovery action registered
                if error_type in self.recovery_actions:
                    action = self.recovery_actions[error_type]
                    
                    if action.strategy == RecoveryStrategy.RETRY and attempt < action.max_attempts:
                        # Retry with backoff
                        import time
                        time.sleep(action.backoff_seconds * attempt)
                        self.stats["by_strategy"][RecoveryStrategy.RETRY.value] += 1
                        continue
                    
                    elif action.strategy == RecoveryStrategy.FALLBACK and action.fallback_func:
                        # Use fallback
                        try:
                            result = action.fallback_func(*args, **kwargs)
                            self.stats["recovered"] += 1
                            self.stats["by_strategy"][RecoveryStrategy.FALLBACK.value] += 1
                            
                            self.error_history.append(ErrorRecord(
                                error_type=error_type.__name__,
                                error_message=str(e),
                                recovery_strategy=RecoveryStrategy.FALLBACK,
                                recovery_successful=True,
                                attempts=attempt
                            ))
                            
                            return result
                        except:
                            pass
                    
                    elif action.strategy == RecoveryStrategy.IGNORE:
                        # Ignore error
                        self.stats["recovered"] += 1
                        self.stats["by_strategy"][RecoveryStrategy.IGNORE.value] += 1
                        
                        self.error_history.append(ErrorRecord(
                            error_type=error_type.__name__,
                            error_message=str(e),
                            recovery_strategy=RecoveryStrategy.IGNORE,
                            recovery_successful=True,
                            attempts=attempt
                        ))
                        
                        return None
        
        # Recovery failed
        self.stats["failed"] += 1
        self.error_history.append(ErrorRecord(
            error_type=type(last_error).__name__,
            error_message=str(last_error),
            recovery_strategy=RecoveryStrategy.ESCALATE,
            recovery_successful=False,
            attempts=3
        ))
        
        raise last_error
    
    def llm_query_with_recovery(self, query: str) -> str:
        """Execute LLM query with error recovery."""
        def fallback_query(query):
            # Simplified fallback using gpt-3.5
            fallback_llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0.7)
            prompt = ChatPromptTemplate.from_messages([
                ("system", "You are a helpful assistant."),
                ("human", "{query}")
            ])
            chain = prompt | fallback_llm
            response = chain.invoke({"query": query})
            return str(response.content)
        
        # Register recovery for common errors
        self.register_recovery(
            Exception,
            RecoveryAction(
                strategy=RecoveryStrategy.FALLBACK,
                fallback_func=fallback_query
            )
        )
        
        def _query(query):
            prompt = ChatPromptTemplate.from_messages([
                ("system", "You are a helpful AI assistant."),
                ("human", "{query}")
            ])
            chain = prompt | self.llm
            response = chain.invoke({"query": query})
            return str(response.content)
        
        return self.execute_with_recovery(_query, query)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get recovery statistics."""
        recovery_rate = (
            self.stats["recovered"] / self.stats["total_errors"] * 100
            if self.stats["total_errors"] > 0 else 0
        )
        
        return {
            **self.stats,
            "recovery_rate": f"{recovery_rate:.1f}%",
            "recent_errors": len(self.error_history[-10:])
        }


if __name__ == "__main__":
    print("=== Error Recovery Pattern Demo ===\n")
    
    pattern = ErrorRecoveryPattern()
    
    # Test recovery strategies
    print("Testing error recovery:\n")
    
    # Test 1: Successful query
    print("1. Successful query:")
    result = pattern.llm_query_with_recovery("What is the capital of France?")
    print(f"   Result: {result}\n")
    
    # Test 2: Query that might fail
    print("2. Complex query:")
    result = pattern.llm_query_with_recovery("Explain machine learning")
    print(f"   Result: {result[:100]}...\n")
    
    # Show statistics
    print("=== Statistics ===")
    stats = pattern.get_stats()
    print(f"Total errors: {stats['total_errors']}")
    print(f"Recovered: {stats['recovered']}")
    print(f"Failed: {stats['failed']}")
    print(f"Recovery rate: {stats['recovery_rate']}")
    
    print("\nBy strategy:")
    for strategy, count in stats['by_strategy'].items():
        if count > 0:
            print(f"  {strategy}: {count}")
