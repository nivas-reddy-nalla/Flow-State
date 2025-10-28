# FlowState

FlowState is an AI-powered activity tracking and analysis application that captures your screen activity and uses machine learning to provide intelligent categorization and insights into your work patterns.

## ⚡ Quick Start

**New to FlowState?** Get up and running in 5 minutes:

```bash
./start.sh
```

📖 **[Read the Quick Start Guide](QUICKSTART.md)** for detailed setup instructions.

## Features

- **Intelligent Activity Tracking**: Automated screenshot capture and analysis
- **AI-Powered Categorization**: Uses LLM models to categorize activities (learning, viewing, achieving, solving)
- **Real-time Processing**: OCR and LLM analysis for immediate insights
- **Modern UI**: Clean, responsive interface built with React and Tauri
- **Privacy-First**: All processing happens locally on your machine

## Requirements

- **macOS** (10.15+) - Current platform support
- **Python 3.9+** - Backend processing
- **Node.js 18+** - Frontend application
- **Rust** - Tauri framework
- **Ollama** - Local LLM inference

## Project Structure

```
FlowState/
├── app/                    # Tauri + React frontend application
│   ├── src/               # React source code
│   ├── src-tauri/         # Rust backend for Tauri
│   └── package.json       # Frontend dependencies
├── backend/               # Python backend services
│   ├── main/              # Core application logic
│   ├── database/          # Database models and connections
│   ├── ocr/               # OCR processing engine
│   ├── processor/         # LLM processing and analysis
│   ├── snapshot/          # Screenshot capture
│   └── tests/             # Backend tests
├── docs/                  # Project documentation
│   ├── architecture/      # System design documentation
│   ├── performance/       # Performance guides
│   ├── specifications/    # Feature specifications
│   └── development/       # Development guides
├── scripts/               # Development and build scripts
│   ├── setup.sh          # Environment setup
│   ├── dev.sh            # Development startup
│   └── build.sh          # Production build
└── logs/                  # Application logs (gitignored)
```

## Prerequisites

- **Python 3.9+** - For the backend processing engine
- **Node.js 18+** - For the React frontend
- **Rust** - For the Tauri application framework
- **Ollama** - For local LLM model hosting

## Architecture

FlowState uses a multi-layered architecture:

1. **Frontend (React + Tauri)**: User interface and system integration
2. **Python Backend**: Core processing engine with OCR and LLM capabilities
3. **Database**: SQLite for activity storage and retrieval
4. **LLM Integration**: Local Ollama models for activity analysis

## Configuration

The application uses `backend/config.yaml` for configuration:

- LLM model selection (default: gpt-oss:20b)
- OCR settings and preprocessing options
- Database connection parameters
- Logging levels and output formats

## Development

### Backend Development
```bash
cd backend
source venv/bin/activate
python main/app.py
```

### Frontend Development
```bash
cd app
npm run tauri dev
```

### Running Tests
```bash
# Backend tests
cd backend && python -m pytest tests/

# Frontend tests
cd app && npm test
```

## Performance

FlowState is optimized for real-time processing:

- **Screenshot capture**: < 1 second
- **OCR processing**: < 2 seconds  
- **LLM analysis**: < 4 seconds
- **Total pipeline**: < 5 seconds

See `docs/performance/` for detailed optimization guides.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

See `CONTRIBUTING.md` for detailed guidelines.

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions:

- Check the documentation in `docs/`
- Review the troubleshooting guide
- Open an issue on GitHub
