# API Reference

The Enterprise Asset Management System exposes a RESTful API for all operations. This document covers all available endpoints.

**Base URL**: `https://app-vcenhevb.fly.dev` (deployed) or `http://localhost:8000` (local)

**API Documentation**: 
- Swagger UI: `/docs`
- ReDoc: `/redoc`
- OpenAPI JSON: `/openapi.json`

---

## Authentication

Currently, the PoC does not implement authentication. For production, implement:
- JWT Bearer tokens
- API keys for service-to-service communication
- OAuth2 for user authentication

---

## Assets API

### List All Assets

```http
GET /api/assets
```

**Query Parameters**:
| Parameter | Type | Description |
|-----------|------|-------------|
| skip | int | Number of records to skip (pagination) |
| limit | int | Maximum records to return (default: 100) |
| category_id | string | Filter by category |
| status | string | Filter by lifecycle status |

**Response**:
```json
{
  "items": [
    {
      "id": "asset-001",
      "asset_tag": "LAP-001",
      "name": "Dell Latitude 5520",
      "description": "Employee laptop",
      "category_id": "cat-it-hardware",
      "status": "active",
      "condition": "good",
      "impairment": "none",
      "purchase_date": "2023-06-15",
      "purchase_cost": "85000.00",
      "salvage_value": "8500.00",
      "useful_life_months": 48,
      "warranty_end_date": "2025-06-15",
      "location": "HQ-Floor-3",
      "assigned_to": "John Doe",
      "current_book_value": 46750.00,
      "accumulated_depreciation": 38250.00,
      "remaining_life_days": 548,
      "health_score": 76.25,
      "maintenance_state": "ok",
      "created_at": "2023-06-15T10:00:00Z",
      "updated_at": "2025-12-19T15:00:00Z"
    }
  ],
  "total": 5,
  "skip": 0,
  "limit": 100
}
```

---

### Get Single Asset

```http
GET /api/assets/{asset_id}
```

**Path Parameters**:
| Parameter | Type | Description |
|-----------|------|-------------|
| asset_id | string | Unique asset identifier |

**Response**: Single asset object (same structure as list item)

**Error Response** (404):
```json
{
  "detail": "Asset not found"
}
```

---

### Create Asset

```http
POST /api/assets
```

**Request Body**:
```json
{
  "asset_tag": "LAP-003",
  "name": "MacBook Pro 14",
  "description": "Developer laptop",
  "category_id": "cat-it-hardware",
  "status": "active",
  "condition": "excellent",
  "purchase_date": "2025-01-15",
  "purchase_cost": "199000.00",
  "salvage_value": "19900.00",
  "useful_life_months": 48,
  "warranty_end_date": "2027-01-15",
  "location": "HQ-Floor-2",
  "assigned_to": "Jane Smith"
}
```

**Required Fields**:
- `asset_tag` (unique identifier)
- `name`
- `category_id`
- `purchase_date`
- `purchase_cost`

**Response** (201 Created):
```json
{
  "id": "asset-003",
  "asset_tag": "LAP-003",
  "name": "MacBook Pro 14",
  ...
}
```

---

### Update Asset

```http
PATCH /api/assets/{asset_id}
```

**Request Body** (partial update):
```json
{
  "condition": "fair",
  "location": "HQ-Floor-1",
  "assigned_to": "Bob Wilson"
}
```

**Response**: Updated asset object

---

### Delete Asset

```http
DELETE /api/assets/{asset_id}
```

**Response** (204 No Content): Empty body on success

---

## Categories API

### List Categories

```http
GET /api/categories
```

**Response**:
```json
{
  "items": [
    {
      "id": "cat-it-hardware",
      "code": "IT-HW",
      "name": "IT Hardware",
      "description": "Computers, laptops, servers, networking equipment",
      "asset_type": "tangible",
      "default_useful_life_months": 48,
      "default_depreciation_method": "straight_line",
      "default_salvage_percentage": 10
    }
  ],
  "total": 5
}
```

---

### Get Category

```http
GET /api/categories/{category_id}
```

---

### Create Category

```http
POST /api/categories
```

