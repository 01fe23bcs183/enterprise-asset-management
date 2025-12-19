# Enterprise Asset Management System (EAMS)

A comprehensive, full-featured asset management system for companies of all sizes. Track everything your company owns - from laptops to vehicles to HVAC systems - with complete lifecycle management, maintenance tracking, and financial calculations.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.12+-green.svg)
![React](https://img.shields.io/badge/react-18+-blue.svg)
![FastAPI](https://img.shields.io/badge/fastapi-0.115+-green.svg)

## Features

### Asset Lifecycle Management
- **12 lifecycle states**: pending, active, in_service, under_repair, standby, retired, disposed, expired, damaged, corrupted, lost, stolen
- **6 condition levels**: excellent, good, fair, poor, critical, non_functional
- **Impairment tracking**: damaged, corrupted, lost, stolen, obsolete, write_off

### Lifespan Engine
- **4 depreciation methods**: Straight-line, Written Down Value (WDV), Units of Production, Sum of Years' Digits
- **RUL calculation**: Weighted factors (time, usage, condition, contract) with confidence scoring
- **Health scoring**: 0-100% score combining age, condition, maintenance, and performance factors

### Maintenance Management
- **Work orders**: Create, assign, track, and complete maintenance tasks
- **Service history**: Complete record of all maintenance with condition before/after tracking
- **Contracts & warranties**: Track warranties, AMCs, and service contracts with expiry alerts

### Alerts System
- Critical health alerts (score < 30%)
- Service overdue notifications
- Warranty/contract expiry warnings
- Impairment alerts
- End-of-life approaching alerts

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        PRESENTATION LAYER                        │
├─────────────────────────────┬───────────────────────────────────┤
│      Admin Portal           │         Dashboard                  │
│   (React + TypeScript)      │    (React + TypeScript)           │
│   Full CRUD + Maintenance   │    Read-only views                │
└─────────────────────────────┴───────────────────────────────────┘
                                    │
                                    │ REST API
                                    ▼
┌─────────────────────────────────────────────────────────────────┐
│                     FastAPI Backend (Python)                     │
│  Assets API │ Maintenance API │ Engine API │ Categories API     │
└─────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────┐
│                    In-Memory Store (PoC)                         │
│              (Production: PostgreSQL recommended)                │
└─────────────────────────────────────────────────────────────────┘
```

## Quick Start

### Prerequisites
- Python 3.12+
- Node.js 18+
- Poetry (Python package manager)

### 1. Clone the Repository
```bash
git clone https://github.com/YOUR_USERNAME/enterprise-asset-management.git
cd enterprise-asset-management
```

### 2. Start the Backend
```bash
cd eams-backend
poetry install
poetry run fastapi dev app/main.py --host 0.0.0.0 --port 8000
```

### 3. Start the Admin Portal
```bash
cd eams-admin
npm install
npm run dev -- --host 0.0.0.0 --port 5174
```

### 4. Start the Dashboard (Optional)
```bash
cd eams-frontend
npm install
npm run dev -- --host 0.0.0.0 --port 5173
```

### Access the Applications
- **Admin Portal**: http://localhost:5174
- **Dashboard**: http://localhost:5173
- **API Documentation**: http://localhost:8000/docs

## Demo Deployment

Try the live demo (sample data only):
- **Admin Portal**: https://assets-management-app-2qko28u0.devinapps.com
- **Dashboard**: https://assets-management-app-fw1b1hhm.devinapps.com
- **API Docs**: https://app-vcenhevb.fly.dev/docs

## Documentation

Comprehensive documentation is available in the `/docs` directory:

| Document | Description |
|----------|-------------|
| [Architecture Overview](docs/01-ARCHITECTURE-OVERVIEW.md) | System architecture and design decisions |
| [Lifespan Engine](docs/02-LIFESPAN-ENGINE.md) | Depreciation, RUL, and health score calculations |
| [API Reference](docs/03-API-REFERENCE.md) | Complete API endpoint documentation |
| [Data Models](docs/04-DATA-MODELS.md) | Schemas, enums, and database design |
| [Maintenance System](docs/05-MAINTENANCE-SYSTEM.md) | Work orders, service records, contracts |
| [Getting Started](docs/06-GETTING-STARTED.md) | Setup and deployment guide |

## Project Structure

```
enterprise-asset-management/
├── eams-backend/           # FastAPI Backend
│   ├── app/
│   │   ├── main.py        # Application entry point
│   │   ├── db/store.py    # In-memory data store
│   │   ├── routers/       # API endpoints
│   │   ├── schemas/       # Pydantic models
│   │   └── services/      # Business logic
│   └── pyproject.toml
│
├── eams-admin/            # Admin Portal (React)
│   ├── src/App.tsx       # Main application
│   └── package.json
│
├── eams-frontend/         # Dashboard (React)
│   ├── src/App.tsx       # Main application
│   └── package.json
│
├── docs/                  # Documentation
│   ├── 01-ARCHITECTURE-OVERVIEW.md
│   ├── 02-LIFESPAN-ENGINE.md
│   ├── 03-API-REFERENCE.md
│   ├── 04-DATA-MODELS.md
│   ├── 05-MAINTENANCE-SYSTEM.md
│   └── 06-GETTING-STARTED.md
│
├── SYSTEM_DESIGN.md       # Original system design
└── README.md              # This file
```

## API Endpoints

### Assets
```
GET    /api/assets          # List all assets
POST   /api/assets          # Create asset
GET    /api/assets/{id}     # Get asset
PATCH  /api/assets/{id}     # Update asset
DELETE /api/assets/{id}     # Delete asset
```

### Engine
```
POST   /api/engine/run      # Run lifespan calculations
GET    /api/engine/history  # Get calculation history
```

### Maintenance
```
GET    /api/maintenance/summary        # Get maintenance overview
GET    /api/maintenance/work-orders    # List work orders
POST   /api/maintenance/work-orders    # Create work order
POST   /api/maintenance/work-orders/{id}/complete  # Complete work order
GET    /api/maintenance/service-records # List service records
GET    /api/maintenance/contracts      # List contracts
GET    /api/maintenance/alerts         # Get all alerts
```

## Technology Stack

### Backend
- **FastAPI** - Modern Python web framework
- **Pydantic** - Data validation
- **Poetry** - Dependency management

### Frontend
- **React 18** - UI framework
- **TypeScript** - Type safety
- **Tailwind CSS** - Styling
- **shadcn/ui** - UI components
- **Vite** - Build tool

### Production (Recommended)
- **PostgreSQL** - Database
- **Redis** - Caching
- **Docker** - Containerization
- **nginx** - Reverse proxy

## Self-Hosting

This system is designed for **self-hosted deployment** on your own servers. No third-party APIs are used - all data stays within your infrastructure.

For production deployment:
1. Set up PostgreSQL database
2. Configure environment variables
3. Deploy with Docker or directly on servers
4. Set up nginx as reverse proxy
5. Configure SSL certificates

See [Getting Started Guide](docs/06-GETTING-STARTED.md) for detailed instructions.

## Sample Data

The PoC includes sample data for testing:
- 5 assets (laptops, server, vehicle, HVAC)
- 5 categories with default depreciation rules
- 2 work orders (open and completed)
- 3 service records
- 2 contracts (warranty and AMC)
- Multiple alerts

## Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

MIT License - see LICENSE file for details.

## Support

For questions or issues:
- Open a GitHub issue
- Check the documentation in `/docs`
- Review the API docs at `/docs` endpoint

---

Built with ❤️ for Jeevan's Company
