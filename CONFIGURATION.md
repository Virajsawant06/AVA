# AVA Voice Assistant - Configuration Guide

This document explains the comprehensive configuration system implemented for AVA Voice Assistant, including startup automation, dependency verification, and system optimization.

## 🚀 Quick Start

```bash
# Complete setup (first time)
npm run setup

# Check installation
npm run check

# Start AVA
npm start

# Start with verbose output
npm start:verbose
```

## 📁 Configuration Files

### Core Configuration Files

1. **`config/default.json`** - Main Node.js application settings
2. **`config/audio-settings.json`** - Audio processing configuration
3. **`config/system-paths.json`** - System paths and executables
4. **`python/config.py`** - Python service configuration
5. **`.env`** - Environment variables and secrets

### Configuration File Details

#### `config/default.json`
```json
{
  "server": { "port": 3000, "host": "localhost" },
  "fastapi": { "url": "http://localhost:8000", "timeout": 30000 },
  "system": { "max_memory_usage_mb": 4096, "enable_memory_monitoring": true },
  "audio": { "sample_rate": 16000, "chunk_size": 1024 },
  "browser": { "headless": false, "timeout": 10000 }
}
```

#### `config/audio-settings.json`
```json
{
  "input": { "sample_rate": 16000, "channels": 1, "format": "wav" },
  "output": { "sample_rate": 22050, "volume": 0.8, "speed": 1.0 },
  "whisper": { "model_size": "tiny", "language": "en" },
  "piper": { "voice": "en_US-lessac-medium", "speaker_id": 0 }
}
```

#### `config/system-paths.json`
```json
{
  "models": { "llama": "./Llama-3.2-1B-Instruct", "piper": "./piper_models" },
  "data": { "logs": "./logs", "temp": "./temp", "cache": "./cache" },
  "executables": { "python": { "windows": "python", "linux": "python3" } }
}
```

## 🔧 Configuration Management

### ConfigManager Class

The `ConfigManager` class handles:
- Loading and merging multiple configuration sources
- Environment variable overrides
- Path resolution (relative to absolute)
- Configuration validation
- System requirements checking

```javascript
const configManager = new ConfigManager();
const config = await configManager.loadConfiguration();
```

### Configuration Loading Order

1. **Base Configuration** - `config/default.json`
2. **Audio Settings** - `config/audio-settings.json`
3. **System Paths** - `config/system-paths.json`
4. **Voice Settings** - `voice_config.json` (optional)
5. **Environment Variables** - `.env` file overrides

### Environment Variable Overrides

Environment variables can override configuration values:

```bash
# Memory settings
MAX_MEMORY_USAGE_GB=4
ENABLE_MEMORY_MONITORING=true

# Service URLs
PYTHON_SERVICE_URL=http://localhost:8000
PYTHON_SERVICE_TIMEOUT=30000

# Audio settings
AUDIO_SAMPLE_RATE=16000
PREFERRED_VOICE=en_US-lessac-medium
```

## 🚀 Startup Automation

### StartupManager Class

The `StartupManager` handles:
- Comprehensive dependency verification
- Automatic Python FastAPI service startup
- Service health monitoring
- Graceful error handling with helpful messages

### Startup Sequence

1. **Configuration Loading** - Load and validate all config files
2. **Dependency Verification** - Check system requirements, Python, models
3. **Python Service Startup** - Automatically start FastAPI server
4. **Service Health Check** - Wait for services to be ready
5. **Main Application Launch** - Start Node.js controller

### Dependency Verification

The system checks:
- **System Requirements** - Memory (8GB+), CPU (2+ cores), Node.js (18+)
- **Python Installation** - Python 3.9+, pip, required packages
- **Model Files** - Llama-3.2-1B-Instruct model integrity
- **Directory Structure** - Required folders and permissions
- **Port Availability** - Ports 3000, 3001, 8000

## 🔍 Installation Checker

### Comprehensive Validation

The installation checker (`scripts/install-checker.js`) provides:
- Detailed system analysis
- Missing dependency detection
- Automatic fix suggestions
- Installation guidance

### Usage

```bash
# Run installation check
npm run check

# Validate system requirements
npm run validate

# Complete setup process
npm run setup
```

### Error Messages and Solutions

The system provides specific guidance for common issues:

