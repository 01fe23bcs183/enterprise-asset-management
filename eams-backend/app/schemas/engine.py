"""
Engine schemas for calculation requests/responses
"""
from datetime import date, datetime
from decimal import Decimal
from enum import Enum
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field

from .asset import DepreciationMethod


class TriggerType(str, Enum):
    SCHEDULED = "scheduled"
    MANUAL = "manual"
    EVENT = "event"


class EngineRunStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


# ============== Depreciation ==============

class DepreciationInput(BaseModel):
    """Input for depreciation calculation"""
    purchase_cost: Decimal = Field(..., gt=0, description="Original purchase cost")
    salvage_value: Decimal = Field(default=Decimal("0"), ge=0, description="Expected salvage value")
    useful_life_months: int = Field(..., gt=0, description="Useful life in months")
    method: DepreciationMethod = DepreciationMethod.STRAIGHT_LINE
    
    # For WDV method
    depreciation_rate: Optional[Decimal] = Field(default=None, description="Rate for WDV method (e.g., 25 for 25%)")
    
    # For Units of Production
    total_expected_units: Optional[int] = Field(default=None, description="Total expected units/hours")
    units_used: Optional[int] = Field(default=None, description="Units used in current period")
    
    # Time context
    acquisition_date: date
    calculation_date: date = Field(default_factory=date.today)
    
    # Book type
    book_name: str = "corporate"


class DepreciationResult(BaseModel):
    """Result of depreciation calculation"""
    method: DepreciationMethod
    book_name: str
    
    # Inputs (for audit)
    input_cost: Decimal
    input_salvage: Decimal
    input_useful_life_months: int
    
    # Calculated values
    depreciable_amount: Decimal
    monthly_depreciation: Decimal
    annual_depreciation: Decimal
    
    # Current period
    periods_elapsed: int
    depreciation_this_period: Decimal
    accumulated_depreciation: Decimal
    net_book_value: Decimal
    
    # Remaining
    remaining_periods: int
    remaining_depreciable_amount: Decimal
    
    # Audit trail
    calculation_trace: Dict[str, Any]
    calculated_at: datetime


class MultiBookDepreciationInput(BaseModel):
    """Input for multi-book depreciation"""
    purchase_cost: Decimal
    acquisition_date: date
    calculation_date: date = Field(default_factory=date.today)
    
    books: List[Dict[str, Any]] = Field(
        default=[
            {"book_name": "corporate", "method": "straight_line", "useful_life_months": 60, "salvage_pct": 10},
            {"book_name": "tax", "method": "written_down_value", "rate_pct": 25}
        ]
    )


class MultiBookDepreciationResult(BaseModel):
    """Result for multi-book depreciation"""
    results: Dict[str, DepreciationResult]
    summary: Dict[str, Any]


# ============== Remaining Useful Life (RUL) ==============

class RULInput(BaseModel):
    """Input for RUL calculation"""
    # Time-based
    commissioning_date: date
    expected_useful_life_months: int
    calculation_date: date = Field(default_factory=date.today)
    
    # Usage-based (optional)
    usage_metric_type: Optional[str] = None  # hours, mileage, cycles
    current_usage: Optional[int] = None
    max_expected_usage: Optional[int] = None
    
    # Condition-based (optional)
    condition_score: Optional[Decimal] = Field(default=None, ge=0, le=100, description="0-100 condition score")
    last_inspection_date: Optional[date] = None
    
    # Contract-based (optional)
    warranty_end_date: Optional[date] = None
    amc_end_date: Optional[date] = None
    
    # Weights for calculation
    time_weight: Decimal = Decimal("0.5")
    usage_weight: Decimal = Decimal("0.3")
    condition_weight: Decimal = Decimal("0.2")


class RULResult(BaseModel):
    """Result of RUL calculation"""
    # Overall result
    remaining_life_days: int
    expected_eol_date: date
    life_consumed_pct: Decimal
    confidence_score: Decimal
    
    # Factor breakdown
    time_based_rul_days: Optional[int] = None
    usage_based_rul_days: Optional[int] = None
    condition_based_rul_days: Optional[int] = None
    contract_based_rul_days: Optional[int] = None
    
    # Limiting factor
    limiting_factor: str
    
    # Audit trail
    inputs_summary: Dict[str, Any]
    calculation_trace: Dict[str, Any]
    calculated_at: datetime


