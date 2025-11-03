"""
Example: Using multiple patterns together in a complete application.
This demonstrates how different agentic patterns can be combined.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from patterns.core_agent.01_single_agent import SingleAgentPattern
from patterns.core_agent.02_multi_agent_system import MultiAgentSystem
from patterns.core_agent.06_hybrid_agent import HybridAgentPattern
from patterns.execution_control.74_chain_of_thought import ChainOfThoughtPattern


def example_1_single_agent():
    """Example 1: Simple single agent."""
    print("=" * 60)
    print("EXAMPLE 1: Single Agent Pattern")
    print("=" * 60)
    
    agent = SingleAgentPattern()
    result = agent.run("Explain quantum computing in simple terms")
    print(f"\nResult: {result}\n")


def example_2_multi_agent():
    """Example 2: Multi-agent collaboration."""
    print("=" * 60)
    print("EXAMPLE 2: Multi-Agent System")
    print("=" * 60)
    
    mas = MultiAgentSystem()
    result = mas.run("Analyze the future of artificial intelligence")
    print(f"\nFinal Result: {result}\n")


def example_3_hybrid():
    """Example 3: Hybrid reactive-deliberative agent."""
    print("=" * 60)
    print("EXAMPLE 3: Hybrid Agent Pattern")
    print("=" * 60)
    
    agent = HybridAgentPattern()
    
    # Test with simple and complex inputs
    test_cases = [
        "What time is it?",  # Simple
        "Design a comprehensive marketing strategy for a new AI product",  # Complex
    ]
    
    for test_input in test_cases:
        print(f"\nInput: {test_input}")
        result = agent.run(test_input)
        print(f"Approach: {result['approach']}")
        print(f"Complexity: {result['complexity']:.2f}")
        print(f"Response: {result['response'][:150]}...\n")


def example_4_chain_of_thought():
    """Example 4: Chain-of-thought reasoning."""
    print("=" * 60)
    print("EXAMPLE 4: Chain-of-Thought Pattern")
    print("=" * 60)
    
    agent = ChainOfThoughtPattern()
    result = agent.run("How many days until Christmas if today is October 29, 2025?")
    print(f"\nThought Process:")
    for i, thought in enumerate(result['thoughts'], 1):
        print(f"  {i}. {thought}")
    print(f"\nFinal Answer: {result['answer']}\n")


def main():
    """Run all examples."""
    print("\n" + "=" * 60)
    print("AGENTIC ARCHITECTURAL PATTERNS - EXAMPLES")
    print("=" * 60 + "\n")
    
    # Note: These examples require API keys to be set
    print("NOTE: Ensure your OPENAI_API_KEY is set in .env file\n")
    
    try:
        example_1_single_agent()
        example_2_multi_agent()
        example_3_hybrid()
        example_4_chain_of_thought()
        
    except Exception as e:
        print(f"\nError running examples: {e}")
        print("Make sure you have:")
        print("1. Installed dependencies: pip install -r requirements.txt")
        print("2. Set OPENAI_API_KEY in .env file")


if __name__ == "__main__":
    main()
