/**
 * Memory monitoring utilities for 8GB systems
 */

const os = require('os');

class MemoryMonitor {
    constructor(maxMemoryMB = 4096) {
        this.maxMemoryMB = maxMemoryMB;
        this.warningThreshold = 0.8;
        this.criticalThreshold = 0.9;
        this.monitoringInterval = null;
    }

    getCurrentMemoryUsage() {
        const used = process.memoryUsage();
        const total = os.totalmem();
        const free = os.freemem();
        
        return {
            heapUsed: Math.round(used.heapUsed / 1024 / 1024),
            heapTotal: Math.round(used.heapTotal / 1024 / 1024),
            external: Math.round(used.external / 1024 / 1024),
            systemTotal: Math.round(total / 1024 / 1024),
            systemFree: Math.round(free / 1024 / 1024),
            systemUsed: Math.round((total - free) / 1024 / 1024)
        };
    }

    checkMemoryLimits() {
        const usage = this.getCurrentMemoryUsage();
        const usagePercent = usage.heapUsed / this.maxMemoryMB;

        if (usagePercent > this.criticalThreshold) {
            console.warn(`CRITICAL: Memory usage at ${Math.round(usagePercent * 100)}% (${usage.heapUsed}MB/${this.maxMemoryMB}MB)`);
            this.forceGarbageCollection();
            return 'critical';
        } else if (usagePercent > this.warningThreshold) {
            console.warn(`WARNING: Memory usage at ${Math.round(usagePercent * 100)}% (${usage.heapUsed}MB/${this.maxMemoryMB}MB)`);
            return 'warning';
        }

        return 'normal';
    }

    forceGarbageCollection() {
        if (global.gc) {
            console.log('Forcing garbage collection...');
            global.gc();
        } else {
            console.log('Garbage collection not available. Start Node.js with --expose-gc flag.');
        }
    }

    startMonitoring(intervalMs = 30000) {
        if (this.monitoringInterval) {
            clearInterval(this.monitoringInterval);
        }

        this.monitoringInterval = setInterval(() => {
            this.checkMemoryLimits();
        }, intervalMs);

        console.log(`Memory monitoring started (max: ${this.maxMemoryMB}MB, interval: ${intervalMs}ms)`);
    }

    stopMonitoring() {
        if (this.monitoringInterval) {
            clearInterval(this.monitoringInterval);
            this.monitoringInterval = null;
            console.log('Memory monitoring stopped');
        }
    }
}

module.exports = MemoryMonitor;