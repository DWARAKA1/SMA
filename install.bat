@echo off
echo Installing Advanced Day Trading System...
echo.

echo Creating virtual environment...
python -m venv venv

echo Activating virtual environment...
call venv\Scripts\activate

echo Installing dependencies...
pip install --upgrade pip
pip install -r requirements.txt

echo.
echo Installation complete!
echo.
echo To run the system:
echo   Command Line: python main.py
echo   Web App: streamlit run app.py
echo.
pause