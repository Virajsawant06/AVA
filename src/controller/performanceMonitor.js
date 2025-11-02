/**
 * Performance monitoring and optimization for AVA Voice Assistant
 * Tracks system performance, identifies bottlenecks, and provides optimization recommendations
 */

const os = require('os');
const { logger } = require('./logger');

class PerformanceMonitor {
    constructor(options = {}) {
        this.logger = logger.child('Performance');
        this.monitoringInterval = options.monitoringInterval || 30000; // 30 seconds
        this.performanceTargets = {
            voice_processing_ms: 5000,
            memory_usage_mb: 4096,
            cpu_usage_percent: 80,
            response_time_ms: 1000
        };
        
        this.metrics = {
            voice_commands: {
                total: 0,
                successful: 0,
                failed: 0,
                average_duration: 0,
                durations: []
            },
            api_requests: {
                total: 0,
                successful: 0,
                failed: 0,
                average_response_time: 0,
                response_times: []
            },
            system_resources: {
                memory_samples: [],
                cpu_samples: [],
                last_gc: null
            },
            performance_issues: []
        };
        
        this.isMonitoring = false;
        this.monitoringTimer = null;
        this.lastCpuUsage = process.cpuUsage();
        this.startTime = Date.now();
    }
    
    startMonitoring() {
        if (this.isMonitoring) return;
        
        this.logger.info('Starting performance monitoring', {
            interval_ms: this.monitoringInterval,
            targets: this.performanceTargets
        });
        
        this.isMonitoring = true;
        this.monitoringTimer = setInterval(() => {
            this.collectMetrics();
        }, this.monitoringInterval);
        
        // Initial metrics collection
        this.collectMetrics();
    }
    
    stopMonitoring() {
        if (!this.isMonitoring) return;
        
        this.logger.info('Stopping performance monitoring');
        this.isMonitoring = false;
        
        if (this.monitoringTimer) {
            clearInterval(this.monitoringTimer);
            this.monitoringTimer = null;
        }
    }
    
    async collectMetrics() {
        try {
            const systemMetrics = this.getSystemMetrics();
            const processMetrics = this.getProcessMetrics();
            
            // Store samples for trend analysis
            this.metrics.system_resources.memory_samples.push({
                timestamp: Date.now(),
                heap_used_mb: processMetrics.memory.heap_used_mb,
                system_used_percent: systemMetrics.memory.used_percent
            });
            
            this.metrics.system_resources.cpu_samples.push({
                timestamp: Date.now(),
                process_cpu_percent: processMetrics.cpu.usage_percent,
                system_cpu_percent: systemMetrics.cpu.usage_percent
            });
            
            // Keep only last 100 samples
            if (this.metrics.system_resources.memory_samples.length > 100) {
                this.metrics.system_resources.memory_samples.shift();
            }
            if (this.metrics.system_resources.cpu_samples.length > 100) {
                this.metrics.system_resources.cpu_samples.shift();
            }
            
            // Check for performance issues
            this.checkPerformanceIssues(systemMetrics, processMetrics);
            
            // Log detailed metrics every 5 minutes
            if (Date.now() % (5 * 60 * 1000) < this.monitoringInterval) {
                await this.logDetailedMetrics(systemMetrics, processMetrics);
            }
            
        } catch (error) {
            this.logger.error('Failed to collect performance metrics', { error: error.message });
        }
    }
    
    getSystemMetrics() {
        const totalMem = os.totalmem();
        const freeMem = os.freemem();
        const usedMem = totalMem - freeMem;
        
        return {
            memory: {
                total_gb: Math.round(totalMem / (1024**3) * 100) / 100,
                free_gb: Math.round(freeMem / (1024**3) * 100) / 100,
                used_gb: Math.round(usedMem / (1024**3) * 100) / 100,
                used_percent: Math.round((usedMem / totalMem) * 100)
            },
            cpu: {
                cores: os.cpus().length,
                usage_percent: this.getSystemCpuUsage(),
                load_average: os.loadavg()
            },
            uptime: os.uptime()
        };
    }
    
    getProcessMetrics() {
        const memUsage = process.memoryUsage();
        const cpuUsage = process.cpuUsage(this.lastCpuUsage);
        this.lastCpuUsage = process.cpuUsage();
        
        // Calculate CPU usage percentage
        const cpuPercent = (cpuUsage.user + cpuUsage.system) / (this.monitoringInterval * 1000);
        
        return {
            memory: {
                heap_used_mb: Math.round(memUsage.heapUsed / (1024**2)),
                heap_total_mb: Math.round(memUsage.heapTotal / (1024**2)),
                external_mb: Math.round(memUsage.external / (1024**2)),
                rss_mb: Math.round(memUsage.rss / (1024**2))
            },
            cpu: {
                usage_percent: Math.round(cpuPercent * 100),
                user_ms: Math.round(cpuUsage.user / 1000),
                system_ms: Math.round(cpuUsage.system / 1000)
            },
            uptime: Math.round(process.uptime())
        };
    }
    
