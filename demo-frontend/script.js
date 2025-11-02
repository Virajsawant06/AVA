// AVA Voice Assistant Demo - Enhanced Interactive Frontend
class AVADemo {
    constructor() {
        this.currentAgent = null;
        this.isRecording = false;
        this.isConversationActive = false;
        this.selectedPlugins = [];
        this.agents = {
            general: {
                name: 'General Chat',
                desc: 'General conversation and assistance',
                icon: 'fas fa-comments',
                gradient: 'linear-gradient(135deg, #6366f1, #8b5cf6)'
            },
            coding: {
                name: 'Coding Agent',
                desc: 'Programming assistance and code review',
                icon: 'fas fa-code',
                gradient: 'linear-gradient(135deg, #10b981, #059669)'
            },
            email: {
                name: 'Email Agent',
                desc: 'Draft, compose and send emails',
                icon: 'fas fa-envelope',
                gradient: 'linear-gradient(135deg, #ef4444, #dc2626)'
            },
            web: {
                name: 'Web Search',
                desc: 'Search web and browse content',
                icon: 'fas fa-search',
                gradient: 'linear-gradient(135deg, #3b82f6, #2563eb)'
            },
            os: {
                name: 'OS Agent',
                desc: 'System commands and file operations',
                icon: 'fas fa-terminal',
                gradient: 'linear-gradient(135deg, #8b5cf6, #7c3aed)'
            },
            shopping: {
                name: 'Shopping Agent',
                desc: 'Find and compare products online',
                icon: 'fas fa-shopping-cart',
                gradient: 'linear-gradient(135deg, #ec4899, #db2777)'
            }
        };

        this.mockInterviewConversation = [
            {
                sender: 'user',
                message: 'Hey Ava can you take a mock interview of me for the job role of AI Fullstack Developer',
                delay: 2000
            },
            {
                sender: 'agent',
                message: 'Absolutely let\'s simulate this like a real interview I\'ll assess your technical depth and ability to integrate AI into fullstack systems Ready?',
                delay: 3000
            },
            {
                sender: 'user',
                message: 'Yeah let\'s go',
                delay: 1500
            },
            {
                sender: 'agent',
                message: 'Alright first up tell me a bit about your background and why you\'re going for an AI Fullstack Developer role',
                delay: 3000
            },
            {
                sender: 'user',
                message: 'So I\'ve got a CS background and I\'m solid with React Node and Python Lately I\'ve been mixing that with AI stuff like LLMs and chat pipelines I want to go full AI fullstack cause I like building things end to end and making AI actually useful',
                delay: 4500
            },
            {
                sender: 'agent',
                message: 'Nice what\'s your go-to stack for an AI integrated web app frontend to backend to deployment',
                delay: 3000
            },
            {
                sender: 'user',
                message: 'Frontend I use React with Tailwind or Next if I need SSR Backend is FastAPI or Express with LangChain or LlamaIndex for model logic For model serving Ollama or vLLM locally or OpenAI API for quick tests Postgres for data Redis for cache Chroma for vectors Docker for deploy sometimes Render for quick demos',
                delay: 5500
            },
            {
                sender: 'agent',
                message: 'Say you\'re building a voice assistant that uses an LLM for convo How would you stream responses to the UI in real time like ChatGPT does',
                delay: 3500
            },
            {
                sender: 'user',
                message: 'I\'d use WebSockets or SSE Backend streams tokens as they come frontend updates live In Python I\'d use async generators Keep it non-blocking so UI stays smooth',
                delay: 3500
            },
            {
                sender: 'agent',
                message: 'Cool now how would you fine-tune or adapt a local model like LLaMA 3 without making it heavy',
                delay: 3000
            },
            {
                sender: 'user',
                message: 'Use LoRA or QLoRA Train adapter layers only on domain data Then quantize it to 4 or 8 bit If it\'s just behavior tuning I\'d go with RAG instead of full fine-tune',
                delay: 3500
            },
            {
                sender: 'agent',
                message: 'Alright backend time your AI model\'s local but STT and TTS are API based How do you avoid latency',
                delay: 3000
            },
            {
                sender: 'user',
                message: 'Run tasks async Use queues like Celery Stream outputs instead of waiting for full response Cache common stuff Keep the heavy models warm',
                delay: 3000
            },
            {
                sender: 'agent',
                message: 'Good now in production how do you log user data safely',
                delay: 2500
            },
            {
                sender: 'user',
                message: 'Anonymize everything No personal data Hash user IDs Encrypt logs Filter sensitive info before saving',
                delay: 3000
            },
            {
                sender: 'agent',
                message: 'You need a real-time dashboard for logs and sentiment What frontend and charts you using',
                delay: 3000
            },
            {
                sender: 'user',
                message: 'Next.js with Tailwind and shadcn Recharts for visuals Use WebSockets to live update Push analytics to a backend API instead of running it all in the browser',
                delay: 3500
            },
            {
                sender: 'agent',
                message: 'Let\'s say your fine-tuned model starts acting weird What\'s your debug plan',
                delay: 2500
            },
            {
                sender: 'user',
                message: 'First I\'d compare base vs tuned outputs Check the dataset maybe it\'s messy or unbalanced If bad rollback adapters retrain cleaner Sometimes LoRA overfits so I\'d tweak learning rate Also check prompts and context they break often',
                delay: 4000
            },
            {
                sender: 'agent',
                message: 'Last one Your boss says "We need a local AI voice assistant on Windows in 3 days" How do you plan it',
                delay: 3000
            },
            {
                sender: 'user',
                message: 'Day 1 voice I/O with Whisper and Coqui TTS Day 2 hook Ollama with LLaMA 3 mini and command routing for local scripts Day 3 wrap it in Electron or Streamlit GUI Goal is a smooth demo with at least 2 working commands like open Chrome or play music',
                delay: 4500
            },
            {
                sender: 'agent',
                message: 'Nice that wraps it up You sound confident and grounded your answers are practical and clean Want me to drop a feedback summary next',
                delay: 3000
            }
        ];

        this.init();
    }

