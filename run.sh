#!/bin/bash

# ZabiSafe - Quick Start Guide
# Run this to start the website locally

echo "🛡️  ZabiSafe Cybersecurity Platform"
echo "======================================"
echo ""

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv .venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source .venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Initialize database and start server
echo ""
echo "Starting ZabiSafe on http://localhost:5000"
echo "Press CTRL+C to stop the server"
echo ""

python app.py
