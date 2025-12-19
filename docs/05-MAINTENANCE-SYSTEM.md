# Maintenance System Documentation

The Maintenance System provides comprehensive tracking of asset servicing, work orders, contracts, and alerts. This document explains how the maintenance features work.

---

## Overview

The maintenance system consists of four main components:

```
┌─────────────────────────────────────────────────────────────────┐
│                    MAINTENANCE SYSTEM                            │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌─────────────────┐  ┌─────────────────┐                       │
│  │   WORK ORDERS   │  │ SERVICE RECORDS │                       │
│  │                 │  │                 │                       │
│  │ • Create        │  │ • History       │                       │
│  │ • Assign        │  │ • Condition     │                       │
│  │ • Track         │──▶│   tracking     │                       │
│  │ • Complete      │  │ • Cost tracking │                       │
│  └─────────────────┘  └─────────────────┘                       │
│                                                                  │
│  ┌─────────────────┐  ┌─────────────────┐                       │
│  │   CONTRACTS     │  │     ALERTS      │                       │
│  │                 │  │                 │                       │
│  │ • Warranties    │  │ • Health alerts │                       │
│  │ • AMC           │  │ • Overdue maint │                       │
│  │ • Service       │  │ • Expiring      │                       │
│  │   contracts     │  │   contracts     │                       │
│  └─────────────────┘  └─────────────────┘                       │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 1. Work Orders

Work orders are service requests that track maintenance activities from creation to completion.

### Work Order Lifecycle

```
┌──────────┐     ┌─────────────┐     ┌───────────┐
│   OPEN   │────▶│ IN_PROGRESS │────▶│ COMPLETED │
└──────────┘     └─────────────┘     └───────────┘
     │                                     │
     │                                     │
     └──────────────┬──────────────────────┘
                    │
                    ▼
              ┌───────────┐
              │ CANCELLED │
              └───────────┘
```

### Work Order Types

| Type | Description | Use Case |
|------|-------------|----------|
| `preventive` | Scheduled maintenance | Regular servicing, inspections |
| `corrective` | Repair work | Fixing broken/malfunctioning assets |
| `inspection` | Regular checks | Safety inspections, audits |
| `emergency` | Urgent repairs | Critical failures, safety issues |

### Priority Levels

| Priority | Response Time | Color Code |
|----------|---------------|------------|
| `low` | Within 2 weeks | Gray |
| `medium` | Within 1 week | Blue |
| `high` | Within 48 hours | Orange |
| `critical` | Immediate | Red |

### Creating a Work Order

**API Endpoint**: `POST /api/maintenance/work-orders`

```json
{
  "asset_id": "asset-001",
  "type": "preventive",
  "priority": "medium",
  "title": "Annual maintenance",
  "description": "Perform annual preventive maintenance including cleaning, updates, and inspection",
  "scheduled_date": "2025-12-20",
  "due_date": "2025-12-25",
  "assigned_to": "Tech Team",
  "estimated_hours": 2.0
}
```

**Validation Rules**:
- `asset_id` must reference an existing asset
- `title` is required
- `due_date` must be >= `scheduled_date`
- `estimated_hours` must be positive

### Completing a Work Order

**API Endpoint**: `POST /api/maintenance/work-orders/{id}/complete`

When a work order is completed, the system:
1. Updates work order status to `completed`
2. Records actual hours and costs
3. Creates a service record
4. Updates asset condition (if changed)
5. Recalculates asset maintenance state

```json
{
  "actual_hours": 2.5,
  "labor_cost": "1250.00",
  "parts_cost": "500.00",
  "notes": "Completed annual maintenance. Replaced thermal paste, cleaned fans, updated BIOS.",
  "condition_after": "good"
}
```

**Service Record Created**:
```json
{
  "id": "sr-auto-001",
  "asset_id": "asset-001",
  "work_order_id": "wo-001",
  "service_type": "preventive",
  "service_date": "2025-12-20",
  "performed_by": "Tech Team",
  "condition_before": "fair",
  "condition_after": "good",
  "description": "Annual maintenance - Completed annual maintenance. Replaced thermal paste, cleaned fans, updated BIOS.",
  "labor_hours": 2.5,
  "labor_cost": "1250.00",
  "parts_cost": "500.00",
  "total_cost": "1750.00",
  "downtime_hours": 4.0
}
```

---

## 2. Service Records

Service records provide a complete history of all maintenance performed on an asset.

### Service Record Structure

Each service record captures:

| Field | Description |
|-------|-------------|
| `service_type` | Type of service (preventive, corrective, etc.) |
| `service_date` | When service was performed |
| `performed_by` | Technician or team |
| `condition_before` | Asset condition before service |
| `condition_after` | Asset condition after service |
| `description` | What was done |
| `labor_hours` | Time spent |
| `labor_cost` | Labor charges |
| `parts_cost` | Parts/materials cost |
| `total_cost` | Total service cost |
| `downtime_hours` | Asset unavailability time |

### Condition Tracking

The system tracks condition changes through service:

```
Before Service          After Service
┌─────────────┐        ┌─────────────┐
│    POOR     │───────▶│    GOOD     │
│  (score 40) │        │  (score 80) │
└─────────────┘        └─────────────┘
        │                     │
        └─────────────────────┘
              Improvement: +40 points
