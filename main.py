#!/usr/bin/env python3
"""
Advanced Day Trading System
Main execution script for the trading system
"""

from trading_engine import AdvancedTradingEngine
from risk_manager import RiskManager
from backtester import Backtester
from sentiment_analyzer import SentimentAnalyzer
import pandas as pd
from datetime import datetime, timedelta
import json

class TradingSystem:
    def __init__(self, symbols=['AAPL', 'GOOGL', 'MSFT', 'TSLA'], initial_capital=100000):
        self.engine = AdvancedTradingEngine(symbols, initial_capital)
        self.risk_manager = RiskManager()
        self.backtester = Backtester(initial_capital)
        self.sentiment_analyzer = SentimentAnalyzer()
        self.symbols = symbols
        
    def run_live_trading(self):
        """Run live trading session"""
        print("=== Advanced Day Trading System ===")
        print(f"Initial Capital: ${self.engine.capital:,.2f}")
        print(f"Symbols: {', '.join(self.symbols)}")
        print("-" * 50)
        
        # Train models for all symbols
        print("Training prediction models...")
        for symbol in self.symbols:
            print(f"Training model for {symbol}...")
            self.engine.train_model(symbol)
        
        # Get market sentiment
        print("\nAnalyzing market sentiment...")
        market_sentiment = self.sentiment_analyzer.get_market_sentiment(self.symbols)
        print(f"Market Sentiment: {market_sentiment:.3f}")
        
        # Execute trading strategy
        print("\nExecuting trading strategy...")
        trades = self.engine.run_strategy()
        
        # Risk check
        portfolio_value = self.engine.get_portfolio_value()
        risk_check = self.risk_manager.check_risk_limits(self.engine.positions, portfolio_value)
        
        # Display results
        self.display_results(trades, portfolio_value, risk_check, market_sentiment)
        
        return trades
    
    def run_backtest(self, start_date='2023-01-01', end_date='2024-01-01'):
        """Run historical backtest"""
        print(f"\n=== Backtesting ({start_date} to {end_date}) ===")
        
        # Run backtest
        results = self.backtester.run_backtest(
            self.engine, self.symbols, start_date, end_date
        )
        
        # Display backtest results
        if results:
            print(f"Total Return: {results['total_return']:.2%}")
            print(f"Annualized Return: {results['annualized_return']:.2%}")
            print(f"Volatility: {results['volatility']:.2%}")
            print(f"Sharpe Ratio: {results['sharpe_ratio']:.2f}")
            print(f"Max Drawdown: {results['max_drawdown']:.2%}")
            print(f"Win Rate: {results['win_rate']:.2%}")
            print(f"Total Trades: {results['total_trades']}")
        
        return results
    
    def display_results(self, trades, portfolio_value, risk_check, market_sentiment):
        """Display trading session results"""
        print("\n=== Trading Session Results ===")
        print(f"Portfolio Value: ${portfolio_value:,.2f}")
        print(f"Available Capital: ${self.engine.capital:,.2f}")
        print(f"Market Sentiment: {market_sentiment:.3f}")
        
        if self.engine.positions:
            print("\nCurrent Positions:")
            for symbol, shares in self.engine.positions.items():
                if shares > 0:
                    print(f"  {symbol}: {shares} shares")
        
        if trades:
            print(f"\nTrades Executed ({len(trades)}):")
            for trade in trades:
                print(f"  {trade['action']} {trade['shares']} {trade['symbol']} @ ${trade['price']:.2f}")
        else:
            print("\nNo trades executed this session")
        
        print(f"\nRisk Status: {'✓ Within Limits' if risk_check['within_limits'] else '⚠ Risk Exceeded'}")
        print(f"Current Risk: {risk_check['current_risk']:.2%}")
        
    def get_predictions(self):
        """Get price predictions for all symbols"""
        predictions = {}
        
        for symbol in self.symbols:
            try:
                current_signals = self.engine.calculate_signals(symbol)
                predictions[symbol] = {
                    'current_price': current_signals['current_price'],
                    'predicted_price': current_signals['predicted_price'],
                    'signal_strength': current_signals['signal'],
                    'confidence': current_signals['confidence'],
                    'rsi': current_signals['rsi']
                }
            except Exception as e:
                print(f"Error getting prediction for {symbol}: {e}")
                
        return predictions
    
    def save_session_data(self, filename=None):
        """Save session data to file"""
        if not filename:
            filename = f"trading_session_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        session_data = {
            'timestamp': datetime.now().isoformat(),
            'portfolio_value': self.engine.get_portfolio_value(),
            'capital': self.engine.capital,
            'positions': self.engine.positions,
            'predictions': self.get_predictions()
        }
        
        with open(filename, 'w') as f:
            json.dump(session_data, f, indent=2)
        
        print(f"Session data saved to {filename}")

def main():
    """Main execution function"""
    # Initialize trading system
    symbols = ['AAPL', 'GOOGL', 'MSFT', 'TSLA', 'AMZN']
    system = TradingSystem(symbols, initial_capital=100000)
    
    print("Choose an option:")
    print("1. Run Live Trading")
    print("2. Run Backtest")
    print("3. Get Predictions Only")
    print("4. Run Both Live Trading and Backtest")
    
    choice = input("Enter choice (1-4): ").strip()
    
    if choice == '1':
        trades = system.run_live_trading()
        system.save_session_data()
        
    elif choice == '2':
        results = system.run_backtest()
        
    elif choice == '3':
        predictions = system.get_predictions()
        print("\n=== Price Predictions ===")
        for symbol, pred in predictions.items():
            print(f"{symbol}:")
            print(f"  Current: ${pred['current_price']:.2f}")
            print(f"  Predicted: ${pred['predicted_price']:.2f}")
            print(f"  Signal: {pred['signal_strength']:.3f}")
            print(f"  Confidence: {pred['confidence']:.3f}")
            
    elif choice == '4':
        # Run backtest first
        results = system.run_backtest()
        
        # Then run live trading
        trades = system.run_live_trading()
        system.save_session_data()
    
    else:
        print("Invalid choice")

if __name__ == "__main__":
    main()