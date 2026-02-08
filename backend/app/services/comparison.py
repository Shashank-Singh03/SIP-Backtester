"""
FD Comparison Module.
Compares mutual fund returns with fixed deposit returns.
"""

import logging
from datetime import date
from typing import Tuple

logger = logging.getLogger(__name__)


# Default FD rates (can be overridden)
DEFAULT_FD_RATES = {
    1: 6.5,    # 1 year FD rate
    2: 7.0,    # 2 year FD rate
    3: 7.0,    # 3 year FD rate
    5: 7.25,   # 5 year FD rate
}


def get_fd_rate_for_period(years: float) -> float:
    """
    Get appropriate FD rate for a given period.
    
    Args:
        years: Investment period in years
    
    Returns:
        FD interest rate as percentage
    """
    if years <= 1:
        return DEFAULT_FD_RATES.get(1, 6.5)
    elif years <= 2:
        return DEFAULT_FD_RATES.get(2, 7.0)
    elif years <= 3:
        return DEFAULT_FD_RATES.get(3, 7.0)
    else:
        return DEFAULT_FD_RATES.get(5, 7.25)


def calculate_fd_maturity_value(
    principal: float,
    rate: float,
    years: float,
    compounding: str = "annual"
) -> float:
    """
    Calculate FD maturity value with compound interest.
    
    Formula: A = P * (1 + r/n)^(n*t)
    
    Args:
        principal: Initial investment amount
        rate: Annual interest rate as percentage
        years: Investment period
        compounding: Compounding frequency ('annual', 'quarterly', 'monthly')
    
    Returns:
        Maturity value in INR
    """
    if principal <= 0:
        raise ValueError("Principal must be positive")
    if rate < 0:
        raise ValueError("Rate cannot be negative")
    if years <= 0:
        raise ValueError("Years must be positive")
    
    r = rate / 100  # Convert percentage to decimal
    
    # Compounding frequency
    n = {
        "annual": 1,
        "quarterly": 4,
        "monthly": 12
    }.get(compounding, 1)
    
    # Compound interest formula
    maturity_value = principal * pow(1 + r/n, n * years)
    
    return round(maturity_value, 2)


def calculate_fd_sip_equivalent(
    sip_amount: float,
    rate: float,
    num_installments: int,
    frequency: str = "monthly"
) -> float:
    """
    Calculate equivalent FD value for SIP-like deposits.
    
    Each installment earns compound interest for remaining period.
    
    Args:
        sip_amount: Amount per installment
        rate: Annual interest rate as percentage
        num_installments: Number of SIP installments
        frequency: SIP frequency
    
    Returns:
        Final value in INR
    """
    if sip_amount <= 0 or num_installments <= 0:
        return 0.0
    
    r = rate / 100  # Annual rate
    
    # Periods per year
    periods_per_year = {
        "monthly": 12,
        "weekly": 52,
        "quarterly": 4
    }.get(frequency, 12)
    
    # Period rate
    period_rate = r / periods_per_year
    
    total_value = 0.0
    
    for i in range(num_installments):
        # Remaining periods for this installment
        remaining_periods = num_installments - i
        
        # Value of this installment at maturity
        installment_value = sip_amount * pow(1 + period_rate, remaining_periods)
        total_value += installment_value
    
    return round(total_value, 2)


def calculate_fd_tax(
    interest_earned: float,
    tax_slab: float = 30.0
) -> float:
    """
    Calculate tax on FD interest.
    
    FD interest is taxed at slab rate.
    TDS of 10% is deducted if interest > ₹40,000 (₹50,000 for seniors).
    For simplicity, we calculate full tax liability here.
    
    Args:
        interest_earned: Total interest earned in INR
        tax_slab: Investor's tax slab rate
    
    Returns:
        Tax amount in INR
    """
    if interest_earned <= 0:
        return 0.0
    
    tax = interest_earned * (tax_slab / 100)
    return round(tax, 2)


def calculate_post_tax_fd_value(
    maturity_value: float,
    principal: float,
    tax_slab: float = 30.0
) -> float:
    """
    Calculate post-tax FD value.
    
    Args:
        maturity_value: FD maturity value
        principal: Initial investment
        tax_slab: Investor's tax slab rate
    
    Returns:
        Post-tax value in INR
    """
    interest_earned = maturity_value - principal
    tax = calculate_fd_tax(interest_earned, tax_slab)
    
    return round(maturity_value - tax, 2)


def compare_with_fd(
    total_invested: float,
    mf_current_value: float,
    mf_post_tax_value: float,
    years: float,
    num_installments: int,
    frequency: str = "monthly",
    tax_slab: float = 30.0,
    fd_rate: float = None
) -> dict:
    """
    Compare mutual fund returns with equivalent FD returns.
    
    Args:
        total_invested: Total amount invested in MF
        mf_current_value: Current MF portfolio value
        mf_post_tax_value: Post-tax MF value
        years: Investment period
        num_installments: Number of SIP installments
        frequency: SIP frequency
        tax_slab: Investor's tax slab
        fd_rate: Override FD rate (if None, uses default for period)
    
    Returns:
        Comparison result dictionary
    """
    # Get FD rate
    rate = fd_rate if fd_rate is not None else get_fd_rate_for_period(years)
    
    # Calculate FD equivalent value (treating SIP as recurring deposit)
    fd_final_value = calculate_fd_sip_equivalent(
        sip_amount=total_invested / num_installments if num_installments > 0 else total_invested,
        rate=rate,
        num_installments=num_installments,
        frequency=frequency
    )
    
    # Post-tax FD value
    fd_interest = fd_final_value - total_invested
    fd_tax = calculate_fd_tax(fd_interest, tax_slab)
    fd_post_tax_value = fd_final_value - fd_tax
    
    # Calculate FD CAGR
    if years > 0 and total_invested > 0:
        fd_cagr = (pow(fd_post_tax_value / total_invested, 1/years) - 1) * 100
    else:
        fd_cagr = 0.0
    
    # MF advantage
    mf_advantage = mf_post_tax_value - fd_post_tax_value
    mf_advantage_pct = (mf_advantage / fd_post_tax_value * 100) if fd_post_tax_value > 0 else 0.0
    
    return {
        "fd_rate": rate,
        "fd_final_value": round(fd_final_value, 2),
        "fd_interest": round(fd_interest, 2),
        "fd_tax": round(fd_tax, 2),
        "fd_post_tax_value": round(fd_post_tax_value, 2),
        "fd_post_tax_cagr": round(fd_cagr, 2),
        "mf_advantage": round(mf_advantage, 2),
        "mf_advantage_pct": round(mf_advantage_pct, 2)
    }
