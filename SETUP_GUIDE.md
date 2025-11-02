# AVA Voice Assistant - Complete Setup Guide

This comprehensive guide will walk you through setting up AVA Voice Assistant from scratch, including troubleshooting common issues and optimizing performance.

## 📋 Pre-Installation Checklist

Before starting, ensure your system meets the requirements:

### System Requirements Verification

```bash
# Check Node.js version (need 18.0.0+)
node --version

# Check Python version (need 3.9+)
python --version  # or python3 --version on Linux/macOS

# Check available memory (need 8GB+ total, 4GB+ free)
# Windows
wmic computersystem get TotalPhysicalMemory

# Linux/macOS
free -h  # Linux
vm_stat | head -5  # macOS

# Check available disk space (need 2GB+)
df -h .  # Linux/macOS
dir  # Windows
```

### Required Software Installation

#### Node.js Installation
```bash
# Download from https://nodejs.org/
# Or use package managers:

# Windows (using Chocolatey)
choco install nodejs

# macOS (using Homebrew)
brew install node

# Linux (Ubuntu/Debian)
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt-get install -y nodejs
```

#### Python Installation
```bash
# Download from https://python.org/downloads/
# Or use package managers:

# Windows (using Chocolatey)
choco install python

# macOS (using Homebrew)
brew install python@3.9

# Linux (Ubuntu/Debian)
sudo apt update
sudo apt install python3 python3-pip
```

#### Chrome/Chromium Installation
```bash
# Required for web automation features

# Windows: Download from https://www.google.com/chrome/
# macOS: Download from https://www.google.com/chrome/
# Linux (Ubuntu/Debian)
wget -q -O - https://dl.google.com/linux/linux_signing_key.pub | sudo apt-key add -
sudo sh -c 'echo "deb [arch=amd64] http://dl.google.com/linux/chrome/deb/ stable main" >> /etc/apt/sources.list.d/google-chrome.list'
sudo apt update
sudo apt install google-chrome-stable
```

## 🚀 Installation Process

### Step 1: Clone Repository

```bash
# Clone the repository
git clone <repository-url>
cd ava-voice-assistant

# Verify directory structure
ls -la
```

### Step 2: Automated Setup

```bash
# Run complete setup (recommended)
npm run setup

# This command will:
# 1. Install Node.js dependencies
# 2. Install frontend dependencies
# 3. Install Python dependencies
# 4. Verify system requirements
# 5. Create necessary directories
```

### Step 3: Manual Setup (if automated fails)

```bash
# Install Node.js dependencies
npm install

# Install frontend dependencies
cd frontend
npm install
cd ..

# Install Python dependencies
pip install -r requirements.txt
# or on some systems:
pip3 install -r requirements.txt

# Create required directories
mkdir -p logs temp cache temp/uploads
```

### Step 4: Model Setup

The Llama-3.2-1B-Instruct model should be included in the repository. If missing:

```bash
# Install Hugging Face CLI
pip install huggingface_hub

# Download the model
huggingface-cli download meta-llama/Llama-3.2-1B-Instruct --local-dir ./Llama-3.2-1B-Instruct

# Verify model files
ls -la Llama-3.2-1B-Instruct/
# Should contain: config.json, model.safetensors, tokenizer.json, etc.
```

### Step 5: Configuration

```bash
# Copy environment template
cp .env.template .env

# Edit configuration file
# Windows: notepad .env
# Linux/macOS: nano .env
```

#### Essential Configuration Options

```bash
# Memory settings (adjust based on your system)
MAX_MEMORY_USAGE_GB=4
ENABLE_MEMORY_MONITORING=true

# Service ports (change if conflicts occur)
NODE_SERVER_PORT=3000
WEBSOCKET_PORT=3001
PYTHON_SERVICE_PORT=8000

# Logging settings
LOG_LEVEL=info
ENABLE_FILE_LOGGING=true

# Audio settings
AUDIO_SAMPLE_RATE=16000
PREFERRED_VOICE=en_US-lessac-medium

# Email settings (optional)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASS=your-app-password
```

