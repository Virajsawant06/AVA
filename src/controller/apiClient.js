/**
 * AVA Voice Assistant - FastAPI Communication Client
 * Handles all communication with Python FastAPI server with retry logic and error handling
 */

const axios = require('axios');
const config = require('../../config/default.json');

class APIClient {
    constructor() {
        this.baseURL = config.fastapi.url;
        this.timeout = config.fastapi.timeout;
        this.maxRetries = config.fastapi.retries;
        
        // Create axios instance with default configuration
        this.client = axios.create({
            baseURL: this.baseURL,
            timeout: this.timeout,
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        // Add request interceptor for logging
        this.client.interceptors.request.use(
            (config) => {
                console.log(`API Request: ${config.method?.toUpperCase()} ${config.url}`);
                return config;
            },
            (error) => {
                console.error('API Request Error:', error);
                return Promise.reject(error);
            }
        );
        
        // Add response interceptor for error handling
        this.client.interceptors.response.use(
            (response) => {
                console.log(`API Response: ${response.status} ${response.config.url}`);
                return response;
            },
            (error) => {
                console.error('API Response Error:', error.response?.status, error.message);
                return Promise.reject(error);
            }
        );
    }

    /**
     * Generic retry wrapper for API calls
     */
    async withRetry(operation, retries = this.maxRetries) {
        let lastError;
        
        for (let attempt = 1; attempt <= retries; attempt++) {
            try {
                return await operation();
            } catch (error) {
                lastError = error;
                
                // Don't retry on client errors (4xx)
                if (error.response && error.response.status >= 400 && error.response.status < 500) {
                    throw error;
                }
                
                if (attempt < retries) {
                    const delay = Math.min(1000 * Math.pow(2, attempt - 1), 5000); // Exponential backoff, max 5s
                    console.log(`API call failed (attempt ${attempt}/${retries}), retrying in ${delay}ms...`);
                    await this.sleep(delay);
                } else {
                    console.error(`API call failed after ${retries} attempts`);
                }
            }
        }
        
        throw lastError;
    }

    /**
     * Sleep utility for retry delays
     */
    sleep(ms) {
        return new Promise(resolve => setTimeout(resolve, ms));
    }

    /**
     * Check if FastAPI service is healthy
     */
    async checkHealth() {
        try {
            const response = await this.client.get('/health');
            return {
                success: true,
                status: response.data,
                timestamp: new Date().toISOString()
            };
        } catch (error) {
            return {
                success: false,
                error: error.message,
                timestamp: new Date().toISOString()
            };
        }
    }

    /**
     * Wait for FastAPI service to become available
     */
    async waitForService(maxWaitTime = 30000) {
        const startTime = Date.now();
        const checkInterval = 1000;
        
        console.log('Waiting for Python FastAPI service to become available...');
        
        while (Date.now() - startTime < maxWaitTime) {
            try {
                const health = await this.checkHealth();
                if (health.success) {
                    console.log('Python FastAPI service is ready');
                    return true;
                }
            } catch (error) {
                // Service not ready yet, continue waiting
            }
            
            await this.sleep(checkInterval);
        }
        
        throw new Error(`FastAPI service did not become available within ${maxWaitTime}ms`);
    }

    /**
     * Transcribe audio using Whisper
     */
    async transcribeAudio(audioData) {
        return await this.withRetry(async () => {
            const response = await this.client.post('/api/voice/transcribe', {
                audio_data: audioData
            });
            
            if (!response.data.success) {
                throw new Error(response.data.error || 'Transcription failed');
            }
            
            return response.data.transcription;
        });
    }

    /**
     * Synthesize speech using Piper TTS
     */
    async synthesizeSpeech(text) {
        return await this.withRetry(async () => {
            const response = await this.client.post('/api/voice/synthesize', {
                text: text
            });
            
            if (!response.data.success) {
                throw new Error(response.data.error || 'Speech synthesis failed');
            }
            
            return response.data.audio_data;
        });
    }

    /**
     * Parse intent from transcribed text using LLM
     */
    async parseIntent(text) {
        return await this.withRetry(async () => {
            const response = await this.client.post('/api/llm/process-intent', {
                text: text
            });
            
            if (!response.data.success) {
                throw new Error(response.data.error || 'Intent parsing failed');
            }
            
            return response.data.intent;
        });
    }

    /**
     * Generate response using LLM
     */
    async generateResponse(text, context = {}) {
        return await this.withRetry(async () => {
            const response = await this.client.post('/api/llm/generate-response', {
                text: text,
                context: context
            });
            
            if (!response.data.success) {
                throw new Error(response.data.error || 'Response generation failed');
            }
            
            return response.data.response;
        });
    }

    /**
     * Draft email using LLM
     */
    async draftEmail(recipient, context) {
        return await this.withRetry(async () => {
            const response = await this.client.post('/api/email/draft', {
                recipient: recipient,
                context: context
            });
            
            if (!response.data.success) {
                throw new Error(response.data.error || 'Email drafting failed');
            }
            
            return response.data;
        });
    }

    /**
     * Send email
     */
    async sendEmail(emailDraft) {
        return await this.withRetry(async () => {
            const response = await this.client.post('/api/email/send', emailDraft);
            
            if (!response.data.success) {
                throw new Error(response.data.error || 'Email sending failed');
            }
            
            return response.data;
        });
    }

    /**
     * Schedule calendar event
     */
    async scheduleEvent(title, date, time, duration = 60) {
        return await this.withRetry(async () => {
            const response = await this.client.post('/api/calendar/create-event', {
                title: title,
                date: date,
                time: time,
                duration: duration
            });
            
            if (!response.data.success) {
                throw new Error(response.data.error || 'Event scheduling failed');
            }
            
            return response.data;
        });
    }

    /**
     * Get calendar events
     */
    async getCalendarEvents(startDate, endDate) {
        return await this.withRetry(async () => {
            const params = {};
            if (startDate) params.start_date = startDate;
            if (endDate) params.end_date = endDate;
            
            const response = await this.client.get('/api/calendar/events', { params });
            
            if (!response.data.success) {
                throw new Error(response.data.error || 'Failed to retrieve calendar events');
            }
            
            return response.data.events;
        });
    }

    /**
     * Get system status from Python service
     */
    async getSystemStatus() {
        return await this.withRetry(async () => {
            const response = await this.client.get('/api/system/status');
            
            if (!response.data.success) {
                throw new Error(response.data.error || 'Failed to get system status');
            }
            
            return response.data.status;
        });
    }

    /**
     * Process voice command end-to-end
     */
    async processVoiceCommand(audioData) {
        try {
            console.log('Processing voice command...');
            const startTime = Date.now();
            
            // Step 1: Transcribe audio
            console.log('Transcribing audio...');
            const transcription = await this.transcribeAudio(audioData);
            console.log('Transcription:', transcription);
            
            // Step 2: Parse intent
            console.log('Parsing intent...');
            const intent = await this.parseIntent(transcription);
            console.log('Intent:', intent);
            
            // Step 3: Generate appropriate response
            let response;
            switch (intent.type) {
                case 'email_draft':
                    response = await this.draftEmail(intent.parameters.recipient, intent.parameters.context);
                    break;
                case 'calendar_event':
                    response = await this.scheduleEvent(
                        intent.parameters.title,
                        intent.parameters.date,
                        intent.parameters.time
                    );
                    break;
                default:
                    response = await this.generateResponse(transcription, { intent });
            }
            
            const processingTime = Date.now() - startTime;
            console.log(`Voice command processed in ${processingTime}ms`);
            
            return {
                success: true,
                transcription,
                intent,
                response,
                processing_time: processingTime
            };
            
        } catch (error) {
            console.error('Voice command processing failed:', error);
            throw new Error(`Voice command processing failed: ${error.message}`);
        }
    }

    /**
     * Batch process multiple requests (for future optimization)
     */
    async batchProcess(requests) {
        return await this.withRetry(async () => {
            const response = await this.client.post('/api/batch', {
                requests: requests
            });
            
            if (!response.data.success) {
                throw new Error(response.data.error || 'Batch processing failed');
            }
            
            return response.data.results;
        });
    }

    /**
     * Get service metrics and performance data
     */
    async getMetrics() {
        try {
            const response = await this.client.get('/api/metrics');
            return response.data;
        } catch (error) {
            console.warn('Failed to get metrics:', error.message);
            return null;
        }
    }

    /**
     * Cleanup resources and close connections
     */
    async cleanup() {
        // Cancel any pending requests
        if (this.client.defaults.cancelToken) {
            this.client.defaults.cancelToken.cancel('APIClient cleanup');
        }
        
        console.log('APIClient cleanup completed');
    }
}

module.exports = APIClient;