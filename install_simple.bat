@echo off
echo Installing Simple Day Trading System...
echo.

echo Creating virtual environment...
python -m venv venv

echo Activating virtual environment...
call venv\Scripts\activate

echo Upgrading pip...
python -m pip install --upgrade pip

echo Installing core dependencies...
pip install numpy pandas yfinance streamlit plotly scikit-learn

echo.
echo Installation complete!
echo.
echo To run:
echo   streamlit run app_simple.py
echo.
pause