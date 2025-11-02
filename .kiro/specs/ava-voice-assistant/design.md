# AVA Voice Assistant - Design Document

## Overview

AVA (AI Voice Assistant) is a local voice-controlled assistant system built with a hybrid Node.js/Python architecture optimized for low-end PCs with 8GB RAM and no GPU. The system uses Node.js as the main orchestration layer with Python FastAPI services handling AI-intensive tasks using CPU-only inference.

The architecture prioritizes memory efficiency and CPU optimization, eliminating dependencies on external APIs and GPU acceleration while providing real-time voice interaction capabilities through a lightweight web-based dashboard interface.

## Architecture

### High-Level Architecture

```mermaid
graph TB
    User[User Voice Input] --> Mic[Microphone]
    Mic --> Node[Node.js Controller]
    Node --> FastAPI[Python FastAPI Server]
    FastAPI --> Voice[Voice Module]
    FastAPI --> LLM[LLM Module]
    FastAPI --> Email[Email Module]
    FastAPI --> Calendar[Calendar Module]
    
    Voice --> Whisper[Whisper Tiny]
    Voice --> Piper[Piper TTS]
    LLM --> Llama[Llama-3.2-1B-Instruct]
    
    Node --> Dashboard[Web Dashboard]
    Node --> Actions[Action Controller]
    Actions --> Browser[Chrome/Puppeteer]
    Actions --> Apps[System Applications]
    
    Dashboard --> WebUI[Real-time Web Interface]
```

### Component Architecture

The system follows a microservices-like pattern with clear separation of concerns:

1. **Node.js Layer**: Main orchestration, web dashboard, system actions
2. **Python FastAPI Layer**: AI processing, speech, LLM, email, calendar
3. **Local AI Models**: Whisper, Piper TTS, Llama-3.2-1B-Instruct
4. **System Integration**: Browser automation, application launching

## Components and Interfaces

### Node.js Controller (`src/controller/`)

**Primary Responsibilities:**
- Main application entry point and process orchestration
- HTTP server for web dashboard
- WebSocket connections for real-time updates
- System action execution (app launching, browser automation)
- Communication with Python FastAPI services

**Key Files:**
- `index.js` - Main application entry point
- `dashboard.js` - Web dashboard server and WebSocket handling
- `actionController.js` - System actions (apps, browser automation)
- `apiClient.js` - FastAPI communication client

**Interfaces:**
```javascript
// API Client Interface
class APIClient {
  async processVoiceCommand(audioBuffer)
  async generateResponse(text, context)
  async draftEmail(recipient, context)
  async scheduleEvent(title, date, time)
}

// Action Controller Interface
class ActionController {
  async openApplication(appName)
  async performWebSearch(engine, query)
  async executeSystemCommand(command)
}
```

### Python FastAPI Server (`python/`)

**Primary Responsibilities:**
- REST API endpoints for AI processing
- Voice processing (speech-to-text, text-to-speech)
- Direct LLM inference with quantized Llama-3.2-1B-Instruct model
- Intent parsing and response generation
- Email composition and sending
- Calendar event management

**Key Modules:**
- `main.py` - FastAPI application and routing
- `voice_module.py` - Speech processing with Whisper/Piper
- `llm_module.py` - Ollama integration and intent parsing
- `email_module.py` - Email composition and sending
- `calendar_module.py` - Calendar integration

**API Endpoints:**
```python
# Voice Processing
POST /api/voice/transcribe
POST /api/voice/synthesize

# LLM Processing
POST /api/llm/process-intent
POST /api/llm/generate-response

# Email Operations
POST /api/email/draft
POST /api/email/send

# Calendar Operations
POST /api/calendar/create-event
GET /api/calendar/events
```

### Voice Module (`python/voice_module.py`)

**Responsibilities:**
- Audio capture and preprocessing
- Speech-to-text using Whisper Tiny
- Text-to-speech using Piper TTS
- Audio quality optimization

**Interface:**
```python
class VoiceModule:
    def transcribe_audio(self, audio_data: bytes) -> str
    def synthesize_speech(self, text: str) -> bytes
    def configure_audio_settings(self, settings: dict)
```

### LLM Module (`python/llm_module.py`)

**Responsibilities:**
- Direct inference with quantized Llama-3.2-1B-Instruct model
- Intent parsing and classification
- Context-aware response generation
- Command parameter extraction

**Interface:**
```python
class LLMModule:
    def load_model(self, model_path: str) -> None
    def parse_intent(self, text: str) -> Intent
    def generate_response(self, intent: Intent, context: dict) -> str
    def extract_parameters(self, text: str, intent_type: str) -> dict
```

### Email Module (`python/email_module.py`)

**Responsibilities:**
- Email composition using LLM
- SMTP integration for sending
- Email template management
- Recipient validation

**Interface:**
```python
class EmailModule:
    def draft_email(self, recipient: str, context: str) -> EmailDraft
    def send_email(self, draft: EmailDraft) -> bool
    def validate_recipient(self, email: str) -> bool
```

### Calendar Module (`python/calendar_module.py`)

**Responsibilities:**
- Calendar event creation
- Date/time parsing and validation
- Integration with system calendar
- Event conflict detection

