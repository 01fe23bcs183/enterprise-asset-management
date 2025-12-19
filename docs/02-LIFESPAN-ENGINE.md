# Lifespan Engine - Core Documentation

The Lifespan Engine is the heart of the Enterprise Asset Management System. It calculates three critical metrics for each asset:
1. **Depreciation** - Current book value based on accounting rules
2. **Remaining Useful Life (RUL)** - Estimated time until replacement
3. **Health Score** - Overall asset condition (0-100%)

## Engine Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      LIFESPAN ENGINE                             │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐  │
│  │  DEPRECIATION   │  │      RUL        │  │  HEALTH SCORE   │  │
│  │   CALCULATOR    │  │   CALCULATOR    │  │   CALCULATOR    │  │
│  │                 │  │                 │  │                 │  │
│  │ • Straight-Line │  │ • Time-based    │  │ • Age factor    │  │
│  │ • WDV (Declin.) │  │ • Usage-based   │  │ • Condition     │  │
│  │ • Units of Prod │  │ • Condition     │  │ • Maintenance   │  │
│  │ • Sum of Years  │  │ • Contract      │  │ • Performance   │  │
│  │                 │  │                 │  │ • Impairment    │  │
│  └────────┬────────┘  └────────┬────────┘  └────────┬────────┘  │
│           │                    │                    │            │
│           └────────────────────┼────────────────────┘            │
│                                │                                 │
│                                ▼                                 │
│                    ┌─────────────────────┐                      │
│                    │   ENGINE SERVICE    │                      │
│                    │   (Orchestrator)    │                      │
│                    │                     │                      │
│                    │ • Runs all calcs    │                      │
│                    │ • Aggregates stats  │                      │
│                    │ • Updates assets    │                      │
│                    │ • Returns results   │                      │
│                    └─────────────────────┘                      │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 1. Depreciation Calculator

**File**: `eams-backend/app/services/depreciation.py`

Depreciation calculates how an asset's value decreases over time. The system supports four industry-standard methods.

### 1.1 Straight-Line Depreciation

The simplest and most common method. Spreads the cost evenly over the asset's useful life.

**Formula**:
```
Annual Depreciation = (Purchase Cost - Salvage Value) / Useful Life Years

Current Book Value = Purchase Cost - (Annual Depreciation × Years Elapsed)
```

**Example**:
```
Asset: Dell Laptop
Purchase Cost: ₹85,000
Salvage Value: ₹8,500 (10%)
Useful Life: 4 years
Years Elapsed: 2 years

Annual Depreciation = (85,000 - 8,500) / 4 = ₹19,125/year
Accumulated Depreciation = 19,125 × 2 = ₹38,250
Current Book Value = 85,000 - 38,250 = ₹46,750
```

**Code Implementation**:
```python
def calculate_straight_line(
    purchase_cost: Decimal,
    salvage_value: Decimal,
    useful_life_months: int,
    months_in_service: int
) -> DepreciationResult:
    depreciable_amount = purchase_cost - salvage_value
    monthly_depreciation = depreciable_amount / useful_life_months
    accumulated = min(monthly_depreciation * months_in_service, depreciable_amount)
    current_book_value = max(purchase_cost - accumulated, salvage_value)
    
    return DepreciationResult(
        method="straight_line",
        current_book_value=current_book_value,
        accumulated_depreciation=accumulated,
        monthly_depreciation=monthly_depreciation
    )
```

### 1.2 Written Down Value (WDV) / Declining Balance

Accelerated depreciation - higher in early years, lower in later years. Common for tax purposes.

**Formula**:
```
Depreciation Rate = 1 - (Salvage Value / Purchase Cost)^(1/Useful Life Years)

Year N Book Value = Purchase Cost × (1 - Rate)^N
```

**Example**:
```
Asset: Server
Purchase Cost: ₹5,00,000
Salvage Value: ₹50,000 (10%)
Useful Life: 5 years

Rate = 1 - (50,000/500,000)^(1/5) = 1 - 0.631 = 0.369 (36.9%)

Year 1: 500,000 × (1-0.369)^1 = ₹315,500
Year 2: 500,000 × (1-0.369)^2 = ₹199,081
Year 3: 500,000 × (1-0.369)^3 = ₹125,620
```

