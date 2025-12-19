# Data Models Documentation

This document describes all data models (schemas) used in the Enterprise Asset Management System.

---

## Core Entities

### Asset

The central entity representing any item owned by the company.

**File**: `eams-backend/app/schemas/asset.py`

```python
class Asset(BaseModel):
    # Identification
    id: str                          # Unique identifier (UUID)
    asset_tag: str                   # Human-readable tag (e.g., "LAP-001")
    name: str                        # Asset name
    description: Optional[str]       # Detailed description
    
    # Classification
    category_id: str                 # Reference to Category
    
    # Lifecycle Status
    status: LifecycleStatus          # Current lifecycle state
    condition: AssetCondition        # Physical condition
    impairment: ImpairmentType       # Damage/loss status
    maintenance_state: MaintenanceState  # Maintenance status
    
    # Financial Information
    purchase_date: date              # When acquired
    purchase_cost: Decimal           # Original cost (INR)
    salvage_value: Optional[Decimal] # Estimated end-of-life value
    useful_life_months: int          # Expected useful life
    depreciation_method: str         # Calculation method
    
    # Calculated Values (from Engine)
    current_book_value: Optional[Decimal]      # Net book value
    accumulated_depreciation: Optional[Decimal] # Total depreciation
    remaining_life_days: Optional[int]         # RUL in days
    health_score: Optional[float]              # 0-100%
    
    # Warranty & Contracts
    warranty_end_date: Optional[date]
    contract_end_date: Optional[date]
    
    # Location & Assignment
    location: Optional[str]          # Physical location
    assigned_to: Optional[str]       # Person/department
    
    # Usage Tracking (for units-of-production)
    meter_reading: Optional[int]     # Current usage reading
    expected_total_usage: Optional[int]  # Expected lifetime usage
    
    # Audit Fields
    created_at: datetime
    updated_at: datetime
```

**Example**:
```json
{
  "id": "asset-001",
  "asset_tag": "LAP-001",
  "name": "Dell Latitude 5520",
  "description": "Employee laptop - 16GB RAM, 512GB SSD",
  "category_id": "cat-it-hardware",
  "status": "active",
  "condition": "good",
  "impairment": "none",
  "maintenance_state": "ok",
  "purchase_date": "2023-06-15",
  "purchase_cost": "85000.00",
  "salvage_value": "8500.00",
  "useful_life_months": 48,
  "depreciation_method": "straight_line",
  "current_book_value": 46750.00,
  "accumulated_depreciation": 38250.00,
  "remaining_life_days": 548,
  "health_score": 76.25,
  "warranty_end_date": "2025-06-15",
  "location": "HQ-Floor-3",
  "assigned_to": "John Doe",
  "created_at": "2023-06-15T10:00:00Z",
  "updated_at": "2025-12-19T15:00:00Z"
}
```

---

### Category

Asset classification with default depreciation rules.

```python
class Category(BaseModel):
    id: str                              # Unique identifier
    code: str                            # Short code (e.g., "IT-HW")
    name: str                            # Display name
    description: Optional[str]           # Category description
    asset_type: AssetType                # tangible/intangible
    default_useful_life_months: int      # Default useful life
    default_depreciation_method: str     # Default method
    default_salvage_percentage: float    # Default salvage %
```

**Example**:
```json
{
  "id": "cat-it-hardware",
  "code": "IT-HW",
  "name": "IT Hardware",
  "description": "Computers, laptops, servers, networking equipment",
  "asset_type": "tangible",
  "default_useful_life_months": 48,
  "default_depreciation_method": "straight_line",
  "default_salvage_percentage": 10.0
}
```

---

## Enumerations

### LifecycleStatus

Represents the current state of an asset in its lifecycle.

```python
class LifecycleStatus(str, Enum):
    PENDING = "pending"           # Not yet in service
    ACTIVE = "active"             # In normal operation
    IN_SERVICE = "in_service"     # Currently being used
    UNDER_REPAIR = "under_repair" # Being repaired
    STANDBY = "standby"           # Available but not in use
    RETIRED = "retired"           # No longer in service
    DISPOSED = "disposed"         # Sold/scrapped
    EXPIRED = "expired"           # Past useful life
    DAMAGED = "damaged"           # Physically damaged
    CORRUPTED = "corrupted"       # Data/software corrupted
    LOST = "lost"                 # Cannot be located
    STOLEN = "stolen"             # Reported stolen
```

