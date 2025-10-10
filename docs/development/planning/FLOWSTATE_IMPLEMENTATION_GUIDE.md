# FlowState Implementation Guide

## Implementation Order & Testing Strategy

### Overview
This guide provides a step-by-step implementation approach for FlowState v0.1 MVP. Each component will be built and thoroughly tested before moving to the next.

## Pre-Implementation Checklist

### Environment Setup
```bash
# Create project directory
mkdir flowstate
cd flowstate

# Create Python virtual environment
python3 -m venv venv
source venv/bin/activate  # On Mac/Linux

# Install initial dependencies
pip install --upgrade pip
pip install pytest pytest-cov black flake8 mypy
```

### Initial Project Structure
```bash
# Create directory structure
mkdir -p {main,ui/{main,test},snapshot/{main,test},ocr/{main,test},processor/{main,test},database/{main,test}}

# Create __init__.py files
find . -type d -name "main" -o -name "test" | xargs -I {} touch {}/__init__.py

# Create requirements.txt
touch requirements.txt config.yaml .gitignore

# Note: No screenshots directory needed - temporary files will be handled automatically
```

---

## Component Implementation Order

### 1. Database Module (Foundation)
**Why First**: All other components depend on data storage

#### Implementation Steps:
1. Set up SQLAlchemy models
2. Create database connection manager
3. Implement repository pattern
4. Add migration support

#### Testing Approach:
```python
# Test database connection
def test_database_connection():
    # Verify connection can be established
    # Test with in-memory SQLite for tests

# Test CRUD operations
def test_activity_crud():
    # Create activity
    # Read activity
    # Update activity
    # Delete activity

# Test queries
def test_activity_queries():
    # Test date range queries
    # Test search functionality
    # Test pagination
```

#### Manual Testing:
1. Create test script to insert sample data
2. Verify data persistence
3. Test query performance with 1000+ records

---

### 2. Snapshot Module
**Why Second**: Core functionality that provides input for OCR

#### Implementation Steps:
1. Implement basic screenshot capture
2. Add throttling mechanism
3. Implement file management
4. Add Mac-specific window capture

#### Testing Approach:
```python
# Test capture functionality
def test_screenshot_capture():
    # Capture screen
    # Verify file created
    # Check image validity

# Test throttling
def test_capture_throttling():
    # Test rapid captures
    # Verify cooldown enforcement
    # Test queue behavior
```

#### Manual Testing:
1. Test capture in different applications
2. Test multi-monitor setups
3. Verify throttling with rapid clicks
4. Test file size and format

---

### 3. OCR Module
**Why Third**: Processes snapshot output, independent of LLM

#### Implementation Steps:
1. Set up Tesseract integration
2. Implement image preprocessing
3. Add text extraction
4. Optimize for accuracy

#### Testing Approach:
```python
# Test text extraction
def test_ocr_extraction():
    # Use sample screenshots
    # Verify text extraction
    # Check confidence scores

# Test preprocessing
def test_image_preprocessing():
    # Test contrast enhancement
    # Test noise reduction
    # Verify improved accuracy
```

#### Manual Testing:
1. Test with various applications (browser, IDE, terminal)
2. Test different font sizes and styles
3. Verify extraction speed
4. Test with low-quality screenshots

---

### 4. Processor Module
**Why Fourth**: Requires OCR output and Ollama setup

#### Prerequisites:
```bash
# Install Ollama
curl -fsSL https://ollama.com/install.sh | sh

# Pull required model
ollama pull llama2
```

#### Implementation Steps:
1. Create Ollama client
2. Implement prompt templates
3. Add response parsing
4. Handle errors and timeouts

#### Testing Approach:
```python
# Test Ollama connection
def test_ollama_connection():
    # Verify service running
    # Test basic generation

# Test prompt building
def test_prompt_generation():
    # Test with sample data
    # Verify prompt structure

# Test response parsing
def test_response_parsing():
    # Test valid responses
    # Test error cases
    # Test malformed responses
```

#### Manual Testing:
1. Test with real OCR output
2. Verify response quality
3. Test timeout handling
4. Measure processing time

---

### 5. UI Module - Phase 1 (Floating Widget)
**Why Fifth**: User interaction point, simpler than main window