**Code Implementation**:
```python
def calculate_wdv(
    purchase_cost: Decimal,
    salvage_value: Decimal,
    useful_life_months: int,
    months_in_service: int
) -> DepreciationResult:
    useful_life_years = useful_life_months / 12
    
    # Calculate WDV rate
    if salvage_value <= 0:
        salvage_value = purchase_cost * Decimal("0.05")  # 5% minimum
    
    rate = 1 - (salvage_value / purchase_cost) ** (1 / useful_life_years)
    years_elapsed = months_in_service / 12
    
    current_book_value = purchase_cost * ((1 - Decimal(str(rate))) ** Decimal(str(years_elapsed)))
    current_book_value = max(current_book_value, salvage_value)
    accumulated = purchase_cost - current_book_value
    
    return DepreciationResult(
        method="written_down_value",
        current_book_value=current_book_value,
        accumulated_depreciation=accumulated,
        depreciation_rate=rate
    )
```

### 1.3 Units of Production

Depreciation based on actual usage rather than time. Ideal for machinery and vehicles.

**Formula**:
```
Depreciation per Unit = (Purchase Cost - Salvage Value) / Total Expected Units

Current Depreciation = Depreciation per Unit × Units Used
```

**Example**:
```
Asset: Delivery Vehicle
Purchase Cost: ₹12,00,000
Salvage Value: ₹1,20,000
Expected Kilometers: 200,000 km
Current Odometer: 75,000 km

Depreciation per km = (1,200,000 - 120,000) / 200,000 = ₹5.40/km
Accumulated Depreciation = 5.40 × 75,000 = ₹4,05,000
Current Book Value = 1,200,000 - 405,000 = ₹7,95,000
```

**Code Implementation**:
```python
def calculate_units_of_production(
    purchase_cost: Decimal,
    salvage_value: Decimal,
    total_expected_units: int,
    units_used: int
) -> DepreciationResult:
    depreciable_amount = purchase_cost - salvage_value
    depreciation_per_unit = depreciable_amount / total_expected_units
    accumulated = min(depreciation_per_unit * units_used, depreciable_amount)
    current_book_value = max(purchase_cost - accumulated, salvage_value)
    
    return DepreciationResult(
        method="units_of_production",
        current_book_value=current_book_value,
        accumulated_depreciation=accumulated,
        depreciation_per_unit=depreciation_per_unit,
        usage_percentage=(units_used / total_expected_units) * 100
    )
```

### 1.4 Sum of Years' Digits (SYD)

Another accelerated method that provides higher depreciation in early years.

**Formula**:
```
Sum of Years = n(n+1)/2  where n = useful life in years

Year Y Depreciation = (Remaining Years / Sum of Years) × Depreciable Amount
```

**Example**:
```
Asset: HVAC System
Purchase Cost: ₹8,00,000
Salvage Value: ₹80,000
Useful Life: 5 years

Sum of Years = 5(5+1)/2 = 15

Year 1: (5/15) × 720,000 = ₹2,40,000
Year 2: (4/15) × 720,000 = ₹1,92,000
Year 3: (3/15) × 720,000 = ₹1,44,000
Year 4: (2/15) × 720,000 = ₹96,000
Year 5: (1/15) × 720,000 = ₹48,000
```

---

## 2. Remaining Useful Life (RUL) Calculator

**File**: `eams-backend/app/services/rul.py`

RUL estimates how much longer an asset can be used before replacement. It uses a weighted combination of four factors.

### 2.1 RUL Factors

| Factor | Weight | Description |
|--------|--------|-------------|
| Time-based | 30% | Based on useful life remaining |
| Usage-based | 25% | Based on meter/usage readings |
| Condition-based | 25% | Based on physical condition |
| Contract-based | 20% | Based on warranty/contract end |

### 2.2 Factor Calculations

