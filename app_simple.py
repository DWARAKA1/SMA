import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import yfinance as yf
from trading_engine_simple import SimpleTradingEngine

st.set_page_config(
    page_title="Simple Day Trading System",
    page_icon="📈",
    layout="wide"
)

def main():
    st.title("📈 Simple Day Trading System")
    st.markdown("---")
    
    # Sidebar
    with st.sidebar:
        st.header("Configuration")
        
        symbols = st.multiselect(
            "Select Stocks",
            options=['AAPL', 'GOOGL', 'MSFT', 'TSLA', 'AMZN', 'NVDA'],
            default=['AAPL', 'GOOGL', 'MSFT']
        )
        
        initial_capital = st.number_input(
            "Initial Capital ($)",
            min_value=10000,
            value=100000,
            step=10000
        )
        
        if st.button("Initialize System"):
            st.session_state.engine = SimpleTradingEngine(symbols, initial_capital)
            st.success("System initialized!")
    
    if 'engine' not in st.session_state:
        st.info("Please configure and initialize the system.")
        return
    
    engine = st.session_state.engine
    
    # Main tabs
    tab1, tab2, tab3 = st.tabs(["📊 Dashboard", "🔮 Predictions", "📈 Trading"])
    
    with tab1:
        # Portfolio metrics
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
            total_positions = sum(engine.positions.values())
            st.metric("Total Positions", total_positions)
        
        # Current positions
        if engine.positions:
            st.subheader("Current Positions")
            positions_data = []
            
            for symbol, shares in engine.positions.items():
                if shares > 0:
                    try:
                        current_price = yf.Ticker(symbol).history(period='1d')['Close'].iloc[-1]
                        value = shares * current_price
                        positions_data.append({
                            'Symbol': symbol,
                            'Shares': shares,
                            'Price': f"${current_price:.2f}",
                            'Value': f"${value:.2f}"
                        })
                    except Exception:
                        pass
            
            if positions_data:
                st.dataframe(pd.DataFrame(positions_data))
        
        # Stock chart
        if symbols:
            selected_symbol = st.selectbox("Select Symbol for Chart", symbols)
            
            try:
                data = yf.Ticker(selected_symbol).history(period='3mo')
                
                fig = go.Figure()
                fig.add_trace(go.Candlestick(
                    x=data.index,
                    open=data['Open'],
                    high=data['High'],
                    low=data['Low'],
                    close=data['Close'],
                    name=selected_symbol
                ))
                
                fig.update_layout(
                    title=f"{selected_symbol} Price Chart",
                    height=500
                )
                
                st.plotly_chart(fig, use_container_width=True)
            except Exception as e:
                st.error(f"Could not load chart for {selected_symbol}: {e}")
    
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
                    trades_df = pd.DataFrame(trades)
                    st.dataframe(trades_df)
                else:
                    st.info("No trades executed")
        
        # Manual trading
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

if __name__ == "__main__":
    main()