**State Transitions**:
```
pending → active → in_service ↔ under_repair
                 ↓
              standby
                 ↓
              retired → disposed
                 
Any state → damaged/corrupted/lost/stolen (impairment)
```

---

### AssetCondition

Physical condition assessment.

```python
class AssetCondition(str, Enum):
    EXCELLENT = "excellent"       # Like new, no issues
    GOOD = "good"                 # Minor wear, fully functional
    FAIR = "fair"                 # Moderate wear, functional
    POOR = "poor"                 # Significant wear, limited function
    CRITICAL = "critical"         # Major issues, barely functional
    NON_FUNCTIONAL = "non_functional"  # Not working
```

**Condition Impact on Health Score**:
| Condition | Health Factor |
|-----------|---------------|
| excellent | 100 |
| good | 80 |
| fair | 60 |
| poor | 40 |
| critical | 20 |
| non_functional | 0 |

---

### ImpairmentType

Damage or loss classification.

```python
class ImpairmentType(str, Enum):
    NONE = "none"                 # No impairment
    DAMAGED = "damaged"           # Physical damage
    CORRUPTED = "corrupted"       # Data/software corruption
    LOST = "lost"                 # Cannot be located
    STOLEN = "stolen"             # Reported stolen
    OBSOLETE = "obsolete"         # Technologically outdated
    WRITE_OFF = "write_off"       # Fully written off
```

**Impairment Impact on Health Score**:
| Impairment | Penalty |
|------------|---------|
| none | 0 |
| damaged | -30 |
| corrupted | -40 |
| lost | -100 (score = 0) |
| stolen | -100 (score = 0) |
| obsolete | -50 |
| write_off | -100 (score = 0) |

---

### MaintenanceState

Current maintenance status.

```python
class MaintenanceState(str, Enum):
    OK = "ok"                     # All maintenance up to date
    DUE_SOON = "due_soon"         # Maintenance due within 30 days
    DUE = "due"                   # Maintenance due now
    OVERDUE = "overdue"           # Maintenance past due
    IN_PROGRESS = "in_progress"   # Currently being serviced
    NOT_APPLICABLE = "not_applicable"  # No maintenance required
```

---

### DepreciationMethod

Available depreciation calculation methods.

```python
class DepreciationMethod(str, Enum):
    STRAIGHT_LINE = "straight_line"
    WRITTEN_DOWN_VALUE = "written_down_value"
    UNITS_OF_PRODUCTION = "units_of_production"
    SUM_OF_YEARS_DIGITS = "sum_of_years_digits"
```

---

## Maintenance Entities

### WorkOrder

Service request for maintenance work.

**File**: `eams-backend/app/schemas/maintenance.py`

```python
class WorkOrder(BaseModel):
    id: str                          # Unique identifier
    asset_id: str                    # Reference to Asset
    asset_tag: str                   # Asset tag (denormalized)
    
    # Work Order Details
    type: WorkOrderType              # preventive/corrective/etc.
    priority: Priority               # low/medium/high/critical
    status: WorkOrderStatus          # open/in_progress/completed
    title: str                       # Short description
    description: Optional[str]       # Detailed description
    
    # Scheduling
    scheduled_date: Optional[date]   # Planned start date
    due_date: Optional[date]         # Must complete by
    completed_date: Optional[date]   # Actual completion
    
    # Assignment
    assigned_to: Optional[str]       # Technician/team
    
    # Time & Cost Estimates
    estimated_hours: Optional[float]
    actual_hours: Optional[float]
    labor_cost: Optional[Decimal]
    parts_cost: Optional[Decimal]
    
    # Notes
    notes: Optional[str]
    
    # Audit
    created_at: datetime
    updated_at: datetime
```

