/**
 * AVA Voice Assistant - Main Node.js Controller
 * Entry point with process orchestration and service management
 */

const express = require('express');
const cors = require('cors');
const path = require('path');
const fs = require('fs').promises;
const { spawn } = require('child_process');
require('dotenv').config();

const APIClient = require('./apiClient');
const Dashboard = require('./dashboard');
const ActionController = require('./actionController');
const CommandPipeline = require('./commandPipeline');
const ConfigManager = require('./configManager');
const StartupManager = require('./startupManager');
const { logger } = require('./logger');
const PerformanceMonitor = require('./performanceMonitor');
const config = require('../../config/default.json');

class AVAController {
    constructor() {
        this.app = express();
        this.configManager = new ConfigManager();
        this.startupManager = new StartupManager(this.configManager);
        this.apiClient = new APIClient();
        this.dashboard = new Dashboard();
        this.actionController = new ActionController();
        this.commandPipeline = null; // Will be initialized after dashboard starts
        this.pythonProcess = null;
        this.isShuttingDown = false;
        this.healthCheckInterval = null;
        this.config = null;
        this.logger = logger.child('Controller');
        this.performanceMonitor = new PerformanceMonitor();
        
        this.logger.info('AVA Controller initializing...');
        this.setupMiddleware();
        this.setupRoutes();
        this.setupGracefulShutdown();
        this.logger.info('AVA Controller initialized successfully');
    }

    setupMiddleware() {
        this.logger.debug('Setting up Express middleware...');
        
        this.app.use(cors());
        this.app.use(express.json({ limit: '50mb' }));
        this.app.use(express.urlencoded({ extended: true, limit: '50mb' }));
        
        // Request logging middleware
        this.app.use((req, res, next) => {
            const startTime = Date.now();
            
            res.on('finish', () => {
                const duration = Date.now() - startTime;
                this.logger.logAPIRequest(req.method, req.url, res.statusCode, duration, {
                    user_agent: req.get('User-Agent'),
                    content_length: req.get('Content-Length')
                });
            });
            
            next();
        });
        
        // Static files will be served after API routes are defined
        
        // Memory monitoring middleware
        this.app.use((req, res, next) => {
            if (config.system.enable_memory_monitoring) {
                const memUsage = process.memoryUsage();
                const memUsageMB = memUsage.heapUsed / 1024 / 1024;
                
                if (memUsageMB > config.system.max_memory_usage_mb * config.system.memory_warning_threshold) {
                    this.logger.warn(`High memory usage detected: ${memUsageMB.toFixed(2)}MB`, {
                        memory_usage_mb: memUsageMB,
                        memory_limit_mb: config.system.max_memory_usage_mb,
                        threshold: config.system.memory_warning_threshold
                    });
                    
                    // Trigger garbage collection if available
                    if (global.gc) {
                        global.gc();
                        this.logger.debug('Garbage collection triggered');
                    }
                }
            }
            next();
        });
        
        this.logger.info('Express middleware setup completed');
    }

