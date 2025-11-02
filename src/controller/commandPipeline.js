/**
 * AVA Voice Assistant - Main Command Processing Pipeline
 * Integrates all components for end-to-end voice command processing
 * Optimized for 8GB systems with memory monitoring and cleanup
 */

const EventEmitter = require('events');
const APIClient = require('./apiClient');
const ActionController = require('./actionController');
const config = require('../../config/default.json');

class CommandPipeline extends EventEmitter {
    constructor(dashboard) {
        super();
        
        this.apiClient = new APIClient();
        this.actionController = new ActionController();
        this.dashboard = dashboard;
        
        // Pipeline state
        this.isProcessing = false;
        this.currentCommand = null;
        this.processingStartTime = null;
        
        // Performance monitoring
        this.commandStats = {
            totalCommands: 0,
            successfulCommands: 0,
            failedCommands: 0,
            averageProcessingTime: 0,
            lastProcessingTime: 0
        };
        
        // Memory monitoring
        this.memoryThreshold = config.system.max_memory_usage_mb * config.system.memory_warning_threshold;
        this.memoryCleanupThreshold = config.system.max_memory_usage_mb * 0.9;
        
        // Processing timeout (5 seconds as per requirements)
        this.processingTimeout = 5000;
        
        console.log('CommandPipeline initialized');
    }

    /**
     * Main voice command processing pipeline
     * Integrates audio capture, transcription, intent parsing, and action execution
     */
    async processVoiceCommand(audioData) {
        if (this.isProcessing) {
            throw new Error('Another command is currently being processed');
        }

        this.isProcessing = true;
        this.processingStartTime = Date.now();
        const commandId = this.generateCommandId();
        
        // Initialize command tracking
        this.currentCommand = {
            id: commandId,
            startTime: this.processingStartTime,
            status: 'starting',
            transcription: null,
            intent: null,
            response: null,
            audioResponse: null,
            error: null
        };

        try {
            // Emit pipeline start event
            this.emit('pipeline:start', { commandId, timestamp: new Date() });
            this.broadcastStatus('listening', 'Processing voice command...');

            // Check memory before processing
            await this.checkMemoryUsage();

            // Step 1: Audio transcription
            const transcription = await this.transcribeAudio(audioData);
            this.currentCommand.transcription = transcription;
            this.currentCommand.status = 'transcribed';

            // Step 2: Intent parsing
            const intent = await this.parseIntent(transcription);
            this.currentCommand.intent = intent;
            this.currentCommand.status = 'intent_parsed';

            // Step 3: Action execution
            const actionResult = await this.executeAction(intent);
            this.currentCommand.response = actionResult;
            this.currentCommand.status = 'action_executed';

            // Step 4: Voice confirmation
            const confirmationText = this.generateConfirmationText(intent, actionResult);
            const audioResponse = await this.synthesizeConfirmation(confirmationText);
            this.currentCommand.audioResponse = audioResponse;
            this.currentCommand.status = 'completed';

            // Calculate processing time
            const processingTime = Date.now() - this.processingStartTime;
            this.updateStats(true, processingTime);

            // Check if processing time meets requirement (5 seconds)
            if (processingTime > this.processingTimeout) {
                console.warn(`Processing time exceeded target: ${processingTime}ms > ${this.processingTimeout}ms`);
            }

            // Emit success event
            this.emit('pipeline:success', {
                commandId,
                transcription,
                intent,
                response: actionResult,
                audioResponse,
                processingTime
            });

            // Broadcast completion to dashboard
            this.broadcastCommandLog({
                timestamp: new Date(this.processingStartTime),
                command: transcription,
                intent: intent.type,
                status: 'completed',
                response: confirmationText,
                execution_time: processingTime
            });

            // Cleanup after successful processing
            await this.performCleanup();

            return {
                success: true,
                commandId,
                transcription,
                intent,
                response: actionResult,
                audioResponse,
                processingTime,
                confirmationText
            };

        } catch (error) {
            return await this.handlePipelineError(error, commandId);
        } finally {
            this.isProcessing = false;
            this.currentCommand = null;
        }
    }

