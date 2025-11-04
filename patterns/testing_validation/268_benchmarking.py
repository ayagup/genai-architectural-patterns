"""
Pattern 268: Benchmarking Pattern with LangChain/LangGraph

Purpose: Performance measurement and comparison with statistical analysis.
Provides intelligent benchmark orchestration with LLM-powered performance insights.
"""

from typing import Dict, Any, List, Optional, Callable, TypedDict
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import time
import statistics
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END
import json


class BenchmarkType(Enum):
    """Types of benchmarks."""
    EXECUTION_TIME = "execution_time"
    THROUGHPUT = "throughput"
    LATENCY = "latency"
    RESOURCE = "resource"
    COMPARISON = "comparison"
    STRESS = "stress"


class PerformanceLevel(Enum):
    """Performance classification."""
    EXCELLENT = "excellent"
    GOOD = "good"
    ACCEPTABLE = "acceptable"
    POOR = "poor"
    CRITICAL = "critical"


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
    percentile_95: float
    percentile_99: float
    performance_level: PerformanceLevel
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class BenchmarkInsights:
    """LLM-generated benchmark insights."""
    performance_assessment: str
    bottlenecks: List[str]
    recommendations: List[str]
    comparison_summary: str


class BenchmarkState(TypedDict):
    """State for benchmark workflow."""
    benchmark_name: str
    function: Optional[Callable]
    iterations: int
    benchmark_type: BenchmarkType
    execution_times: List[float]
    mean_time: float
    median_time: float
    std_dev: float
    throughput: float
    percentile_95: float
    percentile_99: float
    performance_level: PerformanceLevel
    outliers: List[float]
    insights: Optional[BenchmarkInsights]
    comparison_data: Dict[str, Any]


