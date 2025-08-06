import numpy as np
import pandas as pd
from datetime import datetime, timedelta

class RiskManager:
    def __init__(self, max_portfolio_risk=0.05, max_position_risk=0.02):
        self.max_portfolio_risk = max_portfolio_risk  # 5% max portfolio risk
        self.max_position_risk = max_position_risk    # 2% max position risk
        self.stop_loss_pct = 0.03  # 3% stop loss
        self.take_profit_pct = 0.06  # 6% take profit
        
    def calculate_var(self, returns, confidence_level=0.05):
        """Calculate Value at Risk"""
        return np.percentile(returns, confidence_level * 100)
    
    def calculate_sharpe_ratio(self, returns, risk_free_rate=0.02):
        """Calculate Sharpe ratio"""
        excess_returns = returns - risk_free_rate/252
        return np.mean(excess_returns) / np.std(excess_returns) * np.sqrt(252)
    
    def calculate_max_drawdown(self, portfolio_values):
        """Calculate maximum drawdown"""
        peak = np.maximum.accumulate(portfolio_values)
        drawdown = (portfolio_values - peak) / peak
        return np.min(drawdown)
    
    def position_sizing_kelly(self, win_rate, avg_win, avg_loss):
        """Kelly Criterion for position sizing"""
        if avg_loss == 0:
            return 0
        kelly_fraction = win_rate - ((1 - win_rate) * avg_win / avg_loss)
        return max(0, min(kelly_fraction, 0.25))  # Cap at 25%
    
    def check_risk_limits(self, current_positions, portfolio_value):
        """Check if current positions exceed risk limits"""
        total_exposure = sum(abs(pos) for pos in current_positions.values())
        portfolio_risk = total_exposure / portfolio_value
        
        return {
            'within_limits': portfolio_risk <= self.max_portfolio_risk,
            'current_risk': portfolio_risk,
            'max_risk': self.max_portfolio_risk
        }
    
    def calculate_stop_loss(self, entry_price, position_type='long'):
        """Calculate stop loss price"""
        if position_type == 'long':
            return entry_price * (1 - self.stop_loss_pct)
        else:
            return entry_price * (1 + self.stop_loss_pct)
    
    def calculate_take_profit(self, entry_price, position_type='long'):
        """Calculate take profit price"""
        if position_type == 'long':
            return entry_price * (1 + self.take_profit_pct)
        else:
            return entry_price * (1 - self.take_profit_pct)