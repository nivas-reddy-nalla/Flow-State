# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## FlowState Project Overview

FlowState is a desktop application for Mac that automatically tracks and logs user activities, providing insights into what users are learning, viewing, achieving, or solving throughout their workday. The application captures screenshots on demand, extracts text using OCR, analyzes content using a local LLM, categorizes activities, and presents them in a timeline interface.

The project follows a privacy-first approach with all processing happening locally on the user's machine.

## Architecture

The project consists of two main components:

1. **Python Backend** (original implementation):
   - Core processing pipeline: Screenshot → OCR → LLM → Database
   - Modular architecture with separate components
   - Located in `flowstate/` directory

2. **Tauri + React Frontend** (current implementation):
   - Modern desktop app built with Tauri (Rust), React, and TypeScript
   - UI for capturing and displaying activities
   - Located in `flowstate-app/` directory

### Python Backend Components

- **Core Foundation (`main/`)**: App entry point, configuration, and logging
- **Database Module (`database/`)**: SQLAlchemy models and repository pattern
- **Snapshot Module (`snapshot/`)**: Screenshot capture functionality
- **OCR Module (`ocr/`)**: Text extraction from images using EasyOCR
- **Processor Module (`processor/`)**: LLM integration with optimizations
  - `engine.py`: LLM interface and prompt management
  - `chunking.py`: Text chunking for efficient processing
  - `isolation.py`: Process isolation for stability
  - `service.py`: High-level processing service

### Tauri + React Frontend

- **Rust Backend** (`src-tauri/`): Tauri desktop app with Rust
- **React Frontend** (`src/`): UI components in TypeScript and React
- **Python Bridge**: IPC integration with Python backend
- **State Management**: Zustand stores for activity and processing state

## Common Commands

### Python Backend Commands

```bash
# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
make install-dev

# Setup Ollama (required for LLM functionality)
make setup-ollama
ollama serve  # Run in a separate terminal

# Run the application
make run

# Check if Ollama is running
make check-ollama

# Run tests
make test
make test-coverage
```

### Tauri + React Frontend Commands

```bash
# Navigate to frontend directory
cd flowstate-app

# Install dependencies
npm install

# Run development server
npm run tauri dev

# Build application
npm run tauri build

# Run tests
npm run test         # Unit tests
npm run test:e2e     # End-to-end tests
```

## Development Workflow

### Python Backend Testing

```bash
# Run specific test modules
PYTHONPATH=. pytest database/test/test_models.py
PYTHONPATH=. pytest database/test/test_repository.py

# Run quick processor test
PYTHONPATH=. python test_processor_quick.py

# Run optimized processor test
PYTHONPATH=. python test_processor_optimized.py

# Run full integration test
PYTHONPATH=. python test_full_integration.py
```

### Code Quality

```bash
# Python backend
make lint
make format
make clean

# Tauri + React frontend
npm run lint
npm run format
```

## Key Implementation Details

### Python Backend Optimizations

The processor module includes several optimizations for working with the LLM:

1. **Text Chunking**: Breaks large texts into manageable chunks
2. **Extractive Summarization**: Reduces input size while preserving information
3. **Process Isolation**: Ensures system stability with isolated LLM execution
4. **Memory Pressure Monitoring**: Gracefully degrades under memory constraints

### OCR Processing

OCR functionality uses EasyOCR with:
- Deep learning models for superior text extraction
- 84.4% confidence score (97% improvement over Tesseract)
- Clean, readable text output
- Structured data identification

### Current Project Status

The project is transitioning from a pure Python implementation to a Tauri + React frontend with the Python backend handling processing. Current development focuses on:

1. **IPC Integration**: Connecting Tauri app with Python backend using IPC
2. **UI Development**: Building React components for activity display
3. **Screenshot Processing**: Capturing and processing screenshots in memory
4. **Real-time Updates**: Showing processing status in UI

### Implementation Status

The project has been implemented in phases:
- ✅ Python Backend: Complete with optimizations
- ✅ Tauri + React Project Setup: Complete
- ✅ Core Infrastructure & State Management: Complete
- ✅ Type Definitions & Data Models: Complete
- ⏳ Tauri Backend Integration: In progress
- ⏳ Python Backend Integration: In progress

## Critical Areas to Focus On

1. **IPC Communication**: Ensure reliable communication between Tauri and Python
2. **Memory Management**: Handle screenshots in memory without disk storage
3. **Floating Widget**: Implement proper always-on-top capture button
4. **Error Handling**: Robust error recovery for OCR/LLM failures