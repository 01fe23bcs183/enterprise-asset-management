"""
Maintenance and Service Management Schemas

Covers:
- Maintenance schedules (preventive maintenance)
- Work orders (service requests)
- Service records (completed services)
- Warranties and contracts
- Asset conditions and impairments
"""
from datetime import date, datetime
from decimal import Decimal
from enum import Enum
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field


# ============== Enums ==============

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
    DUE_SOON = "due_soon"  # Within warning threshold
    DUE = "due"
    OVERDUE = "overdue"
    IN_PROGRESS = "in_progress"
    NOT_APPLICABLE = "not_applicable"


class LifecycleStatus(str, Enum):
    """Asset lifecycle status"""
    PENDING = "pending"  # Not yet commissioned
    ACTIVE = "active"  # In normal operation
    IN_SERVICE = "in_service"  # Currently being serviced
    UNDER_REPAIR = "under_repair"  # Under repair
    STANDBY = "standby"  # Available but not in use
    RETIRED = "retired"  # End of useful life
    DISPOSED = "disposed"  # Physically disposed


class MaintenanceType(str, Enum):
    """Types of maintenance"""
    PREVENTIVE = "preventive"  # Scheduled maintenance
    CORRECTIVE = "corrective"  # Fix after failure
    EMERGENCY = "emergency"  # Urgent unplanned
    INSPECTION = "inspection"  # Condition assessment
    CALIBRATION = "calibration"  # For equipment requiring calibration


