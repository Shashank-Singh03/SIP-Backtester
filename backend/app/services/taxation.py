"""
Indian Taxation Module.
Implements LTCG/STCG taxation rules for mutual funds.
Based on FY 2024-25 tax rules.
"""

import logging
from datetime import date
from typing import Tuple
from dateutil.relativedelta import relativedelta

logger = logging.getLogger(__name__)


# Tax Constants (FY 2024-25)
class TaxRates:
    """Tax rates for different categories."""
    
    # Equity funds (>=65% equity exposure)
    EQUITY_STCG_RATE = 20.0        # Short-term capital gains rate
    EQUITY_LTCG_RATE = 12.5        # Long-term capital gains rate
    EQUITY_LTCG_EXEMPTION = 125000  # Annual LTCG exemption limit
    
    # Debt funds (post April 2023 rules)
    DEBT_TAX_RATE = 30.0          # Taxed at slab rate (assuming highest slab)
    
    # Holding period for LTCG classification
    EQUITY_LTCG_HOLDING_PERIOD_MONTHS = 12   # 1 year for equity
    DEBT_LTCG_HOLDING_PERIOD_MONTHS = 36     # 3 years for debt (historical, now slab rate)


def classify_fund_type(fund_type: str) -> str:
    """
    Classify fund as equity or debt for tax purposes.
    
    Args:
        fund_type: Fund type string
    
    Returns:
        'equity' or 'debt'
    """
    fund_type_lower = fund_type.lower()
    
    if fund_type_lower in ['equity', 'equity_large', 'equity_mid', 'equity_small', 
                           'equity_flexi', 'elss', 'index']:
        return 'equity'
    elif fund_type_lower in ['hybrid', 'balanced', 'aggressive_hybrid']:
        # Aggressive hybrid funds are treated as equity if equity >= 65%
        return 'equity'
    else:
        return 'debt'


def is_long_term_holding(
    purchase_date: date,
    redemption_date: date,
    fund_type: str
) -> bool:
    """
    Determine if holding qualifies for LTCG treatment.
    
    Args:
        purchase_date: Date of purchase
        redemption_date: Date of redemption
        fund_type: Type of fund ('equity' or 'debt')
    
    Returns:
        True if long-term, False if short-term
    """
    tax_fund_type = classify_fund_type(fund_type)
    
    if tax_fund_type == 'equity':
        ltcg_threshold = relativedelta(months=TaxRates.EQUITY_LTCG_HOLDING_PERIOD_MONTHS)
    else:
        ltcg_threshold = relativedelta(months=TaxRates.DEBT_LTCG_HOLDING_PERIOD_MONTHS)
    
    return redemption_date >= purchase_date + ltcg_threshold


def calculate_equity_tax(
    gains: float,
    is_long_term: bool,
    available_ltcg_exemption: float = TaxRates.EQUITY_LTCG_EXEMPTION
) -> Tuple[float, float]:
    """
    Calculate tax on equity fund gains.
    
    Args:
        gains: Capital gains amount in INR
        is_long_term: Whether gains qualify as LTCG
        available_ltcg_exemption: Available LTCG exemption (default: full exemption)
    
    Returns:
        Tuple of (tax_amount, taxable_gains)
    """
    if gains <= 0:
        return 0.0, 0.0
    
    if is_long_term:
        # LTCG: Exempt up to limit, then 12.5%
        taxable_gains = max(0, gains - available_ltcg_exemption)
        tax = taxable_gains * (TaxRates.EQUITY_LTCG_RATE / 100)
    else:
        # STCG: 20% on entire gains
        taxable_gains = gains
        tax = gains * (TaxRates.EQUITY_STCG_RATE / 100)
    
    return round(tax, 2), round(taxable_gains, 2)


def calculate_debt_tax(
    gains: float,
    is_long_term: bool,
    tax_slab: float = 30.0,
    purchase_date: date = None
) -> Tuple[float, float]:
    """
    Calculate tax on debt fund gains.
    
    Note: Post April 2023, debt funds are taxed at slab rate regardless of holding period.
    
    Args:
        gains: Capital gains amount in INR
        is_long_term: Whether gains qualify as LTCG (historical, now ignored for post-2023)
        tax_slab: Investor's tax slab rate
        purchase_date: Date of purchase (to determine pre/post 2023 rules)
    
    Returns:
        Tuple of (tax_amount, taxable_gains)
    """
    if gains <= 0:
        return 0.0, 0.0
    
    # Post April 2023: All debt fund gains taxed at slab rate
    cutoff_date = date(2023, 4, 1)
    
    if purchase_date and purchase_date >= cutoff_date:
        # New rules: slab rate regardless of holding period
        tax = gains * (tax_slab / 100)
    else:
        # Historical rules (for analysis purposes)
        if is_long_term:
            # LTCG was 20% with indexation (simplified: assume 20%)
            tax = gains * 0.20
        else:
            tax = gains * (tax_slab / 100)
    
    return round(tax, 2), round(gains, 2)


def calculate_total_tax(
    gains: float,
    fund_type: str,
    purchase_date: date,
    redemption_date: date,
    tax_slab: float = 30.0,
    ltcg_exemption_used: float = 0.0
) -> Tuple[float, str]:
    """
    Calculate total tax liability for a redemption.
    
    Args:
        gains: Capital gains in INR
        fund_type: Type of fund
        purchase_date: Date of purchase
        redemption_date: Date of redemption
        tax_slab: Investor's tax slab (for debt funds)
        ltcg_exemption_used: LTCG exemption already used this year
    
    Returns:
        Tuple of (tax_amount, tax_type_description)
    """
    if gains <= 0:
        return 0.0, "No tax (no gains)"
    
    tax_fund_type = classify_fund_type(fund_type)
    is_ltcg = is_long_term_holding(purchase_date, redemption_date, fund_type)
    
    if tax_fund_type == 'equity':
        available_exemption = max(0, TaxRates.EQUITY_LTCG_EXEMPTION - ltcg_exemption_used)
        tax, _ = calculate_equity_tax(gains, is_ltcg, available_exemption)
        
        if is_ltcg:
            tax_type = f"Equity LTCG @ {TaxRates.EQUITY_LTCG_RATE}% (exempt up to ₹{TaxRates.EQUITY_LTCG_EXEMPTION:,})"
        else:
            tax_type = f"Equity STCG @ {TaxRates.EQUITY_STCG_RATE}%"
    else:
        tax, _ = calculate_debt_tax(gains, is_ltcg, tax_slab, purchase_date)
        tax_type = f"Debt fund @ {tax_slab}% slab rate"
    
    return round(tax, 2), tax_type


def calculate_post_tax_value(
    current_value: float,
    total_invested: float,
    fund_type: str,
    avg_purchase_date: date,
    redemption_date: date,
    tax_slab: float = 30.0
) -> Tuple[float, float]:
    """
    Calculate post-tax portfolio value.
    
    Args:
        current_value: Current portfolio value
        total_invested: Total amount invested (cost basis)
        fund_type: Type of fund
        avg_purchase_date: Weighted average purchase date
        redemption_date: Assumed redemption date
        tax_slab: Investor's tax slab
    
    Returns:
        Tuple of (post_tax_value, tax_liability)
    """
    gains = current_value - total_invested
    
    if gains <= 0:
        return current_value, 0.0
    
    tax, _ = calculate_total_tax(
        gains=gains,
        fund_type=fund_type,
        purchase_date=avg_purchase_date,
        redemption_date=redemption_date,
        tax_slab=tax_slab
    )
    
    post_tax_value = current_value - tax
    return round(post_tax_value, 2), round(tax, 2)
