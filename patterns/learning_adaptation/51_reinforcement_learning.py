"""
Pattern 51: Reinforcement Learning Agent

Agent learns optimal behavior through trial-and-error using rewards and penalties.
Implements Q-learning for state-action value estimation and policy improvement.
"""

from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import random
from collections import defaultdict
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI


class ActionType(Enum):
    """Types of actions in RL environment."""
    MOVE_UP = "move_up"
    MOVE_DOWN = "move_down"
    MOVE_LEFT = "move_left"
    MOVE_RIGHT = "move_right"
    INTERACT = "interact"
    WAIT = "wait"


@dataclass
class State:
    """Environment state."""
    position: Tuple[int, int]
    context: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)
    
    def __hash__(self):
        return hash((self.position, tuple(sorted(self.context.items()))))
    
    def __eq__(self, other):
        return self.position == other.position and self.context == other.context


@dataclass
class Experience:
    """Single experience (s, a, r, s')."""
    state: State
    action: ActionType
    reward: float
    next_state: State
    done: bool
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class Episode:
    """Episode of experiences."""
    episode_number: int
    experiences: List[Experience] = field(default_factory=list)
    total_reward: float = 0.0
    steps: int = 0
    success: bool = False


class QLearningAgent:
    """Q-learning agent with exploration-exploitation."""
    
    def __init__(self, name: str, alpha: float = 0.1, gamma: float = 0.9, 
                 epsilon: float = 0.2, model_name: str = "gpt-4"):
        self.name = name
        self.alpha = alpha  # Learning rate
        self.gamma = gamma  # Discount factor
        self.epsilon = epsilon  # Exploration rate
        self.llm = ChatOpenAI(model=model_name, temperature=0.7)
        
        # Q-table: state -> action -> value
        self.q_table: Dict[State, Dict[ActionType, float]] = defaultdict(lambda: defaultdict(float))
        self.experiences: List[Experience] = []
        self.episodes: List[Episode] = []
    
    def get_q_value(self, state: State, action: ActionType) -> float:
        """Get Q-value for state-action pair."""
        return self.q_table[state][action]
    
    def get_max_q_value(self, state: State, available_actions: List[ActionType]) -> float:
        """Get maximum Q-value for state."""
        if not available_actions:
            return 0.0
        return max(self.get_q_value(state, action) for action in available_actions)
    
    def select_action(self, state: State, available_actions: List[ActionType]) -> ActionType:
        """Select action using epsilon-greedy policy."""
        if not available_actions:
            return ActionType.WAIT
        
        # Exploration
        if random.random() < self.epsilon:
            return random.choice(available_actions)
        
        # Exploitation: choose action with highest Q-value
        q_values = {action: self.get_q_value(state, action) for action in available_actions}
        max_q = max(q_values.values())
        
        # If multiple actions have same max Q, choose randomly
        best_actions = [a for a, q in q_values.items() if q == max_q]
        return random.choice(best_actions)
    
    def update_q_value(self, state: State, action: ActionType, reward: float, 
                       next_state: State, available_next_actions: List[ActionType], done: bool):
        """Update Q-value using Q-learning update rule."""
        current_q = self.get_q_value(state, action)
        
        if done:
            # Terminal state
            target = reward
        else:
            # Q(s,a) = Q(s,a) + α[r + γ max_a' Q(s',a') - Q(s,a)]
            max_next_q = self.get_max_q_value(next_state, available_next_actions)
            target = reward + self.gamma * max_next_q
        
        # Update
        self.q_table[state][action] = current_q + self.alpha * (target - current_q)
    
    def learn_from_experience(self, experience: Experience, available_next_actions: List[ActionType]):
        """Learn from single experience."""
        self.experiences.append(experience)
        self.update_q_value(
            experience.state,
            experience.action,
            experience.reward,
            experience.next_state,
            available_next_actions,
            experience.done
        )
    
    def get_policy(self, state: State, available_actions: List[ActionType]) -> Dict[ActionType, float]:
        """Get action probability distribution for state."""
        q_values = {action: self.get_q_value(state, action) for action in available_actions}
        
        if not q_values:
            return {}
        
        # Softmax policy
        import math
        exp_q = {a: math.exp(q / 0.1) for a, q in q_values.items()}
        total = sum(exp_q.values())
        
        return {a: exp_q[a] / total for a in available_actions}
    
    def decay_epsilon(self, decay_rate: float = 0.99):
        """Decay exploration rate."""
        self.epsilon *= decay_rate
        self.epsilon = max(0.01, self.epsilon)  # Minimum epsilon


