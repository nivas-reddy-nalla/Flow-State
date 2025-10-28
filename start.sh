#!/bin/bash
set -e

echo "🚀 FlowState Startup Script"
echo "============================"
echo ""

# Detect project root
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_ROOT="$SCRIPT_DIR"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check prerequisites
echo "📋 Checking prerequisites..."
echo ""

# Check Python 3
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}✗ Python 3 is not installed${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Python 3 found:${NC} $(python3 --version)"

# Check Node.js
if ! command -v node &> /dev/null; then
    echo -e "${RED}✗ Node.js is not installed${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Node.js found:${NC} $(node --version)"

# Check npm
if ! command -v npm &> /dev/null; then
    echo -e "${RED}✗ npm is not installed${NC}"
    exit 1
fi
echo -e "${GREEN}✓ npm found:${NC} $(npm --version)"

# Check Ollama
if ! command -v ollama &> /dev/null; then
    echo -e "${YELLOW}⚠ Ollama not found - install from https://ollama.ai${NC}"
    echo "  LLM processing will not work without Ollama"
else
    echo -e "${GREEN}✓ Ollama found${NC}"
    
    # Check if Ollama is running
    if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
        echo -e "${GREEN}✓ Ollama is running${NC}"
    else
        echo -e "${YELLOW}⚠ Ollama is not running - starting it...${NC}"
        echo "  Run 'ollama serve' in a separate terminal if this fails"
    fi
fi

echo ""
echo "🔧 Setting up backend..."

# Setup Python virtual environment if needed
cd "$PROJECT_ROOT/backend"
if [ ! -d "venv" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment and install dependencies
source venv/bin/activate
echo "Installing Python dependencies..."
pip install -q --upgrade pip
pip install -q -r requirements.txt

echo -e "${GREEN}✓ Backend setup complete${NC}"
echo ""

# Setup frontend
echo "🎨 Setting up frontend..."
cd "$PROJECT_ROOT/app"

if [ ! -d "node_modules" ]; then
    echo "Installing Node dependencies..."
    npm install
fi

echo -e "${GREEN}✓ Frontend setup complete${NC}"
echo ""

# Check for required Ollama models
cd "$PROJECT_ROOT/backend"
source venv/bin/activate

echo "🤖 Checking Ollama models..."
if curl -s http://localhost:11434/api/tags 2>/dev/null | grep -q "gpt-oss:20b"; then
    echo -e "${GREEN}✓ gpt-oss:20b model found${NC}"
else
    echo -e "${YELLOW}⚠ gpt-oss:20b model not found${NC}"
    echo "  Installing model (this may take a while)..."
    ollama pull gpt-oss:20b
fi

echo ""
echo "✅ All prerequisites met!"
echo ""
echo "🚀 Starting FlowState..."
echo ""
echo "The app will open in a new window."
echo "Backend logs will appear below."
echo ""
echo "Press Ctrl+C to stop"
echo ""
echo "─────────────────────────────────────────────"
echo ""

# Launch the app
cd "$PROJECT_ROOT/app"
npm run tauri dev
