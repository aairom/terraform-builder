#!/bin/bash

# Terraform Builder - Startup Script
# This script sets up and starts the Terraform Builder application

echo "🏗️  Terraform Builder - Starting Application"
echo "=============================================="

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Error: Python 3 is not installed"
    echo "Please install Python 3.8 or higher"
    exit 1
fi

# Check Python version
PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
echo "✓ Python version: $PYTHON_VERSION"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "❌ Failed to create virtual environment"
        exit 1
    fi
    echo "✓ Virtual environment created"
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install/upgrade dependencies
echo "📥 Installing dependencies..."
pip install --upgrade pip > /dev/null 2>&1
pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "❌ Failed to install dependencies"
    exit 1
fi
echo "✓ Dependencies installed"

# Set environment variables
export FLASK_APP=backend/app.py
export FLASK_ENV=development
export PORT=5002
export DEBUG=True

# Start the application
echo ""
echo "🚀 Starting Terraform Builder..."
echo "=============================================="
echo "Server will be available at: http://localhost:5002"
echo "Press Ctrl+C to stop the server"
echo ""

python3 backend/app.py

# Made with Bob
