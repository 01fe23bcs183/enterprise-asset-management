# Getting Started Guide

This guide will help you set up and run the Enterprise Asset Management System locally.

---

## Prerequisites

### Required Software

| Software | Version | Purpose |
|----------|---------|---------|
| Python | 3.12+ | Backend runtime |
| Poetry | 1.7+ | Python dependency management |
| Node.js | 18+ | Frontend runtime |
| npm | 9+ | Frontend package management |
| Git | 2.0+ | Version control |

### Installation

**Python & Poetry** (Ubuntu/Debian):
```bash
# Install Python 3.12
sudo apt update
sudo apt install python3.12 python3.12-venv

# Install Poetry
curl -sSL https://install.python-poetry.org | python3 -
```

**Node.js** (Ubuntu/Debian):
```bash
# Install Node.js 18 LTS
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt install -y nodejs
```

---

## Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/enterprise-asset-management.git
cd enterprise-asset-management
```

### 2. Start the Backend

```bash
# Navigate to backend directory
cd eams-backend

# Install dependencies
poetry install

# Start the development server
poetry run fastapi dev app/main.py --host 0.0.0.0 --port 8000
```

The backend will be available at:
- **API**: http://localhost:8000
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### 3. Start the Dashboard (Read-only Frontend)

Open a new terminal:

```bash
# Navigate to dashboard directory
cd eams-frontend

# Install dependencies
npm install

# Start the development server
npm run dev -- --host 0.0.0.0 --port 5173
```

The dashboard will be available at: http://localhost:5173

### 4. Start the Admin Portal

Open another terminal:

```bash
# Navigate to admin portal directory
cd eams-admin

# Install dependencies
npm install

# Start the development server
npm run dev -- --host 0.0.0.0 --port 5174
```

The admin portal will be available at: http://localhost:5174

---

## Configuration

### Backend Configuration

The backend uses environment variables for configuration. Create a `.env` file in `eams-backend/`:

```env
# Server Configuration
HOST=0.0.0.0
PORT=8000
DEBUG=true

# Database (for production)
# DATABASE_URL=postgresql://user:password@localhost:5432/eams

# CORS Origins (comma-separated)
CORS_ORIGINS=http://localhost:5173,http://localhost:5174
```

### Frontend Configuration

Both frontends use `.env` files for configuration.

**Dashboard** (`eams-frontend/.env`):
```env
VITE_API_URL=http://localhost:8000
```

**Admin Portal** (`eams-admin/.env`):
```env
VITE_API_URL=http://localhost:8000
VITE_COMPANY_NAME=Jeevan's Company
```

---

## Sample Data

The system comes pre-loaded with sample data for testing:

### Assets (5 items)

| Asset Tag | Name | Category | Status |
|-----------|------|----------|--------|
| LAP-001 | Dell Latitude 5520 | IT Hardware | Active |
| LAP-002 | MacBook Pro 14 | IT Hardware | Active (Damaged) |
| SRV-001 | Dell PowerEdge R740 | IT Hardware | Active |
| VEH-001 | Toyota Innova Crysta | Vehicles | Active |
| HVAC-001 | Daikin Central AC Unit | Facilities | Active |

### Categories (5 items)

| Code | Name | Useful Life | Depreciation |
|------|------|-------------|--------------|
| IT-HW | IT Hardware | 48 months | Straight-line |
| VEH | Vehicles | 96 months | Units of Production |
| FURN | Furniture | 120 months | Straight-line |
| FAC | Facilities | 180 months | Straight-line |
| SW | Software | 36 months | Straight-line |

### Work Orders (2 items)

| ID | Asset | Type | Status |
|----|-------|------|--------|
| wo-001 | LAP-001 | Preventive | Open |
| wo-002 | VEH-001 | Corrective | Completed |

### Service Records (3 items)

Historical maintenance records for assets.

### Contracts (2 items)

| Asset | Type | Status |
|-------|------|--------|
| LAP-002 | AMC | Expired |
| SRV-001 | Extended Warranty | Active |

---

## Using the System

### Admin Portal Features

The Admin Portal has 8 tabs:

1. **Dashboard**: Overview with summary cards and asset health
2. **Assets**: Full CRUD - add, edit, delete assets
3. **Maintenance**: Work order management
4. **Service History**: View completed service records
5. **Contracts**: Warranty and contract tracking
6. **Alerts**: System-wide alerts and notifications
7. **Categories**: Asset category management
8. **Engine**: Run lifespan calculations

### Running the Lifespan Engine

1. Open the Admin Portal
2. Click "Run Engine" button in the header
3. Wait for calculations to complete
4. View results in the Engine tab

The engine calculates:
- **Depreciation**: Current book value for all assets
- **RUL**: Remaining useful life in days
- **Health Score**: 0-100% health rating

### Creating an Asset

1. Go to Assets tab
2. Click "Add New Asset" button
3. Fill in required fields:
   - Asset Tag (unique identifier)
   - Name
   - Category
   - Purchase Date
   - Purchase Cost
4. Click "Create Asset"

### Creating a Work Order

1. Go to Maintenance tab
2. Click "Create Work Order" button
3. Fill in:
   - Select Asset
   - Work Order Type
   - Priority
   - Title and Description
   - Due Date
4. Click "Create"

### Completing a Work Order

1. Find the work order in Maintenance tab
2. Click "Complete" button
3. Enter:
   - Actual hours worked
   - Labor and parts costs
   - Notes
   - Condition after service
4. Click "Complete Work Order"

---

## API Testing

### Using Swagger UI

1. Open http://localhost:8000/docs
2. Click on any endpoint to expand
3. Click "Try it out"
4. Fill in parameters
5. Click "Execute"

### Using cURL

**List all assets**:
```bash
curl http://localhost:8000/api/assets
```

**Get single asset**:
```bash
curl http://localhost:8000/api/assets/asset-001
```

**Create asset**:
```bash
curl -X POST http://localhost:8000/api/assets \
  -H "Content-Type: application/json" \
  -d '{
    "asset_tag": "LAP-003",
    "name": "HP EliteBook 840",
    "category_id": "cat-it-hardware",
    "purchase_date": "2025-01-15",
    "purchase_cost": "95000"
  }'
