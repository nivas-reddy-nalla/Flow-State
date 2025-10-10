# FlowState (Journal Bot) v0.1 MVP - Development Plan

## Project Overview
FlowState is a desktop application for Mac that automatically tracks and logs user activities, providing insights into what users are learning, viewing, achieving, or solving throughout their workday.

## Core Architecture

### Directory Structure
```
flowstate/
├── main/
│   ├── __init__.py
│   └── app.py                 # Application entry point
├── ui/
│   ├── main/
│   │   ├── __init__.py
│   │   ├── window.py          # Main application window
│   │   ├── floating_widget.py # Floating capture widget
│   │   └── activity_list.py   # Activity display component
│   └── test/
│       └── test_ui.py
├── snapshot/
│   ├── main/
│   │   ├── __init__.py
│   │   ├── capture.py         # Screenshot capture logic
│   │   └── throttle.py        # Rate limiting for captures
│   └── test/
│       └── test_snapshot.py
├── ocr/
│   ├── main/
│   │   ├── __init__.py
│   │   ├── extractor.py       # Text extraction from images
│   │   └── preprocessor.py    # Image preprocessing
│   └── test/
│       └── test_ocr.py
├── processor/
│   ├── main/
│   │   ├── __init__.py
│   │   ├── llm_client.py      # Ollama integration
│   │   ├── prompt_builder.py  # Structured prompt creation
│   │   └── response_parser.py # Parse LLM responses
│   └── test/
│       └── test_processor.py
├── database/
│   ├── main/
│   │   ├── __init__.py
│   │   ├── models.py          # Data models
│   │   ├── repository.py      # CRUD operations
│   │   └── migrations.py      # Schema management
│   └── test/
│       └── test_database.py
├── requirements.txt
├── config.yaml
└── README.md
```

## Development Phases

### Phase 1: Foundation Setup (Days 1-2)
**Goal**: Set up project structure and development environment

#### Tasks:
1. **Project Initialization**
   - Create directory structure
   - Set up Python virtual environment
   - Install base dependencies
   - Configure logging system
   - Create configuration management

2. **Development Environment**
   - Set up pytest for testing
   - Configure linting (flake8, black)
   - Create Makefile for common tasks
   - Set up git repository with .gitignore

#### Deliverables:
- Complete project structure
- Working virtual environment
- Basic configuration system
- Logging framework

---

### Phase 2: Database Module (Days 3-4)
**Goal**: Implement data persistence layer

#### Component: `database/`
**Responsibilities:**
- Define data models for activities
- Implement CRUD operations
- Handle database migrations
- Provide query interfaces

#### Implementation Details:
```python
# Activity Model
- id: UUID
- timestamp: DateTime
- application_name: String
- window_title: String
- url: String (optional)
- raw_text: Text
- activity_description: Text
- category: String (learning/viewing/achieving/solving)
- tags: JSON
- summary: Text
- confidence_score: Float
```

#### Test Cases:
- Create/Read/Update/Delete activities
- Query activities by date range
- Search activities by content
- Database connection handling
- Migration execution

---

### Phase 3: Snapshot Module (Days 5-6)
**Goal**: Implement screenshot capture with throttling

#### Component: `snapshot/`
**Responsibilities:**
- Capture screenshots on demand
- Handle multiple rapid invocations
- Provide temporary screenshot storage
- Clean up after OCR processing

#### Implementation Details:
- Use `pyautogui` or `Pillow` for screenshots
- Implement cooldown period (e.g., 5 seconds)
- Queue system for rapid clicks
- Automatic cleanup after processing
- Use temp directory for storage

#### Test Cases:
- Single screenshot capture
- Rapid multiple captures (throttling)
- Screenshot file management
- Error handling (permissions, disk space)

---

### Phase 4: OCR Module (Days 7-9)
**Goal**: Extract text from screenshots accurately

#### Component: `ocr/`
**Responsibilities:**
- Process screenshot images
- Extract all visible text (raw, unformatted)
- Return plain text for LLM processing
- Optimize for accuracy and speed

#### Implementation Details:
- Use Tesseract OCR or Apple Vision API
- Preprocess images for better accuracy
- No formatting or structuring of text
- Return raw text with confidence score

#### Test Cases:
- Text extraction accuracy
- Performance benchmarks
- Different image qualities
- Various application types

---

### Phase 5: Processor Module (Days 10-12)
**Goal**: Integrate with Ollama for intelligent processing

#### Component: `processor/`
**Responsibilities:**
- Build structured prompts
- Communicate with Ollama API
- Parse LLM responses
- Handle errors gracefully

