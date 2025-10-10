#!/bin/bash

# FlowState Development Startup Script

set -e

echo "🚀 Starting FlowState development environment..."

# Function to clean up background processes
cleanup() {
    echo "🛑 Shutting down development environment..."
    # Kill background processes
    jobs -p | xargs -r kill
    exit 0
}

# Set up cleanup on script exit
trap cleanup SIGINT SIGTERM EXIT

# Check if setup has been run
if [ ! -d "backend/venv" ]; then
    echo "❌ Backend virtual environment not found. Please run './scripts/setup.sh' first."
    exit 1
fi

if [ ! -d "app/node_modules" ]; then
    echo "❌ Frontend dependencies not found. Please run './scripts/setup.sh' first."
    exit 1
fi

# Start Python backend in background
echo "🐍 Starting Python backend..."
cd backend
source venv/bin/activate

# Start the Python IPC server
python main/ipc_server.py &
BACKEND_PID=$!
echo "✅ Python backend started (PID: $BACKEND_PID)"

cd ..

# Start Tauri development server
echo "⚛️  Starting Tauri development server..."
cd app

# Start Tauri dev server (this will also start the React dev server)
npm run tauri dev &
TAURI_PID=$!
echo "✅ Tauri development server started (PID: $TAURI_PID)"

echo ""
echo "🎉 FlowState development environment is running!"
echo ""
echo "Backend: Python IPC server running"
echo "Frontend: Tauri + React development server running"
echo ""
echo "Press Ctrl+C to stop all services"

# Wait for background processes
wait
