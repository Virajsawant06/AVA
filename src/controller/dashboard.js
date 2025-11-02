/**
 * AVA Voice Assistant - Web Dashboard Server
 * WebSocket handling for real-time updates and system monitoring
 */

const WebSocket = require('ws');
const http = require('http');
const path = require('path');
const fs = require('fs');
const config = require('../../config/default.json');

class Dashboard {
    constructor() {
        this.server = null;
        this.wss = null;
        this.clients = new Set();
        this.commandHistory = [];
        this.systemStatus = {
            node_controller: 'starting',
            python_service: 'unknown',
            memory_usage: {},
            uptime: 0,
            last_updated: new Date().toISOString()
        };
        
        this.maxLogEntries = config.dashboard.max_log_entries;
        this.updateInterval = config.dashboard.update_interval;
        this.statusUpdateTimer = null;
    }

    /**
     * Start the WebSocket server for dashboard communication
     */
    async start() {
        return new Promise((resolve, reject) => {
            try {
                // Create HTTP server for WebSocket upgrade
                this.server = http.createServer();
                
                // Create WebSocket server
                this.wss = new WebSocket.Server({ 
                    server: this.server,
                    path: '/ws'
                });
                
                this.setupWebSocketHandlers();
                
                const port = config.dashboard.websocket_port;
                this.server.listen(port, () => {
                    console.log(`Dashboard WebSocket server running on ws://localhost:${port}/ws`);
                    this.startPeriodicUpdates();
                    resolve();
                });
                
                this.server.on('error', (error) => {
                    console.error('Dashboard server error:', error);
                    reject(error);
                });
                
            } catch (error) {
                console.error('Failed to start dashboard server:', error);
                reject(error);
            }
        });
    }

    /**
     * Setup WebSocket connection handlers
     */
    setupWebSocketHandlers() {
        this.wss.on('connection', (ws, request) => {
            console.log('Dashboard client connected from:', request.socket.remoteAddress);
            
            // Add client to active connections
            this.clients.add(ws);
            
            // Send initial data to new client
            this.sendToClient(ws, {
                type: 'initial_data',
                data: {
                    system_status: this.systemStatus,
                    command_history: this.commandHistory.slice(-20), // Last 20 commands
                    timestamp: new Date().toISOString()
                }
            });
            
            // Handle client messages
            ws.on('message', (message) => {
                try {
                    const data = JSON.parse(message.toString());
                    this.handleClientMessage(ws, data);
                } catch (error) {
                    console.error('Invalid WebSocket message:', error);
                    this.sendToClient(ws, {
                        type: 'error',
                        message: 'Invalid message format'
                    });
                }
            });
            
            // Handle client disconnect
            ws.on('close', (code, reason) => {
                console.log('Dashboard client disconnected:', code, reason.toString());
                this.clients.delete(ws);
            });
            
            // Handle client errors
            ws.on('error', (error) => {
                console.error('WebSocket client error:', error);
                this.clients.delete(ws);
            });
            
            // Send ping to keep connection alive
            const pingInterval = setInterval(() => {
                if (ws.readyState === WebSocket.OPEN) {
                    ws.ping();
                } else {
                    clearInterval(pingInterval);
                }
            }, 30000); // Ping every 30 seconds
        });
        
        this.wss.on('error', (error) => {
            console.error('WebSocket server error:', error);
        });
    }

    /**
     * Handle messages from dashboard clients
     */
    handleClientMessage(ws, data) {
        switch (data.type) {
            case 'get_status':
                this.sendToClient(ws, {
                    type: 'system_status',
                    data: this.systemStatus
                });
                break;
                
            case 'get_history':
                const limit = data.limit || 50;
                this.sendToClient(ws, {
                    type: 'command_history',
                    data: this.commandHistory.slice(-limit)
                });
                break;
                
            case 'clear_history':
                this.commandHistory = [];
                this.broadcastToAll({
                    type: 'history_cleared',
                    timestamp: new Date().toISOString()
                });
                break;
                
            case 'request_memory_cleanup':
                this.triggerMemoryCleanup();
                break;
                
            default:
                console.warn('Unknown message type:', data.type);
                this.sendToClient(ws, {
                    type: 'error',
                    message: `Unknown message type: ${data.type}`
                });
        }
    }

    /**
     * Send message to specific client
     */
    sendToClient(ws, message) {
        if (ws.readyState === WebSocket.OPEN) {
            try {
                ws.send(JSON.stringify(message));
            } catch (error) {
                console.error('Failed to send message to client:', error);
            }
        }
    }

    /**
     * Broadcast message to all connected clients
     */
    broadcastToAll(message) {
        const messageStr = JSON.stringify(message);
        
        this.clients.forEach(ws => {
            if (ws.readyState === WebSocket.OPEN) {
                try {
                    ws.send(messageStr);
                } catch (error) {
                    console.error('Failed to broadcast to client:', error);
                    this.clients.delete(ws);
                }
            } else {
                this.clients.delete(ws);
            }
        });
    }