**Request Body**:
```json
{
  "code": "TOOLS",
  "name": "Tools & Equipment",
  "description": "Hand tools and power tools",
  "asset_type": "tangible",
  "default_useful_life_months": 60,
  "default_depreciation_method": "straight_line",
  "default_salvage_percentage": 5
}
```

---

## Engine API

### Run Lifespan Engine

```http
POST /api/engine/run
```

Triggers a full calculation run for all assets.

**Response**:
```json
{
  "run_id": "RUN-20251219-150000",
  "status": "completed",
  "started_at": "2025-12-19T15:00:00Z",
  "completed_at": "2025-12-19T15:00:02Z",
  "summary": {
    "total_assets": 5,
    "processed": 5,
    "failed": 0,
    "success_rate": "100.0%",
    "total_book_value": 2850000.00,
    "avg_book_value": 570000.00,
    "avg_health_score": 72.5,
    "critical_health_count": 0,
    "avg_remaining_life_days": 730,
    "eol_within_180_days": 1,
    "duration_seconds": 0.15
  },
  "sample_results": [
    {
      "asset_id": "asset-001",
      "asset_tag": "LAP-001",
      "status": "success",
      "net_book_value": 46750.00,
      "remaining_life_days": 548,
      "health_score": 76.25
    }
  ]
}
```

---

### Get Engine History

```http
GET /api/engine/history
```

Returns previous engine run results.

**Query Parameters**:
| Parameter | Type | Description |
|-----------|------|-------------|
| limit | int | Number of runs to return (default: 10) |

---

### Get Asset Calculation Details

```http
GET /api/engine/asset/{asset_id}
```

Returns detailed calculation breakdown for a specific asset.

**Response**:
```json
{
  "asset_id": "asset-001",
  "asset_tag": "LAP-001",
  "depreciation": {
    "method": "straight_line",
    "purchase_cost": 85000.00,
    "salvage_value": 8500.00,
    "useful_life_months": 48,
    "months_in_service": 24,
    "current_book_value": 46750.00,
    "accumulated_depreciation": 38250.00,
    "monthly_depreciation": 1593.75
  },
  "rul": {
    "remaining_life_days": 548,
    "time_factor_days": 730,
    "condition_factor_days": 584,
    "contract_factor_days": 165,
    "confidence": "high",
    "factors_used": ["time", "condition", "contract"]
  },
  "health_score": {
    "score": 76.25,
    "age_factor": 50.0,
    "condition_factor": 80.0,
    "maintenance_factor": 100.0,
    "performance_factor": 85.0,
    "impairment_penalty": 0
  }
}
```

---

## Maintenance API

### Get Maintenance Summary

```http
GET /api/maintenance/summary
```

**Response**:
```json
{
  "total_work_orders": 5,
  "open_work_orders": 2,
  "overdue_work_orders": 1,
  "completed_this_month": 3,
  "total_service_records": 10,
  "active_contracts": 3,
  "expiring_contracts_30_days": 1,
  "total_downtime_hours_ytd": "45.5"
}
```

---

### Work Orders

#### List Work Orders

```http
GET /api/maintenance/work-orders
```

**Query Parameters**:
| Parameter | Type | Description |
|-----------|------|-------------|
| status | string | Filter: open, in_progress, completed, cancelled |
| priority | string | Filter: low, medium, high, critical |
| asset_id | string | Filter by asset |

**Response**:
```json
{
  "items": [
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
  ],
  "total": 2
}
```

#### Create Work Order

```http
POST /api/maintenance/work-orders
```

**Request Body**:
```json
{
  "asset_id": "asset-001",
  "type": "corrective",
  "priority": "high",
  "title": "Replace faulty keyboard",
  "description": "Keyboard keys not responding",
  "scheduled_date": "2025-12-20",
  "due_date": "2025-12-22",
  "assigned_to": "IT Support",
  "estimated_hours": 1.0
}
```

**Work Order Types**:
- `preventive` - Scheduled maintenance
- `corrective` - Repair/fix issues
- `inspection` - Regular inspection
- `emergency` - Urgent repairs

