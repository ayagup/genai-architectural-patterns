"""
Pattern 63: Working Memory Pattern

Agents maintain temporary, limited-capacity memory for current task execution.
Similar to human working memory: holds active information needed right now.
"""

from typing import Dict, Any, List, Optional, Deque
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from collections import deque
from enum import Enum
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI


class ItemPriority(Enum):
    """Priority level for working memory items."""
    CRITICAL = 3
    HIGH = 2
    NORMAL = 1
    LOW = 0


@dataclass
class WorkingMemoryItem:
    """Item in working memory."""
    item_id: str
    content: Any
    priority: ItemPriority
    created_at: datetime = field(default_factory=datetime.now)
    last_accessed: datetime = field(default_factory=datetime.now)
    access_count: int = 0
    ttl: Optional[timedelta] = None  # Time to live
    context: Dict[str, Any] = field(default_factory=dict)


@dataclass
class MemoryOperation:
    """Record of memory operation."""
    operation_type: str  # "store", "retrieve", "update", "evict"
    item_id: str
    timestamp: datetime = field(default_factory=datetime.now)
    success: bool = True


class WorkingMemory:
    """
    Limited-capacity working memory with eviction policies.
    """
    
    def __init__(self, capacity: int = 7):  # Miller's law: 7±2 items
        self.capacity = capacity
        self.items: Dict[str, WorkingMemoryItem] = {}
        self.access_queue: Deque[str] = deque()  # For LRU eviction
        self.operations: List[MemoryOperation] = []
    
    def store(self, item: WorkingMemoryItem) -> bool:
        """Store item in working memory."""
        # Check if we need to evict
        if len(self.items) >= self.capacity and item.item_id not in self.items:
            self._evict()
        
        # Store item
        self.items[item.item_id] = item
        
        # Update access queue
        if item.item_id in self.access_queue:
            self.access_queue.remove(item.item_id)
        self.access_queue.append(item.item_id)
        
        # Record operation
        self.operations.append(MemoryOperation("store", item.item_id))
        
        return True
    
    def retrieve(self, item_id: str) -> Optional[WorkingMemoryItem]:
        """Retrieve item from working memory."""
        if item_id not in self.items:
            self.operations.append(MemoryOperation("retrieve", item_id, success=False))
            return None
        
        item = self.items[item_id]
        
        # Check TTL
        if item.ttl and datetime.now() - item.created_at > item.ttl:
            self._remove(item_id)
            return None
        
        # Update access metadata
        item.last_accessed = datetime.now()
        item.access_count += 1
        
        # Update LRU queue
        if item_id in self.access_queue:
            self.access_queue.remove(item_id)
        self.access_queue.append(item_id)
        
        # Record operation
        self.operations.append(MemoryOperation("retrieve", item_id))
        
        return item
    
    def update(self, item_id: str, new_content: Any) -> bool:
        """Update item in working memory."""
        if item_id not in self.items:
            return False
        
        self.items[item_id].content = new_content
        self.items[item_id].last_accessed = datetime.now()
        
        self.operations.append(MemoryOperation("update", item_id))
        
        return True
    
    def _evict(self):
        """Evict item based on priority and recency."""
        if not self.items:
            return
        
        # Find lowest priority, least recently used item
        candidates = []
        for item_id in list(self.access_queue):
            if item_id in self.items:
                item = self.items[item_id]
                # Score: lower is better for eviction
                score = item.priority.value * 100 + item.access_count
                candidates.append((score, item_id))
        
        if candidates:
            candidates.sort()
            item_id_to_evict = candidates[0][1]
            self._remove(item_id_to_evict)
    
    def _remove(self, item_id: str):
        """Remove item from working memory."""
        if item_id in self.items:
            del self.items[item_id]
        if item_id in self.access_queue:
            self.access_queue.remove(item_id)
        
        self.operations.append(MemoryOperation("evict", item_id))
    
    def get_all(self) -> List[WorkingMemoryItem]:
        """Get all items in working memory."""
        return list(self.items.values())
    
    def clear(self):
        """Clear all working memory."""
        self.items.clear()
        self.access_queue.clear()
    
    def is_full(self) -> bool:
        """Check if working memory is at capacity."""
        return len(self.items) >= self.capacity


