# FlowState Scripts

This directory contains development and build scripts for common operations.

## Available Scripts

- `setup.sh` - Environment setup script
- `dev.sh` - Development startup script
- `build.sh` - Production build script

## Usage

```bash
# Make scripts executable
chmod +x scripts/*.sh

# Set up development environment
./scripts/setup.sh

# Start development environment
./scripts/dev.sh

# Build for production
./scripts/build.sh
```

## Script Descriptions

### setup.sh
- Sets up Python virtual environment
- Installs Python dependencies
- Installs Node.js dependencies
- Configures development environment

### dev.sh
- Starts Python backend
- Starts Tauri development server
- Opens development tools

### build.sh
- Builds optimized production bundles
- Creates distribution packages
- Runs production tests
