#!/bin/bash
# Automated Microsoft BitNet.cpp Setup for FlowState
# 
# This script sets up the BitNet.cpp framework for ultra-fast 1.58-bit LLM inference
# Requirements: cmake >= 3.22, clang >= 18

set -e  # Exit on error

echo "========================================================================"
echo "FlowState - Microsoft BitNet.cpp Setup"
echo "========================================================================"
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Project root
PROJECT_ROOT="/Users/nivasreddy.n/Desktop/FlowState"
BITNET_DIR="$PROJECT_ROOT/BitNet"

# Check if BitNet directory exists
if [ ! -d "$BITNET_DIR" ]; then
    echo -e "${RED}✗ BitNet directory not found at: $BITNET_DIR${NC}"
    echo "  Please run from FlowState project root after cloning BitNet"
    exit 1
fi

cd "$BITNET_DIR"

# Step 1: Check dependencies
echo -e "${YELLOW}Step 1: Checking dependencies...${NC}"

# Check cmake
if ! command -v cmake &> /dev/null; then
    echo -e "${RED}✗ cmake not found${NC}"
    echo ""
    echo "Please install cmake first:"
    echo "  macOS:  brew install cmake"
    echo "  Linux:  apt-get install cmake (or yum install cmake)"
    exit 1
fi

CMAKE_VERSION=$(cmake --version | head -n1 | cut -d' ' -f3)
echo -e "${GREEN}✓ cmake found: v$CMAKE_VERSION${NC}"

# Check clang
if ! command -v clang &> /dev/null; then
    echo -e "${YELLOW}⚠ clang not found, will use system compiler${NC}"
else
    CLANG_VERSION=$(clang --version | head -n1 | cut -d' ' -f3)
    echo -e "${GREEN}✓ clang found: v$CLANG_VERSION${NC}"
fi

# Step 2: Check if model already exists
echo ""
echo -e "${YELLOW}Step 2: Checking BitNet model...${NC}"

if [ -f "$BITNET_DIR/models/BitNet-b1.58-2B-4T/ggml-model-i2_s.gguf" ]; then
    echo -e "${GREEN}✓ Model already downloaded${NC}"
else
    echo -e "${YELLOW}Model not found, will be downloaded during setup${NC}"
fi

# Step 3: Build BitNet.cpp
echo ""
echo -e "${YELLOW}Step 3: Building BitNet.cpp inference framework...${NC}"
echo "This may take 5-15 minutes depending on your system..."

python setup_env.py -md models/BitNet-b1.58-2B-4T -q i2_s

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ BitNet.cpp built successfully${NC}"
else
    echo -e "${RED}✗ Build failed${NC}"
    exit 1
fi

# Step 4: Verify installation
echo ""
echo -e "${YELLOW}Step 4: Verifying installation...${NC}"

if [ -f "$BITNET_DIR/build/bin/llama-cli" ]; then
    echo -e "${GREEN}✓ BitNet binary found${NC}"
else
    echo -e "${RED}✗ BitNet binary not found${NC}"
    exit 1
fi

if [ -f "$BITNET_DIR/models/BitNet-b1.58-2B-4T/ggml-model-i2_s.gguf" ]; then
    MODEL_SIZE=$(du -h "$BITNET_DIR/models/BitNet-b1.58-2B-4T/ggml-model-i2_s.gguf" | cut -f1)
    echo -e "${GREEN}✓ BitNet model ready ($MODEL_SIZE)${NC}"
else
    echo -e "${RED}✗ BitNet model not found${NC}"
    exit 1
fi

# Step 5: Test inference
echo ""
echo -e "${YELLOW}Step 5: Testing BitNet inference...${NC}"

TEST_OUTPUT=$(python run_inference.py \
    -m models/BitNet-b1.58-2B-4T/ggml-model-i2_s.gguf \
    -p "Categorize this: writing code" \
    -n 10 \
    -temp 0.1 2>&1)

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ BitNet inference test passed${NC}"
else
    echo -e "${RED}✗ BitNet inference test failed${NC}"
    echo "$TEST_OUTPUT"
    exit 1
fi

# Step 6: Update FlowState config
echo ""
echo -e "${YELLOW}Step 6: Configuration instructions...${NC}"
echo ""
echo "BitNet.cpp is now ready! To enable it in FlowState:"
echo ""
echo "1. Edit backend/config.yaml:"
echo "   processor:"
echo "     bitnet_cpp:"
echo "       enabled: true  # Change this from false"
echo ""
echo "2. Restart FlowState backend"
echo ""
echo "3. Run integration test:"
echo "   cd backend"
echo "   python test_bitnet_easyocr.py --save"
echo ""

echo "========================================================================"
echo -e "${GREEN}✅ BitNet.cpp setup complete!${NC}"
echo "========================================================================"
echo ""
echo "Performance expectations:"
echo "  - Categorization: 50-200ms (vs 2-8s with Ollama)"
echo "  - Insights: 500-1500ms (vs 5-12s with Ollama)"
echo "  - Total pipeline: 3-5s (vs 10-20s current)"
echo ""
echo "Model: BitNet b1.58 2B (1.58-bit quantization)"
echo "Location: $BITNET_DIR/models/BitNet-b1.58-2B-4T/ggml-model-i2_s.gguf"
echo ""

