/**
 * CPU optimization utilities for Node.js processes
 */

const os = require('os');
const cluster = require('cluster');

class CPUOptimizer {
    constructor() {
        this.cpuCount = os.cpus().length;
        this.recommendedThreads = Math.min(4, this.cpuCount);
    }

    getSystemInfo() {
        return {
            cpuCount: this.cpuCount,
            architecture: os.arch(),
            platform: os.platform(),
            loadAverage: os.loadavg(),
            recommendedThreads: this.recommendedThreads
        };
    }

    optimizeForCPU() {
        // Set UV_THREADPOOL_SIZE for better I/O performance
        if (!process.env.UV_THREADPOOL_SIZE) {
            process.env.UV_THREADPOOL_SIZE = this.recommendedThreads.toString();
        }

        // Optimize V8 flags for CPU-only processing
        const v8Flags = [
            '--max-old-space-size=3072',  // Limit heap to 3GB
            '--optimize-for-size',         // Optimize for memory usage
            '--gc-interval=100',          // More frequent GC
            '--expose-gc'                 // Allow manual GC
        ];

        console.log('CPU Optimization Settings:');
        console.log(`- CPU Cores: ${this.cpuCount}`);
        console.log(`- Recommended Threads: ${this.recommendedThreads}`);
        console.log(`- UV_THREADPOOL_SIZE: ${process.env.UV_THREADPOOL_SIZE}`);
        console.log(`- V8 Flags: ${v8Flags.join(' ')}`);

        return {
            cpuCount: this.cpuCount,
            recommendedThreads: this.recommendedThreads,
            v8Flags: v8Flags
        };
    }

    monitorCPUUsage() {
        const startUsage = process.cpuUsage();
        const startTime = process.hrtime();

        return () => {
            const currentUsage = process.cpuUsage(startUsage);
            const currentTime = process.hrtime(startTime);
            
            const elapsedTime = currentTime[0] * 1000000 + currentTime[1] / 1000; // microseconds
            const userPercent = (currentUsage.user / elapsedTime) * 100;
            const systemPercent = (currentUsage.system / elapsedTime) * 100;

            return {
                user: Math.round(userPercent * 100) / 100,
                system: Math.round(systemPercent * 100) / 100,
                total: Math.round((userPercent + systemPercent) * 100) / 100
            };
        };
    }
}

module.exports = CPUOptimizer;