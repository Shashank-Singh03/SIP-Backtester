"""
Rebalance Advisor Module.
Rule-based portfolio rebalancing suggestions.
"""

import logging
from typing import Tuple

logger = logging.getLogger(__name__)


# Target allocations by goal horizon
HORIZON_ALLOCATIONS = {
    "short": {"equity": 20, "debt": 80},      # < 3 years
    "medium": {"equity": 50, "debt": 50},     # 3-7 years
    "long": {"equity": 80, "debt": 20}        # > 7 years
}

# Drift thresholds for rebalance triggers
DRIFT_THRESHOLDS = {
    "low": 3.0,       # Low risk tolerance: rebalance at 3% drift
    "moderate": 5.0,  # Moderate: rebalance at 5% drift
    "high": 10.0      # High risk tolerance: rebalance at 10% drift
}


def get_target_allocation(goal_horizon: str) -> dict:
    """
    Get target allocation for a goal horizon.
    
    Args:
        goal_horizon: 'short', 'medium', or 'long'
    
    Returns:
        Dict with 'equity' and 'debt' percentages
    """
    return HORIZON_ALLOCATIONS.get(goal_horizon, HORIZON_ALLOCATIONS["medium"])


def get_drift_threshold(risk_tolerance: str) -> float:
    """
    Get rebalance drift threshold based on risk tolerance.
    
    Args:
        risk_tolerance: 'low', 'moderate', or 'high'
    
    Returns:
        Drift threshold percentage
    """
    return DRIFT_THRESHOLDS.get(risk_tolerance, DRIFT_THRESHOLDS["moderate"])


def calculate_allocation_drift(
    current_equity_pct: float,
    current_debt_pct: float,
    target_equity_pct: float,
    target_debt_pct: float
) -> Tuple[float, float]:
    """
    Calculate drift from target allocation.
    
    Args:
        current_equity_pct: Current equity allocation percentage
        current_debt_pct: Current debt allocation percentage
        target_equity_pct: Target equity allocation percentage
        target_debt_pct: Target debt allocation percentage
    
    Returns:
        Tuple of (equity_drift, debt_drift) - positive means over-allocated
    """
    equity_drift = current_equity_pct - target_equity_pct
    debt_drift = current_debt_pct - target_debt_pct
    
    return round(equity_drift, 2), round(debt_drift, 2)


def needs_rebalancing(
    equity_drift: float,
    debt_drift: float,
    drift_threshold: float
) -> bool:
    """
    Determine if portfolio needs rebalancing.
    
    Args:
        equity_drift: Drift in equity allocation
        debt_drift: Drift in debt allocation
        drift_threshold: Threshold for triggering rebalance
    
    Returns:
        True if rebalancing is recommended
    """
    return abs(equity_drift) > drift_threshold or abs(debt_drift) > drift_threshold


def calculate_rebalance_amounts(
    portfolio_value: float,
    current_equity_pct: float,
    current_debt_pct: float,
    target_equity_pct: float,
    target_debt_pct: float
) -> Tuple[float, float]:
    """
    Calculate amounts to buy/sell for rebalancing.
    
    Args:
        portfolio_value: Total portfolio value
        current_equity_pct: Current equity percentage
        current_debt_pct: Current debt percentage
        target_equity_pct: Target equity percentage
        target_debt_pct: Target debt percentage
    
    Returns:
        Tuple of (equity_change, debt_change) in INR
        Positive = buy, Negative = sell
    """
    current_equity_value = portfolio_value * (current_equity_pct / 100)
    current_debt_value = portfolio_value * (current_debt_pct / 100)
    
    target_equity_value = portfolio_value * (target_equity_pct / 100)
    target_debt_value = portfolio_value * (target_debt_pct / 100)
    
    equity_change = target_equity_value - current_equity_value
    debt_change = target_debt_value - current_debt_value
    
    return round(equity_change, 2), round(debt_change, 2)


def generate_rebalance_rationale(
    goal_horizon: str,
    current_equity_pct: float,
    target_equity_pct: float,
    equity_change: float,
    needs_rebalance: bool
) -> str:
    """
    Generate human-readable rebalance rationale.
    
    Args:
        goal_horizon: Investment goal horizon
        current_equity_pct: Current equity allocation
        target_equity_pct: Target equity allocation
        equity_change: Amount to change in equity
        needs_rebalance: Whether rebalancing is needed
    
    Returns:
        Rationale string
    """
    horizon_desc = {
        "short": "short-term (< 3 years)",
        "medium": "medium-term (3-7 years)",
        "long": "long-term (> 7 years)"
    }.get(goal_horizon, goal_horizon)
    
    if not needs_rebalance:
        return (f"Your portfolio is well-aligned with your {horizon_desc} goal. "
                f"Current equity allocation of {current_equity_pct}% is within "
                f"acceptable range of target {target_equity_pct}%. No action needed.")
    
    if equity_change > 0:
        action = "increase your equity exposure"
        direction = "buying more equity funds"
    else:
        action = "reduce your equity exposure"
        direction = "moving funds from equity to debt"
    
    return (f"For your {horizon_desc} goal, consider {action}. "
            f"Your current equity allocation of {current_equity_pct}% differs from "
            f"the recommended {target_equity_pct}%. Suggested action: {direction} "
            f"by approximately ₹{abs(equity_change):,.0f}.")


def get_rebalance_suggestion(
    goal_horizon: str,
    current_equity_pct: float,
    current_debt_pct: float,
    portfolio_value: float,
    risk_tolerance: str = "moderate"
) -> dict:
    """
    Get complete rebalance suggestion.
    
    Args:
        goal_horizon: 'short', 'medium', or 'long'
        current_equity_pct: Current equity allocation percentage
        current_debt_pct: Current debt allocation percentage
        portfolio_value: Total portfolio value in INR
        risk_tolerance: 'low', 'moderate', or 'high'
    
    Returns:
        Rebalance suggestion dictionary
    """
    # Get targets
    target = get_target_allocation(goal_horizon)
    target_equity = target["equity"]
    target_debt = target["debt"]
    
    # Calculate drift
    equity_drift, debt_drift = calculate_allocation_drift(
        current_equity_pct, current_debt_pct,
        target_equity, target_debt
    )
    
    # Check if rebalancing needed
    threshold = get_drift_threshold(risk_tolerance)
    should_rebalance = needs_rebalancing(equity_drift, debt_drift, threshold)
    
    # Calculate amounts
    equity_amount_change, debt_amount_change = calculate_rebalance_amounts(
        portfolio_value,
        current_equity_pct, current_debt_pct,
        target_equity, target_debt
    )
    
    # Generate rationale
    rationale = generate_rebalance_rationale(
        goal_horizon,
        current_equity_pct, target_equity,
        equity_amount_change, should_rebalance
    )
    
    return {
        "goal_horizon": goal_horizon,
        "current_allocation": {
            "equity_pct": current_equity_pct,
            "debt_pct": current_debt_pct
        },
        "target_allocation": {
            "equity_pct": target_equity,
            "debt_pct": target_debt
        },
        "needs_rebalance": should_rebalance,
        "drift_threshold": threshold,
        "equity_drift_pct": equity_drift,
        "debt_drift_pct": debt_drift,
        "equity_amount_change": equity_amount_change,
        "debt_amount_change": debt_amount_change,
        "rationale": rationale
    }