#### Complete Work Order

```http
POST /api/maintenance/work-orders/{work_order_id}/complete
```

**Request Body**:
```json
{
  "actual_hours": 1.5,
  "labor_cost": "750.00",
  "parts_cost": "2500.00",
  "notes": "Replaced keyboard, tested all keys",
  "condition_after": "good"
}
```

---

### Service Records

#### List Service Records

```http
GET /api/maintenance/service-records
```

**Response**:
```json
{
  "items": [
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
      "description": "Annual maintenance completed",
      "labor_hours": 2.0,
      "labor_cost": "1000.00",
      "parts_cost": "500.00",
      "total_cost": "1500.00",
      "downtime_hours": 4.0
    }
  ],
  "total": 3
}
```

---

### Contracts

#### List Contracts

```http
GET /api/maintenance/contracts
```

**Response**:
```json
{
  "items": [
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
  ],
  "total": 2
}
```

**Contract Types**:
- `warranty` - Manufacturer warranty
- `extended_warranty` - Extended warranty
- `amc` - Annual Maintenance Contract
- `service_contract` - Service agreement

---

### Alerts

#### Get All Alerts

```http
GET /api/maintenance/alerts
```

**Response**:
```json
{
  "items": [
    {
      "alert_type": "critical_health",
      "severity": "critical",
      "asset_id": "asset-003",
      "asset_tag": "SRV-001",
      "asset_name": "Dell PowerEdge R740",
      "message": "Critical health score: 25.0%"
    },
    {
      "alert_type": "service_overdue",
      "severity": "high",
      "asset_id": "asset-002",
      "asset_tag": "VEH-001",
      "asset_name": "Toyota Innova Crysta",
      "message": "Service overdue by 352 days"
    },
    {
      "alert_type": "warranty_expired",
      "severity": "medium",
      "asset_id": "asset-001",
      "asset_tag": "LAP-002",
      "asset_name": "MacBook Pro 14",
      "message": "Warranty expired 201 days ago"
    },
    {
      "alert_type": "impairment",
      "severity": "high",
      "asset_id": "asset-002",
      "asset_tag": "LAP-002",
      "asset_name": "MacBook Pro 14",
      "message": "Asset is damaged"
    }
  ],
  "total": 5
}
```

**Alert Types**:
- `critical_health` - Health score below 30%
- `service_overdue` - Maintenance past due date
- `warranty_expired` - Warranty has expired
- `warranty_expiring` - Warranty expires within 30 days
- `contract_expired` - Contract has expired
- `contract_expiring` - Contract expires within 30 days
- `impairment` - Asset is damaged/corrupted/lost
- `eol_approaching` - End of life within 180 days

**Severity Levels**:
- `critical` - Immediate action required
- `high` - Action required soon
- `medium` - Should be addressed
- `low` - Informational

---

## Error Responses

All endpoints return consistent error responses:

### 400 Bad Request
```json
{
  "detail": "Invalid request body",
  "errors": [
    {
      "field": "purchase_cost",
      "message": "Must be a positive number"
    }
  ]
}
```

### 404 Not Found
```json
{
  "detail": "Asset not found"
}
```

### 422 Validation Error
```json
{
  "detail": [
    {
      "loc": ["body", "asset_tag"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```

### 500 Internal Server Error
```json
{
  "detail": "Internal server error"
}
```

---

## Rate Limiting (Production)

For production, implement rate limiting:

| Endpoint Type | Limit |
|---------------|-------|
| Read (GET) | 100 requests/minute |
| Write (POST/PATCH/DELETE) | 30 requests/minute |
| Engine Run | 5 requests/hour |

---

## Pagination

List endpoints support pagination:

```http
GET /api/assets?skip=0&limit=20
```

Response includes pagination metadata:
```json
{
  "items": [...],
  "total": 150,
  "skip": 0,
  "limit": 20
}
```

---

## Filtering

Most list endpoints support filtering:

```http
GET /api/assets?category_id=cat-it-hardware&status=active&condition=good
```

---

## Sorting (Future)

```http
GET /api/assets?sort_by=health_score&sort_order=asc
```
