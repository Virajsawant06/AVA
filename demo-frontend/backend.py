#!/usr/bin/env python3
"""
AVA Demo Backend - FastAPI server for email and calendar functionality
Connects the demo frontend with actual Python modules
"""

import asyncio
import logging
import os
import sys
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn

# Add parent directory to path to import AVA modules
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

try:
    from python.email_module import EmailModule, EmailDraft, EmailSendResult
    from python.contact_manager import ContactManager
    from python.config import get_config
except ImportError as e:
    print(f"Warning: Could not import AVA modules: {e}")
    print("Running in demo mode without actual email functionality")
    EmailModule = None
    ContactManager = None

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# FastAPI app
app = FastAPI(title="AVA Demo Backend", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models
class EmailRequest(BaseModel):
    recipient: str
    subject: str
    body: str
    context: Optional[str] = None

class EmailDraftRequest(BaseModel):
    recipient: str
    context: str
    template_type: Optional[str] = "general"

class MeetingRequest(BaseModel):
    title: str
    attendees: List[str]
    date: str
    time: str
    duration: int = 60  # minutes
    description: Optional[str] = None

class ContactSearchRequest(BaseModel):
    query: str

# Global instances
email_module = None
contact_manager = None

@app.on_event("startup")
async def startup_event():
    """Initialize modules on startup"""
    global email_module, contact_manager
    
    try:
        if EmailModule and ContactManager:
            email_module = EmailModule()
            contact_manager = ContactManager()
            logger.info("✅ AVA modules initialized successfully")
        else:
            logger.warning("⚠️ Running in demo mode - actual modules not available")
    except Exception as e:
        logger.error(f"❌ Failed to initialize modules: {e}")

# Health check
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "modules": {
            "email": email_module is not None,
            "contacts": contact_manager is not None
        }
    }

# Email endpoints
@app.post("/api/email/draft")
async def draft_email(request: EmailDraftRequest):
    """Draft an email using AI"""
    try:
        if not email_module:
            # Demo mode - return mock draft
            return {
                "success": True,
                "draft": {
                    "recipient": request.recipient,
                    "subject": f"Re: {request.context}",
                    "body": f"Dear {request.recipient.split('@')[0].title()},\n\nI hope this email finds you well. I wanted to reach out regarding {request.context}.\n\nPlease let me know your thoughts on this matter.\n\nBest regards,\nAVA Assistant",
                    "template_used": request.template_type
                }
            }
        
        # Use actual email module
        draft = await email_module.draft_email(
            recipient=request.recipient,
            context=request.context,
            template_type=request.template_type
        )
        
        return {
            "success": True,
            "draft": {
                "recipient": draft.recipient,
                "subject": draft.subject,
                "body": draft.body,
                "template_used": draft.template_used
            }
        }
        
    except Exception as e:
        logger.error(f"Email drafting failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/email/send")