class IntelligentBenchmark:
    """
    Intelligent Benchmark with LangGraph workflow integration.
    
    Features:
    - Execution time measurement
    - Statistical analysis
    - Outlier detection
    - Percentile calculation
    - LLM-powered insights
    - Performance comparison
    - Bottleneck identification
    - Optimization recommendations
    """
    
    def __init__(self, name: str, model_name: str = "gpt-4", temperature: float = 0.5):
        self.name = name
        self.llm = ChatOpenAI(model=model_name, temperature=temperature)
        
        # Results storage
        self.results: Dict[str, BenchmarkResult] = {}
        
        # Build workflow
        self.workflow = self._build_workflow()
        
        # Statistics
        self.stats = {
            "total_benchmarks": 0,
            "benchmark_types": {t.value: 0 for t in BenchmarkType},
            "total_iterations": 0,
            "avg_execution_time": 0.0
        }
    
    def _build_workflow(self) -> StateGraph:
        """Build LangGraph workflow."""
        workflow = StateGraph(BenchmarkState)
        
        workflow.add_node("initialize_benchmark", self._initialize_benchmark_node)
        workflow.add_node("run_iterations", self._run_iterations_node)
        workflow.add_node("analyze_statistics", self._analyze_statistics_node)
        workflow.add_node("detect_outliers", self._detect_outliers_node)
        workflow.add_node("generate_comparison", self._generate_comparison_node)
        
        workflow.set_entry_point("initialize_benchmark")
        workflow.add_edge("initialize_benchmark", "run_iterations")
        workflow.add_edge("run_iterations", "analyze_statistics")
        workflow.add_edge("analyze_statistics", "detect_outliers")
        workflow.add_edge("detect_outliers", "generate_comparison")
        workflow.add_edge("generate_comparison", END)
        
        return workflow.compile()
    
    def _initialize_benchmark_node(self, state: BenchmarkState) -> BenchmarkState:
        """Initialize benchmark state."""
        state["execution_times"] = []
        state["outliers"] = []
        state["comparison_data"] = {}
        return state
    
    def _run_iterations_node(self, state: BenchmarkState) -> BenchmarkState:
        """Run benchmark iterations."""
        function = state["function"]
        iterations = state["iterations"]
        
        if not function:
            return state
        
        times: List[float] = []
        
        # Warm-up run
        try:
            function()
        except:
            pass
        
        # Benchmark iterations
        for _ in range(iterations):
            start = time.perf_counter()
            try:
                function()
            except:
                pass
            end = time.perf_counter()
            times.append(end - start)
        
        state["execution_times"] = times
        return state
    
    def _analyze_statistics_node(self, state: BenchmarkState) -> BenchmarkState:
        """Analyze benchmark statistics."""
        times = state["execution_times"]
        
        if not times:
            state["mean_time"] = 0.0
            state["median_time"] = 0.0
            state["std_dev"] = 0.0
            state["throughput"] = 0.0
            state["percentile_95"] = 0.0
            state["percentile_99"] = 0.0
            state["performance_level"] = PerformanceLevel.CRITICAL
            return state
        
        # Calculate statistics
        state["mean_time"] = statistics.mean(times)
        state["median_time"] = statistics.median(times)
        state["std_dev"] = statistics.stdev(times) if len(times) > 1 else 0.0
        state["throughput"] = 1.0 / state["mean_time"] if state["mean_time"] > 0 else 0.0
        
        # Calculate percentiles
        sorted_times = sorted(times)
        p95_idx = int(len(sorted_times) * 0.95)
        p99_idx = int(len(sorted_times) * 0.99)
        state["percentile_95"] = sorted_times[min(p95_idx, len(sorted_times) - 1)]
        state["percentile_99"] = sorted_times[min(p99_idx, len(sorted_times) - 1)]
        
        # Classify performance
        mean_ms = state["mean_time"] * 1000
        if mean_ms < 10:
            state["performance_level"] = PerformanceLevel.EXCELLENT
        elif mean_ms < 50:
            state["performance_level"] = PerformanceLevel.GOOD
        elif mean_ms < 200:
            state["performance_level"] = PerformanceLevel.ACCEPTABLE
        elif mean_ms < 1000:
            state["performance_level"] = PerformanceLevel.POOR
        else:
            state["performance_level"] = PerformanceLevel.CRITICAL
        
        return state
    
    def _detect_outliers_node(self, state: BenchmarkState) -> BenchmarkState:
        """Detect outlier measurements."""
        times = state["execution_times"]
        
        if not times or len(times) < 3:
            return state
        
        mean = state["mean_time"]
        std_dev = state["std_dev"]
        
        # Detect outliers (> 2 standard deviations)
        outliers = []
        for t in times:
            if abs(t - mean) > 2 * std_dev:
                outliers.append(t)
        
        state["outliers"] = outliers
        return state
    
    def _generate_comparison_node(self, state: BenchmarkState) -> BenchmarkState:
        """Generate performance insights using LLM."""
        benchmark_name = state["benchmark_name"]
        mean_time = state["mean_time"]
        std_dev = state["std_dev"]
        throughput = state["throughput"]
        performance_level = state["performance_level"]
        outliers = state["outliers"]
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are an expert in performance analysis and optimization."),
            ("user", """Analyze this benchmark result and provide insights:

Benchmark: {benchmark_name}
Mean Time: {mean_time:.6f}s ({mean_ms:.3f}ms)
Std Dev: {std_dev:.6f}s
Throughput: {throughput:.2f} ops/sec
Performance Level: {performance_level}
Outliers Detected: {outlier_count}

Provide analysis as JSON with:
- performance_assessment: Overall performance evaluation
- bottlenecks: List of potential bottlenecks (2-3 items)
- recommendations: List of optimization recommendations (2-3 items)
- comparison_summary: One-line summary for comparison

Focus on actionable insights.""")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({
            "benchmark_name": benchmark_name,
            "mean_time": mean_time,
            "mean_ms": mean_time * 1000,
            "std_dev": std_dev,
            "throughput": throughput,
            "performance_level": performance_level.value,
            "outlier_count": len(outliers)
        })
        
        try:
            insights_data = json.loads(response.content)
            state["insights"] = BenchmarkInsights(
                performance_assessment=insights_data.get("performance_assessment", "Performance assessed"),
                bottlenecks=insights_data.get("bottlenecks", []),
                recommendations=insights_data.get("recommendations", []),
                comparison_summary=insights_data.get("comparison_summary", "Benchmark completed")
            )
        except:
            state["insights"] = BenchmarkInsights(
                performance_assessment=f"Performance level: {performance_level.value}",
                bottlenecks=["Analysis unavailable"],
                recommendations=["Re-run benchmark with more iterations"],
                comparison_summary="Benchmark completed"
            )
        
        return state
    
    def benchmark(
        self,
        name: str,
        function: Callable,
        iterations: int = 100,
        benchmark_type: BenchmarkType = BenchmarkType.EXECUTION_TIME
    ) -> BenchmarkResult:
        """Run benchmark through workflow."""
        initial_state: BenchmarkState = {
            "benchmark_name": name,
            "function": function,
            "iterations": iterations,
            "benchmark_type": benchmark_type,
            "execution_times": [],
            "mean_time": 0.0,
            "median_time": 0.0,
            "std_dev": 0.0,
            "throughput": 0.0,
            "percentile_95": 0.0,
            "percentile_99": 0.0,
            "performance_level": PerformanceLevel.ACCEPTABLE,
            "outliers": [],
            "insights": None,
            "comparison_data": {}
        }
        
        final_state = self.workflow.invoke(initial_state)
        
        # Create result
        result = BenchmarkResult(
            name=name,
            benchmark_type=benchmark_type,
            iterations=iterations,
            mean_time=final_state["mean_time"],
            median_time=final_state["median_time"],
            min_time=min(final_state["execution_times"]) if final_state["execution_times"] else 0.0,
            max_time=max(final_state["execution_times"]) if final_state["execution_times"] else 0.0,
            std_dev=final_state["std_dev"],
            throughput=final_state["throughput"],
            percentile_95=final_state["percentile_95"],
            percentile_99=final_state["percentile_99"],
            performance_level=final_state["performance_level"]
        )
        
        # Store result
        self.results[name] = result
        
        # Update statistics
        self.stats["total_benchmarks"] += 1
        self.stats["benchmark_types"][benchmark_type.value] += 1
        self.stats["total_iterations"] += iterations
        
        # Update average execution time
        total_time = sum(r.mean_time for r in self.results.values())
        self.stats["avg_execution_time"] = total_time / len(self.results)
        
        return result
    
    def compare(
        self,
        implementations: Dict[str, Callable],
        iterations: int = 100
    ) -> Dict[str, BenchmarkResult]:
        """Compare multiple implementations."""
        comparison: Dict[str, BenchmarkResult] = {}
        
        for name, func in implementations.items():
            result = self.benchmark(name, func, iterations, BenchmarkType.COMPARISON)
            comparison[name] = result
        
        return comparison
    
    def generate_report(self, comparison: Dict[str, BenchmarkResult]) -> str:
        """Generate comparison report."""
        if not comparison:
            return "No benchmarks to compare"
        
        report = "\n=== Benchmark Comparison Report ===\n"
        
        # Find fastest
        fastest = min(comparison.values(), key=lambda r: r.mean_time)
        
        for name, result in sorted(comparison.items(), key=lambda x: x[1].mean_time):
            ratio = result.mean_time / fastest.mean_time if fastest.mean_time > 0 else 1.0
            
            report += f"\n{name}:"
            report += f"\n  Mean Time: {result.mean_time*1000:.3f}ms"
            report += f"\n  Median Time: {result.median_time*1000:.3f}ms"
            report += f"\n  Min/Max: {result.min_time*1000:.3f}ms / {result.max_time*1000:.3f}ms"
            report += f"\n  Std Dev: {result.std_dev*1000:.3f}ms"
            report += f"\n  Throughput: {result.throughput:.2f} ops/sec"
            report += f"\n  95th Percentile: {result.percentile_95*1000:.3f}ms"
            report += f"\n  Performance: {result.performance_level.value.upper()}"
            report += f"\n  Relative: {ratio:.2f}x"
            if name == fastest.name:
                report += " ⚡ FASTEST"
            report += "\n"
        
        return report
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get benchmark statistics."""
        return {
            "name": self.name,
            **self.stats,
            "results_count": len(self.results)
        }


class BenchmarkPattern:
    """
    Comprehensive Benchmark Pattern coordinator with LangChain/LangGraph.
    """
    
    def __init__(self, model_name: str = "gpt-4"):
        self.benchmarks: Dict[str, IntelligentBenchmark] = {}
        self.model_name = model_name
    
    def create_benchmark(self, name: str) -> IntelligentBenchmark:
        """Create a benchmark."""
        benchmark = IntelligentBenchmark(name, model_name=self.model_name)
        self.benchmarks[name] = benchmark
        return benchmark
    
    def run(
        self,
        benchmark_name: str,
        test_name: str,
        function: Callable,
        iterations: int = 100
    ) -> Dict[str, Any]:
        """Run a benchmark."""
        if benchmark_name not in self.benchmarks:
            return {"error": f"Benchmark {benchmark_name} not found"}
        
        benchmark = self.benchmarks[benchmark_name]
        result = benchmark.benchmark(test_name, function, iterations)
        
        return {
            "benchmark": benchmark_name,
            "test": test_name,
            "result": {
                "mean_time": result.mean_time,
                "median_time": result.median_time,
                "throughput": result.throughput,
                "performance_level": result.performance_level.value
            }
        }
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get overall statistics."""
        total_benchmarks = sum(b.stats["total_benchmarks"] for b in self.benchmarks.values())
        total_iterations = sum(b.stats["total_iterations"] for b in self.benchmarks.values())
        
        return {
            "total_benchmark_suites": len(self.benchmarks),
            "total_benchmarks": total_benchmarks,
            "total_iterations": total_iterations
        }


