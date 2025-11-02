/**
 * Comprehensive logging system for AVA Voice Assistant
 * Provides structured logging with multiple outputs and log levels
 */

const fs = require('fs').promises;
const path = require('path');
const util = require('util');

class AVALogger {
    constructor(options = {}) {
        this.logLevel = options.logLevel || process.env.LOG_LEVEL || 'info';
        this.logDir = options.logDir || path.join(__dirname, '../../logs');
        this.maxFileSize = options.maxFileSize || 10 * 1024 * 1024; // 10MB
        this.maxFiles = options.maxFiles || 3;
        this.enableConsole = options.enableConsole !== false;
        this.enableFile = options.enableFile !== false;
        this.component = options.component || 'AVA';
        
        this.levels = {
            error: 0,
            warn: 1,
            info: 2,
            debug: 3,
            trace: 4
        };
        
        this.colors = {
            error: '\x1b[31m', // Red
            warn: '\x1b[33m',  // Yellow
            info: '\x1b[36m',  // Cyan
            debug: '\x1b[35m', // Magenta
            trace: '\x1b[37m', // White
            reset: '\x1b[0m'
        };
        
        this.init();
    }
    
    async init() {
        try {
            await fs.mkdir(this.logDir, { recursive: true });
        } catch (error) {
            console.error('Failed to create log directory:', error);
        }
    }
    
    shouldLog(level) {
        return this.levels[level] <= this.levels[this.logLevel];
    }
    
    formatMessage(level, message, meta = {}) {
        const timestamp = new Date().toISOString();
        const pid = process.pid;
        const memory = Math.round(process.memoryUsage().heapUsed / 1024 / 1024);
        
        const logEntry = {
            timestamp,
            level: level.toUpperCase(),
            component: this.component,
            pid,
            memory_mb: memory,
            message: typeof message === 'object' ? util.inspect(message, { depth: 3 }) : message,
            ...meta
        };
        
        return logEntry;
    }
    
    formatConsoleMessage(logEntry) {
        const color = this.colors[logEntry.level.toLowerCase()] || '';
        const reset = this.colors.reset;
        
        return `${color}[${logEntry.timestamp}] ${logEntry.level} [${logEntry.component}:${logEntry.pid}] ${logEntry.message}${reset}`;
    }
    
    formatFileMessage(logEntry) {
        return JSON.stringify(logEntry);
    }
    
    async writeToFile(level, logEntry) {
        if (!this.enableFile) return;
        
        try {
            const logFile = path.join(this.logDir, `ava-${level}.log`);
            const logLine = this.formatFileMessage(logEntry) + '\n';
            
            // Check file size and rotate if necessary
            try {
                const stats = await fs.stat(logFile);
                if (stats.size > this.maxFileSize) {
                    await this.rotateLogFile(logFile);
                }
            } catch (error) {
                // File doesn't exist yet, which is fine
            }
            
            await fs.appendFile(logFile, logLine);
        } catch (error) {
            console.error('Failed to write to log file:', error);
        }
    }
    
    async rotateLogFile(logFile) {
        try {
            for (let i = this.maxFiles - 1; i > 0; i--) {
                const oldFile = `${logFile}.${i}`;
                const newFile = `${logFile}.${i + 1}`;
                
                try {
                    await fs.rename(oldFile, newFile);
                } catch (error) {
                    // File might not exist, continue
                }
            }
            
            await fs.rename(logFile, `${logFile}.1`);
        } catch (error) {
            console.error('Failed to rotate log file:', error);
        }
    }
    
    async log(level, message, meta = {}) {
        if (!this.shouldLog(level)) return;
        
        const logEntry = this.formatMessage(level, message, meta);
        
        // Console output
        if (this.enableConsole) {
            console.log(this.formatConsoleMessage(logEntry));
        }
        
        // File output
        await this.writeToFile(level, logEntry);
        
        // Also write to main log file
        if (level !== 'trace') {
            await this.writeToFile('main', logEntry);
        }
    }
    
    error(message, meta = {}) {
        return this.log('error', message, { ...meta, stack: new Error().stack });
    }
    
    warn(message, meta = {}) {
        return this.log('warn', message, meta);
    }
    
    info(message, meta = {}) {
        return this.log('info', message, meta);
    }
    
    debug(message, meta = {}) {
        return this.log('debug', message, meta);
    }
    
    trace(message, meta = {}) {
        return this.log('trace', message, meta);
    }
    
    // Performance logging
    async logPerformance(operation, duration, meta = {}) {
        await this.log('info', `Performance: ${operation} completed in ${duration}ms`, {
            ...meta,
            performance: true,
            operation,
            duration_ms: duration
        });
    }
    
    // System resource logging
    async logSystemResources(meta = {}) {
        const memUsage = process.memoryUsage();
        const cpuUsage = process.cpuUsage();
        
        await this.log('debug', 'System Resources', {
            ...meta,
            system: true,
            memory: {
                heap_used_mb: Math.round(memUsage.heapUsed / 1024 / 1024),
                heap_total_mb: Math.round(memUsage.heapTotal / 1024 / 1024),
                external_mb: Math.round(memUsage.external / 1024 / 1024)
            },
            cpu: {
                user_microseconds: cpuUsage.user,
                system_microseconds: cpuUsage.system
            },
            uptime_seconds: Math.round(process.uptime())
        });
    }
    
    // Voice command logging
    async logVoiceCommand(commandId, phase, data = {}) {
        await this.log('info', `Voice Command [${commandId}] ${phase}`, {
            ...data,
            voice_command: true,
            command_id: commandId,
            phase
        });
    }
    
    // API request logging
    async logAPIRequest(method, url, statusCode, duration, meta = {}) {
        const level = statusCode >= 400 ? 'warn' : 'info';
        await this.log(level, `${method} ${url} ${statusCode} ${duration}ms`, {
            ...meta,
            api_request: true,
            method,
            url,
            status_code: statusCode,
            duration_ms: duration
        });
    }
    
    // Service status logging
    async logServiceStatus(service, status, meta = {}) {
        const level = status === 'error' ? 'error' : 'info';
        await this.log(level, `Service ${service}: ${status}`, {
            ...meta,
            service_status: true,
            service,
            status
        });
    }
    
    // Create child logger for specific component
    child(component, additionalMeta = {}) {
        return new AVALogger({
            logLevel: this.logLevel,
            logDir: this.logDir,
            maxFileSize: this.maxFileSize,
            maxFiles: this.maxFiles,
            enableConsole: this.enableConsole,
            enableFile: this.enableFile,
            component: `${this.component}:${component}`,
            ...additionalMeta
        });
    }
    
    // Cleanup old log files
    async cleanup() {
        try {
            const files = await fs.readdir(this.logDir);
            const logFiles = files.filter(file => file.startsWith('ava-') && file.endsWith('.log'));
            
            for (const file of logFiles) {
                const filePath = path.join(this.logDir, file);
                const stats = await fs.stat(filePath);
                const ageInDays = (Date.now() - stats.mtime.getTime()) / (1000 * 60 * 60 * 24);
                
                if (ageInDays > 7) { // Delete logs older than 7 days
                    await fs.unlink(filePath);
                    console.log(`Cleaned up old log file: ${file}`);
                }
            }
        } catch (error) {
            console.error('Failed to cleanup log files:', error);
        }
    }
}

// Create default logger instance
const logger = new AVALogger({
    component: 'AVA-Main'
});

// Export both the class and default instance
module.exports = {
    AVALogger,
    logger
};