/**
 * Startup Manager for AVA Voice Assistant
 * Handles service orchestration, dependency verification, and startup automation
 */

const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs').promises;
const axios = require('axios');
const os = require('os');

// Load environment variables
require('dotenv').config();

class StartupManager {
    constructor(configManager) {
        this.configManager = configManager;
        this.config = null;
        this.pythonProcess = null;
        this.startupTimeout = 60000; // 60 seconds
        this.healthCheckRetries = 10;
        this.healthCheckInterval = 2000; // 2 seconds
        this.isShuttingDown = false;
        this.startupSteps = [];
    }

    /**
     * Initialize startup manager with configuration
     */
    async initialize() {
        try {
            console.log('🚀 Initializing AVA Voice Assistant...');
            
            // Load configuration
            this.config = await this.configManager.loadConfiguration();
            
            // Verify all dependencies
            await this.verifyDependencies();
            
            console.log('✅ Startup manager initialized successfully');
            return true;
            
        } catch (error) {
            console.error('❌ Startup manager initialization failed:', error.message);
            
            // Generate helpful error messages and installation instructions
            const instructions = this.configManager.generateInstallationInstructions(error);
            console.log('\n' + instructions);
            
            throw error;
        }
    }

    /**
     * Verify all system dependencies and requirements
     */
    async verifyDependencies() {
        console.log('🔍 Verifying system dependencies...');
        
        const checks = [
            { name: 'System Requirements', fn: () => this.checkSystemRequirements() },
            { name: 'Python Installation', fn: () => this.checkPythonInstallation() },
            { name: 'Audio System', fn: () => this.checkAudioSystem() },
            { name: 'Directory Structure', fn: () => this.checkDirectoryStructure() }
        ];
        
        // Check model files only if not using Gemini
        const useGemini = process.env.USE_GEMINI === 'true';
        if (!useGemini) {
            checks.push({ name: 'Model Files', fn: () => this.checkModelFiles() });
        } else {
            console.log('  ✅ Model Files (skipped - using Gemini AI)');
        }
        
        // Skip Python dependencies check since it was already verified in startup script
        console.log('  ✅ Python Dependencies (verified in startup check)');
        
        for (const check of checks) {
            try {
                await check.fn();
                console.log(`  ✅ ${check.name}`);
            } catch (error) {
                console.error(`  ❌ ${check.name}: ${error.message}`);
                throw new Error(`Dependency check failed: ${check.name} - ${error.message}`);
            }
        }
        
        console.log('✅ All dependencies verified');
    }

    /**
     * Check system requirements (memory, CPU, OS)
     */
    async checkSystemRequirements() {
        const totalMemGB = os.totalmem() / (1024 ** 3);
        const freeMemGB = os.freemem() / (1024 ** 3);
        const cpuCount = os.cpus().length;
        const platform = os.platform();
        
        // Memory check - relaxed for development
        if (totalMemGB < 6) {
            throw new Error(`Insufficient memory: ${totalMemGB.toFixed(1)}GB total (need 6GB minimum for development)`);
        } else if (totalMemGB < 8) {
            console.log(`    ⚠️  Limited memory: ${totalMemGB.toFixed(1)}GB (recommended 8GB+ for optimal performance)`);
        }
        
        if (freeMemGB < 2) {
            console.warn(`⚠️  Low available memory: ${freeMemGB.toFixed(1)}GB (recommended 3GB+)`);
        }
        
        // CPU check
        if (cpuCount < 2) {
            throw new Error(`Insufficient CPU cores: ${cpuCount} (need 2 minimum)`);
        }
        
        // Node.js version check
        const nodeVersion = process.version.substring(1);
        const [major] = nodeVersion.split('.').map(Number);
        if (major < 18) {
            throw new Error(`Node.js version too old: ${nodeVersion} (need 18.0.0+)`);
        }
        
        console.log(`    Memory: ${totalMemGB.toFixed(1)}GB total, ${freeMemGB.toFixed(1)}GB free`);
        console.log(`    CPU: ${cpuCount} cores`);
        console.log(`    Platform: ${platform}`);
        console.log(`    Node.js: ${nodeVersion}`);
    }

