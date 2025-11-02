/**
 * Configuration Manager for AVA Voice Assistant
 * Handles configuration loading, validation, and management
 */

const fs = require('fs').promises;
const path = require('path');
const os = require('os');
require('dotenv').config();

class ConfigManager {
    constructor() {
        this.config = null;
        this.configPaths = {
            node: path.join(__dirname, '../../config/default.json'),
            python: path.join(__dirname, '../../python/config.py'),
            voice: path.join(__dirname, '../../voice_config.json'),
            env: path.join(__dirname, '../../.env')
        };
        this.systemPaths = {
            models: path.join(__dirname, '../../Llama-3.2-1B-Instruct'),
            piperModels: path.join(__dirname, '../../piper_models'),
            logs: path.join(__dirname, '../../logs'),
            frontend: path.join(__dirname, '../../frontend'),
            python: path.join(__dirname, '../../python')
        };
    }

    /**
     * Load and merge all configuration sources
     */
    async loadConfiguration() {
        try {
            console.log('Loading AVA configuration...');
            
            // Load base Node.js configuration
            const nodeConfig = await this.loadNodeConfig();
            
            // Load audio settings
            const audioConfig = await this.loadAudioConfig();
            
            // Load system paths
            const pathsConfig = await this.loadSystemPaths();
            
            // Load voice configuration
            const voiceConfig = await this.loadVoiceConfig();
            
            // Load environment variables
            const envConfig = this.loadEnvConfig();
            
            // Merge configurations with environment overrides
            this.config = this.mergeConfigurations(nodeConfig, audioConfig, pathsConfig, voiceConfig, envConfig);
            
            // Validate configuration
            await this.validateConfiguration();
            
            console.log('Configuration loaded successfully');
            return this.config;
            
        } catch (error) {
            throw new Error(`Configuration loading failed: ${error.message}`);
        }
    }

    /**
     * Load Node.js configuration from default.json
     */
    async loadNodeConfig() {
        try {
            const configData = await fs.readFile(this.configPaths.node, 'utf8');
            return JSON.parse(configData);
        } catch (error) {
            throw new Error(`Failed to load Node.js config: ${error.message}`);
        }
    }

    /**
     * Load audio configuration
     */
    async loadAudioConfig() {
        try {
            const audioConfigPath = path.join(__dirname, '../../config/audio-settings.json');
            const configData = await fs.readFile(audioConfigPath, 'utf8');
            return { audio: JSON.parse(configData) };
        } catch (error) {
            console.warn('Audio config not found, using defaults');
            return {
                audio: {
                    input: {
                        sample_rate: 16000,
                        chunk_size: 1024,
                        channels: 1,
                        format: "wav"
                    },
                    output: {
                        sample_rate: 22050,
                        channels: 1,
                        format: "wav",
                        volume: 0.8
                    }
                }
            };
        }
    }

    /**
     * Load system paths configuration
     */
    async loadSystemPaths() {
        try {
            const pathsConfigPath = path.join(__dirname, '../../config/system-paths.json');
            const configData = await fs.readFile(pathsConfigPath, 'utf8');
            const pathsData = JSON.parse(configData);
            
            // Resolve relative paths to absolute paths
            const resolvedPaths = this.resolveSystemPaths(pathsData);
            
            return { paths: resolvedPaths };
        } catch (error) {
            console.warn('System paths config not found, using defaults');
            return { paths: this.systemPaths };
        }
    }

    /**
     * Resolve relative paths to absolute paths
     */
    resolveSystemPaths(pathsConfig) {
        const resolved = {};
        const rootDir = path.join(__dirname, '../..');
        
        for (const [category, paths] of Object.entries(pathsConfig)) {
            resolved[category] = {};
            
            if (typeof paths === 'object' && paths !== null) {
                for (const [key, value] of Object.entries(paths)) {
                    if (typeof value === 'string' && value.startsWith('./')) {
                        resolved[category][key] = path.resolve(rootDir, value);
                    } else if (typeof value === 'object') {
                        resolved[category][key] = value; // Keep objects as-is (like platform-specific paths)
                    } else {
                        resolved[category][key] = value;
                    }
                }
            } else {
                resolved[category] = paths;
            }
        }
        
        return resolved;
    }

    /**
     * Load voice configuration
     */
    async loadVoiceConfig() {
        try {
            const configData = await fs.readFile(this.configPaths.voice, 'utf8');
            return { voice: JSON.parse(configData) };
        } catch (error) {
            console.warn('Voice config not found, using defaults');
            return {
                voice: {
                    prefer_local: true,
                    allow_online: false,
                    selected_voices: {
                        default: "en_US-lessac-medium"
                    },
                    voice_rotation: false,
                    privacy_mode: true
                }
            };
        }
    }

