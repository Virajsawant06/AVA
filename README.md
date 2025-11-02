# AVA Voice Assistant 🎤

A comprehensive AI-powered voice assistant with fullstack integration, featuring real email functionality, calendar management, mock interviews, and assignment grading capabilities.

![AVA Logo](demo-frontend/ava-logo.png)

## 🌟 Features

### 🎤 **Voice Interface**
- **Natural Language Processing** - Powered by Google Gemini AI
- **Voice Recognition** - OpenAI Whisper integration
- **Text-to-Speech** - Piper TTS for natural responses
- **Real-time Conversation** - WebSocket-based communication

### 📧 **Email Management**
- **AI-Powered Drafting** - Intelligent email composition
- **Contact Resolution** - Name-to-email mapping
- **SMTP Integration** - Real email sending via Gmail
- **Professional Templates** - Business email formatting

### 📅 **Calendar Integration**
- **Meeting Scheduling** - Automated calendar events
- **Email Invitations** - Automatic meeting invites
- **Smart Parsing** - Natural language date/time processing

### 🎭 **Specialized Agents**
- **Mock Interview Agent** - AI-powered interview practice
- **Assignment Checker** - Automated grading with feedback
- **Email Agent** - Professional email assistance
- **Web Search Agent** - Intelligent web browsing
- **OS Agent** - System command execution

## 🚀 Quick Start

### Prerequisites
- **Python 3.10+** (Conda recommended)
- **Node.js 18+**
- **Git**
- **Gmail Account** (for email functionality)

### 1. Clone Repository
```bash
git clone https://github.com/your-username/ava-voice-assistant.git
cd ava-voice-assistant
```

### 2. Environment Setup

#### Create Conda Environment
```bash
# Create new conda environment
conda create -n ava-env python=3.10 -y

# Activate environment
conda activate ava-env

# Install Python dependencies
pip install -r requirements.txt

# Install additional packages for voice processing
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
```

#### Install Node.js Dependencies
```bash
# Install Node.js packages
npm install

# Install frontend dependencies
cd frontend
npm install
cd ..
```

### 3. Configuration

#### Environment Variables
```bash
# Copy template
cp .env.template .env

# Edit configuration
nano .env
```

#### Required Configuration (.env)
```env
# Email Configuration
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
EMAIL_USERNAME=your-email@gmail.com
EMAIL_PASSWORD=your-app-password
DEFAULT_SENDER=your-email@gmail.com

# Google Gemini API
GEMINI_API_KEY=your-gemini-api-key

# Use Gemini instead of local LLM
USE_GEMINI=true

# System Configuration
NODE_ENV=development
LOG_LEVEL=info
MAX_MEMORY_USAGE_GB=4
ENABLE_MEMORY_MONITORING=true
```

#### Gmail App Password Setup
1. **Enable 2FA** on your Gmail account
2. **Generate App Password**: Google Account → Security → App passwords
3. **Use App Password** in EMAIL_PASSWORD field

#### Google Gemini API Setup
1. **Visit**: https://makersuite.google.com/app/apikey
2. **Create API Key**
3. **Add to .env** file

### 4. Model Setup (Optional - for local LLM)

> **Note**: Model files are not included in the repository due to GitHub's 100MB file size limit. Download them separately if you want to use local models instead of Gemini.

#### Option A: Use Google Gemini (Recommended)
```bash
# Set in .env file
USE_GEMINI=true
GEMINI_API_KEY=your-api-key

# No model downloads needed!
```

#### Option B: Download Local Models
```bash
# Create models directory
mkdir -p Llama-3.2-1B-Instruct
mkdir -p piper_models

# Download Llama 3.2 1B model (1GB+)
# Visit: https://huggingface.co/meta-llama/Llama-3.2-1B-Instruct
# Download: config.json, model.safetensors, tokenizer files

# Download Piper TTS models (60MB each)
cd piper_models
wget https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/lessac/medium/en_US-lessac-medium.onnx
wget https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US/lessac/medium/en_US-lessac-medium.onnx.json
cd ..

# Set in .env file
USE_GEMINI=false
```

