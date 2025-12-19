"""
Remaining Useful Life (RUL) Calculation Service

Calculates RUL based on multiple factors:
1. Time-based (age vs expected life)
2. Usage-based (hours, mileage, cycles)
3. Condition-based (inspection scores)
4. Contract-based (warranty, AMC expiry)
"""
from datetime import date, datetime
from decimal import Decimal, ROUND_HALF_UP
from typing import Dict, Any, Optional, List
from dateutil.relativedelta import relativedelta

from ..schemas.engine import RULInput, RULResult


class RULService:
    """Service for calculating Remaining Useful Life"""
    
    def __init__(self):
        self.precision = Decimal("0.01")
    
    def _round(self, value: Decimal) -> Decimal:
        """Round to 2 decimal places"""
        return value.quantize(self.precision, rounding=ROUND_HALF_UP)
    
    def _days_between(self, start: date, end: date) -> int:
        """Calculate days between two dates"""
        return (end - start).days
    
    def calculate(self, input_data: RULInput) -> RULResult:
        """
        Calculate Remaining Useful Life based on multiple factors
        
        The final RUL is the minimum of all applicable factors,
        weighted by their importance.
        """
        calculation_date = input_data.calculation_date
        trace_steps = []
        
        # 1. Time-based RUL
        time_rul_days = self._calculate_time_based_rul(input_data)
        trace_steps.append(f"Time-based RUL: {time_rul_days} days")
        
        # 2. Usage-based RUL (if applicable)
        usage_rul_days = None
        if input_data.usage_metric_type and input_data.current_usage and input_data.max_expected_usage:
            usage_rul_days = self._calculate_usage_based_rul(input_data)
            trace_steps.append(f"Usage-based RUL: {usage_rul_days} days")
        
        # 3. Condition-based RUL (if applicable)
        condition_rul_days = None
        if input_data.condition_score is not None:
            condition_rul_days = self._calculate_condition_based_rul(input_data)
            trace_steps.append(f"Condition-based RUL: {condition_rul_days} days")
        
        # 4. Contract-based RUL (if applicable)
        contract_rul_days = None
        if input_data.warranty_end_date or input_data.amc_end_date:
            contract_rul_days = self._calculate_contract_based_rul(input_data)
            trace_steps.append(f"Contract-based RUL: {contract_rul_days} days")
        
        # Calculate weighted RUL
        weighted_rul, limiting_factor = self._calculate_weighted_rul(
            time_rul_days=time_rul_days,
            usage_rul_days=usage_rul_days,
            condition_rul_days=condition_rul_days,
            contract_rul_days=contract_rul_days,
            weights={
                "time": float(input_data.time_weight),
                "usage": float(input_data.usage_weight),
                "condition": float(input_data.condition_weight),
            }
        )
        
        # Ensure non-negative
        remaining_life_days = max(0, weighted_rul)
        
        # Calculate EOL date
        expected_eol_date = calculation_date + relativedelta(days=remaining_life_days)
        
        # Calculate life consumed percentage
        total_expected_life_days = input_data.expected_useful_life_months * 30
        days_elapsed = self._days_between(input_data.commissioning_date, calculation_date)
        life_consumed_pct = self._round(
            Decimal(days_elapsed) / Decimal(total_expected_life_days) * 100
        )
        life_consumed_pct = min(life_consumed_pct, Decimal("100"))
        
        # Calculate confidence score based on data availability
        confidence_score, confidence_level = self._calculate_confidence(
            has_usage=usage_rul_days is not None,
            has_condition=condition_rul_days is not None,
            has_contract=contract_rul_days is not None
        )
        
        # Build inputs summary
        inputs_summary = {
            "commissioning_date": str(input_data.commissioning_date),
            "expected_useful_life_months": input_data.expected_useful_life_months,
            "calculation_date": str(calculation_date),
            "usage_metric_type": input_data.usage_metric_type,
            "current_usage": input_data.current_usage,
            "max_expected_usage": input_data.max_expected_usage,
            "condition_score": float(input_data.condition_score) if input_data.condition_score else None,
            "warranty_end_date": str(input_data.warranty_end_date) if input_data.warranty_end_date else None,
            "amc_end_date": str(input_data.amc_end_date) if input_data.amc_end_date else None,
        }
        
        # Build calculation trace
        calculation_trace = {
            "method": "weighted_minimum",
            "steps": trace_steps,
            "weights": {
                "time": float(input_data.time_weight),
                "usage": float(input_data.usage_weight),
                "condition": float(input_data.condition_weight),
            },
            "limiting_factor": limiting_factor,
            "final_rul_days": remaining_life_days,
            "confidence_score": float(confidence_score),
            "confidence_level": confidence_level,
        }
        
        return RULResult(
            remaining_life_days=remaining_life_days,
            expected_eol_date=expected_eol_date,
            life_consumed_pct=life_consumed_pct,
            confidence_score=confidence_score,
            time_based_rul_days=time_rul_days,
            usage_based_rul_days=usage_rul_days,
            condition_based_rul_days=condition_rul_days,
            contract_based_rul_days=contract_rul_days,
            limiting_factor=limiting_factor,
            inputs_summary=inputs_summary,
            calculation_trace=calculation_trace,
            calculated_at=datetime.utcnow()
        )
    
    def _calculate_time_based_rul(self, input_data: RULInput) -> int:
        """
        Calculate RUL based on time elapsed
        
        Formula: Expected Life - Age
        """
        commissioning_date = input_data.commissioning_date
        calculation_date = input_data.calculation_date
        expected_life_months = input_data.expected_useful_life_months
        
        # Convert to days
        expected_life_days = expected_life_months * 30  # Approximate
        
        # Days elapsed since commissioning
        days_elapsed = self._days_between(commissioning_date, calculation_date)
        
        # Remaining days
        remaining_days = expected_life_days - days_elapsed
        
        return max(0, remaining_days)
    
    def _calculate_usage_based_rul(self, input_data: RULInput) -> int:
        """
        Calculate RUL based on usage metrics
        
        Formula: (Max Usage - Current Usage) / Usage Rate per Day
        """
        current_usage = input_data.current_usage or 0
        max_usage = input_data.max_expected_usage or 1
        
        # Calculate usage rate
        commissioning_date = input_data.commissioning_date
        calculation_date = input_data.calculation_date
        days_elapsed = max(1, self._days_between(commissioning_date, calculation_date))
        
        usage_rate_per_day = current_usage / days_elapsed
        
        if usage_rate_per_day <= 0:
            # No usage, assume infinite life
            return input_data.expected_useful_life_months * 30
        
        # Remaining usage
        remaining_usage = max(0, max_usage - current_usage)
        
        # Days until max usage
        remaining_days = int(remaining_usage / usage_rate_per_day)
        
        return max(0, remaining_days)
    
    def _calculate_condition_based_rul(self, input_data: RULInput) -> int:
        """
        Calculate RUL based on condition score
        
        Condition score 0-100 maps to remaining life percentage
        """
        condition_score = float(input_data.condition_score or 50)
        expected_life_months = input_data.expected_useful_life_months
        expected_life_days = expected_life_months * 30
        
        # Condition score represents remaining life percentage
        # Score 100 = 100% life remaining
        # Score 0 = 0% life remaining
        remaining_pct = condition_score / 100
        
        remaining_days = int(expected_life_days * remaining_pct)
        
        return max(0, remaining_days)
    
    def _calculate_contract_based_rul(self, input_data: RULInput) -> int:
        """
        Calculate RUL based on contract dates (warranty, AMC)
        
        Returns days until the earliest contract expiry
        """
        calculation_date = input_data.calculation_date
        contract_dates = []
        
        if input_data.warranty_end_date:
            days_to_warranty = self._days_between(calculation_date, input_data.warranty_end_date)
            contract_dates.append(days_to_warranty)
        
        if input_data.amc_end_date:
            days_to_amc = self._days_between(calculation_date, input_data.amc_end_date)
            contract_dates.append(days_to_amc)
        
        if not contract_dates:
            return input_data.expected_useful_life_months * 30
        
        # Return the minimum (earliest expiry)
        return max(0, min(contract_dates))
    
    def _calculate_weighted_rul(
        self,
        time_rul_days: int,
        usage_rul_days: Optional[int],
        condition_rul_days: Optional[int],
        contract_rul_days: Optional[int],
        weights: Dict[str, float]
    ) -> tuple[int, str]:
        """
        Calculate weighted RUL from all factors
        
        Strategy: Use weighted average, but cap at minimum factor
        """
        factors = []
        factor_names = []
        
        # Always include time-based
        factors.append((time_rul_days, weights.get("time", 0.5), "time"))
        factor_names.append("time")
        
        if usage_rul_days is not None:
            factors.append((usage_rul_days, weights.get("usage", 0.3), "usage"))
            factor_names.append("usage")
        
        if condition_rul_days is not None:
            factors.append((condition_rul_days, weights.get("condition", 0.2), "condition"))
            factor_names.append("condition")
        
        if contract_rul_days is not None:
            # Contract is a hard limit, not weighted
            factors.append((contract_rul_days, 0, "contract"))
            factor_names.append("contract")
        
        # Find minimum factor (limiting factor)
        min_rul = min(f[0] for f in factors)
        limiting_factor = [f[2] for f in factors if f[0] == min_rul][0]
        
        # Calculate weighted average (excluding contract which is a hard limit)
        weighted_factors = [(f[0], f[1]) for f in factors if f[2] != "contract"]
        total_weight = sum(f[1] for f in weighted_factors)
        
        if total_weight > 0:
            weighted_rul = sum(f[0] * f[1] for f in weighted_factors) / total_weight
        else:
            weighted_rul = time_rul_days
        
        # Cap at minimum (contract or other limiting factor)
        final_rul = min(int(weighted_rul), min_rul)
        
        return final_rul, limiting_factor
    
    def _calculate_confidence(
        self,
        has_usage: bool,
        has_condition: bool,
        has_contract: bool,
        days_since_last_inspection: Optional[int] = None
    ) -> tuple[Decimal, str]:
        """
        Calculate confidence score based on data availability and recency
        
        More data = higher confidence
        Recent data = higher confidence
        
        Returns: (confidence_score, confidence_level)
        """
        base_confidence = Decimal("40")  # Time-based only gives low confidence
        
        if has_usage:
            base_confidence += Decimal("20")
        
        if has_condition:
            base_confidence += Decimal("25")
            # Reduce confidence if condition data is stale
            if days_since_last_inspection is not None:
                if days_since_last_inspection > 180:  # > 6 months old
                    base_confidence -= Decimal("15")
                elif days_since_last_inspection > 90:  # > 3 months old
                    base_confidence -= Decimal("5")
        
        if has_contract:
            base_confidence += Decimal("15")
        
        confidence = min(base_confidence, Decimal("100"))
        
        # Determine confidence level
        if confidence >= 80:
            level = "high"
        elif confidence >= 60:
            level = "medium"
        else:
            level = "low"
        
        return confidence, level


# Singleton instance
rul_service = RULService()
