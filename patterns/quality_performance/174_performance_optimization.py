"""
Pattern 174: Performance Optimization Pattern

Purpose: Optimize agent performance through profiling and tuning.
"""

from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime
import time
from functools import wraps


@dataclass
class PerformanceProfile:
    """Performance profile for an operation."""
    operation: str
    execution_count: int = 0
    total_time: float = 0.0
    min_time: float = float('inf')
    max_time: float = 0.0
    
    def avg_time(self) -> float:
        """Average execution time."""
        return self.total_time / self.execution_count if self.execution_count > 0 else 0.0
    
    def record(self, duration: float):
        """Record an execution."""
        self.execution_count += 1
        self.total_time += duration
        self.min_time = min(self.min_time, duration)
        self.max_time = max(self.max_time, duration)


@dataclass
class OptimizationSuggestion:
    """Performance optimization suggestion."""
    operation: str
    issue: str
    suggestion: str
    priority: int


class PerformanceOptimizationPattern:
    """
    Performance Optimization - Profile and optimize agent operations.
    
    Features:
    - Execution profiling
    - Bottleneck detection
    - Optimization suggestions
    - A/B testing support
    """
    
    def __init__(self):
        self.profiles: Dict[str, PerformanceProfile] = {}
        self.suggestions: List[OptimizationSuggestion] = []
        self.baseline: Dict[str, float] = {}
    
    def profile_operation(self, operation: str):
        """Decorator to profile an operation."""
        def decorator(func: Callable) -> Callable:
            @wraps(func)
            def wrapper(*args, **kwargs):
                start = time.time()
                result = func(*args, **kwargs)
                duration = time.time() - start
                
                if operation not in self.profiles:
                    self.profiles[operation] = PerformanceProfile(operation)
                
                self.profiles[operation].record(duration)
                return result
            
            return wrapper
        return decorator
    
    def set_baseline(self, operation: str, target_time: float):
        """Set performance baseline."""
        self.baseline[operation] = target_time
    
    def analyze_bottlenecks(self, threshold: float = 1.0) -> List[str]:
        """Identify performance bottlenecks."""
        bottlenecks = []
        
        for name, profile in self.profiles.items():
            avg_time = profile.avg_time()
            
            # Check against baseline
            if name in self.baseline and avg_time > self.baseline[name]:
                bottlenecks.append(name)
                self.suggestions.append(OptimizationSuggestion(
                    operation=name,
                    issue=f"Avg time {avg_time:.3f}s exceeds baseline {self.baseline[name]:.3f}s",
                    suggestion="Consider caching or parallelization",
                    priority=2
                ))
            
            # Check absolute threshold
            elif avg_time > threshold:
                bottlenecks.append(name)
                self.suggestions.append(OptimizationSuggestion(
                    operation=name,
                    issue=f"Slow execution: {avg_time:.3f}s",
                    suggestion="Profile and optimize critical path",
                    priority=1
                ))
        
        return bottlenecks
    
    def compare_implementations(self, impl_a: str, impl_b: str) -> Dict[str, Any]:
        """Compare two implementations."""
        profile_a = self.profiles.get(impl_a)
        profile_b = self.profiles.get(impl_b)
        
        if not profile_a or not profile_b:
            return {}
        
        return {
            "impl_a": impl_a,
            "impl_b": impl_b,
            "avg_time_a": profile_a.avg_time(),
            "avg_time_b": profile_b.avg_time(),
            "speedup": profile_a.avg_time() / profile_b.avg_time() if profile_b.avg_time() > 0 else 0,
            "faster": impl_b if profile_b.avg_time() < profile_a.avg_time() else impl_a
        }
    
    def get_report(self) -> Dict[str, Any]:
        """Get performance report."""
        return {
            "operations_profiled": len(self.profiles),
            "profiles": {
                name: {
                    "count": p.execution_count,
                    "avg_time": p.avg_time(),
                    "min_time": p.min_time,
                    "max_time": p.max_time
                }
                for name, p in self.profiles.items()
            },
            "suggestions": len(self.suggestions)
        }


if __name__ == "__main__":
    print("=== Performance Optimization Pattern Demo ===\n")
    
    optimizer = PerformanceOptimizationPattern()
    
    # Define operations to profile
    @optimizer.profile_operation("fast_operation")
    def fast_op():
        time.sleep(0.1)
        return "fast"
    
    @optimizer.profile_operation("slow_operation")
    def slow_op():
        time.sleep(0.5)
        return "slow"
    
    # Execute operations
    print("Profiling operations...")
    for _ in range(3):
        fast_op()
        slow_op()
    
    # Set baseline
    optimizer.set_baseline("slow_operation", 0.3)
    
    # Analyze
    print("\n=== Bottlenecks ===")
    bottlenecks = optimizer.analyze_bottlenecks(threshold=0.4)
    for bottleneck in bottlenecks:
        print(f"  {bottleneck}")
    
    # Suggestions
    print("\n=== Optimization Suggestions ===")
    for suggestion in optimizer.suggestions:
        print(f"  {suggestion.operation}:")
        print(f"    Issue: {suggestion.issue}")
        print(f"    Suggestion: {suggestion.suggestion}")
    
    # Report
    print("\n=== Performance Report ===")
    report = optimizer.get_report()
    for name, profile in report["profiles"].items():
        print(f"{name}:")
        for key, value in profile.items():
            print(f"  {key}: {value}")