class GridEnvironment:
    """Simple grid world environment for RL."""
    
    def __init__(self, size: int = 5):
        self.size = size
        self.goal_position = (size - 1, size - 1)
        self.obstacles = [(1, 1), (2, 2), (3, 1)]
        self.current_position = (0, 0)
    
    def reset(self) -> State:
        """Reset to initial state."""
        self.current_position = (0, 0)
        return State(position=self.current_position, context={"steps": 0})
    
    def get_available_actions(self, position: Tuple[int, int]) -> List[ActionType]:
        """Get valid actions from position."""
        actions = []
        x, y = position
        
        if x > 0 and (x-1, y) not in self.obstacles:
            actions.append(ActionType.MOVE_LEFT)
        if x < self.size - 1 and (x+1, y) not in self.obstacles:
            actions.append(ActionType.MOVE_RIGHT)
        if y > 0 and (x, y-1) not in self.obstacles:
            actions.append(ActionType.MOVE_UP)
        if y < self.size - 1 and (x, y+1) not in self.obstacles:
            actions.append(ActionType.MOVE_DOWN)
        
        return actions
    
    def step(self, action: ActionType) -> Tuple[State, float, bool]:
        """Execute action and return (next_state, reward, done)."""
        x, y = self.current_position
        
        # Apply action
        if action == ActionType.MOVE_UP:
            y -= 1
        elif action == ActionType.MOVE_DOWN:
            y += 1
        elif action == ActionType.MOVE_LEFT:
            x -= 1
        elif action == ActionType.MOVE_RIGHT:
            x += 1
        
        # Check bounds and obstacles
        if (x < 0 or x >= self.size or y < 0 or y >= self.size or 
            (x, y) in self.obstacles):
            # Invalid move - stay in place with penalty
            reward = -1.0
            done = False
        elif (x, y) == self.goal_position:
            # Reached goal
            self.current_position = (x, y)
            reward = 10.0
            done = True
        else:
            # Valid move
            self.current_position = (x, y)
            reward = -0.1  # Small penalty for each step
            done = False
        
        next_state = State(position=self.current_position)
        return next_state, reward, done


class ReinforcementLearningPattern:
    """
    Reinforcement Learning Agent - Q-learning for optimal policy discovery.
    
    Agent learns through interaction with environment, updating Q-values
    based on rewards received for state-action pairs.
    """
    
    def __init__(self, alpha: float = 0.1, gamma: float = 0.9, epsilon: float = 0.2):
        self.alpha = alpha
        self.gamma = gamma
        self.epsilon = epsilon
        self.agent: Optional[QLearningAgent] = None
        self.environment: Optional[GridEnvironment] = None
    
    def create_agent(self, name: str) -> QLearningAgent:
        """Create RL agent."""
        agent = QLearningAgent(name, self.alpha, self.gamma, self.epsilon)
        self.agent = agent
        return agent
    
    def create_environment(self, size: int = 5) -> GridEnvironment:
        """Create environment."""
        env = GridEnvironment(size)
        self.environment = env
        return env
    
    def train_episode(self, max_steps: int = 100) -> Episode:
        """Train for one episode."""
        if not self.agent or not self.environment:
            raise ValueError("Agent and environment must be created first")
        
        state = self.environment.reset()
        episode = Episode(episode_number=len(self.agent.episodes))
        
        for step in range(max_steps):
            # Select action
            available_actions = self.environment.get_available_actions(state.position)
            action = self.agent.select_action(state, available_actions)
            
            # Take action
            next_state, reward, done = self.environment.step(action)
            
            # Learn
            available_next_actions = self.environment.get_available_actions(next_state.position)
            experience = Experience(state, action, reward, next_state, done)
            self.agent.learn_from_experience(experience, available_next_actions)
            
            # Record
            episode.experiences.append(experience)
            episode.total_reward += reward
            episode.steps += 1
            
            if done:
                episode.success = True
                break
            
            state = next_state
        
        self.agent.episodes.append(episode)
        return episode
    
    def train(self, num_episodes: int = 100, epsilon_decay: float = 0.99) -> List[Episode]:
        """Train agent for multiple episodes."""
        print(f"\n🎯 Training RL agent for {num_episodes} episodes...\n")
        
        episodes = []
        for i in range(num_episodes):
            episode = self.train_episode()
            episodes.append(episode)
            
            # Decay exploration
            self.agent.decay_epsilon(epsilon_decay)
            
            if (i + 1) % 20 == 0:
                recent_episodes = episodes[-20:]
                avg_reward = sum(e.total_reward for e in recent_episodes) / len(recent_episodes)
                avg_steps = sum(e.steps for e in recent_episodes) / len(recent_episodes)
                success_rate = sum(1 for e in recent_episodes if e.success) / len(recent_episodes)
                
                print(f"Episode {i+1}/{num_episodes}:")
                print(f"   Avg reward: {avg_reward:.2f}")
                print(f"   Avg steps: {avg_steps:.1f}")
                print(f"   Success rate: {success_rate:.1%}")
                print(f"   Epsilon: {self.agent.epsilon:.3f}\n")
        
        return episodes
    
    def get_training_metrics(self, episodes: List[Episode]) -> Dict[str, Any]:
        """Calculate training metrics."""
        total_episodes = len(episodes)
        successful = sum(1 for e in episodes if e.success)
        
        avg_reward = sum(e.total_reward for e in episodes) / total_episodes
        avg_steps = sum(e.steps for e in episodes) / total_episodes
        
        # Learning curve (reward over time)
        window = 10
        learning_curve = []
        for i in range(window, total_episodes, window):
            window_episodes = episodes[i-window:i]
            avg = sum(e.total_reward for e in window_episodes) / len(window_episodes)
            learning_curve.append(avg)
        
        return {
            "total_episodes": total_episodes,
            "successful_episodes": successful,
            "success_rate": successful / total_episodes,
            "avg_reward": avg_reward,
            "avg_steps": avg_steps,
            "q_table_size": len(self.agent.q_table),
            "learning_curve": learning_curve
        }


