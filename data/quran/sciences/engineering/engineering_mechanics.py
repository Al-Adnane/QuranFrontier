"""
Engineering Mechanics Module - Quranic Principles
================================================
Implements mechanical systems from Quranic engineering examples.

Quranic References:
- Q27:40: Movement of the throne (Arsh) - mechanical systems
- Q27:44: Table movement by Asif (mechanical engineering feat)
- Q29:41: Structures and architectural mechanics
- Q105: Forces overcoming obstacles

This module covers classical mechanics: forces, torques, levers, pulleys,
and momentum conservation.
"""

from dataclasses import dataclass
from typing import Dict, List, Tuple, Optional
import math


@dataclass
class Force:
    """Force vector representation"""
    magnitude: float  # Newtons
    direction: float  # Degrees from horizontal
    x_component: Optional[float] = None
    y_component: Optional[float] = None

    def __post_init__(self):
        """Calculate components if not provided"""
        rad = math.radians(self.direction)
        self.x_component = self.magnitude * math.cos(rad)
        self.y_component = self.magnitude * math.sin(rad)


class MechanicalSystems:
    """
    Mechanical systems based on Quranic engineering examples.

    References:
    - Q27:40: Throne movement (Arsh)
    - Q27:44: Table movement by Asif
    - Q29:41: Structural mechanics
    """

    # Gravity constant
    g = 9.81  # m/s²

    def __init__(self):
        """Initialize mechanical systems framework"""
        self.analysis_results = {}

    def force_equilibrium(self, forces: List[Dict]) -> Dict:
        """
        Analyze force equilibrium for static structures.

        For equilibrium: ΣF_x = 0 and ΣF_y = 0

        Args:
            forces: List of forces as dicts with 'magnitude' and 'direction'

        Returns:
            Equilibrium analysis results

        Reference: Q27:44 - Table support and equilibrium
        """
        if not forces:
            raise ValueError("At least one force must be provided")

        force_objects = []
        for f in forces:
            force_objects.append(Force(
                magnitude=f['magnitude'],
                direction=f['direction']
            ))

        # Sum components
        sum_x = sum(f.x_component for f in force_objects)
        sum_y = sum(f.y_component for f in force_objects)

        # Magnitude and direction of resultant
        resultant_magnitude = math.sqrt(sum_x ** 2 + sum_y ** 2)

        if resultant_magnitude != 0:
            resultant_direction = math.degrees(math.atan2(sum_y, sum_x))
        else:
            resultant_direction = 0

        # Equilibrium check
        tolerance = 1e-6  # Allow small numerical errors
        is_equilibrium = abs(sum_x) < tolerance and abs(sum_y) < tolerance

        return {
            "force_count": len(force_objects),
            "sum_x_n": sum_x,
            "sum_y_n": sum_y,
            "resultant_magnitude_n": resultant_magnitude,
            "resultant_direction_degrees": resultant_direction,
            "is_in_equilibrium": is_equilibrium,
            "equilibrium_status": "In equilibrium" if is_equilibrium else f"Out of equilibrium - Resultant: {resultant_magnitude:.2f} N",
            "structural_stability": "Stable" if is_equilibrium else "Unstable - external force required"
        }

    def torque_calculation(self, force_magnitude: float, perpendicular_distance: float,
                          force_direction: str = "clockwise") -> Dict:
        """
        Calculate torque (moment) about a point.

        Torque (τ) = Force × Perpendicular Distance
        τ = r × F (vector cross product, magnitude = r × F × sin(θ))

        Args:
            force_magnitude: Force magnitude in Newtons
            perpendicular_distance: Perpendicular distance from pivot in meters
            force_direction: 'clockwise' or 'counterclockwise'

        Returns:
            Torque analysis

        Reference: Q27:40 - Forces producing rotation
        """
        torque = force_magnitude * perpendicular_distance

        # Sign convention: positive = counterclockwise, negative = clockwise
        if force_direction.lower() == "counterclockwise":
            torque_signed = torque
        else:
            torque_signed = -torque

        # Rotational effect assessment
        if torque < 10:
            effect = "Minimal rotational effect"
        elif torque < 100:
            effect = "Moderate rotational effect"
        elif torque < 1000:
            effect = "Significant rotational effect"
        else:
            effect = "Strong rotational effect"

        return {
            "force_magnitude_n": force_magnitude,
            "perpendicular_distance_m": perpendicular_distance,
            "force_direction": force_direction,
            "torque_nm": torque,
            "torque_signed_nm": torque_signed,
            "rotational_effect": effect
        }

    def lever_mechanics(self, effort_force: float, effort_arm: float,
                       load_force: float = None) -> Dict:
        """
        Analyze lever mechanics and mechanical advantage.

        Mechanical Advantage (MA) = Effort Arm / Load Arm
        Also: MA = Load / Effort (if balanced)

        Lever classes:
        - Class 1 (Fulcrum between): Seesaw
        - Class 2 (Load between): Wheelbarrow
        - Class 3 (Effort between): Tweezers

        Args:
            effort_force: Applied force in Newtons
            effort_arm: Distance from effort to fulcrum in meters
            load_force: Weight to be lifted (if not provided, calculated)

        Returns:
            Lever analysis with mechanical advantage

        Reference: Q27:44 - Moving the table (mechanical advantage)
        """
        # If load force not provided, assume balanced lever
        if load_force is None:
            # Assume effort arm = 2 × load arm (typical)
            load_arm = effort_arm / 2
            load_force = (effort_force * effort_arm) / load_arm if load_arm > 0 else effort_force
        else:
            # Calculate load arm from balance equation
            load_arm = (effort_force * effort_arm) / load_force if load_force > 0 else effort_arm

        # Mechanical advantage
        ma = effort_arm / load_arm if load_arm > 0 else 1

        # Ideal vs actual (accounting for friction losses)
        actual_ma_efficiency = 0.85  # ~15% loss to friction
        actual_load = effort_force * effort_arm * actual_ma_efficiency / load_arm if load_arm > 0 else 0

        # Velocity ratio (inverse of MA for ideal)
        velocity_ratio = 1 / ma if ma > 0 else 0

        # Lever classification
        if effort_arm > load_arm:
            lever_class = "Class 1 or 2 (Mechanical advantage > 1, load amplified)"
        elif effort_arm == load_arm:
            lever_class = "Balanced lever (MA = 1, force only direction changed)"
        else:
            lever_class = "Class 3 (Mechanical disadvantage, speed/distance amplified)"

        return {
            "effort_force_n": effort_force,
            "effort_arm_m": effort_arm,
            "load_force_n": load_force,
            "load_arm_m": load_arm,
            "mechanical_advantage": ma,
            "mechanical_advantage_type": lever_class,
            "actual_load_capability_n": actual_load,
            "actual_ma_with_friction": actual_ma_efficiency * ma,
            "velocity_ratio": velocity_ratio,
            "work_input_j": effort_force * effort_arm,
            "work_output_j": load_force * load_arm
        }

    def pulley_systems(self, load_weight: float, number_of_pulleys: int = 1,
                      is_fixed: bool = True) -> Dict:
        """
        Analyze pulley systems and mechanical advantage.

        Fixed pulley: MA = 1 (changes direction only)
        Movable pulley: MA = 2 (halves required force)
        Compound system: MA = number of rope segments supporting load

        Args:
            load_weight: Weight in Newtons
            number_of_pulleys: Number of pulleys (fixed or movable)
            is_fixed: True if fixed pulley, False if movable system

        Returns:
            Pulley system analysis

        Reference: Q27:44 - Moving the table (pulley system possible)
        """
        # Mechanical advantage calculations
        if is_fixed and number_of_pulleys == 1:
            # Single fixed pulley
            mechanical_advantage = 1
            effort_force = load_weight
            distance_ratio = 1
            pulley_type = "Single fixed pulley (direction change only)"
        elif not is_fixed and number_of_pulleys == 1:
            # Single movable pulley
            mechanical_advantage = 2
            effort_force = load_weight / 2
            distance_ratio = 2  # Rope moves 2x load distance
            pulley_type = "Single movable pulley"
        else:
            # Multiple pulleys (block and tackle)
            # MA typically equals number of supporting rope segments
            mechanical_advantage = number_of_pulleys * (2 if not is_fixed else 1)
            effort_force = load_weight / mechanical_advantage
            distance_ratio = mechanical_advantage
            pulley_type = f"Block and tackle ({number_of_pulleys} pulleys)"

        # Account for friction (approx 5% loss per pulley)
        friction_loss = 0.05 * (number_of_pulleys - 1)
        actual_ma = mechanical_advantage * (1 - friction_loss)
        actual_effort = load_weight / actual_ma

        # Rope requirements
        rope_length_ratio = distance_ratio

        return {
            "load_weight_n": load_weight,
            "number_of_pulleys": number_of_pulleys,
            "pulley_configuration": pulley_type,
            "ideal_mechanical_advantage": mechanical_advantage,
            "actual_mechanical_advantage": actual_ma,
            "ideal_effort_force_n": effort_force,
            "actual_effort_force_n": actual_effort,
            "distance_mechanical_ratio": distance_ratio,
            "friction_loss_percent": friction_loss * 100,
            "effort_reduction": f"{(1 - (actual_effort / load_weight)) * 100:.1f}%",
            "rope_length_multiplier": rope_length_ratio
        }

    def momentum_conservation(self, object1_mass: float, object1_velocity: float,
                            object2_mass: float = None,
                            object2_initial_velocity: float = None) -> Dict:
        """
        Apply conservation of momentum principle.

        Momentum: p = m × v
        Conservation: p_initial = p_final
        For collision: m₁v₁ + m₂v₂ = (m₁ + m₂)v_final (perfectly inelastic)

        Args:
            object1_mass: Mass of first object in kg
            object1_velocity: Initial velocity of object 1 in m/s
            object2_mass: Mass of second object (optional)
            object2_initial_velocity: Initial velocity of object 2

        Returns:
            Momentum analysis

        Reference: Q27:40 - Movement and force conservation
        """
        # Single object momentum
        momentum_1 = object1_mass * object1_velocity

        if object2_mass is None:
            return {
                "object": "Single object",
                "mass_kg": object1_mass,
                "velocity_m_s": object1_velocity,
                "momentum_kg_m_s": momentum_1,
                "kinetic_energy_j": 0.5 * object1_mass * (object1_velocity ** 2)
            }

        # Two object system
        if object2_initial_velocity is None:
            object2_initial_velocity = 0

        momentum_2 = object2_mass * object2_initial_velocity
        total_initial_momentum = momentum_1 + momentum_2

        # Perfectly inelastic collision (objects stick together)
        combined_mass = object1_mass + object2_mass
        final_velocity = total_initial_momentum / combined_mass if combined_mass > 0 else 0

        # Kinetic energy (inelastic collision has energy loss)
        ke_initial_1 = 0.5 * object1_mass * (object1_velocity ** 2)
        ke_initial_2 = 0.5 * object2_mass * (object2_initial_velocity ** 2)
        ke_initial_total = ke_initial_1 + ke_initial_2

        ke_final = 0.5 * combined_mass * (final_velocity ** 2)

        energy_loss = ke_initial_total - ke_final
        energy_loss_percent = (energy_loss / ke_initial_total * 100) if ke_initial_total > 0 else 0

        # Impact assessment
        impulse = object1_mass * object1_velocity
        if impulse < 100:
            impact = "Minor impact"
        elif impulse < 1000:
            impact = "Moderate impact"
        elif impulse < 10000:
            impact = "Significant impact"
        else:
            impact = "Severe impact"

        return {
            "object_1_mass_kg": object1_mass,
            "object_1_initial_velocity_m_s": object1_velocity,
            "object_1_initial_momentum_kg_m_s": momentum_1,
            "object_2_mass_kg": object2_mass,
            "object_2_initial_velocity_m_s": object2_initial_velocity,
            "object_2_initial_momentum_kg_m_s": momentum_2,
            "total_initial_momentum_kg_m_s": total_initial_momentum,
            "combined_mass_kg": combined_mass,
            "final_velocity_m_s": final_velocity,
            "final_momentum_kg_m_s": total_initial_momentum,  # Conserved
            "initial_kinetic_energy_j": ke_initial_total,
            "final_kinetic_energy_j": ke_final,
            "energy_loss_j": energy_loss,
            "energy_loss_percent": energy_loss_percent,
            "collision_type": "Perfectly inelastic (objects combine)",
            "impact_severity": impact,
            "momentum_conserved": abs(total_initial_momentum - (combined_mass * final_velocity)) < 1e-6
        }

    def simple_machines_comparison(self) -> Dict:
        """
        Compare all six simple machines.

        Returns:
            Comparison table for all simple machines

        Reference: Q27:44 - Technology for moving the table
        """
        return {
            "machines": {
                "lever": {
                    "description": "Rigid rod pivoting on fulcrum",
                    "mechanical_advantage": "Effort arm / Load arm",
                    "application": "Moving objects, prying",
                    "quranic_context": "Q27:44 - Moving the table"
                },
                "inclined_plane": {
                    "description": "Sloped surface for raising loads",
                    "mechanical_advantage": "Length / Height (L/H)",
                    "application": "Moving heavy objects uphill",
                    "quranic_context": "Q25:48-49 - Lifting water"
                },
                "wedge": {
                    "description": "Inclined plane moving through material",
                    "mechanical_advantage": "Length / Thickness (L/t)",
                    "application": "Splitting, cutting",
                    "quranic_context": "Q105 - Overwhelming forces"
                },
                "pulley": {
                    "description": "Wheel with grooved rim for rope",
                    "mechanical_advantage": "Number of supporting segments",
                    "application": "Lifting, direction change",
                    "quranic_context": "Q27:40 - Throne movement systems"
                },
                "screw": {
                    "description": "Inclined plane wrapped around cylinder",
                    "mechanical_advantage": "2πR / Pitch",
                    "application": "Fastening, precise adjustment",
                    "quranic_context": "Engineering precision"
                },
                "wheel_and_axle": {
                    "description": "Wheel rotating on central axle",
                    "mechanical_advantage": "Wheel radius / Axle radius",
                    "application": "Rotation amplification, transportation",
                    "quranic_context": "Q27:44 - Movement mechanisms"
                }
            }
        }