```

This enables:
- Measuring service effectiveness
- Tracking asset degradation over time
- Identifying assets that need frequent repairs
- Calculating ROI on maintenance

### Service History Analysis

**Get service history for an asset**:
```http
GET /api/maintenance/service-records?asset_id=asset-001
```

**Response includes**:
- All service records for the asset
- Chronological order (newest first)
- Total costs and downtime

---

## 3. Contracts & Warranties

The system tracks various types of coverage for assets.

### Contract Types

| Type | Description | Cost |
|------|-------------|------|
| `warranty` | Manufacturer warranty | Free (included) |
| `extended_warranty` | Extended coverage | Paid |
| `amc` | Annual Maintenance Contract | Annual fee |
| `service_contract` | Service agreement | Varies |

### Contract Status

Contracts are automatically classified:

| Status | Condition |
|--------|-----------|
| `active` | `end_date` > today |
| `expired` | `end_date` <= today |
| `expiring_soon` | `end_date` within 30 days |

### Contract Alerts

The system generates alerts for:
- **Expired contracts**: Immediate notification
- **Expiring contracts**: 30 days before expiry

```json
{
  "alert_type": "contract_expiring",
  "severity": "low",
  "asset_id": "asset-001",
  "asset_tag": "LAP-001",
  "asset_name": "Dell Latitude 5520",
  "message": "AMC expires in 15 days"
}
```

### Contract Coverage Validation

Before creating a work order, check if the asset is under coverage:

```python
def is_under_warranty(asset_id: str) -> bool:
    contracts = get_contracts_for_asset(asset_id)
    today = date.today()
    
    for contract in contracts:
        if contract.type in ['warranty', 'extended_warranty']:
            if contract.start_date <= today <= contract.end_date:
                return True
    return False
```

---

## 4. Alerts System

The alerts system proactively identifies issues requiring attention.

### Alert Types

| Alert Type | Trigger | Severity |
|------------|---------|----------|
| `critical_health` | Health score < 30% | Critical |
| `impairment` | Asset damaged/corrupted/lost | High |
| `service_overdue` | Maintenance past due date | High |
| `warranty_expired` | Warranty has expired | Medium |
| `warranty_expiring` | Warranty expires in 30 days | Low |
| `contract_expired` | Contract has expired | Medium |
| `contract_expiring` | Contract expires in 30 days | Low |
| `eol_approaching` | RUL < 180 days | Medium |

### Alert Generation Logic

**File**: `eams-backend/app/db/store.py` - `get_all_alerts()` method

```python
def get_all_alerts(self) -> List[Dict[str, Any]]:
    today = date.today()
    alerts = []
    
    for asset in self.assets.values():
        asset_info = {
            "asset_id": asset["id"],
            "asset_tag": asset["asset_tag"],
            "asset_name": asset["name"],
        }
        
        # Critical health check
        if asset.get("health_score") and asset["health_score"] < 30:
            alerts.append({
                **asset_info,
                "alert_type": "critical_health",
                "severity": "critical",
                "message": f"Critical health score: {asset['health_score']:.1f}%",
            })
        
        # Impairment check
        if asset.get("impairment", "none") != "none":
            alerts.append({
                **asset_info,
                "alert_type": "impairment",
                "severity": "high",
                "message": f"Asset is {asset['impairment']}",
            })
        
        # Warranty expiry check
        warranty_end = asset.get("warranty_end_date")
        if warranty_end:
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
        
        # Service overdue check
        if asset.get("maintenance_state") == "overdue":
            # Calculate days overdue from last service
            alerts.append({
                **asset_info,
                "alert_type": "service_overdue",
                "severity": "high",
                "message": f"Service overdue",
            })
        
        # EOL approaching check
        rul = asset.get("remaining_life_days")
        if rul is not None and rul < 180:
            alerts.append({
                **asset_info,
                "alert_type": "eol_approaching",
                "severity": "medium",
                "message": f"End of life in {rul} days",
            })
    
    return alerts
