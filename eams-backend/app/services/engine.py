"""
Lifespan Engine Service

Orchestrates the calculation of:
1. Depreciation (multiple methods, multiple books)
2. Remaining Useful Life (RUL)
3. Health Score

Can process single assets or batch process all assets.
"""
from datetime import date, datetime
from decimal import Decimal
from typing import Dict, Any, List, Optional
from uuid import uuid4
import time

from ..schemas.asset import DepreciationMethod
from ..schemas.engine import (
    DepreciationInput,
    DepreciationResult,
    RULInput,
    RULResult,
    HealthScoreInput,
    HealthScoreResult,
    EngineRunCreate,
    EngineRun,
    EngineRunStatus,
    TriggerType,
)
from ..db.store import store
from .depreciation import depreciation_service
from .rul import rul_service
from .health_score import health_score_service


class LifespanEngineService:
    """
    Main engine service that orchestrates all calculations
    """
    
    def __init__(self):
        self.store = store
        self.depreciation_service = depreciation_service
        self.rul_service = rul_service
        self.health_score_service = health_score_service
    
    def calculate_asset(
        self,
        asset_id: str,
        calculation_date: Optional[date] = None
    ) -> Dict[str, Any]:
        """
        Calculate all metrics for a single asset
        
        Returns depreciation, RUL, and health score results
        """
        asset = self.store.get_asset(asset_id)
        if not asset:
            raise ValueError(f"Asset not found: {asset_id}")
        
        calc_date = calculation_date or date.today()
        category = self.store.get_category(asset["category_id"])
        rule_set = self.store.get_rule_set_for_category(asset["category_id"])
        
        results = {
            "asset_id": asset_id,
            "asset_tag": asset["asset_tag"],
            "calculation_date": str(calc_date),
            "depreciation": None,
            "rul": None,
            "health_score": None,
            "errors": [],
        }
        
        # 1. Calculate Depreciation
        try:
            depreciation_result = self._calculate_depreciation(asset, category, rule_set, calc_date)
            results["depreciation"] = depreciation_result
        except Exception as e:
            results["errors"].append(f"Depreciation error: {str(e)}")
        
        # 2. Calculate RUL
        try:
            rul_result = self._calculate_rul(asset, category, rule_set, calc_date)
            results["rul"] = rul_result
        except Exception as e:
            results["errors"].append(f"RUL error: {str(e)}")
        
        # 3. Calculate Health Score
        try:
            health_result = self._calculate_health_score(asset, category, rule_set, calc_date)
            results["health_score"] = health_result
        except Exception as e:
            results["errors"].append(f"Health score error: {str(e)}")
        
        return results
    
    def _calculate_depreciation(
        self,
        asset: Dict[str, Any],
        category: Optional[Dict[str, Any]],
        rule_set: Optional[Dict[str, Any]],
        calc_date: date
    ) -> Dict[str, Any]:
        """Calculate depreciation for an asset"""
        # Get depreciation parameters
        useful_life = asset.get("useful_life_months")
        if not useful_life and category:
            useful_life = category.get("default_useful_life_months", 60)
        useful_life = useful_life or 60
        
        salvage_value = asset.get("salvage_value")
        if salvage_value is None and category:
            salvage_pct = category.get("default_salvage_pct", Decimal("10"))
            salvage_value = asset["purchase_cost"] * salvage_pct / 100
        salvage_value = salvage_value or Decimal("0")
        
        # Get method from category or rule set
        method_str = "straight_line"
        if category:
            method_str = category.get("default_depreciation_method", "straight_line")
        if rule_set and rule_set.get("depreciation_rules"):
            method_str = rule_set["depreciation_rules"].get("method", method_str)
        
        method = DepreciationMethod(method_str)
        
        # Build input
        depreciation_input = DepreciationInput(
            purchase_cost=asset["purchase_cost"],
            salvage_value=salvage_value,
            useful_life_months=useful_life,
            method=method,
            depreciation_rate=Decimal("25") if method == DepreciationMethod.WRITTEN_DOWN_VALUE else None,
            acquisition_date=asset["acquisition_date"],
            calculation_date=calc_date,
            book_name="corporate"
        )
        
        result = self.depreciation_service.calculate(depreciation_input)
        
        return {
            "method": result.method.value,
            "book_name": result.book_name,
            "net_book_value": float(result.net_book_value),
            "accumulated_depreciation": float(result.accumulated_depreciation),
            "monthly_depreciation": float(result.monthly_depreciation),
            "remaining_periods": result.remaining_periods,
            "calculation_trace": result.calculation_trace,
        }
    
    def _calculate_rul(
        self,
        asset: Dict[str, Any],
        category: Optional[Dict[str, Any]],
        rule_set: Optional[Dict[str, Any]],
        calc_date: date
    ) -> Dict[str, Any]:
        """Calculate RUL for an asset"""
        # Get parameters
        commissioning_date = asset.get("commissioning_date") or asset["acquisition_date"]
        useful_life = asset.get("useful_life_months")
        if not useful_life and category:
            useful_life = category.get("default_useful_life_months", 60)
        useful_life = useful_life or 60
        
        # Get weights from rule set
        weights = {"time": 0.5, "usage": 0.3, "condition": 0.2}
        if rule_set and rule_set.get("rul_rules"):
            factors = rule_set["rul_rules"].get("factors", {})
            weights["time"] = factors.get("time_based", {}).get("weight", 0.5)
            weights["usage"] = factors.get("usage_based", {}).get("weight", 0.3)
            weights["condition"] = factors.get("condition_based", {}).get("weight", 0.2)
        
        # Build input
        rul_input = RULInput(
            commissioning_date=commissioning_date,
            expected_useful_life_months=useful_life,
            calculation_date=calc_date,
            warranty_end_date=asset.get("warranty_end_date"),
            time_weight=Decimal(str(weights["time"])),
            usage_weight=Decimal(str(weights["usage"])),
            condition_weight=Decimal(str(weights["condition"])),
        )
        
        # Add usage data if available in attributes
        attrs = asset.get("attributes") or {}
        if "odometer" in attrs:
            rul_input.usage_metric_type = "mileage"
            rul_input.current_usage = attrs["odometer"]
            rul_input.max_expected_usage = 200000  # Default max mileage
        
        result = self.rul_service.calculate(rul_input)
        
        return {
            "remaining_life_days": result.remaining_life_days,
            "expected_eol_date": str(result.expected_eol_date),
            "life_consumed_pct": float(result.life_consumed_pct),
            "confidence_score": float(result.confidence_score),
            "limiting_factor": result.limiting_factor,
            "time_based_rul_days": result.time_based_rul_days,
            "usage_based_rul_days": result.usage_based_rul_days,
            "calculation_trace": result.calculation_trace,
        }
    
    def _calculate_health_score(
        self,
        asset: Dict[str, Any],
        category: Optional[Dict[str, Any]],
        rule_set: Optional[Dict[str, Any]],
        calc_date: date
    ) -> Dict[str, Any]:
        """Calculate health score for an asset"""
        # Get parameters
        commissioning_date = asset.get("commissioning_date") or asset["acquisition_date"]
        useful_life = asset.get("useful_life_months")
        if not useful_life and category:
            useful_life = category.get("default_useful_life_months", 60)
        useful_life = useful_life or 60
        
        # Get weights from rule set
        weights = {"age": 0.4, "condition": 0.3, "maintenance": 0.2, "performance": 0.1}
        if rule_set and rule_set.get("health_score_rules"):
            weights["age"] = rule_set["health_score_rules"].get("age_weight", 0.4)
            weights["condition"] = rule_set["health_score_rules"].get("condition_weight", 0.3)
            weights["maintenance"] = rule_set["health_score_rules"].get("maintenance_weight", 0.2)
            weights["performance"] = rule_set["health_score_rules"].get("performance_weight", 0.1)
        
        # Build input
        health_input = HealthScoreInput(
            commissioning_date=commissioning_date,
            expected_useful_life_months=useful_life,
            calculation_date=calc_date,
            age_weight=Decimal(str(weights["age"])),
            condition_weight=Decimal(str(weights["condition"])),
            maintenance_weight=Decimal(str(weights["maintenance"])),
            performance_weight=Decimal(str(weights["performance"])),
        )
        
        result = self.health_score_service.calculate(health_input)
        
        return {
            "health_score": float(result.health_score),
            "health_status": result.health_status,
            "age_score": float(result.age_score),
            "condition_score": float(result.condition_score),
            "maintenance_score": float(result.maintenance_score),
            "performance_score": float(result.performance_score),
            "recommendations": result.recommendations,
            "calculation_trace": result.calculation_trace,
        }
    
    def run_engine(
        self,
        trigger_type: TriggerType = TriggerType.MANUAL,
        filters: Optional[Dict[str, Any]] = None,
        asset_ids: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Run the lifespan engine for multiple assets
        
        This is the main batch processing function that would run
        every 6 months or on-demand.
        """
        start_time = time.time()
        calc_date = date.today()
        
        # Create engine run record
        run_data = EngineRunCreate(
            trigger_type=trigger_type,
            filters=filters,
            asset_ids=asset_ids
        )
        run = self.store.create_engine_run(run_data)
        run_id = run["id"]
        
        # Update status to running
        self.store.update_engine_run(
            run_id,
            status="running",
            started_at=datetime.utcnow()
        )
        
        # Get assets to process
        if asset_ids:
            assets = [self.store.get_asset(aid) for aid in asset_ids if self.store.get_asset(aid)]
        else:
            status_filter = filters.get("status") if filters else None
            category_filter = filters.get("category_id") if filters else None
            assets, _ = self.store.get_assets(
                status=status_filter,
                category_id=category_filter,
                page=1,
                page_size=10000  # Process all
            )
        
        total_assets = len(assets)
        self.store.update_engine_run(run_id, total_assets=total_assets)
        
        # Process each asset
        processed = 0
        errors = 0
        results = []
        error_details = []
        
        for asset in assets:
            try:
                # Calculate all metrics
                calc_result = self.calculate_asset(asset["id"], calc_date)
                
                # Update asset with calculated values
                if calc_result.get("depreciation"):
                    nbv = Decimal(str(calc_result["depreciation"]["net_book_value"]))
                else:
                    nbv = None
                
                if calc_result.get("rul"):
                    eol_date = date.fromisoformat(calc_result["rul"]["expected_eol_date"])
                    rul_days = calc_result["rul"]["remaining_life_days"]
                else:
                    eol_date = None
                    rul_days = None
                
                if calc_result.get("health_score"):
                    health = Decimal(str(calc_result["health_score"]["health_score"]))
                else:
                    health = None
                
                self.store.update_asset_calculations(
                    asset["id"],
                    current_book_value=nbv,
                    expected_eol_date=eol_date,
                    remaining_life_days=rul_days,
                    health_score=health,
                    engine_run_id=run_id
                )
                
                # Save snapshots
                if calc_result.get("depreciation"):
                    self.store.save_depreciation_snapshot({
                        "id": str(uuid4()),
                        "asset_id": asset["id"],
                        "engine_run_id": run_id,
                        "snapshot_date": str(calc_date),
                        **calc_result["depreciation"]
                    })
                
                if calc_result.get("rul"):
                    self.store.save_lifecycle_snapshot({
                        "id": str(uuid4()),
                        "asset_id": asset["id"],
                        "engine_run_id": run_id,
                        "snapshot_date": str(calc_date),
                        **calc_result["rul"],
                        "health_score": calc_result.get("health_score", {}).get("health_score")
                    })
                
                results.append({
                    "asset_id": asset["id"],
                    "asset_tag": asset["asset_tag"],
                    "status": "success",
                    "net_book_value": float(nbv) if nbv else None,
                    "remaining_life_days": rul_days,
                    "health_score": float(health) if health else None,
                })
                
                processed += 1
                
                if calc_result.get("errors"):
                    errors += 1
                    error_details.append({
                        "asset_id": asset["id"],
                        "errors": calc_result["errors"]
                    })
                
            except Exception as e:
                errors += 1
                error_details.append({
                    "asset_id": asset["id"],
                    "error": str(e)
                })
                results.append({
                    "asset_id": asset["id"],
                    "asset_tag": asset.get("asset_tag"),
                    "status": "error",
                    "error": str(e)
                })
            
            # Update progress
            self.store.update_engine_run(
                run_id,
                processed_count=processed,
                error_count=errors
            )
        
        # Complete the run
        duration = time.time() - start_time
        self.store.update_engine_run(
            run_id,
            status="completed",
            completed_at=datetime.utcnow(),
            error_details=error_details if error_details else None
        )
        
        # Build summary
        summary = {
            "total_assets": total_assets,
            "processed": processed,
            "errors": errors,
            "success_rate": f"{(processed - errors) / max(1, processed) * 100:.1f}%",
            "duration_seconds": round(duration, 2),
            "avg_time_per_asset": round(duration / max(1, processed), 4),
        }
        
        # Calculate aggregate stats
        if results:
            nbv_values = [r["net_book_value"] for r in results if r.get("net_book_value")]
            health_values = [r["health_score"] for r in results if r.get("health_score")]
            rul_values = [r["remaining_life_days"] for r in results if r.get("remaining_life_days")]
            
            if nbv_values:
                summary["total_book_value"] = sum(nbv_values)
                summary["avg_book_value"] = sum(nbv_values) / len(nbv_values)
            
            if health_values:
                summary["avg_health_score"] = sum(health_values) / len(health_values)
                summary["critical_health_count"] = len([h for h in health_values if h < 30])
            
            if rul_values:
                summary["avg_remaining_life_days"] = sum(rul_values) / len(rul_values)
                summary["eol_within_180_days"] = len([r for r in rul_values if r < 180])
        
        return {
            "run_id": run_id,
            "status": "completed",
            "summary": summary,
            "sample_results": results[:10],  # First 10 results
            "errors": error_details[:10] if error_details else [],
        }
    
    def get_engine_run_status(self, run_id: str) -> Optional[Dict[str, Any]]:
        """Get status of an engine run"""
        return self.store.get_engine_run(run_id)
    
    def get_recent_runs(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent engine runs"""
        return self.store.get_engine_runs(limit)


# Singleton instance
engine_service = LifespanEngineService()
