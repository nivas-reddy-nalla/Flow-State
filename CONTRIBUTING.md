# Contributing to FlowState

Thank you for your interest in contributing to FlowState! This guide will help you get started with contributing to our AI-powered activity tracking application.

## 🚀 Quick Start

1. **Fork the repository** on GitHub
2. **Clone your fork** locally:
   ```bash
   git clone https://github.com/your-username/FlowState.git
   cd FlowState
   ```
3. **Set up the development environment**:
   ```bash
   ./scripts/setup.sh
   ```
4. **Start the development server**:
   ```bash
   ./scripts/dev.sh
   ```

## 📁 Project Structure

```
FlowState/
├── app/                    # Tauri + React frontend
├── backend/               # Python backend services
├── docs/                  # Documentation
├── scripts/               # Development scripts
└── README.md              # Project overview
```

## 🛠️ Development Workflow

### Making Changes

1. **Create a feature branch**:
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make your changes** following our coding standards

3. **Test your changes**:
   ```bash
   # Backend tests
   cd backend && python -m pytest tests/
   
   # Frontend tests
   cd app && npm test
   ```

4. **Commit your changes**:
   ```bash
   git add .
   git commit -m "feat: add your feature description"
   ```

5. **Push to your fork**:
   ```bash
   git push origin feature/your-feature-name
   ```

6. **Create a Pull Request** on GitHub

### Commit Message Convention

We follow [Conventional Commits](https://www.conventionalcommits.org/):

- `feat:` - New features
- `fix:` - Bug fixes
- `docs:` - Documentation changes
- `style:` - Code style changes (formatting, etc.)
- `refactor:` - Code refactoring
- `test:` - Adding or updating tests
- `chore:` - Maintenance tasks

Examples:
```bash
feat: add floating widget drag functionality
fix: resolve OCR processing timeout issue
docs: update installation instructions
```

## 🎯 Areas for Contribution

### 🐛 Bug Fixes
- Check our [Issues](https://github.com/your-username/FlowState/issues) for bug reports
- Look for issues labeled `bug` or `good first issue`

### ✨ Features
- Review feature requests in Issues
- Propose new features by opening an issue first
- Focus areas:
  - UI/UX improvements
  - OCR accuracy enhancements
  - LLM integration optimizations
  - Cross-platform compatibility

### 📚 Documentation
- Improve README files
- Add code comments
- Write tutorials and guides
- Update API documentation

### 🧪 Testing
- Add unit tests for new features
- Improve test coverage
- Write integration tests
- Performance testing

## 💻 Development Guidelines

### Backend (Python)

**Code Style:**
- Follow PEP 8
- Use type hints
- Write docstrings for functions
- Maximum line length: 88 characters

**Testing:**
- Write tests for new features
- Use pytest
- Aim for >80% test coverage

**Example:**
```python
def process_screenshot(image_data: bytes) -> ActivityLog:
    """Process screenshot and extract activity information.
    
    Args:
        image_data: Raw image data in bytes
        
    Returns:
        ActivityLog: Processed activity information
    """
    # Implementation here
```

### Frontend (React + TypeScript)

**Code Style:**
- Use TypeScript strictly
- Follow React best practices
- Use functional components with hooks
- Use meaningful component names

**Testing:**
- Write unit tests with Jest
- Use React Testing Library
- Test user interactions

**Example:**
```typescript
interface ActivityCardProps {
  activity: ActivityLog;
  onEdit: (id: string) => void;
}

export const ActivityCard: React.FC<ActivityCardProps> = ({ 
  activity, 
  onEdit 
}) => {
  // Component implementation
};
```

### Rust (Tauri Backend)

**Code Style:**
- Follow Rust conventions
- Use `cargo fmt` for formatting
- Handle errors properly
- Write documentation comments

**Example:**
```rust
/// Capture a screenshot of the current screen
#[tauri::command]
pub async fn capture_screen() -> Result<String, String> {
    // Implementation here
}
```

## 🔧 Setting Up Development Environment

### Prerequisites
- Python 3.9+
- Node.js 18+
- Rust (latest stable)
- Ollama (for LLM functionality)

### Backend Setup
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Frontend Setup
```bash
cd app
npm install
```

### Running Tests
```bash
# All tests
./scripts/build.sh

# Backend only
cd backend && python -m pytest tests/ -v

# Frontend only
cd app && npm test
```

## 📋 Pull Request Guidelines

### Before Submitting
- [ ] Tests pass locally
- [ ] Code follows style guidelines
- [ ] Documentation is updated
- [ ] Commit messages follow convention
- [ ] Branch is up to date with main

### PR Description Template
```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
- [ ] Tests pass
- [ ] Manual testing completed

## Screenshots (if applicable)
[Add screenshots for UI changes]
```

## 🐛 Reporting Issues

### Bug Reports
Include:
- FlowState version
- Operating system
- Steps to reproduce
- Expected vs actual behavior
- Screenshots if applicable
- Error messages/logs

### Feature Requests
Include:
- Clear description of the feature
- Use cases and benefits
- Possible implementation approach
- Mockups or examples if applicable

## 💬 Community

- **GitHub Issues**: Bug reports and feature requests
- **GitHub Discussions**: General questions and ideas
- **Discord**: Real-time chat (link in README)

## 📄 License

By contributing to FlowState, you agree that your contributions will be licensed under the MIT License.

## ❓ Questions?

Feel free to:
- Open an issue with the `question` label
- Join our Discord community
- Check existing documentation in `docs/`

---

Thank you for contributing to FlowState! 🎉
