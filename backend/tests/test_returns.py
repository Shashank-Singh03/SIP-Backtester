"""
Tests for Returns calculation module.
"""

import pytest
import pandas as pd
from datetime import date
from app.services.returns import (
    calculate_cagr,
    calculate_absolute_returns,
    xirr,
    calculate_volatility,
    calculate_max_drawdown
)


class TestCalculateCagr:
    """Tests for CAGR calculation."""
    
    def test_basic_cagr(self):
        """Test basic CAGR calculation."""
        # Double in 7 years = ~10.41% CAGR
        cagr = calculate_cagr(100000, 200000, 7)
        assert abs(cagr - 10.41) < 0.1
    
    def test_triple_in_5_years(self):
        """Test tripling investment."""
        # Triple in 5 years = ~24.57% CAGR
        cagr = calculate_cagr(100000, 300000, 5)
        assert abs(cagr - 24.57) < 0.1
    
    def test_loss_cagr(self):
        """Test negative CAGR for losses."""
        cagr = calculate_cagr(100000, 80000, 2)
        assert cagr < 0
    
    def test_zero_initial_value_raises_error(self):
        """Test zero initial value raises error."""
        with pytest.raises(ValueError):
            calculate_cagr(0, 100000, 5)
    
    def test_zero_years_raises_error(self):
        """Test zero years raises error."""
        with pytest.raises(ValueError):
            calculate_cagr(100000, 200000, 0)


class TestAbsoluteReturns:
    """Tests for absolute returns calculation."""
    
    def test_positive_returns(self):
        """Test positive returns."""
        abs_ret, pct = calculate_absolute_returns(100000, 150000)
        assert abs_ret == 50000
        assert pct == 50.0
    
    def test_negative_returns(self):
        """Test negative returns."""
        abs_ret, pct = calculate_absolute_returns(100000, 80000)
        assert abs_ret == -20000
        assert pct == -20.0
    
    def test_zero_returns(self):
        """Test zero returns."""
        abs_ret, pct = calculate_absolute_returns(100000, 100000)
        assert abs_ret == 0
        assert pct == 0


class TestXirr:
    """Tests for XIRR calculation."""
    
    def test_simple_xirr(self):
        """Test XIRR with simple cashflows."""
        cashflows = [
            (date(2023, 1, 1), -100000),
            (date(2024, 1, 1), 115000)
        ]
        result = xirr(cashflows)
        # Should be approximately 15%
        assert abs(result - 15.0) < 1.0
    
    def test_sip_xirr(self):
        """Test XIRR with SIP-like cashflows."""
        cashflows = [
            (date(2023, 1, 1), -10000),
            (date(2023, 2, 1), -10000),
            (date(2023, 3, 1), -10000),
            (date(2023, 4, 1), -10000),
            (date(2023, 5, 1), -10000),
            (date(2023, 6, 1), -10000),
            (date(2023, 7, 1), 65000)  # Final value
        ]
        result = xirr(cashflows)
        # Should be positive
        assert result > 0
    
    def test_insufficient_cashflows(self):
        """Test XIRR with insufficient cashflows."""
        with pytest.raises(ValueError):
            xirr([(date(2023, 1, 1), -10000)])


class TestVolatility:
    """Tests for volatility calculation."""
    
    def test_stable_nav(self):
        """Test volatility with stable NAV."""
        nav = pd.Series([100, 100, 100, 100, 100])
        vol = calculate_volatility(nav)
        assert vol == 0.0
    
    def test_volatile_nav(self):
        """Test volatility with fluctuating NAV."""
        nav = pd.Series([100, 110, 95, 115, 90, 120])
        vol = calculate_volatility(nav)
        assert vol > 0
    
    def test_single_value(self):
        """Test volatility with single value."""
        nav = pd.Series([100])
        vol = calculate_volatility(nav)
        assert vol == 0.0


class TestMaxDrawdown:
    """Tests for max drawdown calculation."""
    
    def test_no_drawdown(self):
        """Test with monotonically increasing NAV."""
        nav = pd.Series([100, 110, 120, 130, 140])
        dd = calculate_max_drawdown(nav)
        assert dd == 0.0
    
    def test_simple_drawdown(self):
        """Test simple drawdown calculation."""
        nav = pd.Series([100, 120, 100, 110])  # 20% drawdown from 120 to 100
        dd = calculate_max_drawdown(nav)
        assert abs(dd - (-16.67)) < 0.5  # ~16.67% drawdown
