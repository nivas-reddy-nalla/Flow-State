# FlowState Quick Start Guide

Get FlowState up and running in minutes!

## Prerequisites

Before starting, ensure you have:

1. **Python 3.9+** - [Download](https://www.python.org/downloads/)
2. **Node.js 18+** - [Download](https://nodejs.org/)
3. **Ollama** - [Download](https://ollama.ai/)
4. **Rust** - [Install](https://rustup.rs/)

### macOS-Specific Requirements

FlowState currently works best on macOS due to native screenshot capture. You'll also need:

- **Screen Recording Permissions**: You'll be prompted to grant these when you first capture a screenshot
- **Accessibility Permissions**: May be required for window detection

## 🚀 Quick Start (Automated)

The easiest way to get started:

```bash
./start.sh
```

This script will:
- ✅ Check all prerequisites
- ✅ Set up Python virtual environment
- ✅ Install all dependencies (backend & frontend)
- ✅ Download required Ollama model (gpt-oss:20b)
- ✅ Launch the application

## 🔧 Manual Setup

If you prefer to set things up manually:

### 1. Install Ollama Model

```bash
# Start Ollama (in a separate terminal)
ollama serve

# Pull the required model
ollama pull gpt-oss:20b
```

### 2. Setup Backend

```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Setup Frontend

```bash
cd app

# Install dependencies
npm install
```

### 4. Run the Application

```bash
cd app
npm run tauri dev
```

## 📸 First Capture

Once the app launches:

1. **Grant Permissions**: When prompted, allow screen recording and accessibility permissions
2. **Start Backend**: Click "▶️ Start Backend" button (or it may auto-start)
3. **Wait for Ready**: The backend status indicator will turn green when ready
4. **Capture & Process**: Click the "🎯 Capture & Process" button
5. **View Results**: Your activity will appear in the timeline below

## ⚙️ Configuration

The configuration file is located at `backend/config.yaml`. Key settings:

```yaml
# OCR Engine
ocr:
  engine: "easyocr"              # Stable baseline OCR
  
# LLM Processing  
processor:
  mode: "deep"                   # Uses Ollama for processing
  
# Ollama Model
ollama:
  model: "gpt-oss:20b"          # Primary LLM model
```

## 🐛 Troubleshooting

### Backend Won't Start

- Ensure Ollama is running: `ollama serve`
- Check Python virtual environment is activated
- Verify dependencies are installed: `pip install -r requirements.txt`

### No Text Extracted

- EasyOCR requires time to download models on first run
- Check terminal for download progress
- Ensure sufficient disk space (~500MB for models)

### LLM Timeout

- Ollama model may be downloading on first use
- Check Ollama logs: `ollama list`
- Increase timeout in `backend/config.yaml` if needed

### Permission Errors

- Go to **System Preferences** → **Security & Privacy** → **Privacy**
- Grant permissions for:
  - Screen Recording
  - Accessibility (if needed)

## 🎯 What's Working

Currently functional features:

- ✅ Screenshot capture
- ✅ OCR text extraction (EasyOCR)
- ✅ LLM analysis (via Ollama)
- ✅ Activity categorization
- ✅ Basic timeline view
- ✅ Database storage

## 🚧 Known Limitations

- macOS only (for now)
- No persistent activity history in UI (reloads clear state)
- BitNet.cpp integration requires manual build
- UI is functional but not polished

## 📚 Next Steps

- Read the full [README.md](README.md) for architecture details
- Check [backend/config.yaml](backend/config.yaml) for advanced configuration
- Review [docs/](docs/) for technical documentation

## 💡 Tips

- Keep Ollama running in the background for best performance
- First capture may be slow (model initialization)
- Use "Load Activities" to see previously captured activities
- Toggle "Show OCR Text" to see extracted text content

## 🆘 Getting Help

If you encounter issues:

1. Check the backend logs in the terminal
2. Review `backend/logs/flowstate.log`
3. Ensure all prerequisites are installed and running
4. Try restarting the backend via the UI

---

**Ready to explore your digital workflow?** Run `./start.sh` and start capturing!
