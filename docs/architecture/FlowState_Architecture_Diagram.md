# FlowState Architecture Diagram

Below is a comprehensive architecture diagram of the FlowState project showing the main components and their interactions:

```mermaid
graph TB
    %% Main Components
    Frontend["Frontend (Tauri + React)"]
    Backend["Backend (Python)"]
    Database[(SQLite Database)]
    
    %% Frontend Components
    ReactUI["React UI Components"]
    Stores["Zustand Stores"]
    Services["API Services"]
    TauriBackend["Tauri (Rust) Backend"]
    
    %% Backend Components
    MainApp["Main App"]
    IPCServer["IPC Server"]
    SnapshotService["Snapshot Service"]
    ScreenshotCapture["Screenshot Capture"]
    OCREngine["OCR Engine"]
    OCRService["OCR Service"]
    ProcessorService["Processor Service"]
    LLMEngine["LLM Engine"]
    DBManager["Database Manager"]
    ActivityRepository["Activity Repository"]
    
    %% Integrations
    LocalLLM["Ollama / DeepSeek-R1"]
    EasyOCRLib["EasyOCR"]
    
    %% Relationships - Frontend
    Frontend --> ReactUI
    Frontend --> TauriBackend
    ReactUI --> Stores
    Stores --> Services
    Services --> TauriBackend
    
    %% Relationships - Tauri to Backend
    TauriBackend <-.IPC Communication.-> IPCServer
    
    %% Relationships - Backend Core
    Backend --> MainApp
    Backend --> IPCServer
    MainApp --> SnapshotService
    MainApp --> OCRService
    MainApp --> ProcessorService
    MainApp --> ActivityRepository
    
    %% Relationships - Services
    SnapshotService --> ScreenshotCapture
    OCRService --> OCREngine
    ProcessorService --> LLMEngine
    ActivityRepository --> DBManager
    DBManager --> Database
    
    %% External Integrations
    OCREngine --> EasyOCRLib
    LLMEngine --> LocalLLM
    
    %% Data Flow
    ScreenshotCapture -- "1. Screenshots" --> OCREngine
    OCREngine -- "2. Extracted Text" --> OCRService
    OCRService -- "3. Processed Text" --> ProcessorService
    LLMEngine -- "4. Analysis" --> ProcessorService
    ProcessorService -- "5. Activities" --> ActivityRepository
    ActivityRepository -- "6. Stored Data" --> Database
    IPCServer -- "7. Activity Data" --> TauriBackend
    TauriBackend -- "8. UI Updates" --> ReactUI
    
    %% Component Descriptions
    classDef frontend fill:#ffcc99,stroke:#333,stroke-width:2px
    classDef backend fill:#ccffcc,stroke:#333,stroke-width:2px
    classDef database fill:#ccccff,stroke:#333,stroke-width:2px
    classDef externalService fill:#ffcccc,stroke:#333,stroke-width:2px
    
    class Frontend,ReactUI,Stores,Services,TauriBackend frontend
    class Backend,MainApp,IPCServer,SnapshotService,ScreenshotCapture,OCREngine,OCRService,ProcessorService,LLMEngine,DBManager,ActivityRepository backend
    class Database database
    class LocalLLM,EasyOCRLib externalService
```

## Component Details

### Frontend Layer (Tauri + React)
- **React UI Components**: Main UI interface for the user, displaying activities and insights
- **Zustand Stores**: State management using Zustand for React
- **API Services**: Interface with Tauri commands to communicate with backend
- **Tauri Backend**: Rust-based backend that bridges the UI with the Python services

### Backend Python Services
- **Main App**: Core application orchestrating all components
- **IPC Server**: Handles communication between Tauri and Python services
- **Screenshot Services**:
  - **Snapshot Service**: Manages screenshot queue and workflow
  - **Screenshot Capture**: Captures screenshots using the mss library

### OCR Processing Pipeline
- **OCR Engine**: Utilizes EasyOCR for text extraction from images
- **OCR Service**: Manages OCR workflow and preprocessing

### LLM Processing Pipeline
- **Processor Service**: Coordinates text processing and activity creation
- **LLM Engine**: Integrates with Ollama's DeepSeek-R1 model for text analysis
- **Text Chunking**: Optimizes large text handling with intelligent chunking strategies

### Database Integration
- **Database Manager**: Handles database connections and schema management
- **Activity Repository**: Provides data access layer for activities
- **SQLite Database**: Persistent storage for all activities and metadata

### Data Flow
1. Screenshots are captured via the Screenshot Capture service
2. Images are processed through OCR to extract text
3. Extracted text is passed to the LLM service for analysis
4. LLM generates insights, classifications, and metadata
5. Processed data is stored as Activities in the database
6. The UI retrieves and displays processed activities

## Architecture Principles
- **Process Isolation**: Critical components run in isolated processes for stability
- **Memory Efficiency**: Optimized image and text processing to reduce memory usage
- **Real-time Processing**: Fast screenshot to activity pipeline (< 5 seconds total)
- **Privacy-focused**: Sensitive content detection and exclusion
- **Resilient**: Fallback mechanisms and error recovery throughout the pipeline