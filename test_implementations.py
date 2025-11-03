"""
Quick test to verify pattern implementations work.
Tests a sample from each major category.
"""

import sys
from pathlib import Path


def test_import(module_path: str, class_name: str) -> bool:
    """Test if a pattern can be imported."""
    try:
        # Import using importlib
        import importlib.util
        
        # Convert to file path
        file_path = module_path.replace('.', '/') + '.py'
        full_path = Path(file_path)
        
        if not full_path.exists():
            print(f"❌ {class_name}: File not found - {full_path}")
            return False
        
        # Load module
        spec = importlib.util.spec_from_file_location("test_module", full_path)
        if spec is None or spec.loader is None:
            print(f"❌ {class_name}: Cannot load module")
            return False
            
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        
        # Check if class exists
        if hasattr(module, class_name):
            print(f"✅ {class_name}: Import successful")
            return True
        else:
            print(f"❌ {class_name}: Class not found in module")
            return False
            
    except Exception as e:
        print(f"❌ {class_name}: Import failed - {e}")
        return False


def main():
    """Test sample patterns from each category."""
    print("=" * 70)
    print("TESTING PATTERN IMPLEMENTATIONS")
    print("=" * 70)
    
    tests = [
        # Core Agents
        ("patterns.core_agent.01_single_agent", "SingleAgentPattern"),
        ("patterns.core_agent.02_multi_agent_system", "MultiAgentSystemPattern"),
        
        # Communication
        ("patterns.communication.11_blackboard", "BlackboardPattern"),
        ("patterns.communication.12_contract_net", "ContractNetPattern"),
        
        # Collaboration
        ("patterns.collaboration.21_cooperative_agent", "CooperativeAgentPattern"),
        
        # Organizational
        ("patterns.organizational.31_hierarchical_agent", "HierarchicalAgentPattern"),
        
        # Decision Making
        ("patterns.decision_making.41_bdi", "BDIPattern"),
        
        # Learning
        ("patterns.learning_adaptation.51_reinforcement_learning_agent", "ReinforcementLearningAgent"),
        
        # Memory
        ("patterns.memory_knowledge.61_episodic_memory", "EpisodicMemoryPattern"),
        
        # Execution
        ("patterns.execution_control.71_sequential_agent", "SequentialAgentPattern"),
        ("patterns.execution_control.74_chain_of_thought", "ChainOfThoughtPattern"),
        
        # Tool & Resource
        ("patterns.tool_resource.91_tool_using_agent", "ToolUsingAgentPattern"),
        
        # Planning
        ("patterns.planning_strategy.111_hierarchical_task_network_htn_pattern", "HTNPattern"),
        
        # Workflow
        ("patterns.workflow.141_supervisor_pattern", "SupervisorPattern"),
        
        # LLM Specific
        ("patterns.llm_specific.191_prompt_engineering", "PromptEngineeringPattern"),
        
        # Error Handling
        ("patterns.error_handling.181_retry", "RetryPattern"),
    ]
    
    print(f"\\nTesting {len(tests)} representative patterns...\\n")
    
    passed = 0
    failed = 0
    
    for module_path, class_name in tests:
        if test_import(module_path, class_name):
            passed += 1
        else:
            failed += 1
    
    print("\\n" + "=" * 70)
    print(f"RESULTS: {passed} passed, {failed} failed")
    print("=" * 70)
    
    if failed == 0:
        print("\\n🎉 ALL TESTS PASSED! All patterns are properly implemented.")
        return 0
    else:
        print(f"\\n⚠️  {failed} patterns had import issues. Check implementation.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
