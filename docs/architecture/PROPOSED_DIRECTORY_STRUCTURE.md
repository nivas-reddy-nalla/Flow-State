# Proposed Directory Structure for FlowState

This document outlines a simplified directory structure for the FlowState project, making it cleaner, more maintainable, and easier to understand for new contributors.

## Current Issues

1. **Duplicate Python backend code** in both `flowstate/` and `flowstate-app/src-python/`
2. **Scattered log files** across multiple directories
3. **Test data and test logs** mixed with application code
4. **Documentation files** spread throughout the codebase
5. **Unclear separation** between the original Python implementation and the Tauri/React implementation

## Proposed Structure

```
/FlowState/
├── README.md                     # Project overview, setup instructions, and links to detailed docs
├── CONTRIBUTING.md               # Contribution guidelines
├── docs/                         # Consolidated documentation
│   ├── architecture/             # Architecture diagrams and explanations
│   ├── performance/              # Performance optimization guides
│   │   └── PERFORMANCE_OPTIMIZATION_GUIDE.md
│   ├── specifications/           # Project specifications and requirements
│   └── development/              # Development guides and implementation notes
│
├── app/                          # Main application directory (Tauri + React)
│   ├── README.md                 # App-specific setup instructions
│   ├── src/                      # React frontend code
│   │   ├── components/           # UI components
│   │   ├── stores/               # Zustand stores
│   │   ├── services/             # API/service integrations
│   │   ├── types/                # TypeScript type definitions
│   │   ├── utils/                # Helper utilities
│   │   ├── App.tsx               # Main React component
│   │   └── main.tsx              # Entry point
│   │
│   ├── src-tauri/                # Tauri backend code
│   │   ├── src/                  # Rust source code
│   │   ├── Cargo.toml            # Rust dependencies
│   │   └── tauri.conf.json       # Tauri configuration
│   │
│   ├── public/                   # Static assets
│   ├── package.json              # NPM dependencies
│   ├── tsconfig.json             # TypeScript configuration
│   └── vite.config.ts            # Vite configuration
│
├── backend/                      # Consolidated Python backend
│   ├── README.md                 # Backend-specific setup instructions
│   ├── main/                     # Core application code
│   │   ├── app.py                # Main entry point
│   │   ├── config_loader.py      # Configuration management
│   │   ├── ipc_server.py         # IPC communication with Tauri
│   │   └── logger.py             # Logging setup
│   │
│   ├── database/                 # Database module
│   │   ├── models.py             # Data models
│   │   ├── repository.py         # Data access layer
│   │   └── connection.py         # Database connection management
│   │
│   ├── snapshot/                 # Screenshot capture module
│   │   ├── capture.py            # Screenshot capture functionality
│   │   └── service.py            # Screenshot service layer
│   │
│   ├── ocr/                      # OCR module
│   │   ├── engine.py             # OCR processing engine
│   │   └── service.py            # OCR service layer
│   │
│   ├── processor/                # LLM processing module
│   │   ├── engine.py             # LLM engine integration
│   │   ├── service.py            # Processing service layer
│   │   ├── chunking.py           # Text chunking optimization
│   │   └── isolation.py          # Process isolation for stability
│   │
│   ├── tests/                    # All backend tests
│   │   ├── unit/                 # Unit tests for each module
│   │   ├── integration/          # Integration tests
│   │   └── performance/          # Performance tests
│   │
│   ├── config.yaml               # Configuration file
│   ├── requirements.txt          # Python dependencies
│   ├── setup.py                  # Package setup
│   └── Makefile                  # Build and development commands
│
├── scripts/                      # Development and build scripts
│   ├── setup.sh                  # Environment setup script
│   ├── dev.sh                    # Development startup script
│   └── build.sh                  # Production build script
│
├── .github/                      # GitHub configurations (CI/CD, templates)
│
├── logs/                         # Centralized logs directory (gitignored)
│
└── .gitignore                    # Git ignore rules
```

## Key Improvements

1. **Single Source of Truth**: Consolidate the Python backend into a single directory
2. **Organized Documentation**: All documentation files in one place
3. **Clearer Separation**: Distinct app and backend directories
4. **Centralized Logs**: All logs in one directory (gitignored)
5. **Better Test Organization**: All tests in a dedicated structure
6. **Development Scripts**: Common operations simplified with scripts

## Migration Plan

1. **Create New Structure**: Set up the new directory structure
2. **Backend Consolidation**:
   - Compare both Python implementations
   - Merge the most optimized/recent code into the new backend directory
3. **Documentation Consolidation**:
   - Move all documentation to the docs directory
   - Update references and links
4. **Test Organization**:
   - Move tests to the appropriate test directories
   - Update any test paths/imports
5. **Scripts Creation**:
   - Create helper scripts for common operations
6. **Cleanup**:
   - Remove redundant files and directories
   - Update READMEs with new structure information

## Benefits

- **Better Developer Experience**: Easier to understand and navigate
- **Lower Maintenance Burden**: Less duplication means fewer places to update code
- **Easier Onboarding**: New developers can understand the project faster
- **Better Separation of Concerns**: Clearer boundaries between components
- **Streamlined Workflows**: Development scripts for common operations