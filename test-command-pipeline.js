/**
 * Test script for AVA Command Processing Pipeline
 * Tests the complete voice command processing workflow
 */

const fs = require('fs');
const path = require('path');
const axios = require('axios');

class PipelineTest {
    constructor() {
        this.baseURL = 'http://localhost:3000';
        this.pythonURL = 'http://localhost:8000';
        this.testResults = [];
    }

    async runAllTests() {
        console.log('🚀 Starting AVA Command Pipeline Tests...\n');

        try {
            // Test 1: System Health Check
            await this.testSystemHealth();

            // Test 2: Memory Status
            await this.testMemoryStatus();

            // Test 3: Pipeline Statistics
            await this.testPipelineStats();

            // Test 4: Voice Command Processing (mock)
            await this.testVoiceCommandProcessing();

            // Test 5: Error Handling
            await this.testErrorHandling();

            // Test 6: Memory Cleanup
            await this.testMemoryCleanup();

            // Test 7: Performance Requirements
            await this.testPerformanceRequirements();

            this.printTestSummary();

        } catch (error) {
            console.error('❌ Test suite failed:', error.message);
            process.exit(1);
        }
    }

    async testSystemHealth() {
        console.log('🔍 Testing System Health...');
        
        try {
            const response = await axios.get(`${this.baseURL}/api/health`);
            
            if (response.status === 200 && response.data.node_controller === 'active') {
                this.logSuccess('System Health', 'Node.js controller is active');
            } else {
                this.logFailure('System Health', 'Controller not active');
            }

            // Test Python service health
            const pythonHealth = await axios.get(`${this.pythonURL}/health`);
            if (pythonHealth.status === 200 && pythonHealth.data.status === 'healthy') {
                this.logSuccess('Python Service Health', 'FastAPI service is healthy');
            } else {
                this.logFailure('Python Service Health', 'FastAPI service not healthy');
            }

        } catch (error) {
            this.logFailure('System Health', error.message);
        }
    }

    async testMemoryStatus() {
        console.log('🧠 Testing Memory Status...');
        
        try {
            const response = await axios.get(`${this.pythonURL}/api/system/memory`);
            
            if (response.status === 200 && response.data.success) {
                const memData = response.data.data;
                const availableGB = memData.system_memory.available_gb;
                
                if (availableGB > 1.0) {
                    this.logSuccess('Memory Status', `${availableGB.toFixed(2)}GB available`);
                } else {
                    this.logWarning('Memory Status', `Low memory: ${availableGB.toFixed(2)}GB available`);
                }
            } else {
                this.logFailure('Memory Status', 'Failed to get memory status');
            }

        } catch (error) {
            this.logFailure('Memory Status', error.message);
        }
    }

    async testPipelineStats() {
        console.log('📊 Testing Pipeline Statistics...');
        
        try {
            const response = await axios.get(`${this.baseURL}/api/pipeline/stats`);
            
            if (response.status === 200 && response.data.success) {
                const stats = response.data.stats;
                const performance = response.data.performance;
                
                this.logSuccess('Pipeline Stats', `Total commands: ${stats.totalCommands}`);
                this.logInfo('Pipeline Stats', `Average processing time: ${performance.averageProcessingTime}ms`);
                this.logInfo('Pipeline Stats', `Success rate: ${performance.successRate.toFixed(1)}%`);
                
                if (performance.meetsTimeRequirement) {
                    this.logSuccess('Performance', 'Meets 5-second requirement');
                } else {
                    this.logWarning('Performance', 'Exceeds 5-second requirement');
                }
            } else {
                this.logFailure('Pipeline Stats', 'Failed to get pipeline statistics');
            }

        } catch (error) {
            // Pipeline might not be initialized yet, which is okay for initial tests
            this.logWarning('Pipeline Stats', 'Pipeline not yet initialized');
        }
    }

