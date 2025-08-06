import yfinance as yf
from sklearn.preprocessing import MinMaxScaler
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

class SimpleTradingEngine:
    def __init__(self, symbols=['AAPL', 'GOOGL', 'MSFT'], initial_capital=100000):
        self.symbols = symbols
        self.capital = initial_capital
        self.positions = {}
        self.scaler = MinMaxScaler()
        
    def fetch_data(self, symbol, period='1y'):
        """Fetch stock data with simple technical indicators"""
        stock = yf.Ticker(symbol)
        data = stock.history(period=period, interval='1d')
        
        # Simple technical indicators
        data['SMA_20'] = data['Close'].rolling(window=20).mean()
        data['SMA_50'] = data['Close'].rolling(window=50).mean()
        data['RSI'] = self.calculate_rsi(data['Close'])
        data['MACD'] = self.calculate_macd(data['Close'])
        data['BB_upper'], data['BB_lower'] = self.calculate_bollinger_bands(data['Close'])
        
        # Price features
        data['Price_Change'] = data['Close'].pct_change()
        data['Volatility'] = data['Price_Change'].rolling(20).std()
        
        return data.dropna()
    
    def calculate_rsi(self, prices, window=14):
        """Calculate RSI indicator"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
        rs = gain / loss
        return 100 - (100 / (1 + rs))
    
    def calculate_macd(self, prices, fast=12, slow=26):
        """Calculate MACD indicator"""
        ema_fast = prices.ewm(span=fast).mean()
        ema_slow = prices.ewm(span=slow).mean()
        return ema_fast - ema_slow
    
    def calculate_bollinger_bands(self, prices, window=20, num_std=2):
        """Calculate Bollinger Bands"""
        sma = prices.rolling(window=window).mean()
        std = prices.rolling(window=window).std()
        upper_band = sma + (std * num_std)
        lower_band = sma - (std * num_std)
        return upper_band, lower_band
    
    def predict_price(self, symbol):
        """Simple price prediction using moving averages"""
        data = self.fetch_data(symbol, '3mo')
        current_price = data['Close'].iloc[-1]
        
        # Simple prediction based on trend
        short_ma = data['SMA_20'].iloc[-1]
        long_ma = data['SMA_50'].iloc[-1]
        
        if short_ma > long_ma:
            # Uptrend - predict slight increase
            predicted_price = current_price * 1.02
        else:
            # Downtrend - predict slight decrease
            predicted_price = current_price * 0.98
            
        return predicted_price
    
    def calculate_signals(self, symbol):
        """Generate trading signals"""
        data = self.fetch_data(symbol, '3mo')
        current_price = data['Close'].iloc[-1]
        
        # Technical signals
        rsi = data['RSI'].iloc[-1]
        macd = data['MACD'].iloc[-1]
        bb_upper = data['BB_upper'].iloc[-1]
        bb_lower = data['BB_lower'].iloc[-1]
        
        # Signal calculation
        rsi_signal = 1 if rsi < 30 else (-1 if rsi > 70 else 0)
        macd_signal = 1 if macd > 0 else -1
        bb_signal = 1 if current_price < bb_lower else (-1 if current_price > bb_upper else 0)
        
        # Price prediction signal
        predicted_price = self.predict_price(symbol)
        price_signal = 1 if predicted_price > current_price * 1.01 else (-1 if predicted_price < current_price * 0.99 else 0)
        
        # Combine signals
        total_signal = (rsi_signal + macd_signal + bb_signal + price_signal) / 4
        
        return {
            'signal': total_signal,
            'current_price': current_price,
            'predicted_price': predicted_price,
            'rsi': rsi,
            'confidence': abs(total_signal)
        }
    
    def calculate_position_size(self, symbol, signal_strength):
        """Calculate position size"""
        max_risk_per_trade = 0.02
        base_position_size = self.capital * max_risk_per_trade
        
        data = self.fetch_data(symbol, '1mo')
        volatility = data['Close'].pct_change().std()
        
        position_size = base_position_size * signal_strength / volatility
        return min(position_size, self.capital * 0.1)
    
    def execute_trade(self, symbol, action, quantity, price):
        """Execute trade"""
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
        """Main trading strategy"""
        trades = []
        
        for symbol in self.symbols:
            signals = self.calculate_signals(symbol)
            
            if signals['confidence'] > 0.5:
                current_position = self.positions.get(symbol, 0)
                
                if signals['signal'] > 0.3 and current_position == 0:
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
                
                elif signals['signal'] < -0.3 and current_position > 0:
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
        """Calculate portfolio value"""
        total_value = self.capital
        
        for symbol, shares in self.positions.items():
            if shares > 0:
                current_price = yf.Ticker(symbol).history(period='1d')['Close'].iloc[-1]
                total_value += shares * current_price
                
        return total_value

if __name__ == "__main__":
    engine = SimpleTradingEngine(['AAPL', 'GOOGL', 'MSFT', 'TSLA'])
    
    print("Executing trading strategy...")
    trades = engine.run_strategy()
    
    print(f"\nPortfolio Value: ${engine.get_portfolio_value():,.2f}")
    print(f"Available Capital: ${engine.capital:,.2f}")
    print(f"Positions: {engine.positions}")
    
    if trades:
        print("\nTrades:")
        for trade in trades:
            print(f"{trade['action']} {trade['shares']} shares of {trade['symbol']} at ${trade['price']:.2f}")
    else:
        print("\nNo trades executed")