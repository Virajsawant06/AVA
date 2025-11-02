# Google Gemini Integration for AVA Voice Assistant

This document explains how AVA integrates with Google Gemini AI for demonstration purposes while maintaining the local LLM architecture for production use.

## 🎯 Purpose

- **Demonstration**: Show AVA working with cloud-based AI for better responses
- **Flexibility**: Easy switching between local and cloud AI backends
- **Development**: Test advanced AI capabilities without local model constraints
- **Production Ready**: Maintains local LLM as the primary production option

## 🏗️ Architecture

### Dual Backend Support
```
AVA Voice Assistant
├── Local LLM Backend (Production)
│   ├── Llama-3.2-1B-Instruct (Quantized)
│   ├── CPU-only inference
│   ├── Fully offline
│   └── Privacy-focused
└── Gemini Backend (Demonstration)
    ├── Google Gemini Pro
    ├── Cloud-based processing
    ├── Advanced language understanding
    └── Natural conversation flow
```

### Configuration-Driven Selection
The system automatically chooses the backend based on:
1. `USE_GEMINI` environment variable
2. `GEMINI_API_KEY` availability
3. `google-generativeai` library installation
4. Fallback to local LLM if Gemini unavailable

## 🚀 Quick Setup

### Option 1: Automated Setup
```bash
# Run the setup script
npm run setup:gemini

# This will:
# 1. Install google-generativeai library
# 2. Prompt for API key
# 3. Configure environment variables
# 4. Enable Gemini in .env
```

### Option 2: Manual Setup
```bash
# 1. Install the library
pip install google-generativeai

# 2. Get API key from https://makersuite.google.com/app/apikey

# 3. Configure .env file
echo "GEMINI_API_KEY=your-api-key-here" >> .env
echo "USE_GEMINI=true" >> .env

# 4. Restart AVA
npm start
```

## 🔧 Configuration

### Environment Variables
```bash
# Enable/disable Gemini
USE_GEMINI=true                    # Use Gemini AI
USE_GEMINI=false                   # Use local Llama model

# Gemini API configuration
GEMINI_API_KEY=your-api-key-here   # Required for Gemini
```

### Python Configuration (python/config.py)
```python
LLM_CONFIG = {
    # ... existing local LLM config ...
    
    # Gemini settings
    "use_gemini": os.getenv("USE_GEMINI", "false").lower() == "true",
    "gemini_model": "gemini-pro",
    "gemini_temperature": 0.7,
    "gemini_max_tokens": 256
}
```

## 🎮 Usage

### Switching Backends
```bash
# Enable Gemini for demonstration
npm run gemini:enable

# Disable Gemini (use local LLM)
npm run gemini:disable

# Test the integration
python test-gemini-integration.py
```

### Voice Commands (Same for Both Backends)
```
"open Spotify"                           → App launch
"search Google for weather today"        → Web search  
"draft email to john@example.com"        → Email composition
"schedule meeting tomorrow at 2 PM"      → Calendar event
```

### Response Differences

**Local LLM (Template-based)**:
```
User: "open Spotify"
AVA:  "Opening Spotify..."
```

**Gemini (Natural conversation)**:
```
User: "open Spotify" 
AVA:  "Sure! I'm opening Spotify for you now."
```

## 🔍 Technical Implementation

### LLM Module Architecture
```python
class LLMModule:
    def __init__(self):
        # Detect configuration
        self._use_gemini = config.get("llm", {}).get("use_gemini", False)
        
        # Initialize appropriate backend
        if self._use_gemini and GEMINI_AVAILABLE:
            self._initialize_gemini()
        else:
            # Use local Llama model
    
    async def parse_intent(self, text: str) -> Intent:
        # Route to appropriate backend
        if self._use_gemini:
            return await self._parse_intent_with_gemini(text)
        else:
            return await self._parse_intent_with_llm(text)
    
    async def generate_response(self, intent: Intent) -> LLMResponse:
        # Route to appropriate backend
        if self._use_gemini:
            return await self._generate_response_with_gemini(intent)
        else:
            return self._generate_template_response(intent)
```