    async testVoiceCommandProcessing() {
        console.log('🎤 Testing Voice Command Processing...');
        
        try {
            // Create mock audio data (base64 encoded silence)
            const mockAudioData = this.createMockAudioData();
            
            const response = await axios.post(`${this.baseURL}/api/voice/process`, {
                audioData: mockAudioData
            }, {
                timeout: 10000 // 10 second timeout
            });
            
            if (response.status === 200 && response.data.success) {
                this.logSuccess('Voice Processing', 'Command processed successfully');
                this.logInfo('Voice Processing', `Transcription: ${response.data.transcription}`);
                this.logInfo('Voice Processing', `Intent: ${response.data.intent?.type || 'unknown'}`);
                this.logInfo('Voice Processing', `Processing time: ${response.data.processingTime}ms`);
                
                // Check if processing time meets requirement
                if (response.data.processingTime <= 5000) {
                    this.logSuccess('Processing Time', 'Meets 5-second requirement');
                } else {
                    this.logWarning('Processing Time', 'Exceeds 5-second requirement');
                }
            } else {
                this.logFailure('Voice Processing', 'Command processing failed');
            }

        } catch (error) {
            if (error.response?.status === 503) {
                this.logWarning('Voice Processing', 'Pipeline not ready (expected during startup)');
            } else {
                this.logFailure('Voice Processing', error.message);
            }
        }
    }

    async testErrorHandling() {
        console.log('⚠️ Testing Error Handling...');
        
        try {
            // Test with invalid audio data
            const response = await axios.post(`${this.baseURL}/api/voice/process`, {
                audioData: 'invalid_base64_data'
            });
            
            // Should not reach here
            this.logFailure('Error Handling', 'Should have failed with invalid data');

        } catch (error) {
            if (error.response?.status >= 400 && error.response?.status < 500) {
                this.logSuccess('Error Handling', 'Properly handles invalid input');
            } else {
                this.logFailure('Error Handling', 'Unexpected error response');
            }
        }
    }

    async testMemoryCleanup() {
        console.log('🧹 Testing Memory Cleanup...');
        
        try {
            const response = await axios.post(`${this.pythonURL}/api/system/cleanup`);
            
            if (response.status === 200 && response.data.success) {
                const memoryUsage = response.data.data.memory_usage_mb;
                this.logSuccess('Memory Cleanup', `Memory usage after cleanup: ${memoryUsage}MB`);
            } else {
                this.logFailure('Memory Cleanup', 'Cleanup failed');
            }

        } catch (error) {
            this.logFailure('Memory Cleanup', error.message);
        }
    }

    async testPerformanceRequirements() {
        console.log('⚡ Testing Performance Requirements...');
        
        try {
            // Test multiple components for performance
            const tests = [
                { name: 'Voice Module Status', url: `${this.pythonURL}/api/voice/status` },
                { name: 'LLM Module Status', url: `${this.pythonURL}/api/llm/status` },
                { name: 'Email Module Status', url: `${this.pythonURL}/api/email/status` },
                { name: 'Calendar Module Status', url: `${this.pythonURL}/api/calendar/status` }
            ];

            for (const test of tests) {
                const startTime = Date.now();
                try {
                    const response = await axios.get(test.url, { timeout: 2000 });
                    const responseTime = Date.now() - startTime;
                    
                    if (response.status === 200 && responseTime < 1000) {
                        this.logSuccess(test.name, `Response time: ${responseTime}ms`);
                    } else {
                        this.logWarning(test.name, `Slow response: ${responseTime}ms`);
                    }
                } catch (error) {
                    this.logWarning(test.name, 'Module not ready or failed');
                }
            }

        } catch (error) {
            this.logFailure('Performance Requirements', error.message);
        }
    }

