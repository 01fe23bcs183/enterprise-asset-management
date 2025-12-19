"""
Maintenance API Router

Handles:
- Maintenance schedules (preventive maintenance)
- Work orders (service requests)
- Service records (completed services)
- Contracts and warranties
- Inspections
- Impairments
"""
from datetime import date
from typing import Optional, List
from fastapi import APIRouter, HTTPException, Query

from ..db.store import store
from ..schemas.maintenance import (
    MaintenanceSchedule, MaintenanceScheduleCreate,
    WorkOrder, WorkOrderCreate, WorkOrderUpdate,
    ServiceRecord, ServiceRecordCreate,
    Contract, ContractCreate, ContractUpdate,
    Inspection, InspectionCreate,
    Impairment, ImpairmentCreate,
    MaintenanceSummary, AssetHealthSummary, AssetFullStatus
)

router = APIRouter(prefix="/api/maintenance", tags=["maintenance"])


# ============== Maintenance Schedules ==============

@router.get("/schedules", response_model=List[MaintenanceSchedule])
async def get_maintenance_schedules(
    asset_id: Optional[str] = Query(None, description="Filter by asset ID")
):
    """Get all maintenance schedules"""
    schedules = store.get_maintenance_schedules(asset_id=asset_id)
    return schedules


@router.post("/schedules", response_model=MaintenanceSchedule)
async def create_maintenance_schedule(data: MaintenanceScheduleCreate):
    """Create a new maintenance schedule"""
    # Verify asset exists
    asset = store.get_asset(data.asset_id)
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    
    schedule = store.create_maintenance_schedule(data.model_dump())
    return schedule


@router.get("/schedules/{schedule_id}", response_model=MaintenanceSchedule)
async def get_maintenance_schedule(schedule_id: str):
    """Get a single maintenance schedule"""
    schedule = store.get_maintenance_schedule(schedule_id)
    if not schedule:
        raise HTTPException(status_code=404, detail="Schedule not found")
    return schedule


@router.delete("/schedules/{schedule_id}")
async def delete_maintenance_schedule(schedule_id: str):
    """Delete a maintenance schedule"""
    if not store.delete_maintenance_schedule(schedule_id):
        raise HTTPException(status_code=404, detail="Schedule not found")
    return {"message": "Schedule deleted"}


@router.get("/schedules/overdue", response_model=List[MaintenanceSchedule])
async def get_overdue_schedules():
    """Get all overdue maintenance schedules"""
    return store.get_overdue_schedules()


# ============== Work Orders ==============

@router.get("/work-orders", response_model=List[WorkOrder])
async def get_work_orders(
    asset_id: Optional[str] = Query(None, description="Filter by asset ID"),
    status: Optional[str] = Query(None, description="Filter by status"),
    priority: Optional[str] = Query(None, description="Filter by priority")
):
    """Get all work orders"""
    work_orders = store.get_work_orders(asset_id=asset_id, status=status, priority=priority)
    return work_orders


@router.post("/work-orders", response_model=WorkOrder)
async def create_work_order(data: WorkOrderCreate):
    """Create a new work order"""
    # Verify asset exists
    asset = store.get_asset(data.asset_id)
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    
    work_order = store.create_work_order(data.model_dump())
    return work_order


@router.get("/work-orders/{work_order_id}", response_model=WorkOrder)
async def get_work_order(work_order_id: str):
    """Get a single work order"""
    work_order = store.get_work_order(work_order_id)
    if not work_order:
        raise HTTPException(status_code=404, detail="Work order not found")
    return work_order


@router.patch("/work-orders/{work_order_id}", response_model=WorkOrder)
async def update_work_order(work_order_id: str, data: WorkOrderUpdate):
    """Update a work order"""
    work_order = store.update_work_order(work_order_id, data.model_dump(exclude_unset=True))
    if not work_order:
        raise HTTPException(status_code=404, detail="Work order not found")
    return work_order


@router.post("/work-orders/{work_order_id}/start", response_model=WorkOrder)
async def start_work_order(work_order_id: str):
    """Start working on a work order"""
    from datetime import datetime
    work_order = store.update_work_order(work_order_id, {
        "status": "in_progress",
        "started_at": datetime.utcnow()
    })
    if not work_order:
        raise HTTPException(status_code=404, detail="Work order not found")
    
    # Update asset status
    asset = store.get_asset(work_order["asset_id"])
    if asset:
        store.update_asset(work_order["asset_id"], type("obj", (object,), {"model_dump": lambda self, **kwargs: {"lifecycle_status": "in_service", "maintenance_state": "in_progress"}})())
    
    return work_order


