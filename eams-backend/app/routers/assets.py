"""
Asset Management API Routes
"""
from typing import Optional, List
from fastapi import APIRouter, HTTPException, Query
from decimal import Decimal

from ..schemas.asset import (
    Asset, AssetCreate, AssetUpdate, AssetList,
    AssetCategory, AssetCategoryCreate,
    AssetWithCalculations
)
from ..db.store import store
from ..services.engine import engine_service

router = APIRouter(prefix="/api/assets", tags=["Assets"])


@router.get("", response_model=AssetList)
async def list_assets(
    status: Optional[str] = Query(None, description="Filter by status"),
    category_id: Optional[str] = Query(None, description="Filter by category"),
    location: Optional[str] = Query(None, description="Filter by location"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page")
):
    """
    List all assets with optional filtering and pagination
    """
    items, total = store.get_assets(
        status=status,
        category_id=category_id,
        location=location,
        page=page,
        page_size=page_size
    )
    
    total_pages = (total + page_size - 1) // page_size
    
    return AssetList(
        items=[Asset(**item) for item in items],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages
    )


@router.post("", response_model=Asset, status_code=201)
async def create_asset(data: AssetCreate):
    """
    Create a new asset
    """
    # Check if asset tag already exists
    existing = store.get_asset_by_tag(data.asset_tag)
    if existing:
        raise HTTPException(
            status_code=400,
            detail=f"Asset with tag '{data.asset_tag}' already exists"
        )
    
    # Validate category exists
    category = store.get_category(data.category_id)
    if not category:
        raise HTTPException(
            status_code=400,
            detail=f"Category '{data.category_id}' not found"
        )
    
    asset = store.create_asset(data)
    return Asset(**asset)


@router.get("/{asset_id}", response_model=Asset)
async def get_asset(asset_id: str):
    """
    Get a single asset by ID
    """
    asset = store.get_asset(asset_id)
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    
    return Asset(**asset)


@router.get("/{asset_id}/calculations", response_model=AssetWithCalculations)
async def get_asset_with_calculations(asset_id: str):
    """
    Get asset with full calculation details
    """
    asset = store.get_asset(asset_id)
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    
    # Get calculation results
    try:
        calc_result = engine_service.calculate_asset(asset_id)
        
        return AssetWithCalculations(
            **asset,
            depreciation_details=calc_result.get("depreciation"),
            rul_details=calc_result.get("rul"),
            health_details=calc_result.get("health_score")
        )
    except Exception as e:
        # Return asset without calculations if error
        return AssetWithCalculations(**asset)


@router.put("/{asset_id}", response_model=Asset)
async def update_asset(asset_id: str, data: AssetUpdate):
    """
    Update an existing asset
    """
    asset = store.update_asset(asset_id, data)
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    
    return Asset(**asset)


@router.delete("/{asset_id}", status_code=204)
async def delete_asset(asset_id: str):
    """
    Delete an asset
    """
    success = store.delete_asset(asset_id)
    if not success:
        raise HTTPException(status_code=404, detail="Asset not found")
    
    return None


@router.get("/{asset_id}/history")
async def get_asset_history(asset_id: str):
    """
    Get calculation history for an asset
    """
    asset = store.get_asset(asset_id)
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    
    snapshots = store.get_asset_snapshots(asset_id)
    events = store.get_asset_events(asset_id)
    
    return {
        "asset_id": asset_id,
        "asset_tag": asset["asset_tag"],
        "depreciation_snapshots": snapshots["depreciation"],
        "lifecycle_snapshots": snapshots["lifecycle"],
        "events": events
    }


# ============== Categories ==============

categories_router = APIRouter(prefix="/api/categories", tags=["Categories"])


@categories_router.get("", response_model=List[AssetCategory])
async def list_categories():
    """
    List all asset categories
    """
    categories = store.get_categories()
    return [AssetCategory(**cat) for cat in categories]


@categories_router.post("", response_model=AssetCategory, status_code=201)
async def create_category(data: AssetCategoryCreate):
    """
    Create a new asset category
    """
    category = store.create_category(data)
    return AssetCategory(**category)


@categories_router.get("/{category_id}", response_model=AssetCategory)
async def get_category(category_id: str):
    """
    Get a single category by ID
    """
    category = store.get_category(category_id)
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    
    return AssetCategory(**category)
