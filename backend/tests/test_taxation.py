"""
Tests for Taxation module.
"""

import pytest
from datetime import date
from app.services.taxation import (
    classify_fund_type,
    is_long_term_holding,
    calculate_equity_tax,
    calculate_debt_tax,
    calculate_total_tax,
    calculate_post_tax_value,
    TaxRates
)


class TestClassifyFundType:
    """Tests for fund type classification."""
    
    def test_equity_funds(self):
        """Test equity fund classification."""
        assert classify_fund_type("equity") == "equity"
        assert classify_fund_type("EQUITY") == "equity"
        assert classify_fund_type("equity_large") == "equity"
        assert classify_fund_type("elss") == "equity"
        assert classify_fund_type("index") == "equity"
    
    def test_debt_funds(self):
        """Test debt fund classification."""
        assert classify_fund_type("debt") == "debt"
        assert classify_fund_type("liquid") == "debt"
        assert classify_fund_type("corporate_bond") == "debt"
    
    def test_hybrid_funds(self):
        """Test hybrid fund classification as equity."""
        assert classify_fund_type("hybrid") == "equity"
        assert classify_fund_type("aggressive_hybrid") == "equity"


class TestLongTermHolding:
    """Tests for long-term holding classification."""
    
    def test_equity_less_than_1_year(self):
        """Test equity held less than 1 year is short-term."""
        result = is_long_term_holding(
            date(2023, 1, 1),
            date(2023, 6, 1),
            "equity"
        )
        assert result is False
    
    def test_equity_more_than_1_year(self):
        """Test equity held more than 1 year is long-term."""
        result = is_long_term_holding(
            date(2023, 1, 1),
            date(2024, 2, 1),
            "equity"
        )
        assert result is True
    
    def test_equity_exactly_1_year(self):
        """Test equity held exactly 1 year is long-term."""
        result = is_long_term_holding(
            date(2023, 1, 1),
            date(2024, 1, 1),
            "equity"
        )
        assert result is True
    
    def test_debt_less_than_3_years(self):
        """Test debt held less than 3 years is short-term."""
        result = is_long_term_holding(
            date(2023, 1, 1),
            date(2025, 6, 1),
            "debt"
        )
        assert result is False


class TestEquityTax:
    """Tests for equity fund taxation."""
    
    def test_stcg_tax(self):
        """Test STCG at 20%."""
        tax, taxable = calculate_equity_tax(100000, is_long_term=False)
        assert tax == 20000  # 20% of 100000
        assert taxable == 100000
    
    def test_ltcg_below_exemption(self):
        """Test LTCG below exemption limit."""
        tax, taxable = calculate_equity_tax(100000, is_long_term=True)
        assert tax == 0  # Below 1.25L exemption
        assert taxable == 0
    
    def test_ltcg_above_exemption(self):
        """Test LTCG above exemption limit."""
        tax, taxable = calculate_equity_tax(200000, is_long_term=True)
        # 200000 - 125000 = 75000 taxable at 12.5%
        expected_tax = 75000 * 0.125
        assert tax == expected_tax
    
    def test_no_tax_on_zero_gains(self):
        """Test no tax on zero gains."""
        tax, taxable = calculate_equity_tax(0, is_long_term=True)
        assert tax == 0


class TestDebtTax:
    """Tests for debt fund taxation."""
    
    def test_debt_at_slab_rate(self):
        """Test debt taxed at slab rate."""
        tax, taxable = calculate_debt_tax(
            100000,
            is_long_term=True,
            tax_slab=30.0,
            purchase_date=date(2024, 1, 1)
        )
        assert tax == 30000  # 30% of 100000
    
    def test_lower_slab_rate(self):
        """Test debt at lower slab rate."""
        tax, taxable = calculate_debt_tax(
            100000,
            is_long_term=True,
            tax_slab=20.0,
            purchase_date=date(2024, 1, 1)
        )
        assert tax == 20000


class TestCalculateTotalTax:
    """Tests for total tax calculation."""
    
    def test_equity_ltcg_total(self):
        """Test total tax for equity LTCG."""
        tax, desc = calculate_total_tax(
            gains=200000,
            fund_type="equity",
            purchase_date=date(2022, 1, 1),
            redemption_date=date(2024, 1, 1),
            tax_slab=30.0
        )
        assert tax > 0
        assert "LTCG" in desc
    
    def test_no_gains_no_tax(self):
        """Test no tax when no gains."""
        tax, desc = calculate_total_tax(
            gains=0,
            fund_type="equity",
            purchase_date=date(2022, 1, 1),
            redemption_date=date(2024, 1, 1)
        )
        assert tax == 0
        assert "no gains" in desc.lower()


class TestPostTaxValue:
    """Tests for post-tax value calculation."""
    
    def test_post_tax_value_with_gains(self):
        """Test post-tax value when there are gains."""
        # Gains of 200000 (above 125000 exemption) should trigger LTCG tax
        post_tax, tax = calculate_post_tax_value(
            current_value=700000,
            total_invested=500000,
            fund_type="equity",
            avg_purchase_date=date(2022, 1, 1),
            redemption_date=date(2024, 1, 1)
        )
        assert post_tax < 700000  # Should be less due to tax
        assert tax > 0
    
    def test_post_tax_value_no_gains(self):
        """Test post-tax value with no gains."""
        post_tax, tax = calculate_post_tax_value(
            current_value=100000,
            total_invested=100000,
            fund_type="equity",
            avg_purchase_date=date(2022, 1, 1),
            redemption_date=date(2024, 1, 1)
        )
        assert post_tax == 100000
        assert tax == 0
