# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

## Project Overview

FlowState is an AI-powered desktop activity tracker that captures screenshots, extracts text via OCR, analyzes content using local LLMs, and provides insights into user work patterns.

## Architecture

- **Tauri + React Frontend** (`app/`): Desktop app shell with Rust backend and React UI
- **Python Processing Engine** (`backend/`): Core pipeline handling Screenshot → OCR → LLM → Database
- **IPC Bridge** (`backend/main/ipc_server.py`): JSON-based communication between Tauri and Python
- **SQLite Database** (`backend/flowstate.db`): Local activity storage with SQLAlchemy ORM
- **Local LLM** (Ollama): Privacy-first processing using `gpt-oss:20b` model

## Common Development Commands

### Quick Start
```bash
# Initial setup (run once)
./scripts/setup.sh

# Start development environment (both backend + frontend)
./scripts/dev.sh

# Build for production
./scripts/build.sh
```

### Backend (Python) Commands
```bash
cd backend

# Environment setup
python3 -m venv venv
source venv/bin/activate
make install-dev         # Install all dependencies

# Development
make run                  # Run Python app directly
python main/ipc_server.py # Run IPC server for Tauri integration

# Testing
make test                 # Run all tests
make test-coverage        # Generate coverage report
pytest tests/unit/test_*.py -v           # Unit tests
pytest tests/integration/test_*.py -v    # Integration tests

# Code quality
make lint                 # Run flake8 + mypy
make format               # Auto-format with black + isort
make clean                # Remove temp files

# Ollama setup
make setup-ollama         # Install Ollama + pull model
make check-ollama         # Verify Ollama is running
ollama serve              # Start Ollama server (separate terminal)
```

### Frontend (Tauri + React) Commands
```bash
cd app

# Development
npm run tauri dev         # Start Tauri dev server (includes React)
npm run dev               # React dev server only

# Testing
npm test                  # Run unit tests
npm run test:watch        # Watch mode
npm run test:coverage     # Coverage report
npm run test:e2e          # Playwright E2E tests

# Build
npm run build             # Build React app
npm run tauri build       # Build complete Tauri app

# Utilities
npm run storybook         # Component development
```

## Key Implementation Details

### Processing Pipeline Optimizations
- **Text Chunking**: Splits large texts into 2000-char chunks for LLM processing
- **Extractive Summarization**: Reduces input size while preserving key information
- **Process Isolation**: Runs LLM in separate process for stability
- **Memory Monitoring**: Gracefully degrades under memory pressure via `psutil`

### OCR Configuration
- **Engine**: EasyOCR with deep learning models (84.4% confidence)
- **GPU Acceleration**: Enabled via MPS on Mac when available
- **Preprocessing**: Contrast enhancement, paragraph grouping
- **Structured Data**: Extracts emails, URLs, dates, phone numbers, code patterns

### Critical Development Areas
- **IPC Reliability**: Ensure clean JSON communication (no logging to stdout in `ipc_server.py`)
- **Memory Management**: Handle screenshots in memory without disk persistence
- **Floating Widget**: Always-on-top capture button implementation pending
- **Error Recovery**: Robust handling for OCR/LLM failures with fallback to simple analysis

## Configuration (`backend/config.yaml`)

### Key Settings
- **LLM Model**: `ollama.model: "gpt-oss:20b"` (faster than deepseek-r1:8b)
- **OCR Language**: `ocr.languages: ["en"]`
- **Processing**: `processor.auto_process_ocr: true`
- **Chunking**: `processor.max_chunk_size: 2000`
- **Database**: `database.path: "flowstate.db"`

After modifying config.yaml, restart the development environment for changes to take effect.

## Testing Strategy

### Running Specific Tests
```bash
# Backend: Test individual modules
cd backend && source venv/bin/activate
PYTHONPATH=. pytest database/test/test_models.py::TestActivityModel
PYTHONPATH=. pytest processor/test/test_engine.py -k "test_chunking"

# Frontend: Test components
cd app
npm test -- --testNamePattern="ActivityStore"
```

### Quick Integration Tests
```bash
# Test OCR + LLM pipeline
cd backend
PYTHONPATH=. python tests/integration/test_processor_quick.py

# Test full screenshot → analysis flow
PYTHONPATH=. python tests/integration/test_full_integration.py
```

## Project Status & Roadmap

### Completed ✅
- Python backend with modular architecture
- Database layer with repository pattern
- OCR integration with EasyOCR
- Basic LLM processing with Ollama
- Tauri project setup with React UI
- IPC server for backend communication

### In Progress 🔄
- Tauri backend integration with Python IPC
- Real-time activity display in React UI
- Screenshot capture without disk storage

### Planned 📋
- Floating capture widget
- Advanced LLM analysis with multi-model support
- Activity timeline visualization
- Export and reporting features

## Development Tips

1. **Ollama Must Be Running**: Always start `ollama serve` before testing LLM features
2. **IPC Debugging**: Check `backend/logs/flowstate.log` for Python errors (but remember IPC server has logging disabled)
3. **Memory Issues**: If OCR fails on large images, check `backend/config.yaml` max_resolution setting
4. **Fast Iteration**: Use `./scripts/dev.sh` to run both backend and frontend simultaneously

## File Structure Reference

```
FlowState/
├── app/                    # Tauri + React frontend
│   ├── src/               # React components & stores
│   ├── src-tauri/         # Rust backend for Tauri
│   └── package.json       # Frontend dependencies & scripts
├── backend/               # Python processing engine
│   ├── main/              # Core app & IPC server
│   ├── database/          # SQLAlchemy models & repository
│   ├── ocr/               # OCR text extraction
│   ├── processor/         # LLM analysis & optimizations
│   ├── tests/             # Unit & integration tests
│   └── config.yaml        # Main configuration file
└── scripts/               # Development automation
    ├── setup.sh          # One-time environment setup
    ├── dev.sh            # Start dev environment
    └── build.sh          # Production build
```
