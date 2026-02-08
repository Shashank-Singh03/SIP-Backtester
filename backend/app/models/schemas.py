"""
Pydantic schemas for API request/response models.
"""

from datetime import date
from typing import Optional, List
from enum import Enum
from pydantic import BaseModel, Field, field_validator


class Frequency(str, Enum):
    """SIP frequency options."""
    MONTHLY = "monthly"
    WEEKLY = "weekly"
    QUARTERLY = "quarterly"


class FundType(str, Enum):
    """Mutual fund type for tax classification."""
    EQUITY = "equity"
    DEBT = "debt"
    HYBRID = "hybrid"


class GoalHorizon(str, Enum):
    """Investment goal horizon buckets."""
    SHORT = "short"      # < 3 years
    MEDIUM = "medium"    # 3-7 years
    LONG = "long"        # > 7 years


# ============ Fund Schemas ============

class FundInfo(BaseModel):
    """Basic fund information."""
    fund_id: str
    fund_name: str
    fund_type: FundType
    expense_ratio: float = Field(ge=0, le=5.0, description="Expense ratio in percentage")


class FundListResponse(BaseModel):
    """Response for fund list endpoint."""
    funds: List[FundInfo]
    count: int


class NAVDataPoint(BaseModel):
    """Single NAV data point."""
    date: date
    nav: float = Field(gt=0)


class NAVHistoryResponse(BaseModel):
    """Response for NAV history endpoint."""
    fund_id: str
    fund_name: str
    nav_history: List[NAVDataPoint]
    start_date: date
    end_date: date


# ============ Simulation Schemas ============

class SimulationRequest(BaseModel):
    """Request for SIP simulation."""
    fund_id: str
    sip_amount: float = Field(gt=0, description="SIP amount in INR")
    frequency: Frequency = Frequency.MONTHLY
    start_date: date
    end_date: date
    tax_slab: float = Field(default=30.0, ge=0, le=42.74, description="Tax slab rate in percentage")
    
    @field_validator('end_date')
    @classmethod
    def end_date_after_start(cls, v, info):
        if 'start_date' in info.data and v <= info.data['start_date']:
            raise ValueError('end_date must be after start_date')
        return v


class SimulationResult(BaseModel):
    """SIP simulation result."""
    fund_id: str
    fund_name: str
    fund_type: FundType
    
    # Investment details
    sip_amount: float
    frequency: Frequency
    start_date: date
    end_date: date
    num_installments: int
    
    # Returns
    total_invested: float
    current_value: float
    absolute_returns: float
    absolute_returns_pct: float
    
    # Performance metrics
    cagr: float = Field(description="CAGR in percentage")
    xirr: float = Field(description="XIRR in percentage")
    volatility: float = Field(description="Annualized volatility in percentage")
    
    # Post-tax returns
    post_tax_value: float
    post_tax_cagr: float
    tax_liability: float
    
    # Expense impact
    expense_ratio_drag: float = Field(description="Total expense ratio drag in INR")


# ============ Comparison Schemas ============

class FDComparisonResult(BaseModel):
    """FD comparison result."""
    fd_rate: float = Field(description="FD interest rate in percentage")
    fd_final_value: float
    fd_post_tax_value: float
    fd_post_tax_cagr: float
    
    mf_advantage: float = Field(description="MF returns minus FD returns")
    mf_advantage_pct: float


class ComparisonResponse(BaseModel):
    """Full comparison response."""
    simulation: SimulationResult
    fd_comparison: FDComparisonResult


# ============ Rebalance Schemas ============

class CurrentAllocation(BaseModel):
    """Current portfolio allocation."""
    equity_pct: float = Field(ge=0, le=100)
    debt_pct: float = Field(ge=0, le=100)
    
    @field_validator('debt_pct')
    @classmethod
    def allocations_sum_to_100(cls, v, info):
        if 'equity_pct' in info.data:
            total = info.data['equity_pct'] + v
            if abs(total - 100) > 0.01:
                raise ValueError('Allocations must sum to 100%')
        return v


class RebalanceRequest(BaseModel):
    """Request for rebalance suggestion."""
    goal_horizon: GoalHorizon
    current_allocation: CurrentAllocation
    portfolio_value: float = Field(gt=0)
    risk_tolerance: str = Field(default="moderate", pattern="^(low|moderate|high)$")


class RebalanceSuggestion(BaseModel):
    """Rebalance suggestion response."""
    goal_horizon: GoalHorizon
    current_allocation: CurrentAllocation
    target_allocation: CurrentAllocation
    
    needs_rebalance: bool
    equity_change_pct: float = Field(description="Change needed in equity allocation")
    debt_change_pct: float = Field(description="Change needed in debt allocation")
    
    equity_amount_change: float = Field(description="Amount to buy/sell in equity")
    debt_amount_change: float = Field(description="Amount to buy/sell in debt")
    
    rationale: str