# ============== Health Score ==============

class HealthScoreInput(BaseModel):
    """Input for health score calculation"""
    # Age factor
    commissioning_date: date
    expected_useful_life_months: int
    calculation_date: date = Field(default_factory=date.today)
    
    # Condition factor
    condition_score: Optional[Decimal] = Field(default=None, ge=0, le=100)
    
    # Maintenance factor
    maintenance_score: Optional[Decimal] = Field(default=None, ge=0, le=100)
    days_since_last_maintenance: Optional[int] = None
    maintenance_interval_days: Optional[int] = None
    
    # Performance factor
    performance_score: Optional[Decimal] = Field(default=None, ge=0, le=100)
    
    # Weights
    age_weight: Decimal = Decimal("0.4")
    condition_weight: Decimal = Decimal("0.3")
    maintenance_weight: Decimal = Decimal("0.2")
    performance_weight: Decimal = Decimal("0.1")


class HealthScoreResult(BaseModel):
    """Result of health score calculation"""
    health_score: Decimal = Field(..., ge=0, le=100)
    health_status: str  # excellent, good, fair, poor, critical
    
    # Factor breakdown
    age_score: Decimal
    condition_score: Decimal
    maintenance_score: Decimal
    performance_score: Decimal
    
    # Recommendations
    recommendations: List[str]
    
    # Audit trail
    calculation_trace: Dict[str, Any]
    calculated_at: datetime


# ============== Engine Run ==============

class EngineRunCreate(BaseModel):
    """Request to create an engine run"""
    trigger_type: TriggerType = TriggerType.MANUAL
    filters: Optional[Dict[str, Any]] = None  # category, status, location filters
    asset_ids: Optional[List[str]] = None  # Specific assets to process


class EngineRun(BaseModel):
    """Engine run record"""
    id: str
    trigger_type: TriggerType
    status: EngineRunStatus
    
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    filters: Optional[Dict[str, Any]] = None
    
    total_assets: int = 0
    processed_count: int = 0
    error_count: int = 0
    alerts_created: int = 0
    
    error_details: Optional[Dict[str, Any]] = None
    
    created_at: datetime


class EngineRunResult(BaseModel):
    """Result of an engine run"""
    run_id: str
    status: str  # Use str instead of enum for flexibility
    
    # Summary statistics
    summary: Dict[str, Any]
    
    # Sample results (first N)
    sample_results: List[Dict[str, Any]]
    
    # Errors (if any)
    errors: List[Dict[str, Any]] = []


# ============== Rule Sets ==============

class RuleSetBase(BaseModel):
    """Base rule set configuration"""
    name: str
    category_id: Optional[str] = None  # None = default for all
    version: str = "1.0"
    
    depreciation_rules: Dict[str, Any] = Field(
        default={
            "method": "straight_line",
            "useful_life_months": 60,
            "salvage_pct": 10,
            "books": [
                {"book_name": "corporate", "method": "straight_line"},
                {"book_name": "tax", "method": "written_down_value", "rate_pct": 25}
            ]
        }
    )
    
    rul_rules: Dict[str, Any] = Field(
        default={
            "primary_method": "time_based",
            "factors": {
                "time_based": {"weight": 0.5},
                "usage_based": {"weight": 0.3},
                "condition_based": {"weight": 0.2}
            }
        }
    )
    
    health_score_rules: Dict[str, Any] = Field(
        default={
            "age_weight": 0.4,
            "condition_weight": 0.3,
            "maintenance_weight": 0.2,
            "performance_weight": 0.1
        }
    )
    
    alert_rules: Dict[str, Any] = Field(
        default={
            "eol_warning_days": 180,
            "warranty_warning_days": 90,
            "health_critical_threshold": 30
        }
    )


class RuleSetCreate(RuleSetBase):
    pass


class RuleSet(RuleSetBase):
    id: str
    is_active: bool = True
    effective_from: date
    effective_to: Optional[date] = None
    created_at: datetime

    class Config:
        from_attributes = True
