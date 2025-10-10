#!/bin/bash

# FlowState Production Build Script

set -e

echo "🏗️  Building FlowState for production..."

# Check if setup has been run
if [ ! -d "backend/venv" ]; then
    echo "❌ Backend virtual environment not found. Please run './scripts/setup.sh' first."
    exit 1
fi

if [ ! -d "app/node_modules" ]; then
    echo "❌ Frontend dependencies not found. Please run './scripts/setup.sh' first."
    exit 1
fi

# Build backend (run tests and create distribution)
echo "🐍 Building Python backend..."
cd backend

# Activate virtual environment
source venv/bin/activate

# Run backend tests
echo "🧪 Running backend tests..."
python -m pytest tests/ -v

# Create backend distribution
echo "📦 Creating backend distribution..."
python setup.py sdist bdist_wheel

echo "✅ Backend build complete"
cd ..

# Build frontend (Tauri application)
echo "⚛️  Building Tauri application..."
cd app

# Run frontend tests
echo "🧪 Running frontend tests..."
npm run test

# Build Tauri application for production
echo "📦 Building Tauri application..."
npm run tauri build

echo "✅ Frontend build complete"
cd ..

echo ""
echo "🎉 FlowState production build complete!"
echo ""
echo "Build artifacts:"
echo "  - Backend: backend/dist/"
echo "  - Frontend: app/src-tauri/target/release/"
echo ""
echo "Installation packages:"
echo "  - macOS: app/src-tauri/target/release/bundle/dmg/"
echo "  - Linux: app/src-tauri/target/release/bundle/deb/ (or rpm/)"
echo "  - Windows: app/src-tauri/target/release/bundle/msi/"
