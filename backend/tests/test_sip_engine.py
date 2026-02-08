"""
Tests for SIP Engine module.
"""

import pytest
from datetime import date
from app.services.sip_engine import (
    generate_sip_dates,
    calculate_units_purchased,
    simulate_sip,
    calculate_expense_ratio_drag,
    get_investment_cashflows
)


class TestGenerateSipDates:
    """Tests for SIP date generation."""
    
    def test_monthly_sip_dates(self):
        """Test monthly SIP date generation."""
        start = date(2023, 1, 1)
        end = date(2023, 6, 1)
        dates = generate_sip_dates(start, end, "monthly")
        
        assert len(dates) == 6
        assert dates[0] == date(2023, 1, 1)
        assert dates[-1] == date(2023, 6, 1)
    
    def test_weekly_sip_dates(self):
        """Test weekly SIP date generation."""
        start = date(2023, 1, 1)
        end = date(2023, 1, 29)
        dates = generate_sip_dates(start, end, "weekly")
        
        assert len(dates) == 5
    
    def test_quarterly_sip_dates(self):
        """Test quarterly SIP date generation."""
        start = date(2023, 1, 1)
        end = date(2023, 12, 31)
        dates = generate_sip_dates(start, end, "quarterly")
        
        assert len(dates) == 4
    
    def test_invalid_frequency(self):
        """Test invalid frequency raises error."""
        with pytest.raises(ValueError):
            generate_sip_dates(date(2023, 1, 1), date(2023, 12, 31), "daily")


class TestCalculateUnitsPurchased:
    """Tests for unit purchase calculation."""
    
    def test_basic_calculation(self):
        """Test basic unit calculation."""
        units = calculate_units_purchased(nav=100.0, amount=10000.0)
        assert units == 100.0
    
    def test_fractional_units(self):
        """Test fractional unit calculation."""
        units = calculate_units_purchased(nav=33.33, amount=10000.0)
        assert abs(units - 300.03) < 0.01
    
    def test_zero_nav_raises_error(self):
        """Test zero NAV raises error."""
        with pytest.raises(ValueError):
            calculate_units_purchased(nav=0, amount=10000)
    
    def test_negative_amount_raises_error(self):
        """Test negative amount raises error."""
        with pytest.raises(ValueError):
            calculate_units_purchased(nav=100, amount=-10000)


class TestSimulateSip:
    """Tests for SIP simulation."""
    
    def test_simulation_basic(self):
        """Test basic SIP simulation."""
        dates = [date(2023, 1, 1), date(2023, 2, 1), date(2023, 3, 1)]
        nav_values = {
            date(2023, 1, 1): 100.0,
            date(2023, 2, 1): 110.0,
            date(2023, 3, 1): 105.0
        }
        
        def nav_lookup(dt):
            return nav_values.get(dt)
        
        result = simulate_sip(dates, nav_lookup, 10000.0)
        
        assert len(result) == 3
        assert result['cumulative_invested'].iloc[-1] == 30000.0
        # Units: 100 + 90.91 + 95.24 = 286.15
        assert abs(result['cumulative_units'].iloc[-1] - 286.15) < 0.1
    
    def test_simulation_skips_missing_nav(self):
        """Test simulation skips dates with no NAV."""
        dates = [date(2023, 1, 1), date(2023, 2, 1)]
        
        def nav_lookup(dt):
            return 100.0 if dt == date(2023, 1, 1) else None
        
        result = simulate_sip(dates, nav_lookup, 10000.0)
        
        assert len(result) == 1


class TestExpenseRatioDrag:
    """Tests for expense ratio drag calculation."""
    
    def test_expense_drag_calculation(self):
        """Test expense ratio drag calculation."""
        import pandas as pd
        
        sip_df = pd.DataFrame({
            'date': [date(2023, 1, 1), date(2023, 2, 1)],
            'amount': [10000, 10000]
        })
        
        drag = calculate_expense_ratio_drag(sip_df, 1.5, date(2024, 1, 1))
        
        # Approximate daily drag over ~365 days
        assert drag > 0
        assert drag < 1000  # Should be reasonable


class TestGetInvestmentCashflows:
    """Tests for cashflow extraction."""
    
    def test_cashflow_signs(self):
        """Test cashflows have correct signs."""
        import pandas as pd
        
        sip_df = pd.DataFrame({
            'date': [date(2023, 1, 1), date(2023, 2, 1)],
            'amount': [10000, 10000]
        })
        
        cashflows = get_investment_cashflows(sip_df, 25000, date(2023, 12, 31))
        
        # Investments should be negative
        assert cashflows[0][1] == -10000
        assert cashflows[1][1] == -10000
        # Final value should be positive
        assert cashflows[2][1] == 25000