#### Model Download Script
```bash
# Run the model download script (if available)
python scripts/download_models.py

# Or use Hugging Face CLI
pip install huggingface_hub
huggingface-cli download meta-llama/Llama-3.2-1B-Instruct --local-dir Llama-3.2-1B-Instruct
```

## 🎯 Running the Project

### Option 1: Full System (Recommended)
```bash
# Activate conda environment
conda activate ava-env

# Start complete system
npm start
```

This starts:
- **Python FastAPI** (port 8000)
- **Node.js Controller** (port 3000)
- **WebSocket Server** (port 3001)
- **Frontend Dashboard** (port 3000)

### Option 2: Demo Interface Only
```bash
# Navigate to demo
cd demo-frontend

# Start backend API
python simple-backend.py &

# Start frontend (new terminal)
python server.py

# Open browser
# http://localhost:8082
```

### Option 3: Individual Components

#### Python Service Only
```bash
conda activate ava-env
cd python
python main.py
```

#### Node.js Controller Only
```bash
node src/controller/index.js
```

#### Frontend Only
```bash
cd frontend
npm run dev
```

## 🧪 Testing

### Python Module Tests

#### Email Module
```bash
conda activate ava-env
python test-email-module.py
```

#### Voice Recognition
```bash
python test-real-voice.py
```

#### Gemini Integration
```bash
python test-gemini-only.py
```

#### Email Sending
```bash
python test-email-send.py
```

#### Full Voice Conversation
```bash
python full-voice-conversation.py
```

#### Quick Voice Test
```bash
python quick-voice-test.py
```

### Node.js Tests

#### Action Controller
```bash
node test-action-controller.js
```

#### File Operations
```bash
node test-file-operations.js
```

### System Integration Tests

#### Complete System Test
```bash
# Start system
npm start

# Test endpoints
curl http://localhost:8000/health
curl http://localhost:3000/api/health
```

#### Email Integration Test
```bash
conda activate ava-env
cd demo-frontend
python test-smtp.py
```

## 📁 Project Structure

```
ava-voice-assistant/
├── 📁 python/                 # Python AI modules
│   ├── main.py                # FastAPI server
│   ├── voice_module.py        # Voice processing
│   ├── llm_module.py          # AI/LLM integration
│   ├── email_module.py        # Email functionality
│   ├── contact_manager.py     # Contact management
│   └── config.py              # Configuration
├── 📁 src/controller/         # Node.js controller
│   ├── index.js               # Main controller
│   ├── dashboard.js           # WebSocket dashboard
│   ├── actionController.js    # System actions
│   ├── startupManager.js      # Service orchestration
│   └── logger.js              # Logging system
├── 📁 frontend/               # Next.js frontend
│   ├── app/                   # App router
│   ├── hooks/                 # React hooks
│   └── package.json           # Dependencies
├── 📁 demo-frontend/          # Standalone demo
│   ├── index.html             # Demo interface
│   ├── script.js              # Demo logic
│   ├── simple-backend.py      # Demo API
│   └── server.py              # Demo server
├── 📁 config/                 # Configuration files
│   ├── contacts.json          # Contact database
│   └── default.json           # System config
├── 📁 scripts/                # Utility scripts
│   └── startup.js             # System startup
├── 📁 logs/                   # Log files
├── 📁 Llama-3.2-1B-Instruct/ # Local LLM (optional)
├── 📁 piper_models/           # TTS models (optional)
├── .env                       # Environment config
├── requirements.txt           # Python dependencies
├── package.json               # Node.js dependencies
└── README.md                  # This file
```

## 🎭 Demo Features

### Mock Interview Agent
- **Realistic Interview** - AI-powered technical interviews
- **Natural Conversation** - Sentence-by-sentence display
- **Technical Questions** - Fullstack AI developer focus
- **Performance Feedback** - Detailed assessment

### Assignment Checker Agent
- **File Upload** - Drag & drop interface
- **Progress Tracking** - Real-time processing
- **AI Grading** - Automated assessment
- **Detailed Feedback** - Per-assignment comments
- **Export Results** - Downloadable reports

### Email Agent
- **Voice Commands** - "Send email to Krishna"
- **Contact Resolution** - Name-to-email mapping
- **Draft Preview** - Review before sending
- **Real SMTP** - Actually sends emails