    /**
     * Broadcast command log entry to all clients
     */
    broadcastCommandLog(logEntry) {
        // Add to history
        this.commandHistory.push({
            id: this.generateId(),
            timestamp: logEntry.timestamp || new Date(),
            command: logEntry.command,
            intent: logEntry.intent,
            status: logEntry.status,
            response: logEntry.response,
            execution_time: logEntry.execution_time || 0
        });
        
        // Limit history size
        if (this.commandHistory.length > this.maxLogEntries) {
            this.commandHistory = this.commandHistory.slice(-this.maxLogEntries);
        }
        
        // Broadcast to all clients
        this.broadcastToAll({
            type: 'command_log',
            data: this.commandHistory[this.commandHistory.length - 1]
        });
    }

    /**
     * Broadcast system status to all clients
     */
    broadcastSystemStatus(status) {
        this.systemStatus = {
            ...status,
            last_updated: new Date().toISOString()
        };
        
        this.broadcastToAll({
            type: 'system_status',
            data: this.systemStatus
        });
    }

    /**
     * Start periodic status updates
     */
    startPeriodicUpdates() {
        this.statusUpdateTimer = setInterval(() => {
            // Update memory usage
            const memUsage = process.memoryUsage();
            const memUsageMB = {
                heapUsed: Math.round(memUsage.heapUsed / 1024 / 1024),
                heapTotal: Math.round(memUsage.heapTotal / 1024 / 1024),
                external: Math.round(memUsage.external / 1024 / 1024),
                rss: Math.round(memUsage.rss / 1024 / 1024)
            };
            
            this.systemStatus.memory_usage = memUsageMB;
            this.systemStatus.uptime = Math.round(process.uptime());
            this.systemStatus.connected_clients = this.clients.size;
            
            // Check memory warning threshold
            if (memUsageMB.heapUsed > config.system.max_memory_usage_mb * config.system.memory_warning_threshold) {
                this.broadcastToAll({
                    type: 'memory_warning',
                    data: {
                        current_usage: memUsageMB.heapUsed,
                        threshold: config.system.max_memory_usage_mb * config.system.memory_warning_threshold,
                        timestamp: new Date().toISOString()
                    }
                });
            }
            
            // Broadcast updated status
            this.broadcastToAll({
                type: 'system_status_update',
                data: this.systemStatus
            });
            
        }, this.updateInterval);
    }

    /**
     * Trigger memory cleanup and notify clients
     */
    triggerMemoryCleanup() {
        console.log('Triggering memory cleanup...');
        
        // Force garbage collection if available
        if (global.gc) {
            global.gc();
        }
        
        // Clear old command history
        if (this.commandHistory.length > this.maxLogEntries / 2) {
            this.commandHistory = this.commandHistory.slice(-Math.floor(this.maxLogEntries / 2));
        }
        
        const memUsage = process.memoryUsage();
        const memUsageMB = Math.round(memUsage.heapUsed / 1024 / 1024);
        
        this.broadcastToAll({
            type: 'memory_cleanup',
            data: {
                memory_after_cleanup: memUsageMB,
                timestamp: new Date().toISOString()
            }
        });
        
        console.log(`Memory cleanup completed. Current usage: ${memUsageMB}MB`);
    }

    /**
     * Generate unique ID for log entries
     */
    generateId() {
        return Date.now().toString(36) + Math.random().toString(36).substr(2);
    }

    /**
     * Get dashboard statistics
     */
    getStats() {
        return {
            connected_clients: this.clients.size,
            command_history_count: this.commandHistory.length,
            uptime: process.uptime(),
            memory_usage: process.memoryUsage(),
            last_updated: new Date().toISOString()
        };
    }

    /**
     * Export command history for analysis
     */
    exportHistory() {
        return {
            export_timestamp: new Date().toISOString(),
            total_commands: this.commandHistory.length,
            commands: this.commandHistory
        };
    }

    /**
     * Close dashboard server and cleanup resources
     */
    async close() {
        return new Promise((resolve) => {
            console.log('Closing dashboard server...');
            
            // Clear periodic updates
            if (this.statusUpdateTimer) {
                clearInterval(this.statusUpdateTimer);
            }
            
            // Close all WebSocket connections
            this.clients.forEach(ws => {
                if (ws.readyState === WebSocket.OPEN) {
                    ws.close(1000, 'Server shutting down');
                }
            });
            this.clients.clear();
            
            // Close WebSocket server
            if (this.wss) {
                this.wss.close(() => {
                    console.log('WebSocket server closed');
                });
            }
            
            // Close HTTP server
            if (this.server) {
                this.server.close(() => {
                    console.log('Dashboard HTTP server closed');
                    resolve();
                });
            } else {
                resolve();
            }
        });
    }
}

module.exports = Dashboard;