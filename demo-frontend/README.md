# AVA Voice Assistant - Complete Demo

A fully functional demonstration of the AVA Voice Assistant with real email and calendar integration.

## 🎯 Features

### 🎤 Voice Interface
- **Modern UI** with breathing animations and glassmorphism effects
- **Voice-first design** with large microphone button
- **Live transcription** showing user and AVA responses
- **Smooth animations** throughout the interface

### 🤖 Specialized Agents
- **Mock Interview Agent** - Complete AI interview simulation
- **Email Agent** - Real email drafting and sending
- **Calendar Agent** - Meeting scheduling with invitations
- **General Chat** - Default conversation handling

### 📧 Email Functionality (REAL)
- **Contact resolution** - "Send email to John" → resolves to john@company.com
- **AI-powered drafting** - Intelligent email composition
- **SMTP sending** - Actually sends emails via Gmail/SMTP
- **Template system** - Professional email templates
- **Error handling** - Graceful failure management

### 📅 Calendar Functionality (REAL)
- **Meeting scheduling** - Creates actual calendar events
- **Automatic invitations** - Sends meeting invites via email
- **Smart scheduling** - Handles date/time parsing
- **Attendee management** - Multiple participants support

## 🚀 Quick Start

### Option 1: Complete Demo (Recommended)
```bash
cd demo-frontend
python start-demo.py
```

This starts both backend API and frontend automatically.

### Option 2: Manual Setup
```bash
# Terminal 1: Start Backend API
cd demo-frontend
pip install -r requirements.txt
python backend.py

# Terminal 2: Start Frontend
cd demo-frontend
python server.py
```

### Option 3: Frontend Only (Limited functionality)
```bash
cd demo-frontend
python server.py
```

## 🎭 Demo Flow

### 1. **Initial Setup**
- Open http://localhost:8080
- See the main voice interface with microphone button
- "Say Hey AVA!" prompt displayed

### 2. **Add Mock Interview Agent**
- Click "New Agent" button
- Select "Mock Interview" plugin
- Click "Add 1 Agent"
- Agent appears in sidebar

### 3. **Voice Conversation**
- Click the microphone button
- Watch automated conversation play out
- See live transcript updates
- Experience breathing/speaking animations

### 4. **Email Functionality**
- Select "Email Agent" from sidebar
- Click microphone to start
- Watch real email being drafted and sent
- Uses actual SMTP configuration

### 5. **Calendar Functionality**
- Select any agent and mention scheduling
- Watch meeting being created
- Invitations sent to real email addresses

## 🔧 Configuration

### Email Setup (Optional)
To use real email functionality, update the `.env` file in the parent directory:

```env
# Email Configuration
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
EMAIL_USERNAME=your-email@gmail.com
EMAIL_PASSWORD=your-app-password
DEFAULT_SENDER=your-email@gmail.com
```

### Contact Resolution
The demo includes mock contacts that resolve names to emails:
- "john" → john.doe@example.com
- "jane" → jane.smith@company.com
- "krishnandu" → krishnandugurey64@gmail.com
- "bhavya" → sharmabhavya0905@gmail.com
- "viraj" → virajsawant129@gmail.com

## 🏗️ Architecture

### Frontend (Port 8080)
- **HTML/CSS/JS** - Modern voice interface
- **Animations** - CSS keyframes and transitions
- **WebSocket ready** - For real-time updates
- **Responsive design** - Works on mobile/desktop

### Backend API (Port 8001)
- **FastAPI** - Modern Python web framework
- **CORS enabled** - Frontend integration
- **Real modules** - Uses actual AVA email/calendar modules
- **Mock fallback** - Works without full AVA setup

### Integration Points
- **Email Module** - `python/email_module.py`
- **Contact Manager** - `python/contact_manager.py`
- **Configuration** - Uses main AVA `.env` file

## 📱 API Endpoints

### Email
- `POST /api/email/draft` - Draft an email with AI
- `POST /api/email/send` - Send an email via SMTP
- `POST /api/contacts/search` - Search contacts
- `GET /api/contacts/resolve/{name}` - Resolve name to email

### Calendar
- `POST /api/calendar/schedule` - Schedule a meeting
- `GET /api/calendar/events` - Get upcoming events

### Voice
- `POST /api/voice/process` - Process voice commands

### Health
- `GET /health` - Service health check

## 🎨 UI Components

### Voice Interface
- **Microphone Button** - 120px gradient button with animations
- **Transcript Box** - Glassmorphism design with live updates
- **Background Animation** - Floating gradient circles
- **Breathing Effects** - Pulsing animations during listening/speaking

### Sidebar
- **Agent List** - Organized by Chat/Task agents
- **Add Agent Button** - Gradient button with hover effects
- **Active States** - Visual feedback for selected agents

### Modal System
- **Plugin Selection** - Horizontal scrolling plugin list
- **Visual Feedback** - Checkmarks and color changes
- **Responsive Design** - Adapts to screen size

## 🔍 Debugging

### Check Services
```bash
# Backend health
curl http://localhost:8001/health

# Frontend access
curl http://localhost:8080
```

### Common Issues
1. **Port conflicts** - Change ports in scripts if needed
2. **Email not sending** - Check SMTP configuration
3. **Backend errors** - Check console for Python errors
4. **CORS issues** - Backend includes CORS middleware

### Logs
- **Backend logs** - Console output from backend.py
- **Frontend logs** - Browser developer console
- **Email logs** - Check AVA main logs directory

## 🚀 Production Notes

### Security
- **API Keys** - Store in environment variables
- **CORS** - Restrict origins in production
- **Authentication** - Add user authentication
- **Rate Limiting** - Implement API rate limits

### Scaling
- **Database** - Add persistent storage
- **Queue System** - Use Celery for background tasks
- **Load Balancing** - Multiple backend instances
- **Caching** - Redis for contact/template caching

### Integration
- **Real Calendar APIs** - Google Calendar, Outlook
- **Advanced NLP** - Better voice command parsing
- **WebSocket** - Real-time bidirectional communication
- **Mobile App** - React Native or Flutter

## 📄 License

This demo is part of the AVA Voice Assistant project. See main project for license details.

---

**🎤 Ready to experience the future of voice assistants? Start the demo and say "Hey AVA!"**