## 🔧 Development

### Adding New Agents
1. **Create Agent Config** in `script.js`
2. **Add Plugin** to modal
3. **Implement Handler** method
4. **Add Conversation** flow

### Environment Management
```bash
# List conda environments
conda env list

# Activate AVA environment
conda activate ava-env

# Deactivate environment
conda deactivate

# Update dependencies
pip install -r requirements.txt --upgrade

# Export environment
conda env export > environment.yml
```

### Debugging

#### Check System Status
```bash
# Python service health
curl http://localhost:8000/health

# Node.js controller health
curl http://localhost:3000/api/health

# Check running processes
ps aux | grep python
ps aux | grep node
```

#### View Logs
```bash
# System logs
tail -f logs/ava-*.log

# Python service logs
tail -f logs/python-service.log

# Node.js controller logs
tail -f logs/controller.log
```

#### Port Management
```bash
# Check port usage
netstat -ano | findstr ":3000\|:3001\|:8000"

# Kill processes on ports
taskkill /F /IM python.exe
taskkill /F /IM node.exe
```

## � Troublmeshooting

### Common Issues

#### 1. Conda Environment Issues
```bash
# Recreate environment
conda deactivate
conda env remove -n ava-env
conda create -n ava-env python=3.10 -y
conda activate ava-env
pip install -r requirements.txt
```

#### 2. Port Conflicts
```bash
# Kill all processes
taskkill /F /IM python.exe
taskkill /F /IM node.exe

# Restart system
npm start
```

#### 3. Email Not Sending
- **Check Gmail App Password** - Must use app password, not regular password
- **Verify SMTP Settings** - Gmail requires TLS on port 587
- **Test SMTP** - Run `python test-smtp.py`

#### 4. Gemini API Issues
- **Check API Key** - Verify in Google AI Studio
- **Check Quota** - Ensure API limits not exceeded
- **Test Connection** - Run `python test-gemini-only.py`

#### 5. Voice Recognition Issues
- **Check Microphone** - Ensure proper permissions
- **Test Audio** - Run `python test-real-voice.py`
- **Check Dependencies** - Verify PyAudio installation

### Performance Optimization

#### Memory Management
```bash
# Monitor memory usage
python -c "import psutil; print(f'Memory: {psutil.virtual_memory().percent}%')"

# Adjust memory limits in .env
MAX_MEMORY_USAGE_GB=6
ENABLE_MEMORY_MONITORING=true
```

#### CPU Optimization
```bash
# Check CPU usage
python -c "import psutil; print(f'CPU: {psutil.cpu_percent()}%')"

# Adjust worker processes
WORKER_PROCESSES=2
```

## 📊 Monitoring

### Health Checks
- **Python Service**: http://localhost:8000/health
- **Node.js Controller**: http://localhost:3000/api/health
- **Performance Report**: http://localhost:3000/api/performance/report

### Metrics
- **Response Times** - API endpoint performance
- **Memory Usage** - System resource monitoring
- **Error Rates** - Failure tracking
- **Voice Processing** - Recognition accuracy

## 🤝 Contributing

### Development Setup
```bash
# Fork repository
git clone https://github.com/your-username/ava-voice-assistant.git

# Create feature branch
git checkout -b feature/new-agent

# Make changes and test
conda activate ava-env
npm test

# Commit and push
git commit -m "Add new agent functionality"
git push origin feature/new-agent
```

### Code Style
- **Python** - Follow PEP 8
- **JavaScript** - Use ESLint configuration
- **Documentation** - Update README for new features

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **OpenAI Whisper** - Voice recognition
- **Google Gemini** - AI language model
- **Piper TTS** - Text-to-speech synthesis
- **FastAPI** - Python web framework
- **Next.js** - React framework

## 📞 Support

### Getting Help
- **GitHub Issues** - Bug reports and feature requests
- **Documentation** - Check project wiki
- **Community** - Join discussions

### Contact
- **Email** - your-email@domain.com
- **GitHub** - @your-username
- **Discord** - AVA Community Server

---

**🎤 Ready to build the future of voice assistants? Start with `conda activate ava-env && npm start`!**