class WorkingMemoryAgent:
    """Agent with working memory for current task execution."""
    
    def __init__(self, name: str, memory_capacity: int = 7, model_name: str = "gpt-4"):
        self.name = name
        self.llm = ChatOpenAI(model=model_name, temperature=0.7)
        self.working_memory = WorkingMemory(capacity=memory_capacity)
        self.task_context: Dict[str, Any] = {}
    
    def start_task(self, task_name: str, task_data: Dict[str, Any]):
        """Start new task, initializing working memory."""
        self.task_context = {"task": task_name, "data": task_data}
        
        # Store task info in working memory
        task_item = WorkingMemoryItem(
            "current_task",
            task_name,
            ItemPriority.CRITICAL,
            context=task_data
        )
        self.working_memory.store(task_item)
        
        print(f"   🎯 {self.name} started task: {task_name}")
    
    def remember(self, key: str, value: Any, priority: ItemPriority = ItemPriority.NORMAL,
                 ttl: Optional[timedelta] = None):
        """Store information in working memory."""
        item = WorkingMemoryItem(key, value, priority, ttl=ttl)
        self.working_memory.store(item)
        print(f"   💭 {self.name} remembered: {key} (priority: {priority.name})")
    
    def recall(self, key: str) -> Optional[Any]:
        """Recall information from working memory."""
        item = self.working_memory.retrieve(key)
        if item:
            print(f"   ✓ {self.name} recalled: {key}")
            return item.content
        else:
            print(f"   ✗ {self.name} couldn't recall: {key}")
            return None
    
    def process_with_context(self, query: str) -> str:
        """Process query using working memory context."""
        # Get all working memory items
        items = self.working_memory.get_all()
        
        context_text = "\n".join([
            f"- {item.item_id}: {item.content} (priority: {item.priority.name}, accessed: {item.access_count})"
            for item in sorted(items, key=lambda x: x.priority.value, reverse=True)
        ])
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", f"You are {self.name} working on a task. "
                      f"Use your working memory to inform your response."),
            ("human", f"Current working memory:\n{context_text}\n\n"
                     f"Current task: {self.task_context.get('task', 'None')}\n\n"
                     f"Query: {query}\n\n"
                     f"Respond based on your working memory context. Be brief (2-3 sentences).")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({})
        
        return str(response.content)[:300]
    
    def get_memory_status(self) -> Dict[str, Any]:
        """Get current working memory status."""
        items = self.working_memory.get_all()
        
        return {
            "capacity": self.working_memory.capacity,
            "used": len(items),
            "available": self.working_memory.capacity - len(items),
            "is_full": self.working_memory.is_full(),
            "items": [
                {
                    "id": item.item_id,
                    "priority": item.priority.name,
                    "access_count": item.access_count
                }
                for item in sorted(items, key=lambda x: x.priority.value, reverse=True)
            ]
        }


class WorkingMemoryPattern:
    """
    Working Memory Pattern - Temporary task-focused memory.
    
    Agents maintain limited-capacity memory for current task execution,
    with automatic eviction based on priority and recency.
    """
    
    def __init__(self):
        self.agents: Dict[str, WorkingMemoryAgent] = {}
    
    def register_agent(self, agent: WorkingMemoryAgent):
        """Register agent with working memory."""
        self.agents[agent.name] = agent
    
    def run(self, scenario: str) -> Dict[str, Any]:
        """Execute working memory pattern."""
        total_items = sum(len(agent.working_memory.items) for agent in self.agents.values())
        total_operations = sum(len(agent.working_memory.operations) for agent in self.agents.values())
        
        return {
            "pattern": "WorkingMemory",
            "scenario": scenario,
            "total_agents": len(self.agents),
            "total_items_in_memory": total_items,
            "total_operations": total_operations
        }


# Example usage
if __name__ == "__main__":
    print("=== Working Memory Pattern Demo ===\n")
    
    # Create pattern
    pattern = WorkingMemoryPattern()
    
    # Create agent with limited working memory
    print("1. Creating agent with working memory (capacity: 5)...")
    agent = WorkingMemoryAgent("Worker", memory_capacity=5)
    pattern.register_agent(agent)
    
    # Start a task
    print("\n2. Starting task...")
    agent.start_task("Data Analysis", {"dataset": "sales_2024", "goal": "find trends"})
    
    # Store items in working memory
    print("\n3. Storing information in working memory...")
    agent.remember("total_records", 10000, ItemPriority.HIGH)
    agent.remember("date_range", "2024-01-01 to 2024-12-31", ItemPriority.NORMAL)
    agent.remember("primary_metric", "revenue", ItemPriority.HIGH)
    agent.remember("secondary_metric", "customer_count", ItemPriority.NORMAL)
    
    # Check memory status
    print("\n4. Working memory status:")
    status = agent.get_memory_status()
    print(f"   Capacity: {status['used']}/{status['capacity']}")
    print(f"   Items:")
    for item in status['items']:
        print(f"   - {item['id']} (priority: {item['priority']}, accessed: {item['access_count']}x)")
    
    # Store more items (will trigger eviction)
    print("\n5. Adding more items (triggers eviction)...")
    agent.remember("temp_calculation", 42, ItemPriority.LOW)
    agent.remember("current_filter", "region=North", ItemPriority.NORMAL)
    
    status = agent.get_memory_status()
    print(f"   Memory now: {status['used']}/{status['capacity']}")
    
    # Recall items
    print("\n6. Recalling items from working memory...")
    agent.recall("primary_metric")
    agent.recall("total_records")
    agent.recall("temp_calculation")  # May have been evicted
    
    # Process with context
    print("\n7. Processing queries with working memory context...")
    queries = [
        "What is the main goal of my current task?",
        "What metrics am I tracking?",
        "Summarize what I'm working on"
    ]
    
    for query in queries:
        print(f"\n   Q: {query}")
        response = agent.process_with_context(query)
        print(f"   A: {response}")
    
    # Memory operations statistics
    print("\n8. Memory operation statistics:")
    ops = agent.working_memory.operations
    op_counts = {}
    for op in ops:
        op_counts[op.operation_type] = op_counts.get(op.operation_type, 0) + 1
    
    print(f"   Total operations: {len(ops)}")
    for op_type, count in op_counts.items():
        print(f"   - {op_type}: {count}")
    
    # Summary
    print("\n9. Pattern Summary:")
    summary = pattern.run("Task-focused data analysis")
    print(f"   Total items in memory: {summary['total_items_in_memory']}")
    print(f"   Total operations: {summary['total_operations']}")
    
    print("\n✓ Working memory pattern enabled limited-capacity task execution!")
