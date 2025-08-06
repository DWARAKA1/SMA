import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime
import yfinance as yf

# Simple trading engine without external dependencies
class SimpleTradingEngine:
    def __init__(self, symbols=['AAPL', 'GOOGL', 'MSFT'], initial_capital=100000):
        self.symbols = symbols
        self.capital = initial_capital
        self.positions = {}
        
    def fetch_data(self, symbol, period='1y'):
        stock = yf.Ticker(symbol)
        data = stock.history(period=period, interval='1d')
        
        # Simple technical indicators
        data['SMA_20'] = data['Close'].rolling(window=20).mean()
        data['SMA_50'] = data['Close'].rolling(window=50).mean()
        data['RSI'] = self.calculate_rsi(data['Close'])
        data['MACD'] = self.calculate_macd(data['Close'])
        data['BB_upper'], data['BB_lower'] = self.calculate_bollinger_bands(data['Close'])
        data['Price_Change'] = data['Close'].pct_change()
        data['Volatility'] = data['Price_Change'].rolling(20).std()
        
        return data.dropna()
    
    def calculate_rsi(self, prices, window=14):
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
        rs = gain / loss
        return 100 - (100 / (1 + rs))
    
    def calculate_macd(self, prices, fast=12, slow=26):
        ema_fast = prices.ewm(span=fast).mean()
        ema_slow = prices.ewm(span=slow).mean()
        return ema_fast - ema_slow
    
    def calculate_bollinger_bands(self, prices, window=20, num_std=2):
        sma = prices.rolling(window=window).mean()
        std = prices.rolling(window=window).std()
        upper_band = sma + (std * num_std)
        lower_band = sma - (std * num_std)
        return upper_band, lower_band
    
    def predict_price(self, symbol):
        data = self.fetch_data(symbol, '3mo')
        current_price = data['Close'].iloc[-1]
        short_ma = data['SMA_20'].iloc[-1]
        long_ma = data['SMA_50'].iloc[-1]
        
        if short_ma > long_ma:
            predicted_price = current_price * 1.02
        else:
            predicted_price = current_price * 0.98
            
        return predicted_price
    
    def calculate_signals(self, symbol):
        data = self.fetch_data(symbol, '3mo')
        current_price = data['Close'].iloc[-1]
        
        rsi = data['RSI'].iloc[-1]
        macd = data['MACD'].iloc[-1]
        bb_upper = data['BB_upper'].iloc[-1]
        bb_lower = data['BB_lower'].iloc[-1]
        
        rsi_signal = 1 if rsi < 30 else (-1 if rsi > 70 else 0)
        macd_signal = 1 if macd > 0 else -1
        bb_signal = 1 if current_price < bb_lower else (-1 if current_price > bb_upper else 0)
        
        predicted_price = self.predict_price(symbol)
        price_signal = 1 if predicted_price > current_price * 1.01 else (-1 if predicted_price < current_price * 0.99 else 0)
        
        total_signal = (rsi_signal + macd_signal + bb_signal + price_signal) / 4
        
        return {
            'signal': total_signal,
            'current_price': current_price,
            'predicted_price': predicted_price,
            'rsi': rsi,
            'confidence': abs(total_signal)
        }
    
    def execute_trade(self, symbol, action, quantity, price):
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
        trades = []
        for symbol in self.symbols:
            signals = self.calculate_signals(symbol)
            
            if signals['confidence'] > 0.5:
                current_position = self.positions.get(symbol, 0)
                
                if signals['signal'] > 0.3 and current_position == 0:
                    position_size = self.capital * 0.02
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
        total_value = self.capital
        for symbol, shares in self.positions.items():
            if shares > 0:
                current_price = yf.Ticker(symbol).history(period='1d')['Close'].iloc[-1]
                total_value += shares * current_price
        return total_value

st.set_page_config(page_title="Day Trading System", page_icon="📈", layout="wide")

