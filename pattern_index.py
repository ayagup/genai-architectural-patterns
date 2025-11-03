"""
Pattern Index - Quick reference for all 300 agentic architectural patterns.
"""

PATTERN_INDEX = {
    # Core Agent Patterns (1-10)
    1: {"name": "Single Agent Pattern", "category": "core_agent", "file": "01_single_agent.py"},
    2: {"name": "Multi-Agent System (MAS)", "category": "core_agent", "file": "02_multi_agent_system.py"},
    3: {"name": "Autonomous Agent Pattern", "category": "core_agent", "file": "03_autonomous_agent.py"},
    4: {"name": "Reactive Agent Pattern", "category": "core_agent", "file": "04_reactive_agent.py"},
    5: {"name": "Deliberative Agent Pattern", "category": "core_agent", "file": "05_deliberative_agent.py"},
    6: {"name": "Hybrid Agent Pattern", "category": "core_agent", "file": "06_hybrid_agent.py"},
    7: {"name": "Cognitive Agent Pattern", "category": "core_agent", "file": "07_cognitive_agent.py"},
    8: {"name": "Goal-Oriented Agent Pattern", "category": "core_agent", "file": "08_goal_oriented_agent.py"},
    9: {"name": "Utility-Based Agent Pattern", "category": "core_agent", "file": "09_utility_based_agent.py"},
    10: {"name": "Learning Agent Pattern", "category": "core_agent", "file": "10_learning_agent.py"},
    
    # Communication & Coordination Patterns (11-20)
    11: {"name": "Blackboard Pattern", "category": "communication", "file": "11_blackboard.py"},
    12: {"name": "Contract Net Protocol", "category": "communication", "file": "12_contract_net.py"},
    13: {"name": "Mediator Pattern", "category": "communication", "file": "13_mediator.py"},
    14: {"name": "Broker Pattern", "category": "communication", "file": "14_broker.py"},
    15: {"name": "Publisher-Subscriber Pattern", "category": "communication", "file": "15_publisher_subscriber.py"},
    16: {"name": "Message Passing Pattern", "category": "communication", "file": "16_message_passing.py"},
    17: {"name": "Shared Memory Pattern", "category": "communication", "file": "17_shared_memory.py"},
    18: {"name": "Tuple Space Pattern", "category": "communication", "file": "18_tuple_space.py"},
    19: {"name": "Event-Driven Pattern", "category": "communication", "file": "19_event_driven.py"},
    20: {"name": "Request-Response Pattern", "category": "communication", "file": "20_request_response.py"},
    
    # Collaboration Patterns (21-30)
    21: {"name": "Cooperative Agent Pattern", "category": "collaboration", "file": "21_cooperative_agent.py"},
    22: {"name": "Competitive Agent Pattern", "category": "collaboration", "file": "22_competitive_agent.py"},
    23: {"name": "Negotiation Pattern", "category": "collaboration", "file": "23_negotiation.py"},
    24: {"name": "Auction-Based Pattern", "category": "collaboration", "file": "24_auction_based.py"},
    25: {"name": "Voting Pattern", "category": "collaboration", "file": "25_voting.py"},
    26: {"name": "Coalition Formation Pattern", "category": "collaboration", "file": "26_coalition_formation.py"},
    27: {"name": "Team-Based Pattern", "category": "collaboration", "file": "27_team_based.py"},
    28: {"name": "Swarm Intelligence Pattern", "category": "collaboration", "file": "28_swarm_intelligence.py"},
    29: {"name": "Consensus Pattern", "category": "collaboration", "file": "29_consensus.py"},
    30: {"name": "Coordination Pattern", "category": "collaboration", "file": "30_coordination.py"},
}


def get_pattern(pattern_number: int) -> dict:
    """Get pattern information by number."""
    return PATTERN_INDEX.get(pattern_number, {})


def search_patterns(keyword: str) -> list:
    """Search patterns by keyword."""
    keyword = keyword.lower()
    results = []
    for num, info in PATTERN_INDEX.items():
        if keyword in info["name"].lower():
            results.append((num, info))
    return results


def list_by_category(category: str) -> list:
    """List all patterns in a category."""
    results = []
    for num, info in PATTERN_INDEX.items():
        if info["category"] == category:
            results.append((num, info))
    return sorted(results)


def print_all_patterns():
    """Print all patterns organized by category."""
    categories = {}
    for num, info in PATTERN_INDEX.items():
        cat = info["category"]
        if cat not in categories:
            categories[cat] = []
        categories[cat].append((num, info["name"]))
    
    for category, patterns in sorted(categories.items()):
        print(f"\n{category.replace('_', ' ').title()}:")
        for num, name in sorted(patterns):
            print(f"  {num}. {name}")


if __name__ == "__main__":
    print("Agentic Architectural Patterns Index")
    print("=" * 60)
    print_all_patterns()
    
    print("\n" + "=" * 60)
    print("\nSearch example:")
    results = search_patterns("agent")
    print(f"Found {len(results)} patterns containing 'agent'")
    for num, info in results[:5]:
        print(f"  {num}. {info['name']}")