    /**
     * Step 1: Transcribe audio using Whisper
     */
    async transcribeAudio(audioData) {
        try {
            this.broadcastStatus('processing', 'Transcribing audio...');
            console.log('Starting audio transcription...');

            const transcription = await this.apiClient.transcribeAudio(audioData);
            
            if (!transcription || transcription.trim().length === 0) {
                throw new Error('No speech detected in audio');
            }

            console.log(`Transcription completed: "${transcription}"`);
            return transcription.trim();

        } catch (error) {
            console.error('Audio transcription failed:', error);
            throw new Error(`Speech recognition failed: ${error.message}`);
        }
    }

    /**
     * Step 2: Parse intent from transcription
     */
    async parseIntent(transcription) {
        try {
            this.broadcastStatus('processing', 'Understanding your request...');
            console.log('Parsing intent from transcription...');

            const intentResult = await this.apiClient.parseIntent(transcription);
            
            const intent = {
                type: intentResult.intent_type || intentResult.type,
                confidence: intentResult.confidence || 0.8,
                parameters: intentResult.parameters || {},
                raw_text: transcription
            };

            console.log(`Intent parsed: ${intent.type} (confidence: ${intent.confidence})`);
            return intent;

        } catch (error) {
            console.error('Intent parsing failed:', error);
            throw new Error(`Failed to understand your request: ${error.message}`);
        }
    }

    /**
     * Step 3: Execute action based on intent
     */
    async executeAction(intent) {
        try {
            this.broadcastStatus('executing', 'Executing your command...');
            console.log(`Executing action for intent: ${intent.type}`);

            let result;

            switch (intent.type) {
                case 'app_launch':
                    result = await this.executeAppLaunch(intent);
                    break;

                case 'web_search':
                    result = await this.executeWebSearch(intent);
                    break;

                case 'email_draft':
                    result = await this.executeEmailDraft(intent);
                    break;

                case 'calendar_event':
                    result = await this.executeCalendarEvent(intent);
                    break;

                case 'unknown':
                default:
                    result = await this.executeUnknownIntent(intent);
                    break;
            }

            console.log(`Action executed successfully: ${intent.type}`);
            return result;

        } catch (error) {
            console.error('Action execution failed:', error);
            throw new Error(`Failed to execute command: ${error.message}`);
        }
    }

    /**
     * Execute application launch
     */
    async executeAppLaunch(intent) {
        const appName = intent.parameters.app;
        if (!appName) {
            throw new Error('No application name specified');
        }

        const result = await this.actionController.openApplication(appName);
        return {
            action: 'app_launch',
            app_name: appName,
            success: result.success,
            message: result.message || `Opened ${appName}`
        };
    }

    /**
     * Execute web search
     */
    async executeWebSearch(intent) {
        const engine = intent.parameters.engine || 'google';
        const query = intent.parameters.query;
        
        if (!query) {
            throw new Error('No search query specified');
        }

        const result = await this.actionController.performWebSearch(engine, query);
        return {
            action: 'web_search',
            engine: engine,
            query: query,
            success: result.success,
            message: result.message || `Searched ${engine} for "${query}"`
        };
    }

    /**
     * Execute email drafting
     */
    async executeEmailDraft(intent) {
        const recipient = intent.parameters.recipient;
        const context = intent.parameters.context || '';

        if (!recipient) {
            throw new Error('No email recipient specified');
        }

        const result = await this.apiClient.draftEmail(recipient, context);
        return {
            action: 'email_draft',
            recipient: recipient,
            context: context,
            success: result.success,
            message: result.message || `Drafted email to ${recipient}`,
            draft: result.draft
        };
    }

    /**
     * Execute calendar event creation
     */
    async executeCalendarEvent(intent) {
        const title = intent.parameters.title;
        const date = intent.parameters.date;
        const time = intent.parameters.time;

        if (!title || !date || !time) {
            throw new Error('Missing event details (title, date, or time)');
        }

        const result = await this.apiClient.scheduleEvent(title, date, time);
        return {
            action: 'calendar_event',
            title: title,
            date: date,
            time: time,
            success: result.success,
            message: result.message || `Scheduled "${title}" on ${date} at ${time}`,
            event: result.event
        };
    }