def main():
    st.title("📈 Advanced Day Trading System")
    st.markdown("---")
    
    with st.sidebar:
        st.header("Configuration")
        symbols = st.multiselect(
            "Select Stocks",
            options=['AAPL', 'GOOGL', 'MSFT', 'TSLA', 'AMZN', 'NVDA'],
            default=['AAPL', 'GOOGL', 'MSFT']
        )
        
        initial_capital = st.number_input("Initial Capital ($)", min_value=10000, value=100000, step=10000)
        
        if st.button("Initialize System"):
            st.session_state.engine = SimpleTradingEngine(symbols, initial_capital)
            st.success("System initialized!")
    
    if 'engine' not in st.session_state:
        st.info("Please configure and initialize the system.")
        return
    
    engine = st.session_state.engine
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Dashboard", "🔮 Predictions", "📈 Trading", "⚠️ Problems"])
    
    with tab1:
        col1, col2, col3, col4 = st.columns(4)
        portfolio_value = engine.get_portfolio_value()
        pnl = portfolio_value - initial_capital
        
        with col1:
            st.metric("Portfolio Value", f"${portfolio_value:,.2f}")
        with col2:
            st.metric("Available Capital", f"${engine.capital:,.2f}")
        with col3:
            st.metric("P&L", f"${pnl:,.2f}", delta=f"{pnl/initial_capital*100:.2f}%")
        with col4:
            st.metric("Total Positions", sum(engine.positions.values()))
        
        if engine.positions:
            st.subheader("Current Positions")
            positions_data = []
            for symbol, shares in engine.positions.items():
                if shares > 0:
                    try:
                        current_price = yf.Ticker(symbol).history(period='1d')['Close'].iloc[-1]
                        positions_data.append({
                            'Symbol': symbol,
                            'Shares': shares,
                            'Price': f"${current_price:.2f}",
                            'Value': f"${shares * current_price:.2f}"
                        })
                    except Exception:
                        pass
            if positions_data:
                st.dataframe(pd.DataFrame(positions_data))
        
        if symbols:
            selected_symbol = st.selectbox("Select Symbol for Chart", symbols)
            try:
                data = yf.Ticker(selected_symbol).history(period='3mo')
                fig = go.Figure()
                fig.add_trace(go.Candlestick(
                    x=data.index, open=data['Open'], high=data['High'],
                    low=data['Low'], close=data['Close'], name=selected_symbol
                ))
                fig.update_layout(title=f"{selected_symbol} Price Chart", height=500)
                st.plotly_chart(fig, use_container_width=True)
            except Exception as e:
                st.error(f"Could not load chart: {e}")
    
    with tab2:
        st.header("Price Predictions")
        if st.button("Generate Predictions"):
            predictions = {}
            for symbol in engine.symbols:
                try:
                    signals = engine.calculate_signals(symbol)
                    predictions[symbol] = signals
                except Exception as e:
                    st.error(f"Error predicting {symbol}: {e}")
            
            if predictions:
                pred_data = []
                for symbol, pred in predictions.items():
                    change_pct = (pred['predicted_price'] - pred['current_price']) / pred['current_price'] * 100
                    pred_data.append({
                        'Symbol': symbol,
                        'Current': f"${pred['current_price']:.2f}",
                        'Predicted': f"${pred['predicted_price']:.2f}",
                        'Change %': f"{change_pct:.2f}%",
                        'Signal': f"{pred['signal']:.3f}",
                        'RSI': f"{pred['rsi']:.1f}"
                    })
                st.dataframe(pd.DataFrame(pred_data))
    
    with tab3:
        st.header("Live Trading")
        if st.button("Execute Strategy", type="primary"):
            with st.spinner("Executing strategy..."):
                trades = engine.run_strategy()
                if trades:
                    st.success(f"Executed {len(trades)} trades!")
                    st.dataframe(pd.DataFrame(trades))
                else:
                    st.info("No trades executed")
        
        st.subheader("Manual Trading")
        col1, col2, col3 = st.columns(3)
        with col1:
            trade_symbol = st.selectbox("Symbol", engine.symbols)
        with col2:
            trade_action = st.selectbox("Action", ["BUY", "SELL"])
        with col3:
            trade_quantity = st.number_input("Quantity", min_value=1, value=10)
        
        if st.button("Execute Manual Trade"):
            try:
                current_price = yf.Ticker(trade_symbol).history(period='1d')['Close'].iloc[-1]
                success = engine.execute_trade(trade_symbol, trade_action, trade_quantity, current_price)
                if success:
                    st.success(f"Trade executed: {trade_action} {trade_quantity} {trade_symbol}")
                else:
                    st.error("Trade failed")
            except Exception as e:
                st.error(f"Could not execute trade: {e}")
    
    with tab4:
        st.header("⚠️ Common Problems & Solutions")
        
        with st.expander("🔧 Installation Issues"):
            st.markdown("""
            **Problem**: ModuleNotFoundError
            
            **Solutions**:
            1. Install missing packages: `pip install streamlit yfinance pandas plotly numpy`
            2. Use: `pip install -r requirements.txt`
            3. Check virtual environment is activated
            """)
        
        with st.expander("📊 Data Loading Issues"):
            st.markdown("""
            **Problem**: Cannot load stock data
            
            **Solutions**:
            1. Check internet connection
            2. Try different symbols
            3. Yahoo Finance may have rate limits - wait and retry
            """)
        
        with st.expander("🛠️ System Diagnostics"):
            st.markdown("**System Status:**")
            try:
                test_data = yf.Ticker('AAPL').history(period='1d')
                st.success("✅ Yahoo Finance API: Working")
            except:
                st.error("❌ Yahoo Finance API: Failed")
            
            if 'engine' in st.session_state:
                st.success("✅ Trading Engine: Initialized")
                st.info(f"Symbols: {st.session_state.engine.symbols}")
                st.info(f"Capital: ${st.session_state.engine.capital:,.2f}")
            else:
                st.warning("⚠️ Trading Engine: Not Initialized")

if __name__ == "__main__":
    main()