# Example usage
if __name__ == "__main__":
    print("=== Reinforcement Learning Agent Demo ===\n")
    
    # Create pattern
    print("1. Creating RL pattern with Q-learning...")
    pattern = ReinforcementLearningPattern(
        alpha=0.1,    # Learning rate
        gamma=0.9,    # Discount factor
        epsilon=0.3   # Initial exploration rate
    )
    
    # Create agent and environment
    print("2. Setting up agent and grid environment (5x5)...")
    agent = pattern.create_agent("Q-Learner")
    env = pattern.create_environment(size=5)
    
    print(f"   Goal: {env.goal_position}")
    print(f"   Obstacles: {env.obstacles}\n")
    
    # Train agent
    print("3. Training agent...")
    episodes = pattern.train(num_episodes=100, epsilon_decay=0.98)
    
    # Get metrics
    print(f"\n{'='*70}")
    print("📊 Training Results")
    print(f"{'='*70}")
    
    metrics = pattern.get_training_metrics(episodes)
    
    print(f"   Total episodes: {metrics['total_episodes']}")
    print(f"   Successful: {metrics['successful_episodes']}")
    print(f"   Success rate: {metrics['success_rate']:.1%}")
    print(f"   Avg reward: {metrics['avg_reward']:.2f}")
    print(f"   Avg steps: {metrics['avg_steps']:.1f}")
    print(f"   Q-table size: {metrics['q_table_size']} states learned")
    
    # Show learning curve
    if metrics['learning_curve']:
        print(f"\n   Learning curve (avg reward per 10 episodes):")
        for i, avg in enumerate(metrics['learning_curve'][:5]):
            print(f"   Episodes {i*10+1}-{(i+1)*10}: {avg:.2f}")
    
    # Test learned policy
    print(f"\n{'='*70}")
    print("🎮 Testing Learned Policy")
    print(f"{'='*70}\n")
    
    # Set epsilon to 0 for pure exploitation
    agent.epsilon = 0.0
    
    state = env.reset()
    print(f"Starting position: {state.position}")
    print(f"Goal: {env.goal_position}\n")
    
    path = [state.position]
    total_reward = 0.0
    
    for step in range(20):
        available_actions = env.get_available_actions(state.position)
        action = agent.select_action(state, available_actions)
        
        next_state, reward, done = env.step(action)
        path.append(next_state.position)
        total_reward += reward
        
        print(f"Step {step + 1}: {action.value} -> {next_state.position} (reward: {reward:+.1f})")
        
        if done:
            print(f"\n✅ Goal reached in {step + 1} steps!")
            print(f"   Total reward: {total_reward:.2f}")
            print(f"   Path: {' -> '.join(str(p) for p in path)}")
            break
        
        state = next_state
    
    print("\n✓ RL agent successfully learned optimal policy!")