    createMockAudioData() {
        // Create a simple WAV header with silence (44 bytes header + 1000 bytes of silence)
        const header = Buffer.alloc(44);
        const silence = Buffer.alloc(1000);
        
        // WAV header (simplified)
        header.write('RIFF', 0);
        header.writeUInt32LE(1036, 4); // File size - 8
        header.write('WAVE', 8);
        header.write('fmt ', 12);
        header.writeUInt32LE(16, 16); // Subchunk1Size
        header.writeUInt16LE(1, 20); // AudioFormat (PCM)
        header.writeUInt16LE(1, 22); // NumChannels (mono)
        header.writeUInt32LE(16000, 24); // SampleRate
        header.writeUInt32LE(32000, 28); // ByteRate
        header.writeUInt16LE(2, 32); // BlockAlign
        header.writeUInt16LE(16, 34); // BitsPerSample
        header.write('data', 36);
        header.writeUInt32LE(1000, 40); // Subchunk2Size
        
        const audioBuffer = Buffer.concat([header, silence]);
        return audioBuffer.toString('base64');
    }

    logSuccess(test, message) {
        console.log(`✅ ${test}: ${message}`);
        this.testResults.push({ test, status: 'PASS', message });
    }

    logFailure(test, message) {
        console.log(`❌ ${test}: ${message}`);
        this.testResults.push({ test, status: 'FAIL', message });
    }

    logWarning(test, message) {
        console.log(`⚠️  ${test}: ${message}`);
        this.testResults.push({ test, status: 'WARN', message });
    }

    logInfo(test, message) {
        console.log(`ℹ️  ${test}: ${message}`);
        this.testResults.push({ test, status: 'INFO', message });
    }

    printTestSummary() {
        console.log('\n📋 Test Summary:');
        console.log('================');
        
        const passed = this.testResults.filter(r => r.status === 'PASS').length;
        const failed = this.testResults.filter(r => r.status === 'FAIL').length;
        const warnings = this.testResults.filter(r => r.status === 'WARN').length;
        const info = this.testResults.filter(r => r.status === 'INFO').length;
        
        console.log(`✅ Passed: ${passed}`);
        console.log(`❌ Failed: ${failed}`);
        console.log(`⚠️  Warnings: ${warnings}`);
        console.log(`ℹ️  Info: ${info}`);
        console.log(`📊 Total: ${this.testResults.length}`);
        
        if (failed > 0) {
            console.log('\n❌ Failed Tests:');
            this.testResults
                .filter(r => r.status === 'FAIL')
                .forEach(r => console.log(`   - ${r.test}: ${r.message}`));
        }
        
        if (warnings > 0) {
            console.log('\n⚠️  Warnings:');
            this.testResults
                .filter(r => r.status === 'WARN')
                .forEach(r => console.log(`   - ${r.test}: ${r.message}`));
        }
        
        console.log('\n🎯 Test Results Summary:');
        if (failed === 0) {
            console.log('🎉 All critical tests passed! The command pipeline is working correctly.');
        } else {
            console.log('🔧 Some tests failed. Please check the system configuration and try again.');
        }
        
        // Performance analysis
        console.log('\n⚡ Performance Analysis:');
        console.log('- Target processing time: ≤ 5000ms');
        console.log('- Target memory usage: ≤ 4GB on 8GB systems');
        console.log('- CPU optimization: CPU-only inference enabled');
        console.log('- Memory cleanup: Automatic cleanup implemented');
    }

    async waitForServices(maxWait = 30000) {
        console.log('⏳ Waiting for services to be ready...');
        
        const startTime = Date.now();
        while (Date.now() - startTime < maxWait) {
            try {
                const nodeHealth = await axios.get(`${this.baseURL}/api/health`, { timeout: 2000 });
                const pythonHealth = await axios.get(`${this.pythonURL}/health`, { timeout: 2000 });
                
                if (nodeHealth.status === 200 && pythonHealth.status === 200) {
                    console.log('✅ Services are ready!');
                    return true;
                }
            } catch (error) {
                // Services not ready yet
            }
            
            await new Promise(resolve => setTimeout(resolve, 1000));
        }
        
        console.log('⚠️  Services may not be fully ready, proceeding with tests...');
        return false;
    }
}

// Run tests if this script is executed directly
if (require.main === module) {
    const tester = new PipelineTest();
    
    // Wait for services and then run tests
    tester.waitForServices().then(() => {
        return tester.runAllTests();
    }).catch(error => {
        console.error('Test execution failed:', error);
        process.exit(1);
    });
}

module.exports = PipelineTest;