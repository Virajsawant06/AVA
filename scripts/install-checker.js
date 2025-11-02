#!/usr/bin/env node

/**
 * Installation Checker for AVA Voice Assistant
 * Provides detailed dependency verification and installation guidance
 */

const fs = require('fs');
const path = require('path');
const { spawn } = require('child_process');
const os = require('os');

class InstallationChecker {
    constructor() {
        this.checks = [];
        this.warnings = [];
        this.errors = [];
        this.fixes = [];
    }

    /**
     * Run all installation checks
     */
    async runAllChecks() {
        console.log('🔍 AVA Voice Assistant - Installation Checker\n');
        
        const checkList = [
            { name: 'System Requirements', fn: () => this.checkSystemRequirements() },
            { name: 'Node.js Installation', fn: () => this.checkNodeJS() },
            { name: 'Python Installation', fn: () => this.checkPython() },
            { name: 'Python Dependencies', fn: () => this.checkPythonDependencies() },
            { name: 'Model Files', fn: () => this.checkModelFiles() },
            { name: 'Directory Structure', fn: () => this.checkDirectoryStructure() },
            { name: 'Configuration Files', fn: () => this.checkConfigurationFiles() },
            { name: 'Port Availability', fn: () => this.checkPortAvailability() }
        ];
        
        for (const check of checkList) {
            try {
                await check.fn();
                this.checks.push(`✅ ${check.name}`);
            } catch (error) {
                this.errors.push(`❌ ${check.name}: ${error.message}`);
            }
        }
        
        this.displayResults();
        this.generateInstallationGuide();
        
        return this.errors.length === 0;
    }

    /**
     * Check system requirements
     */
    async checkSystemRequirements() {
        const totalMemGB = os.totalmem() / (1024 ** 3);
        const freeMemGB = os.freemem() / (1024 ** 3);
        const cpuCount = os.cpus().length;
        const platform = os.platform();
        
        console.log(`System Information:`);
        console.log(`  Platform: ${platform}`);
        console.log(`  Total Memory: ${totalMemGB.toFixed(1)}GB`);
        console.log(`  Available Memory: ${freeMemGB.toFixed(1)}GB`);
        console.log(`  CPU Cores: ${cpuCount}`);
        
        if (totalMemGB < 7.5) {
            throw new Error(`Insufficient memory: ${totalMemGB.toFixed(1)}GB (need 7.5GB minimum)`);
        } else if (totalMemGB < 8) {
            this.warnings.push(`Memory slightly below recommended: ${totalMemGB.toFixed(1)}GB (recommended 8GB+)`);
        }
        
        if (freeMemGB < 2) {
            this.warnings.push(`Low available memory: ${freeMemGB.toFixed(1)}GB (recommended 3GB+)`);
        }
        
        if (cpuCount < 2) {
            throw new Error(`Insufficient CPU cores: ${cpuCount} (need 2 minimum)`);
        }
    }

    /**
     * Check Node.js installation
     */
    async checkNodeJS() {
        const nodeVersion = process.version.substring(1);
        const [major, minor] = nodeVersion.split('.').map(Number);
        
        console.log(`Node.js: ${nodeVersion}`);
        
        if (major < 18) {
            throw new Error(`Node.js version too old: ${nodeVersion} (need 18.0.0+)`);
        }
        
        // Check npm (skip if we're already running via npm)
        if (process.env.npm_execpath) {
            // We're running via npm, so npm is available
            console.log('  npm: Available (detected via npm execution)');
        } else {
            try {
                await this.runCommand('npm', ['--version']);
            } catch (error) {
                this.warnings.push('npm not found in PATH, but Node.js is available');
            }
        }
    }

    /**
     * Check Python installation
     */
    async checkPython() {
        const pythonCmd = process.platform === 'win32' ? 'python' : 'python3';
        
        try {
            const output = await this.runCommand(pythonCmd, ['--version']);
            const versionMatch = output.match(/Python (\d+\.\d+\.\d+)/);
            
            if (versionMatch) {
                const version = versionMatch[1];
                const [major, minor] = version.split('.').map(Number);
                
                console.log(`Python: ${version}`);
                
                if (major < 3 || (major === 3 && minor < 9)) {
                    throw new Error(`Python version too old: ${version} (need 3.9+)`);
                }
            } else {
                throw new Error('Could not determine Python version');
            }
        } catch (error) {
            this.fixes.push({
                issue: 'Python not found',
                solutions: [
                    'Windows: Download from https://python.org/downloads/',
                    'macOS: brew install python3',
                    'Linux: sudo apt install python3 python3-pip'
                ]
            });
            throw new Error('Python not found. Please install Python 3.9+');
        }
    }