#### Implementation Steps:
1. Create floating button
2. Add drag functionality
3. Implement capture trigger
4. Add visual feedback

#### Testing Approach:
```python
# Test widget creation
def test_floating_widget():
    # Verify window properties
    # Test always-on-top
    # Test transparency

# Test interactions
def test_widget_interactions():
    # Test click handling
    # Test drag behavior
    # Test visual feedback
```

#### Manual Testing:
1. Test visibility across applications
2. Test drag to different positions
3. Verify click responsiveness
4. Test on multiple monitors

---

### 6. Main Module (Integration)
**Why Sixth**: Brings all components together

#### Implementation Steps:
1. Create application class
2. Wire component dependencies
3. Implement processing pipeline
4. Add configuration management

#### Testing Approach:
```python
# Test component initialization
def test_app_initialization():
    # Verify all components created
    # Test configuration loading

# Test processing pipeline
def test_capture_pipeline():
    # Mock components
    # Test full flow
    # Verify data flow
```

#### Manual Testing:
1. End-to-end capture test
2. Verify all components working together
3. Test error handling
4. Monitor resource usage

---

### 7. UI Module - Phase 2 (Main Window)
**Why Last**: Can be developed while using logs/database viewers

#### Implementation Steps:
1. Create main window layout
2. Add activity list view
3. Implement search/filter
4. Add detail view

#### Testing Approach:
```python
# Test UI components
def test_main_window():
    # Test window creation
    # Test layout

# Test data display
def test_activity_display():
    # Test with mock data
    # Test updates
    # Test scrolling
```

#### Manual Testing:
1. Test with real activity data
2. Verify search functionality
3. Test UI responsiveness
4. Check memory usage with large datasets

---

## Testing Best Practices

### Unit Testing Guidelines
1. **Isolation**: Mock external dependencies
2. **Coverage**: Aim for 80%+ code coverage
3. **Speed**: Keep tests fast (< 0.1s per test)
4. **Clarity**: Clear test names and assertions

### Integration Testing
1. Test component boundaries
2. Use real dependencies where possible
3. Test error propagation
4. Verify resource cleanup

### Manual Testing Protocol
After each component implementation:

1. **Functional Testing**
   - Does it work as specified?
   - Are all features implemented?
   - Is error handling robust?

2. **Performance Testing**
   - Measure execution time
   - Check memory usage
   - Test with large inputs

3. **User Experience**
   - Is it intuitive?
   - Are errors user-friendly?
   - Is feedback immediate?

---

## Daily Development Workflow

### Morning
1. Review previous day's work
2. Run all tests
3. Plan component tasks
4. Set up test cases

### Development
1. Write failing tests (TDD)
2. Implement functionality
3. Make tests pass
4. Refactor if needed

### Evening
1. Run full test suite
2. Manual testing
3. Update documentation
4. Commit changes

---

## Common Issues & Solutions

### Issue: Tesseract not found
```bash
# Mac installation
brew install tesseract
```

### Issue: Ollama connection refused
```bash
# Start Ollama service
ollama serve
```

### Issue: Screenshot permissions on Mac
- System Preferences → Security & Privacy → Screen Recording
- Grant permission to Terminal/Python

### Issue: Import errors
```bash
# Add to PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:${PWD}"
```

---

## Completion Criteria

### Per Component
- [ ] All tests passing
- [ ] Code coverage > 80%
- [ ] Manual testing completed
- [ ] Documentation updated
- [ ] Code reviewed

### MVP Complete
- [ ] All components integrated
- [ ] End-to-end flow working
- [ ] Performance targets met
- [ ] No critical bugs
- [ ] User documentation ready

---

## Next Steps After MVP

1. **Gather Feedback**
   - User testing sessions
   - Performance metrics
   - Feature requests

2. **Prioritize Improvements**
   - Bug fixes first
   - Performance optimizations
   - New features

3. **Plan v0.2**
   - Enhanced UI
   - Better categorization
   - Export features
   - Analytics dashboard

---

*This implementation guide ensures systematic development with thorough testing at each stage. Follow the order strictly to avoid integration issues and ensure a stable MVP.* 