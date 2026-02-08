"""
Returns Calculator Module.
Implements CAGR, XIRR, and volatility calculations.
"""

import logging
from datetime import date
from typing import List, Tuple, Optional
import numpy as np
from scipy import optimize
import pandas as pd

logger = logging.getLogger(__name__)


def calculate_cagr(
    initial_value: float,
    final_value: float,
    years: float
) -> float:
    """
    Calculate Compound Annual Growth Rate (CAGR).
    
    Formula: CAGR = (Final Value / Initial Value)^(1/years) - 1
    
    Args:
        initial_value: Starting investment value
        final_value: Ending investment value
        years: Number of years (can be fractional)
    
    Returns:
        CAGR as a percentage (e.g., 12.5 for 12.5%)
    """
    if initial_value <= 0:
        raise ValueError("Initial value must be positive")
    if years <= 0:
        raise ValueError("Years must be positive")
    if final_value < 0:
        raise ValueError("Final value cannot be negative")
    
    if final_value == 0:
        return -100.0  # Complete loss
    
    cagr = (pow(final_value / initial_value, 1 / years) - 1) * 100
    return round(cagr, 2)


def calculate_absolute_returns(
    invested: float,
    current_value: float
) -> Tuple[float, float]:
    """
    Calculate absolute returns.
    
    Args:
        invested: Total amount invested
        current_value: Current portfolio value
    
    Returns:
        Tuple of (absolute_returns_inr, absolute_returns_pct)
    """
    if invested <= 0:
        raise ValueError("Invested amount must be positive")
    
    absolute_returns = current_value - invested
    returns_pct = (absolute_returns / invested) * 100
    
    return round(absolute_returns, 2), round(returns_pct, 2)


def xirr(cashflows: List[Tuple[date, float]], guess: float = 0.1) -> float:
    """
    Calculate Extended Internal Rate of Return (XIRR).
    
    XIRR is used for irregular cashflows (like SIP investments).
    Uses Newton-Raphson method via scipy.
    
    Args:
        cashflows: List of (date, amount) tuples. 
                   Negative amounts for investments, positive for redemptions.
        guess: Initial guess for rate (default 10%)
    
    Returns:
        XIRR as a percentage (e.g., 15.0 for 15%)
    
    Raises:
        ValueError: If XIRR cannot be calculated
    """
    if len(cashflows) < 2:
        raise ValueError("Need at least 2 cashflows for XIRR calculation")
    
    # Sort by date
    cashflows = sorted(cashflows, key=lambda x: x[0])
    
    # Get the first date as reference
    first_date = cashflows[0][0]
    
    # Calculate years from first date for each cashflow
    def years_from_start(d: date) -> float:
        return (d - first_date).days / 365.0
    
    # XIRR equation: sum of PV of all cashflows = 0
    # PV = cashflow / (1 + rate)^years
    def xirr_equation(rate):
        if rate <= -1:
            return float('inf')
        return sum(cf / pow(1 + rate, years_from_start(d)) for d, cf in cashflows)
    
    def xirr_derivative(rate):
        if rate <= -1:
            return float('inf')
        return sum(-years_from_start(d) * cf / pow(1 + rate, years_from_start(d) + 1) 
                   for d, cf in cashflows)
    
    try:
        # Use Newton-Raphson method
        result = optimize.newton(xirr_equation, guess, fprime=xirr_derivative, maxiter=100)
        return round(result * 100, 2)
    except (RuntimeError, OverflowError):
        # Fallback to Brent's method with bounds
        try:
            result = optimize.brentq(xirr_equation, -0.9999, 10.0)
            return round(result * 100, 2)
        except ValueError:
            logger.warning("XIRR calculation failed, returning 0")
            return 0.0


def calculate_volatility(
    nav_series: pd.Series,
    annualize: bool = True
) -> float:
    """
    Calculate volatility (standard deviation of returns).
    
    Args:
        nav_series: Pandas Series of NAV values indexed by date
        annualize: Whether to annualize the volatility (default True)
    
    Returns:
        Volatility as a percentage
    """
    if len(nav_series) < 2:
        return 0.0
    
    # Calculate daily returns
    returns = nav_series.pct_change().dropna()
    
    if len(returns) == 0:
        return 0.0
    
    # Standard deviation of returns
    std_dev = returns.std()
    
    if annualize:
        # Annualize using sqrt(252) for trading days
        std_dev = std_dev * np.sqrt(252)
    
    return round(std_dev * 100, 2)


def calculate_rolling_returns(
    nav_df: pd.DataFrame,
    period_days: int = 365
) -> pd.DataFrame:
    """
    Calculate rolling returns over a specified period.
    
    Args:
        nav_df: DataFrame with 'date' and 'nav' columns
        period_days: Rolling period in days
    
    Returns:
        DataFrame with rolling returns
    """
    if len(nav_df) < period_days:
        return pd.DataFrame()
    
    nav_df = nav_df.sort_values('date').reset_index(drop=True)
    
    rolling_returns = []
    for i in range(period_days, len(nav_df)):
        end_nav = nav_df.iloc[i]['nav']
        start_nav = nav_df.iloc[i - period_days]['nav']
        end_date = nav_df.iloc[i]['date']
        
        returns_pct = ((end_nav / start_nav) - 1) * 100
        rolling_returns.append({
            'date': end_date,
            'rolling_return': returns_pct
        })
    
    return pd.DataFrame(rolling_returns)


def calculate_max_drawdown(nav_series: pd.Series) -> float:
    """
    Calculate maximum drawdown from peak.
    
    Args:
        nav_series: Pandas Series of NAV values
    
    Returns:
        Maximum drawdown as a percentage (negative value)
    """
    if len(nav_series) < 2:
        return 0.0
    
    # Calculate running maximum
    running_max = nav_series.expanding().max()
    
    # Calculate drawdown from peak
    drawdown = (nav_series - running_max) / running_max
    
    return round(drawdown.min() * 100, 2)


def calculate_sharpe_ratio(
    nav_series: pd.Series,
    risk_free_rate: float = 6.0
) -> float:
    """
    Calculate Sharpe Ratio.
    
    Args:
        nav_series: Pandas Series of NAV values
        risk_free_rate: Annual risk-free rate as percentage (default 6%)
    
    Returns:
        Sharpe Ratio
    """
    if len(nav_series) < 2:
        return 0.0
    
    # Calculate daily returns
    returns = nav_series.pct_change().dropna()
    
    if len(returns) == 0:
        return 0.0
    
    # Annualized return
    annual_return = returns.mean() * 252 * 100
    
    # Annualized volatility
    annual_vol = returns.std() * np.sqrt(252) * 100
    
    if annual_vol == 0:
        return 0.0
    
    sharpe = (annual_return - risk_free_rate) / annual_vol
    return round(sharpe, 2)
