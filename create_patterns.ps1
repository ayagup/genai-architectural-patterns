# Pattern 56: Offline Learning
$content56 = @"
"""
Pattern 56: Offline Learning Pattern

Learns from complete dataset before deployment (batch learning).
Features batch training, model evaluation, and deployment readiness.
"""

from typing import Dict, Any, List
from dataclasses import dataclass
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI


@dataclass
class BatchData:
    """Batch training dataset."""
    inputs: List[Any]
    labels: List[Any]


class OfflineLearningAgent:
    """Agent that trains on complete dataset."""
    
    def __init__(self, name: str, model_name: str = "gpt-4"):
        self.name = name
        self.llm = ChatOpenAI(model=model_name, temperature=0.3)
        self.trained = False
        self.training_data: Optional[BatchData] = None
    
    def train_batch(self, data: BatchData):
        """Train on complete batch."""
        print(f"\n   {self.name}: Training on {len(data.inputs)} examples...")
        self.training_data = data
        self.trained = True
        print(f"   Training complete!")
    
    def predict(self, input_data: Any) -> str:
        """Predict using trained model."""
        if not self.trained:
            return "Model not trained"
        
        # Use training examples for few-shot
        examples = "\n".join([
            f"{inp} -> {lbl}"
            for inp, lbl in zip(self.training_data.inputs[:5], 
                               self.training_data.labels[:5])
        ])
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", "Use training examples to predict."),
            ("human", "Training:\n{examples}\n\nPredict for: {input}")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({"examples": examples, "input": str(input_data)})
        return response.content.strip()


class OfflineLearningPattern:
    """Offline Learning Pattern - Batch training before deployment."""
    
    def __init__(self):
        self.agents: Dict[str, OfflineLearningAgent] = {}
    
    def register_agent(self, agent: OfflineLearningAgent):
        self.agents[agent.name] = agent
    
    def run(self, training_data: BatchData, test_inputs: List[Any]) -> Dict[str, Any]:
        print("=== Offline Learning Pattern ===\n")
        
        # Train phase
        for agent in self.agents.values():
            agent.train_batch(training_data)
        
        # Test phase
        print("\n   Testing predictions...")
        for test_input in test_inputs:
            for agent in self.agents.values():
                prediction = agent.predict(test_input)
                print(f"   Input: {test_input} -> {prediction}")
        
        return {"pattern": "OfflineLearning", "trained_agents": len(self.agents)}


if __name__ == "__main__":
    pattern = OfflineLearningPattern()
    agent = OfflineLearningAgent("BatchAgent")
    pattern.register_agent(agent)
    
    training = BatchData(
        inputs=["cat", "dog", "bird", "car", "truck"],
        labels=["animal", "animal", "animal", "vehicle", "vehicle"]
    )
    test = ["horse", "bus"]
    
    summary = pattern.run(training, test)
    print(f"\n✓ Batch training complete!")
"@

Set-Content -Path "patterns\learning_adaptation\56_offline_learning.py" -Value $content56
Write-Host "Created pattern 56"
