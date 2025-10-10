# FlowState App

This directory contains the main Tauri + React application.

## Structure

- `src/` - React frontend code
- `src-tauri/` - Tauri backend code (Rust)
- `public/` - Static assets
- `package.json` - NPM dependencies and scripts

## Setup

```bash
# Install dependencies
npm install

# Run in development mode
npm run tauri dev

# Build for production
npm run tauri build
```

## Development

The app combines a React frontend with a Tauri backend written in Rust. The frontend communicates with the Python backend through IPC calls handled by the Tauri layer.
