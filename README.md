# Advanced Day Trading System

End-to-end algorithmic trading system with machine learning predictions and risk management.

## Features

- **LSTM Neural Networks** for price prediction
- **Technical Analysis** with 10+ indicators (RSI, MACD, Bollinger Bands)
- **Sentiment Analysis** from news and social media
- **Risk Management** with Kelly Criterion position sizing
- **Backtesting** with comprehensive performance metrics
- **Real-time Trading** execution

## Quick Start

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the system:

**Command Line Interface:**
```bash
python main.py
```

**Web Application:**
```bash
streamlit run app.py
```

3. Choose from options:
   - Live Trading
   - Backtesting
   - Price Predictions
   - Combined Analysis

## Architecture

- `trading_engine.py` - Core LSTM prediction and signal generation
- `risk_manager.py` - Portfolio risk management and position sizing
- `backtester.py` - Historical performance evaluation
- `sentiment_analyzer.py` - News and social sentiment analysis
- `main.py` - System orchestration and user interface
- `app.py` - Streamlit web application dashboard

## Key Algorithms

1. **LSTM Price Prediction**: 3-layer LSTM with dropout for price forecasting
2. **Multi-Signal Strategy**: Combines RSI, MACD, Bollinger Bands, and ML predictions
3. **Kelly Criterion**: Optimal position sizing based on win rate and risk-reward
4. **Risk Management**: 2% max position risk, 5% max portfolio risk

## Performance Metrics

- Total Return, Sharpe Ratio, Max Drawdown
- Win Rate, Profit Factor
- Value at Risk (VaR)
- Real-time portfolio tracking

## Usage Example

```python
from trading_engine import AdvancedTradingEngine

# Initialize with symbols and capital
engine = AdvancedTradingEngine(['AAPL', 'GOOGL'], 100000)

# Train models
engine.train_model('AAPL')

# Get predictions and signals
signals = engine.calculate_signals('AAPL')
predicted_price = engine.predict_price('AAPL')

# Execute strategy
trades = engine.run_strategy()
```

## Risk Warning

This is for educational purposes. Real trading involves significant financial risk.