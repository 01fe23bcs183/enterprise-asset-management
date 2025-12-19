"""
Health Score Calculation Service

Calculates asset health score (0-100) based on:
1. Age factor (time since commissioning)
2. Condition factor (inspection scores)
3. Maintenance factor (maintenance history)
4. Performance factor (operational metrics)
"""
from datetime import date, datetime
from decimal import Decimal, ROUND_HALF_UP
from typing import Dict, Any, List, Optional

from ..schemas.engine import HealthScoreInput, HealthScoreResult


class HealthScoreService:
    """Service for calculating asset health scores"""
    
    def __init__(self):
        self.precision = Decimal("0.01")
    
    def _round(self, value: Decimal) -> Decimal:
        """Round to 2 decimal places"""
        return value.quantize(self.precision, rounding=ROUND_HALF_UP)
    
    def _days_between(self, start: date, end: date) -> int:
        """Calculate days between two dates"""
        return (end - start).days
    
    def calculate(self, input_data: HealthScoreInput) -> HealthScoreResult:
        """
        Calculate overall health score from multiple factors
        
        Health Score = (Age Score x Weight) + (Condition Score x Weight) + 
                       (Maintenance Score x Weight) + (Performance Score x Weight)
        """
        trace_steps = []
        
        # 1. Calculate Age Score
        age_score = self._calculate_age_score(input_data)
        trace_steps.append(f"Age Score: {age_score}")
        
        # 2. Get/Calculate Condition Score
        condition_score = self._get_condition_score(input_data)
        trace_steps.append(f"Condition Score: {condition_score}")
        
        # 3. Calculate Maintenance Score
        maintenance_score = self._calculate_maintenance_score(input_data)
        trace_steps.append(f"Maintenance Score: {maintenance_score}")
        
        # 4. Get Performance Score
        performance_score = self._get_performance_score(input_data)
        trace_steps.append(f"Performance Score: {performance_score}")
        
        # Calculate weighted health score
        health_score = self._calculate_weighted_score(
            age_score=age_score,
            condition_score=condition_score,
            maintenance_score=maintenance_score,
            performance_score=performance_score,
            weights={
                "age": input_data.age_weight,
                "condition": input_data.condition_weight,
                "maintenance": input_data.maintenance_weight,
                "performance": input_data.performance_weight,
            }
        )
        
        # Determine health status
        health_status = self._get_health_status(health_score)
        
        # Generate recommendations
        recommendations = self._generate_recommendations(
            health_score=health_score,
            age_score=age_score,
            condition_score=condition_score,
            maintenance_score=maintenance_score,
            performance_score=performance_score
        )
        
        # Build calculation trace
        calculation_trace = {
            "method": "weighted_average",
            "steps": trace_steps,
            "weights": {
                "age": float(input_data.age_weight),
                "condition": float(input_data.condition_weight),
                "maintenance": float(input_data.maintenance_weight),
                "performance": float(input_data.performance_weight),
            },
            "weighted_calculation": f"({age_score} x {input_data.age_weight}) + ({condition_score} x {input_data.condition_weight}) + ({maintenance_score} x {input_data.maintenance_weight}) + ({performance_score} x {input_data.performance_weight}) = {health_score}",
        }
        
        return HealthScoreResult(
            health_score=health_score,
            health_status=health_status,
            age_score=age_score,
            condition_score=condition_score,
            maintenance_score=maintenance_score,
            performance_score=performance_score,
            recommendations=recommendations,
            calculation_trace=calculation_trace,
            calculated_at=datetime.utcnow()
        )
    
    def _calculate_age_score(self, input_data: HealthScoreInput) -> Decimal:
        """
        Calculate age-based health score
        
        Score decreases as asset ages:
        - New asset (0% life consumed): 100
        - End of life (100% life consumed): 0
        
        Uses a slightly curved decay to reflect reality
        """
        commissioning_date = input_data.commissioning_date
        calculation_date = input_data.calculation_date
        expected_life_months = input_data.expected_useful_life_months
        
        # Calculate age
        days_elapsed = self._days_between(commissioning_date, calculation_date)
        expected_life_days = expected_life_months * 30
        
        # Life consumed percentage
        life_consumed_pct = min(1.0, days_elapsed / expected_life_days)
        
        # Apply curved decay (assets don't degrade linearly)
        # Using a modified exponential decay
        # Score = 100 * (1 - life_consumed^1.5)
        decay_factor = life_consumed_pct ** 1.2
        age_score = self._round(Decimal(100 * (1 - decay_factor)))
        
        return max(Decimal("0"), min(Decimal("100"), age_score))
    
    def _get_condition_score(self, input_data: HealthScoreInput) -> Decimal:
        """
        Get condition score from input or default
        
        Condition score should come from inspections
        """
        if input_data.condition_score is not None:
            return self._round(input_data.condition_score)
        
        # Default: derive from age if no inspection data
        # Assume condition degrades with age
        age_score = self._calculate_age_score(input_data)
        return self._round(age_score * Decimal("0.9"))  # Slightly lower than age
    
    def _calculate_maintenance_score(self, input_data: HealthScoreInput) -> Decimal:
        """
        Calculate maintenance-based health score
        
        Based on:
        - Provided maintenance score, OR
        - Days since last maintenance vs interval
        """
        if input_data.maintenance_score is not None:
            return self._round(input_data.maintenance_score)
        
        # Calculate from maintenance timing
        if input_data.days_since_last_maintenance is not None and input_data.maintenance_interval_days:
            days_since = input_data.days_since_last_maintenance
            interval = input_data.maintenance_interval_days
            
            # Score based on how overdue maintenance is
            if days_since <= interval:
                # Within interval: high score
                score = 100 - (days_since / interval * 20)  # Max 20 point reduction
            else:
                # Overdue: score drops faster
                overdue_ratio = (days_since - interval) / interval
                score = 80 - (overdue_ratio * 40)  # Drops 40 points per interval overdue
            
            return self._round(Decimal(max(0, min(100, score))))
        
        # Default: assume average maintenance
        return Decimal("70")
    
    def _get_performance_score(self, input_data: HealthScoreInput) -> Decimal:
        """
        Get performance score from input or default
        
        Performance score should come from operational metrics
        """
        if input_data.performance_score is not None:
            return self._round(input_data.performance_score)
        
        # Default: assume average performance
        return Decimal("75")
    
    def _calculate_weighted_score(
        self,
        age_score: Decimal,
        condition_score: Decimal,
        maintenance_score: Decimal,
        performance_score: Decimal,
        weights: Dict[str, Decimal]
    ) -> Decimal:
        """
        Calculate weighted average health score
        """
        weighted_sum = (
            age_score * weights["age"] +
            condition_score * weights["condition"] +
            maintenance_score * weights["maintenance"] +
            performance_score * weights["performance"]
        )
        
        total_weight = sum(weights.values())
        
        if total_weight > 0:
            health_score = weighted_sum / total_weight
        else:
            health_score = (age_score + condition_score + maintenance_score + performance_score) / 4
        
        return self._round(max(Decimal("0"), min(Decimal("100"), health_score)))
    
    def _get_health_status(self, health_score: Decimal) -> str:
        """
        Convert health score to status label
        """
        score = float(health_score)
        
        if score >= 80:
            return "excellent"
        elif score >= 60:
            return "good"
        elif score >= 40:
            return "fair"
        elif score >= 20:
            return "poor"
        else:
            return "critical"
    
    def _generate_recommendations(
        self,
        health_score: Decimal,
        age_score: Decimal,
        condition_score: Decimal,
        maintenance_score: Decimal,
        performance_score: Decimal
    ) -> List[str]:
        """
        Generate actionable recommendations based on scores
        """
        recommendations = []
        
        # Overall health recommendations
        if health_score < Decimal("30"):
            recommendations.append("CRITICAL: Consider immediate replacement or major overhaul")
        elif health_score < Decimal("50"):
            recommendations.append("Schedule comprehensive assessment and plan for replacement")
        
        # Age-specific recommendations
        if age_score < Decimal("30"):
            recommendations.append("Asset approaching end of useful life - plan replacement")
        elif age_score < Decimal("50"):
            recommendations.append("Asset in latter half of useful life - increase monitoring")
        
        # Condition-specific recommendations
        if condition_score < Decimal("40"):
            recommendations.append("Poor condition detected - schedule detailed inspection")
        elif condition_score < Decimal("60"):
            recommendations.append("Condition degrading - consider preventive maintenance")
        
        # Maintenance-specific recommendations
        if maintenance_score < Decimal("50"):
            recommendations.append("Maintenance overdue - schedule service immediately")
        elif maintenance_score < Decimal("70"):
            recommendations.append("Maintenance due soon - plan service appointment")
        
        # Performance-specific recommendations
        if performance_score < Decimal("50"):
            recommendations.append("Performance below acceptable levels - investigate root cause")
        elif performance_score < Decimal("70"):
            recommendations.append("Performance degrading - monitor closely")
        
        # If everything is good
        if not recommendations:
            recommendations.append("Asset in good health - continue regular maintenance schedule")
        
        return recommendations


# Singleton instance
health_score_service = HealthScoreService()
