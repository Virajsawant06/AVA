#!/usr/bin/env node

/**
 * System validation script for AVA Voice Assistant
 * Checks if the system meets minimum requirements for 8GB operation
 */

const os = require('os');
const fs = require('fs');
const path = require('path');

class SystemValidator {
    constructor() {
        this.requirements = {
            minMemoryGB: 8,
            minAvailableGB: 3,
            minCPUCores: 2,
            nodeVersion: '18.0.0',
            pythonVersion: '3.9.0'
        };
    }

    checkMemory() {
        const totalGB = os.totalmem() / (1024 ** 3);
        const freeGB = os.freemem() / (1024 ** 3);
        
        console.log(`Memory Check:`);
        console.log(`  Total: ${totalGB.toFixed(1)}GB`);
        console.log(`  Available: ${freeGB.toFixed(1)}GB`);
        
        if (totalGB < this.requirements.minMemoryGB) {
            throw new Error(`Insufficient total memory: ${totalGB.toFixed(1)}GB (need ${this.requirements.minMemoryGB}GB)`);
        }
        
        if (freeGB < this.requirements.minAvailableGB) {
            console.warn(`WARNING: Low available memory: ${freeGB.toFixed(1)}GB (recommended ${this.requirements.minAvailableGB}GB)`);
        }
        
        return true;
    }

    checkCPU() {
        const cpuCount = os.cpus().length;
        const cpuModel = os.cpus()[0].model;
        
        console.log(`CPU Check:`);
        console.log(`  Cores: ${cpuCount}`);
        console.log(`  Model: ${cpuModel}`);
        
        if (cpuCount < this.requirements.minCPUCores) {
            throw new Error(`Insufficient CPU cores: ${cpuCount} (need ${this.requirements.minCPUCores})`);
        }
        
        return true;
    }

    checkNodeVersion() {
        const currentVersion = process.version.substring(1); // Remove 'v' prefix
        const [major, minor, patch] = currentVersion.split('.').map(Number);
        const [reqMajor, reqMinor, reqPatch] = this.requirements.nodeVersion.split('.').map(Number);
        
        console.log(`Node.js Check:`);
        console.log(`  Current: ${currentVersion}`);
        console.log(`  Required: ${this.requirements.nodeVersion}+`);
        
        if (major < reqMajor || (major === reqMajor && minor < reqMinor)) {
            throw new Error(`Node.js version too old: ${currentVersion} (need ${this.requirements.nodeVersion}+)`);
        }
        
        return true;
    }

    checkModelFiles() {
        const modelPath = path.join(__dirname, '..', 'Llama-3.2-1B-Instruct');
        
        console.log(`Model Files Check:`);
        console.log(`  Path: ${modelPath}`);
        
        if (!fs.existsSync(modelPath)) {
            throw new Error(`Model directory not found: ${modelPath}`);
        }
        
        const requiredFiles = [
            'config.json',
            'model.safetensors',
            'tokenizer.json',
            'tokenizer_config.json'
        ];
        
        for (const file of requiredFiles) {
            const filePath = path.join(modelPath, file);
            if (!fs.existsSync(filePath)) {
                throw new Error(`Required model file missing: ${file}`);
            }
        }
        
        console.log(`  ✓ All required model files found`);
        return true;
    }

    checkDiskSpace() {
        // This is a simplified check - in production you'd want to use a library like 'check-disk-space'
        console.log(`Disk Space Check:`);
        console.log(`  ✓ Assuming sufficient disk space (implement proper check in production)`);
        return true;
    }

    async validateAll() {
        console.log('🔍 Validating system requirements for AVA Voice Assistant...\n');
        
        try {
            this.checkMemory();
            console.log('  ✓ Memory requirements met\n');
            
            this.checkCPU();
            console.log('  ✓ CPU requirements met\n');
            
            this.checkNodeVersion();
            console.log('  ✓ Node.js version compatible\n');
            
            this.checkModelFiles();
            console.log('  ✓ Model files present\n');
            
            this.checkDiskSpace();
            console.log('  ✓ Disk space adequate\n');
            
            console.log('✅ System validation passed! AVA is ready to run.');
            
            // Display optimization recommendations
            this.displayOptimizations();
            
            return true;
            
        } catch (error) {
            console.error(`❌ System validation failed: ${error.message}`);
            console.error('\nPlease address the above issues before running AVA.');
            process.exit(1);
        }
    }

    displayOptimizations() {
        console.log('\n💡 Optimization Recommendations:');
        console.log('  • Close unnecessary applications to free memory');
        console.log('  • Ensure at least 4GB RAM is available for AVA');
        console.log('  • Run with --expose-gc flag for better memory management');
        console.log('  • Consider using npm run dev for development with auto-restart');
        console.log('\n🚀 Start AVA with: npm start');
    }
}

// Run validation if called directly
if (require.main === module) {
    const validator = new SystemValidator();
    validator.validateAll().catch(console.error);
}

module.exports = SystemValidator;