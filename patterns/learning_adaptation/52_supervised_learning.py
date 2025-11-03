"""
Pattern 52: Supervised Learning Agent

Agent learns from labeled training data to make predictions on new inputs.
Implements training, validation, evaluation, and prediction using LLM-based learning.
"""

from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import random
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_openai import ChatOpenAI


class LearningStrategy(Enum):
    """Strategies for learning from examples."""
    FEW_SHOT = "few_shot"  # Use examples in prompt
    FINE_TUNING = "fine_tuning"  # Simulate fine-tuning
    PATTERN_MATCHING = "pattern_matching"  # Match patterns


@dataclass
class TrainingExample:
    """Labeled training example."""
    input_data: str
    label: str
    weight: float = 1.0
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ValidationResult:
    """Validation metrics."""
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    confusion_matrix: Dict[str, int]


@dataclass
class Prediction:
    """Model prediction with confidence."""
    input_data: str
    predicted_label: str
    confidence: float
    reasoning: Optional[str] = None
    actual_label: Optional[str] = None
    correct: Optional[bool] = None
    timestamp: datetime = field(default_factory=datetime.now)


class SupervisedLearningAgent:
    """Agent that learns from labeled examples."""
    
    def __init__(self, name: str, task_description: str, 
                 model_name: str = "gpt-4", strategy: LearningStrategy = LearningStrategy.FEW_SHOT):
        self.name = name
        self.task_description = task_description
        self.llm = ChatOpenAI(model=model_name, temperature=0.3)
        self.strategy = strategy
        self.training_examples: List[TrainingExample] = []
        self.validation_examples: List[TrainingExample] = []
        self.predictions: List[Prediction] = []
        self.is_trained = False
    
    def train(self, examples: List[TrainingExample], validation_split: float = 0.2):
        """Train on labeled examples."""
        print(f"\n📚 {self.name}: Training on {len(examples)} examples...")
        
        # Split into training and validation
        shuffled = examples.copy()
        random.shuffle(shuffled)
        
        split_idx = int(len(shuffled) * (1 - validation_split))
        self.training_examples = shuffled[:split_idx]
        self.validation_examples = shuffled[split_idx:]
        
        self.is_trained = True
        print(f"   Training examples: {len(self.training_examples)}")
        print(f"   Validation examples: {len(self.validation_examples)}")
    
    def _create_few_shot_prompt(self, input_data: str, num_examples: int = 5) -> str:
        """Create few-shot prompt with training examples."""
        prompt_parts = [f"Task: {self.task_description}\n"]
        prompt_parts.append("Learn from these labeled examples:\n")
        
        # Sample random training examples
        sample_examples = random.sample(
            self.training_examples, 
            min(num_examples, len(self.training_examples))
        )
        
        for i, ex in enumerate(sample_examples, 1):
            prompt_parts.append(f"\nExample {i}:")
            prompt_parts.append(f"Input: {ex.input_data}")
            prompt_parts.append(f"Label: {ex.label}")
        
        prompt_parts.append(f"\n\nNow predict the label for this input:")
        prompt_parts.append(f"Input: {input_data}")
        prompt_parts.append("Label:")
        
        return "\n".join(prompt_parts)
    
    def predict(self, input_data: str, return_reasoning: bool = False) -> Prediction:
        """Make prediction using learned patterns."""
        if not self.is_trained:
            raise ValueError(f"{self.name} has not been trained yet")
        
        # Create prompt based on strategy
        if self.strategy == LearningStrategy.FEW_SHOT:
            prompt_text = self._create_few_shot_prompt(input_data)
        else:
            prompt_text = f"Task: {self.task_description}\n\nInput: {input_data}\n\nLabel:"
        
        # Get prediction from LLM
        prompt = ChatPromptTemplate.from_messages([
            ("system", f"You are {self.name}, a supervised learning model. "
                      f"Predict labels based on learned patterns. "
                      f"{'Provide brief reasoning.' if return_reasoning else 'Provide only the label.'}"),
            ("human", "{prompt}")
        ])
        
        chain = prompt | self.llm | StrOutputParser()
        response = chain.invoke({"prompt": prompt_text})
        
        # Parse response
        lines = response.strip().split('\n')
        predicted_label = lines[0].strip()
        reasoning = '\n'.join(lines[1:]).strip() if len(lines) > 1 and return_reasoning else None
        
        # Estimate confidence (simplified)
        confidence = 0.85 if len(self.training_examples) > 10 else 0.70
        
        prediction = Prediction(
            input_data=input_data,
            predicted_label=predicted_label,
            confidence=confidence,
            reasoning=reasoning
        )
        
        self.predictions.append(prediction)
        return prediction
    
    def evaluate(self, test_examples: List[TrainingExample]) -> ValidationResult:
        """Evaluate model on test set."""
        print(f"\n🧪 Evaluating {self.name} on {len(test_examples)} test examples...")
        
        correct = 0
        predictions_dict: Dict[str, List[Prediction]] = {}
        confusion = {}
        
        for ex in test_examples:
            pred = self.predict(ex.input_data)
            pred.actual_label = ex.label
            pred.correct = (pred.predicted_label.lower().strip() == ex.label.lower().strip())
            
            if pred.correct:
                correct += 1
            
            # Track predictions by label
            if ex.label not in predictions_dict:
                predictions_dict[ex.label] = []
            predictions_dict[ex.label].append(pred)
            
            # Confusion matrix
            key = f"{ex.label}->{pred.predicted_label}"
            confusion[key] = confusion.get(key, 0) + 1
        
        accuracy = correct / len(test_examples) if test_examples else 0
        
        # Calculate precision, recall, F1 per class (simplified)
        precision = accuracy  # Simplified
        recall = accuracy
        f1_score = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
        
        return ValidationResult(
            accuracy=accuracy,
            precision=precision,
            recall=recall,
            f1_score=f1_score,
            confusion_matrix=confusion
        )
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get learning statistics."""
        correct_predictions = sum(1 for p in self.predictions if p.correct)
        total_predictions = len([p for p in self.predictions if p.actual_label is not None])
        
        return {
            "name": self.name,
            "is_trained": self.is_trained,
            "training_examples": len(self.training_examples),
            "validation_examples": len(self.validation_examples),
            "total_predictions": len(self.predictions),
            "accuracy": correct_predictions / total_predictions if total_predictions > 0 else 0,
            "strategy": self.strategy.value
        }


class SupervisedLearningPattern:
    """
    Supervised Learning Agent Pattern - Learn from labeled data.
    
    Trains agents on labeled examples to make predictions on new inputs.
    Supports training, validation, evaluation, and prediction workflows.
    """
    
    def __init__(self, model_name: str = "gpt-4"):
        self.model_name = model_name
        self.agents: Dict[str, SupervisedLearningAgent] = {}
    
    def create_agent(self, name: str, task_description: str, 
                    strategy: LearningStrategy = LearningStrategy.FEW_SHOT) -> SupervisedLearningAgent:
        """Create a supervised learning agent."""
        agent = SupervisedLearningAgent(name, task_description, self.model_name, strategy)
        self.agents[name] = agent
        return agent
    
    def train_test_split(self, examples: List[TrainingExample], 
                        test_size: float = 0.2) -> Tuple[List[TrainingExample], List[TrainingExample]]:
        """Split examples into training and test sets."""
        shuffled = examples.copy()
        random.shuffle(shuffled)
        
        split_idx = int(len(shuffled) * (1 - test_size))
        return shuffled[:split_idx], shuffled[split_idx:]
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get pattern statistics."""
        return {
            "total_agents": len(self.agents),
            "agents": {name: agent.get_statistics() for name, agent in self.agents.items()}
        }