```

**Run engine**:
```bash
curl -X POST http://localhost:8000/api/engine/run
```

---

## Building for Production

### Backend

The backend is ready for production deployment. For production:

1. Set `DEBUG=false` in environment
2. Configure PostgreSQL database
3. Set up proper CORS origins
4. Use a production ASGI server (uvicorn with gunicorn)

```bash
# Production server
poetry run gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker
```

### Frontend

Build the frontends for production:

**Dashboard**:
```bash
cd eams-frontend
npm run build
# Output in dist/ directory
```

**Admin Portal**:
```bash
cd eams-admin
npm run build
# Output in dist/ directory
```

Serve the `dist/` directories with any static file server (nginx, Apache, etc.).

---

## Deployment Options

### Option 1: Docker (Recommended)

Create a `docker-compose.yml`:

```yaml
version: '3.8'

services:
  backend:
    build: ./eams-backend
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://postgres:password@db:5432/eams
    depends_on:
      - db

  dashboard:
    build: ./eams-frontend
    ports:
      - "5173:80"

  admin:
    build: ./eams-admin
    ports:
      - "5174:80"

  db:
    image: postgres:15
    environment:
      - POSTGRES_DB=eams
      - POSTGRES_PASSWORD=password
    volumes:
      - postgres_data:/var/lib/postgresql/data

volumes:
  postgres_data:
```

### Option 2: Self-Hosted (On-Premise)

For companies requiring full data control:

1. **Server Requirements**:
   - 2+ CPU cores
   - 4GB+ RAM
   - 50GB+ storage

2. **Install dependencies**:
   ```bash
   # Install Python, Node.js, PostgreSQL, nginx
   sudo apt install python3.12 nodejs postgresql nginx
   ```

3. **Set up PostgreSQL**:
   ```bash
   sudo -u postgres createdb eams
   sudo -u postgres createuser eams_user
   ```

4. **Deploy backend**:
   ```bash
   cd eams-backend
   poetry install --no-dev
   poetry run gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker
   ```

5. **Deploy frontends**:
   ```bash
   # Build and copy to nginx
   cd eams-frontend && npm run build
   sudo cp -r dist/* /var/www/dashboard/

   cd eams-admin && npm run build
   sudo cp -r dist/* /var/www/admin/
   ```

6. **Configure nginx**:
   ```nginx
   server {
       listen 80;
       server_name dashboard.yourcompany.com;
       root /var/www/dashboard;
       try_files $uri $uri/ /index.html;
   }

   server {
       listen 80;
       server_name admin.yourcompany.com;
       root /var/www/admin;
       try_files $uri $uri/ /index.html;
   }

   server {
       listen 80;
       server_name api.yourcompany.com;
       location / {
           proxy_pass http://localhost:8000;
       }
   }
   ```

---

## Troubleshooting

### Backend Issues

**Port already in use**:
```bash
# Find process using port 8000
lsof -i :8000
# Kill the process
kill -9 <PID>
```

**Poetry not found**:
```bash
# Add Poetry to PATH
export PATH="$HOME/.local/bin:$PATH"
```

**Module not found**:
```bash
# Reinstall dependencies
poetry install
```

### Frontend Issues

**npm install fails**:
```bash
# Clear npm cache
npm cache clean --force
rm -rf node_modules package-lock.json
npm install
```

**Vite build fails**:
```bash
# Check for TypeScript errors
npm run build 2>&1 | head -50
```

**API connection refused**:
- Ensure backend is running
- Check `.env` file has correct `VITE_API_URL`
- Check CORS configuration in backend

### Common Issues

**CORS errors**:
- Add frontend URL to backend CORS origins
- Ensure protocol matches (http vs https)

**Data not persisting**:
- The PoC uses in-memory storage
- Data resets when backend restarts
- For persistence, configure PostgreSQL

---

## Next Steps

After getting the system running:

1. **Explore the API**: Use Swagger UI to understand all endpoints
2. **Add your assets**: Create assets for your company
3. **Run the engine**: Calculate depreciation and health scores
4. **Set up maintenance**: Create work orders and track service
5. **Monitor alerts**: Check the Alerts tab regularly

For production deployment:
1. Set up PostgreSQL database
2. Configure proper authentication
3. Set up HTTPS with SSL certificates
4. Configure backup procedures
5. Set up monitoring and logging