    /**
     * Handle unknown or unclear intents
     */
    async executeUnknownIntent(intent) {
        // Generate a helpful response using LLM
        const response = await this.apiClient.generateResponse(intent.raw_text);
        
        return {
            action: 'unknown',
            success: false,
            message: response.response_text || "I'm not sure how to help with that. Could you please rephrase your request?",
            suggestion: "Try commands like 'open Notion', 'search Google for weather', or 'draft email to someone@example.com'"
        };
    }

    /**
     * Step 4: Generate voice confirmation
     */
    generateConfirmationText(intent, actionResult) {
        if (!actionResult.success) {
            return `Sorry, I couldn't complete that request. ${actionResult.message || 'Please try again.'}`;
        }

        switch (intent.type) {
            case 'app_launch':
                return `Opening ${intent.parameters.app}`;
            
            case 'web_search':
                return `Searching ${intent.parameters.engine} for ${intent.parameters.query}`;
            
            case 'email_draft':
                return `I've drafted an email to ${intent.parameters.recipient}`;
            
            case 'calendar_event':
                return `I've scheduled ${intent.parameters.title} on ${intent.parameters.date} at ${intent.parameters.time}`;
            
            default:
                return actionResult.message || 'Command completed';
        }
    }

    /**
     * Synthesize voice confirmation
     */
    async synthesizeConfirmation(text) {
        try {
            console.log(`Generating voice confirmation: "${text}"`);
            const audioData = await this.apiClient.synthesizeSpeech(text);
            return audioData;
        } catch (error) {
            console.warn('Voice synthesis failed, continuing without audio confirmation:', error);
            return null;
        }
    }

    /**
     * Handle pipeline errors with spoken error messages
     */
    async handlePipelineError(error, commandId) {
        const processingTime = Date.now() - this.processingStartTime;
        this.updateStats(false, processingTime);

        console.error('Command pipeline error:', error);

        // Generate error message
        const errorMessage = this.generateErrorMessage(error);
        
        // Try to provide voice feedback for the error
        let audioResponse = null;
        try {
            audioResponse = await this.apiClient.synthesizeSpeech(errorMessage);
        } catch (synthError) {
            console.warn('Error message synthesis failed:', synthError);
        }

        // Update command state
        if (this.currentCommand) {
            this.currentCommand.status = 'error';
            this.currentCommand.error = error.message;
        }

        // Emit error event
        this.emit('pipeline:error', {
            commandId,
            error: error.message,
            processingTime
        });

        // Broadcast error to dashboard
        this.broadcastCommandLog({
            timestamp: new Date(this.processingStartTime),
            command: this.currentCommand?.transcription || 'Unknown',
            intent: 'error',
            status: 'error',
            response: errorMessage,
            execution_time: processingTime
        });

        return {
            success: false,
            commandId,
            error: error.message,
            errorMessage,
            audioResponse,
            processingTime
        };
    }

    /**
     * Generate user-friendly error messages
     */
    generateErrorMessage(error) {
        const message = error.message.toLowerCase();

        if (message.includes('speech') || message.includes('transcrib')) {
            return "I couldn't understand what you said. Please try speaking more clearly.";
        }
        
        if (message.includes('intent') || message.includes('understand')) {
            return "I'm not sure what you want me to do. Could you please rephrase your request?";
        }
        
        if (message.includes('application') || message.includes('app')) {
            return "I couldn't find or open that application. Please check if it's installed.";
        }
        
        if (message.includes('search') || message.includes('browser')) {
            return "I had trouble performing that search. Please check your internet connection.";
        }
        
        if (message.includes('email')) {
            return "I couldn't process that email request. Please check your email configuration.";
        }
        
        if (message.includes('calendar')) {
            return "I couldn't schedule that event. Please check the date and time format.";
        }
        
        if (message.includes('memory') || message.includes('resource')) {
            return "I'm running low on memory. Let me clean up and try again.";
        }
        
        if (message.includes('timeout')) {
            return "That request took too long to process. Please try again.";
        }

        return "I encountered an error processing your request. Please try again.";
    }

    /**
     * Check memory usage and trigger cleanup if needed
     */
    async checkMemoryUsage() {
        const memUsage = process.memoryUsage();
        const memUsageMB = memUsage.heapUsed / 1024 / 1024;

        if (memUsageMB > this.memoryCleanupThreshold) {
            console.warn(`High memory usage detected: ${memUsageMB.toFixed(2)}MB, triggering cleanup...`);
            await this.performMemoryCleanup();
        } else if (memUsageMB > this.memoryThreshold) {
            console.warn(`Memory usage warning: ${memUsageMB.toFixed(2)}MB`);
        }
    }

