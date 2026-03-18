"""
Engineering Optimization Module - Quranic Principles
==================================================
Implements resource optimization from Quranic principles.

Quranic References:
- Q25:67: "Those who, when they spend, are neither extravagant nor parsimonious"
- Q2:261: Doubling benefits through efficient resources
- Q21:78-79: Optimal water system design
- Q67:15: "He has made the earth subservient to you"

This module covers linear programming, cost-benefit analysis, efficiency
optimization, waste minimization, and sustainability assessment.
"""

from dataclasses import dataclass
from typing import Dict, List, Tuple, Optional
import math


@dataclass
class Resource:
    """Resource specification"""
    name: str
    quantity_available: float
    unit: str
    cost_per_unit: float
    efficiency_factor: float  # How much output per unit


@dataclass
class Constraint:
    """Optimization constraint"""
    name: str
    resource_limit: float
    priority: int  # 1 = critical, 2 = important, 3 = nice to have


class OptimizationFramework:
    """
    Resource optimization based on Quranic principles.

    References:
    - Q25:67: Balanced resource use
    - Q2:261: Efficiency and return
    - Q21:78-79: Optimal system design
    """

    def __init__(self):
        """Initialize optimization framework"""
        self.optimization_results = {}

    def resource_allocation(self, resources: List[Dict],
                          constraints: Dict[str, float],
                          objective: str = "maximize_output") -> Dict:
        """
        Allocate resources optimally within constraints.

        Linear programming approach:
        Maximize/Minimize: Z = Σ(c_i × x_i)
        Subject to: Σ(a_ij × x_j) ≤ b_i

        Args:
            resources: List of resource dicts with name, available, cost, efficiency
            constraints: Dict with constraint names and limits
            objective: 'maximize_output' or 'minimize_cost'

        Returns:
            Optimal resource allocation plan

        Reference: Q25:67 - Balanced resource use
        """
        if not resources:
            raise ValueError("At least one resource must be provided")

        # Parse resources
        resource_data = {}
        for r in resources:
            resource_data[r['name']] = {
                'available': r.get('available', 0),
                'cost': r.get('cost_per_unit', 0),
                'efficiency': r.get('efficiency', 1.0),
                'value': r.get('value', 1.0)
            }

        # Efficiency-based allocation (simplified greedy approach)
        # Sort by efficiency/cost ratio
        sorted_resources = sorted(
            resource_data.items(),
            key=lambda x: (x[1]['efficiency'] / (x[1]['cost'] + 0.001)),
            reverse=True
        )

        allocated = {}
        total_cost = 0
        total_output = 0
        budget_used = 0
        budget_limit = constraints.get('budget', float('inf'))
        total_capacity = constraints.get('total_capacity', float('inf'))

        for resource_name, properties in sorted_resources:
            available = properties['available']
            cost = properties['cost']
            efficiency = properties['efficiency']

            # Allocate as much as possible within constraints
            can_afford = int((budget_limit - budget_used) / (cost + 0.001))
            allocation = min(available, can_afford, int(total_capacity - total_output))

            if allocation > 0:
                allocated[resource_name] = {
                    'allocated_units': allocation,
                    'total_cost': allocation * cost,
                    'total_output': allocation * efficiency,
                    'efficiency': efficiency
                }
                budget_used += allocation * cost
                total_output += allocation * efficiency

        # Calculate efficiency metrics
        total_input_cost = sum(v['total_cost'] for v in allocated.values())
        efficiency_ratio = total_output / (total_input_cost + 0.001)

        return {
            "allocation_plan": allocated,
            "total_units_allocated": sum(v['allocated_units'] for v in allocated.values()),
            "total_cost": total_input_cost,
            "total_output": total_output,
            "efficiency_ratio": efficiency_ratio,
            "budget_utilized_percent": (total_input_cost / budget_limit * 100) if budget_limit != float('inf') else 100,
            "cost_per_output_unit": total_input_cost / (total_output + 0.001),
            "objective": objective,
            "optimization_quality": "Excellent" if efficiency_ratio > 10 else "Good" if efficiency_ratio > 5 else "Fair"
        }

    def cost_benefit_analysis(self, options: List[Dict]) -> Dict:
        """
        Compare options using cost-benefit analysis.

        Benefits-to-Cost Ratio = Total Benefits / Total Costs
        Net Benefit = Total Benefits - Total Costs

        Args:
            options: List of option dicts with name, cost, benefits (list)

        Returns:
            Comparative cost-benefit analysis

        Reference: Q2:261 - Doubling benefits through wise decisions
        """
        if not options:
            raise ValueError("At least one option must be provided")

        analysis = {}

        for option in options:
            name = option['name']
            cost = option.get('cost', 0)
            benefits = option.get('benefits', [])
            duration = option.get('duration_years', 1)

            # Calculate total benefit (sum or weighted sum)
            if isinstance(benefits, list):
                total_benefit = sum(benefits) if benefits else 0
            else:
                total_benefit = benefits

            # Calculate metrics
            net_benefit = total_benefit - cost
            benefit_cost_ratio = total_benefit / (cost + 0.001)
            roi = ((total_benefit - cost) / (cost + 0.001)) * 100  # Return on investment
            annual_net_benefit = net_benefit / duration
            breakeven = cost / (total_benefit / duration) if (total_benefit / duration) > 0 else float('inf')

            analysis[name] = {
                'cost': cost,
                'total_benefits': total_benefit,
                'net_benefit': net_benefit,
                'benefit_cost_ratio': benefit_cost_ratio,
                'roi_percent': roi,
                'annual_net_benefit': annual_net_benefit,
                'breakeven_years': breakeven,
                'viability': "Highly viable" if benefit_cost_ratio >= 2.0 else "Viable" if benefit_cost_ratio >= 1.0 else "Not viable"
            }

        # Rank options by benefit/cost ratio
        ranked = sorted(analysis.items(), key=lambda x: x[1]['benefit_cost_ratio'], reverse=True)

        return {
            "detailed_analysis": analysis,
            "ranked_options": [name for name, _ in ranked],
            "best_option": ranked[0][0] if ranked else None,
            "best_ratio": ranked[0][1]['benefit_cost_ratio'] if ranked else 0,
            "recommendation": f"Choose '{ranked[0][0]}'" if ranked else "No viable option"
        }

    def efficiency_maximization(self, inputs: Dict[str, float],
                               outputs: Dict[str, float]) -> Dict:
        """
        Maximize efficiency (output per input).

        Efficiency = Total Output / Total Input
        Productivity = Specific Output Metric / Specific Input Metric

        Args:
            inputs: Dict of input_name: quantity (energy, time, materials, etc.)
            outputs: Dict of output_name: quantity (products, services, benefits)

        Returns:
            Efficiency analysis and improvement suggestions

        Reference: Q67:15 - Making earth subservient (optimal use)
        """
        if not inputs or not outputs:
            raise ValueError("Both inputs and outputs must be provided")

        # Calculate metrics
        total_input = sum(inputs.values())
        total_output = sum(outputs.values())

        efficiency = total_output / total_input if total_input > 0 else 0

        # Per-unit analysis
        efficiency_metrics = {}

        for input_name, input_qty in inputs.items():
            for output_name, output_qty in outputs.items():
                metric_name = f"{output_name}_per_{input_name}"
                metric_value = output_qty / input_qty if input_qty > 0 else 0
                efficiency_metrics[metric_name] = metric_value

        # Identify bottlenecks
        output_per_input_unit = efficiency_metrics
        min_efficiency = min(output_per_input_unit.values()) if output_per_input_unit else 0
        bottleneck = min(output_per_input_unit, key=output_per_input_unit.get) if output_per_input_unit else None

        # Efficiency rating
        if efficiency >= 1.0:
            rating = "Excellent - outputs exceed inputs"
        elif efficiency >= 0.8:
            rating = "Good - acceptable efficiency"
        elif efficiency >= 0.5:
            rating = "Fair - significant losses"
        else:
            rating = "Poor - major efficiency issues"

        # Improvement potential
        current_loss = 1.0 - efficiency
        improvement_potential = current_loss * 100

        return {
            "total_input": total_input,
            "total_output": total_output,
            "overall_efficiency": efficiency,
            "efficiency_rating": rating,
            "efficiency_percent": efficiency * 100,
            "input_breakdown": inputs,
            "output_breakdown": outputs,
            "efficiency_metrics": efficiency_metrics,
            "bottleneck": bottleneck,
            "bottleneck_efficiency": min_efficiency,
            "current_loss_percent": current_loss * 100,
            "improvement_potential_percent": improvement_potential
        }

    def waste_minimization(self, process_inputs: Dict[str, float],
                          useful_outputs: Dict[str, float],
                          disposal_costs: Dict[str, float] = None) -> Dict:
        """
        Analyze and minimize waste in processes.

        Waste = Input - Useful Output
        Waste Ratio = Waste / Input

        Args:
            process_inputs: Dict of input_name: quantity
            useful_outputs: Dict of output_name: quantity
            disposal_costs: Dict of waste_type: cost per unit

        Returns:
            Waste analysis and minimization strategies

        Reference: Q25:67 - No excess waste
        """
        if not process_inputs or not useful_outputs:
            raise ValueError("Both inputs and outputs required")

        if disposal_costs is None:
            disposal_costs = {}

        # Calculate waste
        total_input = sum(process_inputs.values())
        total_useful_output = sum(useful_outputs.values())
        total_waste = total_input - total_useful_output

        waste_ratio = total_waste / total_input if total_input > 0 else 0
        waste_percent = waste_ratio * 100

        # Cost of waste
        total_disposal_cost = 0
        waste_costs_detailed = {}

        for waste_type, cost_per_unit in disposal_costs.items():
            if waste_type in process_inputs:
                waste_of_type = (process_inputs[waste_type] -
                                useful_outputs.get(waste_type, 0))
                cost = waste_of_type * cost_per_unit
                total_disposal_cost += cost
                waste_costs_detailed[waste_type] = {
                    'waste_quantity': waste_of_type,
                    'cost_per_unit': cost_per_unit,
                    'total_cost': cost
                }

        # Waste reduction strategies
        if waste_percent < 5:
            strategy = "Excellent - minimal waste. Focus on continuous improvement."
        elif waste_percent < 15:
            strategy = "Good - acceptable waste. Identify high-waste processes."
        elif waste_percent < 30:
            strategy = "Moderate - significant waste. Implement efficiency measures."
        else:
            strategy = "Poor - excessive waste. Major process redesign needed."

        return {
            "total_input": total_input,
            "total_useful_output": total_useful_output,
            "total_waste": total_waste,
            "waste_ratio": waste_ratio,
            "waste_percent": waste_percent,
            "total_disposal_cost": total_disposal_cost,
            "waste_cost_breakdown": waste_costs_detailed,
            "cost_per_waste_unit": total_disposal_cost / (total_waste + 0.001),
            "waste_reduction_strategy": strategy,
            "potential_savings": f"Reduce waste by {waste_percent:.1f}% to eliminate {total_disposal_cost:.2f} in disposal costs"
        }

    def sustainability_check(self, design: Dict) -> Dict:
        """
        Assess sustainability of design or project.

        Criteria:
        - Environmental impact
        - Resource renewal rate
        - Lifespan vs. resource consumption
        - Scalability

        Args:
            design: Design dict with sustainability parameters

        Returns:
            Sustainability assessment

        Reference: Q67:15 - Earth preservation as responsibility
        """
        if not design:
            raise ValueError("Design specification required")

        # Sustainability scoring (1-10 scale)
        environmental_score = design.get('environmental_impact', 5)  # 1=harmful, 10=beneficial
        renewal_rate = design.get('resource_renewal_rate', 0.5)  # 0-1 (1=fully renewable)
        lifespan_years = design.get('lifespan_years', 5)
        carbon_footprint = design.get('carbon_footprint_kg', 100)  # kg CO2 per unit
        recyclability = design.get('recyclability_percent', 50)  # 0-100
        local_sourcing = design.get('local_sourcing_percent', 30)  # 0-100

        # Composite sustainability index (0-100)
        sustainability_index = (
            (environmental_score / 10) * 20 +  # 20 points
            (renewal_rate * 20) +  # 20 points
            (min(lifespan_years, 10) / 10 * 20) +  # 20 points
            (recyclability / 100 * 20) +  # 20 points
            (local_sourcing / 100 * 20)  # 20 points - capped at 100
        ) / 5  # Average

        # Rating
        if sustainability_index >= 80:
            rating = "Excellent - Highly sustainable design"
        elif sustainability_index >= 60:
            rating = "Good - Sustainable with improvements possible"
        elif sustainability_index >= 40:
            rating = "Fair - Moderate sustainability concerns"
        else:
            rating = "Poor - Major sustainability issues"

        # Recommendations
        recommendations = []
        if environmental_score < 6:
            recommendations.append("Reduce environmental impact")
        if renewal_rate < 0.7:
            recommendations.append("Increase use of renewable resources")
        if lifespan_years < 5:
            recommendations.append("Extend product lifespan")
        if recyclability < 70:
            recommendations.append("Improve material recyclability")
        if local_sourcing < 50:
            recommendations.append("Increase local sourcing")

        return {
            "design_name": design.get('name', 'Unnamed design'),
            "sustainability_index": sustainability_index,
            "sustainability_rating": rating,
            "environmental_score_10": environmental_score,
            "resource_renewal_rate": renewal_rate,
            "product_lifespan_years": lifespan_years,
            "carbon_footprint_kg": carbon_footprint,
            "recyclability_percent": recyclability,
            "local_sourcing_percent": local_sourcing,
            "recommendations": recommendations if recommendations else ["Design meets sustainability goals"],
            "overall_assessment": rating
        }