#### Python Issues
```
❌ Python not found
💡 Solutions:
  • Windows: Download from https://python.org/downloads/
  • macOS: brew install python3
  • Linux: sudo apt install python3 python3-pip
```

#### Model Issues
```
❌ Model files missing
💡 Solutions:
  • Download: huggingface-cli download meta-llama/Llama-3.2-1B-Instruct
  • Place in project root directory
```

#### Memory Issues
```
❌ Insufficient memory
💡 Solutions:
  • Close unnecessary applications
  • Ensure 4GB+ RAM available
  • Consider upgrading to 16GB RAM
```

## ⚙️ System Optimization

### Memory Management

- **Memory Monitoring** - Real-time usage tracking
- **Automatic Cleanup** - Garbage collection triggers
- **Resource Limits** - Configurable memory thresholds
- **Low-Memory Mode** - Optimizations for 8GB systems

### CPU Optimization

- **CPU-Only Inference** - No GPU requirements
- **Thread Management** - Optimal CPU core utilization
- **Model Quantization** - 8-bit model loading
- **Batch Processing** - Single request processing for memory efficiency

### Performance Settings

```json
{
  "memory": {
    "max_memory_usage_gb": 4.0,
    "memory_warning_threshold": 0.8,
    "cleanup_interval_seconds": 180
  },
  "inference": {
    "device": "cpu",
    "num_threads": 4,
    "use_quantization": true,
    "batch_size": 1
  }
}
```

## 🛠️ Advanced Configuration

### Custom Audio Settings

```json
{
  "input": {
    "sample_rate": 16000,
    "chunk_size": 1024,
    "silence_threshold": 0.01,
    "noise_reduction": true
  },
  "whisper": {
    "model_size": "tiny",
    "temperature": 0.0,
    "no_speech_threshold": 0.6
  }
}
```

### Service Configuration

```json
{
  "fastapi": {
    "host": "0.0.0.0",
    "port": 8000,
    "workers": 1,
    "timeout": 60,
    "max_request_size": "50MB"
  }
}
```

### Browser Automation

```json
{
  "browser": {
    "headless": false,
    "timeout": 10000,
    "viewport": { "width": 1280, "height": 720 }
  }
}
```

## 🔒 Security Configuration

### CORS Settings

```json
{
  "server": {
    "cors_origins": ["http://localhost:3000", "http://localhost:3001"]
  }
}
```

### Rate Limiting

```bash
RATE_LIMIT_REQUESTS=100
RATE_LIMIT_WINDOW_MS=60000
```

## 📊 Monitoring and Logging

### Log Configuration

```json
{
  "logging": {
    "level": "info",
    "max_file_size": "10MB",
    "max_files": 3,
    "log_file": "logs/ava-python.log"
  }
}
```

### Performance Monitoring

```bash
ENABLE_PERFORMANCE_MONITORING=true
PERFORMANCE_LOG_INTERVAL=30000
```

## 🚨 Troubleshooting

### Common Issues

1. **Port Conflicts** - Change ports in `.env` file
2. **Memory Issues** - Reduce `MAX_MEMORY_USAGE_GB`
3. **Python Errors** - Check `pip install -r requirements.txt`
4. **Model Loading** - Verify model file integrity

### Debug Mode

```bash
# Enable verbose logging
DEBUG_MODE=true
VERBOSE_LOGGING=true

# Start with verbose output
npm run start:verbose
```

### Log Files

- **Node.js Logs** - `logs/ava-node.log`
- **Python Logs** - `logs/ava-python.log`
- **Error Logs** - `logs/ava-error.log`

## 📝 Configuration Templates

### Environment Template

Copy `.env.template` to `.env` and customize:

```bash
cp .env.template .env
# Edit .env with your settings
```

### Custom Configuration

Create custom configuration files:

```bash
# Custom audio settings
cp config/audio-settings.json config/audio-custom.json

# Custom system paths
cp config/system-paths.json config/system-custom.json
```

## 🔄 Configuration Updates

### Runtime Configuration

Some settings can be updated at runtime:
- Memory thresholds
- Audio settings
- Logging levels

### Configuration Reload

```javascript
// Reload configuration
await configManager.loadConfiguration();
```

This comprehensive configuration system ensures AVA Voice Assistant can be easily set up, configured, and optimized for different environments while providing clear guidance when issues occur.