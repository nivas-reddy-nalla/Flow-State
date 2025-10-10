.PHONY: help install install-dev test test-coverage lint format clean run setup-ollama check-ollama

# Default target
help:
	@echo "FlowState Development Commands:"
	@echo "  make install        Install production dependencies"
	@echo "  make install-dev    Install all dependencies including dev tools"
	@echo "  make test          Run all tests"
	@echo "  make test-coverage Run tests with coverage report"
	@echo "  make lint          Run code linting"
	@echo "  make format        Format code with black and isort"
	@echo "  make clean         Clean up temporary files"
	@echo "  make run           Run the application"
	@echo "  make setup-ollama  Download and setup Ollama"
	@echo "  make check-ollama  Check if Ollama is running"

# Install production dependencies
install:
	pip install --upgrade pip
	pip install -r requirements.txt

# Install all dependencies including dev tools
install-dev: install
	pip install -e .[dev]

# Run all tests
test:
	PYTHONPATH=. python3 -m pytest -v

# Run tests with coverage
test-coverage:
	PYTHONPATH=. python3 -m pytest --cov=. --cov-report=html --cov-report=term-missing

# Run linting
lint:
	flake8 . --exclude=venv,__pycache__,.pytest_cache
	mypy . --ignore-missing-imports

# Format code
format:
	black . --exclude=venv
	isort . --skip venv

# Clean temporary files
clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name "*.log" -delete
	rm -rf .pytest_cache
	rm -rf .coverage
	rm -rf htmlcov
	rm -rf .mypy_cache
	rm -rf *.egg-info
	rm -rf dist
	rm -rf build

# Run the application
run:
	PYTHONPATH=. python3 main/app.py

# Setup Ollama (Mac specific)
setup-ollama:
	@echo "Installing Ollama..."
	@command -v ollama >/dev/null 2>&1 || { \
		echo "Downloading and installing Ollama..."; \
		curl -fsSL https://ollama.com/install.sh | sh; \
	}
	@echo "Pulling llama2 model..."
	ollama pull llama2
	@echo "Ollama setup complete!"

# Check if Ollama is running
check-ollama:
	@curl -s http://localhost:11434/api/tags >/dev/null 2>&1 && \
		echo "✓ Ollama is running" || \
		echo "✗ Ollama is not running. Run 'ollama serve' to start it"