**Work Order Types**:
```python
class WorkOrderType(str, Enum):
    PREVENTIVE = "preventive"     # Scheduled maintenance
    CORRECTIVE = "corrective"     # Repair/fix issues
    INSPECTION = "inspection"     # Regular inspection
    EMERGENCY = "emergency"       # Urgent repairs
```

**Example**:
```json
{
  "id": "wo-001",
  "asset_id": "asset-001",
  "asset_tag": "LAP-001",
  "type": "preventive",
  "priority": "medium",
  "status": "open",
  "title": "Annual maintenance",
  "description": "Perform annual preventive maintenance",
  "scheduled_date": "2025-12-20",
  "due_date": "2025-12-25",
  "assigned_to": "Tech Team",
  "estimated_hours": 2.0,
  "created_at": "2025-12-15T10:00:00Z"
}
```

---

### ServiceRecord

Completed maintenance record.

```python
class ServiceRecord(BaseModel):
    id: str                          # Unique identifier
    asset_id: str                    # Reference to Asset
    asset_tag: str                   # Asset tag (denormalized)
    work_order_id: Optional[str]     # Reference to WorkOrder
    
    # Service Details
    service_type: str                # Type of service performed
    service_date: date               # When service was done
    performed_by: str                # Who performed it
    
    # Condition Tracking
    condition_before: AssetCondition # Condition before service
    condition_after: AssetCondition  # Condition after service
    
    # Description
    description: str                 # What was done
    
    # Cost Tracking
    labor_hours: float
    labor_cost: Decimal
    parts_cost: Decimal
    total_cost: Decimal
    
    # Downtime
    downtime_hours: float            # Hours asset was unavailable
    
    # Audit
    created_at: datetime
```

**Example**:
```json
{
  "id": "sr-001",
  "asset_id": "asset-001",
  "asset_tag": "LAP-001",
  "work_order_id": "wo-001",
  "service_type": "preventive",
  "service_date": "2025-06-15",
  "performed_by": "Tech Team",
  "condition_before": "fair",
  "condition_after": "good",
  "description": "Annual maintenance completed - cleaned, updated software",
  "labor_hours": 2.0,
  "labor_cost": "1000.00",
  "parts_cost": "500.00",
  "total_cost": "1500.00",
  "downtime_hours": 4.0,
  "created_at": "2025-06-15T14:00:00Z"
}
```

---

### Contract

Warranty or service contract.

```python
class Contract(BaseModel):
    id: str                          # Unique identifier
    asset_id: str                    # Reference to Asset
    asset_tag: str                   # Asset tag (denormalized)
    
    # Contract Details
    type: ContractType               # warranty/amc/etc.
    provider: str                    # Vendor/provider name
    contract_number: Optional[str]   # Contract reference
    
    # Duration
    start_date: date
    end_date: date
    
    # Coverage
    coverage: Optional[str]          # What's covered
    annual_cost: Decimal             # Annual cost (0 for warranty)
    
    # Status
    status: str                      # active/expired/cancelled
    
    # Notes
    notes: Optional[str]
```

**Contract Types**:
```python
class ContractType(str, Enum):
    WARRANTY = "warranty"                 # Manufacturer warranty
    EXTENDED_WARRANTY = "extended_warranty"
    AMC = "amc"                          # Annual Maintenance Contract
    SERVICE_CONTRACT = "service_contract"
```

**Example**:
```json
{
  "id": "contract-001",
  "asset_id": "asset-001",
  "asset_tag": "LAP-001",
  "type": "warranty",
  "provider": "Dell Inc.",
  "contract_number": "DELL-2023-001",
  "start_date": "2023-06-15",
  "end_date": "2025-06-15",
  "coverage": "Parts and labor",
  "annual_cost": "0.00",
  "status": "expired",
  "notes": "Standard manufacturer warranty"
}
```

---

### Alert

System-generated notification.

```python
class Alert(BaseModel):
    alert_type: AlertType            # Type of alert
    severity: Severity               # critical/high/medium/low
    asset_id: str                    # Reference to Asset
    asset_tag: str                   # Asset tag
    asset_name: str                  # Asset name
    message: str                     # Human-readable message
```

