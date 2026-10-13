"""
Tier 2, Project 3: Liquid Revelation Network (LRN)
===================================================
Liquid Time-Constant networks for irregular revelation dynamics.

Key Insight: Revelation timing was event-driven with varying intensity:
- Hijra: τ + 2.0 (major event, slow processing)
- Battle: τ + 1.5 (moderate intensity)
- Treaty: τ - 0.5 (calm period, fast processing)

Maps sequences like Al-Anfal (fast τ) → At-Tawbah (slow τ, legal precision)
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
from typing import Dict, List, Tuple, Optional, Set
from dataclasses import dataclass, field
from enum import Enum
import json
import math


class EventIntensity(Enum):
    """Intensity levels of revelation events."""
    CALM = "calm"                    # Normal revelation
    MODERATE = "moderate"            # Regular guidance
    SIGNIFICANT = "significant"      # Important ruling
    MAJOR = "major"                  # Major event (Hijra, battle)
    CRITICAL = "critical"            # Critical revelation (final verses)


@dataclass
class RevelationEvent:
    """Event that influences revelation timing."""
    event_id: str
    event_type: str  # "hijra", "battle", "treaty", "death", "marriage", etc.
    intensity: EventIntensity
    timestamp: float  # Years since first revelation
    duration: float   # How long the influence lasts
    affected_verses: List[str] = field(default_factory=list)
    
    def to_dict(self) -> dict:
        return {
            "event_id": self.event_id,
            "event_type": self.event_type,
            "intensity": self.intensity.value,
            "timestamp": self.timestamp,
            "duration": self.duration,
            "affected_verses": self.affected_verses
        }


class LiquidTimeConstant(nn.Module):
    """
    Liquid Time-Constant (LTC) cell for revelation modeling.
    
    Based on "Liquid Time-constant Networks" (Hasani et al., 2021).
    
    Key equation:
    dx/dt = -[1/τ + f(x, I, t)] * x + g(x, I, t)
    
    Where τ is modulated by event intensity.
    """
    
    def __init__(
        self,
        input_dim: int,
        hidden_dim: int,
        base_time_constant: float = 1.0,
        num_units: int = 16
    ):
        super().__init__()
        self.input_dim = input_dim
        self.hidden_dim = hidden_dim
        self.base_time_constant = base_time_constant
        self.num_units = num_units
        
        # Input processing
        self.input_gate = nn.Linear(input_dim, num_units)
        self.hidden_gate = nn.Linear(hidden_dim, num_units)
        
        # Time constant modulation
        self.tau_modulator = nn.Sequential(
            nn.Linear(input_dim + hidden_dim, num_units),
            nn.Softplus()  # Ensure positive time constants
        )
        
        # State update
        self.state_update = nn.Sequential(
            nn.Linear(input_dim + hidden_dim, num_units),
            nn.Tanh()
        )
        
        # Event intensity embedding
        self.intensity_embedding = nn.Embedding(5, hidden_dim)
    
    def forward(
        self,
        x: torch.Tensor,
        h: torch.Tensor,
        event_intensity: torch.Tensor,
        dt: float = 1.0
    ) -> torch.Tensor:
        """
        Forward pass through LTC cell.
        
        Args:
            x: Input (verse embedding) at current timestep
            h: Hidden state (community consciousness)
            event_intensity: Current event intensity (0-4)
            dt: Time step size
        """
        # Get time constant modulation from input and hidden state
        concat = torch.cat([x, h], dim=-1)
        tau_mod = self.tau_modulator(concat)
        
        # Modulate base time constant by event intensity
        intensity_emb = self.intensity_embedding(event_intensity)
        intensity_factor = 1.0 + torch.mean(intensity_emb, dim=-1, keepdim=True)
        
        # Effective time constant
        tau = self.base_time_constant * tau_mod * intensity_factor
        
        # Compute state update
        state_delta = self.state_update(concat)
        
        # LTC update rule (Euler discretization)
        # dx/dt = -[1/τ + f(x)] * x + g(x)
        decay = 1.0 / (tau + 1e-6)
        dh = (-decay * h + state_delta) * dt
        
        # Update hidden state
        h_new = h + dh
        
        return h_new


class LiquidRevelationNetwork(nn.Module):
    """
    Complete Liquid Revelation Network for modeling
    23-year revelation sequence with event-driven dynamics.
    """
    
    def __init__(
        self,
        verse_embedding_dim: int = 256,
        hidden_dim: int = 128,
        num_ltc_units: int = 32,
        num_surahs: int = 114
    ):
        super().__init__()
        
        # Verse embedding
        self.verse_embedding = nn.Embedding(6337, verse_embedding_dim)  # 6236 verses + padding
        
        # Liquid Time-Constant layers
        self.ltc1 = LiquidTimeConstant(verse_embedding_dim, hidden_dim, num_units=num_ltc_units)
        self.ltc2 = LiquidTimeConstant(hidden_dim, hidden_dim, num_units=num_ltc_units // 2)
        
        # Surah-level time constants
        self.surah_time_constants = nn.Parameter(torch.ones(num_surahs))
        
        # Output layers
        self.revelation_classifier = nn.Linear(hidden_dim, 2)  # Meccan/Medinan
        self.thematic_encoder = nn.Linear(hidden_dim, 10)  # 10 thematic categories
        self.legal_precision_head = nn.Linear(hidden_dim, 5)  # Legal precision score
    
    def forward(
        self,
        verse_indices: torch.Tensor,
        event_intensities: torch.Tensor,
        surah_indices: Optional[torch.Tensor] = None,
        time_steps: Optional[torch.Tensor] = None
    ) -> Dict[str, torch.Tensor]:
        """
        Forward pass through LRN.
        
        Args:
            verse_indices: Sequence of verse indices
            event_intensities: Event intensity at each timestep
            surah_indices: Optional surah indices for time constant modulation
            time_steps: Optional actual time steps
        """
        batch_size, seq_len = verse_indices.shape
        
        # Initialize hidden state (community consciousness at t=0)
        h = torch.zeros(batch_size, self.ltc1.hidden_dim, device=verse_indices.device)
        h2 = torch.zeros(batch_size, self.ltc2.hidden_dim, device=verse_indices.device)
        
        # Process sequence
        hidden_states = []
        for t in range(seq_len):
            # Get verse embedding
            x = self.verse_embedding(verse_indices[:, t])
            
            # Get event intensity
            intensity = event_intensities[:, t] if event_intensities.dim() > 1 else event_intensities
            
            # LTC layer 1
            h = self.ltc1(x, h, intensity)
            
            # LTC layer 2
            h2 = self.ltc2(h, h2, intensity)
            
            hidden_states.append(h2.unsqueeze(1))
        
        # Concatenate all hidden states
        H = torch.cat(hidden_states, dim=1)
        
        # Apply surah-specific time constant modulation
        if surah_indices is not None:
            surah_tau = self.surah_time_constants[surah_indices]
            H = H * surah_tau.unsqueeze(-1)
        
        # Output heads
        revelation_type = self.revelation_classifier(H)
        thematic = self.thematic_encoder(H)
        legal_precision = self.legal_precision_head(H)
        
        return {
            "hidden_states": H,
            "revelation_type": revelation_type,
            "thematic": thematic,
            "legal_precision": legal_precision
        }
    
    def compute_revelation_flow(
        self,
        verse_sequence: List[int],
        event_sequence: List[EventIntensity]
    ) -> Dict:
        """
        Compute revelation flow for a sequence.
        
        Returns community consciousness trajectory.
        """
        self.eval()
        
        # Convert to tensors
        verses = torch.tensor([verse_sequence])
        events = torch.tensor([[e.value for e in event_sequence]])
        
        with torch.no_grad():
            outputs = self.forward(verses, events)
        
        # Extract trajectory
        hidden_trajectory = outputs["hidden_states"][0]
        
        # Compute statistics
        trajectory_stats = {
            "mean_activation": hidden_trajectory.mean().item(),
            "activation_variance": hidden_trajectory.var().item(),
            "final_state_norm": hidden_trajectory[-1].norm().item(),
            "state_change_rate": torch.diff(hidden_trajectory, dim=0).norm(dim=-1).mean().item()
        }
        
        return {
            "trajectory": hidden_trajectory.cpu().numpy(),
            "stats": trajectory_stats
        }


class RevelationEventScheduler:
    """
    Schedule revelation events and compute intensity timeline.
    """
    
    def __init__(self):
        self.events: List[RevelationEvent] = []
        
        # Default intensity mapping
        self.intensity_map = {
            "hijra": EventIntensity.MAJOR,
            "battle": EventIntensity.MAJOR,
            "treaty": EventIntensity.MODERATE,
            "death": EventIntensity.SIGNIFICANT,
            "marriage": EventIntensity.MODERATE,
            "migration": EventIntensity.SIGNIFICANT,
            "revelation_start": EventIntensity.CRITICAL,
            "final_revelation": EventIntensity.CRITICAL,
        }
    
    def add_event(self, event: RevelationEvent):
        """Add revelation event."""
        self.events.append(event)
    
    def get_intensity_at_time(self, timestamp: float) -> EventIntensity:
        """Get event intensity at a given time."""
        active_intensities = []
        
        for event in self.events:
            if event.timestamp <= timestamp <= event.timestamp + event.duration:
                active_intensities.append(event.intensity)
        
        if not active_intensities:
            return EventIntensity.CALM
        
        # Return maximum active intensity
        intensity_values = {
            EventIntensity.CALM: 0,
            EventIntensity.MODERATE: 1,
            EventIntensity.SIGNIFICANT: 2,
            EventIntensity.MAJOR: 3,
            EventIntensity.CRITICAL: 4
        }
        
        max_intensity = max(active_intensities, key=lambda x: intensity_values[x])
        return max_intensity
    
    def build_timeline(
        self,
        start_year: float = 0,
        end_year: float = 23,
        resolution: float = 0.1
    ) -> List[Tuple[float, EventIntensity]]:
        """Build intensity timeline."""
        timeline = []
        
        t = start_year
        while t <= end_year:
            intensity = self.get_intensity_at_time(t)
            timeline.append((t, intensity))
            t += resolution
        
        return timeline
    
    def export_events(self, filepath: str):
        """Export events to JSON."""
        data = {
            "events": [e.to_dict() for e in self.events],
            "timeline": [
                {"timestamp": t, "intensity": i.value}
                for t, i in self.build_timeline()
            ]
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)


# Example usage
if __name__ == "__main__":
    # Create event scheduler
    scheduler = RevelationEventScheduler()
    
    # Add historical events
    events = [
        RevelationEvent("e1", "revelation_start", EventIntensity.CRITICAL, 0.0, 1.0),
        RevelationEvent("e2", "hijra", EventIntensity.MAJOR, 13.0, 2.0),
        RevelationEvent("e3", "battle_badr", EventIntensity.MAJOR, 15.5, 0.5),
        RevelationEvent("e4", "battle_uhud", EventIntensity.MAJOR, 16.0, 0.5),
        RevelationEvent("e5", "treaty_hudaybiyyah", EventIntensity.MODERATE, 18.5, 1.0),
        RevelationEvent("e6", "conquest_mecca", EventIntensity.CRITICAL, 21.0, 1.0),
        RevelationEvent("e7", "final_revelation", EventIntensity.CRITICAL, 22.5, 0.5),
    ]
    
    for event in events:
        scheduler.add_event(event)
    
    # Build timeline
    timeline = scheduler.build_timeline()
    
    print("=== Liquid Revelation Network ===\n")
    print("Event Timeline:")
    for t, intensity in timeline[::20]:  # Sample every 2 years
        print(f"  Year {t:.1f}: {intensity.value}")
    
    # Create and test LRN model
    model = LiquidRevelationNetwork(
        verse_embedding_dim=64,
        hidden_dim=32,
        num_ltc_units=8
    )
    
    # Simulate verse sequence
    verse_seq = torch.randint(1, 6237, (1, 20))
    event_seq = torch.randint(0, 5, (1, 20))
    
    outputs = model.forward(verse_seq, event_seq)
    
    print(f"\nModel Outputs:")
    print(f"  Hidden states shape: {outputs['hidden_states'].shape}")
    print(f"  Revelation type shape: {outputs['revelation_type'].shape}")
    
    # Compute revelation flow
    verse_indices = list(range(1, 21))
    event_intensities = [EventIntensity.CALM] * 10 + [EventIntensity.MAJOR] * 10
    
    flow = model.compute_revelation_flow(verse_indices, event_intensities)
    
    print(f"\nRevelation Flow Stats:")
    for key, value in flow["stats"].items():
        print(f"  {key}: {value:.4f}")
    
    # Export events
    scheduler.export_events("revelation_events.json")
    print("\nEvents exported to revelation_events.json")