#### Implementation Details:
```python
# Detailed Prompt Template
"""
You are an AI assistant specialized in analyzing user computer activities. Your task is to understand what the user is doing based on their screen content and provide structured insights.

CONTEXT INFORMATION:
- Application Name: {app_name}
- Window Title: {window_title}
- URL (if browser): {url}
- Screen Text Content:
{raw_ocr_text}

ANALYSIS REQUIREMENTS:
Please analyze the above information and provide a detailed response in the following JSON format:

{
    "activity_description": "A detailed description of what the user is currently doing. Be specific about the task, include relevant details from the screen content (2-3 sentences)",
    
    "category": "One of: learning, viewing, achieving, solving",
    
    "subcategory": "More specific classification (e.g., 'programming', 'research', 'communication', 'entertainment', 'documentation', 'debugging', etc.)",
    
    "key_topics": ["List of 3-5 specific topics/technologies/concepts visible or implied from the activity"],
    
    "summary": "A concise summary of the user's current objective or goal based on the screen content (5-7 sentences)",
    
    "context_clues": ["Any important contextual information that helps understand the activity better"],
    
    "confidence_score": 0.95  // Your confidence in this analysis (0.0 to 1.0)
}

IMPORTANT GUIDELINES:
1. Base your analysis ONLY on the provided screen content
2. Be specific and avoid generic descriptions
3. If the text is unclear or insufficient, indicate this in your confidence score
4. For 'category' selection:
   - 'learning': User is acquiring new knowledge or skills
   - 'viewing': User is consuming content passively
   - 'achieving': User is completing tasks or creating something
   - 'solving': User is troubleshooting or finding solutions
5. Extract specific details like file names, error messages, search queries, etc.
"""
```

#### Test Cases:
- Ollama connection
- Prompt generation
- Response parsing
- Error handling
- Timeout management

---

### Phase 6: UI Module - Floating Widget (Days 13-14)
**Goal**: Create always-visible capture trigger

#### Component: `ui/floating_widget.py`
**Responsibilities:**
- Always-on-top floating button
- Draggable positioning
- Visual feedback on capture
- Minimal resource usage

#### Implementation Details:
- Use Tkinter or PyQt5
- Semi-transparent design
- Click animation
- Status indicators

#### Test Cases:
- Widget visibility
- Drag functionality
- Click responsiveness
- Multi-monitor support

---

### Phase 7: UI Module - Main Window (Days 15-17)
**Goal**: Build activity viewing interface

#### Component: `ui/window.py` & `ui/activity_list.py`
**Responsibilities:**
- Display activity timeline
- Search and filter capabilities
- Activity detail views
- Export functionality

#### Implementation Details:
- List/Card view toggle
- Date-based grouping
- Real-time updates
- Screenshot preview

#### Test Cases:
- Data loading performance
- UI responsiveness
- Search functionality
- Memory management

---

### Phase 8: Main Module & Integration (Days 18-19)
**Goal**: Wire all components together

#### Component: `main/`
**Responsibilities:**
- Application lifecycle management
- Component initialization
- Event coordination
- System tray integration

#### Implementation Details:
- Single instance enforcement
- Background operation
- Menu bar integration
- Hotkey support

#### Test Cases:
- End-to-end flow
- Component communication
- Error propagation
- Resource cleanup

---

### Phase 9: Testing & Polish (Days 20-21)
**Goal**: Comprehensive testing and bug fixes

#### Tasks:
1. **Integration Testing**
   - Full workflow testing
   - Performance optimization
   - Memory leak detection
   - Error scenario testing

2. **User Experience**
   - UI polish
   - Animation smoothing
   - Feedback improvements
   - Documentation

---

## Technical Stack

### Core Dependencies:
- **Python 3.9+**: Main programming language
- **SQLite**: Local database
- **Tesseract/pytesseract**: OCR engine
- **Ollama**: Local LLM inference
- **PyQt5/Tkinter**: GUI framework
- **Pillow**: Image processing
- **SQLAlchemy**: ORM
- **pytest**: Testing framework

### Development Tools:
- **black**: Code formatting
- **flake8**: Linting
- **mypy**: Type checking
- **coverage**: Test coverage

## Testing Strategy

### Unit Tests (Per Module):
- Test individual functions
- Mock external dependencies
- Aim for 80%+ coverage

### Integration Tests:
- Test module interactions
- Database transactions
- API communications

### Manual Testing Checklist:
1. Screenshot capture in various apps
2. OCR accuracy on different content
3. LLM response quality
4. UI responsiveness
5. Memory usage over time
6. Error recovery

## Success Criteria

### MVP Features:
- [ ] Floating widget always visible
- [ ] One-click screenshot capture
- [ ] Accurate text extraction
- [ ] Intelligent activity categorization
- [ ] Searchable activity history
- [ ] Clean, responsive UI

### Performance Targets:
- Screenshot capture: < 1 second
- OCR processing: < 3 seconds
- LLM processing: < 5 seconds
- UI load time: < 2 seconds
- Memory usage: < 200MB idle

## Risk Mitigation

### Technical Risks:
1. **OCR Accuracy**: Have fallback to manual correction
2. **LLM Availability**: Cache common patterns
3. **Performance**: Implement async processing
4. **Privacy**: Local-only processing, encrypted storage

### Development Risks:
1. **Scope Creep**: Stick to MVP features
2. **Integration Issues**: Test early and often
3. **Platform Limitations**: Research Mac-specific APIs early

## Next Steps

1. Review and approve this plan
2. Set up development environment
3. Begin Phase 1 implementation
4. Daily progress reviews
5. Adjust timeline as needed

---

*This plan provides a structured approach to building FlowState v0.1 MVP with clear milestones and testable components. Each phase builds upon the previous, allowing for incremental development and testing.* 