### Step 6: System Verification

```bash
# Run comprehensive system check
npm run check

# This will verify:
# - Node.js and Python installations
# - Required dependencies
# - Model files
# - System resources
# - Port availability
```

### Step 7: First Launch

```bash
# Start AVA with verbose output
npm run start:verbose

# Watch for startup messages:
# ✅ Configuration loaded
# ✅ Dependencies verified
# ✅ Python service started
# ✅ Dashboard initialized
# 🌐 AVA Controller running on http://localhost:3000
```

## 🔧 Configuration Details

### Audio Configuration

Edit `config/audio-settings.json`:

```json
{
  "input": {
    "sample_rate": 16000,
    "channels": 1,
    "chunk_size": 1024,
    "silence_threshold": 0.01,
    "noise_reduction": true
  },
  "whisper": {
    "model_size": "tiny",
    "language": "en",
    "temperature": 0.0,
    "no_speech_threshold": 0.6
  },
  "piper": {
    "voice": "en_US-lessac-medium",
    "speaker_id": 0,
    "speed": 1.0,
    "volume": 0.8
  }
}
```

### System Paths Configuration

Edit `config/system-paths.json`:

```json
{
  "models": {
    "llama": "./Llama-3.2-1B-Instruct",
    "piper": "./piper_models"
  },
  "data": {
    "logs": "./logs",
    "temp": "./temp",
    "cache": "./cache"
  },
  "executables": {
    "python": {
      "windows": "python",
      "linux": "python3",
      "darwin": "python3"
    },
    "chrome": {
      "windows": "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
      "linux": "/usr/bin/google-chrome",
      "darwin": "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    }
  }
}
```

### Performance Tuning

Edit `config/default.json`:

```json
{
  "system": {
    "max_memory_usage_mb": 4096,
    "cpu_cores": "auto",
    "enable_memory_monitoring": true,
    "memory_warning_threshold": 0.8,
    "memory_cleanup_interval": 300000
  },
  "inference": {
    "device": "cpu",
    "num_threads": 4,
    "use_quantization": true,
    "batch_size": 1
  }
}
```

## 🚨 Troubleshooting

### Common Installation Issues

#### Issue: Node.js version too old
```bash
# Error: Node.js version 16.x.x is not supported
# Solution: Update Node.js
npm install -g n
n latest
```

#### Issue: Python not found
```bash
# Error: Python not found
# Solution: Install Python and add to PATH
# Windows: Add Python to system PATH
# Linux/macOS: Install python3 package
```

#### Issue: Permission denied
```bash
# Error: EACCES permission denied
# Solution: Fix npm permissions
sudo chown -R $(whoami) ~/.npm
# Or use npm prefix
npm config set prefix ~/.npm-global
```

#### Issue: Port already in use
```bash
# Error: Port 3000 already in use
# Solution: Change ports in .env
NODE_SERVER_PORT=3001
WEBSOCKET_PORT=3002
PYTHON_SERVICE_PORT=8001
```

#### Issue: Model files missing
```bash
# Error: Model files not found
# Solution: Download model manually
huggingface-cli download meta-llama/Llama-3.2-1B-Instruct --local-dir ./Llama-3.2-1B-Instruct
```

#### Issue: Memory errors
```bash
# Error: Out of memory
# Solution: Reduce memory usage
MAX_MEMORY_USAGE_GB=3
# Close other applications
# Restart system
```

### Runtime Issues

#### Issue: Python service won't start
```bash
# Check Python dependencies
pip list | grep -E "(fastapi|uvicorn|transformers)"

# Test Python service manually
cd python
python -m uvicorn main:app --host 0.0.0.0 --port 8000

# Check for port conflicts
netstat -an | grep 8000
```

