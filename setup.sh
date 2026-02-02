#!/bin/bash

# Setup script for X-ray Image Search System
# For Linux/Mac users

echo "======================================"
echo " X-Ray Image Search - Setup Script"
echo "======================================"
echo ""

# Check Python version
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python version: $python_version"

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install -r requirements.txt

# Check Kaggle API
if [ ! -f ~/.kaggle/kaggle.json ]; then
    echo ""
    echo "WARNING: Kaggle API credentials not found!"
    echo "Please download kaggle.json from https://www.kaggle.com/settings/account"
    echo "and place it in ~/.kaggle/kaggle.json"
    echo ""
    exit 1
fi

# Run setup
echo ""
echo "Running setup (this may take 10-30 minutes)..."
python3 setup.py

echo ""
echo "======================================"
echo " Setup Complete!"
echo "======================================"
echo ""
echo "To start the application:"
echo "  streamlit run app.py"
echo ""