    /**
     * Check Python dependencies
     */
    async checkPythonDependencies() {
        const requirementsPath = path.join(__dirname, '..', 'requirements.txt');
        
        if (!fs.existsSync(requirementsPath)) {
            throw new Error('requirements.txt not found');
        }
        
        const requirements = fs.readFileSync(requirementsPath, 'utf8');
        const packages = requirements.split('\n')
            .filter(line => line.trim() && !line.startsWith('#'))
            .map(line => line.split('==')[0].split('>=')[0].trim());
        
        console.log(`Checking ${packages.length} Python packages...`);
        
        const pythonCmd = process.platform === 'win32' ? 'python' : 'python3';
        const missingPackages = [];
        
        // Essential packages to check with their import names
        const essentialPackages = [
            { pkg: 'fastapi', importName: 'fastapi' },
            { pkg: 'uvicorn', importName: 'uvicorn' },
            { pkg: 'transformers', importName: 'transformers' },
            { pkg: 'torch', importName: 'torch' },
            { pkg: 'openai-whisper', importName: 'whisper' },
            { pkg: 'requests', importName: 'requests' },
            { pkg: 'numpy', importName: 'numpy' },
            { pkg: 'psutil', importName: 'psutil' }
        ];
        
        for (const { pkg, importName } of essentialPackages) {
            try {
                await this.runCommand(pythonCmd, ['-c', `import ${importName}; print('${pkg}: OK')`], 10000);
            } catch (error) {
                // Try alternative import methods for some packages
                if (pkg === 'openai-whisper') {
                    try {
                        await this.runCommand(pythonCmd, ['-c', `import whisper; print('whisper: OK')`], 10000);
                        continue; // Skip adding to missing if this succeeds
                    } catch (altError) {
                        missingPackages.push(pkg);
                    }
                } else {
                    missingPackages.push(pkg);
                }
            }
        }
        
        if (missingPackages.length > 0) {
            this.fixes.push({
                issue: 'Missing Python packages',
                solutions: [
                    'pip install -r requirements.txt',
                    'Or install individually: pip install ' + missingPackages.join(' ')
                ]
            });
            throw new Error(`Missing Python packages: ${missingPackages.join(', ')}`);
        }
    }

    /**
     * Check model files
     */
    async checkModelFiles() {
        const modelPath = path.join(__dirname, '..', 'Llama-3.2-1B-Instruct');
        
        if (!fs.existsSync(modelPath)) {
            this.fixes.push({
                issue: 'Model directory not found',
                solutions: [
                    'Download Llama-3.2-1B-Instruct model from Hugging Face',
                    'Place in project root directory',
                    'Command: huggingface-cli download meta-llama/Llama-3.2-1B-Instruct --local-dir ./Llama-3.2-1B-Instruct'
                ]
            });
            throw new Error('Model directory not found');
        }
        
        const requiredFiles = [
            'config.json',
            'model.safetensors',
            'tokenizer.json',
            'tokenizer_config.json'
        ];
        
        const files = fs.readdirSync(modelPath);
        const missingFiles = requiredFiles.filter(file => !files.includes(file));
        
        if (missingFiles.length > 0) {
            throw new Error(`Missing model files: ${missingFiles.join(', ')}`);
        }
        
        // Check model file size
        const modelFile = path.join(modelPath, 'model.safetensors');
        const stats = fs.statSync(modelFile);
        const sizeMB = stats.size / (1024 * 1024);
        
        console.log(`Model: Llama-3.2-1B-Instruct (${sizeMB.toFixed(1)}MB)`);
        
        if (sizeMB < 100) {
            this.warnings.push(`Model file seems small (${sizeMB.toFixed(1)}MB) - may be corrupted`);
        }
    }

    /**
     * Check directory structure
     */
    async checkDirectoryStructure() {
        const requiredDirs = [
            'config',
            'python',
            'src/controller',
            'frontend',
            'logs',
            'piper_models'
        ];
        
        const missingDirs = [];
        
        for (const dir of requiredDirs) {
            const dirPath = path.join(__dirname, '..', dir);
            if (!fs.existsSync(dirPath)) {
                missingDirs.push(dir);
            }
        }
        
        if (missingDirs.length > 0) {
            throw new Error(`Missing directories: ${missingDirs.join(', ')}`);
        }
        
        // Create optional directories
        const optionalDirs = ['temp', 'cache', 'temp/uploads'];
        for (const dir of optionalDirs) {
            const dirPath = path.join(__dirname, '..', dir);
            if (!fs.existsSync(dirPath)) {
                fs.mkdirSync(dirPath, { recursive: true });
                console.log(`Created directory: ${dir}`);
            }
        }
    }

