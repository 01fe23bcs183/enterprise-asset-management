# Enterprise Asset Management System (EAMS)
## System Design Document

**Version:** 1.0  
**Date:** December 2024  
**Purpose:** System design and architecture for an enterprise-grade, self-hosted asset management system with periodic lifespan calculation engine

---

## Table of Contents
1. [Executive Summary](#1-executive-summary)
2. [System Overview](#2-system-overview)
3. [High-Level Architecture](#3-high-level-architecture)
4. [Asset Domain Model](#4-asset-domain-model)
5. [Lifespan Engine Design](#5-lifespan-engine-design)
6. [Database Schema](#6-database-schema)
7. [Integration Architecture](#7-integration-architecture)
8. [Technology Stack Recommendations](#8-technology-stack-recommendations)
9. [Implementation Roadmap](#9-implementation-roadmap)
10. [Non-Functional Requirements](#10-non-functional-requirements)

---

## 1. Executive Summary

### 1.1 Purpose
Build an enterprise-grade, self-hosted Asset Management System that:
- Tracks **everything a company owns** (IT assets, physical equipment, vehicles, facilities, etc.)
- Provides **both accounting depreciation AND operational lifecycle tracking**
- Runs a periodic **Lifespan Engine** (every 6 months or on-demand) to recalculate asset values and remaining useful life
- **Integrates with and updates source systems** (ERP, CMDB, procurement, etc.)
- Scales from **small companies to enterprise** (millions of assets)

### 1.2 Key Design Principles
1. **Modular Architecture** - Separate concerns: Asset Core, Engine Service, Integration Service
2. **Extensible Data Model** - Handle diverse asset types without schema explosion
3. **Auditability** - Every calculation is traceable and explainable
4. **Idempotent Operations** - Safe re-runs, no duplicate data
5. **Write-Back Safety** - Outbox pattern for reliable source system updates

---

## 2. System Overview

### 2.1 Asset Domains (Modular Approach)
Instead of treating "everything" as one flat model, organize into **domains**:

| Domain | Examples | Key Attributes |
|--------|----------|----------------|
| **Fixed Assets (Accounting)** | Buildings, machinery, furniture | Cost, salvage value, depreciation method, tax book |
| **IT Assets (ITAM)** | Laptops, servers, software licenses | Serial, model, OS, warranty, assignment |
| **Vehicles (Fleet)** | Cars, trucks, forklifts | VIN, odometer, fuel type, insurance |
| **Facilities Equipment** | HVAC, generators, elevators | Capacity, inspection interval, maintenance schedule |
| **Inventory/Consumables** | Office supplies, spare parts | Quantity, reorder level, location |

Each domain can have its own **subtype table** while sharing a common **canonical asset model**.

### 2.2 Core Capabilities

```
┌─────────────────────────────────────────────────────────────────┐
│                    ENTERPRISE ASSET MANAGEMENT                   │
├─────────────────────────────────────────────────────────────────┤
│  ASSET REGISTER        │  LIFESPAN ENGINE      │  INTEGRATIONS  │
│  ─────────────────     │  ─────────────────    │  ────────────  │
│  • CRUD operations     │  • Depreciation calc  │  • Pull data   │
│  • Search & filter     │  • RUL calculation    │  • Normalize   │
│  • Categorization      │  • Health scoring     │  • Deduplicate │
│  • Location tracking   │  • EOL prediction     │  • Write-back  │
│  • Custodian mgmt      │  • Scheduled runs     │  • Sync status │
│  • Document attach     │  • On-demand runs     │  • Audit trail │
├─────────────────────────────────────────────────────────────────┤
│  REPORTING & ANALYTICS │  COMPLIANCE & AUDIT   │  WORKFLOWS     │
│  ─────────────────     │  ─────────────────    │  ────────────  │
│  • Dashboards          │  • Change history     │  • Approvals   │
│  • Custom reports      │  • Calculation trace  │  • Transfers   │
│  • Export (Excel/PDF)  │  • Audit logs         │  • Disposals   │
│  • Trend analysis      │  • Reconciliation     │  • Procurement │
└─────────────────────────────────────────────────────────────────┘
```

---

## 3. High-Level Architecture

### 3.1 Component Architecture

```
┌──────────────────────────────────────────────────────────────────────────┐
│                              PRESENTATION LAYER                           │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐     │
│  │   Web UI    │  │  Mobile App │  │  REST API   │  │  Reports    │     │
│  │  (React)    │  │ (Optional)  │  │  Gateway    │  │  Service    │     │
│  └─────────────┘  └─────────────┘  └─────────────┘  └─────────────┘     │
└──────────────────────────────────────────────────────────────────────────┘
                                      │
                                      ▼
┌──────────────────────────────────────────────────────────────────────────┐
│                              APPLICATION LAYER                            │
│  ┌────────────────────┐  ┌────────────────────┐  ┌────────────────────┐ │
│  │    ASSET CORE      │  │   LIFESPAN ENGINE  │  │ INTEGRATION SERVICE│ │
│  │    SERVICE         │  │      SERVICE       │  │                    │ │
│  │  ──────────────    │  │  ──────────────    │  │  ──────────────    │ │
│  │  • Asset CRUD      │  │  • Depreciation    │  │  • Connectors      │ │
│  │  • Categories      │  │  • RUL Calc        │  │  • Normalization   │ │
│  │  • Locations       │  │  • Health Score    │  │  • Deduplication   │ │
│  │  • Custodians      │  │  • Batch Process   │  │  • Write-back      │ │
│  │  • Documents       │  │  • Scheduling      │  │  • Outbox Worker   │ │
│  │  • Workflows       │  │  • Audit Trail     │  │  • Sync Status     │ │
│  └────────────────────┘  └────────────────────┘  └────────────────────┘ │
└──────────────────────────────────────────────────────────────────────────┘
                                      │
                                      ▼
┌──────────────────────────────────────────────────────────────────────────┐
│                                DATA LAYER                                 │
│  ┌────────────────────┐  ┌────────────────────┐  ┌────────────────────┐ │
│  │    PostgreSQL      │  │   Message Queue    │  │   File Storage     │ │
│  │  ──────────────    │  │  ──────────────    │  │  ──────────────    │ │
│  │  • Assets          │  │  • Redis/RabbitMQ  │  │  • Documents       │ │
│  │  • Snapshots       │  │  • Job Queue       │  │  • Attachments     │ │
│  │  • Events          │  │  • Events          │  │  • Reports         │ │
│  │  • Audit Logs      │  │                    │  │                    │ │
│  └────────────────────┘  └────────────────────┘  └────────────────────┘ │
└──────────────────────────────────────────────────────────────────────────┘
                                      │
                                      ▼
┌──────────────────────────────────────────────────────────────────────────┐
│                           EXTERNAL SYSTEMS                                │
│  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐       │
│  │   ERP   │  │  CMDB   │  │   AD    │  │  Cloud  │  │ Custom  │       │
│  │SAP/Oracle│ │ServiceNow│ │  LDAP   │  │AWS/Azure│  │  APIs   │       │
│  └─────────┘  └─────────┘  └─────────┘  └─────────┘  └─────────┘       │
└──────────────────────────────────────────────────────────────────────────┘
```

### 3.2 Data Flow

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           DATA FLOW DIAGRAM                              │
└─────────────────────────────────────────────────────────────────────────┘

INBOUND FLOW (Pull from Source Systems):
═══════════════════════════════════════

Source System ──► Connector ──► Normalize ──► Dedupe ──► Upsert ──► Events
    │                │             │           │          │          │
    │                │             │           │          │          │
    ▼                ▼             ▼           ▼          ▼          ▼
  SAP/ERP      Extract raw    Map to       Match by    Insert/    Emit
  ServiceNow   asset data     canonical    external    Update     asset_
  AD/LDAP                     schema       ID/serial   assets     changed


ENGINE FLOW (Lifespan Calculation):
═══════════════════════════════════

Trigger ──► Load Assets ──► Apply Rules ──► Calculate ──► Store ──► Events
   │            │              │              │            │          │
   │            │              │              │            │          │
   ▼            ▼              ▼              ▼            ▼          ▼
Schedule    Paginated      Get rule      Depreciation  Snapshots  Emit
or Manual   cursor-based   set for       + RUL +       + History  valuation_
            fetch          category      Health                   changed


OUTBOUND FLOW (Write-back to Source Systems):
═════════════════════════════════════════════

Change ──► Outbox ──► Worker ──► Connector ──► Source ──► Status
   │         │          │           │           │          │
   │         │          │           │           │          │
   ▼         ▼          ▼           ▼           ▼          ▼
User/     Store in    Pick up     Transform   Push to    Mark
Engine    outbox      pending     to source   external   delivered
action    table       messages    format      system     or retry
```

---

## 4. Asset Domain Model

### 4.1 Canonical Asset Model

Every asset, regardless of type, shares these core attributes:

```
┌─────────────────────────────────────────────────────────────────┐
│                      CANONICAL ASSET MODEL                       │
├─────────────────────────────────────────────────────────────────┤
│ IDENTIFICATION                                                   │
│   • asset_id (UUID)           - Internal unique identifier       │
│   • asset_tag (string)        - Human-readable tag (A-001234)    │
│   • name (string)             - Descriptive name                 │
│   • description (text)        - Detailed description             │
│   • barcode/qr_code (string)  - Physical label identifier        │
├─────────────────────────────────────────────────────────────────┤
│ CLASSIFICATION                                                   │
│   • category_id (FK)          - Asset category (hierarchical)    │
│   • asset_type (enum)         - IT/Vehicle/Equipment/Facility    │
│   • status (enum)             - Active/Disposed/Maintenance/etc  │
├─────────────────────────────────────────────────────────────────┤
│ FINANCIAL                                                        │
│   • purchase_cost (decimal)   - Original acquisition cost        │
│   • currency (string)         - Currency code (INR, USD, etc)    │
│   • salvage_value (decimal)   - Expected value at end of life    │
│   • current_value (decimal)   - Current book value (calculated)  │
├─────────────────────────────────────────────────────────────────┤
│ LIFECYCLE                                                        │
│   • acquisition_date (date)   - When purchased/received          │
│   • commissioning_date (date) - When put into service            │
│   • warranty_end_date (date)  - Warranty expiration              │
│   • expected_eol_date (date)  - Expected end of life (calc)      │
│   • disposal_date (date)      - When disposed (if applicable)    │
│   • useful_life_months (int)  - Expected useful life             │
├─────────────────────────────────────────────────────────────────┤
│ LOCATION & CUSTODY                                               │
│   • organization_id (FK)      - Owning organization/company      │
│   • location_id (FK)          - Physical location                │
│   • department_id (FK)        - Department/cost center           │
│   • custodian_id (FK)         - Responsible person               │
├─────────────────────────────────────────────────────────────────┤
│ SOURCE TRACKING                                                  │
│   • source_system (string)    - Origin system (SAP, ServiceNow)  │
│   • source_id (string)        - ID in source system              │
│   • last_synced_at (datetime) - Last sync timestamp              │
│   • sync_hash (string)        - Hash for change detection        │
├─────────────────────────────────────────────────────────────────┤
│ AUDIT                                                            │
│   • created_at (datetime)     - Record creation time             │
│   • updated_at (datetime)     - Last update time                 │
│   • created_by (FK)           - User who created                 │
│   • updated_by (FK)           - User who last updated            │
└─────────────────────────────────────────────────────────────────┘
```

### 4.2 Asset Type Extensions (Subtype Tables)

For domain-specific attributes, use typed subtype tables:

```
┌─────────────────────────────────────────────────────────────────┐
│                    IT ASSETS (it_assets)                         │
├─────────────────────────────────────────────────────────────────┤
│   • asset_id (FK)             - Links to canonical asset         │
│   • serial_number (string)    - Manufacturer serial              │
│   • model (string)            - Device model                     │
│   • manufacturer (string)     - Dell, HP, Lenovo, etc            │
│   • processor (string)        - CPU specification                │
│   • ram_gb (int)              - Memory in GB                     │
│   • storage_gb (int)          - Storage capacity                 │
│   • os_type (string)          - Windows, Linux, macOS            │
│   • os_version (string)       - OS version                       │
│   • mac_address (string)      - Network MAC                      │
│   • ip_address (string)       - Current IP                       │
│   • assigned_to (FK)          - Current user assignment          │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                    VEHICLES (vehicles)                           │
├─────────────────────────────────────────────────────────────────┤
│   • asset_id (FK)             - Links to canonical asset         │
│   • vin (string)              - Vehicle Identification Number    │
│   • registration_no (string)  - License plate                    │
│   • engine_number (string)    - Engine serial                    │
│   • make (string)             - Toyota, Ford, etc                │
│   • model (string)            - Camry, F-150, etc                │
│   • year (int)                - Manufacturing year               │
│   • fuel_type (enum)          - Petrol/Diesel/Electric/Hybrid    │
│   • odometer_reading (int)    - Current mileage                  │
│   • insurance_expiry (date)   - Insurance end date               │
│   • fitness_expiry (date)     - Fitness certificate expiry       │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                 FACILITIES EQUIPMENT (facilities)                │
├─────────────────────────────────────────────────────────────────┤
│   • asset_id (FK)             - Links to canonical asset         │
│   • equipment_type (string)   - HVAC, Generator, Elevator        │
│   • capacity (string)         - Capacity specification           │
│   • power_rating (string)     - Power consumption/output         │
│   • installation_date (date)  - When installed                   │
│   • last_inspection (date)    - Last inspection date             │
│   • next_inspection (date)    - Next scheduled inspection        │
│   • inspection_interval (int) - Days between inspections         │
│   • amc_vendor (string)       - Maintenance contract vendor      │
│   • amc_expiry (date)         - AMC expiration                   │
└─────────────────────────────────────────────────────────────────┘
```

### 4.3 Flexible Attributes (JSONB)

For long-tail or customer-specific attributes:

```sql
-- asset_attributes table
CREATE TABLE asset_attributes (
    asset_id UUID PRIMARY KEY REFERENCES assets(id),
    attributes JSONB NOT NULL DEFAULT '{}',
    schema_version VARCHAR(20),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Example JSONB content:
{
    "custom_field_1": "value",
    "inspection_notes": "Passed annual review",
    "vendor_specific": {
        "contract_id": "CNT-2024-001",
        "support_tier": "Gold"
    }
}

-- Query with GIN index:
CREATE INDEX idx_asset_attrs_gin ON asset_attributes USING GIN (attributes);
SELECT * FROM asset_attributes WHERE attributes @> '{"support_tier": "Gold"}';
```

---

## 5. Lifespan Engine Design

### 5.1 Engine Overview

The Lifespan Engine is the core calculation service that:
1. **Calculates depreciation** (for accounting/tax purposes)
2. **Calculates Remaining Useful Life (RUL)** (for operational planning)
3. **Generates health scores** (for maintenance prioritization)
4. **Predicts End-of-Life dates** (for replacement planning)

```
┌─────────────────────────────────────────────────────────────────┐
│                      LIFESPAN ENGINE                             │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐      │
│  │   TRIGGER    │───►│   LOADER     │───►│  CALCULATOR  │      │
│  │              │    │              │    │              │      │
│  │ • Scheduled  │    │ • Paginated  │    │ • Deprec.    │      │
│  │ • On-demand  │    │ • Filtered   │    │ • RUL        │      │
│  │ • Event      │    │ • Chunked    │    │ • Health     │      │
│  └──────────────┘    └──────────────┘    └──────────────┘      │
│                                                 │                │
│                                                 ▼                │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐      │
│  │   EVENTS     │◄───│   WRITER     │◄───│   RULES      │      │
│  │              │    │              │    │   ENGINE     │      │
│  │ • Changed    │    │ • Snapshots  │    │              │      │
│  │ • Alerts     │    │ • History    │    │ • Category   │      │
│  │ • Notify     │    │ • Audit      │    │ • Overrides  │      │
│  └──────────────┘    └──────────────┘    └──────────────┘      │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### 5.2 Depreciation Methods

Support multiple depreciation methods for accounting compliance:

#### 5.2.1 Straight-Line Depreciation
```
Annual Depreciation = (Cost - Salvage Value) / Useful Life

Example:
  Cost: ₹100,000
  Salvage: ₹10,000
  Life: 5 years
  Annual Depreciation = (100,000 - 10,000) / 5 = ₹18,000/year
```

#### 5.2.2 Written Down Value (Declining Balance)
```
Annual Depreciation = Book Value × Depreciation Rate

Example:
  Cost: ₹100,000
  Rate: 25%
  Year 1: 100,000 × 0.25 = ₹25,000 (Book Value: ₹75,000)
  Year 2: 75,000 × 0.25 = ₹18,750 (Book Value: ₹56,250)
  Year 3: 56,250 × 0.25 = ₹14,063 (Book Value: ₹42,187)
```

#### 5.2.3 Units of Production
```
Depreciation = ((Cost - Salvage) / Total Units) × Units Used

Example:
  Cost: ₹500,000
  Salvage: ₹50,000
  Total Expected Hours: 10,000
  Hours Used This Period: 500
  Depreciation = ((500,000 - 50,000) / 10,000) × 500 = ₹22,500
```

#### 5.2.4 Sum of Years Digits (SYD)
```
Depreciation = (Remaining Life / SYD) × (Cost - Salvage)
SYD = n(n+1)/2 where n = useful life

Example:
  Cost: ₹100,000, Salvage: ₹10,000, Life: 5 years
  SYD = 5(6)/2 = 15
  Year 1: (5/15) × 90,000 = ₹30,000
  Year 2: (4/15) × 90,000 = ₹24,000
  Year 3: (3/15) × 90,000 = ₹18,000
```

### 5.3 Remaining Useful Life (RUL) Calculation

For operational planning, calculate RUL based on multiple factors:

```
┌─────────────────────────────────────────────────────────────────┐
│                    RUL CALCULATION FACTORS                       │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  TIME-BASED                    USAGE-BASED                      │
│  ──────────                    ───────────                      │
│  • Age since commissioning     • Operating hours                │
│  • Expected useful life        • Mileage/odometer               │
│  • Warranty remaining          • Cycles/operations              │
│                                • Throughput                     │
│                                                                  │
│  CONDITION-BASED               CONTRACT-BASED                   │
│  ───────────────               ──────────────                   │
│  • Inspection scores           • Warranty end date              │
│  • Maintenance history         • AMC/support contract end       │
│  • Failure frequency           • Lease expiration               │
│  • Performance degradation     • Compliance certification       │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘

RUL Formula (Weighted):
═══════════════════════

RUL_days = MIN(
    time_based_rul × weight_time,
    usage_based_rul × weight_usage,
    condition_based_rul × weight_condition,
    contract_based_rul × weight_contract
)

Health Score (0-100):
════════════════════

health_score = (
    (remaining_life_pct × 0.4) +
    (condition_score × 0.3) +
    (maintenance_score × 0.2) +
    (performance_score × 0.1)
)
```

### 5.4 Rule Configuration

Rules are configurable per asset category:

```json
{
    "rule_set_id": "RS-2024-001",
    "rule_set_version": "1.0",
    "category_id": "CAT-IT-LAPTOP",
    "effective_from": "2024-01-01",
    "effective_to": null,
    
    "depreciation_rules": {
        "method": "straight_line",
        "useful_life_months": 48,
        "salvage_value_pct": 10,
        "books": [
            {
                "book_name": "corporate",
                "method": "straight_line",
                "useful_life_months": 48
            },
            {
                "book_name": "tax",
                "method": "wdv",
                "rate_pct": 40
            }
        ]
    },
    
    "rul_rules": {
        "primary_method": "time_based",
        "factors": {
            "time_based": {
                "weight": 0.5,
                "expected_life_months": 48
            },
            "usage_based": {
                "weight": 0.3,
                "metric": "none",
                "max_value": null
            },
            "condition_based": {
                "weight": 0.2,
                "inspection_interval_days": 365
            }
        }
    },
    
    "health_score_rules": {
        "age_weight": 0.4,
        "condition_weight": 0.3,
        "maintenance_weight": 0.2,
        "performance_weight": 0.1
    },
    
    "alerts": {
        "eol_warning_days": 180,
        "warranty_warning_days": 90,
        "health_critical_threshold": 30
    }
}
```

### 5.5 Engine Run Process

```
┌─────────────────────────────────────────────────────────────────┐
│                    ENGINE RUN PROCESS                            │
└─────────────────────────────────────────────────────────────────┘

1. CREATE ENGINE RUN RECORD
   ─────────────────────────
   engine_run = {
       id: "RUN-2024-001",
       org_id: "ORG-001",
       trigger_type: "scheduled|manual|event",
       started_at: timestamp,
       status: "running",
       rule_version: "1.0",
       filters: { category: "all", status: "active" }
   }

2. LOAD ASSETS (Paginated)
   ────────────────────────
   FOR each page of assets (1000 per batch):
       assets = SELECT * FROM assets 
                WHERE org_id = ? AND status = 'active'
                ORDER BY id
                LIMIT 1000 OFFSET ?

3. PROCESS EACH ASSET
   ───────────────────
   FOR each asset:
       a. Load rule set for asset.category_id
       b. Load previous snapshot (if exists)
       c. Calculate depreciation (all books)
       d. Calculate RUL
       e. Calculate health score
       f. Determine EOL date
       g. Create snapshot record
       h. Compare with previous → emit events if changed
       i. Check alert thresholds → create alerts

4. WRITE RESULTS
   ──────────────
   INSERT INTO depreciation_snapshots (...)
   INSERT INTO lifecycle_snapshots (...)
   INSERT INTO asset_events (...)
   INSERT INTO alerts (...)

5. UPDATE ENGINE RUN
   ──────────────────
   UPDATE engine_runs SET
       status = 'completed',
       completed_at = timestamp,
       assets_processed = count,
       errors = error_count

6. EMIT COMPLETION EVENT
   ──────────────────────
   PUBLISH engine_run_completed {
       run_id, assets_processed, 
       alerts_created, errors
   }
```

### 5.6 Auditability & Explainability

Every calculation must be traceable:

```sql
-- Depreciation Snapshot (stores calculation details)
CREATE TABLE depreciation_snapshots (
    id UUID PRIMARY KEY,
    asset_id UUID NOT NULL,
    engine_run_id UUID NOT NULL,
    book_name VARCHAR(50) NOT NULL,
    period_start DATE NOT NULL,
    period_end DATE NOT NULL,
    
    -- Inputs (stored for audit)
    input_cost DECIMAL(18,2),
    input_salvage DECIMAL(18,2),
    input_useful_life_months INT,
    input_method VARCHAR(50),
    input_rate DECIMAL(5,2),
    
    -- Outputs
    depreciation_amount DECIMAL(18,2),
    accumulated_depreciation DECIMAL(18,2),
    net_book_value DECIMAL(18,2),
    
    -- Traceability
    rule_set_id UUID,
    rule_set_version VARCHAR(20),
    calculation_trace JSONB,  -- Step-by-step calculation
    
    created_at TIMESTAMP DEFAULT NOW()
);

-- Lifecycle Snapshot
CREATE TABLE lifecycle_snapshots (
    id UUID PRIMARY KEY,
    asset_id UUID NOT NULL,
    engine_run_id UUID NOT NULL,
    snapshot_date DATE NOT NULL,
    
    -- Calculated values
    remaining_life_days INT,
    expected_eol_date DATE,
    health_score DECIMAL(5,2),
    confidence_score DECIMAL(5,2),
    
    -- Factor breakdown
    time_based_rul_days INT,
    usage_based_rul_days INT,
    condition_based_rul_days INT,
    contract_based_rul_days INT,
    
    -- Traceability
    rule_set_id UUID,
    rule_set_version VARCHAR(20),
    inputs_json JSONB,
    calculation_trace JSONB,
    
    created_at TIMESTAMP DEFAULT NOW()
);
```

---

## 6. Database Schema

### 6.1 Complete Schema Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                    DATABASE SCHEMA OVERVIEW                      │
└─────────────────────────────────────────────────────────────────┘

CORE TABLES                    DOMAIN EXTENSIONS
═══════════════                ═════════════════
organizations                  it_assets
├── locations                  vehicles
├── departments                facilities_equipment
└── users                      asset_attributes (JSONB)

assets ◄────────────────────── (1:1 extensions)
├── asset_categories
├── asset_sources
└── asset_external_refs

ENGINE & CALCULATION           AUDIT & HISTORY
════════════════════           ═══════════════
engine_runs                    asset_events
rule_sets                      audit_logs
depreciation_snapshots         asset_state_history
lifecycle_snapshots

INTEGRATION                    WORKFLOWS
═══════════════                ═════════
connectors                     workflow_definitions
sync_jobs                      workflow_instances
sync_logs                      approvals
outbox_messages                notifications
```

### 6.2 Core Tables DDL

```sql
-- Organizations (multi-company support)
CREATE TABLE organizations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    code VARCHAR(50) UNIQUE NOT NULL,
    parent_id UUID REFERENCES organizations(id),
    type VARCHAR(50), -- company, division, subsidiary
    settings JSONB DEFAULT '{}',
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Locations
CREATE TABLE locations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org_id UUID NOT NULL REFERENCES organizations(id),
    name VARCHAR(255) NOT NULL,
    code VARCHAR(50),
    address TEXT,
    city VARCHAR(100),
    state VARCHAR(100),
    country VARCHAR(100),
    postal_code VARCHAR(20),
    parent_id UUID REFERENCES locations(id),
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Asset Categories (hierarchical)
CREATE TABLE asset_categories (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org_id UUID REFERENCES organizations(id),
    name VARCHAR(255) NOT NULL,
    code VARCHAR(50),
    parent_id UUID REFERENCES asset_categories(id),
    asset_type VARCHAR(50), -- IT, Vehicle, Equipment, Facility
    default_useful_life_months INT,
    default_depreciation_method VARCHAR(50),
    default_salvage_pct DECIMAL(5,2),
    attributes_schema JSONB, -- JSON schema for custom attributes
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Main Assets Table
CREATE TABLE assets (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org_id UUID NOT NULL REFERENCES organizations(id),
    
    -- Identification
    asset_tag VARCHAR(100) NOT NULL,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    barcode VARCHAR(100),
    
    -- Classification
    category_id UUID NOT NULL REFERENCES asset_categories(id),
    status VARCHAR(50) DEFAULT 'active', -- active, maintenance, disposed, lost
    
    -- Financial
    purchase_cost DECIMAL(18,2),
    currency VARCHAR(3) DEFAULT 'INR',
    salvage_value DECIMAL(18,2),
    current_book_value DECIMAL(18,2),
    
    -- Lifecycle
    acquisition_date DATE,
    commissioning_date DATE,
    warranty_end_date DATE,
    expected_eol_date DATE,
    disposal_date DATE,
    useful_life_months INT,
    
    -- Location & Custody
    location_id UUID REFERENCES locations(id),
    department_id UUID REFERENCES departments(id),
    custodian_id UUID REFERENCES users(id),
    
    -- Source Tracking
    source_system VARCHAR(100),
    source_id VARCHAR(255),
    last_synced_at TIMESTAMP,
    sync_hash VARCHAR(64),
    
    -- Calculated (by engine)
    remaining_life_days INT,
    health_score DECIMAL(5,2),
    last_engine_run_id UUID,
    
    -- Audit
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    created_by UUID REFERENCES users(id),
    updated_by UUID REFERENCES users(id),
    
    -- Constraints
    UNIQUE(org_id, asset_tag),
    UNIQUE(source_system, source_id) WHERE source_system IS NOT NULL
);

-- Indexes for performance
CREATE INDEX idx_assets_org_status ON assets(org_id, status);
CREATE INDEX idx_assets_category ON assets(category_id);
CREATE INDEX idx_assets_location ON assets(location_id);
CREATE INDEX idx_assets_source ON assets(source_system, source_id);
CREATE INDEX idx_assets_eol ON assets(expected_eol_date) WHERE status = 'active';

-- External References (for deduplication)
CREATE TABLE asset_external_refs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    asset_id UUID NOT NULL REFERENCES assets(id) ON DELETE CASCADE,
    source_system VARCHAR(100) NOT NULL,
    external_id VARCHAR(255) NOT NULL,
    external_data JSONB,
    last_seen_at TIMESTAMP,
    sync_version INT DEFAULT 1,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    
    UNIQUE(source_system, external_id)
);
```

### 6.3 Engine Tables DDL

```sql
-- Rule Sets
CREATE TABLE rule_sets (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org_id UUID REFERENCES organizations(id),
    category_id UUID REFERENCES asset_categories(id),
    version VARCHAR(20) NOT NULL,
    name VARCHAR(255) NOT NULL,
    
    depreciation_rules JSONB NOT NULL,
    rul_rules JSONB NOT NULL,
    health_score_rules JSONB,
    alert_rules JSONB,
    
    effective_from DATE NOT NULL,
    effective_to DATE,
    is_active BOOLEAN DEFAULT true,
    
    created_at TIMESTAMP DEFAULT NOW(),
    created_by UUID REFERENCES users(id)
);

-- Engine Runs
CREATE TABLE engine_runs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org_id UUID NOT NULL REFERENCES organizations(id),
    
    trigger_type VARCHAR(50) NOT NULL, -- scheduled, manual, event
    triggered_by UUID REFERENCES users(id),
    
    status VARCHAR(50) DEFAULT 'pending', -- pending, running, completed, failed
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    
    -- Scope
    filters JSONB, -- category, location, status filters
    rule_version VARCHAR(20),
    
    -- Results
    total_assets INT DEFAULT 0,
    processed_count INT DEFAULT 0,
    error_count INT DEFAULT 0,
    alerts_created INT DEFAULT 0,
    
    error_details JSONB,
    
    created_at TIMESTAMP DEFAULT NOW()
);

-- Depreciation Snapshots
CREATE TABLE depreciation_snapshots (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    asset_id UUID NOT NULL REFERENCES assets(id),
    engine_run_id UUID NOT NULL REFERENCES engine_runs(id),
    book_name VARCHAR(50) NOT NULL DEFAULT 'corporate',
    
    period_start DATE NOT NULL,
    period_end DATE NOT NULL,
    
    -- Inputs
    input_cost DECIMAL(18,2),
    input_salvage DECIMAL(18,2),
    input_useful_life_months INT,
    input_method VARCHAR(50),
    input_rate DECIMAL(5,2),
    
    -- Outputs
    depreciation_amount DECIMAL(18,2),
    accumulated_depreciation DECIMAL(18,2),
    net_book_value DECIMAL(18,2),
    
    -- Traceability
    rule_set_id UUID REFERENCES rule_sets(id),
    rule_set_version VARCHAR(20),
    calculation_trace JSONB,
    
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_deprec_asset ON depreciation_snapshots(asset_id, period_end DESC);
CREATE INDEX idx_deprec_run ON depreciation_snapshots(engine_run_id);

-- Lifecycle Snapshots
CREATE TABLE lifecycle_snapshots (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    asset_id UUID NOT NULL REFERENCES assets(id),
    engine_run_id UUID NOT NULL REFERENCES engine_runs(id),
    snapshot_date DATE NOT NULL,
    
    -- Calculated
    remaining_life_days INT,
    expected_eol_date DATE,
    health_score DECIMAL(5,2),
    confidence_score DECIMAL(5,2),
    
    -- Factor breakdown
    time_based_rul_days INT,
    usage_based_rul_days INT,
    condition_based_rul_days INT,
    contract_based_rul_days INT,
    
    -- Traceability
    rule_set_id UUID REFERENCES rule_sets(id),
    rule_set_version VARCHAR(20),
    inputs_json JSONB,
    calculation_trace JSONB,
    
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_lifecycle_asset ON lifecycle_snapshots(asset_id, snapshot_date DESC);
```

### 6.4 Audit & History Tables

```sql
-- Asset Events (append-only audit trail)
CREATE TABLE asset_events (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    asset_id UUID NOT NULL REFERENCES assets(id),
    
    event_type VARCHAR(100) NOT NULL,
    -- Types: created, updated, transferred, disposed, 
    --        depreciation_calculated, eol_changed, alert_triggered
    
    actor_type VARCHAR(50), -- user, system, integration
    actor_id UUID,
    source_system VARCHAR(100),
    
    occurred_at TIMESTAMP NOT NULL DEFAULT NOW(),
    
    -- Event data
    previous_state JSONB,
    new_state JSONB,
    changes JSONB, -- diff of what changed
    metadata JSONB,
    
    created_at TIMESTAMP DEFAULT NOW()
) PARTITION BY RANGE (occurred_at);

-- Create partitions (monthly)
CREATE TABLE asset_events_2024_01 PARTITION OF asset_events
    FOR VALUES FROM ('2024-01-01') TO ('2024-02-01');
-- ... create more partitions as needed

CREATE INDEX idx_events_asset ON asset_events(asset_id, occurred_at DESC);
CREATE INDEX idx_events_type ON asset_events(event_type, occurred_at DESC);

-- General Audit Log
CREATE TABLE audit_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org_id UUID NOT NULL,
    
    entity_type VARCHAR(100) NOT NULL,
    entity_id UUID NOT NULL,
    action VARCHAR(50) NOT NULL, -- create, update, delete, approve, reject
    
    user_id UUID REFERENCES users(id),
    ip_address INET,
    user_agent TEXT,
    
    old_values JSONB,
    new_values JSONB,
    
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_audit_entity ON audit_logs(entity_type, entity_id);
CREATE INDEX idx_audit_user ON audit_logs(user_id, created_at DESC);
```

---

## 7. Integration Architecture

### 7.1 Connector Framework

```
┌─────────────────────────────────────────────────────────────────┐
│                    CONNECTOR ARCHITECTURE                        │
└─────────────────────────────────────────────────────────────────┘

                    ┌─────────────────────┐
                    │  CONNECTOR MANAGER  │
                    │  ─────────────────  │
                    │  • Registry         │
                    │  • Scheduling       │
                    │  • Monitoring       │
                    └──────────┬──────────┘
                               │
        ┌──────────────────────┼──────────────────────┐
        │                      │                      │
        ▼                      ▼                      ▼
┌───────────────┐    ┌───────────────┐    ┌───────────────┐
│ SAP Connector │    │ServiceNow Con.│    │  AD/LDAP Con. │
│ ───────────── │    │ ───────────── │    │ ───────────── │
│ • RFC/OData   │    │ • REST API    │    │ • LDAP Query  │
│ • BAPI calls  │    │ • Table API   │    │ • Computer    │
│ • Asset class │    │ • CMDB        │    │   objects     │
└───────────────┘    └───────────────┘    └───────────────┘
        │                      │                      │
        └──────────────────────┼──────────────────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │    NORMALIZER       │
                    │  ─────────────────  │
                    │  • Field mapping    │
                    │  • Type conversion  │
                    │  • Validation       │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │   DEDUPLICATOR      │
                    │  ─────────────────  │
                    │  • External ID      │
                    │  • Serial match     │
                    │  • Fuzzy match      │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │     UPSERTER        │
                    │  ─────────────────  │
                    │  • Idempotent       │
                    │  • Conflict resolve │
                    │  • Event emit       │
                    └─────────────────────┘
```

### 7.2 Connector Interface

```python
# Abstract Connector Interface
class BaseConnector:
    """
    All connectors must implement this interface
    """
    
    def __init__(self, config: ConnectorConfig):
        self.config = config
        self.credentials = self._load_credentials()
    
    # Required methods
    def test_connection(self) -> bool:
        """Test if connection to source system works"""
        raise NotImplementedError
    
    def discover(self) -> List[RawAsset]:
        """Full discovery - get all assets from source"""
        raise NotImplementedError
    
    def extract_changes(self, since: datetime) -> List[RawAsset]:
        """Incremental - get assets changed since timestamp"""
        raise NotImplementedError
    
    def get_asset(self, external_id: str) -> RawAsset:
        """Get single asset by external ID"""
        raise NotImplementedError
    
    def write_back(self, asset: Asset, changes: dict) -> bool:
        """Push changes back to source system"""
        raise NotImplementedError
    
    # Mapping configuration
    def get_field_mapping(self) -> dict:
        """Return field mapping from source to canonical"""
        raise NotImplementedError


# Example: SAP Connector
class SAPConnector(BaseConnector):
    
    def discover(self) -> List[RawAsset]:
        # Connect via RFC/OData
        # Call BAPI_ASSET_GETLIST or similar
        # Return raw asset data
        pass
    
    def get_field_mapping(self) -> dict:
        return {
            "ANLN1": "asset_tag",
            "TXT50": "name",
            "ANLKL": "category_code",
            "AKTIV": "commissioning_date",
            "NDJAR": "useful_life_years",
            "KANSW": "purchase_cost",
            # ... more mappings
        }
    
    def write_back(self, asset: Asset, changes: dict) -> bool:
        # Call BAPI_ASSET_CHANGE
        # Update specific fields
        pass
```

### 7.3 Write-Back with Outbox Pattern

```
┌─────────────────────────────────────────────────────────────────┐
│                    OUTBOX PATTERN FLOW                           │
└─────────────────────────────────────────────────────────────────┘

1. CHANGE OCCURS
   ─────────────
   User updates asset OR Engine calculates new values
   
2. WRITE TO OUTBOX (in same transaction)
   ─────────────────────────────────────
   BEGIN TRANSACTION;
     UPDATE assets SET current_book_value = 75000 WHERE id = ?;
     INSERT INTO outbox_messages (
       id, target_system, message_type, payload, status
     ) VALUES (
       uuid, 'SAP', 'asset_update', 
       '{"asset_tag": "A-001", "book_value": 75000}',
       'pending'
     );
   COMMIT;

3. OUTBOX WORKER PROCESSES
   ────────────────────────
   Worker polls outbox_messages WHERE status = 'pending'
   
   FOR each message:
     a. Load connector for target_system
     b. Transform payload to target format
     c. Call connector.write_back()
     d. On success: UPDATE status = 'delivered'
     e. On failure: INCREMENT retries, SET next_attempt
     f. After max retries: SET status = 'failed', alert

4. OUTBOX TABLE SCHEMA
   ────────────────────
   CREATE TABLE outbox_messages (
       id UUID PRIMARY KEY,
       target_system VARCHAR(100) NOT NULL,
       message_type VARCHAR(100) NOT NULL,
       payload JSONB NOT NULL,
       
       status VARCHAR(50) DEFAULT 'pending',
       -- pending, processing, delivered, failed
       
       retries INT DEFAULT 0,
       max_retries INT DEFAULT 3,
       next_attempt_at TIMESTAMP,
       last_error TEXT,
       
       created_at TIMESTAMP DEFAULT NOW(),
       processed_at TIMESTAMP,
       delivered_at TIMESTAMP
   );
```

### 7.4 Sync Job Management

```sql
-- Connectors Registry
CREATE TABLE connectors (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    org_id UUID NOT NULL REFERENCES organizations(id),
    
    name VARCHAR(255) NOT NULL,
    connector_type VARCHAR(100) NOT NULL, -- sap, servicenow, ad, custom
    
    config JSONB NOT NULL, -- connection settings (encrypted)
    field_mapping JSONB NOT NULL,
    
    sync_mode VARCHAR(50) DEFAULT 'incremental', -- full, incremental
    sync_schedule VARCHAR(100), -- cron expression
    
    is_active BOOLEAN DEFAULT true,
    last_sync_at TIMESTAMP,
    last_sync_status VARCHAR(50),
    
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Sync Jobs
CREATE TABLE sync_jobs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    connector_id UUID NOT NULL REFERENCES connectors(id),
    
    job_type VARCHAR(50) NOT NULL, -- full_sync, incremental, single_asset
    status VARCHAR(50) DEFAULT 'pending',
    
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    
    -- Progress
    total_records INT,
    processed_count INT DEFAULT 0,
    created_count INT DEFAULT 0,
    updated_count INT DEFAULT 0,
    error_count INT DEFAULT 0,
    
    -- Cursor for incremental
    sync_cursor JSONB, -- timestamp, token, etc.
    
    error_details JSONB,
    
    created_at TIMESTAMP DEFAULT NOW()
);

-- Sync Logs (detailed per-record)
CREATE TABLE sync_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    sync_job_id UUID NOT NULL REFERENCES sync_jobs(id),
    
    external_id VARCHAR(255),
    asset_id UUID REFERENCES assets(id),
    
    action VARCHAR(50), -- created, updated, skipped, error
    details JSONB,
    error_message TEXT,
    
    created_at TIMESTAMP DEFAULT NOW()
);
```

---

## 8. Technology Stack Recommendations

### 8.1 Recommended Stack (Self-Hosted)

```
┌─────────────────────────────────────────────────────────────────┐
│                    RECOMMENDED TECHNOLOGY STACK                  │
└─────────────────────────────────────────────────────────────────┘

LAYER              TECHNOLOGY           RATIONALE
═════              ══════════           ═════════

FRONTEND           React + TypeScript   Modern, large ecosystem
                   Tailwind CSS         Rapid UI development
                   shadcn/ui            Pre-built components
                   TanStack Query       Data fetching & caching

API GATEWAY        FastAPI (Python)     High performance, async
                   OR                   Auto-generated docs
                   Django REST          Mature, batteries-included

BACKEND SERVICES   Python 3.11+         Readable, maintainable
                   Pydantic             Data validation
                   SQLAlchemy           ORM with raw SQL support
                   Celery               Async task queue

DATABASE           PostgreSQL 15+       JSONB, partitioning, mature
                   TimescaleDB          (Optional) Time-series for metrics

CACHE/QUEUE        Redis                Caching + Celery broker
                   OR RabbitMQ          Enterprise message queue

SEARCH             OpenSearch           (Optional) Full-text search
                   OR PostgreSQL FTS    Built-in for simpler needs

FILE STORAGE       MinIO                S3-compatible, self-hosted
                   OR Local FS          For smaller deployments

CONTAINERIZATION   Docker               Consistent deployment
                   Docker Compose       Development environment
                   Kubernetes           (Optional) Enterprise scale

MONITORING         Prometheus           Metrics collection
                   Grafana              Dashboards
                   Sentry               Error tracking
```

### 8.2 Alternative: ERPNext-Based Approach

If you want to leverage existing open-source:

```
┌─────────────────────────────────────────────────────────────────┐
│                    ERPNEXT-BASED APPROACH                        │
└─────────────────────────────────────────────────────────────────┘

CORE SYSTEM        ERPNext              Built-in fixed asset module
                                        Depreciation, procurement
                                        Multi-company support

CUSTOM ENGINE      Frappe App           Build as ERPNext app
                   (Python)             Access ERPNext data
                                        Custom doctypes for rules

INTEGRATIONS       Frappe Integrations  ERPNext has some built-in
                   + Custom connectors  Build additional as needed

PROS:
  • Fixed asset accounting out-of-box
  • Procurement, inventory integration
  • Multi-company, multi-currency
  • Active community

CONS:
  • Learning curve (Frappe framework)
  • Opinionated architecture
  • May need significant customization
  • Upgrade path can be complex
```

### 8.3 Comparison Matrix

| Aspect | Custom Build | ERPNext-Based |
|--------|--------------|---------------|
| **Time to MVP** | 3-4 months | 1-2 months |
| **Flexibility** | Full control | Framework constraints |
| **Accounting** | Build from scratch | Built-in |
| **Maintenance** | Your team | Community + your team |
| **Scale** | Design for scale | Proven at scale |
| **Integrations** | Build all | Some built-in |
| **Learning Curve** | Standard Python | Frappe framework |

**Recommendation:** 
- If **accounting/depreciation is critical** → Start with ERPNext, build Engine as external service
- If **IT assets + custom workflows** → Custom build with FastAPI
- If **need both equally** → Custom build for maximum flexibility

---

## 9. Implementation Roadmap

### 9.1 Phase 1: Foundation (Months 1-2)

```
┌─────────────────────────────────────────────────────────────────┐
│                    PHASE 1: FOUNDATION                           │
│                    MVP - Core Asset Register                     │
└─────────────────────────────────────────────────────────────────┘

DELIVERABLES:
─────────────
□ Database schema (core tables)
□ Asset CRUD API
□ Basic UI (asset list, detail, create/edit)
□ Category management
□ Location management
□ User authentication & RBAC
□ Basic search & filtering
□ CSV import/export

TECH SETUP:
───────────
□ Project scaffolding (FastAPI + React)
□ Database setup (PostgreSQL)
□ Docker development environment
□ CI/CD pipeline
□ Basic monitoring

SUCCESS CRITERIA:
─────────────────
✓ Can create, view, update assets
✓ Can categorize and locate assets
✓ Can import 10,000 assets via CSV
✓ Role-based access working
```

### 9.2 Phase 2: Lifespan Engine (Months 3-4)

```
┌─────────────────────────────────────────────────────────────────┐
│                    PHASE 2: LIFESPAN ENGINE                      │
│                    Core Calculation Capability                   │
└─────────────────────────────────────────────────────────────────┘

DELIVERABLES:
─────────────
□ Rule set configuration UI
□ Depreciation calculation (3 methods)
□ RUL calculation (time-based)
□ Health score calculation
□ Engine run management
□ Snapshot storage & history
□ Calculation audit trail
□ Basic alerts (EOL warning)

ENGINE FEATURES:
────────────────
□ Scheduled runs (cron)
□ Manual trigger
□ Paginated processing
□ Progress tracking
□ Error handling & retry

SUCCESS CRITERIA:
─────────────────
✓ Can configure rules per category
✓ Engine processes 100,000 assets in < 1 hour
✓ Can view calculation history
✓ Alerts generated for EOL
```

### 9.3 Phase 3: Integrations (Months 5-6)

```
┌─────────────────────────────────────────────────────────────────┐
│                    PHASE 3: INTEGRATIONS                         │
│                    Connect to Source Systems                     │
└─────────────────────────────────────────────────────────────────┘

DELIVERABLES:
─────────────
□ Connector framework
□ 2-3 connectors (based on customer needs)
  □ SAP connector (if needed)
  □ ServiceNow connector (if needed)
  □ AD/LDAP connector (if needed)
  □ Generic REST connector
□ Field mapping configuration
□ Sync job management
□ Deduplication logic
□ Write-back (outbox pattern)
□ Sync monitoring dashboard

SUCCESS CRITERIA:
─────────────────
✓ Can pull assets from 2+ source systems
✓ Incremental sync working
✓ Write-back updates source system
✓ No duplicate assets created
```

### 9.4 Phase 4: Enterprise Features (Months 7-9)

```
┌─────────────────────────────────────────────────────────────────┐
│                    PHASE 4: ENTERPRISE                           │
│                    Scale & Compliance                            │
└─────────────────────────────────────────────────────────────────┘

DELIVERABLES:
─────────────
□ Multi-company support
□ Advanced RBAC (field-level)
□ Approval workflows
□ Advanced reporting
□ Dashboard analytics
□ Bulk operations
□ Document management
□ Mobile-friendly UI
□ Barcode/QR scanning
□ Performance optimization
□ High availability setup

COMPLIANCE:
───────────
□ Complete audit trail
□ Data retention policies
□ Export for auditors
□ SOX-ready reports

SUCCESS CRITERIA:
─────────────────
✓ Handles 1M+ assets
✓ Sub-second response times
✓ Audit-ready reports
✓ 99.9% uptime
```

### 9.5 Timeline Summary

```
Month 1-2:  ████████████████████  Foundation (MVP)
Month 3-4:  ████████████████████  Lifespan Engine
Month 5-6:  ████████████████████  Integrations
Month 7-9:  ██████████████████████████████  Enterprise Features

Total: 9 months to enterprise-ready
MVP: 2 months
```

---

## 10. Non-Functional Requirements

### 10.1 Performance

| Metric | Target |
|--------|--------|
| API Response Time | < 200ms (p95) |
| Asset Search | < 500ms for 1M assets |
| Engine Processing | 100K assets/hour |
| Concurrent Users | 500+ |
| Database Size | 10M+ assets |

### 10.2 Security

- **Authentication**: JWT tokens, session management
- **Authorization**: Role-based + attribute-based access control
- **Data**: Encryption at rest (AES-256), in transit (TLS 1.3)
- **Audit**: Complete audit trail, tamper-evident logs
- **Secrets**: Vault for credentials, no plaintext storage

### 10.3 Availability

- **Uptime Target**: 99.9% (8.76 hours downtime/year)
- **Backup**: Daily full, hourly incremental
- **Recovery**: RPO < 1 hour, RTO < 4 hours
- **Failover**: Active-passive database replication

### 10.4 Scalability

- **Horizontal**: Stateless API servers behind load balancer
- **Database**: Read replicas for reporting, partitioning for history
- **Queue**: Distributed workers for engine processing
- **Storage**: Object storage for documents (MinIO/S3)

---

## Appendix A: Glossary

| Term | Definition |
|------|------------|
| **RUL** | Remaining Useful Life - estimated time until asset needs replacement |
| **EOL** | End of Life - date when asset should be disposed/replaced |
| **NBV** | Net Book Value - cost minus accumulated depreciation |
| **WDV** | Written Down Value - declining balance depreciation method |
| **CMDB** | Configuration Management Database - IT asset repository |
| **Outbox Pattern** | Reliable messaging pattern using database table as queue |
| **Idempotent** | Operation that produces same result if executed multiple times |

---

## Appendix B: Decision Log

| Decision | Options Considered | Choice | Rationale |
|----------|-------------------|--------|-----------|
| Database | PostgreSQL, MySQL, MongoDB | PostgreSQL | JSONB support, partitioning, mature |
| Backend | FastAPI, Django, Node.js | FastAPI | Performance, async, auto-docs |
| Frontend | React, Vue, Angular | React | Ecosystem, hiring, components |
| Queue | Redis, RabbitMQ, Kafka | Redis | Simplicity, Celery integration |
| Architecture | Monolith, Microservices | Modular Monolith | Balance of simplicity and separation |

---

*Document Version: 1.0*  
*Last Updated: December 2024*  
*Author: System Design Team*
