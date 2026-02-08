"""
NAV data loader and validator.
Handles loading historical NAV data from CSV files.
"""

import logging
from pathlib import Path
from typing import Dict, List, Optional
from datetime import date
import pandas as pd

logger = logging.getLogger(__name__)

# Path to data directory (relative to backend folder)
DATA_DIR = Path(__file__).parent.parent.parent.parent / "data" / "nav"


class NAVDataLoader:
    """Loads and manages NAV data from CSV files."""
    
    def __init__(self, data_dir: Optional[Path] = None):
        self.data_dir = data_dir or DATA_DIR
        self._nav_data: Optional[pd.DataFrame] = None
        self._funds_cache: Optional[Dict] = None
    
    def load_data(self) -> pd.DataFrame:
        """Load NAV data from CSV files."""
        if self._nav_data is not None:
            return self._nav_data
        
        csv_files = list(self.data_dir.glob("*.csv"))
        if not csv_files:
            logger.warning(f"No CSV files found in {self.data_dir}")
            return pd.DataFrame()
        
        dfs = []
        for csv_file in csv_files:
            try:
                df = pd.read_csv(csv_file, parse_dates=['date'])
                df = self._validate_data(df, csv_file.name)
                dfs.append(df)
                logger.info(f"Loaded {len(df)} records from {csv_file.name}")
            except Exception as e:
                logger.error(f"Error loading {csv_file.name}: {e}")
        
        if dfs:
            self._nav_data = pd.concat(dfs, ignore_index=True)
            self._nav_data = self._nav_data.sort_values(['fund_id', 'date'])
            logger.info(f"Total NAV records loaded: {len(self._nav_data)}")
        else:
            self._nav_data = pd.DataFrame()
        
        return self._nav_data
    
    def _validate_data(self, df: pd.DataFrame, source: str) -> pd.DataFrame:
        """Validate NAV data."""
        required_columns = ['date', 'fund_id', 'fund_name', 'nav', 'fund_type']
        
        missing = set(required_columns) - set(df.columns)
        if missing:
            raise ValueError(f"Missing columns in {source}: {missing}")
        
        # Validate NAV values are positive
        if (df['nav'] <= 0).any():
            invalid_count = (df['nav'] <= 0).sum()
            logger.warning(f"{source}: Found {invalid_count} non-positive NAV values, filtering out")
            df = df[df['nav'] > 0]
        
        # Validate dates
        df['date'] = pd.to_datetime(df['date']).dt.date
        
        # Check for duplicates
        duplicates = df.duplicated(subset=['fund_id', 'date'], keep='first')
        if duplicates.any():
            dup_count = duplicates.sum()
            logger.warning(f"{source}: Found {dup_count} duplicate entries, keeping first")
            df = df[~duplicates]
        
        return df
    
    def get_funds(self) -> List[Dict]:
        """Get list of available funds."""
        if self._funds_cache is not None:
            return self._funds_cache
        
        df = self.load_data()
        if df.empty:
            return []
        
        # Get unique funds with their metadata
        funds_df = df.groupby('fund_id').agg({
            'fund_name': 'first',
            'fund_type': 'first',
            'expense_ratio': 'first' if 'expense_ratio' in df.columns else lambda x: 1.5
        }).reset_index()
        
        if 'expense_ratio' not in funds_df.columns:
            funds_df['expense_ratio'] = 1.5  # Default expense ratio
        
        self._funds_cache = funds_df.to_dict('records')
        return self._funds_cache
    
    def get_fund_nav_history(self, fund_id: str, 
                              start_date: Optional[date] = None,
                              end_date: Optional[date] = None) -> pd.DataFrame:
        """Get NAV history for a specific fund."""
        df = self.load_data()
        if df.empty:
            return pd.DataFrame()
        
        fund_df = df[df['fund_id'] == fund_id].copy()
        
        if start_date:
            fund_df = fund_df[fund_df['date'] >= start_date]
        if end_date:
            fund_df = fund_df[fund_df['date'] <= end_date]
        
        return fund_df.sort_values('date')
    
    def get_nav_on_date(self, fund_id: str, target_date: date) -> Optional[float]:
        """Get NAV for a fund on a specific date (or nearest previous date)."""
        fund_df = self.get_fund_nav_history(fund_id)
        if fund_df.empty:
            return None
        
        # Find exact match or nearest previous date
        eligible = fund_df[fund_df['date'] <= target_date]
        if eligible.empty:
            return None
        
        return eligible.iloc[-1]['nav']
    
    def get_fund_info(self, fund_id: str) -> Optional[Dict]:
        """Get fund information."""
        funds = self.get_funds()
        for fund in funds:
            if fund['fund_id'] == fund_id:
                return fund
        return None


# Global instance
nav_loader = NAVDataLoader()