# Example usage
if __name__ == "__main__":
    print("=== Supervised Learning Agent Demo ===\n")
    
    # Create pattern
    print("1. Creating supervised learning pattern...")
    pattern = SupervisedLearningPattern()
    
    # Task: Sentiment Analysis
    print(f"\n{'='*70}")
    print("📊 Task: Sentiment Analysis")
    print(f"{'='*70}")
    
    agent = pattern.create_agent(
        name="SentimentClassifier",
        task_description="Classify text sentiment as Positive, Negative, or Neutral"
    )
    
    # Create training data
    training_data = [
        TrainingExample("I love this product! Amazing quality!", "Positive"),
        TrainingExample("Best purchase ever! Highly recommend!", "Positive"),
        TrainingExample("Fantastic experience, will buy again", "Positive"),
        TrainingExample("Really impressed with the service", "Positive"),
        TrainingExample("Excellent quality and fast shipping", "Positive"),
        
        TrainingExample("Terrible experience, very disappointed", "Negative"),
        TrainingExample("Waste of money, doesn't work at all", "Negative"),
        TrainingExample("Poor quality, broke after one use", "Negative"),
        TrainingExample("Worst product I've ever bought", "Negative"),
        TrainingExample("Not worth it, total ripoff", "Negative"),
        
        TrainingExample("It's okay, nothing special", "Neutral"),
        TrainingExample("Average product, does the job", "Neutral"),
        TrainingExample("Not bad, not great either", "Neutral"),
        TrainingExample("Acceptable quality for the price", "Neutral"),
        TrainingExample("Standard product, meets expectations", "Neutral"),
    ]
    
    # Split data
    train_data, test_data = pattern.train_test_split(training_data, test_size=0.3)
    
    # Train agent
    print("\n2. Training agent...")
    agent.train(train_data, validation_split=0.2)
    
    # Make predictions
    print(f"\n{'='*70}")
    print("🔮 Making Predictions")
    print(f"{'='*70}\n")
    
    test_inputs = [
        "This is absolutely wonderful!",
        "Completely useless and broken",
        "It works as expected, nothing more"
    ]
    
    for test_input in test_inputs:
        pred = agent.predict(test_input, return_reasoning=False)
        print(f"Input: {pred.input_data}")
        print(f"Prediction: {pred.predicted_label}")
        print(f"Confidence: {pred.confidence:.2%}\n")
    
    # Evaluate on test set
    print(f"\n{'='*70}")
    print("📈 Model Evaluation")
    print(f"{'='*70}\n")
    
    results = agent.evaluate(test_data)
    
    print(f"Accuracy: {results.accuracy:.2%}")
    print(f"Precision: {results.precision:.2%}")
    print(f"Recall: {results.recall:.2%}")
    print(f"F1 Score: {results.f1_score:.2%}")
    
    print(f"\nConfusion Matrix:")
    for key, count in sorted(results.confusion_matrix.items()):
        print(f"  {key}: {count}")
    
    # Statistics
    print(f"\n{'='*70}")
    print("📊 Learning Statistics")
    print(f"{'='*70}")
    
    stats = pattern.get_statistics()
    
    for agent_name, agent_stats in stats['agents'].items():
        print(f"\nAgent: {agent_name}")
        print(f"  Trained: {agent_stats['is_trained']}")
        print(f"  Training examples: {agent_stats['training_examples']}")
        print(f"  Validation examples: {agent_stats['validation_examples']}")
        print(f"  Total predictions: {agent_stats['total_predictions']}")
        print(f"  Accuracy: {agent_stats['accuracy']:.2%}")
        print(f"  Strategy: {agent_stats['strategy']}")
    
    print("\n✓ Supervised learning enabled prediction from labeled data!")