@router.post("/work-orders/{work_order_id}/complete", response_model=WorkOrder)
async def complete_work_order(
    work_order_id: str,
    actual_hours: Optional[float] = None,
    actual_cost: Optional[float] = None,
    completion_notes: Optional[str] = None,
    condition_after: Optional[str] = None,
    downtime_hours: Optional[float] = None
):
    """Complete a work order"""
    completion_data = {
        "actual_hours": actual_hours,
        "actual_cost": actual_cost,
        "completion_notes": completion_notes,
        "condition_after": condition_after,
        "downtime_hours": downtime_hours,
    }
    work_order = store.complete_work_order(work_order_id, completion_data)
    if not work_order:
        raise HTTPException(status_code=404, detail="Work order not found")
    
    # Update asset status back to active
    asset = store.get_asset(work_order["asset_id"])
    if asset:
        update_data = {"lifecycle_status": "active", "maintenance_state": "ok"}
        if condition_after:
            update_data["condition"] = condition_after
        store.update_asset(work_order["asset_id"], type("obj", (object,), {"model_dump": lambda self, **kwargs: update_data})())
    
    return work_order


# ============== Service Records ==============

@router.get("/service-records", response_model=List[ServiceRecord])
async def get_service_records(
    asset_id: Optional[str] = Query(None, description="Filter by asset ID")
):
    """Get all service records"""
    records = store.get_service_records(asset_id=asset_id)
    return records


@router.post("/service-records", response_model=ServiceRecord)
async def create_service_record(data: ServiceRecordCreate):
    """Create a new service record (for manual entry without work order)"""
    # Verify asset exists
    asset = store.get_asset(data.asset_id)
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    
    record = store.create_service_record(data.model_dump())
    return record


@router.get("/service-records/{record_id}", response_model=ServiceRecord)
async def get_service_record(record_id: str):
    """Get a single service record"""
    record = store.get_service_record(record_id)
    if not record:
        raise HTTPException(status_code=404, detail="Service record not found")
    return record


# ============== Contracts/Warranties ==============

@router.get("/contracts", response_model=List[Contract])
async def get_contracts(
    asset_id: Optional[str] = Query(None, description="Filter by asset ID"),
    contract_type: Optional[str] = Query(None, description="Filter by contract type")
):
    """Get all contracts and warranties"""
    contracts = store.get_contracts(asset_id=asset_id, contract_type=contract_type)
    return contracts


@router.post("/contracts", response_model=Contract)
async def create_contract(data: ContractCreate):
    """Create a new contract or warranty"""
    # Verify asset exists
    asset = store.get_asset(data.asset_id)
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    
    contract = store.create_contract(data.model_dump())
    return contract


@router.get("/contracts/{contract_id}", response_model=Contract)
async def get_contract(contract_id: str):
    """Get a single contract"""
    contract = store.get_contract(contract_id)
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")
    return contract


@router.patch("/contracts/{contract_id}", response_model=Contract)
async def update_contract(contract_id: str, data: ContractUpdate):
    """Update a contract"""
    contract = store.update_contract(contract_id, data.model_dump(exclude_unset=True))
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")
    return contract


@router.get("/contracts/expiring/{days}", response_model=List[Contract])
async def get_expiring_contracts(days: int = 30):
    """Get contracts expiring within specified days"""
    return store.get_expiring_contracts(days=days)


# ============== Inspections ==============

@router.get("/inspections", response_model=List[Inspection])
async def get_inspections(
    asset_id: Optional[str] = Query(None, description="Filter by asset ID")
):
    """Get all inspections"""
    inspections = store.get_inspections(asset_id=asset_id)
    return inspections


@router.post("/inspections", response_model=Inspection)
async def create_inspection(data: InspectionCreate):
    """Create a new inspection record"""
    # Verify asset exists
    asset = store.get_asset(data.asset_id)
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    
    inspection = store.create_inspection(data.model_dump())
    return inspection


# ============== Impairments ==============