#### Issue: Voice recognition not working
```bash
# Check audio settings
npm run check

# Test microphone access
# Ensure browser has microphone permissions
# Check system audio settings
```

#### Issue: High memory usage
```bash
# Monitor memory usage
curl http://localhost:3000/api/performance/report

# Trigger garbage collection
curl -X POST http://localhost:3000/api/performance/gc

# Restart with lower limits
MAX_MEMORY_USAGE_GB=3 npm start
```

### Performance Issues

#### Issue: Slow voice processing
```bash
# Check performance metrics
curl http://localhost:3000/api/performance/recommendations

# Optimize audio settings
# Reduce model complexity
# Check system resources
```

#### Issue: High CPU usage
```bash
# Monitor CPU usage
top  # Linux/macOS
taskmgr  # Windows

# Reduce concurrent processing
# Check for background tasks
# Optimize inference settings
```

## 📊 Monitoring and Maintenance

### Health Monitoring

```bash
# Check system health
curl http://localhost:3000/api/health

# Check Python service health
curl http://localhost:8000/health

# Get detailed status
curl http://localhost:8000/health/detailed
```

### Performance Monitoring

```bash
# Get performance report
curl http://localhost:3000/api/performance/report

# Get optimization recommendations
curl http://localhost:3000/api/performance/recommendations

# Monitor logs
tail -f logs/ava-main.log
```

### Log Management

```bash
# View recent logs
tail -n 100 logs/ava-main.log

# Search for errors
grep "ERROR" logs/ava-*.log

# View performance logs
grep "performance" logs/ava-main.log

# Clean old logs (automatic, but can be manual)
find logs/ -name "*.log.*" -mtime +7 -delete
```

### Regular Maintenance

```bash
# Weekly maintenance script
#!/bin/bash

# Update dependencies
npm update
pip install -r requirements.txt --upgrade

# Clean logs
find logs/ -name "*.log.*" -mtime +7 -delete

# Clean cache
rm -rf cache/*
rm -rf temp/*

# Restart services
npm start
```

## 🔄 Updates and Upgrades

### Updating AVA

```bash
# Pull latest changes
git pull origin main

# Update dependencies
npm run setup

# Restart services
npm start
```

### Model Updates

```bash
# Update to newer model version
huggingface-cli download meta-llama/Llama-3.2-1B-Instruct --local-dir ./Llama-3.2-1B-Instruct --force-download

# Restart AVA
npm start
```

## 🎯 Optimization Tips

### Memory Optimization

1. **Reduce model cache size**
2. **Enable automatic garbage collection**
3. **Close unnecessary applications**
4. **Use swap file if needed**
5. **Monitor memory usage regularly**

### CPU Optimization

1. **Adjust thread count based on CPU cores**
2. **Use CPU-only inference settings**
3. **Reduce concurrent processing**
4. **Optimize audio chunk sizes**
5. **Monitor CPU usage patterns**

### Storage Optimization

1. **Regular log cleanup**
2. **Cache management**
3. **Temporary file cleanup**
4. **Model file compression**
5. **Database optimization (if applicable)**

## 🆘 Getting Help

### Self-Diagnosis

```bash
# Run comprehensive check
npm run check

# Get system status
npm run validate

# View recent errors
grep "ERROR" logs/ava-*.log | tail -20
```

### Support Resources

1. **Documentation**: README.md, CONFIGURATION.md
2. **Logs**: Check logs/ directory
3. **Performance**: Use built-in monitoring
4. **Community**: GitHub Issues
5. **Troubleshooting**: This guide

### Reporting Issues

When reporting issues, include:

1. **System information**: OS, Node.js version, Python version
2. **Error messages**: Full error logs
3. **Configuration**: Relevant config files
4. **Steps to reproduce**: Detailed reproduction steps
5. **Performance data**: Memory usage, CPU usage

---

**Congratulations!** You should now have AVA Voice Assistant running successfully. Enjoy your new AI-powered voice assistant!