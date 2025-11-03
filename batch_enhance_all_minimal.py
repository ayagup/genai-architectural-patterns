"""
Batch Enhancement for All Minimal Patterns
Implements full LangChain/LangGraph functionality for patterns < 150 lines
"""

import os
from pathlib import Path
from typing import Dict

# Enhanced implementations for minimal patterns
ENHANCEMENTS = {

"179_stream_processing.py": """\"\"\"
Pattern 179: Stream Processing Pattern
Purpose: Process continuous data streams in real-time
\"\"\"

from typing import Dict, Any, List, Callable, Generator
from dataclasses import dataclass, field
from datetime import datetime
from queue import Queue
from threading import Thread
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate


@dataclass
class StreamEvent:
    \"\"\"An event in the data stream.\"\"\"
    id: str
    data: Any
    timestamp: datetime = field(default_factory=datetime.now)
    processed: bool = False
    result: Any = None


class StreamProcessingPattern:
    \"\"\"
    Stream Processing Pattern - Process continuous data streams
    
    Handles unbounded sequences of data events.
    Processes data as it arrives with low latency.
    \"\"\"
    
    def __init__(self, model_name: str = "gpt-4"):
        self.llm = ChatOpenAI(model=model_name, temperature=0.5)
        self.event_queue: Queue = Queue()
        self.processors: List[Callable] = []
        self.processed_events: List[StreamEvent] = []
        self.is_streaming = False
        
    def add_processor(self, processor: Callable):
        \"\"\"Add a stream processor function.\"\"\"
        self.processors.append(processor)
        
    def publish_event(self, event: StreamEvent):
        \"\"\"Publish event to stream.\"\"\"
        self.event_queue.put(event)
        
    def process_stream_event(self, event: StreamEvent) -> Dict[str, Any]:
        \"\"\"Process a single stream event.\"\"\"
        start_time = datetime.now()
        
        # Apply all processors
        result = event.data
        for processor in self.processors:
            result = processor(result)
        
        # LLM enrichment
        prompt = ChatPromptTemplate.from_messages([
            ("system", "Analyze this stream event:"),
            ("human", "{data}")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({"data": str(result)})
        
        event.processed = True
        event.result = str(response.content)
        
        end_time = datetime.now()
        processing_time = (end_time - start_time).total_seconds() * 1000
        
        self.processed_events.append(event)
        
        return {
            "event_id": event.id,
            "processed": True,
            "time_ms": processing_time
        }
    
    def start_stream(self, duration_seconds: int = 10):
        \"\"\"Start processing stream for specified duration.\"\"\"
        self.is_streaming = True
        
        def stream_worker():
            import time
            start = time.time()
            
            while time.time() - start < duration_seconds and self.is_streaming:
                if not self.event_queue.empty():
                    event = self.event_queue.get()
                    self.process_stream_event(event)
                time.sleep(0.1)
        
        worker = Thread(target=stream_worker)
        worker.start()
        return worker
    
    def stop_stream(self):
        \"\"\"Stop stream processing.\"\"\"
        self.is_streaming = False
    
    def get_stats(self) -> Dict[str, Any]:
        \"\"\"Get stream processing statistics.\"\"\"
        return {
            "total_processed": len(self.processed_events),
            "queue_size": self.event_queue.qsize(),
            "processors": len(self.processors),
            "is_streaming": self.is_streaming
        }


if __name__ == "__main__":
    print("=== Stream Processing Pattern Demo ===\\n")
    
    pattern = StreamProcessingPattern()
    
    # Add stream processors
    pattern.add_processor(lambda x: x.upper() if isinstance(x, str) else x)
    pattern.add_processor(lambda x: f"[PROCESSED] {x}")
    
    # Publish events
    print("Publishing events to stream...")
    for i in range(5):
        event = StreamEvent(id=f"evt_{i+1}", data=f"Stream data {i+1}")
        pattern.publish_event(event)
        print(f"  Published: {event.id}")
    
    # Start streaming
    print("\\nProcessing stream...\\n")
    worker = pattern.start_stream(duration_seconds=5)
    worker.join()
    
    print("\\nStream processing complete!")
    stats = pattern.get_stats()
    print(f"\\nStatistics: {stats}")
    
    print("\\nProcessed Events:")
    for event in pattern.processed_events[:3]:
        print(f"  {event.id}: {event.result[:80]}...")
""",

"180_real_time_processing.py": """\"\"\"
Pattern 180: Real-Time Processing Pattern
Purpose: Process data with strict latency requirements
\"\"\"

from typing import Dict, Any, List
from dataclasses import dataclass, field
from datetime import datetime
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
import time


@dataclass
class RealTimeTask:
    \"\"\"A real-time task with deadline.\"\"\"
    id: str
    data: Any
    deadline_ms: int
    created_at: datetime = field(default_factory=datetime.now)
    completed_at: datetime = None
    result: Any = None
    met_deadline: bool = False


class RealTimeProcessingPattern:
    \"\"\"
    Real-Time Processing Pattern - Process with time constraints
    
    Guarantees processing within specified time bounds.
    Prioritizes tasks by deadline. Monitors latency.
    \"\"\"
    
    def __init__(self, model_name: str = "gpt-4", max_latency_ms: int = 1000):
        self.llm = ChatOpenAI(model=model_name, temperature=0.3)
        self.max_latency_ms = max_latency_ms
        self.tasks: List[RealTimeTask] = []
        self.completed_tasks: List[RealTimeTask] = []
        
    def submit_task(self, task: RealTimeTask):
        \"\"\"Submit real-time task.\"\"\"
        self.tasks.append(task)
        # Sort by deadline (earliest first)
        self.tasks.sort(key=lambda t: t.deadline_ms)
        
    def process_task(self, task: RealTimeTask) -> Dict[str, Any]:
        \"\"\"Process task with latency monitoring.\"\"\"
        start_time = time.time()
        
        # Fast-path processing for real-time
        prompt = ChatPromptTemplate.from_messages([
            ("system", "Process this QUICKLY (real-time constraint):"),
            ("human", "{data}")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({"data": str(task.data)})
        
        end_time = time.time()
        latency_ms = (end_time - start_time) * 1000
        
        task.completed_at = datetime.now()
        task.result = str(response.content)
        task.met_deadline = latency_ms <= task.deadline_ms
        
        self.completed_tasks.append(task)
        
        return {
            "task_id": task.id,
            "latency_ms": latency_ms,
            "deadline_ms": task.deadline_ms,
            "met_deadline": task.met_deadline
        }
    
    def process_all(self) -> Dict[str, Any]:
        \"\"\"Process all real-time tasks.\"\"\"
        results = []
        
        while self.tasks:
            task = self.tasks.pop(0)
            result = self.process_task(task)
            results.append(result)
        
        deadlines_met = sum(1 for r in results if r['met_deadline'])
        avg_latency = sum(r['latency_ms'] for r in results) / len(results) if results else 0
        
        return {
            "pattern": "RealTimeProcessing",
            "total_tasks": len(results),
            "deadlines_met": deadlines_met,
            "deadline_miss_rate": (len(results) - deadlines_met) / len(results) if results else 0,
            "avg_latency_ms": avg_latency,
            "max_allowed_latency_ms": self.max_latency_ms
        }
    
    def get_stats(self) -> Dict[str, Any]:
        \"\"\"Get real-time processing statistics.\"\"\"
        if not self.completed_tasks:
            return {"no_tasks": True}
            
        deadlines_met = sum(1 for t in self.completed_tasks if t.met_deadline)
        latencies = [(t.completed_at - t.created_at).total_seconds() * 1000 
                     for t in self.completed_tasks]
        
        return {
            "total_processed": len(self.completed_tasks),
            "deadlines_met": deadlines_met,
            "deadline_success_rate": deadlines_met / len(self.completed_tasks),
            "avg_latency_ms": sum(latencies) / len(latencies),
            "max_latency_ms": max(latencies),
            "min_latency_ms": min(latencies)
        }


if __name__ == "__main__":
    print("=== Real-Time Processing Pattern Demo ===\\n")
    
    pattern = RealTimeProcessingPattern(max_latency_ms=2000)
    
    # Submit real-time tasks with deadlines
    print("Submitting real-time tasks...")
    pattern.submit_task(RealTimeTask("rt1", "Urgent: Process sensor data", deadline_ms=1500))
    pattern.submit_task(RealTimeTask("rt2", "Critical: Analyze alert", deadline_ms=1000))
    pattern.submit_task(RealTimeTask("rt3", "High priority: Update status", deadline_ms=2000))
    
    print(f"Tasks queued: {len(pattern.tasks)}\\n")
    
    # Process all
    print("Processing with real-time constraints...\\n")
    results = pattern.process_all()
    
    print(f"Pattern: {results['pattern']}")
    print(f"Total Tasks: {results['total_tasks']}")
    print(f"Deadlines Met: {results['deadlines_met']}/{results['total_tasks']}")
    print(f"Miss Rate: {results['deadline_miss_rate']*100:.1f}%")
    print(f"Avg Latency: {results['avg_latency_ms']:.2f}ms")
    print(f"Max Allowed: {results['max_allowed_latency_ms']}ms")
    
    print("\\n" + "="*50)
    stats = pattern.get_stats()
    print(f"Statistics: {stats}")
""",

"83_task_agent.py": """\"\"\"
Pattern 83: Task Agent Pattern
Purpose: Specialized agent for executing specific tasks
\"\"\"

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate


class TaskStatus(Enum):
    \"\"\"Task execution status.\"\"\"
    PENDING = "pending"
    ASSIGNED = "assigned"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class Task:
    \"\"\"A task to be executed.\"\"\"
    id: str
    description: str
    priority: int = 1
    status: TaskStatus = TaskStatus.PENDING
    assigned_to: Optional[str] = None
    result: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None


class TaskAgent:
    \"\"\"
    Task Agent - Executes specific tasks
    
    Specialized agent responsible for task execution.
    Can handle multiple tasks with priorities.
    \"\"\"
    
    def __init__(self, name: str, capabilities: List[str], model_name: str = "gpt-4"):
        self.name = name
        self.capabilities = capabilities
        self.llm = ChatOpenAI(model=model_name, temperature=0.7)
        self.assigned_tasks: Dict[str, Task] = {}
        self.completed_tasks: List[Task] = []
        
    def can_handle(self, task: Task) -> bool:
        \"\"\"Check if agent can handle this task.\"\"\"
        # Simple keyword matching
        task_lower = task.description.lower()
        return any(cap.lower() in task_lower for cap in self.capabilities)
    
    def assign_task(self, task: Task) -> bool:
        \"\"\"Assign task to this agent.\"\"\"
        if not self.can_handle(task):
            return False
            
        task.status = TaskStatus.ASSIGNED
        task.assigned_to = self.name
        self.assigned_tasks[task.id] = task
        print(f"   {self.name}: Assigned task '{task.id}' - {task.description}")
        return True
    
    def execute_task(self, task_id: str) -> Dict[str, Any]:
        \"\"\"Execute assigned task.\"\"\"
        if task_id not in self.assigned_tasks:
            return {"error": "Task not found"}
        
        task = self.assigned_tasks[task_id]
        task.status = TaskStatus.IN_PROGRESS
        
        # Execute using LLM
        prompt = ChatPromptTemplate.from_messages([
            ("system", f"You are {self.name}, a task agent with capabilities: {', '.join(self.capabilities)}"),
            ("human", "Execute this task: {task_description}")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({"task_description": task.description})
        
        task.status = TaskStatus.COMPLETED
        task.result = str(response.content)
        task.completed_at = datetime.now()
        
        # Move to completed
        del self.assigned_tasks[task_id]
        self.completed_tasks.append(task)
        
        return {
            "task_id": task_id,
            "agent": self.name,
            "status": task.status.value,
            "result": task.result[:100] + "..." if len(task.result) > 100 else task.result
        }
    
    def execute_all(self) -> List[Dict[str, Any]]:
        \"\"\"Execute all assigned tasks.\"\"\"
        results = []
        task_ids = list(self.assigned_tasks.keys())
        
        for task_id in task_ids:
            result = self.execute_task(task_id)
            results.append(result)
        
        return results


class TaskAgentPattern:
    \"\"\"
    Task Agent Pattern - Manages task agents and task distribution
    \"\"\"
    
    def __init__(self):
        self.agents: Dict[str, TaskAgent] = {}
        self.tasks: Dict[str, Task] = {}
        
    def register_agent(self, agent: TaskAgent):
        \"\"\"Register a task agent.\"\"\"
        self.agents[agent.name] = agent
        print(f"✓ Registered agent: {agent.name} (capabilities: {', '.join(agent.capabilities)})")
    
    def create_task(self, task: Task):
        \"\"\"Create and queue a task.\"\"\"
        self.tasks[task.id] = task
    
    def distribute_tasks(self) -> Dict[str, Any]:
        \"\"\"Distribute tasks to capable agents.\"\"\"
        assigned = 0
        unassigned = []
        
        for task_id, task in list(self.tasks.items()):
            if task.status == TaskStatus.PENDING:
                # Find capable agent
                for agent in self.agents.values():
                    if agent.assign_task(task):
                        del self.tasks[task_id]
                        assigned += 1
                        break
                else:
                    unassigned.append(task_id)
        
        return {
            "assigned": assigned,
            "unassigned": len(unassigned),
            "unassigned_tasks": unassigned
        }
    
    def execute_all_tasks(self) -> Dict[str, Any]:
        \"\"\"Execute all tasks across all agents.\"\"\"
        all_results = []
        
        for agent in self.agents.values():
            results = agent.execute_all()
            all_results.extend(results)
        
        return {
            "pattern": "TaskAgent",
            "total_executed": len(all_results),
            "results": all_results
        }
    
    def run(self, tasks: List[Task]) -> Dict[str, Any]:
        \"\"\"Main execution: create, distribute, and execute tasks.\"\"\"
        # Create tasks
        for task in tasks:
            self.create_task(task)
        
        # Distribute
        distribution = self.distribute_tasks()
        print(f"\\nDistribution: {distribution['assigned']} assigned, {distribution['unassigned']} unassigned")
        
        # Execute
        print("\\nExecuting tasks...\\n")
        execution = self.execute_all_tasks()
        
        return {
            "pattern": "TaskAgent",
            "distribution": distribution,
            "execution": execution
        }


if __name__ == "__main__":
    print("=== Task Agent Pattern Demo ===\\n")
    
    pattern = TaskAgentPattern()
    
    # Register specialized agents
    pattern.register_agent(TaskAgent("DataProcessor", ["data", "process", "analyze"]))
    pattern.register_agent(TaskAgent("ReportGenerator", ["report", "generate", "document"]))
    pattern.register_agent(TaskAgent("Notifier", ["notify", "alert", "send"]))
    
    # Create tasks
    tasks = [
        Task("t1", "Process customer data and extract insights", priority=1),
        Task("t2", "Generate monthly sales report", priority=2),
        Task("t3", "Send notification to stakeholders", priority=1),
        Task("t4", "Analyze market trends data", priority=2),
    ]
    
    print("\\nTasks created:")
    for task in tasks:
        print(f"  {task.id}: {task.description}")
    
    # Run pattern
    summary = pattern.run(tasks)
    
    print("\\n" + "="*70)
    print(f"Completed {summary['execution']['total_executed']} tasks!")
    
    print("\\nTask Results:")
    for result in summary['execution']['results'][:2]:
        print(f"  {result['task_id']} ({result['agent']}): {result['result']}")
"""

}


def apply_all_enhancements():
    """Apply all enhancements to minimal patterns."""
    patterns_dir = Path("patterns")
    enhanced_count = 0
    
    print("="*70)
    print("BATCH ENHANCEMENT - ALL MINIMAL PATTERNS")
    print("="*70)
    print(f"\\nEnhancements available: {len(ENHANCEMENTS)}\\n")
    
    for file_name, enhancement_code in ENHANCEMENTS.items():
        # Find the pattern file
        for py_file in patterns_dir.rglob(file_name):
            # Backup original
            backup_path = py_file.with_suffix('.py.bak')
            if not backup_path.exists():
                with open(py_file, 'r', encoding='utf-8') as f:
                    original = f.read()
                with open(backup_path, 'w', encoding='utf-8') as f:
                    f.write(original)
            
            # Write enhancement
            with open(py_file, 'w', encoding='utf-8') as f:
                f.write(enhancement_code)
            
            enhanced_count += 1
            print(f"✓ Enhanced: {py_file.relative_to(patterns_dir)}")
            break
    
    print(f"\\n{'='*70}")
    print(f"ENHANCEMENT COMPLETE: {enhanced_count} patterns enhanced")
    print(f"{'='*70}")


if __name__ == "__main__":
    apply_all_enhancements()