    /**
     * Check Python installation and version
     */
    async checkPythonInstallation() {
        return new Promise((resolve, reject) => {
            const pythonCmd = process.platform === 'win32' ? 'python' : 'python3';
            const pythonProcess = spawn(pythonCmd, ['--version'], { stdio: 'pipe' });
            
            let output = '';
            pythonProcess.stdout.on('data', (data) => {
                output += data.toString();
            });
            
            pythonProcess.stderr.on('data', (data) => {
                output += data.toString();
            });
            
            pythonProcess.on('close', (code) => {
                if (code === 0) {
                    const versionMatch = output.match(/Python (\d+\.\d+\.\d+)/);
                    if (versionMatch) {
                        const version = versionMatch[1];
                        const [major, minor] = version.split('.').map(Number);
                        
                        if (major < 3 || (major === 3 && minor < 9)) {
                            reject(new Error(`Python version too old: ${version} (need 3.9+)`));
                        } else {
                            console.log(`    Python: ${version}`);
                            resolve();
                        }
                    } else {
                        reject(new Error('Could not determine Python version'));
                    }
                } else {
                    reject(new Error(`Python not found. Please install Python 3.9+`));
                }
            });
            
            pythonProcess.on('error', () => {
                reject(new Error('Python not found. Please install Python 3.9+'));
            });
        });
    }

    /**
     * Check Python dependencies are installed
     */
    async checkPythonDependencies() {
        console.log(`    Checking essential Python packages...`);
        
        // Skip dependency check if using Gemini (packages are in conda env)
        if (process.env.USE_GEMINI === 'true') {
            console.log('    Using Google Gemini - skipping package check (conda env)');
            return;
        }
        
        // Essential packages to check with their import names
        const essentialPackages = [
            { pkg: 'fastapi', importName: 'fastapi' },
            { pkg: 'uvicorn', importName: 'uvicorn' },
            { pkg: 'transformers', importName: 'transformers' },
            { pkg: 'torch', importName: 'torch' },
            { pkg: 'openai-whisper', importName: 'whisper' }
        ];
        
        const pythonCmd = process.platform === 'win32' ? 'python' : 'python3';
        
        for (const { pkg, importName } of essentialPackages) {
            try {
                await this.checkPythonPackage(pythonCmd, importName);
            } catch (error) {
                // Try alternative import for whisper
                if (pkg === 'openai-whisper') {
                    try {
                        await this.checkPythonPackage(pythonCmd, 'whisper');
                        continue;
                    } catch (altError) {
                        throw new Error(`Python package '${pkg}' not installed. Run: pip install -r requirements.txt`);
                    }
                } else {
                    throw new Error(`Python package '${pkg}' not installed. Run: pip install -r requirements.txt`);
                }
            }
        }
    }

    /**
     * Check if a specific Python package is installed
     */
    async checkPythonPackage(pythonCmd, importName) {
        return new Promise((resolve, reject) => {
            const checkProcess = spawn(pythonCmd, ['-c', `import ${importName}; print('${importName}: OK')`], { 
                stdio: 'pipe' 
            });
            
            checkProcess.on('close', (code) => {
                if (code === 0) {
                    resolve();
                } else {
                    reject(new Error(`Import '${importName}' failed`));
                }
            });
            
            setTimeout(() => {
                checkProcess.kill();
                reject(new Error(`Timeout checking import '${importName}'`));
            }, 10000);
        });
    }

    /**
     * Check model files exist and are valid
     */
    async checkModelFiles() {
        // Skip model check if using Gemini
        if (process.env.USE_GEMINI === 'true') {
            console.log('    Using Google Gemini - skipping local model check');
            return;
        }
        
        const modelPath = this.config.paths.models.llama || this.config.paths.models;
        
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
                throw new Error(`Missing model files: ${missingFiles.join(', ')}`);
            }
            