    /**
     * Load environment configuration
     */
    loadEnvConfig() {
        return {
            email: {
                smtp_server: process.env.SMTP_SERVER || 'smtp.gmail.com',
                smtp_port: parseInt(process.env.SMTP_PORT) || 587,
                username: process.env.EMAIL_USERNAME || '',
                password: process.env.EMAIL_PASSWORD || '',
                default_sender: process.env.DEFAULT_SENDER || ''
            },
            system: {
                node_env: process.env.NODE_ENV || 'development',
                log_level: process.env.LOG_LEVEL || 'info',
                max_memory_usage_gb: parseFloat(process.env.MAX_MEMORY_USAGE_GB) || 4,
                enable_memory_monitoring: process.env.ENABLE_MEMORY_MONITORING === 'true'
            },
            python: {
                service_url: process.env.PYTHON_SERVICE_URL || 'http://localhost:8000',
                service_timeout: parseInt(process.env.PYTHON_SERVICE_TIMEOUT) || 30000
            },
            audio: {
                sample_rate: parseInt(process.env.AUDIO_SAMPLE_RATE) || 16000,
                chunk_size: parseInt(process.env.AUDIO_CHUNK_SIZE) || 1024
            },
            browser: {
                headless: process.env.BROWSER_HEADLESS === 'true',
                timeout: parseInt(process.env.BROWSER_TIMEOUT) || 10000
            }
        };
    }

    /**
     * Merge configurations with environment overrides
     */
    mergeConfigurations(nodeConfig, audioConfig, pathsConfig, voiceConfig, envConfig) {
        const merged = { 
            ...nodeConfig, 
            ...audioConfig, 
            ...pathsConfig, 
            ...voiceConfig 
        };
        
        // Override with environment variables
        if (envConfig.system.max_memory_usage_gb) {
            merged.system.max_memory_usage_mb = envConfig.system.max_memory_usage_gb * 1024;
        }
        
        if (envConfig.python.service_url) {
            merged.fastapi.url = envConfig.python.service_url;
        }
        
        if (envConfig.python.service_timeout) {
            merged.fastapi.timeout = envConfig.python.service_timeout;
        }
        
        // Merge audio settings with environment overrides
        if (merged.audio && envConfig.audio) {
            merged.audio.input = { ...merged.audio.input, ...envConfig.audio };
        }
        
        // Merge browser settings
        merged.browser = { ...merged.browser, ...envConfig.browser };
        
        // Add email configuration
        merged.email = envConfig.email;
        
        // Add platform-specific executable paths
        const platform = os.platform();
        if (merged.paths && merged.paths.executables) {
            merged.executables = {
                python: merged.paths.executables.python[platform] || 'python3',
                pip: merged.paths.executables.pip[platform] || 'pip3'
            };
        }
        
        return merged;
    }

    /**
     * Validate configuration and system requirements
     */
    async validateConfiguration() {
        console.log('Validating configuration and system requirements...');
        
        const validations = [
            this.validateSystemRequirements(),
            this.validatePaths(),
            this.validateModelFiles(),
            this.validateAudioSettings(),
            this.validateMemorySettings()
        ];
        
        const results = await Promise.allSettled(validations);
        const failures = results.filter(r => r.status === 'rejected');
        
        if (failures.length > 0) {
            const errors = failures.map(f => f.reason.message);
            throw new Error(`Configuration validation failed:\n${errors.join('\n')}`);
        }
        
        console.log('Configuration validation passed');
    }

    /**
     * Validate system requirements
     */
    async validateSystemRequirements() {
        const totalMemGB = os.totalmem() / (1024 ** 3);
        const freeMemGB = os.freemem() / (1024 ** 3);
        const cpuCount = os.cpus().length;
        
        // Check memory requirements - relaxed for development
        if (totalMemGB < 6) {
            throw new Error(`Insufficient total memory: ${totalMemGB.toFixed(1)}GB (need 6GB minimum for development)`);
        } else if (totalMemGB < 8) {
            console.warn(`⚠️  Limited memory: ${totalMemGB.toFixed(1)}GB (recommended 8GB+ for optimal performance)`);
        }
        
        if (freeMemGB < 2) {
            console.warn(`WARNING: Low available memory: ${freeMemGB.toFixed(1)}GB (recommended 3GB+)`);
        }
        
        // Check CPU requirements
        if (cpuCount < 2) {
            throw new Error(`Insufficient CPU cores: ${cpuCount} (need 2 minimum)`);
        }
        
        // Check Node.js version
        const nodeVersion = process.version.substring(1);
        const [major] = nodeVersion.split('.').map(Number);
        if (major < 18) {
            throw new Error(`Node.js version too old: ${nodeVersion} (need 18.0.0+)`);
        }
        
        console.log(`System check passed: ${totalMemGB.toFixed(1)}GB RAM, ${cpuCount} CPU cores, Node.js ${nodeVersion}`);
    }

    /**
     * Validate required paths exist
     */
    async validatePaths() {
        const pathChecks = Object.entries(this.systemPaths).map(async ([name, path]) => {
            try {
                await fs.access(path);
                console.log(`✓ ${name} path exists: ${path}`);
            } catch (error) {
                if (name === 'logs') {
                    // Create logs directory if it doesn't exist
                    await fs.mkdir(path, { recursive: true });
                    console.log(`✓ Created ${name} directory: ${path}`);
                } else {
                    throw new Error(`Required path missing: ${name} (${path})`);
                }
            }
        });
        
        await Promise.all(pathChecks);
    }

