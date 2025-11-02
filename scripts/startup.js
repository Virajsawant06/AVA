#!/usr/bin/env node

/**
 * Enhanced Startup Script for AVA Voice Assistant
 * Provides comprehensive startup automation with detailed error reporting
 */

const path = require('path');
const fs = require('fs');
const { spawn } = require('child_process');

// Load environment variables
require('dotenv').config();

class AVAStartup {
    constructor() {
        this.startupSteps = [
            { name: 'Environment Check', fn: () => this.checkEnvironment() },
            { name: 'Configuration Validation', fn: () => this.validateConfiguration() },
            { name: 'Dependency Verification', fn: () => this.verifyDependencies() },
            { name: 'Service Initialization', fn: () => this.initializeServices() }
        ];
        this.verbose = process.argv.includes('--verbose') || process.argv.includes('-v');
    }

    /**
     * Main startup sequence
     */
    async start() {
        console.log('🚀 AVA Voice Assistant - Enhanced Startup\n');

        try {
            for (const step of this.startupSteps) {
                console.log(`📋 ${step.name}...`);
                await step.fn();
                console.log(`✅ ${step.name} completed\n`);
            }

            console.log('🎉 AVA startup preparation complete!');
            console.log('🔄 Starting main application...\n');

            // Start the main application
            await this.startMainApplication();

        } catch (error) {
            console.error(`❌ Startup failed: ${error.message}\n`);
            this.showTroubleshootingGuide(error);
            process.exit(1);
        }
    }

    /**
     * Check environment setup
     */
    async checkEnvironment() {
        // Check if .env exists, if not create from template
        const envPath = path.join(__dirname, '..', '.env');
        const envTemplatePath = path.join(__dirname, '..', '.env.template');

        if (!fs.existsSync(envPath) && fs.existsSync(envTemplatePath)) {
            console.log('  📝 Creating .env file from template...');
            fs.copyFileSync(envTemplatePath, envPath);
            console.log('  ⚠️  Please configure .env file with your settings');
        }

        // Load environment variables
        require('dotenv').config();

        if (this.verbose) {
            console.log('  🔧 Environment variables loaded');
        }
    }

    /**
     * Validate configuration files
     */
    async validateConfiguration() {
        const configFiles = [
            'config/default.json',
            'config/audio-settings.json',
            'config/system-paths.json',
            'python/config.py'
        ];

        for (const configFile of configFiles) {
            const configPath = path.join(__dirname, '..', configFile);

            if (!fs.existsSync(configPath)) {
                throw new Error(`Configuration file missing: ${configFile}`);
            }

            // Validate JSON files
            if (configFile.endsWith('.json')) {
                try {
                    const content = fs.readFileSync(configPath, 'utf8');
                    JSON.parse(content);

                    if (this.verbose) {
                        console.log(`  ✓ ${configFile} is valid`);
                    }
                } catch (error) {
                    throw new Error(`Invalid JSON in ${configFile}: ${error.message}`);
                }
            }
        }
    }

    /**
     * Verify dependencies
     */
    async verifyDependencies() {
        // Run the installation checker
        const InstallationChecker = require('./install-checker');
        const checker = new InstallationChecker();

        const success = await checker.runAllChecks();

        if (!success) {
            throw new Error('Dependency verification failed. Please fix the issues above.');
        }
    }

    /**
     * Initialize services
     */
    async initializeServices() {
        // Create required directories
        const requiredDirs = [
            'logs',
            'temp',
            'cache',
            'temp/uploads'
        ];

        for (const dir of requiredDirs) {
            const dirPath = path.join(__dirname, '..', dir);
            if (!fs.existsSync(dirPath)) {
                fs.mkdirSync(dirPath, { recursive: true });

                if (this.verbose) {
                    console.log(`  📁 Created directory: ${dir}`);
                }
            }
        }

        // Check port availability
        await this.checkPortAvailability();
    }

    /**
     * Check if required ports are available
     */
    async checkPortAvailability() {
        const ports = [
            { port: 3000, service: 'Node.js Server' },
            { port: 3001, service: 'WebSocket Server' },
            { port: 8000, service: 'Python FastAPI' }
        ];

        for (const { port, service } of ports) {
            const isAvailable = await this.isPortAvailable(port);

            if (!isAvailable) {
                console.log(`  ⚠️  Port ${port} (${service}) is in use - may cause conflicts`);
            } else if (this.verbose) {
                console.log(`  ✓ Port ${port} (${service}) is available`);
            }
        }
    }

    /**
     * Check if a port is available
     */
    async isPortAvailable(port) {
        return new Promise((resolve) => {
            const net = require('net');
            const server = net.createServer();

            server.listen(port, () => {
                server.close(() => resolve(true));
            });

            server.on('error', () => resolve(false));
        });
    }

