"""
Tier 2, Project 1: Quantum Tafsir Model (Density Matrix)
=========================================================
Multiple interpretations as quantum superposition.

Key Concepts:
- Density matrix ρ over {|literal⟩, |metaphorical⟩, |legal⟩, |spiritual⟩, |prophetic⟩}
- Tafasir schools = POVMs (Positive Operator-Valued Measures)
- Incompatible tafasir = non-commuting observables
- Interference terms preserve multiple meanings simultaneously

Example: Q 55:19-20 "مَرَجَ الْبَحْرَيْنِ" preserves both 
ocean-mixing and life-creation meanings with interference.
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
from typing import Dict, List, Tuple, Optional, Set
from dataclasses import dataclass, field
from enum import Enum
import json
import math


class InterpretationBasis(Enum):
    """Basis states for tafsir superposition."""
    LITERAL = "literal"           # ظاهر (Zahir)
    METAPHORICAL = "metaphorical" # مجاز (Majaz)
    LEGAL = "legal"               # أحكام (Ahkam)
    SPIRITUAL = "spiritual"       # إشارات (Isharat)
    PROPHETIC = "prophetic"       # نبوة (Nubuwwah)
    COSMOLOGICAL = "cosmological" # كونيات (Kawniyyat)
    ESCHATOLOGICAL = "eschatological" # أخرويات (Ukhrawiyyat)


@dataclass
class TafsirState:
    """Quantum state representation of a tafsir interpretation."""
    verse_id: str
    scholar: str
    school: str
    century: int
    
    # Probability amplitudes for each basis state
    amplitudes: Dict[InterpretationBasis, complex] = field(default_factory=dict)
    
    def to_state_vector(self, basis_order: Optional[List[InterpretationBasis]] = None) -> torch.Tensor:
        """Convert to state vector |ψ⟩."""
        if basis_order is None:
            basis_order = list(InterpretationBasis)
        
        state = torch.zeros(len(basis_order), dtype=torch.complex64)
        for i, basis in enumerate(basis_order):
            amp = self.amplitudes.get(basis, complex(0, 0))
            state[i] = complex(amp)
        
        # Normalize
        norm = torch.norm(state)
        if norm > 0:
            state = state / norm
        
        return state
    
    def to_density_matrix(self, basis_order: Optional[List[InterpretationBasis]] = None) -> torch.Tensor:
        """Convert to density matrix ρ = |ψ⟩⟨ψ|."""
        state = self.to_state_vector(basis_order)
        # Outer product: ρ = |ψ⟩⟨ψ|
        rho = torch.outer(state, state.conj())
        return rho


@dataclass
class POVMOperator:
    """
    Positive Operator-Valued Measure for a tafsir school.
    
    Each school "measures" the verse state differently,
    collapsing to different interpretations.
    """
    school_name: str
    operators: Dict[str, torch.Tensor]  # Measurement operators {outcome: E_i}
    
    def measure(self, rho: torch.Tensor) -> Dict[str, float]:
        """
        Perform POVM measurement on density matrix.
        
        Returns probability distribution over outcomes.
        """
        probabilities = {}
        
        for outcome, E_i in self.operators.items():
            # Born rule: p(i) = Tr(E_i ρ)
            prob = torch.trace(E_i @ rho).real
            probabilities[outcome] = max(0, prob.item())
        
        # Normalize
        total = sum(probabilities.values())
        if total > 0:
            probabilities = {k: v/total for k, v in probabilities.items()}
        
        return probabilities


class QuantumTafsirModel(nn.Module):
    """
    Quantum model for tafsir interpretations.
    
    Uses density matrices to represent superposition of meanings
    and POVMs to model different scholarly schools.
    """
    
    def __init__(
        self,
        num_basis_states: int = 7,
        embedding_dim: int = 128
    ):
        super().__init__()
        self.num_basis_states = num_basis_states
        self.basis_order = list(InterpretationBasis)[:num_basis_states]
        
        # State preparation network
        self.state_prep = nn.Sequential(
            nn.Linear(embedding_dim, 256),
            nn.ReLU(),
            nn.Linear(256, num_basis_states * 2),  # Real + imaginary parts
        )
        
        # Unitary evolution (meaning transformation)
        self.unitary_layer = nn.Linear(embedding_dim, num_basis_states ** 2 * 2)
        
        # POVM learning for each school
        self.school_povms = nn.ParameterDict()
        
        # Initialize default POVMs
        self._initialize_school_povms()
    
    def _initialize_school_povms(self):
        """Initialize POVM operators for different schools."""
        schools = ["sunni", "shia", "sufi", "mutazili", "literalist"]
        
        for school in schools:
            # Create POVM elements (positive operators summing to identity)
            povm_elements = {}
            
            for basis in self.basis_order:
                # Random positive semi-definite matrix
                A = torch.randn(self.num_basis_states, self.num_basis_states)
                E = A @ A.t()  # Ensure positive semi-definite
                povm_elements[basis.value] = E
            
            # Normalize to sum to identity
            total = sum(povm_elements.values())
            for k in povm_elements:
                povm_elements[k] = povm_elements[k] @ torch.inverse(total + torch.eye(self.num_basis_states) * 0.1)
            
            # Store as parameter
            for outcome, E in povm_elements.items():
                param_name = f"{school}_{outcome}"
                self.school_povms[param_name] = nn.Parameter(E)
    
    def prepare_state(self, text_embedding: torch.Tensor) -> torch.Tensor:
        """
        Prepare quantum state from text embedding.
        
        Returns density matrix ρ.
        """
        # Get amplitudes
        amplitudes = self.state_prep(text_embedding)
        
        # Split real and imaginary parts
        real_parts = amplitudes[:self.num_basis_states]
        imag_parts = amplitudes[self.num_basis_states:]
        
        # Create complex state vector
        state = torch.complex(real_parts, imag_parts)
        
        # Normalize
        state = state / torch.norm(state)
        
        # Create density matrix
        rho = torch.outer(state, state.conj())
        
        return rho
    
    def apply_unitary(self, rho: torch.Tensor, context_embedding: torch.Tensor) -> torch.Tensor:
        """
        Apply unitary transformation based on context.
        
        Models how context changes interpretation.
        """
        # Generate unitary matrix from context
        U_params = self.unitary_layer(context_embedding)
        U_real = U_params[:self.num_basis_states ** 2].view(self.num_basis_states, self.num_basis_states)
        U_imag = U_params[self.num_basis_states ** 2:].view(self.num_basis_states, self.num_basis_states)
        U = torch.complex(U_real, U_imag)
        
        # Make unitary: U @ U† = I (approximately)
        U = (U + U.conj().t()) / 2  # Hermitian
        U = torch.matrix_exp(U * 1j)  # Unitary
        
        # Apply: ρ' = U ρ U†
        rho_transformed = U @ rho @ U.conj().t()
        
        return rho_transformed
    
    def measure(
        self,
        rho: torch.Tensor,
        school: str
    ) -> Dict[str, float]:
        """
        Measure density matrix using school-specific POVM.
        
        Returns probability distribution over interpretation outcomes.
        """
        probabilities = {}
        
        for basis in self.basis_order:
            param_name = f"{school}_{basis.value}"
            if param_name in self.school_povms:
                E_i = self.school_povms[param_name]
                # Born rule: p(i) = Tr(E_i ρ)
                prob = torch.trace(E_i @ rho).real
                probabilities[basis.value] = max(0, prob.item())
        
        # Normalize
        total = sum(probabilities.values())
        if total > 0:
            probabilities = {k: v/total for k, v in probabilities.items()}
        
        return probabilities
    
    def compute_interference(
        self,
        rho: torch.Tensor,
        basis1: InterpretationBasis,
        basis2: InterpretationBasis
    ) -> float:
        """
        Compute interference term between two basis states.
        
        Non-zero interference = meanings are in superposition,
        not just classical mixture.
        """
        i = self.basis_order.index(basis1)
        j = self.basis_order.index(basis2)
        
        # Off-diagonal element represents interference
        interference = rho[i, j].real
        
        return interference.item()
    
    def check_compatibility(
        self,
        school1: str,
        school2: str,
        rho: torch.Tensor
    ) -> Dict:
        """
        Check if two schools' interpretations are compatible.
        
        Compatible = commuting observables
        Incompatible = non-commuting (uncertainty principle applies)
        """
        # Build POVM operators for each school
        povm1 = {}
        povm2 = {}
        
        for basis in self.basis_order:
            p1_name = f"{school1}_{basis.value}"
            p2_name = f"{school2}_{basis.value}"
            
            if p1_name in self.school_povms:
                povm1[basis.value] = self.school_povms[p1_name]
            if p2_name in self.school_povms:
                povm2[basis.value] = self.school_povms[p2_name]
        
        # Compute commutator [E1, E2] = E1 E2 - E2 E1
        commutator_norm = 0
        num_comparisons = 0
        
        for outcome1 in povm1:
            for outcome2 in povm2:
                E1 = povm1[outcome1]
                E2 = povm2[outcome2]
                
                commutator = E1 @ E2 - E2 @ E1
                commutator_norm += torch.norm(commutator).item()
                num_comparisons += 1
        
        avg_commutator = commutator_norm / max(num_comparisons, 1)
        
        # Compatibility score (1 = fully compatible, 0 = incompatible)
        compatibility = 1.0 / (1.0 + avg_commutator)
        
        return {
            "school1": school1,
            "school2": school2,
            "commutator_norm": avg_commutator,
            "compatibility": compatibility,
            "compatible": compatibility > 0.8
        }
    
    def von_neumann_entropy(self, rho: torch.Tensor) -> float:
        """
        Compute von Neumann entropy S(ρ) = -Tr(ρ log ρ).
        
        Measures interpretive uncertainty/diversity.
        High entropy = many equally valid interpretations
        Low entropy = consensus on one interpretation
        """
        # Get eigenvalues of ρ
        eigenvalues = torch.linalg.eigvalsh(rho)
        
        # Filter positive eigenvalues (numerical stability)
        eigenvalues = eigenvalues[eigenvalues > 1e-10]
        
        # Compute entropy
        entropy = -torch.sum(eigenvalues * torch.log(eigenvalues))
        
        return entropy.item()
    
    def fidelity(self, rho1: torch.Tensor, rho2: torch.Tensor) -> float:
        """
        Compute fidelity F(ρ1, ρ2) = Tr(√(√ρ1 ρ2 √ρ1))².
        
        Measures similarity between two interpretations.
        """
        # Simplified fidelity for positive definite matrices
        # F = (Tr(√(√ρ1 ρ2 √ρ1)))²
        
        # Compute √ρ1
        sqrt_rho1 = torch.sqrtm(rho1 + torch.eye(self.num_basis_states) * 1e-6)
        
        # Compute √ρ1 ρ2 √ρ1
        middle = sqrt_rho1 @ rho2 @ sqrt_rho1
        
        # Compute √(middle)
        sqrt_middle = torch.sqrtm(middle + torch.eye(self.num_basis_states) * 1e-6)
        
        # Trace and square
        trace = torch.trace(sqrt_middle).real
        fidelity = trace ** 2
        
        return max(0, min(1, fidelity.item()))


class QuantumTafsirAnalysis:
    """
    High-level analysis using quantum tafsir model.
    """
    
    def __init__(self, model_path: Optional[str] = None):
        self.model = QuantumTafsirModel()
        
        if model_path:
            self.load_model(model_path)
    
    def analyze_verse(
        self,
        verse_id: str,
        text_embedding: torch.Tensor,
        context_embedding: Optional[torch.Tensor] = None
    ) -> Dict:
        """
        Perform complete quantum analysis of a verse.
        """
        # Prepare state
        rho = self.model.prepare_state(text_embedding)
        
        # Apply context if provided
        if context_embedding is not None:
            rho = self.model.apply_unitary(rho, context_embedding)
        
        # Measure from different schools
        school_measurements = {}
        for school in ["sunni", "shia", "sufi", "mutazili", "literalist"]:
            school_measurements[school] = self.model.measure(rho, school)
        
        # Compute entropy
        entropy = self.model.von_neumann_entropy(rho)
        
        # Check school compatibility
        compatibility_matrix = {}
        schools = ["sunni", "shia", "sufi", "mutazili", "literalist"]
        for s1 in schools:
            compatibility_matrix[s1] = {}
            for s2 in schools:
                if s1 != s2:
                    compat = self.model.check_compatibility(s1, s2, rho)
                    compatibility_matrix[s1][s2] = compat["compatibility"]
        
        # Compute interference terms
        interference = {}
        bases = list(InterpretationBasis)[:self.model.num_basis_states]
        for i, b1 in enumerate(bases):
            interference[b1.value] = {}
            for j, b2 in enumerate(bases):
                if i < j:
                    interference[b1.value][b2.value] = self.model.compute_interference(rho, b1, b2)
        
        return {
            "verse_id": verse_id,
            "density_matrix_trace": torch.trace(rho).real.item(),
            "entropy": entropy,
            "school_measurements": school_measurements,
            "compatibility_matrix": compatibility_matrix,
            "interference_terms": interference
        }
    
    def save_model(self, path: str):
        """Save model."""
        torch.save(self.model.state_dict(), path)
    
    def load_model(self, path: str):
        """Load model."""
        self.model.load_state_dict(torch.load(path))
        self.model.eval()


# Example usage
if __name__ == "__main__":
    # Create model
    model = QuantumTafsirModel(num_basis_states=5)
    
    # Mock text embedding
    text_embedding = torch.randn(128)
    context_embedding = torch.randn(128)
    
    # Prepare state
    rho = model.prepare_state(text_embedding)
    
    print("=== Quantum Tafsir Analysis ===\n")
    print(f"Density matrix shape: {rho.shape}")
    print(f"Trace (should be ~1): {torch.trace(rho).real.item():.4f}")
    
    # Apply context
    rho_context = model.apply_unitary(rho, context_embedding)
    
    # Measure from different schools
    print("\n=== School Measurements ===")
    for school in ["sunni", "sufi", "literalist"]:
        probs = model.measure(rho_context, school)
        print(f"\n{school.upper()}:")
        for outcome, prob in probs.items():
            print(f"  {outcome}: {prob:.4f}")
    
    # Compute entropy
    entropy = model.von_neumann_entropy(rho_context)
    print(f"\n=== Entropy ===")
    print(f"Von Neumann Entropy: {entropy:.4f}")
    
    # Check compatibility
    print("\n=== School Compatibility ===")
    compat = model.check_compatibility("sunni", "sufi", rho_context)
    print(f"Sunni-Sufi compatibility: {compat['compatibility']:.4f}")
    print(f"Compatible: {compat['compatible']}")
    
    # Compute interference
    print("\n=== Interference Terms ===")
    interference = model.compute_interference(
        rho_context,
        InterpretationBasis.LITERAL,
        InterpretationBasis.METAPHORICAL
    )
    print(f"Literal-Metaphorical interference: {interference:.4f}")
    print(f"Superposition present: {abs(interference) > 0.01}")
