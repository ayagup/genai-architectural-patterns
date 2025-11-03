"""
Pattern 171: Monitoring Pattern

Purpose: Track agent performance, health, and metrics in real-time.
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class HealthStatus(Enum):
    """Health status levels."""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"


@dataclass
class Metric:
    """Performance metric."""
    name: str
    value: float
    unit: str
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class HealthCheck:
    """Health check result."""
    component: str
    status: HealthStatus
    message: str
    timestamp: datetime = field(default_factory=datetime.now)


class MonitoringPattern:
    """
    Monitoring - Real-time observability.
    
    Features:
    - Metric collection
    - Health checks
    - Alert thresholds
    - Time-series data
    """
    
    def __init__(self):
        self.metrics: Dict[str, List[Metric]] = {}
        self.health_checks: Dict[str, HealthCheck] = {}
        self.alerts: List[str] = []
        self.thresholds: Dict[str, float] = {}
    
    def record_metric(self, name: str, value: float, unit: str = ""):
        """Record a metric value."""
        metric = Metric(name=name, value=value, unit=unit)
        
        if name not in self.metrics:
            self.metrics[name] = []
        self.metrics[name].append(metric)
        
        # Check threshold
        if name in self.thresholds and value > self.thresholds[name]:
            alert = f"⚠️ {name} exceeded threshold: {value} > {self.thresholds[name]}"
            self.alerts.append(alert)
            print(alert)
    
    def set_threshold(self, metric_name: str, threshold: float):
        """Set alert threshold for metric."""
        self.thresholds[metric_name] = threshold
    
    def check_health(self, component: str) -> HealthStatus:
        """Perform health check."""
        # Simple health check based on recent metrics
        status = HealthStatus.HEALTHY
        message = "All systems operational"
        
        # Check if component has metrics
        if component in self.metrics:
            recent_metrics = self.metrics[component][-5:]
            if recent_metrics:
                avg_value = sum(m.value for m in recent_metrics) / len(recent_metrics)
                
                if avg_value > 0.9:
                    status = HealthStatus.UNHEALTHY
                    message = f"High load: {avg_value:.2f}"
                elif avg_value > 0.7:
                    status = HealthStatus.DEGRADED
                    message = f"Elevated load: {avg_value:.2f}"
        
        health_check = HealthCheck(component, status, message)
        self.health_checks[component] = health_check
        
        return status
    
    def get_metric_stats(self, metric_name: str) -> Dict[str, float]:
        """Get statistics for a metric."""
        if metric_name not in self.metrics:
            return {}
        
        values = [m.value for m in self.metrics[metric_name]]
        return {
            "count": len(values),
            "min": min(values),
            "max": max(values),
            "avg": sum(values) / len(values),
            "latest": values[-1] if values else 0
        }
    
    def get_dashboard(self) -> Dict[str, Any]:
        """Get monitoring dashboard."""
        return {
            "metrics_tracked": len(self.metrics),
            "total_measurements": sum(len(v) for v in self.metrics.values()),
            "health_checks": {k: v.status.value for k, v in self.health_checks.items()},
            "active_alerts": len(self.alerts),
            "recent_alerts": self.alerts[-5:]
        }


if __name__ == "__main__":
    print("=== Monitoring Pattern Demo ===\n")
    
    monitor = MonitoringPattern()
    
    # Set thresholds
    monitor.set_threshold("cpu_usage", 0.8)
    monitor.set_threshold("memory_usage", 0.9)
    
    # Record metrics
    print("Recording metrics...")
    monitor.record_metric("cpu_usage", 0.5, "%")
    monitor.record_metric("cpu_usage", 0.7, "%")
    monitor.record_metric("cpu_usage", 0.85, "%")  # Alert!
    monitor.record_metric("memory_usage", 0.6, "%")
    
    # Health checks
    print("\nHealth checks:")
    for component in ["cpu_usage", "memory_usage"]:
        status = monitor.check_health(component)
        print(f"  {component}: {status.value}")
    
    # Statistics
    print("\n=== CPU Usage Stats ===")
    stats = monitor.get_metric_stats("cpu_usage")
    for key, value in stats.items():
        print(f"{key}: {value:.2f}")
    
    # Dashboard
    print("\n=== Dashboard ===")
    dashboard = monitor.get_dashboard()
    for key, value in dashboard.items():
        print(f"{key}: {value}")
