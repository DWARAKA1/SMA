import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
import yfinance as yf

class Backtester:
    def __init__(self, initial_capital=100000):
        self.initial_capital = initial_capital
        self.results = []
        
    def run_backtest(self, strategy, symbols, start_date, end_date):
        """Run comprehensive backtest"""
        portfolio_values = []
        trades = []
        daily_returns = []
        
        # Get historical data
        data = {}
        for symbol in symbols:
            data[symbol] = yf.Ticker(symbol).history(start=start_date, end=end_date)
        
        current_capital = self.initial_capital
        positions = {}
        
        # Simulate trading day by day
        dates = pd.date_range(start=start_date, end=end_date, freq='D')
        
        for date in dates:
            if date.weekday() >= 5:  # Skip weekends
                continue
                
            daily_portfolio_value = current_capital
            
            # Calculate current portfolio value
            for symbol, shares in positions.items():
                if shares > 0 and date in data[symbol].index:
                    current_price = data[symbol].loc[date, 'Close']
                    daily_portfolio_value += shares * current_price
            
            portfolio_values.append({
                'date': date,
                'portfolio_value': daily_portfolio_value,
                'capital': current_capital,
                'positions': positions.copy()
            })
            
            # Calculate daily return
            if len(portfolio_values) > 1:
                prev_value = portfolio_values[-2]['portfolio_value']
                daily_return = (daily_portfolio_value - prev_value) / prev_value
                daily_returns.append(daily_return)
        
        return self.calculate_metrics(portfolio_values, daily_returns, trades)
    
    def calculate_metrics(self, portfolio_values, daily_returns, trades):
        """Calculate performance metrics"""
        if not portfolio_values or not daily_returns:
            return {}
            
        final_value = portfolio_values[-1]['portfolio_value']
        total_return = (final_value - self.initial_capital) / self.initial_capital
        
        daily_returns = np.array(daily_returns)
        
        metrics = {
            'total_return': total_return,
            'annualized_return': (1 + total_return) ** (252 / len(daily_returns)) - 1,
            'volatility': np.std(daily_returns) * np.sqrt(252),
            'sharpe_ratio': np.mean(daily_returns) / np.std(daily_returns) * np.sqrt(252),
            'max_drawdown': self.calculate_max_drawdown([pv['portfolio_value'] for pv in portfolio_values]),
            'win_rate': self.calculate_win_rate(trades),
            'profit_factor': self.calculate_profit_factor(trades),
            'total_trades': len(trades),
            'final_portfolio_value': final_value
        }
        
        return metrics
    
    def calculate_max_drawdown(self, portfolio_values):
        """Calculate maximum drawdown"""
        peak = np.maximum.accumulate(portfolio_values)
        drawdown = (np.array(portfolio_values) - peak) / peak
        return np.min(drawdown)
    
    def calculate_win_rate(self, trades):
        """Calculate win rate from trades"""
        if not trades:
            return 0
        winning_trades = sum(1 for trade in trades if trade.get('pnl', 0) > 0)
        return winning_trades / len(trades)
    
    def calculate_profit_factor(self, trades):
        """Calculate profit factor"""
        if not trades:
            return 0
        gross_profit = sum(trade.get('pnl', 0) for trade in trades if trade.get('pnl', 0) > 0)
        gross_loss = abs(sum(trade.get('pnl', 0) for trade in trades if trade.get('pnl', 0) < 0))
        return gross_profit / gross_loss if gross_loss > 0 else float('inf')
    
    def plot_results(self, portfolio_values):
        """Plot backtest results"""
        dates = [pv['date'] for pv in portfolio_values]
        values = [pv['portfolio_value'] for pv in portfolio_values]
        
        plt.figure(figsize=(12, 6))
        plt.plot(dates, values, label='Portfolio Value')
        plt.axhline(y=self.initial_capital, color='r', linestyle='--', label='Initial Capital')
        plt.title('Portfolio Performance')
        plt.xlabel('Date')
        plt.ylabel('Portfolio Value ($)')
        plt.legend()
        plt.grid(True)
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.show()
        
        return plt