**Time-Based RUL**:
```python
time_remaining_days = max(0, useful_life_days - days_in_service)
```

**Usage-Based RUL** (if meter readings available):
```python
usage_percentage = current_reading / expected_total_usage
usage_remaining_days = (1 - usage_percentage) * useful_life_days
```

**Condition-Based RUL**:
```python
condition_factors = {
    "excellent": 1.2,   # 20% bonus
    "good": 1.0,        # Normal
    "fair": 0.8,        # 20% reduction
    "poor": 0.5,        # 50% reduction
    "critical": 0.2,    # 80% reduction
    "non_functional": 0 # No remaining life
}
condition_rul = time_remaining_days * condition_factors[condition]
```

**Contract-Based RUL**:
```python
# Minimum of warranty end, contract end, or compliance due date
contract_remaining_days = min(
    days_until_warranty_end,
    days_until_contract_end,
    days_until_compliance_due
)
```

### 2.3 Weighted RUL Calculation

```python
def calculate_rul(asset: Asset) -> RULResult:
    # Calculate individual factors
    time_rul = calculate_time_based_rul(asset)
    usage_rul = calculate_usage_based_rul(asset)
    condition_rul = calculate_condition_based_rul(asset)
    contract_rul = calculate_contract_based_rul(asset)
    
    # Apply weights
    weights = {
        "time": 0.30,
        "usage": 0.25,
        "condition": 0.25,
        "contract": 0.20
    }
    
    # Weighted average (skip factors with no data)
    total_weight = 0
    weighted_sum = 0
    
    for factor, value in [("time", time_rul), ("usage", usage_rul), 
                          ("condition", condition_rul), ("contract", contract_rul)]:
        if value is not None:
            weighted_sum += value * weights[factor]
            total_weight += weights[factor]
    
    final_rul = weighted_sum / total_weight if total_weight > 0 else 0
    
    # Apply hard constraints (never exceed contract/warranty)
    if contract_rul is not None:
        final_rul = min(final_rul, contract_rul)
    
    return RULResult(
        remaining_life_days=int(final_rul),
        time_factor=time_rul,
        usage_factor=usage_rul,
        condition_factor=condition_rul,
        contract_factor=contract_rul,
        confidence=calculate_confidence(asset)
    )
```

### 2.4 Confidence Scoring

The RUL calculation includes a confidence score based on data availability:

```python
def calculate_confidence(asset: Asset) -> str:
    score = 0
    max_score = 4
    
    # Check data availability
    if asset.purchase_date:
        score += 1
    if asset.useful_life_months:
        score += 1
    if asset.condition:
        score += 1
    if asset.warranty_end_date or asset.contract_end_date:
        score += 1
    
    percentage = score / max_score
    
    if percentage >= 0.75:
        return "high"
    elif percentage >= 0.5:
        return "medium"
    else:
        return "low"
```

---

## 3. Health Score Calculator

**File**: `eams-backend/app/services/health_score.py`

Health Score provides a single 0-100% metric representing overall asset health.

### 3.1 Health Score Components

| Component | Weight | Range | Description |
|-----------|--------|-------|-------------|
| Age Factor | 25% | 0-100 | Based on % of useful life consumed |
| Condition Factor | 30% | 0-100 | Based on physical condition |
| Maintenance Factor | 25% | 0-100 | Based on maintenance status |
| Performance Factor | 20% | 0-100 | Based on operational metrics |

### 3.2 Component Calculations

**Age Factor**:
```python
def calculate_age_factor(asset: Asset) -> float:
    if not asset.purchase_date or not asset.useful_life_months:
        return 50.0  # Default to neutral
    
    months_in_service = (today - asset.purchase_date).days / 30
    life_consumed = months_in_service / asset.useful_life_months
    
    # Score decreases as life is consumed
    # 0% consumed = 100 score, 100% consumed = 0 score
    return max(0, 100 * (1 - life_consumed))
```

**Condition Factor**:
```python
def calculate_condition_factor(condition: str) -> float:
    condition_scores = {
        "excellent": 100,
        "good": 80,
        "fair": 60,
        "poor": 40,
        "critical": 20,
        "non_functional": 0
    }
    return condition_scores.get(condition, 50)
```

