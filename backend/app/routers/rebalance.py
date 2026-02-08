"""
Rebalance API Router.
"""

import logging
from fastapi import APIRouter, HTTPException

from app.models.schemas import (
    RebalanceRequest, RebalanceSuggestion, CurrentAllocation
)
from app.services.rebalance import get_rebalance_suggestion

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/rebalance", response_model=RebalanceSuggestion)
async def get_rebalance_advice(request: RebalanceRequest):
    """Get portfolio rebalancing suggestion."""
    try:
        result = get_rebalance_suggestion(
            goal_horizon=request.goal_horizon.value,
            current_equity_pct=request.current_allocation.equity_pct,
            current_debt_pct=request.current_allocation.debt_pct,
            portfolio_value=request.portfolio_value,
            risk_tolerance=request.risk_tolerance
        )
        
        return RebalanceSuggestion(
            goal_horizon=request.goal_horizon,
            current_allocation=request.current_allocation,
            target_allocation=CurrentAllocation(
                equity_pct=result["target_allocation"]["equity_pct"],
                debt_pct=result["target_allocation"]["debt_pct"]
            ),
            needs_rebalance=result["needs_rebalance"],
            equity_change_pct=-result["equity_drift_pct"],
            debt_change_pct=-result["debt_drift_pct"],
            equity_amount_change=result["equity_amount_change"],
            debt_amount_change=result["debt_amount_change"],
            rationale=result["rationale"]
        )
    except Exception as e:
        logger.error(f"Rebalance error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/rebalance/horizons")
async def get_horizon_options():
    """Get goal horizon options."""
    return {
        "horizons": [
            {"value": "short", "label": "Short-term (< 3 years)", "target_equity": 20, "target_debt": 80},
            {"value": "medium", "label": "Medium-term (3-7 years)", "target_equity": 50, "target_debt": 50},
            {"value": "long", "label": "Long-term (> 7 years)", "target_equity": 80, "target_debt": 20}
        ]
    }