    /**
     * Start the main application
     */
    async startMainApplication() {
        const mainScript = path.join(__dirname, '..', 'src', 'controller', 'index.js');

        const nodeArgs = ['--expose-gc', mainScript];

        if (this.verbose) {
            console.log(`  🔄 Starting: node ${nodeArgs.join(' ')}`);
        }

        console.log('🎯 Starting integrated AVA system...');
        console.log('   • Node.js Controller: Main orchestration layer');
        console.log('   • Python FastAPI: AI processing services');
        console.log('   • Web Dashboard: Real-time monitoring interface');
        console.log('   • Voice Pipeline: Speech recognition and synthesis');
        console.log('   • Action Controller: System automation');

        const mainProcess = spawn('node', nodeArgs, {
            stdio: 'inherit',
            cwd: path.join(__dirname, '..')
        });

        mainProcess.on('error', (error) => {
            console.error('❌ Failed to start main application:', error);
            this.showIntegrationTroubleshooting(error);
            process.exit(1);
        });

        mainProcess.on('exit', (code) => {
            if (code !== 0) {
                console.error(`❌ Main application exited with code ${code}`);
                this.showIntegrationTroubleshooting(new Error(`Exit code: ${code}`));
                process.exit(code);
            }
        });

        // Handle graceful shutdown with proper cleanup
        const gracefulShutdown = (signal) => {
            console.log(`\n🛑 Received ${signal}, initiating graceful shutdown...`);
            console.log('   • Stopping Python services...');
            console.log('   • Closing WebSocket connections...');
            console.log('   • Cleaning up resources...');
            mainProcess.kill(signal);
            
            // Force exit after 10 seconds if graceful shutdown fails
            setTimeout(() => {
                console.log('⚠️  Force shutdown after timeout');
                process.exit(1);
            }, 10000);
        };

        process.on('SIGINT', () => gracefulShutdown('SIGINT'));
        process.on('SIGTERM', () => gracefulShutdown('SIGTERM'));
        process.on('SIGQUIT', () => gracefulShutdown('SIGQUIT'));
    }

    /**
     * Show integration-specific troubleshooting
     */
    showIntegrationTroubleshooting(error) {
        console.log('\n🔧 Integration Troubleshooting:\n');
        
        console.log('🔍 Component Status Check:');
        console.log('  • Node.js: node --version');
        console.log('  • Python: python --version (or python3 --version)');
        console.log('  • Dependencies: npm run check');
        console.log('  • Ports: netstat -an | findstr ":3000\\|:3001\\|:8000"');
        
        console.log('\n🚀 Service Startup Order:');
        console.log('  1. Configuration validation');
        console.log('  2. Python FastAPI service (port 8000)');
        console.log('  3. WebSocket server (port 3001)');
        console.log('  4. Main HTTP server (port 3000)');
        console.log('  5. Dashboard interface');
        
        console.log('\n📊 Monitoring URLs:');
        console.log('  • Dashboard: http://localhost:3000');
        console.log('  • API Health: http://localhost:8000/health');
        console.log('  • System Status: http://localhost:3000/api/health');
        
        console.log('\n🔄 Recovery Commands:');
        console.log('  • Restart: npm start');
        console.log('  • Verbose: npm run start:verbose');
        console.log('  • Direct: npm run start:direct');
        console.log('  • Check: npm run check');
    }

    /**
     * Show troubleshooting guide based on error
     */
    showTroubleshootingGuide(error) {
        console.log('🔧 Troubleshooting Guide:\n');

        if (error.message.includes('Python')) {
            console.log('🐍 Python Issues:');
            console.log('  • Install Python 3.9+: https://python.org/downloads/');
            console.log('  • Install dependencies: pip install -r requirements.txt');
            console.log('  • Check PATH: python3 --version\n');
        }

        if (error.message.includes('model')) {
            console.log('🤖 Model Issues:');
            console.log('  • Download Llama-3.2-1B-Instruct model');
            console.log('  • Place in project root directory');
            console.log('  • Command: huggingface-cli download meta-llama/Llama-3.2-1B-Instruct --local-dir ./Llama-3.2-1B-Instruct\n');
        }

        if (error.message.includes('memory') || error.message.includes('Memory')) {
            console.log('💾 Memory Issues:');
            console.log('  • Close unnecessary applications');
            console.log('  • Ensure at least 4GB RAM available');
            console.log('  • Consider upgrading to 16GB RAM\n');
        }

        if (error.message.includes('port') || error.message.includes('Port')) {
            console.log('🔌 Port Issues:');
            console.log('  • Stop services using ports 3000, 3001, 8000');
            console.log('  • Or configure different ports in .env file\n');
        }

        if (error.message.includes('configuration') || error.message.includes('config')) {
            console.log('⚙️  Configuration Issues:');
            console.log('  • Check all JSON files for syntax errors');
            console.log('  • Ensure .env file is properly configured');
            console.log('  • Run: npm run check\n');
        }

        console.log('📚 Additional Help:');
        console.log('  • Run with verbose output: npm start -- --verbose');
        console.log('  • Check installation: npm run check');
        console.log('  • View logs: tail -f logs/ava-*.log');
        console.log('  • GitHub Issues: https://github.com/your-repo/ava-voice-assistant/issues');
    }
}

// Run if called directly
if (require.main === module) {
    const startup = new AVAStartup();
    startup.start().catch(console.error);
}

module.exports = AVAStartup;