    /**
     * Check configuration files
     */
    async checkConfigurationFiles() {
        const configFiles = [
            'config/default.json',
            'config/audio-settings.json',
            'config/system-paths.json',
            'python/config.py',
            '.env'
        ];
        
        const missingConfigs = [];
        
        for (const configFile of configFiles) {
            const configPath = path.join(__dirname, '..', configFile);
            if (!fs.existsSync(configPath)) {
                missingConfigs.push(configFile);
            }
        }
        
        if (missingConfigs.length > 0) {
            throw new Error(`Missing configuration files: ${missingConfigs.join(', ')}`);
        }
        
        // Validate JSON files
        const jsonFiles = configFiles.filter(f => f.endsWith('.json'));
        for (const jsonFile of jsonFiles) {
            try {
                const content = fs.readFileSync(path.join(__dirname, '..', jsonFile), 'utf8');
                JSON.parse(content);
            } catch (error) {
                throw new Error(`Invalid JSON in ${jsonFile}: ${error.message}`);
            }
        }
    }

    /**
     * Check port availability
     */
    async checkPortAvailability() {
        const ports = [3000, 3001, 8000];
        const busyPorts = [];
        
        for (const port of ports) {
            const isBusy = await this.isPortBusy(port);
            if (isBusy) {
                busyPorts.push(port);
            }
        }
        
        if (busyPorts.length > 0) {
            this.warnings.push(`Ports in use: ${busyPorts.join(', ')} - may cause conflicts`);
        }
    }

    /**
     * Check if a port is busy
     */
    async isPortBusy(port) {
        return new Promise((resolve) => {
            const net = require('net');
            const server = net.createServer();
            
            server.listen(port, () => {
                server.close(() => resolve(false));
            });
            
            server.on('error', () => resolve(true));
        });
    }

    /**
     * Run a command and return output
     */
    async runCommand(command, args, timeout = 10000) {
        return new Promise((resolve, reject) => {
            const process = spawn(command, args, { stdio: 'pipe' });
            let output = '';
            
            process.stdout.on('data', (data) => {
                output += data.toString();
            });
            
            process.stderr.on('data', (data) => {
                output += data.toString();
            });
            
            process.on('close', (code) => {
                if (code === 0) {
                    resolve(output);
                } else {
                    reject(new Error(`Command failed: ${command} ${args.join(' ')}`));
                }
            });
            
            process.on('error', (error) => {
                reject(error);
            });
            
            setTimeout(() => {
                process.kill();
                reject(new Error(`Command timeout: ${command}`));
            }, timeout);
        });
    }

    /**
     * Display check results
     */
    displayResults() {
        console.log('\n📋 Installation Check Results:\n');
        
        this.checks.forEach(check => console.log(check));
        
        if (this.warnings.length > 0) {
            console.log('\n⚠️  Warnings:');
            this.warnings.forEach(warning => console.log(`  • ${warning}`));
        }
        
        if (this.errors.length > 0) {
            console.log('\n❌ Errors:');
            this.errors.forEach(error => console.log(`  • ${error}`));
        }
        
        if (this.errors.length === 0) {
            console.log('\n✅ All checks passed! AVA is ready to run.');
        } else {
            console.log(`\n❌ ${this.errors.length} error(s) found. Please fix before running AVA.`);
        }
    }

    /**
     * Generate installation guide
     */
    generateInstallationGuide() {
        if (this.fixes.length === 0) return;
        
        console.log('\n🔧 Installation Guide:\n');
        
        this.fixes.forEach((fix, index) => {
            console.log(`${index + 1}. ${fix.issue}:`);
            fix.solutions.forEach(solution => {
                console.log(`   • ${solution}`);
            });
            console.log('');
        });
        
        console.log('🚀 After fixing issues, run:');
        console.log('   npm run validate    # Re-check installation');
        console.log('   npm start          # Start AVA');
    }
}

// Run if called directly
if (require.main === module) {
    const checker = new InstallationChecker();
    checker.runAllChecks().then(success => {
        process.exit(success ? 0 : 1);
    }).catch(error => {
        console.error('Installation check failed:', error);
        process.exit(1);
    });
}

module.exports = InstallationChecker;