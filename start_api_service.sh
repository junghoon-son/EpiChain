#!/bin/bash

# EpiChain API Service Startup Script
echo "🚀 Starting EpiChain API Service..."
echo "=================================================="

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found. Please run:"
    echo "   python -m venv venv"
    echo "   ./.venv/bin/pip install -r requirements.txt"
    exit 1
fi

# Start the API service using virtual environment Python
echo "✅ Using virtual environment Python"
echo "🌐 Starting API service on http://localhost:8000"
echo "📊 Canvas protocol should use: http://localhost:8000/api/report"
echo "=================================================="
echo "Press Ctrl+C to stop the service"

# Start the API service
./.venv/bin/python epichain_api_service.py