**Interface:**
```python
class CalendarModule:
    def create_event(self, title: str, date: str, time: str) -> Event
    def parse_datetime(self, date_str: str, time_str: str) -> datetime
    def check_conflicts(self, event: Event) -> List[Event]
```

## Data Models

### Core Data Structures

```python
# Intent Classification
class Intent:
    type: str  # 'app_launch', 'web_search', 'email_draft', 'calendar_event'
    confidence: float
    parameters: dict
    raw_text: str

# Voice Command
class VoiceCommand:
    audio_data: bytes
    transcription: str
    timestamp: datetime
    processing_time: float

# Email Draft
class EmailDraft:
    recipient: str
    subject: str
    body: str
    sender: str
    created_at: datetime

# Calendar Event
class Event:
    title: str
    start_time: datetime
    end_time: datetime
    description: str
    location: str
```

### Dashboard Data Models

```javascript
// System Status
interface SystemStatus {
  voice_module: 'active' | 'inactive' | 'error';
  llm_module: 'active' | 'inactive' | 'error';
  fastapi_server: 'active' | 'inactive' | 'error';
  ollama: 'active' | 'inactive' | 'error';
}

// Command Log Entry
interface CommandLog {
  id: string;
  timestamp: Date;
  command: string;
  intent: string;
  status: 'listening' | 'processing' | 'executing' | 'completed' | 'error';
  response: string;
  execution_time: number;
}
```

## Error Handling

### Error Categories and Responses

1. **Audio Processing Errors**
   - Microphone access denied
   - Audio quality too low
   - Whisper transcription failure

2. **LLM Processing Errors**
   - Model loading failure
   - Inference timeout or memory issues
   - Response generation failure

3. **System Action Errors**
   - Application not found
   - Browser automation failure
   - Permission denied for system commands

4. **Email/Calendar Errors**
   - SMTP configuration issues
   - Calendar service unavailable
   - Invalid date/time formats

### Error Handling Strategy

```python
# Centralized error handling in FastAPI
class AVAException(Exception):
    def __init__(self, message: str, error_code: str, recoverable: bool = True):
        self.message = message
        self.error_code = error_code
        self.recoverable = recoverable

# Error response format
{
    "success": false,
    "error": {
        "code": "VOICE_TRANSCRIPTION_FAILED",
        "message": "Unable to transcribe audio input",
        "recoverable": true,
        "suggested_action": "Please try speaking more clearly"
    }
}
```

## Testing Strategy

### Unit Testing Approach

1. **Python Components**
   - pytest for all Python modules
   - Mock model inference for faster testing
   - Test audio processing with sample files
   - Validate intent parsing accuracy with quantized model

2. **Node.js Components**
   - Jest for JavaScript testing
   - Mock FastAPI responses
   - Test WebSocket communication
   - Validate system action execution

3. **Integration Testing**
   - End-to-end command processing
   - FastAPI-Node.js communication
   - Real audio input/output testing
   - Dashboard real-time updates

### Testing Data

```python
# Sample test cases
TEST_COMMANDS = [
    "open Notion",
    "search Google for weather today",
    "draft email to john@example.com about meeting",
    "schedule meeting tomorrow at 2 PM",
    "search Wikipedia for artificial intelligence"
]

# Expected intents
EXPECTED_INTENTS = [
    {"type": "app_launch", "app": "notion"},
    {"type": "web_search", "engine": "google", "query": "weather today"},
    {"type": "email_draft", "recipient": "john@example.com", "context": "meeting"},
    {"type": "calendar_event", "title": "meeting", "date": "tomorrow", "time": "2 PM"},
    {"type": "web_search", "engine": "wikipedia", "query": "artificial intelligence"}
]
```

### Performance Testing

- Voice processing latency (target: <5 seconds on 8GB systems)
- LLM response time (target: <3 seconds with CPU inference)
- Dashboard update frequency (target: real-time with minimal memory footprint)
- Memory usage monitoring (target: <4GB total system usage)
- CPU utilization tracking (optimized for multi-core without GPU)
- Low-end PC compatibility testing (8GB RAM, no GPU)

## Deployment and Configuration

### Local Development Setup

1. **Prerequisites**
   - Node.js 18+
   - Python 3.9+
   - Minimum 8GB RAM (4GB available for AVA)
   - Chrome browser
   - No GPU required (CPU-only inference)

2. **Installation Process**
   ```bash
   npm install
   pip install -r requirements.txt
   # Quantized model already included in project directory
   ```

3. **Memory Optimization**
   - Close unnecessary applications before running AVA
   - Ensure at least 4GB free RAM available
   - Use CPU-only PyTorch installation to save memory

3. **Configuration Files**
   - `config/default.json` - Node.js configuration
   - `python/config.py` - Python service configuration
   - `.env` - Environment variables

### Service Dependencies

```yaml
# docker-compose.yml for local development
version: '3.8'
services:
  ava-python:
    build: ./python
    ports:
      - "8000:8000"
    volumes:
      - ./models:/app/models
  
  ava-node:
    build: .
    ports:
      - "3000:3000"
    depends_on:
      - ava-python
```

This design provides a robust, scalable architecture for the AVA voice assistant while maintaining the requirement for local execution and minimal external dependencies.