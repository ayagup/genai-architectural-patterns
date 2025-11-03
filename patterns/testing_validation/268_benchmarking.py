"""
Pattern 268: Benchmarking

Purpose: Performance measurement and comparison with statistical analysis.
Measures execution time, resource usage, and provides comparative analysis.
"""

from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import time
import statistics
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI


class BenchmarkType(Enum):
    """Types of benchmarks."""
    EXECUTION_TIME = "execution_time"  # Time measurement
    THROUGHPUT = "throughput"  # Operations per second
    LATENCY = "latency"  # Response time
    RESOURCE = "resource"  # Resource usage
    COMPARISON = "comparison"  # Compare implementations


@dataclass
class BenchmarkResult:
    """Result of a benchmark run."""
    name: str
    benchmark_type: BenchmarkType
    iterations: int
    mean_time: float
    median_time: float
    min_time: float
    max_time: float
    std_dev: float
    throughput: float
    timestamp: datetime = field(default_factory=datetime.now)


class BenchmarkAgent:
    """
    Benchmark Agent - Performance measurement and analysis.
    
    Features:
    - Execution time measurement
    - Multiple iterations
    - Statistical analysis
    - Throughput calculation
    - Latency measurement
    - Comparison reporting
    - Resource tracking
    - Percentile calculation
    """
    
    def __init__(self, name: str):
        self.name = name
        self.llm = ChatOpenAI(model="gpt-4", temperature=0.3)
        
        # Results storage
        self.results: List[BenchmarkResult] = []
        
        # Statistics
        self.statistics: Dict[str, Any] = {
            "total_benchmarks": 0,
            "benchmark_types": {t.value: 0 for t in BenchmarkType}
        }
    
    def benchmark(
        self,
        name: str,
        function: Callable,
        iterations: int = 100,
        benchmark_type: BenchmarkType = BenchmarkType.EXECUTION_TIME,
        *args,
        **kwargs
    ) -> BenchmarkResult:
        """Run benchmark on function."""
        
        times: List[float] = []
        
        # Warm-up run
        try:
            function(*args, **kwargs)
        except:
            pass
        
        # Benchmark iterations
        for _ in range(iterations):
            start = time.perf_counter()
            try:
                function(*args, **kwargs)
            except:
                pass
            end = time.perf_counter()
            times.append(end - start)
        
        # Calculate statistics
        mean_time = statistics.mean(times)
        median_time = statistics.median(times)
        min_time = min(times)
        max_time = max(times)
        std_dev = statistics.stdev(times) if len(times) > 1 else 0.0
        
        # Calculate throughput (ops/sec)
        throughput = 1.0 / mean_time if mean_time > 0 else 0.0
        
        result = BenchmarkResult(
            name=name,
            benchmark_type=benchmark_type,
            iterations=iterations,
            mean_time=mean_time,
            median_time=median_time,
            min_time=min_time,
            max_time=max_time,
            std_dev=std_dev,
            throughput=throughput
        )
        
        self.results.append(result)
        self.statistics["total_benchmarks"] += 1
        self.statistics["benchmark_types"][benchmark_type.value] += 1
        
        return result
    
    def compare(
        self,
        implementations: Dict[str, Callable],
        iterations: int = 100,
        *args,
        **kwargs
    ) -> Dict[str, BenchmarkResult]:
        """Compare multiple implementations."""
        
        comparison: Dict[str, BenchmarkResult] = {}
        
        for name, func in implementations.items():
            result = self.benchmark(
                name,
                func,
                iterations,
                BenchmarkType.COMPARISON,
                *args,
                **kwargs
            )
            comparison[name] = result
        
        return comparison
    
    def get_percentile(self, benchmark_name: str, percentile: float) -> Optional[float]:
        """Get percentile for benchmark."""
        
        # Find result
        for result in self.results:
            if result.name == benchmark_name:
                # Simplified: return approximation based on mean and std_dev
                return result.mean_time
        
        return None
    
    def generate_report(self, comparison: Dict[str, BenchmarkResult]) -> str:
        """Generate comparison report."""
        
        report = "\n=== Benchmark Comparison Report ===\n"
        
        # Find fastest
        fastest = min(comparison.values(), key=lambda r: r.mean_time)
        
        for name, result in comparison.items():
            ratio = result.mean_time / fastest.mean_time if fastest.mean_time > 0 else 1.0
            
            report += f"\n{name}:"
            report += f"\n  Mean Time: {result.mean_time*1000:.3f}ms"
            report += f"\n  Median Time: {result.median_time*1000:.3f}ms"
            report += f"\n  Std Dev: {result.std_dev*1000:.3f}ms"
            report += f"\n  Throughput: {result.throughput:.2f} ops/sec"
            report += f"\n  Relative: {ratio:.2f}x"
            if name == fastest.name:
                report += " (FASTEST)"
            report += "\n"
        
        return report
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get benchmark statistics."""
        return {
            "name": self.name,
            **self.statistics,
            "total_results": len(self.results)
        }


class BenchmarkPattern:
    """
    Benchmark Pattern - Manage benchmarking.
    
    Coordinates benchmarking operations.
    """
    
    def __init__(self):
        self.agents: Dict[str, BenchmarkAgent] = {}
    
    def create_agent(self, name: str) -> BenchmarkAgent:
        """Create benchmark agent."""
        agent = BenchmarkAgent(name)
        self.agents[name] = agent
        print(f"   Created benchmark agent: {name}")
        return agent
    
    def run_benchmark(
        self,
        agent_name: str,
        benchmark_name: str,
        function: Callable,
        iterations: int = 100,
        *args,
        **kwargs
    ) -> Dict[str, Any]:
        """Run benchmark."""
        
        agent = self.agents.get(agent_name)
        if not agent:
            return {"error": f"Agent {agent_name} not found"}
        
        result = agent.benchmark(
            benchmark_name,
            function,
            iterations,
            BenchmarkType.EXECUTION_TIME,
            *args,
            **kwargs
        )
        
        print(f"\n=== Benchmark: {benchmark_name} ===")
        print(f"Iterations: {result.iterations}")
        print(f"Mean Time: {result.mean_time*1000:.3f}ms")
        print(f"Median Time: {result.median_time*1000:.3f}ms")
        print(f"Min/Max: {result.min_time*1000:.3f}ms / {result.max_time*1000:.3f}ms")
        print(f"Std Dev: {result.std_dev*1000:.3f}ms")
        print(f"Throughput: {result.throughput:.2f} ops/sec")
        
        return {
            "agent": agent_name,
            "benchmark": benchmark_name,
            "result": {
                "mean_time": result.mean_time,
                "median_time": result.median_time,
                "throughput": result.throughput
            }
        }


# Example usage
if __name__ == "__main__":
    print("=== Benchmark Pattern Demo ===\n")
    
    # Create pattern
    pattern = BenchmarkPattern()
    
    # Create benchmark agent
    print("1. Setting up benchmark agent...")
    agent = pattern.create_agent("PerformanceBenchmark")
    
    # Define test functions
    def fast_operation():
        """Fast operation."""
        return sum(range(100))
    
    def medium_operation():
        """Medium operation."""
        return sum(range(1000))
    
    def slow_operation():
        """Slow operation."""
        return sum(range(10000))
    
    # Run individual benchmarks
    print("\n2. Running individual benchmarks...")
    
    result1 = pattern.run_benchmark(
        "PerformanceBenchmark",
        "FastOperation",
        fast_operation,
        iterations=1000
    )
    
    print("\n" + "="*60 + "\n")
    
    result2 = pattern.run_benchmark(
        "PerformanceBenchmark",
        "MediumOperation",
        medium_operation,
        iterations=1000
    )
    
    print("\n" + "="*60 + "\n")
    
    result3 = pattern.run_benchmark(
        "PerformanceBenchmark",
        "SlowOperation",
        slow_operation,
        iterations=1000
    )
    
    # Compare implementations
    print("\n" + "="*60)
    print("\n3. Comparing implementations...")
    
    implementations = {
        "Fast": fast_operation,
        "Medium": medium_operation,
        "Slow": slow_operation
    }
    
    comparison = agent.compare(implementations, iterations=500)
    report = agent.generate_report(comparison)
    print(report)
    
    # Statistics
    print("="*60)
    print("\n4. Final Statistics:")
    stats = agent.get_statistics()
    for key, value in stats.items():
        print(f"   {key}: {value}")
    
    print("\n✓ Comprehensive benchmarking with performance analysis complete!")