    getSystemCpuUsage() {
        const cpus = os.cpus();
        let totalIdle = 0;
        let totalTick = 0;
        
        cpus.forEach(cpu => {
            for (const type in cpu.times) {
                totalTick += cpu.times[type];
            }
            totalIdle += cpu.times.idle;
        });
        
        return Math.round(100 - (totalIdle / totalTick) * 100);
    }
    
    checkPerformanceIssues(systemMetrics, processMetrics) {
        const issues = [];
        
        // Memory usage check
        if (processMetrics.memory.heap_used_mb > this.performanceTargets.memory_usage_mb) {
            issues.push({
                type: 'high_memory_usage',
                severity: 'warning',
                message: `Process memory usage (${processMetrics.memory.heap_used_mb}MB) exceeds target (${this.performanceTargets.memory_usage_mb}MB)`,
                recommendation: 'Consider triggering garbage collection or reducing memory usage'
            });
        }
        
        // System memory check
        if (systemMetrics.memory.used_percent > 90) {
            issues.push({
                type: 'high_system_memory',
                severity: 'critical',
                message: `System memory usage at ${systemMetrics.memory.used_percent}%`,
                recommendation: 'Close unnecessary applications or restart system'
            });
        }
        
        // CPU usage check
        if (processMetrics.cpu.usage_percent > this.performanceTargets.cpu_usage_percent) {
            issues.push({
                type: 'high_cpu_usage',
                severity: 'warning',
                message: `Process CPU usage (${processMetrics.cpu.usage_percent}%) exceeds target (${this.performanceTargets.cpu_usage_percent}%)`,
                recommendation: 'Check for CPU-intensive operations or reduce processing load'
            });
        }
        
        // Voice processing performance check
        if (this.metrics.voice_commands.average_duration > this.performanceTargets.voice_processing_ms) {
            issues.push({
                type: 'slow_voice_processing',
                severity: 'warning',
                message: `Average voice processing time (${this.metrics.voice_commands.average_duration}ms) exceeds target (${this.performanceTargets.voice_processing_ms}ms)`,
                recommendation: 'Optimize voice processing pipeline or check system resources'
            });
        }
        
        // Log new issues
        for (const issue of issues) {
            const existingIssue = this.metrics.performance_issues.find(i => 
                i.type === issue.type && i.severity === issue.severity
            );
            
            if (!existingIssue) {
                this.logger.warn(`Performance issue detected: ${issue.message}`, {
                    performance_issue: true,
                    type: issue.type,
                    severity: issue.severity,
                    recommendation: issue.recommendation
                });
                
                this.metrics.performance_issues.push({
                    ...issue,
                    timestamp: Date.now(),
                    count: 1
                });
            } else {
                existingIssue.count++;
                existingIssue.timestamp = Date.now();
            }
        }
        
        // Clean up old issues (older than 1 hour)
        const oneHourAgo = Date.now() - (60 * 60 * 1000);
        this.metrics.performance_issues = this.metrics.performance_issues.filter(
            issue => issue.timestamp > oneHourAgo
        );
    }
    
    async logDetailedMetrics(systemMetrics, processMetrics) {
        const uptimeHours = Math.round(processMetrics.uptime / 3600 * 100) / 100;
        
        await this.logger.info('Performance metrics summary', {
            performance_summary: true,
            uptime_hours: uptimeHours,
            system: systemMetrics,
            process: processMetrics,
            voice_commands: {
                total: this.metrics.voice_commands.total,
                success_rate: this.metrics.voice_commands.total > 0 ? 
                    Math.round((this.metrics.voice_commands.successful / this.metrics.voice_commands.total) * 100) : 0,
                average_duration_ms: this.metrics.voice_commands.average_duration
            },
            api_requests: {
                total: this.metrics.api_requests.total,
                success_rate: this.metrics.api_requests.total > 0 ? 
                    Math.round((this.metrics.api_requests.successful / this.metrics.api_requests.total) * 100) : 0,
                average_response_time_ms: this.metrics.api_requests.average_response_time
            },
            performance_issues: this.metrics.performance_issues.length
        });
    }
    