    init() {
        this.setupEventListeners();
        this.updateCreateButton();
    }

    setupEventListeners() {
        // Modal form validation and interactions
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape') {
                this.closeAgentModal();
            }
        });

        // Close modal on overlay click
        document.getElementById('agent-modal').addEventListener('click', (e) => {
            if (e.target.classList.contains('modal-overlay')) {
                this.closeAgentModal();
            }
        });
    }

    // Voice Conversation Methods
    async startVoiceConversation() {
        if (this.isConversationActive) return;

        this.isConversationActive = true;
        const micButton = document.getElementById('mic-button');
        const micIcon = document.getElementById('mic-icon');
        const wakeWord = document.getElementById('wake-word');

        // Update UI
        micButton.classList.add('listening');
        micIcon.className = 'fas fa-stop';
        wakeWord.textContent = 'Listening...';

        // Check current agent and start appropriate conversation
        if (this.agents['mock-interview'] && this.currentAgent === 'mock-interview') {
            await this.startMockInterview();
        } else if (this.agents['assignment-checker'] && this.currentAgent === 'assignment-checker') {
            await this.startAssignmentChecker();
        } else if (this.currentAgent === 'email') {
            await this.startEmailConversation();
        } else if (this.currentAgent === 'calendar') {
            await this.startCalendarConversation();
        } else {
            // Default conversation
            await this.startDefaultConversation();
        }
    }

    async startMockInterview() {
        await this.updateTranscriptSentenceBysentence('Starting Mock Interview...', 'agent');
        await this.delay(1500);
        
        // Play the full mock interview conversation
        for (const turn of this.mockInterviewConversation) {
            await this.delay(turn.delay);
            
            if (turn.sender === 'agent') {
                this.startSpeakingAnimation();
            }
            
            // Display message sentence by sentence
            await this.updateTranscriptSentenceBysentence(`${turn.sender === 'user' ? 'User' : 'AVA'}: ${turn.message}`, turn.sender);
            
            if (turn.sender === 'agent') {
                await this.delay(500); // Brief pause after speaking
                this.stopSpeakingAnimation();
            }
        }
        
        // End conversation
        await this.delay(2000);
        this.endConversation();
    }

    async startEmailConversation() {
        this.updateTranscript('Email Agent activated. What would you like to do?', 'agent');
        await this.delay(2000);

        // Simulate user voice command
        this.updateTranscript('User: Draft an email to Viraj about the project deadline', 'user');
        await this.delay(2000);

        this.startSpeakingAnimation();
        this.updateTranscript('AVA: I\'ll help you draft an email to Viraj about the project deadline. Let me compose that for you.', 'agent');
        await this.delay(3000);
        this.stopSpeakingAnimation();

        // Execute actual email functionality
        await this.handleEmailAction({
            recipient: 'Viraj',
            context: 'project deadline discussion and timeline update'
        });

        await this.delay(2000);
        this.endConversation();
    }

    async startCalendarConversation() {
        this.updateTranscript('Calendar Agent activated. How can I help with scheduling?', 'agent');
        await this.delay(2000);

        // Simulate user voice command
        this.updateTranscript('User: Schedule a team meeting for tomorrow at 10 AM', 'user');
        await this.delay(2000);

        this.startSpeakingAnimation();
        this.updateTranscript('AVA: I\'ll schedule a team meeting for tomorrow at 10 AM. Let me set that up and send invitations.', 'agent');
        await this.delay(3000);
        this.stopSpeakingAnimation();

        // Execute actual calendar functionality
        await this.handleMeetingAction({
            title: 'Team Meeting',
            attendees: ['krishnandugurey64@gmail.com', 'sharmabhavya0905@gmail.com', 'virajsawant129@gmail.com'],
            context: 'weekly team sync and project updates'
        });

        await this.delay(2000);
        this.endConversation();
    }

    async startDefaultConversation() {
        const conversations = [
            {
                user: "Hey AVA!",
                agent: "Hey there! How can I help you today?",
                action: null
            },
            {
                user: "Can you draft an email to Krishna about the project update?",
                agent: "I'll help you draft that email. Let me compose a professional message for Krishna about the project update.",
                action: "email",
                data: { recipient: "krishnandu", context: "project update" }
            },
            {
                user: "Schedule a meeting with the team for tomorrow",
                agent: "I'll help you schedule a meeting with the team. Let me set that up for tomorrow.",
                action: "meeting",
                data: { title: "Team Meeting", attendees: ["team@company.com"], context: "team meeting" }
            },
            {
                user: "Send an email to Bhavya about the quarterly report",
                agent: "I'll draft and send an email to Bhavya about the quarterly report right away.",
                action: "email",
                data: { recipient: "bhavya", context: "quarterly report" }
            }
        ];

        const conversation = conversations[Math.floor(Math.random() * conversations.length)];

        // User speaks
        this.updateTranscript(`User: ${conversation.user}`, 'user');
        await this.delay(2000);

        // AVA responds
        this.startSpeakingAnimation();
        this.updateTranscript(`AVA: ${conversation.agent}`, 'agent');
        await this.delay(3000);
        this.stopSpeakingAnimation();

        // Execute action if present
        if (conversation.action) {
            await this.delay(1000);
            await this.executeAction(conversation.action, conversation.data);
        }

        await this.delay(1000);
        this.endConversation();
    }

    async executeAction(action, data) {
        try {
            if (action === 'email') {
                await this.handleEmailAction(data);
            } else if (action === 'meeting') {
                await this.handleMeetingAction(data);
            }
        } catch (error) {
            console.error('Action execution failed:', error);
            this.updateTranscript('Sorry, I encountered an error processing that request.', 'agent');
        }
    }

    async handleEmailAction(data) {
        this.updateTranscript('🔍 Resolving contact...', 'agent');
        await this.delay(1000);

        try {
            // Resolve contact name to email
            let recipientEmail = data.recipient;
            if (!data.recipient.includes('@')) {
                const contactResponse = await fetch(`http://localhost:8003/api/contacts/resolve/${data.recipient}`);
                const contactResult = await contactResponse.json();
                
                if (contactResult.success) {
                    recipientEmail = contactResult.contact.email;
                    this.updateTranscript(`✅ Found contact: ${contactResult.contact.name} (${recipientEmail})`, 'agent');
                } else {
                    this.updateTranscript(`❌ Contact '${data.recipient}' not found. Please provide email address.`, 'agent');
                    return;
                }
            }

            await this.delay(1500);
            this.updateTranscript('✍️ Drafting email...', 'agent');

            // Draft email
            const draftResponse = await fetch('http://localhost:8003/api/email/draft', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    recipient: recipientEmail,
                    context: data.context,
                    template_type: 'general'
                })
            });

            const draftResult = await draftResponse.json();
            
            if (draftResult.success) {
                await this.delay(2000);
                this.updateTranscript(`📧 Email drafted successfully!`, 'agent');
                await this.delay(1000);
                this.updateTranscript(`Subject: ${draftResult.draft.subject}`, 'agent');
                await this.delay(2000);
                this.updateTranscript('📤 Sending email...', 'agent');

                // Send email
                const sendResponse = await fetch('http://localhost:8003/api/email/send', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        recipient: draftResult.draft.recipient,
                        subject: draftResult.draft.subject,
                        body: draftResult.draft.body,
                        context: data.context
                    })
                });

                const sendResult = await sendResponse.json();
                
                if (sendResult.success) {
                    await this.delay(2000);
                    this.updateTranscript('✅ Email sent successfully!', 'agent');
                } else {
                    this.updateTranscript(`❌ Failed to send email: ${sendResult.message}`, 'agent');
                }
            } else {
                this.updateTranscript('❌ Failed to draft email. Please try again.', 'agent');
            }

        } catch (error) {
            console.error('Email action failed:', error);
            this.updateTranscript('❌ Email service unavailable. Please check backend connection.', 'agent');
        }
    }

    async handleMeetingAction(data) {
        this.updateTranscript('📅 Scheduling meeting...', 'agent');
        await this.delay(1000);

        try {
            // Get tomorrow's date
            const tomorrow = new Date();
            tomorrow.setDate(tomorrow.getDate() + 1);
            const dateStr = tomorrow.toISOString().split('T')[0];

            const meetingData = {
                title: data.title || 'Team Meeting',
                attendees: data.attendees || ['team@company.com'],
                date: dateStr,
                time: '10:00',
                duration: 60,
                description: `Meeting scheduled via AVA voice assistant regarding ${data.context}`
            };

            const response = await fetch('http://localhost:8003/api/calendar/schedule', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(meetingData)
            });

            const result = await response.json();
            
            if (result.success) {
                await this.delay(2000);
                this.updateTranscript(`✅ Meeting scheduled for ${result.event.date} at ${result.event.time}`, 'agent');
                await this.delay(1500);
                this.updateTranscript(`📧 Invitations sent to ${result.event.attendees.length} attendee(s)`, 'agent');
            } else {
                this.updateTranscript('❌ Failed to schedule meeting. Please try again.', 'agent');
            }

        } catch (error) {
            console.error('Meeting action failed:', error);
            this.updateTranscript('❌ Calendar service unavailable. Please check backend connection.', 'agent');
        }
    }

    startSpeakingAnimation() {
        const micButton = document.getElementById('mic-button');
        micButton.classList.remove('listening');
        micButton.classList.add('speaking');
    }

    stopSpeakingAnimation() {
        const micButton = document.getElementById('mic-button');
        micButton.classList.remove('speaking');
        micButton.classList.add('listening');
    }

    endConversation() {
        this.isConversationActive = false;
        const micButton = document.getElementById('mic-button');
        const micIcon = document.getElementById('mic-icon');
        const wakeWord = document.getElementById('wake-word');

        // Reset UI
        micButton.classList.remove('listening', 'speaking');
        micIcon.className = 'fas fa-microphone';
        wakeWord.textContent = 'Say "Hey AVA!" to start';

        // Reset transcript after a delay
        setTimeout(() => {
            this.updateTranscript('Click the microphone to begin', 'empty');
        }, 3000);
    }

    updateTranscript(text, type = 'user') {
        const transcript = document.getElementById('transcript-text');
        
        // Add fade out effect
        transcript.style.opacity = '0';
        
        setTimeout(() => {
            transcript.textContent = text;
            transcript.className = `transcript-text ${type}`;
            transcript.style.opacity = '1';
        }, 150);
    }

    async updateTranscriptSentenceBysentence(text, type = 'user') {
        const transcript = document.getElementById('transcript-text');
        transcript.className = `transcript-text ${type}`;
        transcript.style.opacity = '1';
        
        // Split text into sentences (split by periods, exclamation marks, question marks)
        const sentences = text.split(/(?<=[.!?])\s+/).filter(s => s.trim().length > 0);
        
        transcript.textContent = '';
        
        for (let i = 0; i < sentences.length; i++) {
            const sentence = sentences[i];
            
            // Add sentence word by word
            const words = sentence.split(' ');
            for (let j = 0; j < words.length; j++) {
                const word = words[j];
                
                // Add word to transcript
                if (transcript.textContent) {
                    transcript.textContent += ' ' + word;
                } else {
                    transcript.textContent = word;
                }
                
                // Delay between words (faster for user, slower for agent)
                const wordDelay = type === 'user' ? 100 : 150;
                await this.delay(wordDelay);
            }
            
            // Pause between sentences
            if (i < sentences.length - 1) {
                await this.delay(300);
            }
        }
    }

    // Agent Management Methods
    selectAgent(agentId) {
        // Update active state in sidebar
        document.querySelectorAll('.agent-item').forEach(item => {
            item.classList.remove('active');
        });
        event.target.closest('.agent-item').classList.add('active');

        this.currentAgent = agentId;
        const agent = this.agents[agentId];

        // Show agent info in transcript
        this.updateTranscript(`Selected ${agent.name} - ${agent.desc}`, 'agent');

        setTimeout(() => {
            if (agentId === 'email') {
                this.updateTranscript('Say "Draft email to [name]" or "Send email about [topic]"', 'empty');
            } else if (agentId === 'calendar') {
                this.updateTranscript('Say "Schedule meeting" or "Book appointment"', 'empty');
            } else {
                this.updateTranscript('Click the microphone to begin', 'empty');
            }
        }, 2000);
    }

    // Modal Methods
    addNewAgent() {
        this.openAgentModal();
    }

    openAgentModal() {
        const modal = document.getElementById('agent-modal');
        modal.classList.add('active');
        document.body.style.overflow = 'hidden';

        // Reset selections
        this.selectedPlugins = [];
        document.querySelectorAll('.plugin-item').forEach(item => {
            item.classList.remove('selected');
            const download = item.querySelector('.plugin-download');
            download.innerHTML = '<i class="fas fa-download"></i> Add Agent';
        });

        this.updateCreateButton();
    }

    closeAgentModal() {
        const modal = document.getElementById('agent-modal');
        modal.classList.remove('active');
        document.body.style.overflow = 'auto';
    }

    selectPlugin(pluginId) {
        const pluginElement = event.target.closest('.plugin-item');

        if (pluginElement.classList.contains('selected')) {
            pluginElement.classList.remove('selected');
            this.selectedPlugins = this.selectedPlugins.filter(id => id !== pluginId);

            const download = pluginElement.querySelector('.plugin-download');
            download.innerHTML = '<i class="fas fa-download"></i> Add Agent';
        } else {
            pluginElement.classList.add('selected');
            if (!this.selectedPlugins.includes(pluginId)) {
                this.selectedPlugins.push(pluginId);
            }

            const download = pluginElement.querySelector('.plugin-download');
            download.innerHTML = '<i class="fas fa-check"></i> Selected';
        }

        this.updateCreateButton();
    }

    updateCreateButton() {
        const createBtn = document.getElementById('create-agent-btn');
        const hasSelectedPlugins = this.selectedPlugins.length > 0;

        createBtn.disabled = !hasSelectedPlugins;

        if (hasSelectedPlugins) {
            createBtn.textContent = `Add ${this.selectedPlugins.length} Agent${this.selectedPlugins.length > 1 ? 's' : ''}`;
        } else {
            createBtn.textContent = 'Add Selected Agents';
        }
    }

    createAgent() {
        if (this.selectedPlugins.length === 0) {
            return;
        }

        const pluginAgents = {
            'mock-interview': {
                name: 'Mock Interview',
                desc: 'AI interview practice sessions',
                icon: 'fas fa-user-tie',
                gradient: 'linear-gradient(135deg, #f59e0b, #d97706)'
            },
            'data-analyst': {
                name: 'Data Analyst',
                desc: 'Data analysis and visualization expert',
                icon: 'fas fa-chart-bar',
                gradient: 'linear-gradient(135deg, #06b6d4, #0891b2)'
            },
            'calculator': {
                name: 'Math Assistant',
                desc: 'Mathematical calculations and problem solving',
                icon: 'fas fa-calculator',
                gradient: 'linear-gradient(135deg, #10b981, #059669)'
            },
            'web-browser': {
                name: 'Web Research',
                desc: 'Web browsing and research assistant',
                icon: 'fas fa-globe',
                gradient: 'linear-gradient(135deg, #3b82f6, #2563eb)'
            },
            'file-manager': {
                name: 'File Manager',
                desc: 'File and folder operations',
                icon: 'fas fa-folder',
                gradient: 'linear-gradient(135deg, #8b5cf6, #7c3aed)'
            },
            'music-player': {
                name: 'Music Player',
                desc: 'Play and manage music',
                icon: 'fas fa-music',
                gradient: 'linear-gradient(135deg, #ec4899, #db2777)'
            },
            'assignment-checker': {
                name: 'Assignment Checker',
                desc: 'AI-powered assignment grading and feedback',
                icon: 'fas fa-clipboard-check',
                gradient: 'linear-gradient(135deg, #f59e0b, #d97706)'
            },
            'assignment-checker': {
                name: 'Assignment Checker',
                desc: 'AI-powered assignment grading and feedback',
                icon: 'fas fa-clipboard-check',
                gradient: 'linear-gradient(135deg, #f59e0b, #d97706)'
            }
        };

        let addedAgents = [];

        this.selectedPlugins.forEach(pluginId => {
            if (pluginAgents[pluginId]) {
                const agent = pluginAgents[pluginId];

                // Add to agents list
                this.agents[pluginId] = agent;

                // Add to sidebar
                this.addAgentToSidebar(pluginId, agent);

                addedAgents.push(agent.name);
            }
        });

        // Close modal
        this.closeAgentModal();

        // Show success message
        if (addedAgents.length > 0) {
            this.updateTranscript(`✅ Added ${addedAgents.join(', ')} to your agents!`, 'agent');

            setTimeout(() => {
                this.updateTranscript('Click the microphone to begin', 'empty');
            }, 3000);
        }
    }

    addAgentToSidebar(agentId, agent) {
        // Find the appropriate section
        let targetSection;
        if (['mock-interview', 'data-analyst'].includes(agentId)) {
            targetSection = document.querySelector('.agent-list'); // Chat Agents section
        } else {
            targetSection = document.querySelectorAll('.agent-list')[1]; // Task Agents section
        }

        const agentItem = document.createElement('div');
        agentItem.className = 'agent-item animate__animated animate__slideInLeft';
        agentItem.onclick = () => this.selectAgent(agentId);

        agentItem.innerHTML = `
            <div class="agent-icon" style="background: ${agent.gradient};">
                <i class="${agent.icon}"></i>
            </div>
            <div class="agent-info">
                <div class="agent-name">${agent.name}</div>
                <div class="agent-desc">${agent.desc}</div>
            </div>
        `;

        targetSection.appendChild(agentItem);
    }

    // Assignment Checker Methods
    async startAssignmentChecker() {
        await this.updateTranscriptSentenceBysentence('Assignment Checker activated. Ready to grade your assignments with AI assistance.', 'agent');
        await this.delay(2000);

        // Simulate user voice command
        await this.updateTranscriptSentenceBysentence('User: I have 5 assignments to grade can you help me check them', 'user');
        await this.delay(2000);

        this.startSpeakingAnimation();
        await this.updateTranscriptSentenceBysentence('AVA: Absolutely! I can help you grade assignments quickly and provide detailed feedback. Let me open the assignment checker for you.', 'agent');
        this.stopSpeakingAnimation();

        await this.delay(1500);
        
        // Open assignment modal
        this.openAssignmentModal();
    }

    openAssignmentModal() {
        const modal = document.getElementById('assignment-modal');
        modal.classList.add('active');
        document.body.style.overflow = 'hidden';
        
        // Reset modal state
        this.resetAssignmentModal();
    }

    closeAssignmentModal() {
        const modal = document.getElementById('assignment-modal');
        modal.classList.remove('active');
        document.body.style.overflow = 'auto';
    }

    resetAssignmentModal() {
        // Reset all sections
        document.getElementById('uploaded-files').style.display = 'none';
        document.getElementById('processing-section').style.display = 'none';
        document.getElementById('results-section').style.display = 'none';
        
        // Reset file list
        document.getElementById('file-list').innerHTML = '';
        document.getElementById('file-input').value = '';
        
        // Reset button
        document.getElementById('process-btn').disabled = true;
        
        // Reset progress
        document.getElementById('progress-fill').style.width = '0%';
        
        this.uploadedFiles = [];
    }

    triggerFileUpload() {
        document.getElementById('file-input').click();
    }

    handleFileUpload(event) {
        const files = Array.from(event.target.files);
        this.uploadedFiles = this.uploadedFiles || [];
        
        files.forEach(file => {
            if (this.uploadedFiles.length < 10) {
                this.uploadedFiles.push(file);
            }
        });
        
        this.displayUploadedFiles();
        this.updateProcessButton();
    }

    displayUploadedFiles() {
        const fileList = document.getElementById('file-list');
        const uploadedFilesSection = document.getElementById('uploaded-files');
        
        if (this.uploadedFiles.length > 0) {
            uploadedFilesSection.style.display = 'block';
            
            fileList.innerHTML = '';
            this.uploadedFiles.forEach((file, index) => {
                const fileItem = document.createElement('div');
                fileItem.className = 'file-item';
                
                const fileSize = (file.size / 1024).toFixed(1) + ' KB';
                const fileIcon = this.getFileIcon(file.name);
                
                fileItem.innerHTML = `
                    <div class="file-info">
                        <i class="fas ${fileIcon} file-icon"></i>
                        <div>
                            <div class="file-name">${file.name}</div>
                            <div class="file-size">${fileSize}</div>
                        </div>
                    </div>
                    <button class="file-remove" onclick="ava.removeFile(${index})">
                        <i class="fas fa-times"></i>
                    </button>
                `;
                
                fileList.appendChild(fileItem);
            });
        } else {
            uploadedFilesSection.style.display = 'none';
        }
    }

    getFileIcon(filename) {
        const ext = filename.split('.').pop().toLowerCase();
        switch (ext) {
            case 'pdf': return 'fa-file-pdf';
            case 'doc':
            case 'docx': return 'fa-file-word';
            case 'txt': return 'fa-file-alt';
            default: return 'fa-file';
        }
    }

    removeFile(index) {
        this.uploadedFiles.splice(index, 1);
        this.displayUploadedFiles();
        this.updateProcessButton();
    }

    updateProcessButton() {
        const processBtn = document.getElementById('process-btn');
        processBtn.disabled = this.uploadedFiles.length === 0;
        
        if (this.uploadedFiles.length > 0) {
            processBtn.textContent = `Process ${this.uploadedFiles.length} Assignment${this.uploadedFiles.length > 1 ? 's' : ''}`;
        } else {
            processBtn.textContent = 'Process Assignments';
        }
    }

    async processAssignments() {
        if (this.uploadedFiles.length === 0) return;
        
        // Hide upload section, show processing
        document.getElementById('processing-section').style.display = 'block';
        document.getElementById('results-section').style.display = 'none';
        
        const fileCount = this.uploadedFiles.length;
        const estimatedTime = fileCount * 15; // 15 seconds per file
        
        document.getElementById('estimated-time').textContent = `Estimated time: ${estimatedTime} seconds`;
        
        // Simulate processing each file
        for (let i = 0; i < fileCount; i++) {
            const progress = ((i + 1) / fileCount) * 100;
            document.getElementById('progress-fill').style.width = `${progress}%`;
            document.getElementById('progress-text').textContent = `Processing ${i + 1} of ${fileCount} documents...`;
            
            // Simulate processing time
            await this.delay(2000 + Math.random() * 2000);
        }
        
        // Show results
        await this.delay(500);
        this.showGradingResults();
    }

    showGradingResults() {
        document.getElementById('processing-section').style.display = 'none';
        document.getElementById('results-section').style.display = 'block';
        
        const fileCount = this.uploadedFiles.length;
        const avgGrade = 'B+';
        
        // Summary
        document.getElementById('results-summary').innerHTML = `
            <h5 style="margin-bottom: 8px; color: #10b981;">✅ ${fileCount} assignments graded successfully!</h5>
            <p style="margin: 0; font-size: 14px;">Average grade: ${avgGrade} | Processing time: ${(fileCount * 2.5).toFixed(1)}s</p>
        `;
        
        // Individual results
        const resultsList = document.getElementById('results-list');
        resultsList.innerHTML = '';
        
        const grades = ['A', 'B+', 'B', 'A-', 'C+'];
        const feedbacks = [
            'Excellent work! Clear understanding of concepts with well-structured solutions.',
            'Good effort with minor areas for improvement in code optimization.',
            'Solid understanding demonstrated. Consider adding more detailed comments.',
            'Very good work! Algorithm implementation is efficient and clean.',
            'Adequate solution but could benefit from better error handling.'
        ];
        
        this.uploadedFiles.forEach((file, index) => {
            const grade = grades[index % grades.length];
            const feedback = feedbacks[index % feedbacks.length];
            const gradeClass = grade.startsWith('A') ? 'grade-a' : 
                              grade.startsWith('B') ? 'grade-b' : 
                              grade.startsWith('C') ? 'grade-c' : 'grade-d';
            
            const resultItem = document.createElement('div');
            resultItem.className = 'result-item';
            resultItem.innerHTML = `
                <div class="result-header">
                    <div class="result-filename">${file.name}</div>
                    <div class="result-grade ${gradeClass}">${grade}</div>
                </div>
                <div class="result-feedback">${feedback}</div>
            `;
            
            resultsList.appendChild(resultItem);
        });
        
        // Update modal buttons to show completion options
        this.updateModalButtonsAfterProcessing();
    }

    updateModalButtonsAfterProcessing() {
        const modalActions = document.querySelector('#assignment-modal .modal-actions');
        modalActions.innerHTML = `
            <button class="modal-btn secondary" onclick="ava.downloadResults()">
                <i class="fas fa-download"></i> Download Report
            </button>
            <button class="modal-btn primary" onclick="ava.finishAssignmentGrading()">
                <i class="fas fa-check"></i> Done
            </button>
        `;
    }

    downloadResults() {
        // Simulate downloading results
        const fileCount = this.uploadedFiles.length;
        const reportData = {
            timestamp: new Date().toISOString(),
            totalAssignments: fileCount,
            averageGrade: 'B+',
            assignments: this.uploadedFiles.map((file, index) => ({
                filename: file.name,
                grade: ['A', 'B+', 'B', 'A-', 'C+'][index % 5],
                feedback: [
                    'Excellent work! Clear understanding of concepts with well-structured solutions.',
                    'Good effort with minor areas for improvement in code optimization.',
                    'Solid understanding demonstrated. Consider adding more detailed comments.',
                    'Very good work! Algorithm implementation is efficient and clean.',
                    'Adequate solution but could benefit from better error handling.'
                ][index % 5]
            }))
        };
        
        const blob = new Blob([JSON.stringify(reportData, null, 2)], { type: 'application/json' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `assignment-grading-report-${Date.now()}.json`;
        a.click();
        URL.revokeObjectURL(url);
        
        // Show feedback
        this.updateTranscript('📄 Grading report downloaded successfully!', 'agent');
    }

    async finishAssignmentGrading() {
        // Close modal
        this.closeAssignmentModal();
        
        // Continue conversation
        await this.delay(500);
        
        this.startSpeakingAnimation();
        await this.updateTranscriptSentenceBysentence('AVA: Perfect! I\'ve successfully graded all your assignments. The results show good overall performance with detailed feedback for each student. Remember to review the AI suggestions before finalizing grades.', 'agent');
        this.stopSpeakingAnimation();
        
        await this.delay(2000);
        
        await this.updateTranscriptSentenceBysentence('User: Thanks AVA that was really helpful and saved me a lot of time', 'user');
        await this.delay(2000);
        
        this.startSpeakingAnimation();
        await this.updateTranscriptSentenceBysentence('AVA: You\'re welcome! I\'m glad I could help streamline your grading process. The AI analysis provides a good starting point, but your expertise ensures fair and accurate assessment. Is there anything else you need help with?', 'agent');
        this.stopSpeakingAnimation();
        
        await this.delay(2000);
        this.endConversation();
    }

    // Utility Methods
    delay(ms) {
        return new Promise(resolve => setTimeout(resolve, ms));
    }
}

// Global functions for HTML onclick handlers
function selectAgent(agentId) {
    ava.selectAgent(agentId);
}

function addNewAgent() {
    ava.addNewAgent();
}

function closeAgentModal() {
    ava.closeAgentModal();
}

function selectPlugin(pluginId) {
    ava.selectPlugin(pluginId);
}

function createAgent() {
    ava.createAgent();
}

function startVoiceConversation() {
    ava.startVoiceConversation();
}

// Assignment Checker global functions
function closeAssignmentModal() {
    ava.closeAssignmentModal();
}

function triggerFileUpload() {
    ava.triggerFileUpload();
}

function handleFileUpload(event) {
    ava.handleFileUpload(event);
}

function processAssignments() {
    ava.processAssignments();
}

function finishAssignmentGrading() {
    ava.finishAssignmentGrading();
}

function downloadResults() {
    ava.downloadResults();
}

// Initialize the app
const ava = new AVADemo();

// Add some demo functionality
document.addEventListener('DOMContentLoaded', () => {
    console.log('🤖 AVA Voice Assistant Demo Loaded');
    console.log('✨ Enhanced UI with animations and voice interface');
    console.log('🎤 Click the microphone to start voice conversation');
    console.log('🎭 Add Mock Interview agent to see the full conversation demo');
});