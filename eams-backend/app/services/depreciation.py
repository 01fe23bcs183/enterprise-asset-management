"""
Depreciation Calculation Service

Supports multiple depreciation methods:
1. Straight-Line
2. Written Down Value (Declining Balance)
3. Units of Production
4. Sum of Years Digits
"""
from datetime import date, datetime
from decimal import Decimal, ROUND_HALF_UP
from typing import Dict, Any, Optional
from dateutil.relativedelta import relativedelta

from ..schemas.asset import DepreciationMethod
from ..schemas.engine import (
    DepreciationInput,
    DepreciationResult,
    MultiBookDepreciationInput,
    MultiBookDepreciationResult,
)


class DepreciationService:
    """Service for calculating asset depreciation"""
    
    def __init__(self):
        self.precision = Decimal("0.01")
    
    def _round(self, value: Decimal) -> Decimal:
        """Round to 2 decimal places"""
        return value.quantize(self.precision, rounding=ROUND_HALF_UP)
    
    def _months_between(self, start: date, end: date) -> int:
        """Calculate months between two dates"""
        delta = relativedelta(end, start)
        return delta.years * 12 + delta.months
    
    def calculate(self, input_data: DepreciationInput) -> DepreciationResult:
        """
        Calculate depreciation based on the specified method
        """
        method = input_data.method
        
        if method == DepreciationMethod.STRAIGHT_LINE:
            return self._calculate_straight_line(input_data)
        elif method == DepreciationMethod.WRITTEN_DOWN_VALUE:
            return self._calculate_wdv(input_data)
        elif method == DepreciationMethod.UNITS_OF_PRODUCTION:
            return self._calculate_units_of_production(input_data)
        elif method == DepreciationMethod.SUM_OF_YEARS_DIGITS:
            return self._calculate_syd(input_data)
        else:
            raise ValueError(f"Unsupported depreciation method: {method}")
    
    def _calculate_straight_line(self, input_data: DepreciationInput) -> DepreciationResult:
        """
        Straight-Line Depreciation
        
        Formula: (Cost - Salvage) / Useful Life
        
        Example:
            Cost: 100,000
            Salvage: 10,000
            Life: 60 months
            Monthly Depreciation = (100,000 - 10,000) / 60 = 1,500
        """
        cost = input_data.purchase_cost
        salvage = input_data.salvage_value
        useful_life_months = input_data.useful_life_months
        
        # Calculate depreciable amount
        depreciable_amount = cost - salvage
        
        # Monthly and annual depreciation
        monthly_depreciation = self._round(depreciable_amount / useful_life_months)
        annual_depreciation = self._round(monthly_depreciation * 12)
        
        # Periods elapsed
        periods_elapsed = self._months_between(
            input_data.acquisition_date, 
            input_data.calculation_date
        )
        periods_elapsed = min(periods_elapsed, useful_life_months)
        periods_elapsed = max(periods_elapsed, 0)
        
        # Accumulated depreciation
        accumulated_depreciation = self._round(monthly_depreciation * periods_elapsed)
        accumulated_depreciation = min(accumulated_depreciation, depreciable_amount)
        
        # Net book value
        net_book_value = self._round(cost - accumulated_depreciation)
        
        # Remaining
        remaining_periods = max(0, useful_life_months - periods_elapsed)
        remaining_depreciable = self._round(depreciable_amount - accumulated_depreciation)
        
        # Calculation trace for audit
        trace = {
            "method": "straight_line",
            "formula": "(Cost - Salvage) / Useful Life Months",
            "steps": [
                f"Depreciable Amount = {cost} - {salvage} = {depreciable_amount}",
                f"Monthly Depreciation = {depreciable_amount} / {useful_life_months} = {monthly_depreciation}",
                f"Periods Elapsed = {periods_elapsed} months",
                f"Accumulated Depreciation = {monthly_depreciation} x {periods_elapsed} = {accumulated_depreciation}",
                f"Net Book Value = {cost} - {accumulated_depreciation} = {net_book_value}",
            ]
        }
        
        return DepreciationResult(
            method=DepreciationMethod.STRAIGHT_LINE,
            book_name=input_data.book_name,
            input_cost=cost,
            input_salvage=salvage,
            input_useful_life_months=useful_life_months,
            depreciable_amount=depreciable_amount,
            monthly_depreciation=monthly_depreciation,
            annual_depreciation=annual_depreciation,
            periods_elapsed=periods_elapsed,
            depreciation_this_period=monthly_depreciation,
            accumulated_depreciation=accumulated_depreciation,
            net_book_value=net_book_value,
            remaining_periods=remaining_periods,
            remaining_depreciable_amount=remaining_depreciable,
            calculation_trace=trace,
            calculated_at=datetime.utcnow()
        )
    
    def _calculate_wdv(self, input_data: DepreciationInput) -> DepreciationResult:
        """
        Written Down Value (Declining Balance) Depreciation
        
        Formula: Book Value x Depreciation Rate
        
        Example:
            Cost: 100,000
            Rate: 25%
            Year 1: 100,000 x 0.25 = 25,000 (Book Value: 75,000)
            Year 2: 75,000 x 0.25 = 18,750 (Book Value: 56,250)
        """
        cost = input_data.purchase_cost
        salvage = input_data.salvage_value
        useful_life_months = input_data.useful_life_months
        
        # Get depreciation rate (default to calculated rate if not provided)
        if input_data.depreciation_rate:
            annual_rate = input_data.depreciation_rate / 100
        else:
            # Calculate rate based on useful life (approximation)
            # Rate = 1 - (Salvage/Cost)^(1/years)
            years = useful_life_months / 12
            if salvage > 0 and cost > 0:
                annual_rate = Decimal(1) - (salvage / cost) ** (Decimal(1) / Decimal(years))
            else:
                annual_rate = Decimal("0.25")  # Default 25%
        
        monthly_rate = annual_rate / 12
        
        # Calculate period by period
        periods_elapsed = self._months_between(
            input_data.acquisition_date,
            input_data.calculation_date
        )
        periods_elapsed = min(periods_elapsed, useful_life_months)
        periods_elapsed = max(periods_elapsed, 0)
        
        # Calculate accumulated depreciation
        book_value = cost
        accumulated_depreciation = Decimal("0")
        depreciation_schedule = []
        
        for period in range(periods_elapsed):
            if book_value <= salvage:
                break
            
            period_depreciation = self._round(book_value * monthly_rate)
            
            # Don't depreciate below salvage value
            if book_value - period_depreciation < salvage:
                period_depreciation = self._round(book_value - salvage)
            
            accumulated_depreciation += period_depreciation
            book_value -= period_depreciation
            
            if period < 12:  # Track first year for trace
                depreciation_schedule.append({
                    "period": period + 1,
                    "depreciation": float(period_depreciation),
                    "book_value": float(book_value)
                })
        
        net_book_value = self._round(cost - accumulated_depreciation)
        depreciable_amount = cost - salvage
        
        # Current period depreciation
        current_depreciation = self._round(net_book_value * monthly_rate)
        if net_book_value - current_depreciation < salvage:
            current_depreciation = self._round(net_book_value - salvage)
        
        # Remaining periods (estimate)
        remaining_periods = max(0, useful_life_months - periods_elapsed)
        remaining_depreciable = self._round(net_book_value - salvage)
        
        trace = {
            "method": "written_down_value",
            "formula": "Book Value x Depreciation Rate",
            "annual_rate_pct": float(annual_rate * 100),
            "monthly_rate_pct": float(monthly_rate * 100),
            "steps": [
                f"Annual Rate = {float(annual_rate * 100):.2f}%",
                f"Monthly Rate = {float(monthly_rate * 100):.4f}%",
                f"Periods Elapsed = {periods_elapsed} months",
                f"Accumulated Depreciation = {accumulated_depreciation}",
                f"Net Book Value = {net_book_value}",
            ],
            "schedule_sample": depreciation_schedule[:6]
        }
        
        return DepreciationResult(
            method=DepreciationMethod.WRITTEN_DOWN_VALUE,
            book_name=input_data.book_name,
            input_cost=cost,
            input_salvage=salvage,
            input_useful_life_months=useful_life_months,
            depreciable_amount=depreciable_amount,
            monthly_depreciation=current_depreciation,
            annual_depreciation=self._round(current_depreciation * 12),
            periods_elapsed=periods_elapsed,
            depreciation_this_period=current_depreciation,
            accumulated_depreciation=accumulated_depreciation,
            net_book_value=net_book_value,
            remaining_periods=remaining_periods,
            remaining_depreciable_amount=remaining_depreciable,
            calculation_trace=trace,
            calculated_at=datetime.utcnow()
        )
    
    def _calculate_units_of_production(self, input_data: DepreciationInput) -> DepreciationResult:
        """
        Units of Production Depreciation
        
        Formula: ((Cost - Salvage) / Total Units) x Units Used
        
        Example:
            Cost: 500,000
            Salvage: 50,000
            Total Hours: 10,000
            Hours Used: 500
            Depreciation = ((500,000 - 50,000) / 10,000) x 500 = 22,500
        """
        cost = input_data.purchase_cost
        salvage = input_data.salvage_value
        useful_life_months = input_data.useful_life_months
        
        total_units = input_data.total_expected_units or 10000
        units_used = input_data.units_used or 0
        
        depreciable_amount = cost - salvage
        
        # Depreciation per unit
        depreciation_per_unit = self._round(depreciable_amount / total_units)
        
        # Current period depreciation
        period_depreciation = self._round(depreciation_per_unit * units_used)
        
        # For accumulated, we need historical usage (simplified: assume linear)
        periods_elapsed = self._months_between(
            input_data.acquisition_date,
            input_data.calculation_date
        )
        
        # Estimate total units used based on time (simplified)
        estimated_total_units_used = int(total_units * (periods_elapsed / useful_life_months))
        estimated_total_units_used = min(estimated_total_units_used, total_units)
        
        accumulated_depreciation = self._round(depreciation_per_unit * estimated_total_units_used)
        accumulated_depreciation = min(accumulated_depreciation, depreciable_amount)
        
        net_book_value = self._round(cost - accumulated_depreciation)
        
        remaining_units = max(0, total_units - estimated_total_units_used)
        remaining_depreciable = self._round(depreciable_amount - accumulated_depreciation)
        
        # Estimate remaining periods
        if units_used > 0:
            remaining_periods = int(remaining_units / units_used)
        else:
            remaining_periods = max(0, useful_life_months - periods_elapsed)
        
        trace = {
            "method": "units_of_production",
            "formula": "((Cost - Salvage) / Total Units) x Units Used",
            "steps": [
                f"Depreciable Amount = {cost} - {salvage} = {depreciable_amount}",
                f"Depreciation Per Unit = {depreciable_amount} / {total_units} = {depreciation_per_unit}",
                f"Units Used This Period = {units_used}",
                f"Period Depreciation = {depreciation_per_unit} x {units_used} = {period_depreciation}",
                f"Estimated Total Units Used = {estimated_total_units_used}",
                f"Accumulated Depreciation = {accumulated_depreciation}",
                f"Net Book Value = {net_book_value}",
            ],
            "total_units": total_units,
            "units_used_this_period": units_used,
            "estimated_total_units_used": estimated_total_units_used
        }
        
        return DepreciationResult(
            method=DepreciationMethod.UNITS_OF_PRODUCTION,
            book_name=input_data.book_name,
            input_cost=cost,
            input_salvage=salvage,
            input_useful_life_months=useful_life_months,
            depreciable_amount=depreciable_amount,
            monthly_depreciation=period_depreciation,
            annual_depreciation=self._round(period_depreciation * 12),
            periods_elapsed=periods_elapsed,
            depreciation_this_period=period_depreciation,
            accumulated_depreciation=accumulated_depreciation,
            net_book_value=net_book_value,
            remaining_periods=remaining_periods,
            remaining_depreciable_amount=remaining_depreciable,
            calculation_trace=trace,
            calculated_at=datetime.utcnow()
        )
    
    def _calculate_syd(self, input_data: DepreciationInput) -> DepreciationResult:
        """
        Sum of Years Digits Depreciation
        
        Formula: (Remaining Life / SYD) x (Cost - Salvage)
        SYD = n(n+1)/2 where n = useful life in years
        
        Example:
            Cost: 100,000, Salvage: 10,000, Life: 5 years
            SYD = 5(6)/2 = 15
            Year 1: (5/15) x 90,000 = 30,000
            Year 2: (4/15) x 90,000 = 24,000
        """
        cost = input_data.purchase_cost
        salvage = input_data.salvage_value
        useful_life_months = input_data.useful_life_months
        useful_life_years = useful_life_months // 12
        
        depreciable_amount = cost - salvage
        
        # Sum of years digits
        syd = (useful_life_years * (useful_life_years + 1)) // 2
        
        # Calculate period by period
        periods_elapsed = self._months_between(
            input_data.acquisition_date,
            input_data.calculation_date
        )
        years_elapsed = periods_elapsed // 12
        years_elapsed = min(years_elapsed, useful_life_years)
        
        accumulated_depreciation = Decimal("0")
        depreciation_schedule = []
        
        for year in range(years_elapsed):
            remaining_life = useful_life_years - year
            year_depreciation = self._round(
                (Decimal(remaining_life) / Decimal(syd)) * depreciable_amount
            )
            accumulated_depreciation += year_depreciation
            depreciation_schedule.append({
                "year": year + 1,
                "remaining_life": remaining_life,
                "fraction": f"{remaining_life}/{syd}",
                "depreciation": float(year_depreciation)
            })
        
        # Partial year
        months_in_current_year = periods_elapsed % 12
        if months_in_current_year > 0 and years_elapsed < useful_life_years:
            remaining_life = useful_life_years - years_elapsed
            current_year_depreciation = self._round(
                (Decimal(remaining_life) / Decimal(syd)) * depreciable_amount
            )
            partial_depreciation = self._round(
                current_year_depreciation * Decimal(months_in_current_year) / 12
            )
            accumulated_depreciation += partial_depreciation
        
        accumulated_depreciation = min(accumulated_depreciation, depreciable_amount)
        net_book_value = self._round(cost - accumulated_depreciation)
        
        # Current period depreciation
        current_remaining_life = max(1, useful_life_years - years_elapsed)
        current_year_depreciation = self._round(
            (Decimal(current_remaining_life) / Decimal(syd)) * depreciable_amount
        )
        monthly_depreciation = self._round(current_year_depreciation / 12)
        
        remaining_periods = max(0, useful_life_months - periods_elapsed)
        remaining_depreciable = self._round(depreciable_amount - accumulated_depreciation)
        
        trace = {
            "method": "sum_of_years_digits",
            "formula": "(Remaining Life / SYD) x (Cost - Salvage)",
            "syd_formula": f"n(n+1)/2 = {useful_life_years}({useful_life_years + 1})/2 = {syd}",
            "steps": [
                f"Useful Life = {useful_life_years} years",
                f"Sum of Years Digits = {syd}",
                f"Depreciable Amount = {depreciable_amount}",
                f"Years Elapsed = {years_elapsed}",
                f"Accumulated Depreciation = {accumulated_depreciation}",
                f"Net Book Value = {net_book_value}",
            ],
            "schedule": depreciation_schedule[:5]
        }
        
        return DepreciationResult(
            method=DepreciationMethod.SUM_OF_YEARS_DIGITS,
            book_name=input_data.book_name,
            input_cost=cost,
            input_salvage=salvage,
            input_useful_life_months=useful_life_months,
            depreciable_amount=depreciable_amount,
            monthly_depreciation=monthly_depreciation,
            annual_depreciation=current_year_depreciation,
            periods_elapsed=periods_elapsed,
            depreciation_this_period=monthly_depreciation,
            accumulated_depreciation=accumulated_depreciation,
            net_book_value=net_book_value,
            remaining_periods=remaining_periods,
            remaining_depreciable_amount=remaining_depreciable,
            calculation_trace=trace,
            calculated_at=datetime.utcnow()
        )
    
    def calculate_multi_book(
        self, 
        input_data: MultiBookDepreciationInput
    ) -> MultiBookDepreciationResult:
        """
        Calculate depreciation for multiple books (e.g., corporate + tax)
        """
        results = {}
        
        for book_config in input_data.books:
            book_name = book_config.get("book_name", "default")
            method_str = book_config.get("method", "straight_line")
            method = DepreciationMethod(method_str)
            
            # Build input for this book
            book_input = DepreciationInput(
                purchase_cost=input_data.purchase_cost,
                salvage_value=Decimal(
                    input_data.purchase_cost * Decimal(book_config.get("salvage_pct", 10)) / 100
                ),
                useful_life_months=book_config.get("useful_life_months", 60),
                method=method,
                depreciation_rate=Decimal(book_config.get("rate_pct", 25)) if method == DepreciationMethod.WRITTEN_DOWN_VALUE else None,
                acquisition_date=input_data.acquisition_date,
                calculation_date=input_data.calculation_date,
                book_name=book_name
            )
            
            results[book_name] = self.calculate(book_input)
        
        # Summary
        summary = {
            "books_calculated": list(results.keys()),
            "highest_nbv": max(r.net_book_value for r in results.values()),
            "lowest_nbv": min(r.net_book_value for r in results.values()),
            "total_accumulated": sum(r.accumulated_depreciation for r in results.values()),
        }
        
        return MultiBookDepreciationResult(results=results, summary=summary)


# Singleton instance
depreciation_service = DepreciationService()