    /**
     * Validate model files exist
     */
    async validateModelFiles() {
        const modelPath = this.systemPaths.models;
        
        try {
            await fs.access(modelPath);
            const files = await fs.readdir(modelPath);
            
            const requiredFiles = [
                'config.json',
                'model.safetensors',
                'tokenizer.json',
                'tokenizer_config.json'
            ];
            
            const missingFiles = requiredFiles.filter(file => !files.includes(file));
            
            if (missingFiles.length > 0) {
                throw new Error(`Missing model files: ${missingFiles.join(', ')}\nPlease ensure Llama-3.2-1B-Instruct model is properly downloaded`);
            }
            
            console.log('✓ All required model files found');
            
        } catch (error) {
            throw new Error(`Model validation failed: ${error.message}`);
        }
    }

    /**
     * Validate audio settings
     */
    async validateAudioSettings() {
        const audioConfig = this.config.audio;
        
        // Check if audio config exists and has input settings
        if (!audioConfig || !audioConfig.input) {
            console.warn('Audio configuration missing, using defaults');
            return;
        }
        
        // Validate sample rate
        const validSampleRates = [8000, 16000, 22050, 44100, 48000];
        const sampleRate = audioConfig.input.sample_rate;
        
        if (sampleRate && !validSampleRates.includes(sampleRate)) {
            throw new Error(`Invalid audio sample rate: ${sampleRate} (valid: ${validSampleRates.join(', ')})`);
        }
        
        // Validate chunk size
        const chunkSize = audioConfig.input.chunk_size;
        if (chunkSize && (chunkSize < 512 || chunkSize > 8192)) {
            throw new Error(`Invalid audio chunk size: ${chunkSize} (valid range: 512-8192)`);
        }
        
        console.log(`✓ Audio settings valid: ${sampleRate || 16000}Hz, ${chunkSize || 1024} chunk size`);
    }

    /**
     * Validate memory settings
     */
    async validateMemorySettings() {
        const memConfig = this.config.system;
        const totalMemGB = os.totalmem() / (1024 ** 3);
        const maxMemGB = memConfig.max_memory_usage_mb / 1024;
        
        if (maxMemGB > totalMemGB * 0.8) {
            console.warn(`WARNING: High memory allocation: ${maxMemGB.toFixed(1)}GB of ${totalMemGB.toFixed(1)}GB total`);
        }
        
        console.log(`✓ Memory settings: ${maxMemGB.toFixed(1)}GB max allocation`);
    }

    /**
     * Get configuration value by path (e.g., 'server.port')
     */
    get(path, defaultValue = null) {
        if (!this.config) {
            throw new Error('Configuration not loaded. Call loadConfiguration() first.');
        }
        
        const keys = path.split('.');
        let value = this.config;
        
        for (const key of keys) {
            if (value && typeof value === 'object' && key in value) {
                value = value[key];
            } else {
                return defaultValue;
            }
        }
        
        return value;
    }

    /**
     * Get all configuration
     */
    getAll() {
        if (!this.config) {
            throw new Error('Configuration not loaded. Call loadConfiguration() first.');
        }
        return this.config;
    }

    /**
     * Generate installation instructions for missing dependencies
     */
    generateInstallationInstructions(error) {
        const instructions = [];
        
        instructions.push('🔧 AVA Voice Assistant Setup Instructions\n');
        instructions.push(`❌ Error: ${error.message}\n`);
        
        if (error.message.includes('Python not found')) {
            instructions.push('📦 Install Python:');
            instructions.push('  • Windows: Download from https://python.org/downloads/');
            instructions.push('  • macOS: brew install python3');
            instructions.push('  • Linux: sudo apt install python3 python3-pip\n');
        }
        
        if (error.message.includes('Node.js version too old')) {
            instructions.push('📦 Update Node.js:');
            instructions.push('  • Download latest LTS from https://nodejs.org/');
            instructions.push('  • Or use nvm: nvm install --lts\n');
        }
        
        if (error.message.includes('model files')) {
            instructions.push('📦 Download Model Files:');
            instructions.push('  • The Llama-3.2-1B-Instruct model should be in the project directory');
            instructions.push('  • If missing, download from Hugging Face:');
            instructions.push('    huggingface-cli download meta-llama/Llama-3.2-1B-Instruct --local-dir ./Llama-3.2-1B-Instruct\n');
        }
        
        if (error.message.includes('memory')) {
            instructions.push('💾 Memory Optimization:');
            instructions.push('  • Close unnecessary applications');
            instructions.push('  • Ensure at least 4GB RAM is available');
            instructions.push('  • Consider upgrading to 16GB RAM for optimal performance\n');
        }
        
        instructions.push('🚀 After fixing issues, run:');
        instructions.push('  npm run validate  # Check system requirements');
        instructions.push('  npm start         # Start AVA');
        
        return instructions.join('\n');
    }
}

module.exports = ConfigManager;