@router.get("/impairments", response_model=List[Impairment])
async def get_impairments(
    asset_id: Optional[str] = Query(None, description="Filter by asset ID"),
    resolved: Optional[bool] = Query(None, description="Filter by resolved status")
):
    """Get all impairments"""
    impairments = store.get_impairments(asset_id=asset_id, resolved=resolved)
    return impairments


@router.post("/impairments", response_model=Impairment)
async def create_impairment(data: ImpairmentCreate):
    """Record a new impairment (damage, loss, etc.)"""
    # Verify asset exists
    asset = store.get_asset(data.asset_id)
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    
    impairment = store.create_impairment(data.model_dump())
    return impairment


@router.post("/impairments/{impairment_id}/resolve", response_model=Impairment)
async def resolve_impairment(
    impairment_id: str,
    repair_cost: Optional[float] = None,
    new_condition: Optional[str] = None,
    new_lifecycle_status: Optional[str] = "active",
    notes: Optional[str] = None
):
    """Resolve an impairment"""
    resolution_data = {
        "actual_repair_cost": repair_cost,
        "new_condition": new_condition,
        "new_lifecycle_status": new_lifecycle_status,
        "notes": notes,
    }
    impairment = store.resolve_impairment(impairment_id, resolution_data)
    if not impairment:
        raise HTTPException(status_code=404, detail="Impairment not found")
    return impairment


# ============== Dashboard/Summary ==============

@router.get("/summary", response_model=MaintenanceSummary)
async def get_maintenance_summary():
    """Get maintenance summary for dashboard"""
    return store.get_maintenance_summary()


@router.get("/health-summary", response_model=AssetHealthSummary)
async def get_asset_health_summary():
    """Get asset health summary for dashboard"""
    return store.get_asset_health_summary()


@router.get("/alerts")
async def get_all_alerts():
    """Get all active alerts"""
    return store.get_all_alerts()


@router.get("/asset/{asset_id}/full-status", response_model=AssetFullStatus)
async def get_asset_full_status(asset_id: str):
    """Get complete status of an asset including all dimensions"""
    asset = store.get_asset(asset_id)
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    
    # Get related data
    service_records = store.get_service_records(asset_id=asset_id)
    work_orders = store.get_work_orders(asset_id=asset_id, status="open")
    contracts = store.get_contracts(asset_id=asset_id)
    
    # Calculate days until service
    days_until_service = None
    if asset.get("next_service_due"):
        next_service = asset["next_service_due"]
        if isinstance(next_service, str):
            next_service = date.fromisoformat(next_service)
        days_until_service = (next_service - date.today()).days
    
    # Calculate warranty days remaining
    warranty_days = None
    if asset.get("warranty_end_date"):
        warranty_end = asset["warranty_end_date"]
        if isinstance(warranty_end, str):
            warranty_end = date.fromisoformat(warranty_end)
        warranty_days = (warranty_end - date.today()).days
    
    # Build alerts
    alerts = []
    if asset.get("health_score") and asset["health_score"] < 30:
        alerts.append(f"Critical health score: {asset['health_score']:.1f}%")
    if asset.get("impairment", "none") != "none":
        alerts.append(f"Asset is {asset['impairment']}")
    if days_until_service is not None and days_until_service < 0:
        alerts.append(f"Service overdue by {-days_until_service} days")
    if warranty_days is not None and warranty_days < 0:
        alerts.append(f"Warranty expired {-warranty_days} days ago")
    
    active_contracts = len([c for c in contracts if c.get("is_active", True) and not c.get("is_expired", False)])
    
    return AssetFullStatus(
        asset_id=asset["id"],
        asset_tag=asset["asset_tag"],
        asset_name=asset["name"],
        lifecycle_status=asset.get("lifecycle_status", "active"),
        condition=asset.get("condition", "good"),
        impairment_state=asset.get("impairment", "none"),
        maintenance_state=asset.get("maintenance_state", "ok"),
        health_score=asset.get("health_score"),
        remaining_life_days=asset.get("remaining_life_days"),
        current_book_value=asset.get("current_book_value"),
        last_service_date=service_records[0]["service_date"] if service_records else asset.get("last_service_date"),
        next_service_due=asset.get("next_service_due"),
        days_until_service=days_until_service,
        warranty_end_date=asset.get("warranty_end_date"),
        warranty_days_remaining=warranty_days,
        active_contracts=active_contracts,
        open_work_orders=len(work_orders),
        alerts=alerts,
    )
