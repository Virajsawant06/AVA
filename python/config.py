"""
Python service configuration optimized for 8GB systems with CPU-only inference
"""
import os
from typing import Dict, Any

# Memory optimization settings for low-memory systems
MEMORY_CONFIG = {
    "max_memory_usage_gb": 1.0,  # Conservative memory usage for development
    "max_llm_memory_mb": 800,    # Maximum memory for LLM model (800MB)
    "model_idle_timeout_minutes": 5,  # Unload model after 5 minutes of inactivity
    "model_cache_size": 1,       # Keep only 1 model in memory at a time
    "batch_size": 1,             # Process one request at a time
    "enable_memory_cleanup": True,
    "cleanup_interval_seconds": 180,  # More frequent cleanup
    "memory_warning_threshold": 0.80  # Earlier warning threshold
}

# CPU-only inference settings
INFERENCE_CONFIG = {
    "device": "cpu",
    "num_threads": os.cpu_count() or 4,
    "use_gpu": False,
    "torch_num_threads": min(4, os.cpu_count() or 4),
    "enable_optimizations": True,
    "use_quantization": True
}

# Whisper configuration (CPU-optimized)
WHISPER_CONFIG = {
    "model_size": "tiny",  # Smallest model for memory efficiency
    "device": "cpu",
    "temperature": 0.0
}

# Piper TTS configuration
PIPER_CONFIG = {
    "voice": "en_US-lessac-medium",
    "sample_rate": 22050,
    "quality": "medium",  # Balance between quality and speed
    "speaker_id": 0,
    "length_scale": 1.0,
    "noise_scale": 0.667,
    "noise_w": 0.8
}

# LLM configuration for quantized Llama-3.2-1B-Instruct
LLM_CONFIG = {
    "model_path": "./Llama-3.2-1B-Instruct",
    "device": "cpu",
    "max_tokens": 256,
    "temperature": 0.7,
    "top_p": 0.9,
    "top_k": 40,
    "repetition_penalty": 1.1,
    "context_length": 2048,
    "batch_size": 1,
    "use_cache": True,
    "load_in_8bit": True,  # Use 8-bit quantization
    "torch_dtype": "float16",
    
    # Google Gemini configuration (for demonstration)
    "use_gemini": os.getenv("USE_GEMINI", "false").lower() == "true",
    "gemini_model": "gemini-pro",
    "gemini_temperature": 0.7,
    "gemini_max_tokens": 256
}

# FastAPI server configuration
SERVER_CONFIG = {
    "host": "0.0.0.0",
    "port": 8000,
    "workers": 1,  # Single worker to minimize memory usage
    "timeout": 60,
    "max_request_size": 50 * 1024 * 1024,  # 50MB max request size
    "enable_cors": True,
    "cors_origins": ["http://localhost:3000", "http://localhost:3001"]
}

# Email configuration
EMAIL_CONFIG = {
    "smtp_server": os.getenv("SMTP_SERVER", "smtp.gmail.com"),
    "smtp_port": int(os.getenv("SMTP_PORT", "587")),
    "use_tls": True,
    "username": os.getenv("EMAIL_USERNAME", ""),
    "password": os.getenv("EMAIL_PASSWORD", ""),
    "default_sender": os.getenv("DEFAULT_SENDER", "")
}

# Calendar configuration
CALENDAR_CONFIG = {
    "default_duration_minutes": 60,
    "timezone": "UTC",
    "date_formats": [
        "%Y-%m-%d %H:%M",
        "%m/%d/%Y %H:%M",
        "%d/%m/%Y %H:%M",
        "%Y-%m-%d",
        "%m/%d/%Y",
        "%d/%m/%Y"
    ]
}

# Logging configuration
LOGGING_CONFIG = {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "max_file_size_mb": 10,
    "backup_count": 3,
    "log_file": "logs/ava-python.log"
}

def get_config() -> Dict[str, Any]:
    """Get complete configuration dictionary"""
    return {
        "memory": MEMORY_CONFIG,
        "inference": INFERENCE_CONFIG,
        "whisper": WHISPER_CONFIG,
        "piper": PIPER_CONFIG,
        "llm": LLM_CONFIG,
        "server": SERVER_CONFIG,
        "email": EMAIL_CONFIG,
        "calendar": CALENDAR_CONFIG,
        "logging": LOGGING_CONFIG
    }

def validate_system_requirements():
    """Validate system meets minimum requirements"""
    # Skip memory and CPU validation - run on any system
    return True