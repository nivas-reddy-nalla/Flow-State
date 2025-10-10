# FlowState Project Structure

## Overview
This document outlines the complete project structure for the FlowState MVP application.

## Directory Structure

```
FlowState/
├── flowstate/                    # Main project directory
│   ├── docs/                     # 📚 Documentation
│   │   ├── completion/           # Phase completion reports
│   │   │   ├── PHASE1_COMPLETE.md
│   │   │   └── PHASE2_COMPLETE.md
│   │   ├── planning/             # Project planning documents
│   │   │   ├── FLOWSTATE_MVP_PLAN.md
│   │   │   ├── FLOWSTATE_IMPLEMENTATION_GUIDE.md
│   │   │   └── FLOWSTATE_CHANGES_SUMMARY.md
│   │   ├── specifications/       # Technical specifications
│   │   │   ├── FLOWSTATE_COMPONENT_SPECS.md
│   │   │   └── FLOWSTATE_PROMPT_EXAMPLES.md
│   │   └── PROJECT_STRUCTURE.md  # This file
│   │
│   ├── main/                     # 🚀 Application core
│   │   ├── main/                 # Core application logic
│   │   │   ├── __init__.py       # Package initialization with version info
│   │   │   ├── app.py            # Main application entry point
│   │   │   ├── config_loader.py  # Configuration management
│   │   │   └── logger.py         # Logging system setup
│   │   └── test/                 # Core module tests
│   │       └── __init__.py
│   │
│   ├── database/                 # 🗄️ Data persistence layer
│   │   ├── main/                 # Database module implementation
│   │   │   ├── __init__.py       # Database package exports
│   │   │   ├── models.py         # SQLAlchemy models (Activity, ActivitySession)
│   │   │   ├── connection.py     # Database connection management
│   │   │   ├── repository.py     # Repository pattern (CRUD operations)
│   │   │   └── init.py           # Database initialization utilities
│   │   └── test/                 # Database tests
│   │       ├── __init__.py
│   │       ├── test_models.py    # Model unit tests
│   │       ├── test_repository.py # Repository unit tests
│   │       └── test_integration.py # Integration tests
│   │
│   ├── snapshot/                 # 📸 Screenshot capture module
│   │   ├── main/                 # Implementation (Future: Phase 3)
│   │   │   └── __init__.py
│   │   └── test/                 # Tests (Future: Phase 3)
│   │       └── __init__.py
│   │
│   ├── ocr/                      # 📝 Text extraction module
│   │   ├── main/                 # Implementation (Future: Phase 4)
│   │   │   └── __init__.py
│   │   └── test/                 # Tests (Future: Phase 4)
│   │       └── __init__.py
│   │
│   ├── processor/                # 🧠 LLM integration module
│   │   ├── main/                 # Implementation (Future: Phase 5)
│   │   │   └── __init__.py
│   │   └── test/                 # Tests (Future: Phase 5)
│   │       └── __init__.py
│   │
│   ├── ui/                       # 🖥️ User interface module
│   │   ├── main/                 # Implementation (Future: Phase 6)
│   │   │   └── __init__.py
│   │   └── test/                 # Tests (Future: Phase 6)
│   │       └── __init__.py
│   │
│   ├── logs/                     # 📋 Application logs
│   │   └── flowstate.log         # Main application log file
│   │
│   ├── venv/                     # 🐍 Python virtual environment
│   │
│   ├── config.yaml               # ⚙️ Application configuration
│   ├── requirements.txt          # 📦 Python dependencies
│   ├── setup.py                  # 🔧 Package setup configuration
│   ├── Makefile                  # 🛠️ Development commands
│   ├── README.md                 # 📖 Project documentation
│   ├── .gitignore                # 🚫 Git ignore patterns
│   ├── flowstate.db              # 💾 SQLite database file
│   └── .pytest_cache/            # 🧪 Pytest cache (ignored)
```

## Module Categories

### 🏗️ Foundation (Phase 1 - Complete)
- **main/**: Core application infrastructure
  - Configuration management
  - Logging system
  - Application entry point

### 🗄️ Data Layer (Phase 2 - Complete)
- **database/**: Complete data persistence layer
  - SQLAlchemy models for activities and sessions
  - Repository pattern for CRUD operations
  - Database connection and session management
  - Comprehensive testing suite

### 🔮 Future Modules (Phases 3-6)
- **snapshot/**: Screenshot capture (Phase 3)
- **ocr/**: Text extraction from images (Phase 4)
- **processor/**: LLM integration for activity analysis (Phase 5)
- **ui/**: User interface components (Phase 6)

### 📚 Documentation
- **docs/completion/**: Phase completion reports
- **docs/planning/**: Project planning and implementation guides
- **docs/specifications/**: Technical specifications and examples

### 🛠️ Development Infrastructure
- **venv/**: Python virtual environment
- **logs/**: Application log files
- **Makefile**: Development automation
- **setup.py**: Package configuration
- **requirements.txt**: Dependency management

## File Categorization

### ✅ Production Code
- All `main/` directories contain production implementation
- `config.yaml` - Application configuration
- `flowstate.db` - SQLite database

### 🧪 Testing Code
- All `test/` directories contain test suites
- `.pytest_cache/` - Testing framework cache

### 📝 Documentation
- `README.md` - Main project documentation
- `docs/` - Organized documentation hierarchy

### 🔧 Development Tools
- `Makefile` - Development commands
- `setup.py` - Package setup
- `requirements.txt` - Dependencies
- `.gitignore` - Version control configuration

### 📊 Data & Logs
- `flowstate.db` - Application database
- `logs/` - Application logs

### 🌐 Environment
- `venv/` - Virtual environment (not committed)

## Development Workflow

### Setup
```bash
cd flowstate
source venv/bin/activate
make install-dev
```

### Development Commands
```bash
make run           # Run the application
make test          # Run all tests
make lint          # Code linting
make format        # Code formatting
make clean         # Clean temporary files
```

### Testing
```bash
# Run specific test modules
PYTHONPATH=. pytest database/test/test_models.py
PYTHONPATH=. pytest database/test/test_integration.py
```

## Implementation Status

### ✅ Completed (Phases 1-2)
- [x] Project foundation and configuration
- [x] Logging system
- [x] Database models and repository pattern
- [x] CRUD operations and querying
- [x] Comprehensive testing suite
- [x] Documentation organization

### 🔄 In Progress
- Currently ready for Phase 3: Snapshot Module

### 📋 Planned (Phases 3-6)
- [ ] Screenshot capture functionality
- [ ] OCR text extraction
- [ ] LLM processing and analysis
- [ ] User interface components

---

**Last Updated:** 2025-07-26  
**Current Phase:** Phase 2 Complete - Ready for Phase 3 