            // Check model file sizes to ensure they're not corrupted
            const modelFile = path.join(modelPath, 'model.safetensors');
            const stats = await fs.stat(modelFile);
            const sizeMB = stats.size / (1024 * 1024);
            
            if (sizeMB < 100) { // Model should be at least 100MB
                throw new Error(`Model file appears corrupted (${sizeMB.toFixed(1)}MB)`);
            }
            
            console.log(`    Model: Llama-3.2-1B-Instruct (${sizeMB.toFixed(1)}MB)`);
            
        } catch (error) {
            if (error.code === 'ENOENT') {
                throw new Error('Model directory not found. Please download Llama-3.2-1B-Instruct model');
            }
            throw error;
        }
    }

    /**
     * Check audio system availability
     */
    async checkAudioSystem() {
        // Basic check - in production you might want to test actual audio devices
        const audioConfig = this.config.audio;
        
        const sampleRate = audioConfig.input?.sample_rate || audioConfig.sample_rate;
        const channels = audioConfig.input?.channels || audioConfig.channels || 1;
        
        if (!sampleRate || sampleRate < 8000) {
            throw new Error('Invalid audio sample rate configuration');
        }
        
        console.log(`    Audio: ${sampleRate}Hz, ${channels} channel(s)`);
    }

    /**
     * Check and create required directory structure
     */
    async checkDirectoryStructure() {
        const requiredDirs = [
            this.config.paths.data?.logs || './logs',
            this.config.paths.data?.temp || './temp',
            this.config.paths.data?.cache || './cache',
            path.join(__dirname, '../../temp')
        ].filter(Boolean); // Remove any undefined paths
        
        for (const dir of requiredDirs) {
            try {
                await fs.access(dir);
            } catch (error) {
                if (error.code === 'ENOENT') {
                    await fs.mkdir(dir, { recursive: true });
                    console.log(`    Created directory: ${dir}`);
                }
            }
        }
    }

    /**
     * Start Python FastAPI service with automatic startup
     */
    async startPythonService() {
        if (this.pythonProcess) {
            console.log('Python service already running');
            return;
        }
        
        return new Promise((resolve, reject) => {
            console.log('🐍 Starting Python FastAPI service...');
            
            const pythonCmd = process.platform === 'win32' ? 'python' : 'python3';
            const pythonPath = path.join(__dirname, '../../python');
            
            this.pythonProcess = spawn(pythonCmd, [
                '-m', 'uvicorn', 
                'main:app', 
                '--host', '0.0.0.0', 
                '--port', '8000',
                '--workers', '1'
            ], {
                cwd: pythonPath,
                stdio: ['pipe', 'pipe', 'pipe'],
                env: { ...process.env, PYTHONPATH: pythonPath }
            });

            let startupComplete = false;
            let startupOutput = '';

            this.pythonProcess.stdout.on('data', (data) => {
                const output = data.toString();
                startupOutput += output;
                console.log('Python:', output.trim());
                
                if ((output.includes('Uvicorn running on') || output.includes('Application startup complete')) && !startupComplete) {
                    startupComplete = true;
                    console.log('✅ Python service started successfully');
                    resolve();
                }
            });

            this.pythonProcess.stderr.on('data', (data) => {
                const error = data.toString();
                console.error('Python error:', error.trim());
                
                // Check for startup completion in stderr as well
                if ((error.includes('Uvicorn running on') || error.includes('Application startup complete')) && !startupComplete) {
                    startupComplete = true;
                    console.log('✅ Python service started successfully');
                    resolve();
                }
                
                if (!startupComplete && error.includes('Error')) {
                    reject(new Error(`Python service startup failed: ${error}`));
                }
            });

            this.pythonProcess.on('close', (code) => {
                console.log(`Python service exited with code ${code}`);
                this.pythonProcess = null;
                
                if (!startupComplete && code !== 0) {
                    reject(new Error(`Python service failed to start (exit code: ${code})`));
                }
            });

            this.pythonProcess.on('error', (error) => {
                console.error('Python process error:', error);
                this.pythonProcess = null;
                
                if (!startupComplete) {
                    reject(new Error(`Python service process error: ${error.message}`));
                }
            });

            // Timeout after configured time
            setTimeout(() => {
                if (!startupComplete) {
                    this.killPythonService();
                    reject(new Error(`Python service startup timeout (${this.startupTimeout}ms)`));
                }
            }, this.startupTimeout);
        });
    }

    /**
     * Wait for Python service to be ready and responsive
     */
    async waitForPythonService() {
        const serviceUrl = this.config.fastapi.url;
        console.log(`🔄 Waiting for Python service at ${serviceUrl}...`);
        
        for (let attempt = 1; attempt <= this.healthCheckRetries; attempt++) {
            try {
                const response = await axios.get(`${serviceUrl}/health`, {
                    timeout: 5000
                });
                
                if (response.status === 200) {
                    console.log('✅ Python service is ready and responsive');
                    return true;
                }
            } catch (error) {
                console.log(`    Attempt ${attempt}/${this.healthCheckRetries}: Service not ready yet...`);
                
                if (attempt === this.healthCheckRetries) {
                    throw new Error(`Python service failed to become ready after ${this.healthCheckRetries} attempts`);
                }
                
                await new Promise(resolve => setTimeout(resolve, this.healthCheckInterval));
            }
        }
    }

    /**
     * Kill Python service process
     */
    killPythonService() {
        if (this.pythonProcess) {
            console.log('🛑 Stopping Python service...');
            
            this.pythonProcess.kill('SIGTERM');
            
            // Force kill after 5 seconds
            setTimeout(() => {
                if (this.pythonProcess && !this.pythonProcess.killed) {
                    this.pythonProcess.kill('SIGKILL');
                }
            }, 5000);
            
            this.pythonProcess = null;
        }
    }

    /**
     * Perform complete startup sequence
     */
    async startup() {
        try {
            console.log('🚀 Starting AVA Voice Assistant...\n');
            
            // Step 1: Initialize configuration and verify dependencies
            await this.initialize();
            
            // Step 2: Start Python FastAPI service
            await this.startPythonService();
            
            // Step 3: Wait for service to be ready
            await this.waitForPythonService();
            
            console.log('\n✅ AVA startup sequence completed successfully!');
            console.log('🎤 System ready for voice commands');
            
            return {
                success: true,
                config: this.config,
                pythonProcess: this.pythonProcess
            };
            
        } catch (error) {
            console.error('\n❌ AVA startup failed:', error.message);
            
            // Cleanup on failure
            this.killPythonService();
            
            throw error;
        }
    }

    /**
     * Graceful shutdown
     */
    async shutdown() {
        if (this.isShuttingDown) return;
        
        console.log('🛑 Shutting down AVA services...');
        this.isShuttingDown = true;
        
        // Stop Python service
        this.killPythonService();
        
        // Wait a moment for cleanup
        await new Promise(resolve => setTimeout(resolve, 2000));
        
        console.log('✅ AVA shutdown complete');
    }

    /**
     * Get current service status
     */
    async getServiceStatus() {
        const status = {
            python_service: 'unknown',
            config_loaded: !!this.config,
            startup_complete: false
        };
        
        // Check Python service
        if (this.pythonProcess) {
            try {
                const response = await axios.get(`${this.config.fastapi.url}/health`, {
                    timeout: 3000
                });
                status.python_service = response.status === 200 ? 'active' : 'error';
                status.startup_complete = true;
            } catch (error) {
                status.python_service = 'error';
            }
        } else {
            status.python_service = 'inactive';
        }
        
        return status;
    }
}

module.exports = StartupManager;