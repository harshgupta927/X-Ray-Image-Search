@echo off
REM Setup script for X-ray Image Search System
REM For Windows users

echo ======================================
echo  X-Ray Image Search - Setup Script
echo ======================================
echo.

REM Check Python version
python --version
echo.

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt

REM Check Kaggle API
if not exist "%USERPROFILE%\.kaggle\kaggle.json" (
    echo.
    echo WARNING: Kaggle API credentials not found!
    echo Please download kaggle.json from https://www.kaggle.com/settings/account
    echo and place it in %USERPROFILE%\.kaggle\kaggle.json
    echo.
    pause
    exit /b 1
)

REM Run setup
echo.
echo Running setup (this may take 10-30 minutes)...
python setup.py

echo.
echo ======================================
echo  Setup Complete!
echo ======================================
echo.
echo To start the application:
echo   streamlit run app.py
echo.
pause
