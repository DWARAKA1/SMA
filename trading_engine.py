import numpy as np
import pandas as pd
import yfinance as yf
from sklearn.preprocessing import MinMaxScaler
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout
import pandas_ta as ta
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

class AdvancedTradingEngine:
    def __init__(self, symbols=['AAPL', 'GOOGL', 'MSFT'], initial_capital=100000):
        self.symbols = symbols
        self.capital = initial_capital
        self.positions = {}
        self.scaler = MinMaxScaler()
        self.models = {}
        self.lookback = 60
        
    def fetch_data(self, symbol, period='1y'):
        """Fetch stock data with technical indicators"""
        stock = yf.Ticker(symbol)
        data = stock.history(period=period, interval='1d')
        
        # Technical indicators
        data['RSI'] = ta.rsi(data['Close'], length=14)
        macd = ta.macd(data['Close'])
        data['MACD'] = macd['MACD_12_26_9']
        data['MACD_signal'] = macd['MACDs_12_26_9']
        bb = ta.bbands(data['Close'], length=20)
        data['BB_upper'] = bb['BBU_20_2.0']
        data['BB_middle'] = bb['BBM_20_2.0']
        data['BB_lower'] = bb['BBL_20_2.0']
        data['SMA_20'] = ta.sma(data['Close'], length=20)
        data['EMA_12'] = ta.ema(data['Close'], length=12)
        data['Volume_SMA'] = ta.sma(data['Volume'], length=20)
        
        # Price features
        data['Price_Change'] = data['Close'].pct_change()
        data['Volatility'] = data['Price_Change'].rolling(20).std()
        data['High_Low_Ratio'] = data['High'] / data['Low']
        
        return data.dropna()
    
    def prepare_lstm_data(self, data):
        """Prepare data for LSTM model"""
        features = ['Close', 'Volume', 'RSI', 'MACD', 'BB_upper', 'BB_lower', 
                   'SMA_20', 'EMA_12', 'Volatility', 'High_Low_Ratio']
        
        scaled_data = self.scaler.fit_transform(data[features])
        
        X, y = [], []
        for i in range(self.lookback, len(scaled_data)):
            X.append(scaled_data[i-self.lookback:i])
            y.append(scaled_data[i, 0])  # Predict Close price
            
        return np.array(X), np.array(y)
    
    def build_lstm_model(self, input_shape):
        """Build advanced LSTM model"""
        model = Sequential([
            LSTM(100, return_sequences=True, input_shape=input_shape),
            Dropout(0.2),
            LSTM(100, return_sequences=True),
            Dropout(0.2),
            LSTM(50),
            Dropout(0.2),
            Dense(25),
            Dense(1)
        ])
        model.compile(optimizer='adam', loss='mse', metrics=['mae'])
        return model
    
    def train_model(self, symbol):
        """Train LSTM model for symbol"""
        data = self.fetch_data(symbol)
        X, y = self.prepare_lstm_data(data)
        
        # Split data
        split = int(0.8 * len(X))
        X_train, X_test = X[:split], X[split:]
        y_train, y_test = y[:split], y[split:]
        
        # Build and train model
        model = self.build_lstm_model((X_train.shape[1], X_train.shape[2]))
        model.fit(X_train, y_train, epochs=50, batch_size=32, verbose=0)
        
        self.models[symbol] = model
        return model
    
    def predict_price(self, symbol, days_ahead=1):
        """Predict future price using LSTM"""
        if symbol not in self.models:
            self.train_model(symbol)
            
        data = self.fetch_data(symbol)
        features = ['Close', 'Volume', 'RSI', 'MACD', 'BB_upper', 'BB_lower', 
                   'SMA_20', 'EMA_12', 'Volatility', 'High_Low_Ratio']
        
        scaled_data = self.scaler.transform(data[features])
        last_sequence = scaled_data[-self.lookback:].reshape(1, self.lookback, -1)
        
        prediction = self.models[symbol].predict(last_sequence, verbose=0)
        
        # Inverse transform to get actual price
        dummy = np.zeros((1, len(features)))
        dummy[0, 0] = prediction[0, 0]
        actual_prediction = self.scaler.inverse_transform(dummy)[0, 0]
        
        return actual_prediction
    
    def calculate_signals(self, symbol):
        """Generate trading signals using multiple indicators"""
        data = self.fetch_data(symbol, '3mo')
        current_price = data['Close'].iloc[-1]
        
        # Technical signals
        rsi_signal = 1 if data['RSI'].iloc[-1] < 30 else (-1 if data['RSI'].iloc[-1] > 70 else 0)
        macd_signal = 1 if data['MACD'].iloc[-1] > data['MACD_signal'].iloc[-1] else -1
        bb_signal = 1 if current_price < data['BB_lower'].iloc[-1] else (-1 if current_price > data['BB_upper'].iloc[-1] else 0)
        
        # Price prediction signal
        predicted_price = self.predict_price(symbol)
        price_signal = 1 if predicted_price > current_price * 1.02 else (-1 if predicted_price < current_price * 0.98 else 0)
        
        # Combine signals
        total_signal = (rsi_signal + macd_signal + bb_signal + price_signal * 2) / 5
        
        return {
            'signal': total_signal,
            'current_price': current_price,
            'predicted_price': predicted_price,
            'rsi': data['RSI'].iloc[-1],
            'confidence': abs(total_signal)
        }
    
    def calculate_position_size(self, symbol, signal_strength):
        """Calculate position size based on Kelly Criterion and risk management"""
        max_risk_per_trade = 0.02  # 2% max risk per trade
        base_position_size = self.capital * max_risk_per_trade
        
        # Adjust based on signal strength and volatility
        data = self.fetch_data(symbol, '1mo')
        volatility = data['Close'].pct_change().std()
        
        position_size = base_position_size * signal_strength / volatility
        return min(position_size, self.capital * 0.1)  # Max 10% of capital per trade
    
    def execute_trade(self, symbol, action, quantity, price):
        """Execute trade and update positions"""
        if action == 'BUY':
            cost = quantity * price
            if cost <= self.capital:
                self.capital -= cost
                self.positions[symbol] = self.positions.get(symbol, 0) + quantity
                return True
        elif action == 'SELL':
            if self.positions.get(symbol, 0) >= quantity:
                revenue = quantity * price
                self.capital += revenue
                self.positions[symbol] -= quantity
                return True
        return False
    
    def run_strategy(self):
        """Main trading strategy execution"""
        trades = []
        
        for symbol in self.symbols:
            signals = self.calculate_signals(symbol)
            
            if signals['confidence'] > 0.6:  # High confidence threshold
                current_position = self.positions.get(symbol, 0)
                
                if signals['signal'] > 0.3 and current_position == 0:  # Strong buy signal
                    position_size = self.calculate_position_size(symbol, signals['confidence'])
                    shares = int(position_size / signals['current_price'])
                    
                    if self.execute_trade(symbol, 'BUY', shares, signals['current_price']):
                        trades.append({
                            'symbol': symbol,
                            'action': 'BUY',
                            'shares': shares,
                            'price': signals['current_price'],
                            'timestamp': datetime.now(),
                            'signal_strength': signals['signal']
                        })
                
                elif signals['signal'] < -0.3 and current_position > 0:  # Strong sell signal
                    if self.execute_trade(symbol, 'SELL', current_position, signals['current_price']):
                        trades.append({
                            'symbol': symbol,
                            'action': 'SELL',
                            'shares': current_position,
                            'price': signals['current_price'],
                            'timestamp': datetime.now(),
                            'signal_strength': signals['signal']
                        })
        
        return trades
    
    def get_portfolio_value(self):
        """Calculate current portfolio value"""
        total_value = self.capital
        
        for symbol, shares in self.positions.items():
            if shares > 0:
                current_price = yf.Ticker(symbol).history(period='1d')['Close'].iloc[-1]
                total_value += shares * current_price
                
        return total_value
    
    def backtest(self, start_date, end_date):
        """Backtest the strategy"""
        results = []
        
        for symbol in self.symbols:
            data = yf.Ticker(symbol).history(start=start_date, end=end_date)
            
            for i in range(60, len(data)):  # Start after lookback period
                # Simulate daily trading decisions
                current_data = data.iloc[:i+1]
                # Add backtesting logic here
                
        return results

if __name__ == "__main__":
    # Initialize trading engine
    engine = AdvancedTradingEngine(['AAPL', 'GOOGL', 'MSFT', 'TSLA'])
    
    # Train models
    print("Training models...")
    for symbol in engine.symbols:
        engine.train_model(symbol)
    
    # Run strategy
    print("Executing trading strategy...")
    trades = engine.run_strategy()
    
    # Display results
    print(f"\nPortfolio Value: ${engine.get_portfolio_value():,.2f}")
    print(f"Available Capital: ${engine.capital:,.2f}")
    print(f"Positions: {engine.positions}")
    
    if trades:
        print("\nRecent Trades:")
        for trade in trades:
            print(f"{trade['action']} {trade['shares']} shares of {trade['symbol']} at ${trade['price']:.2f}")