async def send_email(request: EmailRequest):
    """Send an email"""
    try:
        if not email_module:
            # Demo mode - simulate sending
            await asyncio.sleep(2)  # Simulate processing time
            return {
                "success": True,
                "message": "Email sent successfully (demo mode)",
                "message_id": f"demo_{datetime.now().timestamp()}"
            }
        
        # Use actual email module
        result = await email_module.send_email(
            recipient=request.recipient,
            subject=request.subject,
            body=request.body,
            context=request.context
        )
        
        return {
            "success": result.success,
            "message": result.message,
            "message_id": result.message_id,
            "error_code": result.error_code
        }
        
    except Exception as e:
        logger.error(f"Email sending failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Contact endpoints
@app.post("/api/contacts/search")
async def search_contacts(request: ContactSearchRequest):
    """Search for contacts"""
    try:
        if not contact_manager:
            # Demo mode - return mock contacts
            mock_contacts = [
                {"name": "John Doe", "email": "john.doe@example.com", "relationship": "colleague"},
                {"name": "Jane Smith", "email": "jane.smith@company.com", "relationship": "manager"},
                {"name": "Mike Johnson", "email": "mike.j@startup.io", "relationship": "client"}
            ]
            
            # Filter based on query
            query_lower = request.query.lower()
            filtered = [
                contact for contact in mock_contacts
                if query_lower in contact["name"].lower() or query_lower in contact["email"].lower()
            ]
            
            return {
                "success": True,
                "contacts": filtered[:5]  # Limit to 5 results
            }
        
        # Use actual contact manager
        contacts = contact_manager.search_contacts(request.query)
        
        return {
            "success": True,
            "contacts": [
                {
                    "name": contact.get("name", ""),
                    "email": contact.get("email", ""),
                    "relationship": contact.get("relationship", "")
                }
                for contact in contacts[:5]
            ]
        }
        
    except Exception as e:
        logger.error(f"Contact search failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/contacts/resolve/{name}")
async def resolve_contact(name: str):
    """Resolve contact name to email"""
    try:
        if not contact_manager:
            # Demo mode - return mock resolution
            mock_resolutions = {
                "john": "john.doe@example.com",
                "jane": "jane.smith@company.com",
                "mike": "mike.j@startup.io",
                "krishnandu": "krishnandugurey64@gmail.com",
                "bhavya": "sharmabhavya0905@gmail.com",
                "viraj": "virajsawant129@gmail.com"
            }
            
            name_lower = name.lower()
            email = mock_resolutions.get(name_lower)
            
            if email:
                return {
                    "success": True,
                    "contact": {
                        "name": name.title(),
                        "email": email
                    }
                }
            else:
                return {
                    "success": False,
                    "message": f"Contact '{name}' not found"
                }
        
        # Use actual contact manager
        contact = contact_manager.resolve_contact_by_name(name)
        
        if contact:
            return {
                "success": True,
                "contact": {
                    "name": contact.get("name", name),
                    "email": contact.get("email", "")
                }
            }
        else:
            return {
                "success": False,
                "message": f"Contact '{name}' not found"
            }
        
    except Exception as e:
        logger.error(f"Contact resolution failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Calendar endpoints
@app.post("/api/calendar/schedule")
async def schedule_meeting(request: MeetingRequest):
    """Schedule a meeting"""
    try:
        # For demo, we'll simulate calendar integration
        # In a real implementation, this would integrate with Google Calendar, Outlook, etc.
        
        meeting_datetime = datetime.fromisoformat(f"{request.date}T{request.time}")
        end_time = meeting_datetime + timedelta(minutes=request.duration)
        
        # Simulate processing time
        await asyncio.sleep(1)
        
        # Create calendar event (simulated)
        event_id = f"meeting_{datetime.now().timestamp()}"
        
        # If we have email module, send meeting invites
        if email_module and request.attendees:
            try:
                for attendee in request.attendees:
                    meeting_body = f"""
Meeting Details:
Title: {request.title}
Date: {meeting_datetime.strftime('%B %d, %Y')}
Time: {meeting_datetime.strftime('%I:%M %p')} - {end_time.strftime('%I:%M %p')}
Duration: {request.duration} minutes

{request.description or 'No additional description provided.'}

Please confirm your attendance.
"""
                    
                    await email_module.send_email(
                        recipient=attendee,
                        subject=f"Meeting Invitation: {request.title}",
                        body=meeting_body,
                        context="meeting_invitation"
                    )
            except Exception as e:
                logger.warning(f"Failed to send meeting invites: {e}")
        
        return {
            "success": True,
            "message": "Meeting scheduled successfully",
            "event": {
                "id": event_id,
                "title": request.title,
                "date": request.date,
                "time": request.time,
                "duration": request.duration,
                "attendees": request.attendees,
                "description": request.description
            }
        }
        
    except Exception as e:
        logger.error(f"Meeting scheduling failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/calendar/events")
async def get_calendar_events():
    """Get upcoming calendar events"""
    try:
        # Demo mode - return mock events
        now = datetime.now()
        mock_events = [
            {
                "id": "event_1",
                "title": "Team Standup",
                "date": (now + timedelta(days=1)).strftime('%Y-%m-%d'),
                "time": "09:00",
                "duration": 30,
                "attendees": ["team@company.com"]
            },
            {
                "id": "event_2",
                "title": "Client Meeting",
                "date": (now + timedelta(days=2)).strftime('%Y-%m-%d'),
                "time": "14:00",
                "duration": 60,
                "attendees": ["client@example.com"]
            }
        ]
        
        return {
            "success": True,
            "events": mock_events
        }
        
    except Exception as e:
        logger.error(f"Failed to get calendar events: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Voice command processing
@app.post("/api/voice/process")
async def process_voice_command(command: dict):
    """Process voice commands for email and calendar"""
    try:
        text = command.get("text", "").lower()
        
        # Email commands
        if any(word in text for word in ["email", "send", "draft", "compose"]):
            # Extract recipient and context from command
            # This is a simplified parser - in production you'd use NLP
            
            if "to" in text:
                parts = text.split("to")
                if len(parts) > 1:
                    recipient_part = parts[1].strip()
                    # Try to resolve contact name
                    words = recipient_part.split()
                    if words:
                        contact_name = words[0]
                        try:
                            contact_response = await resolve_contact(contact_name)
                            if contact_response["success"]:
                                recipient = contact_response["contact"]["email"]
                                context = " ".join(parts[0].replace("send email", "").replace("draft email", "").strip().split())
                                
                                return {
                                    "success": True,
                                    "action": "email",
                                    "data": {
                                        "recipient": recipient,
                                        "context": context or "General inquiry"
                                    }
                                }
                        except:
                            pass
            
            return {
                "success": True,
                "action": "email",
                "data": {
                    "recipient": "",
                    "context": text.replace("send email", "").replace("draft email", "").strip()
                }
            }
        
        # Calendar commands
        elif any(word in text for word in ["meeting", "schedule", "calendar", "appointment"]):
            return {
                "success": True,
                "action": "calendar",
                "data": {
                    "context": text
                }
            }
        
        else:
            return {
                "success": False,
                "message": "Command not recognized"
            }
            
    except Exception as e:
        logger.error(f"Voice command processing failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    print("🚀 Starting AVA Demo Backend...")
    print("📧 Email functionality: Available")
    print("📅 Calendar functionality: Available")
    print("🔗 CORS enabled for frontend integration")
    print("🌐 Server will run on http://localhost:8001")
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8001,
        log_level="info"
    )