    recordVoiceCommand(duration, success = true) {
        this.metrics.voice_commands.total++;
        if (success) {
            this.metrics.voice_commands.successful++;
        } else {
            this.metrics.voice_commands.failed++;
        }
        
        this.metrics.voice_commands.durations.push(duration);
        if (this.metrics.voice_commands.durations.length > 100) {
            this.metrics.voice_commands.durations.shift();
        }
        
        // Calculate average duration
        this.metrics.voice_commands.average_duration = Math.round(
            this.metrics.voice_commands.durations.reduce((a, b) => a + b, 0) / 
            this.metrics.voice_commands.durations.length
        );
    }
    
    recordAPIRequest(responseTime, success = true) {
        this.metrics.api_requests.total++;
        if (success) {
            this.metrics.api_requests.successful++;
        } else {
            this.metrics.api_requests.failed++;
        }
        
        this.metrics.api_requests.response_times.push(responseTime);
        if (this.metrics.api_requests.response_times.length > 100) {
            this.metrics.api_requests.response_times.shift();
        }
        
        // Calculate average response time
        this.metrics.api_requests.average_response_time = Math.round(
            this.metrics.api_requests.response_times.reduce((a, b) => a + b, 0) / 
            this.metrics.api_requests.response_times.length
        );
    }
    
    triggerGarbageCollection() {
        if (global.gc) {
            const beforeMem = process.memoryUsage().heapUsed;
            global.gc();
            const afterMem = process.memoryUsage().heapUsed;
            const freed = Math.round((beforeMem - afterMem) / (1024**2));
            
            this.metrics.system_resources.last_gc = Date.now();
            
            this.logger.info('Garbage collection triggered', {
                memory_freed_mb: freed,
                heap_before_mb: Math.round(beforeMem / (1024**2)),
                heap_after_mb: Math.round(afterMem / (1024**2))
            });
            
            return freed;
        }
        return 0;
    }
    
    getPerformanceReport() {
        const systemMetrics = this.getSystemMetrics();
        const processMetrics = this.getProcessMetrics();
        
        return {
            timestamp: new Date().toISOString(),
            uptime_hours: Math.round(processMetrics.uptime / 3600 * 100) / 100,
            system: systemMetrics,
            process: processMetrics,
            metrics: this.metrics,
            performance_targets: this.performanceTargets,
            meets_targets: {
                memory: processMetrics.memory.heap_used_mb <= this.performanceTargets.memory_usage_mb,
                cpu: processMetrics.cpu.usage_percent <= this.performanceTargets.cpu_usage_percent,
                voice_processing: this.metrics.voice_commands.average_duration <= this.performanceTargets.voice_processing_ms,
                api_response: this.metrics.api_requests.average_response_time <= this.performanceTargets.response_time_ms
            }
        };
    }
    
    getOptimizationRecommendations() {
        const report = this.getPerformanceReport();
        const recommendations = [];
        
        if (!report.meets_targets.memory) {
            recommendations.push({
                category: 'memory',
                priority: 'high',
                issue: `Memory usage (${report.process.memory.heap_used_mb}MB) exceeds target`,
                actions: [
                    'Trigger garbage collection more frequently',
                    'Reduce model cache size',
                    'Implement memory cleanup after voice commands',
                    'Consider restarting the service periodically'
                ]
            });
        }
        
        if (!report.meets_targets.cpu) {
            recommendations.push({
                category: 'cpu',
                priority: 'medium',
                issue: `CPU usage (${report.process.cpu.usage_percent}%) exceeds target`,
                actions: [
                    'Reduce concurrent processing',
                    'Optimize model inference settings',
                    'Implement request queuing',
                    'Check for CPU-intensive background tasks'
                ]
            });
        }
        
        if (!report.meets_targets.voice_processing) {
            recommendations.push({
                category: 'voice_processing',
                priority: 'high',
                issue: `Voice processing time (${report.metrics.voice_commands.average_duration}ms) exceeds target`,
                actions: [
                    'Optimize Whisper model settings',
                    'Reduce audio preprocessing',
                    'Implement audio chunking',
                    'Check Python service performance'
                ]
            });
        }
        
        if (report.system.memory.used_percent > 85) {
            recommendations.push({
                category: 'system',
                priority: 'critical',
                issue: `System memory usage at ${report.system.memory.used_percent}%`,
                actions: [
                    'Close unnecessary applications',
                    'Restart the system',
                    'Upgrade system RAM',
                    'Reduce AVA memory limits'
                ]
            });
        }
        
        return recommendations;
    }
}

module.exports = PerformanceMonitor;