"""
SIP Cashflow Simulator.
Generates SIP purchase schedule and calculates units accumulated.
"""

import logging
from datetime import date, timedelta
from typing import List, Tuple
from dateutil.relativedelta import relativedelta
import pandas as pd

logger = logging.getLogger(__name__)


def generate_sip_dates(start_date: date, end_date: date, frequency: str) -> List[date]:
    """
    Generate SIP investment dates based on frequency.
    
    Args:
        start_date: First SIP date
        end_date: Last possible SIP date
        frequency: 'monthly', 'weekly', or 'quarterly'
    
    Returns:
        List of SIP dates
    """
    dates = []
    current = start_date
    
    while current <= end_date:
        dates.append(current)
        
        if frequency == "monthly":
            current = current + relativedelta(months=1)
        elif frequency == "weekly":
            current = current + timedelta(weeks=1)
        elif frequency == "quarterly":
            current = current + relativedelta(months=3)
        else:
            raise ValueError(f"Unknown frequency: {frequency}")
    
    return dates


def calculate_units_purchased(nav: float, amount: float, expense_ratio: float = 0.0) -> float:
    """
    Calculate units purchased at a given NAV, adjusted for expense ratio.
    
    Args:
        nav: Net Asset Value on purchase date
        amount: Investment amount in INR
        expense_ratio: Annual expense ratio as percentage (e.g., 1.5 for 1.5%)
    
    Returns:
        Number of units purchased
    
    Note:
        Expense ratio drag is applied as a daily deduction from NAV,
        but for simplicity we assume NAV already reflects expense ratio.
        The expense_ratio parameter here is used for additional analysis.
    """
    if nav <= 0:
        raise ValueError("NAV must be positive")
    if amount <= 0:
        raise ValueError("Amount must be positive")
    
    return amount / nav


def simulate_sip(
    sip_dates: List[date],
    nav_lookup: callable,
    sip_amount: float,
    expense_ratio: float = 0.0
) -> pd.DataFrame:
    """
    Simulate SIP investments over time.
    
    Args:
        sip_dates: List of SIP dates
        nav_lookup: Function that returns NAV for a given date
        sip_amount: Amount invested per SIP
        expense_ratio: Annual expense ratio (for drag calculation)
    
    Returns:
        DataFrame with columns: date, nav, amount, units, cumulative_units, cumulative_invested
    """
    records = []
    cumulative_units = 0.0
    cumulative_invested = 0.0
    
    for sip_date in sip_dates:
        nav = nav_lookup(sip_date)
        if nav is None:
            logger.warning(f"No NAV available for {sip_date}, skipping")
            continue
        
        units = calculate_units_purchased(nav, sip_amount)
        cumulative_units += units
        cumulative_invested += sip_amount
        
        records.append({
            'date': sip_date,
            'nav': nav,
            'amount': sip_amount,
            'units': units,
            'cumulative_units': cumulative_units,
            'cumulative_invested': cumulative_invested,
            'current_value': cumulative_units * nav
        })
    
    return pd.DataFrame(records)


def calculate_expense_ratio_drag(
    sip_df: pd.DataFrame,
    expense_ratio: float,
    end_date: date
) -> float:
    """
    Calculate the estimated expense ratio drag over the investment period.
    
    This is a simplified calculation that estimates how much the expense ratio
    has cost the investor over time.
    
    Args:
        sip_df: SIP simulation dataframe
        expense_ratio: Annual expense ratio as percentage
        end_date: End date for calculation
    
    Returns:
        Estimated expense ratio drag in INR
    """
    if sip_df.empty:
        return 0.0
    
    total_drag = 0.0
    daily_expense_rate = expense_ratio / 100 / 365
    
    for _, row in sip_df.iterrows():
        # Days the investment was held
        days_held = (end_date - row['date']).days
        if days_held < 0:
            continue
        
        # Approximate drag as: amount * daily_rate * days
        drag = row['amount'] * daily_expense_rate * days_held
        total_drag += drag
    
    return total_drag


def get_portfolio_value_on_date(sip_df: pd.DataFrame, nav: float) -> float:
    """
    Calculate portfolio value at a given NAV.
    
    Args:
        sip_df: SIP simulation dataframe
        nav: Current NAV
    
    Returns:
        Current portfolio value in INR
    """
    if sip_df.empty:
        return 0.0
    
    total_units = sip_df['units'].sum()
    return total_units * nav


def get_investment_cashflows(sip_df: pd.DataFrame, final_value: float, end_date: date) -> List[Tuple[date, float]]:
    """
    Get cashflows for XIRR calculation.
    
    Args:
        sip_df: SIP simulation dataframe
        final_value: Final portfolio value
        end_date: End date of investment
    
    Returns:
        List of (date, amount) tuples. Investments are negative, final value is positive.
    """
    cashflows = []
    
    for _, row in sip_df.iterrows():
        cashflows.append((row['date'], -row['amount']))  # Negative for outflows
    
    if final_value > 0:
        cashflows.append((end_date, final_value))  # Positive for inflow
    
    return cashflows