**Maintenance Factor**:
```python
def calculate_maintenance_factor(asset: Asset) -> float:
    maintenance_scores = {
        "ok": 100,           # All maintenance up to date
        "due_soon": 80,      # Maintenance due within 30 days
        "due": 60,           # Maintenance due now
        "overdue": 30,       # Maintenance overdue
        "in_progress": 70,   # Currently being serviced
        "not_applicable": 100 # No maintenance required
    }
    return maintenance_scores.get(asset.maintenance_state, 50)
```

**Performance Factor** (placeholder for future integration):
```python
def calculate_performance_factor(asset: Asset) -> float:
    # Future: integrate with monitoring systems
    # For now, derive from condition
    if asset.condition == "excellent":
        return 100
    elif asset.condition == "good":
        return 85
    elif asset.condition == "fair":
        return 70
    elif asset.condition == "poor":
        return 50
    else:
        return 30
```

### 3.3 Impairment Penalties

Impaired assets receive additional penalties:

```python
def apply_impairment_penalty(base_score: float, impairment: str) -> float:
    penalties = {
        "none": 0,
        "damaged": 30,      # -30 points
        "corrupted": 40,    # -40 points
        "lost": 100,        # Asset is lost, score = 0
        "stolen": 100,      # Asset is stolen, score = 0
        "obsolete": 50,     # -50 points
        "write_off": 100    # Fully written off, score = 0
    }
    
    penalty = penalties.get(impairment, 0)
    return max(0, base_score - penalty)
```

### 3.4 Final Health Score Calculation

```python
def calculate_health_score(asset: Asset) -> HealthScoreResult:
    # Calculate components
    age_factor = calculate_age_factor(asset)
    condition_factor = calculate_condition_factor(asset.condition)
    maintenance_factor = calculate_maintenance_factor(asset)
    performance_factor = calculate_performance_factor(asset)
    
    # Apply weights
    weights = {
        "age": 0.25,
        "condition": 0.30,
        "maintenance": 0.25,
        "performance": 0.20
    }
    
    base_score = (
        age_factor * weights["age"] +
        condition_factor * weights["condition"] +
        maintenance_factor * weights["maintenance"] +
        performance_factor * weights["performance"]
    )
    
    # Apply impairment penalty
    final_score = apply_impairment_penalty(base_score, asset.impairment)
    
    return HealthScoreResult(
        health_score=round(final_score, 1),
        age_factor=age_factor,
        condition_factor=condition_factor,
        maintenance_factor=maintenance_factor,
        performance_factor=performance_factor,
        impairment_penalty=penalties.get(asset.impairment, 0)
    )
```

---

## 4. Engine Service (Orchestrator)

**File**: `eams-backend/app/services/engine.py`

The Engine Service coordinates all calculations and produces the final results.

### 4.1 Engine Run Process

```python
async def run_engine() -> EngineRunResult:
    start_time = datetime.now()
    run_id = f"RUN-{start_time.strftime('%Y%m%d-%H%M%S')}"
    
    results = []
    errors = []
    
    # Get all assets
    assets = store.get_all_assets()
    
    for asset in assets:
        try:
            # Calculate depreciation
            depreciation = calculate_depreciation(asset)
            
            # Calculate RUL
            rul = calculate_rul(asset)
            
            # Calculate health score
            health = calculate_health_score(asset)
            
            # Update asset with calculated values
            store.update_asset(asset.id, {
                "current_book_value": depreciation.current_book_value,
                "accumulated_depreciation": depreciation.accumulated_depreciation,
                "remaining_life_days": rul.remaining_life_days,
                "health_score": health.health_score
            })
            
            results.append(AssetResult(
                asset_id=asset.id,
                asset_tag=asset.asset_tag,
                status="success",
                depreciation=depreciation,
                rul=rul,
                health=health
            ))
            
        except Exception as e:
            errors.append({
                "asset_id": asset.id,
                "error": str(e)
            })
    
    # Calculate summary statistics
    summary = calculate_summary(results)
    
    return EngineRunResult(
        run_id=run_id,
        status="completed",
        started_at=start_time,
        completed_at=datetime.now(),
        summary=summary,
        results=results,
        errors=errors
    )
```