if __name__ == "__main__":
    print("=== Benchmark Pattern with LangChain/LangGraph Demo ===\n")
    
    print("Scenario 1: Simple Performance Comparison")
    print("-" * 50)
    pattern = BenchmarkPattern(model_name="gpt-4")
    
    bench = pattern.create_benchmark("PerformanceSuite")
    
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
    
    print("\nRunning individual benchmarks...")
    
    result1 = pattern.run("PerformanceSuite", "FastOp", fast_operation, iterations=1000)
    print(f"\nFastOp:")
    print(f"  Mean: {result1['result']['mean_time']*1000:.3f}ms")
    print(f"  Throughput: {result1['result']['throughput']:.2f} ops/sec")
    print(f"  Performance: {result1['result']['performance_level']}")
    
    result2 = pattern.run("PerformanceSuite", "MediumOp", medium_operation, iterations=1000)
    print(f"\nMediumOp:")
    print(f"  Mean: {result2['result']['mean_time']*1000:.3f}ms")
    print(f"  Throughput: {result2['result']['throughput']:.2f} ops/sec")
    print(f"  Performance: {result2['result']['performance_level']}")
    
    result3 = pattern.run("PerformanceSuite", "SlowOp", slow_operation, iterations=1000)
    print(f"\nSlowOp:")
    print(f"  Mean: {result3['result']['mean_time']*1000:.3f}ms")
    print(f"  Throughput: {result3['result']['throughput']:.2f} ops/sec")
    print(f"  Performance: {result3['result']['performance_level']}")
    
    print("\n" + "=" * 50)
    print("\nScenario 2: Implementation Comparison")
    print("-" * 50)
    
    # Compare implementations
    implementations = {
        "Fast": fast_operation,
        "Medium": medium_operation,
        "Slow": slow_operation
    }
    
    print("\nComparing implementations...")
    comparison = bench.compare(implementations, iterations=500)
    report = bench.generate_report(comparison)
    print(report)
    
    print("=" * 50)
    print("\nScenario 3: List Processing Comparison")
    print("-" * 50)
    
    list_bench = pattern.create_benchmark("ListProcessing")
    
    # Different list processing approaches
    test_list = list(range(1000))
    
    def list_comprehension():
        return [x * 2 for x in test_list]
    
    def map_function():
        return list(map(lambda x: x * 2, test_list))
    
    def for_loop():
        result = []
        for x in test_list:
            result.append(x * 2)
        return result
    
    print("\nBenchmarking list processing approaches...")
    
    list_implementations = {
        "ListComprehension": list_comprehension,
        "MapFunction": map_function,
        "ForLoop": for_loop
    }
    
    list_comparison = list_bench.compare(list_implementations, iterations=500)
    list_report = list_bench.generate_report(list_comparison)
    print(list_report)
    
    print("=" * 50)
    print("\nScenario 4: String Operations Benchmark")
    print("-" * 50)
    
    string_bench = pattern.create_benchmark("StringOperations")
    
    test_strings = ["test" + str(i) for i in range(100)]
    
    def string_join():
        return "".join(test_strings)
    
    def string_concat():
        result = ""
        for s in test_strings:
            result += s
        return result
    
    print("\nBenchmarking string operations...")
    
    string_implementations = {
        "Join": string_join,
        "Concatenation": string_concat
    }
    
    string_comparison = string_bench.compare(string_implementations, iterations=500)
    string_report = string_bench.generate_report(string_comparison)
    print(string_report)
    
    print("=" * 50)
    print("\nStatistics")
    print("-" * 50)
    
    overall_stats = pattern.get_statistics()
    print(f"\nOverall Statistics:")
    print(f"  Total Benchmark Suites: {overall_stats['total_benchmark_suites']}")
    print(f"  Total Benchmarks Run: {overall_stats['total_benchmarks']}")
    print(f"  Total Iterations: {overall_stats['total_iterations']}")
    
    print(f"\nPerformance Suite Statistics:")
    perf_stats = bench.get_statistics()
    for key, value in perf_stats.items():
        print(f"  {key}: {value}")
    
    print("\n" + "=" * 50)
    print("Benchmark pattern demonstration complete!")
    print("=" * 50)
