"""
Pattern 154: Human-in-the-Loop Pattern

Incorporate human feedback and oversight at critical decision points in the
agent workflow. Humans can approve, reject, or modify agent actions.
"""

from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI


class ApprovalStatus(Enum):
    """Status of human approval."""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    MODIFIED = "modified"


@dataclass
class HumanFeedback:
    """Human feedback on agent action."""
    action_id: str
    status: ApprovalStatus
    feedback: Optional[str] = None
    modified_action: Optional[Any] = None
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class AgentAction:
    """Action proposed by agent."""
    action_id: str
    description: str
    proposed_action: Any
    confidence: float
    requires_approval: bool = True
    timestamp: datetime = field(default_factory=datetime.now)


class HumanInTheLoopPattern:
    """
    Human-in-the-Loop Pattern - Human oversight of agent actions.
    """
    
    def __init__(self, model_name: str = "gpt-4", confidence_threshold: float = 0.8):
        self.llm = ChatOpenAI(model=model_name, temperature=0.3)
        self.confidence_threshold = confidence_threshold
        self.pending_actions: List[AgentAction] = []
        self.feedback_history: List[HumanFeedback] = []
        self.human_feedback_func: Optional[Callable] = None
    
    def set_feedback_function(self, func: Callable):
        """Set the function that gets human feedback (simulated or real)."""
        self.human_feedback_func = func
    
    def propose_action(self, description: str, proposed_action: Any, confidence: float) -> AgentAction:
        """Agent proposes an action."""
        # Determine if human approval is needed
        requires_approval = confidence < self.confidence_threshold
        
        action = AgentAction(
            action_id=f"action_{len(self.pending_actions) + 1}",
            description=description,
            proposed_action=proposed_action,
            confidence=confidence,
            requires_approval=requires_approval
        )
        
        if requires_approval:
            self.pending_actions.append(action)
        
        return action
    
    def get_human_feedback(self, action: AgentAction) -> HumanFeedback:
        """Get human feedback on an action."""
        if self.human_feedback_func:
            return self.human_feedback_func(action)
        
        # Simulated human feedback for demo
        print(f"\n{'='*60}")
        print(f"HUMAN REVIEW REQUIRED")
        print(f"{'='*60}")
        print(f"Action: {action.description}")
        print(f"Proposed: {action.proposed_action}")
        print(f"Confidence: {action.confidence:.2%}")
        print(f"\nOptions: [A]pprove, [R]eject, [M]odify")
        
        # For demo, auto-approve high confidence, ask for low
        if action.confidence > 0.6:
            status = ApprovalStatus.APPROVED
            feedback_text = "Auto-approved (simulated)"
        elif action.confidence < 0.4:
            status = ApprovalStatus.REJECTED
            feedback_text = "Auto-rejected due to low confidence (simulated)"
        else:
            status = ApprovalStatus.MODIFIED
            feedback_text = "Modified by human (simulated)"
        
        feedback = HumanFeedback(
            action_id=action.action_id,
            status=status,
            feedback=feedback_text
        )
        
        self.feedback_history.append(feedback)
        return feedback
    
    def execute_with_approval(self, action: AgentAction) -> Dict[str, Any]:
        """Execute action with human approval if needed."""
        if not action.requires_approval:
            return {
                "action_id": action.action_id,
                "executed": True,
                "result": action.proposed_action,
                "approval_required": False
            }
        
        # Get human feedback
        feedback = self.get_human_feedback(action)
        
        if feedback.status == ApprovalStatus.APPROVED:
            result = action.proposed_action
            executed = True
        elif feedback.status == ApprovalStatus.MODIFIED:
            result = feedback.modified_action or action.proposed_action
            executed = True
        else:  # REJECTED
            result = None
            executed = False
        
        # Remove from pending
        if action in self.pending_actions:
            self.pending_actions.remove(action)
        
        return {
            "action_id": action.action_id,
            "executed": executed,
            "result": result,
            "approval_required": True,
            "approval_status": feedback.status.value,
            "feedback": feedback.feedback
        }
    
    def run(self, task: str) -> Dict[str, Any]:
        """Execute task with human-in-the-loop."""
        # Agent generates action
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a helpful agent. Propose actions to complete tasks."),
            ("human", "Task: {task}\n\nPropose an action with confidence level (0.0-1.0).")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({"task": task})
        
        # Parse response (simplified)
        response_text = str(response.content)
        
        # Simulate confidence extraction
        confidence = 0.75  # Would parse from response in production
        
        # Propose action
        action = self.propose_action(
            description=f"Complete task: {task}",
            proposed_action=response_text,
            confidence=confidence
        )
        
        # Execute with approval
        result = self.execute_with_approval(action)
        
        return {
            "task": task,
            "action": action.description,
            "confidence": confidence,
            **result
        }
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get HITL statistics."""
        total_feedback = len(self.feedback_history)
        approved = sum(1 for f in self.feedback_history if f.status == ApprovalStatus.APPROVED)
        rejected = sum(1 for f in self.feedback_history if f.status == ApprovalStatus.REJECTED)
        modified = sum(1 for f in self.feedback_history if f.status == ApprovalStatus.MODIFIED)
        
        return {
            "total_actions": total_feedback,
            "approved": approved,
            "rejected": rejected,
            "modified": modified,
            "approval_rate": approved / total_feedback if total_feedback > 0 else 0,
            "pending_actions": len(self.pending_actions)
        }


# Example usage
if __name__ == "__main__":
    print("=== Human-in-the-Loop Pattern Demo ===\n")
    
    hitl = HumanInTheLoopPattern(confidence_threshold=0.7)
    
    # Simulate several tasks with different confidence levels
    tasks = [
        ("Send email to customer", 0.9),
        ("Delete all user data", 0.3),
        ("Generate monthly report", 0.65)
    ]
    
    for task_desc, conf in tasks:
        print(f"\n{'='*60}")
        print(f"Task: {task_desc}")
        print(f"{'='*60}")
        
        action = hitl.propose_action(
            description=task_desc,
            proposed_action=f"Execute: {task_desc}",
            confidence=conf
        )
        
        result = hitl.execute_with_approval(action)
        print(f"\nResult:")
        print(f"  Executed: {result['executed']}")
        print(f"  Approval required: {result['approval_required']}")
        if 'approval_status' in result:
            print(f"  Status: {result['approval_status']}")
            print(f"  Feedback: {result['feedback']}")
    
    # Statistics
    print(f"\n\n{'='*60}")
    print("=== Statistics ===")
    print(f"{'='*60}")
    stats = hitl.get_statistics()
    for key, value in stats.items():
        if key == 'approval_rate':
            print(f"{key}: {value:.1%}")
        else:
            print(f"{key}: {value}")
