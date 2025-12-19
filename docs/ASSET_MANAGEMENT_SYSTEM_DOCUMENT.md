# Asset Management System - Development Document

## Project Overview

Building an enterprise-grade, open-source Asset Management System with:
1. **Lifespan Engine** - Calculates depreciation, RUL, health scores
2. **Integration Layer** - Pulls from and updates source systems
3. **Self-hosted** - Runs on customer's own servers
4. **Scalable** - From small companies to enterprise (millions of assets)

## User Requirements

| Requirement | Details |
|-------------|---------|
| Asset Types | Everything a company owns (IT, vehicles, equipment, facilities) |
| Accounting | Both depreciation (tax/books) AND operational lifecycle |
| Engine | Periodic recalculation (6 months) + on-demand + discovery |
| Deployment | Self-hosted, private installation, no third-party APIs |
| Write-back | Must update source systems |
| Scale | Small to enterprise (IBM, L&T scale) |

## Development Log

### Session 1: December 19, 2024

#### 14:00 - Initial Discussion
- User wants to build asset management system for companies
- Clarified requirements through Q&A
- Determined need for both accounting and operational tracking

#### 14:04 - System Design Document
- Created comprehensive SYSTEM_DESIGN.md (68KB)
- Covers all aspects: architecture, database, engine, integrations
- Includes 9-month implementation roadmap

#### 14:05 - Starting Implementation
User requested:
1. Proof-of-concept Lifespan Engine
2. Detailed API specifications
3. Starter project with recommended stack

## Technical Decisions

### Stack Selection
| Component | Technology | Rationale |
|-----------|------------|-----------|
| Backend | FastAPI (Python) | High performance, async, auto-docs |
| Frontend | React + TypeScript | Modern, large ecosystem |
| Database | PostgreSQL | JSONB, partitioning, mature |
| Queue | Redis + Celery | Simple, reliable task processing |
| Styling | Tailwind CSS | Rapid UI development |

### Architecture Decisions
1. **Modular Monolith** - Balance of simplicity and separation
2. **Separate Engine Service** - Can be deployed independently
3. **Outbox Pattern** - Reliable write-back to source systems
4. **JSONB for Flexibility** - Handle varying asset attributes

## Implementation Progress

### Phase 1: System Design
- [x] High-level architecture
- [x] Asset domain model
- [x] Lifespan engine design
- [x] Database schema
- [x] Integration architecture
- [x] Technology recommendations
- [x] Implementation roadmap

### Phase 2: Lifespan Engine PoC
- [ ] FastAPI project setup
- [ ] Depreciation calculation models
- [ ] RUL calculation logic
- [ ] Health score calculation
- [ ] Engine run management
- [ ] API endpoints

### Phase 3: API Specifications
- [ ] OpenAPI/Swagger documentation
- [ ] Endpoint definitions
- [ ] Request/response schemas
- [ ] Authentication specs

### Phase 4: Frontend
- [ ] React project setup
- [ ] Asset list view
- [ ] Asset detail view
- [ ] Engine dashboard
- [ ] Calculation history

## Files Created

| File | Purpose |
|------|---------|
| `SYSTEM_DESIGN.md` | Comprehensive system design document |
| `progress.md` | Visual progress tracker |
| `docs/ASSET_MANAGEMENT_SYSTEM_DOCUMENT.md` | This development document |

## API Endpoints (Planned)

### Assets
- `GET /api/assets` - List assets with filtering
- `POST /api/assets` - Create asset
- `GET /api/assets/{id}` - Get asset details
- `PUT /api/assets/{id}` - Update asset
- `DELETE /api/assets/{id}` - Delete asset

### Categories
- `GET /api/categories` - List categories
- `POST /api/categories` - Create category
- `GET /api/categories/{id}` - Get category with rules

### Engine
- `POST /api/engine/run` - Trigger engine run
- `GET /api/engine/runs` - List engine runs
- `GET /api/engine/runs/{id}` - Get run details
- `GET /api/engine/runs/{id}/results` - Get run results

### Calculations
- `POST /api/calculate/depreciation` - Calculate depreciation for asset
- `POST /api/calculate/rul` - Calculate RUL for asset
- `POST /api/calculate/health` - Calculate health score

### Rules
- `GET /api/rules` - List rule sets
- `POST /api/rules` - Create rule set
- `GET /api/rules/{id}` - Get rule set details

## Notes & Learnings

*To be updated as development progresses*
