"""
Simulation API Router.
Endpoints for SIP simulation and comparison.
"""

import logging
from datetime import date
from fastapi import APIRouter, HTTPException
import pandas as pd

from app.models.schemas import (
    SimulationRequest, SimulationResult, ComparisonResponse, 
    FDComparisonResult, FundType
)
from app.data.loader import nav_loader
from app.services import sip_engine, returns, taxation, comparison

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/simulate", response_model=SimulationResult)
async def run_simulation(request: SimulationRequest):
    """
    Run SIP simulation for a fund.
    
    Returns comprehensive results including returns, tax, and volatility.
    """
    try:
        # Get fund info
        fund_info = nav_loader.get_fund_info(request.fund_id)
        if not fund_info:
            raise HTTPException(status_code=404, detail=f"Fund not found: {request.fund_id}")
        
        # Get NAV data
        nav_df = nav_loader.get_fund_nav_history(
            request.fund_id, 
            request.start_date, 
            request.end_date
        )
        
        if nav_df.empty:
            raise HTTPException(
                status_code=400, 
                detail=f"No NAV data available for the specified date range"
            )
        
        # Generate SIP dates
        sip_dates = sip_engine.generate_sip_dates(
            request.start_date,
            request.end_date,
            request.frequency.value
        )
        
        if not sip_dates:
            raise HTTPException(status_code=400, detail="No valid SIP dates in range")
        
        # Create NAV lookup function
        def nav_lookup(dt: date):
            return nav_loader.get_nav_on_date(request.fund_id, dt)
        
        # Run SIP simulation
        expense_ratio = fund_info.get("expense_ratio", 1.5)
        sip_df = sip_engine.simulate_sip(
            sip_dates, nav_lookup, request.sip_amount, expense_ratio
        )
        
        if sip_df.empty:
            raise HTTPException(status_code=400, detail="No valid SIP transactions")
        
        # Get final NAV
        final_nav = nav_loader.get_nav_on_date(request.fund_id, request.end_date)
        if final_nav is None:
            # Use last available NAV
            final_nav = nav_df.iloc[-1]['nav']
        
        # Calculate current value
        total_invested = sip_df['cumulative_invested'].iloc[-1]
        total_units = sip_df['cumulative_units'].iloc[-1]
        current_value = total_units * final_nav
        
        # Calculate returns
        abs_returns, abs_returns_pct = returns.calculate_absolute_returns(
            total_invested, current_value
        )
        
        # Calculate years
        days = (request.end_date - request.start_date).days
        years = days / 365.0
        
        # Calculate CAGR
        cagr = returns.calculate_cagr(total_invested, current_value, years)
        
        # Calculate XIRR
        cashflows = sip_engine.get_investment_cashflows(sip_df, current_value, request.end_date)
        xirr = returns.xirr(cashflows)
        
        # Calculate volatility
        nav_series = pd.Series(nav_df['nav'].values, index=pd.to_datetime(nav_df['date']))
        volatility = returns.calculate_volatility(nav_series)
        
        # Calculate expense ratio drag
        expense_drag = sip_engine.calculate_expense_ratio_drag(
            sip_df, expense_ratio, request.end_date
        )
        
        # Calculate taxation
        avg_purchase_date = sip_df['date'].iloc[len(sip_df)//2]  # Approximate weighted avg
        post_tax_value, tax_liability = taxation.calculate_post_tax_value(
            current_value,
            total_invested,
            fund_info['fund_type'],
            avg_purchase_date,
            request.end_date,
            request.tax_slab
        )
        
        # Post-tax CAGR
        post_tax_cagr = returns.calculate_cagr(total_invested, post_tax_value, years)
        
        return SimulationResult(
            fund_id=request.fund_id,
            fund_name=fund_info['fund_name'],
            fund_type=FundType(fund_info['fund_type']),
            sip_amount=request.sip_amount,
            frequency=request.frequency,
            start_date=request.start_date,
            end_date=request.end_date,
            num_installments=len(sip_df),
            total_invested=round(total_invested, 2),
            current_value=round(current_value, 2),
            absolute_returns=abs_returns,
            absolute_returns_pct=abs_returns_pct,
            cagr=cagr,
            xirr=xirr,
            volatility=volatility,
            post_tax_value=post_tax_value,
            post_tax_cagr=post_tax_cagr,
            tax_liability=tax_liability,
            expense_ratio_drag=round(expense_drag, 2)
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Simulation error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/compare", response_model=ComparisonResponse)
async def compare_with_fd(request: SimulationRequest):
    """
    Run SIP simulation and compare with FD returns.
    """
    # First run simulation
    simulation_result = await run_simulation(request)
    
    # Calculate years
    days = (request.end_date - request.start_date).days
    years = days / 365.0
    
    # Compare with FD
    fd_result = comparison.compare_with_fd(
        total_invested=simulation_result.total_invested,
        mf_current_value=simulation_result.current_value,
        mf_post_tax_value=simulation_result.post_tax_value,
        years=years,
        num_installments=simulation_result.num_installments,
        frequency=request.frequency.value,
        tax_slab=request.tax_slab
    )
    
    return ComparisonResponse(
        simulation=simulation_result,
        fd_comparison=FDComparisonResult(
            fd_rate=fd_result["fd_rate"],
            fd_final_value=fd_result["fd_final_value"],
            fd_post_tax_value=fd_result["fd_post_tax_value"],
            fd_post_tax_cagr=fd_result["fd_post_tax_cagr"],
            mf_advantage=fd_result["mf_advantage"],
            mf_advantage_pct=fd_result["mf_advantage_pct"]
        )
    )