**Alert Types**:
```python
class AlertType(str, Enum):
    CRITICAL_HEALTH = "critical_health"
    SERVICE_OVERDUE = "service_overdue"
    WARRANTY_EXPIRED = "warranty_expired"
    WARRANTY_EXPIRING = "warranty_expiring"
    CONTRACT_EXPIRED = "contract_expired"
    CONTRACT_EXPIRING = "contract_expiring"
    IMPAIRMENT = "impairment"
    EOL_APPROACHING = "eol_approaching"
```

**Severity Levels**:
```python
class Severity(str, Enum):
    CRITICAL = "critical"    # Immediate action required
    HIGH = "high"            # Action required soon
    MEDIUM = "medium"        # Should be addressed
    LOW = "low"              # Informational
```

---

## Engine Result Models

### EngineRunResult

Result of running the lifespan engine.

**File**: `eams-backend/app/schemas/engine.py`

```python
class EngineRunResult(BaseModel):
    run_id: str                      # Unique run identifier
    status: str                      # completed/failed
    started_at: datetime
    completed_at: datetime
    summary: EngineSummary
    sample_results: List[AssetResult]
    errors: List[dict]
```

### EngineSummary

Aggregated statistics from engine run.

```python
class EngineSummary(BaseModel):
    # Counts
    total_assets: int
    processed: int
    failed: int
    success_rate: str                # e.g., "100.0%"
    
    # Financial Metrics
    total_book_value: Decimal
    avg_book_value: Decimal
    
    # Health Metrics
    avg_health_score: float
    critical_health_count: int       # Health < 30%
    
    # RUL Metrics
    avg_remaining_life_days: float
    eol_within_180_days: int         # EOL approaching
    
    # Performance
    duration_seconds: float
```

### AssetResult

Individual asset calculation result.

```python
class AssetResult(BaseModel):
    asset_id: str
    asset_tag: str
    status: str                      # success/error
    net_book_value: Decimal
    remaining_life_days: int
    health_score: float
```

---

## Request/Response Models

### CreateAssetRequest

```python
class CreateAssetRequest(BaseModel):
    asset_tag: str                   # Required, unique
    name: str                        # Required
    description: Optional[str]
    category_id: str                 # Required
    status: LifecycleStatus = "active"
    condition: AssetCondition = "good"
    purchase_date: date              # Required
    purchase_cost: Decimal           # Required
    salvage_value: Optional[Decimal]
    useful_life_months: Optional[int]
    warranty_end_date: Optional[date]
    location: Optional[str]
    assigned_to: Optional[str]
```

### UpdateAssetRequest

```python
class UpdateAssetRequest(BaseModel):
    # All fields optional for partial update
    name: Optional[str]
    description: Optional[str]
    status: Optional[LifecycleStatus]
    condition: Optional[AssetCondition]
    impairment: Optional[ImpairmentType]
    location: Optional[str]
    assigned_to: Optional[str]
    # ... other fields
```

### CreateWorkOrderRequest

```python
class CreateWorkOrderRequest(BaseModel):
    asset_id: str                    # Required
    type: WorkOrderType              # Required
    priority: Priority = "medium"
    title: str                       # Required
    description: Optional[str]
    scheduled_date: Optional[date]
    due_date: Optional[date]
    assigned_to: Optional[str]
    estimated_hours: Optional[float]
```

### CompleteWorkOrderRequest

```python
class CompleteWorkOrderRequest(BaseModel):
    actual_hours: float
    labor_cost: Decimal
    parts_cost: Decimal
    notes: Optional[str]
    condition_after: AssetCondition
```

---

## Database Schema (Production)

For production deployment with PostgreSQL:

