"""
Lifespan Engine API Routes
"""
from typing import Optional, List
from datetime import date
from decimal import Decimal
from fastapi import APIRouter, HTTPException, Query, Body

from ..schemas.asset import DepreciationMethod
from ..schemas.engine import (
    DepreciationInput,
    DepreciationResult,
    MultiBookDepreciationInput,
    MultiBookDepreciationResult,
    RULInput,
    RULResult,
    HealthScoreInput,
    HealthScoreResult,
    EngineRunCreate,
    EngineRun,
    EngineRunResult,
    TriggerType,
    RuleSet,
    RuleSetCreate,
)
from ..db.store import store
from ..services.depreciation import depreciation_service
from ..services.rul import rul_service
from ..services.health_score import health_score_service
from ..services.engine import engine_service

router = APIRouter(prefix="/api/engine", tags=["Lifespan Engine"])


# ============== Engine Runs ==============

@router.post("/run", response_model=EngineRunResult)
async def run_engine(
    trigger_type: TriggerType = TriggerType.MANUAL,
    filters: Optional[dict] = Body(None, description="Filters for assets to process"),
    asset_ids: Optional[List[str]] = Body(None, description="Specific asset IDs to process")
):
    """
    Run the lifespan engine to calculate depreciation, RUL, and health scores
    
    This is the main batch processing endpoint that would typically run:
    - Every 6 months (scheduled)
    - On-demand (manual trigger)
    - After significant events (event trigger)
    
    The engine processes all matching assets and updates their:
    - Current book value (depreciation)
    - Expected EOL date
    - Remaining useful life
    - Health score
    """
    try:
        result = engine_service.run_engine(
            trigger_type=trigger_type,
            filters=filters,
            asset_ids=asset_ids
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/runs", response_model=List[EngineRun])
async def list_engine_runs(limit: int = Query(10, ge=1, le=100)):
    """
    List recent engine runs
    """
    runs = engine_service.get_recent_runs(limit)
    return [EngineRun(**run) for run in runs]


@router.get("/runs/{run_id}")
async def get_engine_run(run_id: str):
    """
    Get details of a specific engine run
    """
    run = engine_service.get_engine_run_status(run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Engine run not found")
    
    return run


# ============== Individual Calculations ==============

@router.post("/calculate/depreciation", response_model=DepreciationResult)
async def calculate_depreciation(input_data: DepreciationInput):
    """
    Calculate depreciation for given parameters
    
    Supports multiple methods:
    - straight_line: (Cost - Salvage) / Useful Life
    - written_down_value: Book Value x Rate (declining balance)
    - units_of_production: ((Cost - Salvage) / Total Units) x Units Used
    - sum_of_years_digits: (Remaining Life / SYD) x (Cost - Salvage)
    
    Returns detailed calculation with audit trail.
    """
    try:
        result = depreciation_service.calculate(input_data)
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/calculate/depreciation/multi-book", response_model=MultiBookDepreciationResult)
async def calculate_multi_book_depreciation(input_data: MultiBookDepreciationInput):
    """
    Calculate depreciation for multiple books (e.g., corporate + tax)
    
    Different books can use different methods and parameters.
    Useful for companies that need to maintain separate depreciation
    schedules for financial reporting vs tax purposes.
    """
    try:
        result = depreciation_service.calculate_multi_book(input_data)
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/calculate/rul", response_model=RULResult)
async def calculate_rul(input_data: RULInput):
    """
    Calculate Remaining Useful Life (RUL)
    
    Considers multiple factors:
    - Time-based: Age vs expected useful life
    - Usage-based: Hours, mileage, cycles vs maximum
    - Condition-based: Inspection scores
    - Contract-based: Warranty, AMC expiry dates
    
    Returns weighted RUL with confidence score and limiting factor.
    """
    try:
        result = rul_service.calculate(input_data)
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/calculate/health", response_model=HealthScoreResult)
async def calculate_health_score(input_data: HealthScoreInput):
    """
    Calculate asset health score (0-100)
    
    Combines multiple factors:
    - Age score: Based on life consumed
    - Condition score: From inspections
    - Maintenance score: Based on maintenance history
    - Performance score: From operational metrics
    
    Returns health status (excellent/good/fair/poor/critical)
    and actionable recommendations.
    """
    try:
        result = health_score_service.calculate(input_data)
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/calculate/asset/{asset_id}")
async def calculate_asset(
    asset_id: str,
    calculation_date: Optional[date] = None
):
    """
    Calculate all metrics for a specific asset
    
    Runs depreciation, RUL, and health score calculations
    using the asset's data and applicable rule sets.
    """
    try:
        result = engine_service.calculate_asset(asset_id, calculation_date)
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============== Rule Sets ==============

rules_router = APIRouter(prefix="/api/rules", tags=["Rule Sets"])


@rules_router.get("", response_model=List[RuleSet])
async def list_rule_sets():
    """
    List all rule sets
    """
    rule_sets = store.get_rule_sets()
    return [RuleSet(**rs) for rs in rule_sets]


@rules_router.post("", response_model=RuleSet, status_code=201)
async def create_rule_set(data: RuleSetCreate):
    """
    Create a new rule set
    
    Rule sets define calculation parameters for asset categories:
    - Depreciation method and parameters
    - RUL calculation weights
    - Health score weights
    - Alert thresholds
    """
    rule_set = store.create_rule_set(data)
    return RuleSet(**rule_set)


@rules_router.get("/{rule_set_id}", response_model=RuleSet)
async def get_rule_set(rule_set_id: str):
    """
    Get a specific rule set
    """
    rule_set = store.get_rule_set(rule_set_id)
    if not rule_set:
        raise HTTPException(status_code=404, detail="Rule set not found")
    
    return RuleSet(**rule_set)


# ============== Quick Calculation Examples ==============

examples_router = APIRouter(prefix="/api/examples", tags=["Examples"])


@examples_router.get("/depreciation/straight-line")
async def example_straight_line():
    """
    Example: Straight-Line Depreciation
    
    Asset: Laptop costing INR 100,000
    Salvage: INR 10,000
    Life: 4 years (48 months)
    """
    input_data = DepreciationInput(
        purchase_cost=Decimal("100000"),
        salvage_value=Decimal("10000"),
        useful_life_months=48,
        method=DepreciationMethod.STRAIGHT_LINE,
        acquisition_date=date(2023, 1, 1),
        calculation_date=date.today(),
        book_name="example"
    )
    
    result = depreciation_service.calculate(input_data)
    
    return {
        "description": "Straight-Line Depreciation Example",
        "scenario": {
            "asset": "Laptop",
            "purchase_cost": 100000,
            "salvage_value": 10000,
            "useful_life": "4 years (48 months)",
            "acquisition_date": "2023-01-01"
        },
        "result": result
    }


@examples_router.get("/depreciation/wdv")
async def example_wdv():
    """
    Example: Written Down Value (Declining Balance) Depreciation
    
    Asset: Vehicle costing INR 1,000,000
    Rate: 25% per year
    """
    input_data = DepreciationInput(
        purchase_cost=Decimal("1000000"),
        salvage_value=Decimal("100000"),
        useful_life_months=60,
        method=DepreciationMethod.WRITTEN_DOWN_VALUE,
        depreciation_rate=Decimal("25"),
        acquisition_date=date(2022, 6, 1),
        calculation_date=date.today(),
        book_name="example"
    )
    
    result = depreciation_service.calculate(input_data)
    
    return {
        "description": "Written Down Value Depreciation Example",
        "scenario": {
            "asset": "Company Vehicle",
            "purchase_cost": 1000000,
            "salvage_value": 100000,
            "depreciation_rate": "25% per year",
            "acquisition_date": "2022-06-01"
        },
        "result": result
    }


@examples_router.get("/rul")
async def example_rul():
    """
    Example: Remaining Useful Life Calculation
    
    Asset: Server commissioned 3 years ago
    Expected life: 5 years
    Warranty ends in 6 months
    """
    input_data = RULInput(
        commissioning_date=date(2022, 1, 1),
        expected_useful_life_months=60,
        calculation_date=date.today(),
        warranty_end_date=date(2025, 6, 1),
        time_weight=Decimal("0.5"),
        usage_weight=Decimal("0.3"),
        condition_weight=Decimal("0.2")
    )
    
    result = rul_service.calculate(input_data)
    
    return {
        "description": "Remaining Useful Life Example",
        "scenario": {
            "asset": "Production Server",
            "commissioned": "2022-01-01",
            "expected_life": "5 years",
            "warranty_end": "2025-06-01"
        },
        "result": result
    }


@examples_router.get("/health")
async def example_health():
    """
    Example: Health Score Calculation
    
    Asset: HVAC system, 4 years old
    Condition score: 65 (from inspection)
    Maintenance: 30 days overdue
    """
    input_data = HealthScoreInput(
        commissioning_date=date(2021, 1, 1),
        expected_useful_life_months=120,
        calculation_date=date.today(),
        condition_score=Decimal("65"),
        days_since_last_maintenance=120,
        maintenance_interval_days=90,
        age_weight=Decimal("0.4"),
        condition_weight=Decimal("0.3"),
        maintenance_weight=Decimal("0.2"),
        performance_weight=Decimal("0.1")
    )
    
    result = health_score_service.calculate(input_data)
    
    return {
        "description": "Health Score Example",
        "scenario": {
            "asset": "HVAC System",
            "commissioned": "2021-01-01",
            "expected_life": "10 years",
            "condition_score": 65,
            "maintenance_status": "30 days overdue"
        },
        "result": result
    }