### Graceful Fallback
```python
# Automatic fallback chain:
# 1. Try Gemini (if configured)
# 2. Fall back to local LLM
# 3. Fall back to pattern matching
# 4. Return "unknown" intent

try:
    return await self._parse_intent_with_gemini(text)
except Exception:
    return await self._parse_intent_with_llm(text)
```

## 🧪 Testing

### Integration Test
```bash
# Test both backends
python test-gemini-integration.py

# Expected output:
# 🤖 Using Google Gemini for AI processing
# Test 1: 'open Spotify'
# Intent: app_launch
# Confidence: 0.90
# Response: Sure! I'm opening Spotify for you now.
```

### Manual Testing
```bash
# Start AVA with Gemini
USE_GEMINI=true npm start

# Test voice commands through dashboard
# Compare responses with local LLM
```

## 📊 Performance Comparison

| Aspect | Local LLM | Gemini |
|--------|-----------|---------|
| **Response Time** | ~2-5s | ~1-3s |
| **Memory Usage** | ~800MB | ~50MB |
| **Internet Required** | No | Yes |
| **Privacy** | Full | Cloud-based |
| **Response Quality** | Good | Excellent |
| **Customization** | High | Limited |
| **Cost** | Free | API usage |

## 🔒 Security Considerations

### Local LLM
- ✅ All processing happens locally
- ✅ No data leaves your machine
- ✅ Complete privacy control
- ✅ No API key management

### Gemini
- ⚠️ Voice commands sent to Google
- ⚠️ API key must be secured
- ⚠️ Internet connection required
- ⚠️ Subject to Google's privacy policy

## 🚀 Production Deployment

### Recommended Configuration
```bash
# Production (local LLM)
USE_GEMINI=false

# Development/Demo (Gemini)
USE_GEMINI=true
GEMINI_API_KEY=your-demo-key
```

### Deployment Checklist
- [ ] Remove or secure API keys in production
- [ ] Set `USE_GEMINI=false` for production
- [ ] Ensure local model files are available
- [ ] Test fallback mechanisms
- [ ] Monitor memory usage

## 🛠️ Troubleshooting

### Common Issues

**Gemini not working**:
```bash
# Check installation
pip list | grep google-generativeai

# Check API key
echo $GEMINI_API_KEY

# Check configuration
python -c "import os; print('USE_GEMINI:', os.getenv('USE_GEMINI'))"
```

**Fallback to local LLM**:
```bash
# Check logs for fallback reasons
grep "Gemini" logs/ava-python.log

# Common causes:
# - Missing API key
# - Network issues  
# - API quota exceeded
# - Library not installed
```

**Performance issues**:
```bash
# Monitor memory usage
curl http://localhost:3000/api/performance/report

# Check processing times in logs
grep "processing_time" logs/ava-python.log
```

## 🔮 Future Enhancements

### Planned Features
- [ ] Multiple Gemini model support (gemini-pro, gemini-pro-vision)
- [ ] Hybrid processing (local + cloud)
- [ ] Response caching for common queries
- [ ] A/B testing framework
- [ ] Custom prompt templates
- [ ] Usage analytics and monitoring

### Integration Ideas
- [ ] OpenAI GPT integration
- [ ] Anthropic Claude integration
- [ ] Local model fine-tuning
- [ ] Multi-modal support (text + images)

## 📚 Resources

- [Google AI Studio](https://makersuite.google.com/)
- [Gemini API Documentation](https://ai.google.dev/docs)
- [AVA Configuration Guide](./CONFIGURATION.md)
- [Local LLM Setup](./README.md#ai-backend-options)

---

**Note**: This integration is designed for demonstration purposes. For production use, we recommend the local LLM backend for privacy, reliability, and cost considerations.