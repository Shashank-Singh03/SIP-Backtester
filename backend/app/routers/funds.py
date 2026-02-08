"""
Funds API Router.
Endpoints for fund list and NAV history.
"""

import logging
from typing import Optional
from datetime import date
from fastapi import APIRouter, HTTPException, Query

from app.models.schemas import FundInfo, FundListResponse, NAVDataPoint, NAVHistoryResponse, FundType
from app.data.loader import nav_loader

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/funds", response_model=FundListResponse)
async def list_funds():
    """Get list of available mutual funds."""
    try:
        funds_data = nav_loader.get_funds()
        
        funds = [
            FundInfo(
                fund_id=f["fund_id"],
                fund_name=f["fund_name"],
                fund_type=FundType(f["fund_type"]),
                expense_ratio=f.get("expense_ratio", 1.5)
            )
            for f in funds_data
        ]
        
        return FundListResponse(funds=funds, count=len(funds))
    
    except Exception as e:
        logger.error(f"Error listing funds: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/funds/{fund_id}", response_model=FundInfo)
async def get_fund(fund_id: str):
    """Get fund information by ID."""
    fund_info = nav_loader.get_fund_info(fund_id)
    
    if not fund_info:
        raise HTTPException(status_code=404, detail=f"Fund not found: {fund_id}")
    
    return FundInfo(
        fund_id=fund_info["fund_id"],
        fund_name=fund_info["fund_name"],
        fund_type=FundType(fund_info["fund_type"]),
        expense_ratio=fund_info.get("expense_ratio", 1.5)
    )


@router.get("/funds/{fund_id}/nav", response_model=NAVHistoryResponse)
async def get_fund_nav_history(
    fund_id: str,
    start_date: Optional[date] = Query(None, description="Start date for NAV history"),
    end_date: Optional[date] = Query(None, description="End date for NAV history")
):
    """Get NAV history for a fund."""
    fund_info = nav_loader.get_fund_info(fund_id)
    if not fund_info:
        raise HTTPException(status_code=404, detail=f"Fund not found: {fund_id}")
    
    nav_df = nav_loader.get_fund_nav_history(fund_id, start_date, end_date)
    
    if nav_df.empty:
        raise HTTPException(status_code=404, detail=f"No NAV data found for fund: {fund_id}")
    
    nav_history = [
        NAVDataPoint(date=row['date'], nav=row['nav'])
        for _, row in nav_df.iterrows()
    ]
    
    return NAVHistoryResponse(
        fund_id=fund_id,
        fund_name=fund_info["fund_name"],
        nav_history=nav_history,
        start_date=nav_df['date'].min(),
        end_date=nav_df['date'].max()
    )