    setupRoutes() {
        // Health check endpoint
        this.app.get('/api/health', async (req, res) => {
            try {
                this.logger.debug('Health check requested');
                const status = await this.getSystemStatus();
                this.logger.debug('Health check completed successfully', { status: status.node_controller });
                res.json(status);
            } catch (error) {
                this.logger.error('Health check failed', { error: error.message, stack: error.stack });
                res.status(500).json({ 
                    error: 'Health check failed', 
                    details: error.message 
                });
            }
        });

        // System status endpoint for frontend
        this.app.get('/api/status', async (req, res) => {
            try {
                const status = await this.getSystemStatus();
                res.json({
                    success: true,
                    status,
                    timestamp: new Date().toISOString()
                });
            } catch (error) {
                this.logger.error('Status check failed', { error: error.message });
                res.status(500).json({ 
                    error: 'Status check failed', 
                    details: error.message 
                });
            }
        });

        // Voice command processing endpoint - uses the new pipeline
        this.app.post('/api/voice/process', async (req, res) => {
            const startTime = Date.now();
            const commandId = `cmd_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
            
            try {
                this.logger.logVoiceCommand(commandId, 'received', { 
                    audio_data_length: req.body.audioData?.length || 0 
                });
                
                const { audioData } = req.body;
                if (!audioData) {
                    this.logger.warn('Voice command rejected: missing audio data', { command_id: commandId });
                    return res.status(400).json({ error: 'Audio data required' });
                }

                if (!this.commandPipeline) {
                    this.logger.warn('Voice command rejected: pipeline not ready', { command_id: commandId });
                    return res.status(503).json({ 
                        error: 'Command pipeline not ready',
                        details: 'System is still initializing'
                    });
                }

                this.logger.logVoiceCommand(commandId, 'processing');
                const result = await this.commandPipeline.processVoiceCommand(audioData);
                
                const duration = Date.now() - startTime;
                this.logger.logVoiceCommand(commandId, 'completed', { 
                    duration_ms: duration,
                    transcription: result.transcription,
                    intent: result.intent?.type
                });
                this.logger.logPerformance('voice_command_processing', duration, { command_id: commandId });
                
                res.json(result);
            } catch (error) {
                const duration = Date.now() - startTime;
                this.logger.error('Voice processing failed', { 
                    command_id: commandId,
                    duration_ms: duration,
                    error: error.message,
                    stack: error.stack 
                });
                res.status(500).json({ 
                    error: 'Voice processing failed', 
                    details: error.message 
                });
            }
        });

        // Pipeline statistics endpoint
        this.app.get('/api/pipeline/stats', (req, res) => {
            try {
                if (!this.commandPipeline) {
                    return res.status(503).json({ error: 'Pipeline not initialized' });
                }

                const stats = this.commandPipeline.getStats();
                const performance = this.commandPipeline.meetsPerformanceRequirements();
                
                res.json({
                    success: true,
                    stats,
                    performance,
                    timestamp: new Date().toISOString()
                });
            } catch (error) {
                this.logger.error('Failed to get pipeline stats', { error: error.message });
                res.status(500).json({ 
                    error: 'Failed to get pipeline statistics',
                    details: error.message 
                });
            }
        });

        // Performance monitoring endpoints
        this.app.get('/api/performance/report', (req, res) => {
            try {
                const report = this.performanceMonitor.getPerformanceReport();
                res.json({
                    success: true,
                    report,
                    timestamp: new Date().toISOString()
                });
            } catch (error) {
                this.logger.error('Failed to get performance report', { error: error.message });
                res.status(500).json({ 
                    error: 'Failed to get performance report',
                    details: error.message 
                });
            }
        });

        this.app.get('/api/performance/recommendations', (req, res) => {
            try {
                const recommendations = this.performanceMonitor.getOptimizationRecommendations();
                res.json({
                    success: true,
                    recommendations,
                    timestamp: new Date().toISOString()
                });
            } catch (error) {
                this.logger.error('Failed to get optimization recommendations', { error: error.message });
                res.status(500).json({ 
                    error: 'Failed to get optimization recommendations',
                    details: error.message 
                });
            }
        });

        this.app.post('/api/performance/gc', (req, res) => {
            try {
                const freedMemory = this.performanceMonitor.triggerGarbageCollection();
                res.json({
                    success: true,
                    memory_freed_mb: freedMemory,
                    timestamp: new Date().toISOString()
                });
            } catch (error) {
                this.logger.error('Failed to trigger garbage collection', { error: error.message });
                res.status(500).json({ 
                    error: 'Failed to trigger garbage collection',
                    details: error.message 
                });
            }
        });

        // System action endpoints
        this.app.post('/api/actions/open-app', async (req, res) => {
            try {
                const { appName } = req.body;
                const result = await this.actionController.openApplication(appName);
                res.json(result);
            } catch (error) {
                console.error('App launch failed:', error);
                res.status(500).json({ 
                    error: 'App launch failed', 
                    details: error.message 
                });
            }
        });

        this.app.post('/api/actions/web-search', async (req, res) => {
            try {
                const { engine, query } = req.body;
                const result = await this.actionController.performWebSearch(engine, query);
                res.json(result);
            } catch (error) {
                console.error('Web search failed:', error);
                res.status(500).json({ 
                    error: 'Web search failed', 
                    details: error.message 
                });
            }
        });

        // Serve static files from frontend build (after API routes)
        const frontendPath = path.join(__dirname, '../../frontend/dist');
        this.app.use(express.static(frontendPath));
        this.logger.debug(`Static files served from: ${frontendPath}`);

        // Fallback to serve frontend for SPA routing
        this.app.get('*', (req, res) => {
            const frontendPath = path.join(__dirname, '../../frontend/dist/index.html');
            res.sendFile(frontendPath);
        });
    }

    // Legacy method - now delegates to the command pipeline
    async processVoiceCommand(audioData) {
        if (!this.commandPipeline) {
            throw new Error('Command pipeline not initialized');
        }
        
        return await this.commandPipeline.processVoiceCommand(audioData);
    }

    async startPythonService() {
        return new Promise((resolve, reject) => {
            console.log('Starting Python FastAPI service...');
            
            const pythonPath = process.platform === 'win32' ? 'python' : 'python3';
            this.pythonProcess = spawn(pythonPath, ['-m', 'uvicorn', 'main:app', '--host', '0.0.0.0', '--port', '8000'], {
                cwd: path.join(__dirname, '../../python'),
                stdio: ['pipe', 'pipe', 'pipe']
            });

            let startupComplete = false;

            this.pythonProcess.stdout.on('data', (data) => {
                const output = data.toString();
                console.log('Python service:', output);
                
                if (output.includes('Uvicorn running on') && !startupComplete) {
                    startupComplete = true;
                    resolve();
                }
            });

            this.pythonProcess.stderr.on('data', (data) => {
                const error = data.toString();
                console.error('Python service error:', error);
                
                if (!startupComplete) {
                    reject(new Error(`Python service startup failed: ${error}`));
                }
            });

            this.pythonProcess.on('close', (code) => {
                console.log(`Python service exited with code ${code}`);
                if (!startupComplete && code !== 0) {
                    reject(new Error(`Python service failed to start (exit code: ${code})`));
                }
            });

            // Timeout after 30 seconds
            setTimeout(() => {
                if (!startupComplete) {
                    reject(new Error('Python service startup timeout'));
                }
            }, 30000);
        });
    }

    async verifyDependencies() {
        console.log('Verifying system dependencies...');
        
        const checks = [];
        
        // Check if Python is available
        checks.push(this.checkPythonAvailable());
        
        // Check if required model files exist
        checks.push(this.checkModelFiles());
        
        // Check system resources
        checks.push(this.checkSystemResources());
        
        const results = await Promise.allSettled(checks);
        const failures = results.filter(r => r.status === 'rejected');
        
        if (failures.length > 0) {
            const errors = failures.map(f => f.reason.message).join('\n');
            throw new Error(`Dependency verification failed:\n${errors}`);
        }
        
        console.log('All dependencies verified successfully');
    }

    async checkPythonAvailable() {
        return new Promise((resolve, reject) => {
            const pythonPath = process.platform === 'win32' ? 'python' : 'python3';
            const pythonProcess = spawn(pythonPath, ['--version'], { stdio: 'pipe' });
            
            pythonProcess.on('close', (code) => {
                if (code === 0) {
                    resolve();
                } else {
                    reject(new Error('Python not found. Please install Python 3.9+'));
                }
            });
            
            pythonProcess.on('error', () => {
                reject(new Error('Python not found. Please install Python 3.9+'));
            });
        });
    }

    async checkModelFiles() {
        const modelPath = path.join(__dirname, '../../Llama-3.2-1B-Instruct');
        
        try {
            await fs.access(modelPath);
            const files = await fs.readdir(modelPath);
            
            const requiredFiles = ['config.json', 'model.safetensors', 'tokenizer.json'];
            const missingFiles = requiredFiles.filter(file => !files.includes(file));
            
            if (missingFiles.length > 0) {
                throw new Error(`Missing model files: ${missingFiles.join(', ')}`);
            }
        } catch (error) {
            throw new Error(`Model files not found: ${error.message}`);
        }
    }

    async checkSystemResources() {
        const memUsage = process.memoryUsage();
        const totalMemMB = memUsage.heapTotal / 1024 / 1024;
        
        if (totalMemMB > config.system.max_memory_usage_mb) {
            console.warn(`High memory usage detected: ${totalMemMB.toFixed(2)}MB`);
        }
        
        // This is just a warning, not a failure
        return Promise.resolve();
    }

    async getSystemStatus() {
        const status = {
            node_controller: 'active',
            python_service: 'unknown',
            memory_usage: process.memoryUsage(),
            uptime: process.uptime(),
            timestamp: new Date().toISOString()
        };

        try {
            const pythonHealth = await this.apiClient.checkHealth();
            status.python_service = pythonHealth.success ? 'active' : 'error';
            status.python_details = pythonHealth;
        } catch (error) {
            status.python_service = 'error';
            status.python_error = error.message;
        }

        return status;
    }

    setupPipelineEventListeners() {
        if (!this.commandPipeline) return;

        this.commandPipeline.on('pipeline:start', (data) => {
            console.log(`Command pipeline started: ${data.commandId}`);
        });

        this.commandPipeline.on('pipeline:success', (data) => {
            console.log(`Command completed successfully in ${data.processingTime}ms: ${data.transcription}`);
        });

        this.commandPipeline.on('pipeline:error', (data) => {
            console.error(`Command failed after ${data.processingTime}ms: ${data.error}`);
        });
    }

    startHealthMonitoring() {
        this.healthCheckInterval = setInterval(async () => {
            try {
                const status = await this.getSystemStatus();
                
                // Add pipeline statistics to status
                if (this.commandPipeline) {
                    const pipelineStats = this.commandPipeline.getStats();
                    const performance = this.commandPipeline.meetsPerformanceRequirements();
                    status.pipeline = {
                        stats: pipelineStats,
                        performance: performance
                    };
                }
                
                this.dashboard.broadcastSystemStatus(status);
                
                // Auto-restart Python service if it's down
                if (status.python_service === 'error' && !this.isShuttingDown) {
                    console.log('Python service appears to be down, attempting restart...');
                    try {
                        await this.startPythonService();
                        console.log('Python service restarted successfully');
                    } catch (error) {
                        console.error('Failed to restart Python service:', error);
                    }
                }
            } catch (error) {
                console.error('Health monitoring error:', error);
            }
        }, 10000); // Check every 10 seconds
    }

    setupGracefulShutdown() {
        const shutdown = async (signal) => {
            this.logger.warn(`Received ${signal}, initiating graceful shutdown...`, { signal });
            this.isShuttingDown = true;
            
            const shutdownSteps = [
                { name: 'Health Monitoring', fn: () => this.stopHealthMonitoring() },
                { name: 'Command Pipeline', fn: () => this.cleanupCommandPipeline() },
                { name: 'Dashboard WebSocket', fn: () => this.closeDashboard() },
                { name: 'Python Services', fn: () => this.shutdownPythonServices() },
                { name: 'Express Server', fn: () => this.closeExpressServer() },
                { name: 'System Resources', fn: () => this.cleanupSystemResources() },
                { name: 'Log Cleanup', fn: () => this.cleanupLogs() }
            ];
            
            for (const step of shutdownSteps) {
                try {
                    this.logger.info(`Shutdown step: ${step.name}...`);
                    await step.fn();
                    this.logger.info(`Shutdown step completed: ${step.name}`);
                } catch (error) {
                    this.logger.error(`Shutdown step failed: ${step.name}`, { 
                        error: error.message,
                        stack: error.stack 
                    });
                }
            }
            
            this.logger.info('AVA graceful shutdown completed successfully');
            
            // Final cleanup and exit
            setTimeout(() => {
                console.log('✅ AVA shutdown complete');
                process.exit(0);
            }, 1000);
        };

        process.on('SIGINT', shutdown);
        process.on('SIGTERM', shutdown);
        process.on('SIGQUIT', shutdown);
        
        // Handle uncaught exceptions
        process.on('uncaughtException', (error) => {
            this.logger.error('Uncaught Exception detected', { 
                error: error.message,
                stack: error.stack 
            });
            shutdown('UNCAUGHT_EXCEPTION');
        });
        
        process.on('unhandledRejection', (reason, promise) => {
            this.logger.error('Unhandled Promise Rejection detected', { 
                reason: reason?.message || reason,
                promise: promise.toString(),
                stack: reason?.stack 
            });
            shutdown('UNHANDLED_REJECTION');
        });
        
        this.logger.info('Graceful shutdown handlers registered');
    }

    async stopHealthMonitoring() {
        if (this.healthCheckInterval) {
            clearInterval(this.healthCheckInterval);
            this.healthCheckInterval = null;
        }
        
        if (this.performanceMonitor) {
            this.performanceMonitor.stopMonitoring();
        }
    }

    async cleanupCommandPipeline() {
        if (this.commandPipeline) {
            await this.commandPipeline.cleanup();
            this.commandPipeline = null;
        }
    }

    async closeDashboard() {
        if (this.dashboard) {
            await this.dashboard.close();
        }
    }

    async shutdownPythonServices() {
        if (this.startupManager) {
            await this.startupManager.shutdown();
        }
    }

    async closeExpressServer() {
        return new Promise((resolve) => {
            if (this.server) {
                this.server.close(() => {
                    this.logger.info('Express server closed');
                    resolve();
                });
            } else {
                resolve();
            }
        });
    }

    async cleanupSystemResources() {
        // Trigger garbage collection
        if (global.gc) {
            global.gc();
            this.logger.debug('Final garbage collection triggered');
        }
        
        // Log final system resources
        await this.logger.logSystemResources({ shutdown: true });
    }

    async cleanupLogs() {
        try {
            await this.logger.cleanup();
        } catch (error) {
            console.error('Log cleanup failed:', error);
        }
    }

    async start() {
        try {
            console.log('🚀 Starting AVA Voice Assistant...\n');
            
            // Step 1: Use startup manager for complete initialization
            const startupResult = await this.startupManager.startup();
            this.config = startupResult.config;
            this.pythonProcess = startupResult.pythonProcess;
            
            // Step 2: Start dashboard WebSocket server
            await this.dashboard.start();
            
            // Step 3: Initialize command pipeline
            this.commandPipeline = new CommandPipeline(this.dashboard);
            
            // Set up pipeline event listeners
            this.setupPipelineEventListeners();
            
            // Step 4: Start performance and health monitoring
            this.performanceMonitor.startMonitoring();
            this.startHealthMonitoring();
            
            // Step 5: Start main HTTP server
            const port = this.config?.server?.port || config.server.port;
            this.server = this.app.listen(port, () => {
                this.logger.info(`AVA Controller started successfully`, {
                    port,
                    dashboard_url: `http://localhost:${port}`,
                    api_health_url: 'http://localhost:8000/health',
                    performance_url: `http://localhost:${port}/api/performance/report`
                });
                
                console.log(`\n🌐 AVA Controller running on http://localhost:${port}`);
                console.log('🎤 System ready for voice commands!');
                console.log('\n📊 Dashboard: http://localhost:3000');
                console.log('🔧 API Health: http://localhost:8000/health');
                console.log('📈 Performance: http://localhost:3000/api/performance/report');
                console.log('🎯 Optimization: http://localhost:3000/api/performance/recommendations');
            });
            
        } catch (error) {
            console.error('\n❌ Failed to start AVA Controller:', error.message);
            
            // Show helpful error information
            if (error.message.includes('Python')) {
                console.log('\n💡 Python Setup Help:');
                console.log('  • Install Python 3.9+: https://python.org/downloads/');
                console.log('  • Install dependencies: pip install -r requirements.txt');
            }
            
            if (error.message.includes('model')) {
                console.log('\n💡 Model Setup Help:');
                console.log('  • Ensure Llama-3.2-1B-Instruct model is in project directory');
                console.log('  • Download from: huggingface.co/meta-llama/Llama-3.2-1B-Instruct');
            }
            
            process.exit(1);
        }
    }
}

// Start the application
if (require.main === module) {
    const controller = new AVAController();
    controller.start();
}

module.exports = AVAController;