def demonstrate_table_movement():
    """Demonstrate Q27:44 table movement mechanics"""
    mechanics = MechanicalSystems()

    print("=" * 60)
    print("Q27:44 TABLE MOVEMENT ANALYSIS")
    print("=" * 60)

    # Assume table mass 500 kg at distance 2m from fulcrum
    lever = mechanics.lever_mechanics(
        effort_force=10000.0,  # 10 kN effort
        effort_arm=3.0,  # 3m effort arm
        load_force=500 * 9.81  # 500 kg table
    )

    print(f"Effort Force: {lever['effort_force_n']:.0f} N")
    print(f"Effort Arm: {lever['effort_arm_m']:.1f} m")
    print(f"Load Weight: {lever['load_force_n']:.0f} N ({lever['load_force_n']/9.81:.0f} kg)")
    print(f"Load Arm: {lever['load_arm_m']:.2f} m")
    print(f"Mechanical Advantage: {lever['mechanical_advantage']:.2f}")
    print(f"Lever Classification: {lever['mechanical_advantage_type']}")
    print()


def demonstrate_pulley_system():
    """Demonstrate pulley system for lifting"""
    mechanics = MechanicalSystems()

    print("=" * 60)
    print("PULLEY SYSTEM ANALYSIS")
    print("=" * 60)

    # Block and tackle with 4 pulleys
    result = mechanics.pulley_systems(
        load_weight=5000.0,  # 5 kN load
        number_of_pulleys=4,
        is_fixed=False
    )

    print(f"Load Weight: {result['load_weight_n']:.0f} N")
    print(f"Pulley Configuration: {result['pulley_configuration']}")
    print(f"Ideal Mechanical Advantage: {result['ideal_mechanical_advantage']:.1f}")
    print(f"Actual Mechanical Advantage: {result['actual_mechanical_advantage']:.2f}")
    print(f"Effort Required: {result['actual_effort_force_n']:.0f} N")
    print(f"Friction Loss: {result['friction_loss_percent']:.1f}%")
    print()


if __name__ == "__main__":
    demonstrate_table_movement()
    demonstrate_pulley_system()
