"""
Pattern 143: Orchestrator Pattern

Central orchestrator coordinates a complex workflow by explicitly calling
services/agents in a specific sequence. Provides centralized control.
"""

from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END
from typing_extensions import TypedDict


class StepStatus(Enum):
    """Workflow step status."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


@dataclass
class WorkflowStep:
    """A step in the workflow."""
    step_id: str
    name: str
    service: str
    input_transform: Optional[Callable] = None
    output_transform: Optional[Callable] = None
    retry_count: int = 0
    timeout: int = 30
    

@dataclass
class StepExecution:
    """Track step execution."""
    step_id: str
    status: StepStatus
    input_data: Any
    output_data: Any
    start_time: datetime
    end_time: Optional[datetime] = None
    error: Optional[str] = None


class OrchestratorState(TypedDict):
    """State for orchestrator workflow."""
    workflow_id: str
    current_step: int
    steps: List[str]
    data: Dict[str, Any]
    results: Dict[str, Any]
    status: str


class OrchestratorPattern:
    """
    Orchestrator Pattern - Centralized workflow coordination.
    """
    
    def __init__(self, model_name: str = "gpt-4"):
        self.llm = ChatOpenAI(model=model_name, temperature=0.3)
        self.services: Dict[str, Callable] = {}
        self.workflows: Dict[str, List[WorkflowStep]] = {}
        self.execution_history: List[StepExecution] = []
    
    def register_service(self, name: str, service_func: Callable):
        """Register a service that can be called in workflows."""
        self.services[name] = service_func
    
    def define_workflow(self, workflow_id: str, steps: List[WorkflowStep]):
        """Define a workflow with ordered steps."""
        self.workflows[workflow_id] = steps
    
    def _execute_step(self, step: WorkflowStep, data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a single workflow step."""
        start_time = datetime.now()
        
        try:
            # Get service
            if step.service not in self.services:
                raise ValueError(f"Service {step.service} not found")
            
            service = self.services[step.service]
            
            # Transform input if needed
            input_data = step.input_transform(data) if step.input_transform else data
            
            # Execute service
            output = service(input_data)
            
            # Transform output if needed
            result = step.output_transform(output) if step.output_transform else output
            
            # Track execution
            execution = StepExecution(
                step_id=step.step_id,
                status=StepStatus.COMPLETED,
                input_data=input_data,
                output_data=result,
                start_time=start_time,
                end_time=datetime.now()
            )
            self.execution_history.append(execution)
            
            return {"success": True, "data": result}
            
        except Exception as e:
            execution = StepExecution(
                step_id=step.step_id,
                status=StepStatus.FAILED,
                input_data=data,
                output_data=None,
                start_time=start_time,
                end_time=datetime.now(),
                error=str(e)
            )
            self.execution_history.append(execution)
            return {"success": False, "error": str(e)}
    
    def run_workflow(self, workflow_id: str, initial_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a defined workflow."""
        if workflow_id not in self.workflows:
            return {"error": f"Workflow {workflow_id} not found"}
        
        steps = self.workflows[workflow_id]
        current_data = initial_data.copy()
        step_results = {}
        
        print(f"\n=== Executing Workflow: {workflow_id} ===")
        
        for i, step in enumerate(steps, 1):
            print(f"\nStep {i}/{len(steps)}: {step.name}")
            
            result = self._execute_step(step, current_data)
            
            if result["success"]:
                step_results[step.step_id] = result["data"]
                current_data = result["data"]
                print(f"  ✓ Completed successfully")
            else:
                print(f"  ✗ Failed: {result['error']}")
                return {
                    "workflow_id": workflow_id,
                    "status": "failed",
                    "failed_at_step": step.step_id,
                    "error": result["error"],
                    "completed_steps": len(step_results)
                }
        
        return {
            "workflow_id": workflow_id,
            "status": "completed",
            "total_steps": len(steps),
            "results": step_results,
            "final_output": current_data
        }
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get orchestrator statistics."""
        return {
            "registered_services": len(self.services),
            "defined_workflows": len(self.workflows),
            "total_executions": len(self.execution_history),
            "successful_steps": sum(1 for ex in self.execution_history if ex.status == StepStatus.COMPLETED),
            "failed_steps": sum(1 for ex in self.execution_history if ex.status == StepStatus.FAILED)
        }


# Example usage
if __name__ == "__main__":
    print("=== Orchestrator Pattern Demo ===")
    
    orchestrator = OrchestratorPattern()
    
    # Register services
    def validate_data(data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate input data."""
        data['validated'] = True
        return data
    
    def process_data(data: Dict[str, Any]) -> Dict[str, Any]:
        """Process data."""
        data['processed'] = True
        data['value'] = data.get('value', 0) * 2
        return data
    
    def enrich_data(data: Dict[str, Any]) -> Dict[str, Any]:
        """Enrich data."""
        data['enriched'] = True
        data['timestamp'] = str(datetime.now())
        return data
    
    def save_data(data: Dict[str, Any]) -> Dict[str, Any]:
        """Save data."""
        data['saved'] = True
        return data
    
    orchestrator.register_service("validate", validate_data)
    orchestrator.register_service("process", process_data)
    orchestrator.register_service("enrich", enrich_data)
    orchestrator.register_service("save", save_data)
    
    # Define workflow
    workflow_steps = [
        WorkflowStep(step_id="step1", name="Validate", service="validate"),
        WorkflowStep(step_id="step2", name="Process", service="process"),
        WorkflowStep(step_id="step3", name="Enrich", service="enrich"),
        WorkflowStep(step_id="step4", name="Save", service="save")
    ]
    
    orchestrator.define_workflow("data_pipeline", workflow_steps)
    
    # Execute workflow
    result = orchestrator.run_workflow("data_pipeline", {"value": 10, "name": "test"})
    
    print(f"\n=== Workflow Result ===")
    print(f"Status: {result['status']}")
    print(f"Total steps: {result['total_steps']}")
    print(f"Final output: {result['final_output']}")
    
    # Statistics
    print(f"\n=== Statistics ===")
    stats = orchestrator.get_statistics()
    for key, value in stats.items():
        print(f"{key}: {value}")
