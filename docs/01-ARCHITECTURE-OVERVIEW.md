# Architecture Overview

## System Architecture

The Enterprise Asset Management System (EAMS) is built using a modern three-tier architecture designed for scalability, maintainability, and ease of deployment.

```
┌─────────────────────────────────────────────────────────────────┐
│                        PRESENTATION LAYER                        │
├─────────────────────────────┬───────────────────────────────────┤
│      Admin Portal           │         Dashboard                  │
│   (React + TypeScript)      │    (React + TypeScript)           │
│   - Asset CRUD              │    - Read-only views              │
│   - Maintenance Mgmt        │    - Health overview              │
│   - Work Orders             │    - Engine results               │
│   - Contracts/Warranties    │    - Asset inventory              │
│   - Alerts Management       │                                   │
└─────────────────────────────┴───────────────────────────────────┘
                                    │
                                    │ REST API (JSON)
                                    ▼
┌─────────────────────────────────────────────────────────────────┐
│                        APPLICATION LAYER                         │
│                     FastAPI Backend (Python)                     │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────┐  │
│  │   Assets    │  │ Maintenance │  │    Lifespan Engine      │  │
│  │   Router    │  │   Router    │  │  ┌─────────────────┐    │  │
│  │             │  │             │  │  │  Depreciation   │    │  │
│  │ - CRUD      │  │ - Schedules │  │  │  Calculator     │    │  │
│  │ - Search    │  │ - Work Ords │  │  ├─────────────────┤    │  │
│  │ - Filter    │  │ - Service   │  │  │  RUL Calculator │    │  │
│  │             │  │ - Contracts │  │  ├─────────────────┤    │  │
│  │             │  │ - Alerts    │  │  │  Health Score   │    │  │
│  └─────────────┘  └─────────────┘  │  │  Calculator     │    │  │
│                                    │  └─────────────────┘    │  │
│                                    └─────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────┐
│                          DATA LAYER                              │
│                    In-Memory Store (PoC)                         │
│              (Production: PostgreSQL recommended)                │
├─────────────────────────────────────────────────────────────────┤
│  Assets │ Categories │ Work Orders │ Service Records │ Contracts │
└─────────────────────────────────────────────────────────────────┘
```

## Technology Stack

### Backend
- **Framework**: FastAPI (Python 3.12)
- **Data Store**: In-memory dictionary (PoC) / PostgreSQL (Production)
- **API Documentation**: Auto-generated OpenAPI/Swagger
- **Package Manager**: Poetry

### Frontend (Both Apps)
- **Framework**: React 18 with TypeScript
- **Build Tool**: Vite
- **Styling**: Tailwind CSS
- **UI Components**: shadcn/ui
- **Icons**: Lucide React
- **Charts**: Recharts (Dashboard)

## Directory Structure

```
asset-management-system-design/
├── eams-backend/                 # FastAPI Backend
│   ├── app/
│   │   ├── main.py              # Application entry point
│   │   ├── db/
│   │   │   └── store.py         # In-memory data store
│   │   ├── routers/
│   │   │   ├── assets.py        # Asset CRUD endpoints
│   │   │   ├── engine.py        # Lifespan engine endpoints
│   │   │   └── maintenance.py   # Maintenance endpoints
│   │   ├── schemas/
│   │   │   ├── asset.py         # Asset data models
│   │   │   ├── engine.py        # Engine result models
│   │   │   └── maintenance.py   # Maintenance models
│   │   └── services/
│   │       ├── depreciation.py  # Depreciation calculations
│   │       ├── rul.py           # RUL calculations
│   │       ├── health_score.py  # Health score calculations
│   │       └── engine.py        # Engine orchestration
│   └── pyproject.toml           # Python dependencies
│
├── eams-frontend/               # Dashboard (Read-only)
│   ├── src/
│   │   ├── App.tsx             # Main application
│   │   └── components/         # UI components
│   └── package.json
│
├── eams-admin/                  # Admin Portal (Full CRUD)
│   ├── src/
│   │   ├── App.tsx             # Main application (8 tabs)
│   │   └── components/         # UI components
│   └── package.json
│
├── docs/                        # Documentation
│   ├── 01-ARCHITECTURE-OVERVIEW.md
│   ├── 02-LIFESPAN-ENGINE.md
│   ├── 03-API-REFERENCE.md
│   ├── 04-DATA-MODELS.md
│   ├── 05-MAINTENANCE-SYSTEM.md
│   └── 06-GETTING-STARTED.md
│
├── SYSTEM_DESIGN.md             # Original system design document
└── progress.md                  # Development progress tracker
```

## Key Design Decisions

### 1. Separation of Concerns
- **Admin Portal**: Full CRUD operations for asset managers
- **Dashboard**: Read-only views for stakeholders
- **Backend**: Business logic and data management

### 2. Modular Engine Design
The Lifespan Engine is split into three independent calculators:
- **Depreciation**: Calculates asset value over time
- **RUL (Remaining Useful Life)**: Estimates time until replacement
- **Health Score**: Combines multiple factors into a single metric

### 3. In-Memory Store for PoC
- Fast development and testing
- No database setup required
- Easy to replace with PostgreSQL for production

### 4. RESTful API Design
- Standard HTTP methods (GET, POST, PATCH, DELETE)
- JSON request/response format
- Auto-generated OpenAPI documentation

## Data Flow

### Engine Run Flow
```
1. User clicks "Run Engine" in Admin Portal
                    │
                    ▼
2. POST /api/engine/run
                    │
                    ▼
3. Engine Service orchestrates calculations:
   ├── For each asset:
   │   ├── Calculate depreciation (4 methods)
   │   ├── Calculate RUL (weighted factors)
   │   └── Calculate health score
   │
   └── Aggregate results and statistics
                    │
                    ▼
4. Update asset records with calculated values
                    │
                    ▼
5. Return EngineRunResult with summary
```

### Maintenance Alert Flow
```
1. System checks all assets for:
   ├── Critical health scores (< 30%)
   ├── Impairments (damaged, corrupted, etc.)
   ├── Overdue maintenance
   └── Expired warranties/contracts
                    │
                    ▼
2. GET /api/maintenance/alerts
                    │
                    ▼
3. Returns list of alerts with:
   ├── Alert type
   ├── Severity level
   ├── Asset information
   └── Descriptive message
```

## Security Considerations (Production)

For production deployment, implement:
1. **Authentication**: JWT tokens or OAuth2
2. **Authorization**: Role-based access control (RBAC)
3. **HTTPS**: TLS encryption for all traffic
4. **Input Validation**: Already implemented via Pydantic
5. **Rate Limiting**: Prevent API abuse
6. **Audit Logging**: Track all changes

## Scalability Path

### Horizontal Scaling
- Stateless backend allows multiple instances
- Load balancer distributes requests
- Shared database (PostgreSQL)

### Vertical Scaling
- Increase server resources as needed
- Optimize database queries with indexes
- Cache frequently accessed data (Redis)

### Data Partitioning
- Partition by company/tenant for multi-tenancy
- Archive historical data to separate tables
- Use read replicas for reporting queries
