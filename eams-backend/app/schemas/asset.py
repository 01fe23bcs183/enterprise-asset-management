"""
Asset schemas for request/response models
"""
from datetime import date, datetime
from decimal import Decimal
from enum import Enum
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field
import uuid


class AssetStatus(str, Enum):
    """Legacy status - use LifecycleStatus for new code"""
    ACTIVE = "active"
    MAINTENANCE = "maintenance"
    DISPOSED = "disposed"
    LOST = "lost"
    PENDING = "pending"


class LifecycleStatus(str, Enum):
    """Comprehensive lifecycle status"""
    PENDING = "pending"  # Not yet commissioned
    ACTIVE = "active"  # In normal operation
    IN_SERVICE = "in_service"  # Currently being serviced
    UNDER_REPAIR = "under_repair"  # Under repair
    STANDBY = "standby"  # Available but not in use
    RETIRED = "retired"  # End of useful life
    DISPOSED = "disposed"  # Physically disposed


class AssetCondition(str, Enum):
    """Physical condition of an asset"""
    EXCELLENT = "excellent"
    GOOD = "good"
    FAIR = "fair"
    POOR = "poor"
    CRITICAL = "critical"
    NON_FUNCTIONAL = "non_functional"


class ImpairmentType(str, Enum):
    """Types of asset impairment"""
    NONE = "none"
    DAMAGED = "damaged"
    CORRUPTED = "corrupted"  # For IT assets - data/software issues
    LOST = "lost"
    STOLEN = "stolen"
    OBSOLETE = "obsolete"
    WRITE_OFF = "write_off"


class MaintenanceState(str, Enum):
    """Current maintenance status"""
    OK = "ok"
    DUE_SOON = "due_soon"
    DUE = "due"
    OVERDUE = "overdue"
    IN_PROGRESS = "in_progress"
    NOT_APPLICABLE = "not_applicable"


class AssetType(str, Enum):
    IT = "it"
    VEHICLE = "vehicle"
    EQUIPMENT = "equipment"
    FACILITY = "facility"
    FURNITURE = "furniture"
    OTHER = "other"


class DepreciationMethod(str, Enum):
    STRAIGHT_LINE = "straight_line"
    WRITTEN_DOWN_VALUE = "written_down_value"
    UNITS_OF_PRODUCTION = "units_of_production"
    SUM_OF_YEARS_DIGITS = "sum_of_years_digits"


class AssetCategoryBase(BaseModel):
    name: str
    code: Optional[str] = None
    asset_type: AssetType = AssetType.OTHER
    default_useful_life_months: int = 60
    default_depreciation_method: DepreciationMethod = DepreciationMethod.STRAIGHT_LINE
    default_salvage_pct: Decimal = Decimal("10.0")
    description: Optional[str] = None


class AssetCategoryCreate(AssetCategoryBase):
    pass


class AssetCategory(AssetCategoryBase):
    id: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class AssetBase(BaseModel):
    asset_tag: str = Field(..., description="Unique asset identifier")
    name: str = Field(..., description="Asset name")
    description: Optional[str] = None
    category_id: str
    status: AssetStatus = AssetStatus.ACTIVE  # Legacy field
    
    # New comprehensive status fields
    lifecycle_status: LifecycleStatus = LifecycleStatus.ACTIVE
    condition: AssetCondition = AssetCondition.GOOD
    impairment: ImpairmentType = ImpairmentType.NONE
    maintenance_state: MaintenanceState = MaintenanceState.OK
    
    # Financial
    purchase_cost: Decimal = Field(..., gt=0, description="Original purchase cost")
    currency: str = "INR"
    salvage_value: Optional[Decimal] = None
    
    # Lifecycle dates
    acquisition_date: date
    commissioning_date: Optional[date] = None
    warranty_end_date: Optional[date] = None
    useful_life_months: Optional[int] = None
    disposal_date: Optional[date] = None
    disposal_method: Optional[str] = None
    disposal_value: Optional[Decimal] = None
    
    # Maintenance tracking
    last_service_date: Optional[date] = None
    next_service_due: Optional[date] = None
    last_inspection_date: Optional[date] = None
    maintenance_interval_days: Optional[int] = None  # Days between services
    
    # Usage tracking (for meter-based maintenance)
    current_meter_reading: Optional[int] = None
    meter_unit: Optional[str] = None  # km, hours, cycles, etc.
    
    # Location
    location: Optional[str] = None
    department: Optional[str] = None
    custodian: Optional[str] = None
    
    # Extended attributes (flexible)
    attributes: Optional[Dict[str, Any]] = None


class AssetCreate(AssetBase):
    pass


class AssetUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    status: Optional[AssetStatus] = None
    
    # New comprehensive status fields
    lifecycle_status: Optional[LifecycleStatus] = None
    condition: Optional[AssetCondition] = None
    impairment: Optional[ImpairmentType] = None
    maintenance_state: Optional[MaintenanceState] = None
    
    # Financial
    salvage_value: Optional[Decimal] = None
    disposal_date: Optional[date] = None
    disposal_method: Optional[str] = None
    disposal_value: Optional[Decimal] = None
    
    # Lifecycle
    warranty_end_date: Optional[date] = None
    useful_life_months: Optional[int] = None
    
    # Maintenance tracking
    last_service_date: Optional[date] = None
    next_service_due: Optional[date] = None
    last_inspection_date: Optional[date] = None
    maintenance_interval_days: Optional[int] = None
    
    # Usage tracking
    current_meter_reading: Optional[int] = None
    meter_unit: Optional[str] = None
    
    # Location
    location: Optional[str] = None
    department: Optional[str] = None
    custodian: Optional[str] = None
    attributes: Optional[Dict[str, Any]] = None


class Asset(AssetBase):
    id: str
    current_book_value: Optional[Decimal] = None
    expected_eol_date: Optional[date] = None
    remaining_life_days: Optional[int] = None
    health_score: Optional[Decimal] = None
    last_engine_run_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class AssetWithCalculations(Asset):
    """Asset with full calculation details"""
    depreciation_details: Optional[Dict[str, Any]] = None
    rul_details: Optional[Dict[str, Any]] = None
    health_details: Optional[Dict[str, Any]] = None


class AssetList(BaseModel):
    items: List[Asset]
    total: int
    page: int
    page_size: int
    total_pages: int
