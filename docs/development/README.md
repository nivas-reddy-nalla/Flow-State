# FlowState - Journal Bot v0.1

FlowState is a desktop application for Mac that automatically tracks and logs user activities, providing insights into what users are learning, viewing, achieving, or solving throughout their workday.

## 🎯 Features

- **One-click Activity Capture**: Floating widget for instant screenshot capture
- **Intelligent Analysis**: Uses local LLM (Ollama) to understand user activities
- **Automatic Categorization**: Classifies activities as learning, viewing, achieving, or solving
- **Activity Timeline**: View your daily activities in a clean, searchable interface
- **Privacy-First**: All processing happens locally on your machine

## 🛠️ Architecture

```
flowstate/
├── main/           # Application entry point
├── ui/             # User interface components
├── snapshot/       # Screenshot capture module
├── ocr/            # Text extraction module
├── processor/      # LLM integration module
├── database/       # Data persistence layer
└── config.yaml     # Application configuration
```

## 📋 Requirements

- macOS 10.15 or later
- Python 3.9+
- Tesseract OCR
- Ollama (for local LLM)

## 🚀 Quick Start

### 1. Clone the repository
```bash
git clone https://github.com/yourusername/flowstate.git
cd flowstate
```

### 2. Set up the environment
```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
make install-dev
```

### 3. Install Tesseract
```bash
brew install tesseract
```

### 4. Set up Ollama
```bash
make setup-ollama
# Start Ollama in a separate terminal
ollama serve
```

### 5. Run the application
```bash
make run
```

## 🔧 Development

### Running Tests
```bash
make test               # Run all tests
make test-coverage      # Run tests with coverage report
```

### Code Quality
```bash
make lint              # Run linting
make format            # Format code with black and isort
```

### Common Commands
```bash
make help              # Show all available commands
make clean             # Clean temporary files
make check-ollama      # Check if Ollama is running
```

## 📸 How It Works

1. **Capture**: Click the floating widget to capture a screenshot
2. **Extract**: OCR extracts text from the screenshot
3. **Analyze**: Local LLM analyzes the content and categorizes the activity
4. **Store**: Activity data is saved to a local database
5. **Display**: View your activities in the main application window

## ⚙️ Configuration

Edit `config.yaml` to customize:
- Capture cooldown period
- OCR settings
- LLM model and parameters
- UI preferences
- Logging levels

## 🐛 Troubleshooting

### Ollama not responding
```bash
# Check if Ollama is running
make check-ollama

# Restart Ollama
ollama serve
```

### Permission issues with screenshots
- Go to System Preferences → Security & Privacy → Privacy → Screen Recording
- Grant permission to Terminal or your Python interpreter

### OCR not working
```bash
# Verify Tesseract installation
tesseract --version
```

## 📝 License

MIT License - see LICENSE file for details

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📞 Support

For issues and questions:
- Open an issue on GitHub
- Check the [documentation](docs/)
- Join our [Discord community](#)

---

Built with ❤️ for productivity enthusiasts
