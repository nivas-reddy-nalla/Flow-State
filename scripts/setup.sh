#!/bin/bash

# FlowState Environment Setup Script

set -e

echo "🚀 Setting up FlowState development environment..."

# Check for required tools
echo "📋 Checking prerequisites..."

# Check Python 3
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not installed"
    exit 1
fi
echo "✅ Python 3 found"

# Check Node.js
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is required but not installed"
    exit 1
fi
echo "✅ Node.js found"

# Check Rust and Cargo
if ! command -v cargo &> /dev/null; then
    echo "❌ Rust/Cargo is required but not installed"
    echo "Install from: https://rustup.rs/"
    exit 1
fi
echo "✅ Rust/Cargo found"

# Setup Python backend
echo "🐍 Setting up Python backend..."
cd backend

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✅ Created Python virtual environment"
fi

# Activate virtual environment and install dependencies
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
echo "✅ Python dependencies installed"

cd ..

# Setup Node.js frontend
echo "⚛️  Setting up React/Tauri frontend..."
cd app

# Install Node.js dependencies
npm install
echo "✅ Node.js dependencies installed"

cd ..

echo "🎉 FlowState development environment setup complete!"
echo ""
echo "Next steps:"
echo "  1. Run './scripts/dev.sh' to start the development environment"
echo "  2. Check backend/README.md and app/README.md for more details"
