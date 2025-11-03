"""
Pattern 173: Telemetry Pattern

Purpose: Collect detailed operational data for analysis and optimization.
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from collections import defaultdict


@dataclass
class TelemetryEvent:
    """Telemetry event."""
    event_type: str
    agent_id: str
    properties: Dict[str, Any]
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class Span:
    """Distributed tracing span."""
    span_id: str
    parent_id: Optional[str]
    operation: str
    start_time: datetime
    end_time: Optional[datetime] = None
    tags: Dict[str, Any] = field(default_factory=dict)
    
    def duration_ms(self) -> float:
        """Get span duration in milliseconds."""
        if self.end_time:
            return (self.end_time - self.start_time).total_seconds() * 1000
        return 0.0


class TelemetryPattern:
    """
    Telemetry - Detailed operational data collection.
    
    Features:
    - Event tracking
    - Distributed tracing
    - Custom metrics
    - Aggregation and analysis
    """
    
    def __init__(self):
        self.events: List[TelemetryEvent] = []
        self.spans: Dict[str, Span] = {}
        self.counters: Dict[str, int] = defaultdict(int)
        self.gauges: Dict[str, float] = {}
    
    def track_event(self, event_type: str, agent_id: str, **properties):
        """Track a telemetry event."""
        event = TelemetryEvent(
            event_type=event_type,
            agent_id=agent_id,
            properties=properties
        )
        self.events.append(event)
    
    def start_span(self, span_id: str, operation: str, 
                  parent_id: Optional[str] = None, **tags) -> Span:
        """Start a new tracing span."""
        span = Span(
            span_id=span_id,
            parent_id=parent_id,
            operation=operation,
            start_time=datetime.now(),
            tags=tags
        )
        self.spans[span_id] = span
        return span
    
    def end_span(self, span_id: str):
        """End a tracing span."""
        if span_id in self.spans:
            self.spans[span_id].end_time = datetime.now()
    
    def increment_counter(self, name: str, value: int = 1):
        """Increment a counter."""
        self.counters[name] += value
    
    def set_gauge(self, name: str, value: float):
        """Set a gauge value."""
        self.gauges[name] = value
    
    def query_events(self, event_type: Optional[str] = None,
                    agent_id: Optional[str] = None) -> List[TelemetryEvent]:
        """Query telemetry events."""
        results = self.events
        
        if event_type:
            results = [e for e in results if e.event_type == event_type]
        if agent_id:
            results = [e for e in results if e.agent_id == agent_id]
        
        return results
    
    def get_trace(self, span_id: str) -> List[Span]:
        """Get full trace from span."""
        trace = []
        current_span = self.spans.get(span_id)
        
        while current_span:
            trace.insert(0, current_span)
            if current_span.parent_id:
                current_span = self.spans.get(current_span.parent_id)
            else:
                break
        
        return trace
    
    def get_metrics_summary(self) -> Dict[str, Any]:
        """Get metrics summary."""
        return {
            "events_tracked": len(self.events),
            "spans_created": len(self.spans),
            "counters": dict(self.counters),
            "gauges": dict(self.gauges),
            "event_types": len(set(e.event_type for e in self.events))
        }


if __name__ == "__main__":
    print("=== Telemetry Pattern Demo ===\n")
    
    telemetry = TelemetryPattern()
    
    # Track events
    telemetry.track_event("task_started", "agent-1", task_id="task-1")
    telemetry.track_event("task_completed", "agent-1", task_id="task-1", duration=1.5)
    
    # Distributed tracing
    parent_span = telemetry.start_span("span-1", "process_request", service="api")
    child_span = telemetry.start_span("span-2", "query_db", parent_id="span-1", query="SELECT")
    
    telemetry.end_span("span-2")
    telemetry.end_span("span-1")
    
    # Counters and gauges
    telemetry.increment_counter("requests_processed", 5)
    telemetry.set_gauge("queue_size", 12.5)
    
    # Query
    print("Events for agent-1:")
    events = telemetry.query_events(agent_id="agent-1")
    for event in events:
        print(f"  {event.event_type}: {event.properties}")
    
    # Trace
    print("\nTrace for span-2:")
    trace = telemetry.get_trace("span-2")
    for span in trace:
        print(f"  {span.operation} ({span.duration_ms():.2f}ms)")
    
    # Summary
    print("\n=== Metrics Summary ===")
    summary = telemetry.get_metrics_summary()
    for key, value in summary.items():
        print(f"{key}: {value}")