def demonstrate_resource_allocation():
    """Demonstrate Q25:67 resource allocation"""
    optimizer = OptimizationFramework()

    print("=" * 60)
    print("Q25:67 RESOURCE ALLOCATION OPTIMIZATION")
    print("=" * 60)

    resources = [
        {'name': 'Labor', 'available': 100, 'cost_per_unit': 50, 'efficiency': 5},
        {'name': 'Materials', 'available': 500, 'cost_per_unit': 10, 'efficiency': 3},
        {'name': 'Equipment', 'available': 10, 'cost_per_unit': 500, 'efficiency': 20},
    ]

    constraints = {
        'budget': 10000,
        'total_capacity': 200
    }

    result = optimizer.resource_allocation(resources, constraints)

    print("Optimal Allocation Plan:")
    for resource, allocation in result['allocation_plan'].items():
        print(f"  {resource}: {allocation['allocated_units']:.0f} units (Cost: ${allocation['total_cost']:.0f})")

    print(f"\nTotal Output: {result['total_output']:.0f} units")
    print(f"Total Cost: ${result['total_cost']:.0f}")
    print(f"Efficiency Ratio: {result['efficiency_ratio']:.2f}")
    print()


def demonstrate_sustainability():
    """Demonstrate sustainability assessment"""
    optimizer = OptimizationFramework()

    print("=" * 60)
    print("SUSTAINABILITY ASSESSMENT")
    print("=" * 60)

    design = {
        'name': 'Quranic Water System',
        'environmental_impact': 9,
        'resource_renewal_rate': 0.95,
        'lifespan_years': 50,
        'carbon_footprint_kg': 500,
        'recyclability_percent': 85,
        'local_sourcing_percent': 80
    }

    result = optimizer.sustainability_check(design)

    print(f"Design: {result['design_name']}")
    print(f"Sustainability Index: {result['sustainability_index']:.1f}/100")
    print(f"Rating: {result['sustainability_rating']}")
    print(f"Recommendations: {', '.join(result['recommendations'])}")
    print()


if __name__ == "__main__":
    demonstrate_resource_allocation()
    demonstrate_sustainability()
