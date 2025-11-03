"""
Batch implementation script for Scaling Patterns (166-170)
"""

patterns = {
    "166_agent_lifecycle_management.py": '''"""
Pattern 166: Agent Lifecycle Management Pattern

Purpose: Manage complete lifecycle of agents from creation to termination.
States: Created → Initialized → Active → Suspended → Terminated
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from langchain_openai import ChatOpenAI


class LifecycleState(Enum):
    """Agent lifecycle states."""
    CREATED = "created"
    INITIALIZED = "initialized"
    ACTIVE = "active"
    SUSPENDED = "suspended"
    TERMINATED = "terminated"


@dataclass
class LifecycleEvent:
    """Event in agent lifecycle."""
    from_state: LifecycleState
    to_state: LifecycleState
    reason: str
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class ManagedAgent:
    """Agent with lifecycle management."""
    id: str
    name: str
    state: LifecycleState = LifecycleState.CREATED
    created_at: datetime = field(default_factory=datetime.now)
    events: List[LifecycleEvent] = field(default_factory=list)


class AgentLifecycleManagementPattern:
    """
    Agent Lifecycle Management - Full lifecycle control.
    
    Features:
    - State machine for agent lifecycle
    - Event tracking
    - State transitions with validation
    - Cleanup on termination
    """
    
    def __init__(self):
        self.agents: Dict[str, ManagedAgent] = {}
        self.agent_llms: Dict[str, ChatOpenAI] = {}
    
    def create_agent(self, agent_id: str, name: str) -> bool:
        """Create new agent."""
        if agent_id in self.agents:
            return False
        
        agent = ManagedAgent(id=agent_id, name=name)
        self.agents[agent_id] = agent
        print(f"📦 Created agent: {agent_id}")
        return True
    
    def initialize_agent(self, agent_id: str, model: str = "gpt-4") -> bool:
        """Initialize agent resources."""
        agent = self.agents.get(agent_id)
        if not agent or agent.state != LifecycleState.CREATED:
            return False
        
        self.agent_llms[agent_id] = ChatOpenAI(model=model, temperature=0.7)
        self._transition(agent_id, LifecycleState.INITIALIZED, "Resources allocated")
        print(f"⚙️ Initialized agent: {agent_id}")
        return True
    
    def activate_agent(self, agent_id: str) -> bool:
        """Activate agent for work."""
        agent = self.agents.get(agent_id)
        if not agent or agent.state != LifecycleState.INITIALIZED:
            return False
        
        self._transition(agent_id, LifecycleState.ACTIVE, "Ready for tasks")
        print(f"✅ Activated agent: {agent_id}")
        return True
    
    def suspend_agent(self, agent_id: str, reason: str = "Manual suspension") -> bool:
        """Suspend active agent."""
        agent = self.agents.get(agent_id)
        if not agent or agent.state != LifecycleState.ACTIVE:
            return False
        
        self._transition(agent_id, LifecycleState.SUSPENDED, reason)
        print(f"⏸️ Suspended agent: {agent_id}")
        return True
    
    def resume_agent(self, agent_id: str) -> bool:
        """Resume suspended agent."""
        agent = self.agents.get(agent_id)
        if not agent or agent.state != LifecycleState.SUSPENDED:
            return False
        
        self._transition(agent_id, LifecycleState.ACTIVE, "Resumed")
        print(f"▶️ Resumed agent: {agent_id}")
        return True
    
    def terminate_agent(self, agent_id: str, reason: str = "Normal termination") -> bool:
        """Terminate agent and cleanup."""
        agent = self.agents.get(agent_id)
        if not agent or agent.state == LifecycleState.TERMINATED:
            return False
        
        self._transition(agent_id, LifecycleState.TERMINATED, reason)
        
        # Cleanup resources
        if agent_id in self.agent_llms:
            del self.agent_llms[agent_id]
        
        print(f"🔚 Terminated agent: {agent_id}")
        return True
    
    def _transition(self, agent_id: str, to_state: LifecycleState, reason: str):
        """Internal: Transition agent to new state."""
        agent = self.agents[agent_id]
        event = LifecycleEvent(
            from_state=agent.state,
            to_state=to_state,
            reason=reason
        )
        agent.events.append(event)
        agent.state = to_state
    
    def get_agent_history(self, agent_id: str) -> List[str]:
        """Get lifecycle history of agent."""
        agent = self.agents.get(agent_id)
        if not agent:
            return []
        
        return [
            f"{e.from_state.value} → {e.to_state.value}: {e.reason}"
            for e in agent.events
        ]
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get lifecycle statistics."""
        state_counts = {}
        for state in LifecycleState:
            state_counts[state.value] = sum(
                1 for a in self.agents.values() if a.state == state
            )
        
        return {
            "total_agents": len(self.agents),
            "state_distribution": state_counts
        }


if __name__ == "__main__":
    print("=== Agent Lifecycle Management Pattern Demo ===\\n")
    
    manager = AgentLifecycleManagementPattern()
    
    # Create and manage agent through full lifecycle
    agent_id = "agent-001"
    
    manager.create_agent(agent_id, "TestAgent")
    manager.initialize_agent(agent_id)
    manager.activate_agent(agent_id)
    manager.suspend_agent(agent_id, "Maintenance")
    manager.resume_agent(agent_id)
    manager.terminate_agent(agent_id, "Task completed")
    
    # Show lifecycle history
    print("\\n=== Lifecycle History ===")
    history = manager.get_agent_history(agent_id)
    for entry in history:
        print(f"  {entry}")
    
    # Statistics
    print("\\n=== Statistics ===")
    stats = manager.get_statistics()
    for key, value in stats.items():
        print(f"{key}: {value}")
''',

    "167_resource_allocation.py": '''"""
Pattern 167: Resource Allocation Pattern

Purpose: Allocate and manage computational resources (CPU, memory, tokens) across agents.
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class ResourceQuota:
    """Resource quota for an agent."""
    cpu_cores: float
    memory_gb: float
    max_tokens: int
    priority: int = 1


@dataclass
class ResourceUsage:
    """Current resource usage."""
    cpu_used: float
    memory_used: float
    tokens_used: int
    timestamp: datetime = field(default_factory=datetime.now)


class ResourceAllocationPattern:
    """
    Resource Allocation - Manage agent resources.
    
    Features:
    - Resource quotas per agent
    - Usage tracking
    - Fair allocation algorithms
    - Oversubscription detection
    """
    
    def __init__(self, total_cpu: float = 8.0, total_memory: float = 32.0):
        self.total_cpu = total_cpu
        self.total_memory = total_memory
        self.allocations: Dict[str, ResourceQuota] = {}
        self.usage: Dict[str, ResourceUsage] = {}
    
    def allocate_resources(self, agent_id: str, quota: ResourceQuota) -> bool:
        """Allocate resources to agent."""
        # Check if resources available
        allocated_cpu = sum(q.cpu_cores for q in self.allocations.values())
        allocated_memory = sum(q.memory_gb for q in self.allocations.values())
        
        if (allocated_cpu + quota.cpu_cores > self.total_cpu or
            allocated_memory + quota.memory_gb > self.total_memory):
            print(f"❌ Insufficient resources for {agent_id}")
            return False
        
        self.allocations[agent_id] = quota
        self.usage[agent_id] = ResourceUsage(0.0, 0.0, 0)
        print(f"✅ Allocated resources to {agent_id}: {quota.cpu_cores} CPU, {quota.memory_gb}GB RAM")
        return True
    
    def deallocate_resources(self, agent_id: str) -> bool:
        """Free agent resources."""
        if agent_id in self.allocations:
            del self.allocations[agent_id]
            del self.usage[agent_id]
            print(f"🔓 Freed resources for {agent_id}")
            return True
        return False
    
    def record_usage(self, agent_id: str, cpu: float, memory: float, tokens: int):
        """Record resource usage."""
        if agent_id in self.usage:
            self.usage[agent_id] = ResourceUsage(cpu, memory, tokens)
    
    def check_quota_exceeded(self, agent_id: str) -> Dict[str, bool]:
        """Check if agent exceeded quota."""
        quota = self.allocations.get(agent_id)
        usage = self.usage.get(agent_id)
        
        if not quota or not usage:
            return {}
        
        return {
            "cpu": usage.cpu_used > quota.cpu_cores,
            "memory": usage.memory_used > quota.memory_gb,
            "tokens": usage.tokens_used > quota.max_tokens
        }
    
    def get_resource_summary(self) -> Dict[str, Any]:
        """Get resource allocation summary."""
        allocated_cpu = sum(q.cpu_cores for q in self.allocations.values())
        allocated_memory = sum(q.memory_gb for q in self.allocations.values())
        
        return {
            "total_cpu": self.total_cpu,
            "allocated_cpu": allocated_cpu,
            "available_cpu": self.total_cpu - allocated_cpu,
            "total_memory": self.total_memory,
            "allocated_memory": allocated_memory,
            "available_memory": self.total_memory - allocated_memory,
            "agents": len(self.allocations)
        }


if __name__ == "__main__":
    print("=== Resource Allocation Pattern Demo ===\\n")
    
    allocator = ResourceAllocationPattern(total_cpu=8.0, total_memory=32.0)
    
    # Allocate to agents
    allocator.allocate_resources("agent-1", ResourceQuota(2.0, 8.0, 10000, priority=1))
    allocator.allocate_resources("agent-2", ResourceQuota(1.0, 4.0, 5000, priority=2))
    allocator.allocate_resources("agent-3", ResourceQuota(6.0, 25.0, 20000, priority=1))
    
    # Record usage
    allocator.record_usage("agent-1", 1.8, 7.0, 3000)
    allocator.record_usage("agent-2", 1.2, 4.5, 6000)  # Over quota!
    
    # Check quotas
    print("\\n=== Quota Status ===")
    for agent_id in ["agent-1", "agent-2"]:
        exceeded = allocator.check_quota_exceeded(agent_id)
        print(f"{agent_id}: {exceeded}")
    
    # Summary
    print("\\n=== Resource Summary ===")
    summary = allocator.get_resource_summary()
    for key, value in summary.items():
        print(f"{key}: {value}")
''',

    "168_load_distribution.py": '''"""
Pattern 168: Load Distribution Pattern

Purpose: Distribute workload evenly across available agents.
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate


@dataclass
class WorkItem:
    """Unit of work to distribute."""
    id: str
    data: str
    weight: float = 1.0


class LoadDistributionPattern:
    """
    Load Distribution - Balanced workload distribution.
    
    Strategies:
    - Round robin
    - Weighted distribution
    - Least loaded
    - Random
    """
    
    def __init__(self, model: str = "gpt-4"):
        self.agents: Dict[str, ChatOpenAI] = {}
        self.loads: Dict[str, float] = {}
        self.assignments: Dict[str, List[str]] = {}
        self.last_robin = -1
    
    def add_agent(self, agent_id: str):
        """Add agent to pool."""
        self.agents[agent_id] = ChatOpenAI(model="gpt-4", temperature=0.7)
        self.loads[agent_id] = 0.0
        self.assignments[agent_id] = []
    
    def distribute_round_robin(self, work_items: List[WorkItem]) -> Dict[str, List[WorkItem]]:
        """Distribute using round robin."""
        distribution = {aid: [] for aid in self.agents.keys()}
        agent_ids = list(self.agents.keys())
        
        for i, item in enumerate(work_items):
            agent_id = agent_ids[i % len(agent_ids)]
            distribution[agent_id].append(item)
            self.loads[agent_id] += item.weight
        
        return distribution
    
    def distribute_least_loaded(self, work_items: List[WorkItem]) -> Dict[str, List[WorkItem]]:
        """Distribute to least loaded agent."""
        distribution = {aid: [] for aid in self.agents.keys()}
        
        for item in work_items:
            # Find least loaded
            agent_id = min(self.loads.keys(), key=lambda k: self.loads[k])
            distribution[agent_id].append(item)
            self.loads[agent_id] += item.weight
        
        return distribution
    
    def distribute_weighted(self, work_items: List[WorkItem], 
                          weights: Dict[str, float]) -> Dict[str, List[WorkItem]]:
        """Distribute based on agent capacity weights."""
        distribution = {aid: [] for aid in self.agents.keys()}
        total_weight = sum(weights.values())
        
        # Calculate target load for each agent
        targets = {aid: (weights.get(aid, 1.0) / total_weight) * len(work_items)
                  for aid in self.agents.keys()}
        
        # Assign items to reach targets
        for item in work_items:
            # Find agent furthest below target
            agent_id = max(self.agents.keys(),
                         key=lambda aid: targets[aid] - len(distribution[aid]))
            distribution[agent_id].append(item)
        
        return distribution
    
    def get_load_balance_score(self) -> float:
        """Calculate load balance score (0-1, higher is better)."""
        if not self.loads:
            return 1.0
        
        loads = list(self.loads.values())
        avg_load = sum(loads) / len(loads)
        
        if avg_load == 0:
            return 1.0
        
        # Calculate coefficient of variation
        variance = sum((l - avg_load) ** 2 for l in loads) / len(loads)
        std_dev = variance ** 0.5
        cv = std_dev / avg_load if avg_load > 0 else 0
        
        # Convert to 0-1 score (lower CV = better balance)
        return max(0.0, 1.0 - cv)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get distribution statistics."""
        return {
            "agents": len(self.agents),
            "total_load": sum(self.loads.values()),
            "loads": dict(self.loads),
            "balance_score": self.get_load_balance_score()
        }


if __name__ == "__main__":
    print("=== Load Distribution Pattern Demo ===\\n")
    
    distributor = LoadDistributionPattern()
    
    # Add agents
    for i in range(3):
        distributor.add_agent(f"agent-{i}")
    
    # Create work items
    items = [WorkItem(f"task-{i}", f"Process {i}", weight=1.0 + i*0.5) 
            for i in range(10)]
    
    # Distribute with round robin
    print("Round Robin Distribution:")
    distribution = distributor.distribute_round_robin(items)
    for agent_id, agent_items in distribution.items():
        print(f"  {agent_id}: {len(agent_items)} items")
    
    # Reset loads
    for aid in distributor.loads:
        distributor.loads[aid] = 0.0
    
    # Distribute with least loaded
    print("\\nLeast Loaded Distribution:")
    distribution = distributor.distribute_least_loaded(items)
    for agent_id, agent_items in distribution.items():
        print(f"  {agent_id}: {len(agent_items)} items")
    
    # Statistics
    print("\\n=== Statistics ===")
    stats = distributor.get_statistics()
    print(f"Balance score: {stats['balance_score']:.2f}")
    print(f"Total load: {stats['total_load']:.1f}")
''',

    "169_sharding.py": '''"""
Pattern 169: Sharding Pattern

Purpose: Partition data/tasks across agents based on shard keys.
Similar to database sharding for horizontal partitioning.
"""

from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass
import hashlib


@dataclass
class Shard:
    """Data shard."""
    id: int
    agent_id: str
    key_range: tuple
    data: List[Any]


class ShardingPattern:
    """
    Sharding - Data partitioning across agents.
    
    Strategies:
    - Hash-based sharding
    - Range-based sharding
    - Consistent hashing
    """
    
    def __init__(self, num_shards: int = 4):
        self.num_shards = num_shards
        self.shards: Dict[int, Shard] = {}
        self.agents: Dict[str, str] = {}  # shard_id -> agent_id
        
        # Initialize shards
        for i in range(num_shards):
            agent_id = f"agent-shard-{i}"
            self.shards[i] = Shard(
                id=i,
                agent_id=agent_id,
                key_range=(i * 100, (i + 1) * 100),
                data=[]
            )
            self.agents[agent_id] = str(i)
    
    def hash_shard(self, key: str) -> int:
        """Hash-based sharding."""
        hash_value = int(hashlib.md5(key.encode()).hexdigest(), 16)
        return hash_value % self.num_shards
    
    def range_shard(self, key: int) -> int:
        """Range-based sharding."""
        return min(key // 100, self.num_shards - 1)
    
    def insert(self, key: str, value: Any, strategy: str = "hash"):
        """Insert data into appropriate shard."""
        if strategy == "hash":
            shard_id = self.hash_shard(key)
        elif strategy == "range":
            shard_id = self.range_shard(int(key))
        else:
            shard_id = 0
        
        self.shards[shard_id].data.append((key, value))
    
    def query(self, key: str, strategy: str = "hash") -> Optional[Any]:
        """Query data from appropriate shard."""
        if strategy == "hash":
            shard_id = self.hash_shard(key)
        elif strategy == "range":
            shard_id = self.range_shard(int(key))
        else:
            shard_id = 0
        
        shard = self.shards[shard_id]
        for k, v in shard.data:
            if k == key:
                return v
        return None
    
    def rebalance_shards(self):
        """Rebalance data across shards."""
        # Collect all data
        all_data = []
        for shard in self.shards.values():
            all_data.extend(shard.data)
            shard.data.clear()
        
        # Redistribute
        for key, value in all_data:
            self.insert(key, value)
    
    def get_shard_stats(self) -> Dict[str, Any]:
        """Get sharding statistics."""
        return {
            "num_shards": self.num_shards,
            "shard_sizes": {s.id: len(s.data) for s in self.shards.values()},
            "total_items": sum(len(s.data) for s in self.shards.values()),
            "balance": self._calculate_balance()
        }
    
    def _calculate_balance(self) -> float:
        """Calculate balance score."""
        sizes = [len(s.data) for s in self.shards.values()]
        if not sizes or max(sizes) == 0:
            return 1.0
        return min(sizes) / max(sizes)


if __name__ == "__main__":
    print("=== Sharding Pattern Demo ===\\n")
    
    sharding = ShardingPattern(num_shards=4)
    
    # Insert data with hash sharding
    print("Inserting data with hash sharding...")
    for i in range(20):
        key = f"user_{i}"
        sharding.insert(key, {"id": i, "name": f"User {i}"})
    
    # Query
    print("\\nQuerying user_5:")
    result = sharding.query("user_5")
    print(f"  Result: {result}")
    
    # Statistics
    print("\\n=== Shard Statistics ===")
    stats = sharding.get_shard_stats()
    for key, value in stats.items():
        print(f"{key}: {value}")
''',

    "170_partitioning.py": '''"""
Pattern 170: Partitioning Pattern

Purpose: Divide tasks/data into logical partitions for parallel processing.
Different from sharding - partitions can be dynamic and application-specific.
"""

from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, field
from enum import Enum


class PartitionStrategy(Enum):
    """Partitioning strategies."""
    BY_SIZE = "by_size"
    BY_KEY = "by_key"
    BY_TYPE = "by_type"
    BY_PRIORITY = "by_priority"


@dataclass
class Partition:
    """Logical partition of data/tasks."""
    id: str
    strategy: PartitionStrategy
    criteria: Any
    items: List[Any] = field(default_factory=list)


class PartitioningPattern:
    """
    Partitioning - Logical data/task division.
    
    Features:
    - Multiple partitioning strategies
    - Dynamic repartitioning
    - Partition assignment to agents
    - Statistics tracking
    """
    
    def __init__(self):
        self.partitions: Dict[str, Partition] = {}
        self.assignments: Dict[str, str] = {}  # partition_id -> agent_id
    
    def partition_by_size(self, items: List[Any], partition_size: int) -> List[Partition]:
        """Partition by fixed size."""
        partitions = []
        for i in range(0, len(items), partition_size):
            partition_id = f"size_partition_{len(partitions)}"
            partition = Partition(
                id=partition_id,
                strategy=PartitionStrategy.BY_SIZE,
                criteria=partition_size,
                items=items[i:i+partition_size]
            )
            partitions.append(partition)
            self.partitions[partition_id] = partition
        
        return partitions
    
    def partition_by_key(self, items: List[Dict], key: str) -> List[Partition]:
        """Partition by key value."""
        groups: Dict[Any, List[Dict]] = {}
        
        for item in items:
            key_value = item.get(key)
            if key_value not in groups:
                groups[key_value] = []
            groups[key_value].append(item)
        
        partitions = []
        for key_value, group_items in groups.items():
            partition_id = f"key_{key}_{key_value}"
            partition = Partition(
                id=partition_id,
                strategy=PartitionStrategy.BY_KEY,
                criteria=key_value,
                items=group_items
            )
            partitions.append(partition)
            self.partitions[partition_id] = partition
        
        return partitions
    
    def partition_by_predicate(self, items: List[Any], 
                              predicates: Dict[str, Callable]) -> List[Partition]:
        """Partition using custom predicates."""
        partitions = []
        
        for name, predicate in predicates.items():
            matching_items = [item for item in items if predicate(item)]
            partition_id = f"predicate_{name}"
            partition = Partition(
                id=partition_id,
                strategy=PartitionStrategy.BY_TYPE,
                criteria=name,
                items=matching_items
            )
            partitions.append(partition)
            self.partitions[partition_id] = partition
        
        return partitions
    
    def assign_partition(self, partition_id: str, agent_id: str):
        """Assign partition to agent."""
        if partition_id in self.partitions:
            self.assignments[partition_id] = agent_id
    
    def get_agent_workload(self, agent_id: str) -> List[Partition]:
        """Get all partitions assigned to agent."""
        return [
            self.partitions[pid] 
            for pid, aid in self.assignments.items() 
            if aid == agent_id
        ]
    
    def repartition(self, new_partition_count: int):
        """Redistribute items into new number of partitions."""
        # Collect all items
        all_items = []
        for partition in self.partitions.values():
            all_items.extend(partition.items)
        
        # Clear partitions
        self.partitions.clear()
        self.assignments.clear()
        
        # Create new partitions
        items_per_partition = len(all_items) // new_partition_count
        self.partition_by_size(all_items, items_per_partition)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get partitioning statistics."""
        return {
            "num_partitions": len(self.partitions),
            "partition_sizes": {p.id: len(p.items) for p in self.partitions.values()},
            "assigned_partitions": len(self.assignments),
            "total_items": sum(len(p.items) for p in self.partitions.values())
        }


if __name__ == "__main__":
    print("=== Partitioning Pattern Demo ===\\n")
    
    partitioner = PartitioningPattern()
    
    # Sample data
    items = [{"id": i, "type": "A" if i % 2 == 0 else "B", "priority": i % 3} 
            for i in range(20)]
    
    # Partition by size
    print("Partitioning by size (5 items each):")
    size_partitions = partitioner.partition_by_size(items, 5)
    for p in size_partitions:
        print(f"  {p.id}: {len(p.items)} items")
    
    # Clear and partition by key
    partitioner.partitions.clear()
    print("\\nPartitioning by type:")
    type_partitions = partitioner.partition_by_key(items, "type")
    for p in type_partitions:
        print(f"  {p.id}: {len(p.items)} items")
    
    # Assign partitions to agents
    partitioner.assign_partition(type_partitions[0].id, "agent-1")
    partitioner.assign_partition(type_partitions[1].id, "agent-2")
    
    # Statistics
    print("\\n=== Statistics ===")
    stats = partitioner.get_statistics()
    for key, value in stats.items():
        print(f"{key}: {value}")
'''
}

# Write files
import os

for filename, content in patterns.items():
    filepath = os.path.join("patterns", "scaling", filename)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"✅ Created: {filepath}")

print(f"\n✅ Successfully created {len(patterns)} pattern implementations!")
print("✅ Scaling Patterns (161-170) COMPLETE!")