```sql
-- Assets table
CREATE TABLE assets (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    asset_tag VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    category_id UUID REFERENCES categories(id),
    status VARCHAR(50) NOT NULL DEFAULT 'active',
    condition VARCHAR(50) NOT NULL DEFAULT 'good',
    impairment VARCHAR(50) NOT NULL DEFAULT 'none',
    maintenance_state VARCHAR(50) NOT NULL DEFAULT 'ok',
    purchase_date DATE NOT NULL,
    purchase_cost DECIMAL(15,2) NOT NULL,
    salvage_value DECIMAL(15,2),
    useful_life_months INTEGER,
    depreciation_method VARCHAR(50) DEFAULT 'straight_line',
    current_book_value DECIMAL(15,2),
    accumulated_depreciation DECIMAL(15,2),
    remaining_life_days INTEGER,
    health_score DECIMAL(5,2),
    warranty_end_date DATE,
    contract_end_date DATE,
    location VARCHAR(255),
    assigned_to VARCHAR(255),
    meter_reading INTEGER,
    expected_total_usage INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Categories table
CREATE TABLE categories (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    code VARCHAR(20) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    asset_type VARCHAR(50) NOT NULL,
    default_useful_life_months INTEGER NOT NULL,
    default_depreciation_method VARCHAR(50) NOT NULL,
    default_salvage_percentage DECIMAL(5,2) NOT NULL
);

-- Work Orders table
CREATE TABLE work_orders (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    asset_id UUID REFERENCES assets(id) ON DELETE CASCADE,
    type VARCHAR(50) NOT NULL,
    priority VARCHAR(20) NOT NULL DEFAULT 'medium',
    status VARCHAR(50) NOT NULL DEFAULT 'open',
    title VARCHAR(255) NOT NULL,
    description TEXT,
    scheduled_date DATE,
    due_date DATE,
    completed_date DATE,
    assigned_to VARCHAR(255),
    estimated_hours DECIMAL(5,2),
    actual_hours DECIMAL(5,2),
    labor_cost DECIMAL(15,2),
    parts_cost DECIMAL(15,2),
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Service Records table
CREATE TABLE service_records (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    asset_id UUID REFERENCES assets(id) ON DELETE CASCADE,
    work_order_id UUID REFERENCES work_orders(id),
    service_type VARCHAR(50) NOT NULL,
    service_date DATE NOT NULL,
    performed_by VARCHAR(255) NOT NULL,
    condition_before VARCHAR(50),
    condition_after VARCHAR(50),
    description TEXT NOT NULL,
    labor_hours DECIMAL(5,2),
    labor_cost DECIMAL(15,2),
    parts_cost DECIMAL(15,2),
    total_cost DECIMAL(15,2),
    downtime_hours DECIMAL(5,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Contracts table
CREATE TABLE contracts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    asset_id UUID REFERENCES assets(id) ON DELETE CASCADE,
    type VARCHAR(50) NOT NULL,
    provider VARCHAR(255) NOT NULL,
    contract_number VARCHAR(100),
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    coverage TEXT,
    annual_cost DECIMAL(15,2) DEFAULT 0,
    status VARCHAR(50) NOT NULL DEFAULT 'active',
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for performance
CREATE INDEX idx_assets_category ON assets(category_id);
CREATE INDEX idx_assets_status ON assets(status);
CREATE INDEX idx_assets_health ON assets(health_score);
CREATE INDEX idx_work_orders_asset ON work_orders(asset_id);
CREATE INDEX idx_work_orders_status ON work_orders(status);
CREATE INDEX idx_service_records_asset ON service_records(asset_id);
CREATE INDEX idx_contracts_asset ON contracts(asset_id);
CREATE INDEX idx_contracts_end_date ON contracts(end_date);
```

---

## Data Relationships

```
┌─────────────┐
│  Category   │
└──────┬──────┘
       │ 1:N
       ▼
┌─────────────┐      1:N      ┌─────────────┐
│   Asset     │──────────────▶│ Work Order  │
└──────┬──────┘               └──────┬──────┘
       │                             │
       │ 1:N                         │ 1:1
       ▼                             ▼
┌─────────────┐               ┌─────────────┐
│  Contract   │               │Service Rec. │
└─────────────┘               └─────────────┘
```

- **Category → Asset**: One category can have many assets
- **Asset → Work Order**: One asset can have many work orders
- **Asset → Contract**: One asset can have many contracts
- **Work Order → Service Record**: One work order creates one service record when completed
