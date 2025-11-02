#!/usr/bin/env python3
"""
Simple AVA Demo Backend - No external dependencies
Uses built-in Python HTTP server with JSON API
"""

import json
import os
import sys
import time
import asyncio
from datetime import datetime, timedelta
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import threading

# Add parent directory to path to import AVA modules
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

# Try to import AVA modules
try:
    from python.email_module import EmailModule
    from python.contact_manager import ContactManager
    AVA_MODULES_AVAILABLE = True
    print("✅ AVA modules loaded successfully")
except ImportError as e:
    print(f"⚠️ AVA modules not available: {e}")
    print("🔄 Running in demo mode")
    AVA_MODULES_AVAILABLE = False

class AVADemoHandler(BaseHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        # Initialize modules if available
        self.email_module = None
        self.contact_manager = None
        
        if AVA_MODULES_AVAILABLE:
            try:
                self.email_module = EmailModule()
                self.contact_manager = ContactManager()
            except Exception as e:
                print(f"⚠️ Failed to initialize modules: {e}")
        
        super().__init__(*args, **kwargs)

    def do_OPTIONS(self):
        """Handle CORS preflight requests"""
        self.send_response(200)
        self.send_cors_headers()
        self.end_headers()

    def send_cors_headers(self):
        """Send CORS headers"""
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')

    def do_GET(self):
        """Handle GET requests"""
        parsed_path = urlparse(self.path)
        path = parsed_path.path
        
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.send_cors_headers()
        self.end_headers()
        
        if path == '/health':
            response = {
                "status": "healthy",
                "timestamp": datetime.now().isoformat(),
                "modules": {
                    "email": self.email_module is not None,
                    "contacts": self.contact_manager is not None
                }
            }
        elif path.startswith('/api/contacts/resolve/'):
            name = path.split('/')[-1]
            response = self.resolve_contact(name)
        elif path == '/api/calendar/events':
            response = self.get_calendar_events()
        else:
            response = {"error": "Not found"}
        
        self.wfile.write(json.dumps(response).encode())

    def do_POST(self):
        """Handle POST requests"""
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        
        try:
            data = json.loads(post_data.decode('utf-8'))
        except json.JSONDecodeError:
            self.send_error(400, "Invalid JSON")
            return
        
        parsed_path = urlparse(self.path)
        path = parsed_path.path
        
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.send_cors_headers()
        self.end_headers()
        
        if path == '/api/email/draft':
            response = self.draft_email(data)
        elif path == '/api/email/send':
            response = self.send_email(data)
        elif path == '/api/contacts/search':
            response = self.search_contacts(data)
        elif path == '/api/calendar/schedule':
            response = self.schedule_meeting(data)
        elif path == '/api/voice/process':
            response = self.process_voice_command(data)
        else:
            response = {"error": "Not found"}
        
        self.wfile.write(json.dumps(response).encode())

    def resolve_contact(self, name):
        """Resolve contact name to email"""
        try:
            if self.contact_manager:
                # Use actual contact manager
                contact = self.contact_manager.resolve_contact_by_name(name)
                if contact:
                    return {
                        "success": True,
                        "contact": {
                            "name": contact.get("name", name),
                            "email": contact.get("email", "")
                        }
                    }
            
            # Demo mode - mock contacts
            mock_contacts = {
                "krishnandu": {"name": "Krishnandu", "email": "krishnandugurey64@gmail.com"},
                "krishna": {"name": "Krishnandu", "email": "krishnandugurey64@gmail.com"},
                "bhavya": {"name": "Bhavya", "email": "sharmabhavya0905@gmail.com"},
                "viraj": {"name": "Viraj", "email": "virajsawant129@gmail.com"},
                "john": {"name": "John Doe", "email": "john.doe@example.com"},
                "jane": {"name": "Jane Smith", "email": "jane.smith@company.com"}
            }
            
            contact = mock_contacts.get(name.lower())
            if contact:
                return {
                    "success": True,
                    "contact": contact
                }
            else:
                return {
                    "success": False,
                    "message": f"Contact '{name}' not found"
                }
                
        except Exception as e:
            return {
                "success": False,
                "message": f"Error resolving contact: {str(e)}"
            }

    def draft_email(self, data):
        """Draft an email"""
        try:
            recipient = data.get("recipient", "")
            context = data.get("context", "")
            template_type = data.get("template_type", "general")
            
            print(f"✍️ Drafting email for: {recipient}")
            print(f"📝 Context: {context}")
            
            if self.email_module:
                try:
                    # Use actual email module for intelligent drafting
                    draft = self.email_module._generate_email_content(
                        recipient=recipient,
                        context=context,
                        template_type=template_type
                    )
                    
                    print(f"✅ Email drafted using AI")
                    return {
                        "success": True,
                        "draft": {
                            "recipient": recipient,
                            "subject": draft.get("subject", f"Re: {context.title()}"),
                            "body": draft.get("body", ""),
                            "template_used": template_type
                        }
                    }
                except Exception as ai_error:
                    print(f"⚠️ AI drafting failed, using templates: {ai_error}")
                    # Fall back to template mode
                    pass
            
            # Template mode - generate professional email
            recipient_name = recipient.split('@')[0].title() if '@' in recipient else recipient.title()
            
            templates = {
                "general": f"""Dear {recipient_name},

I hope this email finds you well. I wanted to reach out regarding {context}.

Please let me know your thoughts on this matter at your earliest convenience.

Best regards,
AVA Assistant""",
                
                "meeting": f"""Dear {recipient_name},

I hope you are doing well. I would like to schedule a meeting to discuss {context}.

Could you please let me know your availability for the coming week? I am flexible with timing and can accommodate your schedule.

Looking forward to hearing from you.

Best regards,
AVA Assistant""",
                
                "follow_up": f"""Dear {recipient_name},

I wanted to follow up on our previous discussion regarding {context}.

Please let me know if you need any additional information or if there are any updates on your end.

Thank you for your time and consideration.

Best regards,
AVA Assistant"""
            }
            
            body = templates.get(template_type, templates["general"])
            subject = f"Re: {context.title()}" if context else "Important Message"
            
            print(f"✅ Email drafted using template: {template_type}")
            
            return {
                "success": True,
                "draft": {
                    "recipient": recipient,
                    "subject": subject,
                    "body": body,
                    "template_used": template_type
                }
            }
            
        except Exception as e:
            print(f"❌ Email drafting error: {e}")
            return {
                "success": False,
                "message": f"Failed to draft email: {str(e)}"
            }

    def send_email(self, data):
        """Send an email"""
        try:
            recipient = data.get("recipient", "")
            subject = data.get("subject", "")
            body = data.get("body", "")
            
            print(f"📧 Attempting to send email to: {recipient}")
            print(f"📝 Subject: {subject}")
            
            # Try to send real email via SMTP
            try:
                import smtplib
                from email.mime.text import MIMEText
                from email.mime.multipart import MIMEMultipart
                
                # SMTP Configuration
                smtp_server = "smtp.gmail.com"
                smtp_port = 587
                email_username = "xypherheartz@gmail.com"
                email_password = "ejyw erad eupc zepw"
                
                # Create message
                msg = MIMEMultipart()
                msg['From'] = email_username
                msg['To'] = recipient
                msg['Subject'] = subject
                msg.attach(MIMEText(body, 'plain'))
                
                print("📤 Connecting to SMTP server...")
                
                # Connect and send
                server = smtplib.SMTP(smtp_server, smtp_port)
                server.starttls()
                server.login(email_username, email_password)
                
                print("📧 Sending email...")
                text = msg.as_string()
                server.sendmail(email_username, recipient, text)
                server.quit()
                
                print(f"✅ Email sent successfully to {recipient}")
                return {
                    "success": True,
                    "message": "Email sent successfully via SMTP",
                    "message_id": f"real_{datetime.now().timestamp()}"
                }
                
            except Exception as smtp_error:
                print(f"❌ SMTP Error: {smtp_error}")
                # Fall back to demo mode
                pass
            
            # Demo mode - simulate sending (fallback)
            print(f"📧 [DEMO] Email to: {recipient}")
            print(f"📝 [DEMO] Subject: {subject}")
            print(f"💬 [DEMO] Body: {body[:100]}...")
            
            time.sleep(2)  # Simulate processing time
            
            return {
                "success": True,
                "message": "Email sent successfully (demo mode - SMTP unavailable)",
                "message_id": f"demo_{datetime.now().timestamp()}"
            }
            
        except Exception as e:
            print(f"❌ Email sending error: {e}")
            return {
                "success": False,
                "message": f"Failed to send email: {str(e)}"
            }

    def search_contacts(self, data):
        """Search contacts"""
        try:
            query = data.get("query", "").lower()
            
            if self.contact_manager:
                # Use actual contact manager
                contacts = self.contact_manager.search_contacts(query)
                return {
                    "success": True,
                    "contacts": contacts[:5]
                }
            
            # Demo mode
            mock_contacts = [
                {"name": "Krishnandu", "email": "krishnandugurey64@gmail.com", "relationship": "colleague"},
                {"name": "Bhavya", "email": "sharmabhavya0905@gmail.com", "relationship": "colleague"},
                {"name": "Viraj", "email": "virajsawant129@gmail.com", "relationship": "colleague"},
                {"name": "John Doe", "email": "john.doe@example.com", "relationship": "colleague"},
                {"name": "Jane Smith", "email": "jane.smith@company.com", "relationship": "manager"},
                {"name": "Mike Johnson", "email": "mike.j@startup.io", "relationship": "client"}
            ]
            
            filtered = [
                contact for contact in mock_contacts
                if query in contact["name"].lower() or query in contact["email"].lower()
            ]
            
            return {
                "success": True,
                "contacts": filtered[:5]
            }
            
        except Exception as e:
            return {
                "success": False,
                "message": f"Search failed: {str(e)}"
            }

    def schedule_meeting(self, data):
        """Schedule a meeting"""
        try:
            title = data.get("title", "Meeting")
            attendees = data.get("attendees", [])
            date = data.get("date", "")
            time_str = data.get("time", "10:00")
            duration = data.get("duration", 60)
            description = data.get("description", "")
            
            print(f"📅 Scheduling meeting: {title}")
            print(f"📅 Date: {date} at {time_str}")
            print(f"📅 Attendees: {', '.join(attendees)}")
            
            # Simulate processing
            time.sleep(1)
            
            event_id = f"meeting_{datetime.now().timestamp()}"
            
            # Send meeting invitations via email
            if attendees:
                try:
                    import smtplib
                    from email.mime.text import MIMEText
                    from email.mime.multipart import MIMEMultipart
                    
                    # SMTP Configuration
                    smtp_server = "smtp.gmail.com"
                    smtp_port = 587
                    email_username = "xypherheartz@gmail.com"
                    email_password = "ejyw erad eupc zepw"
                    
                    for attendee in attendees:
                        invite_body = f"""Dear Team Member,

You are invited to the following meeting:

📅 Meeting Details:
   Title: {title}
   Date: {date}
   Time: {time_str}
   Duration: {duration} minutes

📝 Description:
{description or 'No additional description provided.'}

Please confirm your attendance by replying to this email.

This meeting was scheduled via AVA Voice Assistant.

Best regards,
AVA Assistant"""

                        # Create message
                        msg = MIMEMultipart()
                        msg['From'] = email_username
                        msg['To'] = attendee
                        msg['Subject'] = f"Meeting Invitation: {title}"
                        msg.attach(MIMEText(invite_body, 'plain'))
                        
                        # Send invitation
                        server = smtplib.SMTP(smtp_server, smtp_port)
                        server.starttls()
                        server.login(email_username, email_password)
                        
                        text = msg.as_string()
                        server.sendmail(email_username, attendee, text)
                        server.quit()
                        
                        print(f"✅ Meeting invite sent to {attendee}")
                        
                except Exception as email_error:
                    print(f"⚠️ Failed to send meeting invites: {email_error}")
                    # Continue without email invites
            
            return {
                "success": True,
                "message": "Meeting scheduled successfully",
                "event": {
                    "id": event_id,
                    "title": title,
                    "date": date,
                    "time": time_str,
                    "duration": duration,
                    "attendees": attendees,
                    "description": description
                }
            }
            
        except Exception as e:
            return {
                "success": False,
                "message": f"Failed to schedule meeting: {str(e)}"
            }

    def get_calendar_events(self):
        """Get calendar events"""
        try:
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
            return {
                "success": False,
                "message": f"Failed to get events: {str(e)}"
            }

    def process_voice_command(self, data):
        """Process voice commands"""
        try:
            text = data.get("text", "").lower()
            
            # Simple command parsing
            if any(word in text for word in ["email", "send", "draft"]):
                return {
                    "success": True,
                    "action": "email",
                    "data": {"context": text}
                }
            elif any(word in text for word in ["meeting", "schedule", "calendar"]):
                return {
                    "success": True,
                    "action": "calendar",
                    "data": {"context": text}
                }
            else:
                return {
                    "success": False,
                    "message": "Command not recognized"
                }
                
        except Exception as e:
            return {
                "success": False,
                "message": f"Command processing failed: {str(e)}"
            }

    def log_message(self, format, *args):
        """Override to reduce log noise"""
        pass

def run_server():
    """Run the HTTP server"""
    server_address = ('', 8003)
    httpd = HTTPServer(server_address, AVADemoHandler)
    
    print("🚀 AVA Demo Backend Starting...")
    print("📧 Email functionality: Available")
    print("📅 Calendar functionality: Available")
    print("🔗 CORS enabled for frontend integration")
    print("🌐 Server running on http://localhost:8003")
    print("⏹️  Press Ctrl+C to stop")
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n🛑 Server stopped")
        httpd.shutdown()

if __name__ == "__main__":
    run_server()