```

### Alert Severity Levels

| Severity | Color | Action Required |
|----------|-------|-----------------|
| `critical` | Red | Immediate action |
| `high` | Orange | Action within 24-48 hours |
| `medium` | Yellow | Action within 1 week |
| `low` | Blue | Informational, plan ahead |

### Alert Display (Admin Portal)

The Admin Portal displays alerts with:
- Color-coded severity badges
- Asset identification (tag and name)
- Descriptive message
- Alert type badge

```tsx
<div className={`alert-card ${
  alert.severity === 'critical' ? 'bg-red-50 border-red-200' :
  alert.severity === 'high' ? 'bg-orange-50 border-orange-200' :
  alert.severity === 'medium' ? 'bg-yellow-50 border-yellow-200' : 
  'bg-blue-50 border-blue-200'
}`}>
  {getAlertIcon(alert.severity)}
  <div>
    <span className="font-medium">{alert.asset_tag}</span>
    <span> — </span>
    <span>{alert.asset_name}</span>
    <p>{alert.message}</p>
  </div>
  <Badge>{alert.severity}</Badge>
  <Badge variant="outline">{alert.alert_type.replace(/_/g, ' ')}</Badge>
</div>
```

---

## 5. Maintenance State Management

Each asset has a `maintenance_state` field that reflects its current maintenance status.

### State Definitions

| State | Description | Health Impact |
|-------|-------------|---------------|
| `ok` | All maintenance up to date | +100 |
| `due_soon` | Maintenance due within 30 days | +80 |
| `due` | Maintenance due now | +60 |
| `overdue` | Maintenance past due | +30 |
| `in_progress` | Currently being serviced | +70 |
| `not_applicable` | No maintenance required | +100 |

### State Transitions

```
                    ┌─────────────┐
                    │     OK      │
                    └──────┬──────┘
                           │ Time passes
                           ▼
                    ┌─────────────┐
                    │  DUE_SOON   │
                    └──────┬──────┘
                           │ 30 days pass
                           ▼
                    ┌─────────────┐
                    │     DUE     │
                    └──────┬──────┘
                           │ Due date passes
                           ▼
                    ┌─────────────┐
                    │   OVERDUE   │
                    └──────┬──────┘
                           │
          ┌────────────────┼────────────────┐
          │                │                │
          ▼                ▼                ▼
    Work Order       Work Order       Remains
     Created          Started         Overdue
          │                │                │
          │                ▼                │
          │         ┌─────────────┐         │
          │         │ IN_PROGRESS │         │
          │         └──────┬──────┘         │
          │                │                │
          └────────────────┼────────────────┘
                           │ Work Order
                           │ Completed
                           ▼
                    ┌─────────────┐
                    │     OK      │
                    └─────────────┘
```

### Calculating Maintenance State

```python
def calculate_maintenance_state(asset: Asset) -> MaintenanceState:
    # Check for active work orders
    active_work_orders = get_work_orders(
        asset_id=asset.id, 
        status=['open', 'in_progress']
    )
    
    if any(wo.status == 'in_progress' for wo in active_work_orders):
        return MaintenanceState.IN_PROGRESS
    
    # Check last service date
    last_service = get_last_service_record(asset.id)
    if not last_service:
        # No service history - check if maintenance is required
        if asset.category.requires_maintenance:
            return MaintenanceState.DUE
        return MaintenanceState.NOT_APPLICABLE
    
    # Calculate next service due date
    service_interval_days = asset.category.service_interval_days or 365
    next_service_due = last_service.service_date + timedelta(days=service_interval_days)
    
    days_until_due = (next_service_due - date.today()).days
    
    if days_until_due < 0:
        return MaintenanceState.OVERDUE
    elif days_until_due == 0:
        return MaintenanceState.DUE
    elif days_until_due <= 30:
        return MaintenanceState.DUE_SOON
    else:
        return MaintenanceState.OK