class WorkOrderStatus(str, Enum):
    """Work order status"""
    DRAFT = "draft"
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    ON_HOLD = "on_hold"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class WorkOrderPriority(str, Enum):
    """Work order priority"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ScheduleFrequency(str, Enum):
    """Maintenance schedule frequency"""
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    QUARTERLY = "quarterly"
    SEMI_ANNUAL = "semi_annual"
    ANNUAL = "annual"
    CUSTOM_DAYS = "custom_days"
    METER_BASED = "meter_based"  # Based on usage (km, hours, cycles)


class ContractType(str, Enum):
    """Types of service contracts"""
    WARRANTY = "warranty"
    AMC = "amc"  # Annual Maintenance Contract
    EXTENDED_WARRANTY = "extended_warranty"
    SERVICE_AGREEMENT = "service_agreement"
    LEASE = "lease"
    RENTAL = "rental"


class ExpiryType(str, Enum):
    """Types of expiry to track"""
    WARRANTY = "warranty"
    CONTRACT = "contract"
    LICENSE = "license"  # Software license
    CALIBRATION = "calibration"
    CERTIFICATION = "certification"
    USEFUL_LIFE = "useful_life"


# ============== Maintenance Schedule Schemas ==============

class MaintenanceScheduleBase(BaseModel):
    """Base schema for maintenance schedules"""
    asset_id: str
    name: str = Field(..., description="Schedule name, e.g., 'Quarterly HVAC Service'")
    maintenance_type: MaintenanceType = MaintenanceType.PREVENTIVE
    frequency: ScheduleFrequency = ScheduleFrequency.QUARTERLY
    interval_days: Optional[int] = None  # For CUSTOM_DAYS frequency
    meter_interval: Optional[int] = None  # For METER_BASED (e.g., every 5000 km)
    meter_unit: Optional[str] = None  # km, hours, cycles, etc.
    
    estimated_duration_hours: Optional[Decimal] = None
    estimated_cost: Optional[Decimal] = None
    
    instructions: Optional[str] = None
    checklist: Optional[List[str]] = None  # List of tasks to perform
    
    vendor_id: Optional[str] = None
    vendor_name: Optional[str] = None
    
    is_active: bool = True
    warning_days: int = 7  # Days before due to show warning


class MaintenanceScheduleCreate(MaintenanceScheduleBase):
    start_date: date = Field(..., description="When to start the schedule")


class MaintenanceSchedule(MaintenanceScheduleBase):
    id: str
    start_date: date
    last_completed_date: Optional[date] = None
    next_due_date: Optional[date] = None
    current_meter_reading: Optional[int] = None
    next_due_meter: Optional[int] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ============== Work Order Schemas ==============

class WorkOrderBase(BaseModel):
    """Base schema for work orders"""
    asset_id: str
    title: str
    description: Optional[str] = None
    maintenance_type: MaintenanceType = MaintenanceType.CORRECTIVE
    priority: WorkOrderPriority = WorkOrderPriority.MEDIUM
    
    schedule_id: Optional[str] = None  # Link to maintenance schedule if preventive
    
    assigned_to: Optional[str] = None
    vendor_id: Optional[str] = None
    vendor_name: Optional[str] = None
    
    estimated_hours: Optional[Decimal] = None
    estimated_cost: Optional[Decimal] = None
    
    due_date: Optional[date] = None
    
    notes: Optional[str] = None


class WorkOrderCreate(WorkOrderBase):
    pass


class WorkOrderUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    priority: Optional[WorkOrderPriority] = None
    status: Optional[WorkOrderStatus] = None
    assigned_to: Optional[str] = None
    vendor_name: Optional[str] = None
    estimated_hours: Optional[Decimal] = None
    estimated_cost: Optional[Decimal] = None
    actual_hours: Optional[Decimal] = None
    actual_cost: Optional[Decimal] = None
    due_date: Optional[date] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    completion_notes: Optional[str] = None
    parts_used: Optional[List[Dict[str, Any]]] = None
    downtime_hours: Optional[Decimal] = None


class WorkOrder(WorkOrderBase):
    id: str
    work_order_number: str  # Human-readable number like WO-2024-001
    status: WorkOrderStatus = WorkOrderStatus.OPEN
    
    actual_hours: Optional[Decimal] = None
    actual_cost: Optional[Decimal] = None
    parts_used: Optional[List[Dict[str, Any]]] = None  # [{name, quantity, cost}]
    
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    completion_notes: Optional[str] = None
    
    downtime_hours: Optional[Decimal] = None  # Asset downtime during repair
    
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ============== Service Record Schemas ==============

class ServiceRecordBase(BaseModel):
    """Base schema for service records (completed services)"""
    asset_id: str
    work_order_id: Optional[str] = None  # Link to work order if applicable
    
    service_type: MaintenanceType
    service_date: date
    
    description: str
    work_performed: Optional[str] = None
    
    vendor_name: Optional[str] = None
    technician_name: Optional[str] = None
    
    labor_hours: Optional[Decimal] = None
    labor_cost: Optional[Decimal] = None
    parts_cost: Optional[Decimal] = None
    total_cost: Optional[Decimal] = None
    
    parts_replaced: Optional[List[Dict[str, Any]]] = None
    
    # Condition assessment after service
    condition_before: Optional[AssetCondition] = None
    condition_after: Optional[AssetCondition] = None
    
    next_service_date: Optional[date] = None
    next_service_notes: Optional[str] = None
    
    attachments: Optional[List[str]] = None  # File paths/URLs
    notes: Optional[str] = None


class ServiceRecordCreate(ServiceRecordBase):
    pass


class ServiceRecord(ServiceRecordBase):
    id: str
    created_at: datetime

    class Config:
        from_attributes = True


# ============== Contract/Warranty Schemas ==============

class ContractBase(BaseModel):
    """Base schema for warranties and service contracts"""
    asset_id: str
    contract_type: ContractType
    contract_number: Optional[str] = None
    
    provider_name: str
    provider_contact: Optional[str] = None
    provider_phone: Optional[str] = None
    provider_email: Optional[str] = None
    
    start_date: date
    end_date: date
    
    coverage_details: Optional[str] = None
    terms_and_conditions: Optional[str] = None
    
    cost: Optional[Decimal] = None
    payment_frequency: Optional[str] = None  # monthly, annual, one-time
    
    is_active: bool = True
    auto_renew: bool = False
    renewal_reminder_days: int = 30


class ContractCreate(ContractBase):
    pass


class ContractUpdate(BaseModel):
    provider_name: Optional[str] = None
    provider_contact: Optional[str] = None
    provider_phone: Optional[str] = None
    provider_email: Optional[str] = None
    end_date: Optional[date] = None
    coverage_details: Optional[str] = None
    cost: Optional[Decimal] = None
    is_active: Optional[bool] = None
    auto_renew: Optional[bool] = None
    renewal_reminder_days: Optional[int] = None


class Contract(ContractBase):
    id: str
    days_until_expiry: Optional[int] = None
    is_expired: bool = False
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ============== Asset Condition/Inspection Schemas ==============

class InspectionBase(BaseModel):
    """Base schema for asset inspections"""
    asset_id: str
    inspection_date: date
    inspector_name: Optional[str] = None
    
    condition: AssetCondition
    condition_score: Optional[int] = Field(None, ge=0, le=100)
    
    findings: Optional[str] = None
    recommendations: Optional[str] = None
    
    checklist_results: Optional[Dict[str, bool]] = None  # {item: pass/fail}
    
    photos: Optional[List[str]] = None  # File paths/URLs
    
    next_inspection_date: Optional[date] = None


class InspectionCreate(InspectionBase):
    pass


class Inspection(InspectionBase):
    id: str
    created_at: datetime

    class Config:
        from_attributes = True


# ============== Asset Impairment Schemas ==============

class ImpairmentBase(BaseModel):
    """Base schema for asset impairment events"""
    asset_id: str
    impairment_type: ImpairmentType
    impairment_date: date
    
    description: str
    cause: Optional[str] = None
    
    estimated_repair_cost: Optional[Decimal] = None
    actual_repair_cost: Optional[Decimal] = None
    
    is_repairable: bool = True
    repair_date: Optional[date] = None
    
    insurance_claim_number: Optional[str] = None
    insurance_claim_status: Optional[str] = None
    
    write_off_value: Optional[Decimal] = None
    write_off_date: Optional[date] = None
    
    notes: Optional[str] = None


class ImpairmentCreate(ImpairmentBase):
    pass


class Impairment(ImpairmentBase):
    id: str
    is_resolved: bool = False
    resolved_date: Optional[date] = None
    created_at: datetime

    class Config:
        from_attributes = True


# ============== Expiry Tracking Schemas ==============

class ExpiryAlert(BaseModel):
    """Schema for expiry alerts"""
    asset_id: str
    asset_tag: str
    asset_name: str
    expiry_type: ExpiryType
    expiry_date: date
    days_until_expiry: int
    is_expired: bool
    details: Optional[str] = None
    contract_id: Optional[str] = None


# ============== Dashboard/Summary Schemas ==============

class MaintenanceSummary(BaseModel):
    """Summary of maintenance status"""
    total_schedules: int
    overdue_count: int
    due_soon_count: int
    in_progress_count: int
    
    open_work_orders: int
    high_priority_work_orders: int
    
    total_service_cost_ytd: Decimal
    total_downtime_hours_ytd: Decimal


class AssetHealthSummary(BaseModel):
    """Summary of asset health and conditions"""
    total_assets: int
    
    by_condition: Dict[str, int]  # {excellent: 5, good: 10, ...}
    by_lifecycle_status: Dict[str, int]  # {active: 20, retired: 5, ...}
    by_maintenance_state: Dict[str, int]  # {ok: 15, overdue: 3, ...}
    
    impaired_assets: int
    critical_health_assets: int
    
    expiring_warranties: int
    expiring_contracts: int
    approaching_eol: int


class AssetFullStatus(BaseModel):
    """Complete status of an asset including all dimensions"""
    asset_id: str
    asset_tag: str
    asset_name: str
    
    lifecycle_status: LifecycleStatus
    condition: AssetCondition
    impairment_state: ImpairmentType
    maintenance_state: MaintenanceState
    
    health_score: Optional[Decimal] = None
    remaining_life_days: Optional[int] = None
    current_book_value: Optional[Decimal] = None
    
    last_service_date: Optional[date] = None
    next_service_due: Optional[date] = None
    days_until_service: Optional[int] = None
    
    warranty_end_date: Optional[date] = None
    warranty_days_remaining: Optional[int] = None
    
    active_contracts: int = 0
    open_work_orders: int = 0
    
    alerts: List[str] = []  # List of alert messages