### 4.2 Summary Statistics

```python
def calculate_summary(results: List[AssetResult]) -> EngineSummary:
    successful = [r for r in results if r.status == "success"]
    
    return EngineSummary(
        total_assets=len(results),
        processed=len(successful),
        failed=len(results) - len(successful),
        success_rate=f"{(len(successful)/len(results)*100):.1f}%",
        
        # Financial metrics
        total_book_value=sum(r.depreciation.current_book_value for r in successful),
        avg_book_value=mean([r.depreciation.current_book_value for r in successful]),
        
        # Health metrics
        avg_health_score=mean([r.health.health_score for r in successful]),
        critical_health_count=len([r for r in successful if r.health.health_score < 30]),
        
        # RUL metrics
        avg_remaining_life_days=mean([r.rul.remaining_life_days for r in successful]),
        eol_within_180_days=len([r for r in successful if r.rul.remaining_life_days < 180]),
        
        duration_seconds=(completed_at - started_at).total_seconds()
    )
```

---

## 5. Configuration Options

### 5.1 Depreciation Method Selection

Each asset category can have a default depreciation method:

```python
DEPRECIATION_METHODS = {
    "straight_line": "Even distribution over useful life",
    "written_down_value": "Accelerated, higher early depreciation",
    "units_of_production": "Based on actual usage",
    "sum_of_years_digits": "Accelerated, declining balance"
}

# Category defaults
CATEGORY_DEFAULTS = {
    "IT_HARDWARE": {
        "method": "straight_line",
        "useful_life_months": 48,
        "salvage_percentage": 10
    },
    "VEHICLES": {
        "method": "units_of_production",
        "useful_life_months": 96,
        "salvage_percentage": 15
    },
    "FURNITURE": {
        "method": "straight_line",
        "useful_life_months": 120,
        "salvage_percentage": 5
    }
}
```

### 5.2 Health Score Thresholds

```python
HEALTH_THRESHOLDS = {
    "excellent": (80, 100),  # 80-100%
    "good": (60, 79),        # 60-79%
    "fair": (40, 59),        # 40-59%
    "poor": (20, 39),        # 20-39%
    "critical": (0, 19)      # 0-19%
}
```

### 5.3 Alert Thresholds

```python
ALERT_THRESHOLDS = {
    "critical_health": 30,           # Health score below 30%
    "warranty_expiring_days": 30,    # Warranty expires within 30 days
    "service_overdue_days": 0,       # Any overdue service
    "eol_approaching_days": 180      # EOL within 180 days
}
```

---

## 6. Audit Trail

Every engine run produces a complete audit trail:

```json
{
  "run_id": "RUN-20251219-150000",
  "asset_id": "asset-001",
  "calculations": {
    "depreciation": {
      "method": "straight_line",
      "inputs": {
        "purchase_cost": 85000,
        "salvage_value": 8500,
        "useful_life_months": 48,
        "months_in_service": 24
      },
      "outputs": {
        "current_book_value": 46750,
        "accumulated_depreciation": 38250,
        "monthly_depreciation": 1593.75
      }
    },
    "rul": {
      "inputs": {
        "time_remaining_days": 730,
        "condition": "good",
        "warranty_end_date": "2025-06-01"
      },
      "outputs": {
        "remaining_life_days": 548,
        "confidence": "high"
      }
    },
    "health_score": {
      "inputs": {
        "age_factor": 50,
        "condition_factor": 80,
        "maintenance_factor": 100,
        "performance_factor": 85
      },
      "outputs": {
        "health_score": 76.25,
        "impairment_penalty": 0
      }
    }
  },
  "timestamp": "2025-12-19T15:00:00Z"
}
```

This audit trail enables:
- Compliance reporting
- Calculation verification
- Historical analysis
- Debugging and troubleshooting
