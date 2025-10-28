#!/bin/bash
# FlowState Health Check Script
# Verifies all components are properly configured and running

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

PROJECT_ROOT="$( cd "$( dirname "${BASH_SOURCE[0]}" )/.." && pwd )"

echo "🏥 FlowState Health Check"
echo "========================="
echo ""

# Track overall status
ALL_CHECKS_PASSED=true

# Function to report status
check_status() {
    local name="$1"
    local status="$2"
    local message="$3"
    
    if [ "$status" = "ok" ]; then
        echo -e "${GREEN}✓${NC} $name: ${GREEN}OK${NC}"
        [ -n "$message" ] && echo "  $message"
    elif [ "$status" = "warn" ]; then
        echo -e "${YELLOW}⚠${NC} $name: ${YELLOW}WARNING${NC}"
        [ -n "$message" ] && echo "  $message"
    else
        echo -e "${RED}✗${NC} $name: ${RED}FAILED${NC}"
        [ -n "$message" ] && echo "  $message"
        ALL_CHECKS_PASSED=false
    fi
}

echo "📋 Checking Prerequisites..."
echo ""

# Check Python
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
    check_status "Python 3" "ok" "Version: $PYTHON_VERSION"
else
    check_status "Python 3" "fail" "Not installed"
fi

# Check Node.js
if command -v node &> /dev/null; then
    NODE_VERSION=$(node --version)
    check_status "Node.js" "ok" "Version: $NODE_VERSION"
else
    check_status "Node.js" "fail" "Not installed"
fi

# Check npm
if command -v npm &> /dev/null; then
    NPM_VERSION=$(npm --version)
    check_status "npm" "ok" "Version: $NPM_VERSION"
else
    check_status "npm" "fail" "Not installed"
fi

# Check Rust
if command -v rustc &> /dev/null; then
    RUST_VERSION=$(rustc --version | awk '{print $2}')
    check_status "Rust" "ok" "Version: $RUST_VERSION"
else
    check_status "Rust" "fail" "Not installed"
fi

# Check Ollama
if command -v ollama &> /dev/null; then
    OLLAMA_VERSION=$(ollama --version 2>&1 | head -1)
    check_status "Ollama" "ok" "$OLLAMA_VERSION"
    
    # Check if Ollama is running
    if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
        check_status "Ollama Service" "ok" "Running on port 11434"
        
        # Check for required models
        if curl -s http://localhost:11434/api/tags 2>/dev/null | grep -q "gpt-oss:20b"; then
            check_status "Ollama Model (gpt-oss:20b)" "ok" "Installed"
        else
            check_status "Ollama Model (gpt-oss:20b)" "warn" "Not installed - run: ollama pull gpt-oss:20b"
        fi
    else
        check_status "Ollama Service" "fail" "Not running - start with: ollama serve"
    fi
else
    check_status "Ollama" "fail" "Not installed"
fi

echo ""
echo "🔧 Checking Project Setup..."
echo ""

# Check Python virtual environment
if [ -d "$PROJECT_ROOT/backend/venv" ]; then
    check_status "Python venv" "ok" "Virtual environment exists"
    
    # Check if requirements are installed
    if [ -f "$PROJECT_ROOT/backend/venv/bin/python" ]; then
        PACKAGES=$("$PROJECT_ROOT/backend/venv/bin/pip" list 2>/dev/null | wc -l)
        if [ "$PACKAGES" -gt 10 ]; then
            check_status "Python Dependencies" "ok" "$PACKAGES packages installed"
        else
            check_status "Python Dependencies" "warn" "Few packages installed - run: pip install -r requirements.txt"
        fi
    fi
else
    check_status "Python venv" "fail" "Not found - run: python3 -m venv backend/venv"
fi

# Check Node modules
if [ -d "$PROJECT_ROOT/app/node_modules" ]; then
    NODE_MODULES_COUNT=$(find "$PROJECT_ROOT/app/node_modules" -maxdepth 1 -type d | wc -l)
    check_status "Node Dependencies" "ok" "$NODE_MODULES_COUNT modules installed"
else
    check_status "Node Dependencies" "fail" "Not found - run: npm install in app/"
fi

# Check configuration
if [ -f "$PROJECT_ROOT/backend/config.yaml" ]; then
    check_status "Configuration File" "ok" "backend/config.yaml exists"
    
    # Check critical config values
    if grep -q "mode: \"deep\"" "$PROJECT_ROOT/backend/config.yaml"; then
        check_status "Processor Mode" "ok" "Set to 'deep' (stable)"
    else
        check_status "Processor Mode" "warn" "Not set to 'deep' - may be unstable"
    fi
else
    check_status "Configuration File" "fail" "backend/config.yaml not found"
fi

# Check database
if [ -f "$PROJECT_ROOT/backend/flowstate.db" ]; then
    DB_SIZE=$(du -h "$PROJECT_ROOT/backend/flowstate.db" | awk '{print $1}')
    check_status "Database" "ok" "Size: $DB_SIZE"
else
    check_status "Database" "warn" "Not initialized - will be created on first run"
fi

# Check logs directory
if [ -d "$PROJECT_ROOT/logs" ]; then
    check_status "Logs Directory" "ok" "logs/ exists"
else
    check_status "Logs Directory" "warn" "Creating logs directory"
    mkdir -p "$PROJECT_ROOT/logs"
fi

echo ""
echo "🌐 Checking Connectivity..."
echo ""

# Check Ollama API
if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    check_status "Ollama API" "ok" "Responding on localhost:11434"
else
    check_status "Ollama API" "fail" "Not accessible"
fi

echo ""
echo "📊 Summary"
echo "=========="
echo ""

if [ "$ALL_CHECKS_PASSED" = true ]; then
    echo -e "${GREEN}✓ All critical checks passed!${NC}"
    echo ""
    echo "You're ready to run FlowState:"
    echo "  ./start.sh"
    exit 0
else
    echo -e "${RED}✗ Some checks failed${NC}"
    echo ""
    echo "Please fix the issues above before running FlowState."
    echo "Refer to QUICKSTART.md for setup instructions."
    exit 1
fi

