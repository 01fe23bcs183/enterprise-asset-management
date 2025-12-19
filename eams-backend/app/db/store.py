"""
In-Memory Data Store

This is a proof-of-concept implementation using in-memory storage.
In production, this would be replaced with PostgreSQL.

Note: Data will be lost when the app restarts.
"""
from datetime import date, datetime
from decimal import Decimal
from typing import Dict, List, Optional, Any
from uuid import uuid4

from ..schemas.asset import (
    Asset, AssetCreate, AssetUpdate, AssetStatus, AssetType,
    AssetCategory, AssetCategoryCreate, DepreciationMethod
)
from ..schemas.engine import (
    EngineRun, EngineRunCreate, EngineRunStatus, TriggerType,
    RuleSet, RuleSetCreate
)


class InMemoryStore:
    """In-memory data store for proof-of-concept"""
    
    def __init__(self):
        self.assets: Dict[str, Dict[str, Any]] = {}
        self.categories: Dict[str, Dict[str, Any]] = {}
        self.engine_runs: Dict[str, Dict[str, Any]] = {}
        self.rule_sets: Dict[str, Dict[str, Any]] = {}
        self.depreciation_snapshots: List[Dict[str, Any]] = []
        self.lifecycle_snapshots: List[Dict[str, Any]] = []
        self.asset_events: List[Dict[str, Any]] = []
        
        # New maintenance-related stores
        self.maintenance_schedules: Dict[str, Dict[str, Any]] = {}
        self.work_orders: Dict[str, Dict[str, Any]] = {}
        self.service_records: Dict[str, Dict[str, Any]] = {}
        self.contracts: Dict[str, Dict[str, Any]] = {}
        self.inspections: Dict[str, Dict[str, Any]] = {}
        self.impairments: Dict[str, Dict[str, Any]] = {}
        
        # Counter for work order numbers
        self.work_order_counter: int = 0
        
        # Initialize with sample data
        self._init_sample_data()
    
    def _init_sample_data(self):
        """Initialize with sample categories and assets"""
        # Create sample categories
        categories = [
            {
                "id": "cat-it-laptop",
                "name": "Laptops",
                "code": "IT-LAP",
                "asset_type": "it",
                "default_useful_life_months": 48,
                "default_depreciation_method": "straight_line",
                "default_salvage_pct": Decimal("10"),
                "description": "Laptop computers",
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow(),
            },
            {
                "id": "cat-it-server",
                "name": "Servers",
                "code": "IT-SRV",
                "asset_type": "it",
                "default_useful_life_months": 60,
                "default_depreciation_method": "straight_line",
                "default_salvage_pct": Decimal("5"),
                "description": "Server hardware",
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow(),
            },
            {
                "id": "cat-vehicle-car",
                "name": "Company Cars",
                "code": "VEH-CAR",
                "asset_type": "vehicle",
                "default_useful_life_months": 60,
                "default_depreciation_method": "written_down_value",
                "default_salvage_pct": Decimal("15"),
                "description": "Company vehicles",
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow(),
            },
            {
                "id": "cat-equip-hvac",
                "name": "HVAC Systems",
                "code": "EQP-HVAC",
                "asset_type": "equipment",
                "default_useful_life_months": 120,
                "default_depreciation_method": "straight_line",
                "default_salvage_pct": Decimal("10"),
                "description": "Heating, ventilation, and air conditioning",
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow(),
            },
            {
                "id": "cat-furniture",
                "name": "Office Furniture",
                "code": "FUR-OFF",
                "asset_type": "furniture",
                "default_useful_life_months": 84,
                "default_depreciation_method": "straight_line",
                "default_salvage_pct": Decimal("5"),
                "description": "Office furniture and fixtures",
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow(),
            },
        ]
        
        for cat in categories:
            self.categories[cat["id"]] = cat
        
        # Create sample assets
        assets = [
            {
                "id": str(uuid4()),
                "asset_tag": "LAP-001",
                "name": "Dell Latitude 5520",
                "description": "Developer laptop",
                "category_id": "cat-it-laptop",
                "status": "active",
                "purchase_cost": Decimal("85000"),
                "currency": "INR",
                "salvage_value": Decimal("8500"),
                "acquisition_date": date(2023, 1, 15),
                "commissioning_date": date(2023, 1, 20),
                "warranty_end_date": date(2026, 1, 15),
                "useful_life_months": 48,
                "location": "Mumbai Office",
                "department": "Engineering",
                "custodian": "John Doe",
                "attributes": {"serial": "DL5520-001", "ram_gb": 16, "storage_gb": 512},
                "current_book_value": None,
                "expected_eol_date": None,
                "remaining_life_days": None,
                "health_score": None,
                "last_engine_run_id": None,
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow(),
            },
            {
                "id": str(uuid4()),
                "asset_tag": "LAP-002",
                "name": "MacBook Pro 14",
                "description": "Design team laptop",
                "category_id": "cat-it-laptop",
                "status": "active",
                "purchase_cost": Decimal("175000"),
                "currency": "INR",
                "salvage_value": Decimal("17500"),
                "acquisition_date": date(2022, 6, 1),
                "commissioning_date": date(2022, 6, 5),
                "warranty_end_date": date(2025, 6, 1),
                "useful_life_months": 48,
                "location": "Bangalore Office",
                "department": "Design",
                "custodian": "Jane Smith",
                "attributes": {"serial": "MBP14-002", "ram_gb": 32, "storage_gb": 1024},
                "current_book_value": None,
                "expected_eol_date": None,
                "remaining_life_days": None,
                "health_score": None,
                "last_engine_run_id": None,
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow(),
            },
            {
                "id": str(uuid4()),
                "asset_tag": "SRV-001",
                "name": "Dell PowerEdge R740",
                "description": "Production server",
                "category_id": "cat-it-server",
                "status": "active",
                "purchase_cost": Decimal("450000"),
                "currency": "INR",
                "salvage_value": Decimal("22500"),
                "acquisition_date": date(2021, 3, 10),
                "commissioning_date": date(2021, 3, 15),
                "warranty_end_date": date(2024, 3, 10),
                "useful_life_months": 60,
                "location": "Data Center",
                "department": "IT Infrastructure",
                "custodian": "IT Team",
                "attributes": {"serial": "PE740-001", "cpu_cores": 32, "ram_gb": 256},
                "current_book_value": None,
                "expected_eol_date": None,
                "remaining_life_days": None,
                "health_score": None,
                "last_engine_run_id": None,
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow(),
            },
            {
                "id": str(uuid4()),
                "asset_tag": "VEH-001",
                "name": "Toyota Innova Crysta",
                "description": "Company vehicle for client visits",
                "category_id": "cat-vehicle-car",
                "status": "active",
                "purchase_cost": Decimal("1800000"),
                "currency": "INR",
                "salvage_value": Decimal("270000"),
                "acquisition_date": date(2022, 9, 1),
                "commissioning_date": date(2022, 9, 5),
                "warranty_end_date": date(2025, 9, 1),
                "useful_life_months": 60,
                "location": "Mumbai Office",
                "department": "Sales",
                "custodian": "Fleet Manager",
                "attributes": {"registration": "MH01AB1234", "odometer": 45000, "fuel_type": "diesel"},
                "current_book_value": None,
                "expected_eol_date": None,
                "remaining_life_days": None,
                "health_score": None,
                "last_engine_run_id": None,
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow(),
            },
            {
                "id": str(uuid4()),
                "asset_tag": "HVAC-001",
                "name": "Daikin Central AC Unit",
                "description": "Main office HVAC system",
                "category_id": "cat-equip-hvac",
                "status": "active",
                "purchase_cost": Decimal("850000"),
                "currency": "INR",
                "salvage_value": Decimal("85000"),
                "acquisition_date": date(2020, 1, 15),
                "commissioning_date": date(2020, 2, 1),
                "warranty_end_date": date(2025, 1, 15),
                "useful_life_months": 120,
                "location": "Mumbai Office",
                "department": "Facilities",
                "custodian": "Facilities Team",
                "attributes": {"capacity_tons": 20, "model": "VRV-IV", "last_service": "2024-06-15"},
                "current_book_value": None,
                "expected_eol_date": None,
                "remaining_life_days": None,
                "health_score": None,
                "last_engine_run_id": None,
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow(),
            },
        ]
        
        for asset in assets:
            self.assets[asset["id"]] = asset
        
        # Create default rule set
        default_rule_set = {
            "id": "rule-default",
            "name": "Default Rule Set",
            "category_id": None,
            "version": "1.0",
            "depreciation_rules": {
                "method": "straight_line",
                "useful_life_months": 60,
                "salvage_pct": 10,
                "books": [
                    {"book_name": "corporate", "method": "straight_line"},
                    {"book_name": "tax", "method": "written_down_value", "rate_pct": 25}
                ]
            },
            "rul_rules": {
                "primary_method": "time_based",
                "factors": {
                    "time_based": {"weight": 0.5},
                    "usage_based": {"weight": 0.3},
                    "condition_based": {"weight": 0.2}
                }
            },
            "health_score_rules": {
                "age_weight": 0.4,
                "condition_weight": 0.3,
                "maintenance_weight": 0.2,
                "performance_weight": 0.1
            },
            "alert_rules": {
                "eol_warning_days": 180,
                "warranty_warning_days": 90,
                "health_critical_threshold": 30
            },
            "is_active": True,
            "effective_from": date(2024, 1, 1),
            "effective_to": None,
            "created_at": datetime.utcnow(),
        }
        self.rule_sets[default_rule_set["id"]] = default_rule_set
        
        # Get asset IDs for reference
        asset_ids = list(self.assets.keys())
        
        # Create sample maintenance schedules
        maintenance_schedules = [
            {
                "id": "sched-001",
                "asset_id": asset_ids[4] if len(asset_ids) > 4 else asset_ids[0],  # HVAC
                "name": "Quarterly HVAC Service",
                "maintenance_type": "preventive",
                "frequency": "quarterly",
                "interval_days": 90,
                "estimated_duration_hours": Decimal("4"),
                "estimated_cost": Decimal("15000"),
                "instructions": "Full system inspection, filter replacement, refrigerant check",
                "checklist": ["Check refrigerant levels", "Replace filters", "Clean coils", "Test thermostat", "Inspect ductwork"],
                "vendor_name": "CoolAir Services",
                "is_active": True,
                "warning_days": 14,
                "start_date": date(2024, 1, 1),
                "last_completed_date": date(2024, 9, 15),
                "next_due_date": date(2024, 12, 15),  # Overdue
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow(),
            },
            {
                "id": "sched-002",
                "asset_id": asset_ids[3] if len(asset_ids) > 3 else asset_ids[0],  # Vehicle
                "name": "Vehicle Service - 10000km",
                "maintenance_type": "preventive",
                "frequency": "meter_based",
                "meter_interval": 10000,
                "meter_unit": "km",
                "estimated_duration_hours": Decimal("3"),
                "estimated_cost": Decimal("8000"),
                "instructions": "Oil change, filter replacement, brake inspection, tire rotation",
                "checklist": ["Change engine oil", "Replace oil filter", "Check brake pads", "Rotate tires", "Top up fluids"],
                "vendor_name": "Toyota Service Center",
                "is_active": True,
                "warning_days": 7,
                "start_date": date(2023, 1, 1),
                "last_completed_date": date(2024, 10, 1),
                "next_due_date": date(2025, 1, 1),
                "current_meter_reading": 45000,
                "next_due_meter": 50000,
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow(),
            },
            {
                "id": "sched-003",
                "asset_id": asset_ids[2] if len(asset_ids) > 2 else asset_ids[0],  # Server
                "name": "Server Maintenance - Monthly",
                "maintenance_type": "preventive",
                "frequency": "monthly",
                "interval_days": 30,
                "estimated_duration_hours": Decimal("2"),
                "estimated_cost": Decimal("5000"),
                "instructions": "Check logs, update firmware, clean dust, verify backups",
                "checklist": ["Review system logs", "Check disk health", "Verify backup integrity", "Update security patches", "Clean dust filters"],
                "is_active": True,
                "warning_days": 7,
                "start_date": date(2024, 1, 1),
                "last_completed_date": date(2024, 11, 15),
                "next_due_date": date(2024, 12, 15),  # Overdue
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow(),
            },
        ]
        
        for schedule in maintenance_schedules:
            self.maintenance_schedules[schedule["id"]] = schedule
        
        # Create sample service records
        service_records = [
            {
                "id": "sr-001",
                "asset_id": asset_ids[4] if len(asset_ids) > 4 else asset_ids[0],  # HVAC
                "service_type": "preventive",
                "service_date": date(2024, 9, 15),
                "description": "Quarterly HVAC maintenance",
                "work_performed": "Replaced filters, cleaned coils, checked refrigerant levels, calibrated thermostat",
                "vendor_name": "CoolAir Services",
                "technician_name": "Rajesh Kumar",
                "labor_hours": Decimal("4"),
                "labor_cost": Decimal("8000"),
                "parts_cost": Decimal("5000"),
                "total_cost": Decimal("13000"),
                "parts_replaced": [{"name": "Air Filter", "quantity": 4, "cost": 3000}, {"name": "Refrigerant", "quantity": 1, "cost": 2000}],
                "condition_before": "fair",
                "condition_after": "good",
                "created_at": datetime.utcnow(),
            },
            {
                "id": "sr-002",
                "asset_id": asset_ids[3] if len(asset_ids) > 3 else asset_ids[0],  # Vehicle
                "service_type": "preventive",
                "service_date": date(2024, 10, 1),
                "description": "40000km service",
                "work_performed": "Oil change, filter replacement, brake inspection, tire rotation, fluid top-up",
                "vendor_name": "Toyota Service Center",
                "technician_name": "Service Team",
                "labor_hours": Decimal("3"),
                "labor_cost": Decimal("3000"),
                "parts_cost": Decimal("4500"),
                "total_cost": Decimal("7500"),
                "parts_replaced": [{"name": "Engine Oil", "quantity": 5, "cost": 2500}, {"name": "Oil Filter", "quantity": 1, "cost": 800}, {"name": "Air Filter", "quantity": 1, "cost": 1200}],
                "condition_before": "good",
                "condition_after": "excellent",
                "created_at": datetime.utcnow(),
            },
            {
                "id": "sr-003",
                "asset_id": asset_ids[0],  # Laptop 1
                "service_type": "corrective",
                "service_date": date(2024, 8, 20),
                "description": "Battery replacement",
                "work_performed": "Replaced swollen battery, updated BIOS, ran diagnostics",
                "vendor_name": "Dell Service",
                "labor_hours": Decimal("1"),
                "labor_cost": Decimal("1000"),
                "parts_cost": Decimal("6500"),
                "total_cost": Decimal("7500"),
                "parts_replaced": [{"name": "Battery", "quantity": 1, "cost": 6500}],
                "condition_before": "poor",
                "condition_after": "good",
                "created_at": datetime.utcnow(),
            },
        ]
        
        for record in service_records:
            self.service_records[record["id"]] = record
        
        # Update assets with service dates
        if len(asset_ids) > 4:
            self.assets[asset_ids[4]]["last_service_date"] = date(2024, 9, 15)
            self.assets[asset_ids[4]]["next_service_due"] = date(2024, 12, 15)
            self.assets[asset_ids[4]]["condition"] = "good"
            self.assets[asset_ids[4]]["maintenance_state"] = "overdue"
        if len(asset_ids) > 3:
            self.assets[asset_ids[3]]["last_service_date"] = date(2024, 10, 1)
            self.assets[asset_ids[3]]["next_service_due"] = date(2025, 1, 1)
            self.assets[asset_ids[3]]["condition"] = "excellent"
            self.assets[asset_ids[3]]["current_meter_reading"] = 45000
            self.assets[asset_ids[3]]["meter_unit"] = "km"
        self.assets[asset_ids[0]]["last_service_date"] = date(2024, 8, 20)
        self.assets[asset_ids[0]]["condition"] = "good"
        
        # Create sample contracts/warranties
        contracts = [
            {
                "id": "con-001",
                "asset_id": asset_ids[4] if len(asset_ids) > 4 else asset_ids[0],  # HVAC
                "contract_type": "amc",
                "contract_number": "AMC-2024-001",
                "provider_name": "CoolAir Services",
                "provider_contact": "Suresh Patel",
                "provider_phone": "+91 98765 43210",
                "provider_email": "support@coolair.com",
                "start_date": date(2024, 1, 1),
                "end_date": date(2024, 12, 31),  # Expiring soon
                "coverage_details": "Comprehensive AMC covering all parts and labor for preventive and breakdown maintenance",
                "cost": Decimal("60000"),
                "payment_frequency": "annual",
                "is_active": True,
                "auto_renew": True,
                "renewal_reminder_days": 30,
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow(),
            },
            {
                "id": "con-002",
                "asset_id": asset_ids[2] if len(asset_ids) > 2 else asset_ids[0],  # Server
                "contract_type": "extended_warranty",
                "contract_number": "EW-DELL-2024",
                "provider_name": "Dell ProSupport",
                "provider_contact": "Dell Support",
                "provider_phone": "1800-425-4026",
                "provider_email": "prosupport@dell.com",
                "start_date": date(2024, 3, 10),
                "end_date": date(2027, 3, 10),
                "coverage_details": "24x7 ProSupport with 4-hour onsite response, hardware replacement",
                "cost": Decimal("45000"),
                "payment_frequency": "one-time",
                "is_active": True,
                "auto_renew": False,
                "renewal_reminder_days": 60,
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow(),
            },
        ]
        
        for contract in contracts:
            end_date = contract["end_date"]
            contract["days_until_expiry"] = (end_date - date.today()).days
            contract["is_expired"] = contract["days_until_expiry"] < 0
            self.contracts[contract["id"]] = contract
        
        # Create sample work orders
        work_orders = [
            {
                "id": "wo-001",
                "work_order_number": "WO-2024-0001",
                "asset_id": asset_ids[1] if len(asset_ids) > 1 else asset_ids[0],  # MacBook
                "title": "Screen flickering issue",
                "description": "User reported intermittent screen flickering during video calls",
                "maintenance_type": "corrective",
                "priority": "medium",
                "status": "open",
                "assigned_to": "IT Support Team",
                "estimated_hours": Decimal("2"),
                "estimated_cost": Decimal("5000"),
                "due_date": date(2024, 12, 25),
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow(),
            },
            {
                "id": "wo-002",
                "work_order_number": "WO-2024-0002",
                "asset_id": asset_ids[4] if len(asset_ids) > 4 else asset_ids[0],  # HVAC
                "title": "Quarterly preventive maintenance - Q4",
                "description": "Scheduled quarterly maintenance for HVAC system",
                "maintenance_type": "preventive",
                "priority": "high",
                "status": "open",
                "schedule_id": "sched-001",
                "vendor_name": "CoolAir Services",
                "estimated_hours": Decimal("4"),
                "estimated_cost": Decimal("15000"),
                "due_date": date(2024, 12, 15),
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow(),
            },
        ]
        
        self.work_order_counter = 2
        for wo in work_orders:
            self.work_orders[wo["id"]] = wo
        
        # Create sample impairment (one damaged asset)
        impairments = [
            {
                "id": "imp-001",
                "asset_id": asset_ids[1] if len(asset_ids) > 1 else asset_ids[0],  # MacBook
                "impairment_type": "damaged",
                "impairment_date": date(2024, 12, 10),
                "description": "Laptop dropped, screen cracked in corner",
                "cause": "Accidental drop by user",
                "estimated_repair_cost": Decimal("25000"),
                "is_repairable": True,
                "is_resolved": False,
                "created_at": datetime.utcnow(),
            },
        ]
        
        for imp in impairments:
            self.impairments[imp["id"]] = imp
        
        # Update the damaged asset
        if len(asset_ids) > 1:
            self.assets[asset_ids[1]]["impairment"] = "damaged"
            self.assets[asset_ids[1]]["condition"] = "poor"
            self.assets[asset_ids[1]]["lifecycle_status"] = "under_repair"
    
    # ============== Asset Operations ==============
    
    def get_assets(
        self,
        status: Optional[str] = None,
        category_id: Optional[str] = None,
        location: Optional[str] = None,
        page: int = 1,
        page_size: int = 20
    ) -> tuple[List[Dict[str, Any]], int]:
        """Get assets with filtering and pagination"""
        filtered = list(self.assets.values())
        
        if status:
            filtered = [a for a in filtered if a["status"] == status]
        if category_id:
            filtered = [a for a in filtered if a["category_id"] == category_id]
        if location:
            filtered = [a for a in filtered if a.get("location") == location]
        
        total = len(filtered)
        start = (page - 1) * page_size
        end = start + page_size
        
        return filtered[start:end], total
    
    def get_asset(self, asset_id: str) -> Optional[Dict[str, Any]]:
        """Get single asset by ID"""
        return self.assets.get(asset_id)
    
    def get_asset_by_tag(self, asset_tag: str) -> Optional[Dict[str, Any]]:
        """Get asset by tag"""
        for asset in self.assets.values():
            if asset["asset_tag"] == asset_tag:
                return asset
        return None
    
    def create_asset(self, data: AssetCreate) -> Dict[str, Any]:
        """Create new asset"""
        asset_id = str(uuid4())
        now = datetime.utcnow()
        
        asset = {
            "id": asset_id,
            **data.model_dump(),
            "current_book_value": None,
            "expected_eol_date": None,
            "remaining_life_days": None,
            "health_score": None,
            "last_engine_run_id": None,
            "created_at": now,
            "updated_at": now,
        }
        
        self.assets[asset_id] = asset
        
        # Record event
        self._record_event(asset_id, "created", None, asset)
        
        return asset
    
    def update_asset(self, asset_id: str, data: AssetUpdate) -> Optional[Dict[str, Any]]:
        """Update existing asset"""
        if asset_id not in self.assets:
            return None
        
        asset = self.assets[asset_id]
        old_state = asset.copy()
        
        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            if value is not None:
                asset[key] = value
        
        asset["updated_at"] = datetime.utcnow()
        
        # Record event
        self._record_event(asset_id, "updated", old_state, asset)
        
        return asset
    
    def delete_asset(self, asset_id: str) -> bool:
        """Delete asset"""
        if asset_id not in self.assets:
            return False
        
        asset = self.assets.pop(asset_id)
        self._record_event(asset_id, "deleted", asset, None)
        
        return True
    
    def update_asset_calculations(
        self,
        asset_id: str,
        current_book_value: Optional[Decimal] = None,
        expected_eol_date: Optional[date] = None,
        remaining_life_days: Optional[int] = None,
        health_score: Optional[Decimal] = None,
        engine_run_id: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """Update asset with calculation results"""
        if asset_id not in self.assets:
            return None
        
        asset = self.assets[asset_id]
        
        if current_book_value is not None:
            asset["current_book_value"] = current_book_value
        if expected_eol_date is not None:
            asset["expected_eol_date"] = expected_eol_date
        if remaining_life_days is not None:
            asset["remaining_life_days"] = remaining_life_days
        if health_score is not None:
            asset["health_score"] = health_score
        if engine_run_id is not None:
            asset["last_engine_run_id"] = engine_run_id
        
        asset["updated_at"] = datetime.utcnow()
        
        return asset
    
    # ============== Category Operations ==============
    
    def get_categories(self) -> List[Dict[str, Any]]:
        """Get all categories"""
        return list(self.categories.values())
    
    def get_category(self, category_id: str) -> Optional[Dict[str, Any]]:
        """Get single category"""
        return self.categories.get(category_id)
    
    def create_category(self, data: AssetCategoryCreate) -> Dict[str, Any]:
        """Create new category"""
        category_id = f"cat-{str(uuid4())[:8]}"
        now = datetime.utcnow()
        
        category = {
            "id": category_id,
            **data.model_dump(),
            "created_at": now,
            "updated_at": now,
        }
        
        self.categories[category_id] = category
        return category
    
    # ============== Engine Run Operations ==============
    
    def create_engine_run(self, data: EngineRunCreate) -> Dict[str, Any]:
        """Create new engine run"""
        run_id = f"run-{str(uuid4())[:8]}"
        now = datetime.utcnow()
        
        run = {
            "id": run_id,
            "trigger_type": data.trigger_type.value,
            "status": "pending",
            "started_at": None,
            "completed_at": None,
            "filters": data.filters,
            "total_assets": 0,
            "processed_count": 0,
            "error_count": 0,
            "alerts_created": 0,
            "error_details": None,
            "created_at": now,
        }
        
        self.engine_runs[run_id] = run
        return run
    
    def get_engine_run(self, run_id: str) -> Optional[Dict[str, Any]]:
        """Get engine run by ID"""
        return self.engine_runs.get(run_id)
    
    def get_engine_runs(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent engine runs"""
        runs = list(self.engine_runs.values())
        runs.sort(key=lambda x: x["created_at"], reverse=True)
        return runs[:limit]
    
    def update_engine_run(self, run_id: str, **kwargs) -> Optional[Dict[str, Any]]:
        """Update engine run"""
        if run_id not in self.engine_runs:
            return None
        
        run = self.engine_runs[run_id]
        for key, value in kwargs.items():
            if key in run:
                run[key] = value
        
        return run
    
    # ============== Rule Set Operations ==============
    
    def get_rule_sets(self) -> List[Dict[str, Any]]:
        """Get all rule sets"""
        return list(self.rule_sets.values())
    
    def get_rule_set(self, rule_set_id: str) -> Optional[Dict[str, Any]]:
        """Get rule set by ID"""
        return self.rule_sets.get(rule_set_id)
    
    def get_rule_set_for_category(self, category_id: str) -> Optional[Dict[str, Any]]:
        """Get rule set for a category (or default)"""
        # First try category-specific
        for rule_set in self.rule_sets.values():
            if rule_set.get("category_id") == category_id and rule_set.get("is_active"):
                return rule_set
        
        # Fall back to default (category_id = None)
        for rule_set in self.rule_sets.values():
            if rule_set.get("category_id") is None and rule_set.get("is_active"):
                return rule_set
        
        return None
    
    def create_rule_set(self, data: RuleSetCreate) -> Dict[str, Any]:
        """Create new rule set"""
        rule_set_id = f"rule-{str(uuid4())[:8]}"
        now = datetime.utcnow()
        
        rule_set = {
            "id": rule_set_id,
            **data.model_dump(),
            "is_active": True,
            "effective_from": date.today(),
            "effective_to": None,
            "created_at": now,
        }
        
        self.rule_sets[rule_set_id] = rule_set
        return rule_set
    
    # ============== Snapshot Operations ==============
    
    def save_depreciation_snapshot(self, snapshot: Dict[str, Any]):
        """Save depreciation snapshot"""
        self.depreciation_snapshots.append(snapshot)
    
    def save_lifecycle_snapshot(self, snapshot: Dict[str, Any]):
        """Save lifecycle snapshot"""
        self.lifecycle_snapshots.append(snapshot)
    
    def get_asset_snapshots(self, asset_id: str) -> Dict[str, List[Dict[str, Any]]]:
        """Get all snapshots for an asset"""
        depreciation = [s for s in self.depreciation_snapshots if s.get("asset_id") == asset_id]
        lifecycle = [s for s in self.lifecycle_snapshots if s.get("asset_id") == asset_id]
        
        return {
            "depreciation": depreciation,
            "lifecycle": lifecycle
        }
    
    # ============== Event Operations ==============
    
    def _record_event(
        self,
        asset_id: str,
        event_type: str,
        previous_state: Optional[Dict[str, Any]],
        new_state: Optional[Dict[str, Any]]
    ):
        """Record an asset event"""
        event = {
            "id": str(uuid4()),
            "asset_id": asset_id,
            "event_type": event_type,
            "actor_type": "system",
            "actor_id": None,
            "occurred_at": datetime.utcnow(),
            "previous_state": previous_state,
            "new_state": new_state,
        }
        self.asset_events.append(event)
    
    def get_asset_events(self, asset_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Get events for an asset"""
        events = [e for e in self.asset_events if e["asset_id"] == asset_id]
        events.sort(key=lambda x: x["occurred_at"], reverse=True)
        return events[:limit]
    
    # ============== Maintenance Schedule Operations ==============
    
    def create_maintenance_schedule(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a maintenance schedule"""
        schedule_id = f"sched-{str(uuid4())[:8]}"
        now = datetime.utcnow()
        
        schedule = {
            "id": schedule_id,
            **data,
            "last_completed_date": None,
            "next_due_date": data.get("start_date"),
            "current_meter_reading": None,
            "next_due_meter": data.get("meter_interval"),
            "created_at": now,
            "updated_at": now,
        }
        
        self.maintenance_schedules[schedule_id] = schedule
        return schedule
    
    def get_maintenance_schedules(self, asset_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get maintenance schedules, optionally filtered by asset"""
        schedules = list(self.maintenance_schedules.values())
        if asset_id:
            schedules = [s for s in schedules if s["asset_id"] == asset_id]
        return schedules
    
    def get_maintenance_schedule(self, schedule_id: str) -> Optional[Dict[str, Any]]:
        """Get a single maintenance schedule"""
        return self.maintenance_schedules.get(schedule_id)
    
    def update_maintenance_schedule(self, schedule_id: str, data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Update a maintenance schedule"""
        if schedule_id not in self.maintenance_schedules:
            return None
        
        schedule = self.maintenance_schedules[schedule_id]
        for key, value in data.items():
            if value is not None:
                schedule[key] = value
        schedule["updated_at"] = datetime.utcnow()
        
        return schedule
    
    def delete_maintenance_schedule(self, schedule_id: str) -> bool:
        """Delete a maintenance schedule"""
        if schedule_id not in self.maintenance_schedules:
            return False
        del self.maintenance_schedules[schedule_id]
        return True
    
    def get_overdue_schedules(self) -> List[Dict[str, Any]]:
        """Get all overdue maintenance schedules"""
        today = date.today()
        overdue = []
        for schedule in self.maintenance_schedules.values():
            if schedule.get("is_active") and schedule.get("next_due_date"):
                next_due = schedule["next_due_date"]
                if isinstance(next_due, str):
                    next_due = date.fromisoformat(next_due)
                if next_due < today:
                    overdue.append(schedule)
        return overdue
    
    # ============== Work Order Operations ==============
    
    def create_work_order(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a work order"""
        work_order_id = f"wo-{str(uuid4())[:8]}"
        self.work_order_counter += 1
        work_order_number = f"WO-{date.today().year}-{self.work_order_counter:04d}"
        now = datetime.utcnow()
        
        work_order = {
            "id": work_order_id,
            "work_order_number": work_order_number,
            **data,
            "status": data.get("status", "open"),
            "actual_hours": None,
            "actual_cost": None,
            "parts_used": None,
            "started_at": None,
            "completed_at": None,
            "completion_notes": None,
            "downtime_hours": None,
            "created_at": now,
            "updated_at": now,
        }
        
        self.work_orders[work_order_id] = work_order
        self._record_event(data["asset_id"], "work_order_created", None, {"work_order_id": work_order_id})
        return work_order
    
    def get_work_orders(
        self, 
        asset_id: Optional[str] = None,
        status: Optional[str] = None,
        priority: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get work orders with optional filters"""
        work_orders = list(self.work_orders.values())
        
        if asset_id:
            work_orders = [wo for wo in work_orders if wo["asset_id"] == asset_id]
        if status:
            work_orders = [wo for wo in work_orders if wo["status"] == status]
        if priority:
            work_orders = [wo for wo in work_orders if wo.get("priority") == priority]
        
        work_orders.sort(key=lambda x: x["created_at"], reverse=True)
        return work_orders
    
    def get_work_order(self, work_order_id: str) -> Optional[Dict[str, Any]]:
        """Get a single work order"""
        return self.work_orders.get(work_order_id)
    
    def update_work_order(self, work_order_id: str, data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Update a work order"""
        if work_order_id not in self.work_orders:
            return None
        
        work_order = self.work_orders[work_order_id]
        old_status = work_order.get("status")
        
        for key, value in data.items():
            if value is not None:
                work_order[key] = value
        work_order["updated_at"] = datetime.utcnow()
        
        # Record status change event
        new_status = work_order.get("status")
        if old_status != new_status:
            self._record_event(
                work_order["asset_id"], 
                "work_order_status_changed", 
                {"status": old_status}, 
                {"status": new_status, "work_order_id": work_order_id}
            )
        
        return work_order
    
    def complete_work_order(self, work_order_id: str, completion_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Complete a work order and create service record"""
        work_order = self.work_orders.get(work_order_id)
        if not work_order:
            return None
        
        now = datetime.utcnow()
        work_order["status"] = "completed"
        work_order["completed_at"] = now
        work_order["updated_at"] = now
        
        for key, value in completion_data.items():
            if value is not None:
                work_order[key] = value
        
        # Create service record from completed work order
        service_record = {
            "id": f"sr-{str(uuid4())[:8]}",
            "asset_id": work_order["asset_id"],
            "work_order_id": work_order_id,
            "service_type": work_order.get("maintenance_type", "corrective"),
            "service_date": date.today(),
            "description": work_order.get("title", ""),
            "work_performed": completion_data.get("completion_notes"),
            "vendor_name": work_order.get("vendor_name"),
            "labor_hours": work_order.get("actual_hours"),
            "total_cost": work_order.get("actual_cost"),
            "parts_replaced": work_order.get("parts_used"),
            "condition_after": completion_data.get("condition_after"),
            "created_at": now,
        }
        self.service_records[service_record["id"]] = service_record
        
        # Update asset's last service date
        asset = self.assets.get(work_order["asset_id"])
        if asset:
            asset["last_service_date"] = date.today()
            asset["updated_at"] = now
        
        self._record_event(
            work_order["asset_id"], 
            "service_completed", 
            None, 
            {"work_order_id": work_order_id, "service_record_id": service_record["id"]}
        )
        
        return work_order
    
    # ============== Service Record Operations ==============
    
    def create_service_record(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a service record"""
        record_id = f"sr-{str(uuid4())[:8]}"
        now = datetime.utcnow()
        
        record = {
            "id": record_id,
            **data,
            "created_at": now,
        }
        
        self.service_records[record_id] = record
        
        # Update asset's last service date
        asset = self.assets.get(data["asset_id"])
        if asset:
            service_date = data.get("service_date", date.today())
            if isinstance(service_date, str):
                service_date = date.fromisoformat(service_date)
            asset["last_service_date"] = service_date
            if data.get("next_service_date"):
                asset["next_service_due"] = data["next_service_date"]
            if data.get("condition_after"):
                asset["condition"] = data["condition_after"]
            asset["updated_at"] = now
        
        self._record_event(data["asset_id"], "service_recorded", None, {"service_record_id": record_id})
        return record
    
    def get_service_records(self, asset_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get service records, optionally filtered by asset"""
        records = list(self.service_records.values())
        if asset_id:
            records = [r for r in records if r["asset_id"] == asset_id]
        records.sort(key=lambda x: x.get("service_date", x["created_at"]), reverse=True)
        return records
    
    def get_service_record(self, record_id: str) -> Optional[Dict[str, Any]]:
        """Get a single service record"""
        return self.service_records.get(record_id)
    
    # ============== Contract/Warranty Operations ==============
    
    def create_contract(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a contract/warranty"""
        contract_id = f"con-{str(uuid4())[:8]}"
        now = datetime.utcnow()
        
        end_date = data.get("end_date")
        if isinstance(end_date, str):
            end_date = date.fromisoformat(end_date)
        
        days_until_expiry = (end_date - date.today()).days if end_date else None
        
        contract = {
            "id": contract_id,
            **data,
            "days_until_expiry": days_until_expiry,
            "is_expired": days_until_expiry is not None and days_until_expiry < 0,
            "created_at": now,
            "updated_at": now,
        }
        
        self.contracts[contract_id] = contract
        return contract
    
    def get_contracts(self, asset_id: Optional[str] = None, contract_type: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get contracts with optional filters"""
        contracts = list(self.contracts.values())
        
        if asset_id:
            contracts = [c for c in contracts if c["asset_id"] == asset_id]
        if contract_type:
            contracts = [c for c in contracts if c.get("contract_type") == contract_type]
        
        # Update days_until_expiry
        today = date.today()
        for contract in contracts:
            end_date = contract.get("end_date")
            if end_date:
                if isinstance(end_date, str):
                    end_date = date.fromisoformat(end_date)
                contract["days_until_expiry"] = (end_date - today).days
                contract["is_expired"] = contract["days_until_expiry"] < 0
        
        return contracts
    
    def get_contract(self, contract_id: str) -> Optional[Dict[str, Any]]:
        """Get a single contract"""
        return self.contracts.get(contract_id)
    
    def update_contract(self, contract_id: str, data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Update a contract"""
        if contract_id not in self.contracts:
            return None
        
        contract = self.contracts[contract_id]
        for key, value in data.items():
            if value is not None:
                contract[key] = value
        contract["updated_at"] = datetime.utcnow()
        
        return contract
    
    def get_expiring_contracts(self, days: int = 30) -> List[Dict[str, Any]]:
        """Get contracts expiring within specified days"""
        today = date.today()
        expiring = []
        
        for contract in self.contracts.values():
            if not contract.get("is_active", True):
                continue
            end_date = contract.get("end_date")
            if end_date:
                if isinstance(end_date, str):
                    end_date = date.fromisoformat(end_date)
                days_until = (end_date - today).days
                if 0 <= days_until <= days:
                    contract["days_until_expiry"] = days_until
                    expiring.append(contract)
        
        return expiring
    
    # ============== Inspection Operations ==============
    
    def create_inspection(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Create an inspection record"""
        inspection_id = f"insp-{str(uuid4())[:8]}"
        now = datetime.utcnow()
        
        inspection = {
            "id": inspection_id,
            **data,
            "created_at": now,
        }
        
        self.inspections[inspection_id] = inspection
        
        # Update asset's condition and last inspection date
        asset = self.assets.get(data["asset_id"])
        if asset:
            inspection_date = data.get("inspection_date", date.today())
            if isinstance(inspection_date, str):
                inspection_date = date.fromisoformat(inspection_date)
            asset["last_inspection_date"] = inspection_date
            if data.get("condition"):
                asset["condition"] = data["condition"]
            asset["updated_at"] = now
        
        self._record_event(data["asset_id"], "inspection_completed", None, {"inspection_id": inspection_id})
        return inspection
    
    def get_inspections(self, asset_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get inspections, optionally filtered by asset"""
        inspections = list(self.inspections.values())
        if asset_id:
            inspections = [i for i in inspections if i["asset_id"] == asset_id]
        inspections.sort(key=lambda x: x.get("inspection_date", x["created_at"]), reverse=True)
        return inspections
    
    # ============== Impairment Operations ==============
    
    def create_impairment(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Create an impairment record"""
        impairment_id = f"imp-{str(uuid4())[:8]}"
        now = datetime.utcnow()
        
        impairment = {
            "id": impairment_id,
            **data,
            "is_resolved": False,
            "resolved_date": None,
            "created_at": now,
        }
        
        self.impairments[impairment_id] = impairment
        
        # Update asset's impairment status
        asset = self.assets.get(data["asset_id"])
        if asset:
            asset["impairment"] = data.get("impairment_type", "damaged")
            if data.get("impairment_type") in ["lost", "stolen"]:
                asset["lifecycle_status"] = "retired"
            elif data.get("impairment_type") == "write_off":
                asset["lifecycle_status"] = "disposed"
            else:
                asset["lifecycle_status"] = "under_repair"
            asset["updated_at"] = now
        
        self._record_event(data["asset_id"], "impairment_recorded", None, {"impairment_id": impairment_id})
        return impairment
    
    def get_impairments(self, asset_id: Optional[str] = None, resolved: Optional[bool] = None) -> List[Dict[str, Any]]:
        """Get impairments with optional filters"""
        impairments = list(self.impairments.values())
        
        if asset_id:
            impairments = [i for i in impairments if i["asset_id"] == asset_id]
        if resolved is not None:
            impairments = [i for i in impairments if i.get("is_resolved") == resolved]
        
        return impairments
    
    def resolve_impairment(self, impairment_id: str, resolution_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Resolve an impairment"""
        impairment = self.impairments.get(impairment_id)
        if not impairment:
            return None
        
        impairment["is_resolved"] = True
        impairment["resolved_date"] = date.today()
        
        for key, value in resolution_data.items():
            if value is not None:
                impairment[key] = value
        
        # Update asset status
        asset = self.assets.get(impairment["asset_id"])
        if asset:
            asset["impairment"] = "none"
            asset["lifecycle_status"] = resolution_data.get("new_lifecycle_status", "active")
            if resolution_data.get("new_condition"):
                asset["condition"] = resolution_data["new_condition"]
            asset["updated_at"] = datetime.utcnow()
        
        self._record_event(impairment["asset_id"], "impairment_resolved", None, {"impairment_id": impairment_id})
        return impairment
    
    # ============== Summary/Dashboard Operations ==============
    
    def get_maintenance_summary(self) -> Dict[str, Any]:
        """Get maintenance summary for dashboard"""
        today = date.today()
        
        # Count schedules by status
        overdue_count = 0
        due_soon_count = 0
        
        for schedule in self.maintenance_schedules.values():
            if not schedule.get("is_active"):
                continue
            next_due = schedule.get("next_due_date")
            if next_due:
                if isinstance(next_due, str):
                    next_due = date.fromisoformat(next_due)
                days_until = (next_due - today).days
                if days_until < 0:
                    overdue_count += 1
                elif days_until <= schedule.get("warning_days", 7):
                    due_soon_count += 1
        
        # Count work orders
        open_work_orders = len([wo for wo in self.work_orders.values() if wo["status"] in ["open", "in_progress"]])
        high_priority = len([wo for wo in self.work_orders.values() if wo["status"] in ["open", "in_progress"] and wo.get("priority") in ["high", "critical"]])
        in_progress = len([wo for wo in self.work_orders.values() if wo["status"] == "in_progress"])
        
        # Calculate YTD costs
        year_start = date(today.year, 1, 1)
        total_cost = Decimal("0")
        total_downtime = Decimal("0")
        
        for record in self.service_records.values():
            service_date = record.get("service_date")
            if service_date:
                if isinstance(service_date, str):
                    service_date = date.fromisoformat(service_date)
                if service_date >= year_start:
                    if record.get("total_cost"):
                        total_cost += Decimal(str(record["total_cost"]))
        
        for wo in self.work_orders.values():
            if wo.get("completed_at") and wo.get("downtime_hours"):
                completed = wo["completed_at"]
                if isinstance(completed, str):
                    completed = datetime.fromisoformat(completed)
                if completed.date() >= year_start:
                    total_downtime += Decimal(str(wo["downtime_hours"]))
        
        return {
            "total_schedules": len(self.maintenance_schedules),
            "overdue_count": overdue_count,
            "due_soon_count": due_soon_count,
            "in_progress_count": in_progress,
            "open_work_orders": open_work_orders,
            "high_priority_work_orders": high_priority,
            "total_service_cost_ytd": total_cost,
            "total_downtime_hours_ytd": total_downtime,
        }
    
    def get_asset_health_summary(self) -> Dict[str, Any]:
        """Get asset health summary for dashboard"""
        today = date.today()
        
        by_condition = {}
        by_lifecycle = {}
        by_maintenance = {}
        impaired = 0
        critical_health = 0
        expiring_warranties = 0
        expiring_contracts = 0
        approaching_eol = 0
        
        for asset in self.assets.values():
            # Count by condition
            condition = asset.get("condition", "good")
            by_condition[condition] = by_condition.get(condition, 0) + 1
            
            # Count by lifecycle
            lifecycle = asset.get("lifecycle_status", "active")
            by_lifecycle[lifecycle] = by_lifecycle.get(lifecycle, 0) + 1
            
            # Count by maintenance state
            maint_state = asset.get("maintenance_state", "ok")
            by_maintenance[maint_state] = by_maintenance.get(maint_state, 0) + 1
            
            # Count impaired
            if asset.get("impairment", "none") != "none":
                impaired += 1
            
            # Count critical health
            if asset.get("health_score") and asset["health_score"] < 30:
                critical_health += 1
            
            # Count expiring warranties
            warranty_end = asset.get("warranty_end_date")
            if warranty_end:
                if isinstance(warranty_end, str):
                    warranty_end = date.fromisoformat(warranty_end)
                days_until = (warranty_end - today).days
                if 0 <= days_until <= 30:
                    expiring_warranties += 1
            
            # Count approaching EOL
            eol_date = asset.get("expected_eol_date")
            if eol_date:
                if isinstance(eol_date, str):
                    eol_date = date.fromisoformat(eol_date)
                days_until = (eol_date - today).days
                if 0 <= days_until <= 180:
                    approaching_eol += 1
        
        # Count expiring contracts
        for contract in self.contracts.values():
            if not contract.get("is_active", True):
                continue
            end_date = contract.get("end_date")
            if end_date:
                if isinstance(end_date, str):
                    end_date = date.fromisoformat(end_date)
                days_until = (end_date - today).days
                if 0 <= days_until <= 30:
                    expiring_contracts += 1
        
        return {
            "total_assets": len(self.assets),
            "by_condition": by_condition,
            "by_lifecycle_status": by_lifecycle,
            "by_maintenance_state": by_maintenance,
            "impaired_assets": impaired,
            "critical_health_assets": critical_health,
            "expiring_warranties": expiring_warranties,
            "expiring_contracts": expiring_contracts,
            "approaching_eol": approaching_eol,
        }
    
    def get_all_alerts(self) -> List[Dict[str, Any]]:
        """Get all active alerts"""
        today = date.today()
        alerts = []
        
        for asset in self.assets.values():
            asset_info = {
                "asset_id": asset["id"],
                "asset_tag": asset["asset_tag"],
                "asset_name": asset["name"],
            }
            
            # Critical health
            if asset.get("health_score") and asset["health_score"] < 30:
                alerts.append({
                    **asset_info,
                    "alert_type": "critical_health",
                    "severity": "critical",
                    "message": f"Critical health score: {asset['health_score']:.1f}%",
                })
            
            # Impaired assets
            if asset.get("impairment", "none") != "none":
                alerts.append({
                    **asset_info,
                    "alert_type": "impairment",
                    "severity": "high",
                    "message": f"Asset is {asset['impairment']}",
                })
            
            # Warranty expiring
            warranty_end = asset.get("warranty_end_date")
            if warranty_end:
                if isinstance(warranty_end, str):
                    warranty_end = date.fromisoformat(warranty_end)
                days_until = (warranty_end - today).days
                if days_until < 0:
                    alerts.append({
                        **asset_info,
                        "alert_type": "warranty_expired",
                        "severity": "medium",
                        "message": f"Warranty expired {-days_until} days ago",
                    })
                elif days_until <= 30:
                    alerts.append({
                        **asset_info,
                        "alert_type": "warranty_expiring",
                        "severity": "low",
                        "message": f"Warranty expires in {days_until} days",
                    })
            
            # Service overdue
            next_service = asset.get("next_service_due")
            if next_service:
                if isinstance(next_service, str):
                    next_service = date.fromisoformat(next_service)
                days_until = (next_service - today).days
                if days_until < 0:
                    alerts.append({
                        **asset_info,
                        "alert_type": "service_overdue",
                        "severity": "high",
                        "message": f"Service overdue by {-days_until} days",
                    })
                elif days_until <= 7:
                    alerts.append({
                        **asset_info,
                        "alert_type": "service_due_soon",
                        "severity": "medium",
                        "message": f"Service due in {days_until} days",
                    })
            
            # EOL approaching
            eol_date = asset.get("expected_eol_date")
            if eol_date:
                if isinstance(eol_date, str):
                    eol_date = date.fromisoformat(eol_date)
                days_until = (eol_date - today).days
                if days_until < 0:
                    alerts.append({
                        **asset_info,
                        "alert_type": "eol_passed",
                        "severity": "high",
                        "message": f"End of life passed {-days_until} days ago",
                    })
                elif days_until <= 180:
                    alerts.append({
                        **asset_info,
                        "alert_type": "eol_approaching",
                        "severity": "medium",
                        "message": f"End of life in {days_until} days",
                    })
        
        # Sort by severity
        severity_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
        alerts.sort(key=lambda x: severity_order.get(x["severity"], 4))
        
        return alerts


# Singleton instance
store = InMemoryStore()
