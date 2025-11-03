"""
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
    print("=== Partitioning Pattern Demo ===\n")
    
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
    print("\nPartitioning by type:")
    type_partitions = partitioner.partition_by_key(items, "type")
    for p in type_partitions:
        print(f"  {p.id}: {len(p.items)} items")
    
    # Assign partitions to agents
    partitioner.assign_partition(type_partitions[0].id, "agent-1")
    partitioner.assign_partition(type_partitions[1].id, "agent-2")
    
    # Statistics
    print("\n=== Statistics ===")
    stats = partitioner.get_statistics()
    for key, value in stats.items():
        print(f"{key}: {value}")