    /**
     * Perform memory cleanup
     */
    async performMemoryCleanup() {
        try {
            console.log('Performing memory cleanup...');

            // Force garbage collection if available
            if (global.gc) {
                global.gc();
            }

            // Cleanup API client resources
            if (this.apiClient.cleanup) {
                await this.apiClient.cleanup();
            }

            // Cleanup action controller resources
            if (this.actionController.cleanup) {
                await this.actionController.cleanup();
            }

            const memUsage = process.memoryUsage();
            const memUsageMB = memUsage.heapUsed / 1024 / 1024;
            
            console.log(`Memory cleanup completed. Current usage: ${memUsageMB.toFixed(2)}MB`);

            // Notify dashboard of cleanup
            if (this.dashboard) {
                this.dashboard.triggerMemoryCleanup();
            }

        } catch (error) {
            console.error('Memory cleanup failed:', error);
        }
    }

    /**
     * Perform automatic cleanup after command processing
     */
    async performCleanup() {
        // Check if cleanup is needed based on memory usage
        const memUsage = process.memoryUsage();
        const memUsageMB = memUsage.heapUsed / 1024 / 1024;

        if (memUsageMB > this.memoryThreshold) {
            await this.performMemoryCleanup();
        }
    }

    /**
     * Update processing statistics
     */
    updateStats(success, processingTime) {
        this.commandStats.totalCommands++;
        this.commandStats.lastProcessingTime = processingTime;

        if (success) {
            this.commandStats.successfulCommands++;
        } else {
            this.commandStats.failedCommands++;
        }

        // Update rolling average
        const totalTime = this.commandStats.averageProcessingTime * (this.commandStats.totalCommands - 1) + processingTime;
        this.commandStats.averageProcessingTime = Math.round(totalTime / this.commandStats.totalCommands);
    }

    /**
     * Broadcast status updates to dashboard
     */
    broadcastStatus(status, message) {
        if (this.dashboard) {
            this.dashboard.broadcastToAll({
                type: 'processing_status',
                data: {
                    status: status,
                    message: message,
                    timestamp: new Date().toISOString()
                }
            });
        }
    }

    /**
     * Broadcast command log to dashboard
     */
    broadcastCommandLog(logEntry) {
        if (this.dashboard) {
            this.dashboard.broadcastCommandLog(logEntry);
        }
    }

    /**
     * Generate unique command ID
     */
    generateCommandId() {
        return `cmd_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
    }

    /**
     * Get pipeline statistics
     */
    getStats() {
        return {
            ...this.commandStats,
            isProcessing: this.isProcessing,
            currentCommand: this.currentCommand ? {
                id: this.currentCommand.id,
                status: this.currentCommand.status,
                startTime: this.currentCommand.startTime
            } : null,
            memoryUsage: process.memoryUsage(),
            uptime: process.uptime()
        };
    }

    /**
     * Check if pipeline meets performance requirements
     */
    meetsPerformanceRequirements() {
        return {
            averageProcessingTime: this.commandStats.averageProcessingTime,
            meetsTimeRequirement: this.commandStats.averageProcessingTime <= this.processingTimeout,
            successRate: this.commandStats.totalCommands > 0 
                ? (this.commandStats.successfulCommands / this.commandStats.totalCommands) * 100 
                : 0,
            totalCommands: this.commandStats.totalCommands
        };
    }

    /**
     * Cleanup pipeline resources
     */
    async cleanup() {
        try {
            console.log('Cleaning up CommandPipeline...');

            // Cleanup API client
            if (this.apiClient && this.apiClient.cleanup) {
                await this.apiClient.cleanup();
            }

            // Cleanup action controller
            if (this.actionController && this.actionController.cleanup) {
                await this.actionController.cleanup();
            }

            // Remove all event listeners
            this.removeAllListeners();

            console.log('CommandPipeline cleanup completed');

        } catch (error) {
            console.error('CommandPipeline cleanup failed:', error);
        }
    }
}

module.exports = CommandPipeline;