```

---

## 6. Maintenance Summary

The maintenance summary provides an overview of maintenance status across all assets.

**API Endpoint**: `GET /api/maintenance/summary`

```json
{
  "total_work_orders": 10,
  "open_work_orders": 3,
  "overdue_work_orders": 1,
  "completed_this_month": 5,
  "total_service_records": 25,
  "active_contracts": 8,
  "expiring_contracts_30_days": 2,
  "total_downtime_hours_ytd": "120.5"
}
```

### Summary Metrics

| Metric | Description |
|--------|-------------|
| `total_work_orders` | All work orders in system |
| `open_work_orders` | Work orders not yet completed |
| `overdue_work_orders` | Work orders past due date |
| `completed_this_month` | Work orders completed this month |
| `total_service_records` | All service records |
| `active_contracts` | Contracts currently active |
| `expiring_contracts_30_days` | Contracts expiring soon |
| `total_downtime_hours_ytd` | Total downtime this year |

---

## 7. Best Practices

### Preventive Maintenance

1. **Schedule regular maintenance** based on:
   - Manufacturer recommendations
   - Asset category defaults
   - Historical failure patterns

2. **Create work orders in advance**:
   - Schedule 2-4 weeks ahead
   - Assign to appropriate technicians
   - Include detailed instructions

3. **Track completion rates**:
   - Monitor overdue work orders
   - Identify bottlenecks
   - Adjust schedules as needed

### Corrective Maintenance

1. **Prioritize based on impact**:
   - Critical: Safety or production impact
   - High: Significant operational impact
   - Medium: Minor operational impact
   - Low: Cosmetic or convenience

2. **Document thoroughly**:
   - Root cause analysis
   - Parts replaced
   - Recommendations for prevention

### Contract Management

1. **Review contracts before expiry**:
   - 60 days: Evaluate renewal options
   - 30 days: Make renewal decision
   - 7 days: Finalize paperwork

2. **Track coverage gaps**:
   - Identify assets without coverage
   - Assess risk of uncovered assets
   - Budget for repairs or new contracts

### Alert Response

1. **Critical alerts**: Respond immediately
2. **High alerts**: Respond within 24-48 hours
3. **Medium alerts**: Plan action within 1 week
4. **Low alerts**: Review and plan ahead

---

## 8. Integration with Engine

The maintenance system integrates with the Lifespan Engine:

### Health Score Impact

Maintenance state affects health score:

```python
def calculate_maintenance_factor(asset: Asset) -> float:
    maintenance_scores = {
        "ok": 100,
        "due_soon": 80,
        "due": 60,
        "overdue": 30,
        "in_progress": 70,
        "not_applicable": 100
    }
    return maintenance_scores.get(asset.maintenance_state, 50)
```

### RUL Impact

Poor maintenance reduces remaining useful life:

```python
def apply_maintenance_factor_to_rul(base_rul: int, maintenance_state: str) -> int:
    factors = {
        "ok": 1.0,
        "due_soon": 0.95,
        "due": 0.9,
        "overdue": 0.7,  # 30% reduction
        "in_progress": 0.95,
        "not_applicable": 1.0
    }
    return int(base_rul * factors.get(maintenance_state, 1.0))
```

### Condition Updates

When service is completed, the asset condition is updated:

```python
def complete_work_order(work_order_id: str, completion_data: dict):
    work_order = get_work_order(work_order_id)
    asset = get_asset(work_order.asset_id)
    
    # Update asset condition
    if completion_data.get("condition_after"):
        asset.condition = completion_data["condition_after"]
    
    # Reset maintenance state
    asset.maintenance_state = "ok"
    
    # Save changes
    update_asset(asset)
```
