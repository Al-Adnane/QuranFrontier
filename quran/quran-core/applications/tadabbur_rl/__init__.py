"""
Tier 3, Project 2: Personalized Tadabbur RL Agent
==================================================
Reinforcement learning for personalized Quran reflection.

State: User reflection logs, engagement patterns
Action: Next verse recommendation
Reward: Understanding depth, engagement time, return visits

Optimizes spiritual learning journey for each user.
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
from typing import Dict, List, Tuple, Optional, Set, Any
from dataclasses import dataclass, field
from enum import Enum
import json
import random
from collections import deque


class SpiritualState(Enum):
    """User spiritual/emotional state."""
    SEEKING = "seeking"          # Actively searching
    REFLECTIVE = "reflective"    # Deep in thought
    DISTRESSED = "distressed"    # Needs comfort
    GRATEFUL = "grateful"        # Needs thanksgiving verses
    CONFUSED = "confused"        # Needs guidance
    PEACEFUL = "peaceful"        # Maintenance


class VerseCategory(Enum):
    """Categories of verses for recommendation."""
    MERCY = "mercy"
    WARNING = "warning"
    LEGAL = "legal"
    NARRATIVE = "narrative"
    PRAISE = "praise"
    SUPPLICATION = "supplication"
    ESCHATOLOGY = "eschatology"
    COSMOLOGY = "cosmology"


@dataclass
class UserState:
    """Current state of user for RL."""
    user_id: str
    spiritual_state: SpiritualState
    engagement_level: float  # 0-1
    understanding_level: float  # 0-1
    session_duration: float  # minutes
    verses_reflected: List[str]
    reflection_quality: float  # 0-1 (from NLP analysis)
    time_of_day: int  # 0-23
    day_of_week: int  # 0-6
    
    def to_vector(self, dim: int = 32) -> torch.Tensor:
        """Convert state to vector for neural network."""
        state = torch.zeros(dim)
        
        # Spiritual state (one-hot encoded, 6 dimensions)
        state_idx = list(SpiritualState).index(self.spiritual_state)
        state[state_idx] = 1.0
        
        # Engagement level
        state[6] = self.engagement_level
        
        # Understanding level
        state[7] = self.understanding_level
        
        # Session duration (normalized)
        state[8] = min(self.session_duration / 60.0, 1.0)
        
        # Reflection quality
        state[9] = self.reflection_quality
        
        # Time features (cyclical encoding)
        state[10] = np.sin(2 * np.pi * self.time_of_day / 24)
        state[11] = np.cos(2 * np.pi * self.time_of_day / 24)
        state[12] = np.sin(2 * np.pi * self.day_of_week / 7)
        state[13] = np.cos(2 * np.pi * self.day_of_week / 7)
        
        # Number of verses reflected (normalized)
        state[14] = min(len(self.verses_reflected) / 100.0, 1.0)
        
        return state


@dataclass
class VerseRecommendation:
    """Recommended verse with reasoning."""
    verse_id: str
    arabic: str
    translation: str
    category: VerseCategory
    confidence: float
    reason: str
    expected_reward: float
    alternative_verses: List[str] = field(default_factory=list)
    
    def to_dict(self) -> dict:
        return {
            "verse_id": self.verse_id,
            "arabic": self.arabic,
            "translation": self.translation,
            "category": self.category.value,
            "confidence": self.confidence,
            "reason": self.reason,
            "expected_reward": self.expected_reward,
            "alternative_verses": self.alternative_verses
        }


class TadabburQNetwork(nn.Module):
    """
    Deep Q-Network for Tadabbur recommendation.
    
    State: User spiritual/engagement state
    Action: Verse selection from embedding space
    Output: Q-values for each possible verse
    """
    
    def __init__(
        self,
        state_dim: int = 32,
        verse_embedding_dim: int = 128,
        hidden_dim: int = 256,
        num_verses: int = 6236
    ):
        super().__init__()
        
        # State encoder
        self.state_encoder = nn.Sequential(
            nn.Linear(state_dim, hidden_dim),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
        )
        
        # Verse embedding
        self.verse_embeddings = nn.Embedding(num_verses, verse_embedding_dim)
        
        # Attention over verses
        self.attention = nn.Sequential(
            nn.Linear(hidden_dim + verse_embedding_dim, 128),
            nn.Tanh(),
            nn.Linear(128, 1)
        )
        
        # Q-value head
        self.q_head = nn.Sequential(
            nn.Linear(hidden_dim, 128),
            nn.ReLU(),
            nn.Linear(128, 1)
        )
        
        # Category preference learning
        self.category_preference = nn.Linear(state_dim, len(VerseCategory))
    
    def forward(
        self,
        state: torch.Tensor,
        verse_indices: torch.Tensor
    ) -> torch.Tensor:
        """
        Compute Q-values for state-verse pairs.
        """
        # Encode state
        state_emb = self.state_encoder(state)
        
        # Get verse embeddings
        verse_emb = self.verse_embeddings(verse_indices)
        
        # Concatenate for attention
        state_expanded = state_emb.unsqueeze(1).expand(-1, verse_indices.shape[0], -1)
        concat = torch.cat([state_expanded, verse_emb], dim=-1)
        
        # Compute attention weights
        attention_weights = self.attention(concat).squeeze(-1)
        
        # Weighted verse representation
        context = torch.sum(verse_emb * attention_weights.unsqueeze(-1), dim=1)
        
        # Compute Q-values
        q_values = self.q_head(state_emb + context)
        
        return q_values
    
    def get_category_preferences(self, state: torch.Tensor) -> torch.Tensor:
        """Get preferred verse categories for state."""
        return F.softmax(self.category_preference(state), dim=-1)


class ExperienceReplay:
    """Experience replay buffer for DQN training."""
    
    def __init__(self, capacity: int = 10000):
        self.buffer = deque(maxlen=capacity)
    
    def push(
        self,
        state: UserState,
        action: str,
        reward: float,
        next_state: UserState,
        done: bool
    ):
        """Add experience to buffer."""
        self.buffer.append((state, action, reward, next_state, done))
    
    def sample(self, batch_size: int) -> List:
        """Sample random batch from buffer."""
        return random.sample(self.buffer, min(batch_size, len(self.buffer)))
    
    def __len__(self) -> int:
        return len(self.buffer)


class TadabburRLAgent:
    """
    RL agent for personalized Tadabbur recommendation.
    
    Uses Deep Q-Learning with experience replay.
    """
    
    def __init__(
        self,
        num_verses: int = 6236,
        learning_rate: float = 0.001,
        gamma: float = 0.99,
        epsilon_start: float = 1.0,
        epsilon_end: float = 0.01,
        epsilon_decay: float = 0.995
    ):
        self.num_verses = num_verses
        self.gamma = gamma
        self.epsilon = epsilon_start
        self.epsilon_end = epsilon_end
        self.epsilon_decay = epsilon_decay
        
        # Networks
        self.q_network = TadabburQNetwork(num_verses=num_verses)
        self.target_network = TadabburQNetwork(num_verses=num_verses)
        self.target_network.load_state_dict(self.q_network.state_dict())
        
        # Optimizer
        self.optimizer = torch.optim.Adam(self.q_network.parameters(), lr=learning_rate)
        
        # Experience replay
        self.replay_buffer = ExperienceReplay(capacity=10000)
        
        # Verse database (simplified)
        self.verse_database = self._load_verse_database()
        
        # User states
        self.user_states: Dict[str, UserState] = {}
    
    def _load_verse_database(self) -> Dict[str, Dict]:
        """Load verse database with categories."""
        # Simplified - would load from full dataset
        return {
            "1:1": {
                "arabic": "بسم الله الرحمن الرحيم",
                "translation": "In the name of Allah, the Entirely Merciful, the Especially Merciful",
                "category": VerseCategory.PRAISE
            },
            "2:255": {
                "arabic": "الله لا إله إلا هو الحي القيوم",
                "translation": "Allah - there is no deity except Him, the Ever-Living, the Sustainer of existence",
                "category": VerseCategory.MERCY
            },
            "3:185": {
                "arabic": "كُلُّ نَفْسٍ ذَائِقَةُ الْمَوْتِ",
                "translation": "Every soul will taste death",
                "category": VerseCategory.ESCHATOLOGY
            },
            "12:53": {
                "arabic": "وَمَا أُبَرِّئُ نَفْسِي",
                "translation": "And I do not acquit myself",
                "category": VerseCategory.NARRATIVE
            },
            "94:5-6": {
                "arabic": "فَإِنَّ مَعَ الْعُسْرِ يُسْرًا",
                "translation": "For indeed, with hardship [will be] ease",
                "category": VerseCategory.MERCY
            },
        }
    
    def get_user_state(self, user_id: str) -> UserState:
        """Get or create user state."""
        if user_id not in self.user_states:
            self.user_states[user_id] = UserState(
                user_id=user_id,
                spiritual_state=SpiritualState.SEEKING,
                engagement_level=0.5,
                understanding_level=0.5,
                session_duration=0,
                verses_reflected=[],
                reflection_quality=0.5,
                time_of_day=12,
                day_of_week=0
            )
        return self.user_states[user_id]
    
    def select_action(
        self,
        state: UserState,
        available_verses: List[str]
    ) -> str:
        """
        Select next verse to recommend.
        
        Epsilon-greedy with Q-network.
        """
        # Epsilon-greedy
        if random.random() < self.epsilon:
            # Explore: random verse
            return random.choice(available_verses)
        
        # Exploit: best Q-value
        self.q_network.eval()
        
        state_vector = state.to_vector().unsqueeze(0)
        
        # Get Q-values for available verses
        verse_indices = torch.tensor([
            hash(v) % self.num_verses for v in available_verses
        ])
        
        with torch.no_grad():
            q_values = self.q_network(state_vector, verse_indices)
        
        # Select best
        best_idx = q_values.argmax().item()
        best_verse = available_verses[best_idx % len(available_verses)]
        
        return best_verse
    
    def compute_reward(
        self,
        old_state: UserState,
        new_state: UserState,
        verse_id: str,
        engagement_time: float
    ) -> float:
        """
        Compute reward for RL update.
        
        Based on:
        - Engagement time
        - Understanding improvement
        - Reflection quality
        - Return visits
        """
        reward = 0.0
        
        # Engagement time reward (up to 0.3)
        reward += min(engagement_time / 300.0, 0.3)  # Max 5 minutes
        
        # Understanding improvement (up to 0.3)
        understanding_delta = new_state.understanding_level - old_state.understanding_level
        reward += max(0, understanding_delta) * 0.3
        
        # Reflection quality (up to 0.2)
        reward += new_state.reflection_quality * 0.2
        
        # Spiritual state improvement (up to 0.2)
        state_improvement = {
            SpiritualState.DISTRESSED: 0.2,
            SpiritualState.CONFUSED: 0.15,
            SpiritualState.SEEKING: 0.1,
            SpiritualState.REFLECTIVE: 0.05,
            SpiritualState.GRATEFUL: 0.05,
            SpiritualState.PEACEFUL: 0.0
        }
        reward += state_improvement.get(new_state.spiritual_state, 0)
        
        return reward
    
    def update(
        self,
        batch_size: int = 32,
        target_update: int = 10
    ) -> Dict[str, float]:
        """
        Train Q-network with experience replay.
        """
        if len(self.replay_buffer) < batch_size:
            return {"loss": 0.0}
        
        # Sample batch
        experiences = self.replay_buffer.sample(batch_size)
        
        # Prepare tensors
        states = torch.stack([e[0].to_vector() for e in experiences])
        actions = [e[1] for e in experiences]
        rewards = torch.tensor([e[2] for e in experiences])
        next_states = torch.stack([e[3].to_vector() for e in experiences])
        dones = torch.tensor([float(e[4]) for e in experiences])
        
        # Compute Q-values
        self.q_network.train()
        action_indices = torch.tensor([
            hash(a) % self.num_verses for a in actions
        ])
        
        q_values = self.q_network(states, action_indices).squeeze()
        
        # Compute target Q-values
        with torch.no_grad():
            next_q_values = self.target_network(next_states, action_indices).squeeze()
            targets = rewards + self.gamma * next_q_values * (1 - dones)
        
        # Compute loss
        loss = F.mse_loss(q_values, targets)
        
        # Backward pass
        self.optimizer.zero_grad()
        loss.backward()
        self.optimizer.step()
        
        # Decay epsilon
        self.epsilon = max(self.epsilon_end, self.epsilon * self.epsilon_decay)
        
        return {"loss": loss.item(), "epsilon": self.epsilon}
    
    def recommend(
        self,
        user_id: str,
        context: Optional[Dict] = None
    ) -> VerseRecommendation:
        """
        Generate verse recommendation for user.
        """
        # Get user state
        state = self.get_user_state(user_id)
        
        # Update state from context
        if context:
            if "time_of_day" in context:
                state.time_of_day = context["time_of_day"]
            if "spiritual_state" in context:
                state.spiritual_state = SpiritualState(context["spiritual_state"])
        
        # Get available verses (exclude already reflected)
        available = [
            v for v in self.verse_database.keys()
            if v not in state.verses_reflected
        ]
        
        if not available:
            available = list(self.verse_database.keys())
        
        # Select action
        verse_id = self.select_action(state, available)
        
        # Get verse data
        verse_data = self.verse_database.get(verse_id, {})
        
        # Generate recommendation
        category = verse_data.get("category", VerseCategory.NARRATIVE)
        
        # Reason based on state
        reason_map = {
            SpiritualState.DISTRESSED: "Selected for comfort and hope",
            SpiritualState.CONFUSED: "Selected for guidance and clarity",
            SpiritualState.SEEKING: "Selected for spiritual growth",
            SpiritualState.REFLECTIVE: "Selected for deep contemplation",
            SpiritualState.GRATEFUL: "Selected for thanksgiving",
            SpiritualState.PEACEFUL: "Selected for maintenance"
        }
        
        recommendation = VerseRecommendation(
            verse_id=verse_id,
            arabic=verse_data.get("arabic", ""),
            translation=verse_data.get("translation", ""),
            category=category,
            confidence=1.0 - self.epsilon,
            reason=reason_map.get(state.spiritual_state, "Recommended for you"),
            expected_reward=0.7,  # Would compute from Q-value
            alternative_verses=available[:3]
        )
        
        return recommendation
    
    def log_interaction(
        self,
        user_id: str,
        verse_id: str,
        engagement_time: float,
        reflection_text: Optional[str] = None
    ):
        """Log user interaction for RL training."""
        old_state = self.get_user_state(user_id)
        
        # Create new state
        new_state = UserState(
            user_id=user_id,
            spiritual_state=old_state.spiritual_state,
            engagement_level=min(old_state.engagement_level + 0.05, 1.0),
            understanding_level=old_state.understanding_level,
            session_duration=old_state.session_duration + engagement_time / 60.0,
            verses_reflected=old_state.verses_reflected + [verse_id],
            reflection_quality=0.5,  # Would analyze reflection_text
            time_of_day=old_state.time_of_day,
            day_of_week=old_state.day_of_week
        )
        
        # Compute reward
        reward = self.compute_reward(old_state, new_state, verse_id, engagement_time)
        
        # Store in replay buffer
        self.replay_buffer.push(old_state, verse_id, reward, new_state, False)
        
        # Update user state
        self.user_states[user_id] = new_state
    
    def save_model(self, path: str):
        """Save model."""
        torch.save({
            "q_network": self.q_network.state_dict(),
            "target_network": self.target_network.state_dict(),
            "optimizer": self.optimizer.state_dict(),
            "epsilon": self.epsilon
        }, path)
    
    def load_model(self, path: str):
        """Load model."""
        checkpoint = torch.load(path)
        self.q_network.load_state_dict(checkpoint["q_network"])
        self.target_network.load_state_dict(checkpoint["target_network"])
        self.optimizer.load_state_dict(checkpoint["optimizer"])
        self.epsilon = checkpoint["epsilon"]


# Example usage
if __name__ == "__main__":
    # Create agent
    agent = TadabburRLAgent()
    
    # Simulate user interaction
    user_id = "user_001"
    
    print("=== Tadabbur RL Agent ===\n")
    
    # Get recommendation
    context = {
        "time_of_day": 5,  # Early morning (Fajr time)
        "spiritual_state": "seeking"
    }
    
    recommendation = agent.recommend(user_id, context)
    
    print(f"Recommendation for {user_id}:")
    print(f"  Verse: {recommendation.verse_id}")
    print(f"  Arabic: {recommendation.arabic}")
    print(f"  Translation: {recommendation.translation}")
    print(f"  Category: {recommendation.category.value}")
    print(f"  Reason: {recommendation.reason}")
    print(f"  Confidence: {recommendation.confidence:.2f}")
    
    # Simulate interaction
    print("\n--- Simulating interaction ---")
    agent.log_interaction(
        user_id=user_id,
        verse_id=recommendation.verse_id,
        engagement_time=180,  # 3 minutes
        reflection_text="This verse reminds me of Allah's mercy"
    )
    
    # Get next recommendation
    new_context = {
        "spiritual_state": "reflective"
    }
    next_rec = agent.recommend(user_id, new_context)
    
    print(f"\nNext recommendation:")
    print(f"  Verse: {next_rec.verse_id}")
    print(f"  Reason: {next_rec.reason}")
    
    # Train agent
    print("\n--- Training agent ---")
    for i in range(10):
        metrics = agent.update(batch_size=16)
        if i % 5 == 0:
            print(f"  Step {i}: Loss = {metrics['loss']:.4f}, Epsilon = {metrics['epsilon']:.4f}")
    
    # Save model
    agent.save_model("tadabbur_rl_model.pt")
    print("\nModel saved to tadabbur_rl_model.pt")
