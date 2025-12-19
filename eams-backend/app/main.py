"""
Enterprise Asset Management System (EAMS) - Backend API

This is a proof-of-concept implementation of the Lifespan Engine
for calculating asset depreciation, remaining useful life (RUL),
and health scores.

Features:
- Asset CRUD operations
- Category management
- Depreciation calculations (4 methods)
- RUL calculations (multi-factor)
- Health score calculations
- Batch engine processing
- Rule set configuration

Note: This uses in-memory storage for PoC. Production would use PostgreSQL.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.utils import get_openapi

from .routers.assets import router as assets_router, categories_router
from .routers.engine import router as engine_router, rules_router, examples_router
from .routers.maintenance import router as maintenance_router

# Create FastAPI app
app = FastAPI(
    title="Enterprise Asset Management System",
    description="""
## Lifespan Engine API

This API provides comprehensive asset lifecycle management including:

### Asset Management
- Create, read, update, delete assets
- Track asset attributes and location
- Manage asset categories

### Depreciation Calculations
- **Straight-Line**: (Cost - Salvage) / Useful Life
- **Written Down Value**: Declining balance method
- **Units of Production**: Based on usage metrics
- **Sum of Years Digits**: Accelerated depreciation

### Remaining Useful Life (RUL)
- Time-based calculation
- Usage-based (hours, mileage, cycles)
- Condition-based (inspection scores)
- Contract-based (warranty, AMC)

### Health Score
- Weighted combination of age, condition, maintenance, performance
- Status classification (excellent/good/fair/poor/critical)
- Actionable recommendations

### Engine Runs
- Batch processing of all assets
- Scheduled (6-month) or on-demand execution
- Full audit trail of calculations
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# Disable CORS. Do not remove this for full-stack development.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

# Include routers
app.include_router(assets_router)
app.include_router(categories_router)
app.include_router(engine_router)
app.include_router(rules_router)
app.include_router(examples_router)
app.include_router(maintenance_router)


@app.get("/healthz")
async def healthz():
    """Health check endpoint"""
    return {"status": "ok"}


@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "name": "Enterprise Asset Management System",
        "version": "1.0.0",
        "description": "Lifespan Engine for asset depreciation, RUL, and health calculations",
        "docs": "/docs",
        "redoc": "/redoc",
        "endpoints": {
            "assets": "/api/assets",
            "categories": "/api/categories",
            "engine": "/api/engine",
            "rules": "/api/rules",
            "examples": "/api/examples"
        },
        "quick_start": {
            "1_list_assets": "GET /api/assets",
            "2_run_engine": "POST /api/engine/run",
            "3_view_results": "GET /api/assets/{id}/calculations",
            "4_see_examples": "GET /api/examples/depreciation/straight-line"
        }
    }


# Custom OpenAPI schema
def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    
    openapi_schema = get_openapi(
        title="Enterprise Asset Management System",
        version="1.0.0",
        description=app.description,
        routes=app.routes,
    )
    
    app.openapi_schema = openapi_schema
    return app.openapi_schema


app.openapi = custom_openapi
