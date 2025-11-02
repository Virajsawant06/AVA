"""
Email Module for AVA Voice Assistant
LLM-powered email composition and SMTP sending
Optimized for 8GB systems with memory-efficient processing
"""
import logging
import smtplib
import asyncio
import time
from typing import Dict, Any, Optional, List
from dataclasses import dataclass
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.utils import formataddr
import re
from datetime import datetime

from config import get_config
from contact_manager import contact_manager

# Configure logging
logger = logging.getLogger(__name__)

# Load configuration
config = get_config()

@dataclass
class EmailDraft:
    """Email draft structure"""
    recipient: str
    subject: str
    body: str
    sender: str
    created_at: datetime
    context: Optional[str] = None
    template_used: Optional[str] = None

@dataclass
class EmailSendResult:
    """Email sending result"""
    success: bool
    message: str
    message_id: Optional[str] = None
    error_code: Optional[str] = None

class EmailError(Exception):
    """Exception for email operations"""
    pass

class EmailModule:
    """
    Email composition and sending module
    Features:
    - LLM-powered email drafting
    - Template management and formatting
    - SMTP integration for sending
    - Email validation and error handling
    """
    
    def __init__(self):
        self.smtp_config = config["email"]
        self._templates = self._load_email_templates()
        self._llm_module = None  # Will be injected when needed
        
    def _load_email_templates(self) -> Dict[str, str]:
        """Load email templates for different contexts"""
        return {
            "meeting_request": """Subject: Meeting Request - {subject}

Dear {recipient_name},

I hope this email finds you well. I would like to schedule a meeting to discuss {context}.

{meeting_details}

Please let me know if this time works for you, or suggest an alternative that would be more convenient.

Best regards,
{sender_name}""",
            
            "follow_up": """Subject: Follow-up - {subject}

Dear {recipient_name},

I wanted to follow up on {context}.

{details}

Please let me know if you have any questions or need additional information.

Best regards,
{sender_name}""",
            
            "general": """Subject: {subject}

Dear {recipient_name},

{body}

Best regards,
{sender_name}""",
            
            "quick_note": """Subject: {subject}

Hi {recipient_name},

{body}

Thanks,
{sender_name}"""
        }
    
    def _validate_email_address(self, email: str) -> bool:
        """Validate email address format"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    def _extract_recipient_name(self, email: str) -> str:
        """Extract name from email address"""
        if '@' in email:
            local_part = email.split('@')[0]
            # Convert common patterns to readable names
            name = local_part.replace('.', ' ').replace('_', ' ').replace('-', ' ')
            return name.title()
        return email
    
    def _determine_email_template(self, context: str) -> str:
        """Determine appropriate email template based on context"""
        context_lower = context.lower() if context else ""
        
        if any(word in context_lower for word in ['meeting', 'schedule', 'appointment', 'call']):
            return "meeting_request"
        elif any(word in context_lower for word in ['follow up', 'followup', 'update', 'status']):
            return "follow_up"
        elif len(context_lower) < 50:  # Short context suggests quick note
            return "quick_note"
        else:
            return "general"
    
    async def _generate_email_content_with_llm(self, recipient: str, context: str) -> Dict[str, str]:
        """Generate email content using LLM"""
        try:
            # Import LLM module here to avoid circular imports
            from llm_module import llm_module, IntentType, Intent
            
            # Create a prompt for email generation
            recipient_name = self._extract_recipient_name(recipient)
            
            prompt = f"""Write a professional email to {recipient_name} about {context}. 
Keep it concise, polite, and professional. 
Provide both a subject line and email body.
Format: SUBJECT: [subject line]
BODY: [email body]"""
            
            # Create an intent for email drafting
            intent = Intent(
                type=IntentType.EMAIL_DRAFT,
                confidence=1.0,
                parameters={"recipient": recipient, "context": context},
                raw_text=prompt
            )
            
            # Generate response using LLM
            response = await llm_module.generate_response(intent, {"recipient": recipient, "context": context})
            
            # Parse the LLM response to extract subject and body
            response_text = response.text
            
            # Try to extract structured content
            subject_match = re.search(r'SUBJECT:\s*(.+)', response_text, re.IGNORECASE)
            body_match = re.search(r'BODY:\s*(.+)', response_text, re.IGNORECASE | re.DOTALL)
            
            if subject_match and body_match:
                subject = subject_match.group(1).strip()
                body = body_match.group(1).strip()
            else:
                # Fallback: use the entire response as body and generate a simple subject
                subject = f"Regarding {context}" if context else "Message"
                body = response_text
            
            return {
                "subject": subject,
                "body": body
            }
            
        except Exception as e:
            logger.error(f"LLM email generation failed: {e}")
            # Fallback to template-based generation
            return self._generate_email_content_with_template(recipient, context)
    
    def _generate_email_content_with_template(self, recipient: str, context: str) -> Dict[str, str]:
        """Generate email content using templates (fallback method)"""
        recipient_name = self._extract_recipient_name(recipient)
        sender_name = self._extract_recipient_name(self.smtp_config.get("default_sender", "Assistant"))
        
        template_name = self._determine_email_template(context)
        template = self._templates.get(template_name, self._templates["general"])
        
        # Generate subject based on context
        if context:
            if "meeting" in context.lower():
                subject = context.title()
            elif "follow" in context.lower():
                subject = f"Follow-up - {context}"
            else:
                subject = context.title()
        else:
            subject = "Message"
        
        # Generate body based on context and template
        if template_name == "meeting_request":
            body = f"I would like to schedule a meeting to discuss {context}.\n\nPlease let me know your availability."
            meeting_details = "I'll send calendar details once we confirm the time."
        elif template_name == "follow_up":
            body = f"I wanted to follow up on {context}.\n\nPlease let me know if you need any additional information."
            meeting_details = ""
        else:
            body = f"I wanted to reach out regarding {context}." if context else "I hope this message finds you well."
            meeting_details = ""
        
        # Format the template
        try:
            formatted_email = template.format(
                subject=subject,
                recipient_name=recipient_name,
                sender_name=sender_name,
                context=context or "our previous discussion",
                body=body,
                details=body,
                meeting_details=meeting_details
            )
            
            # Extract subject and body from formatted template
            lines = formatted_email.split('\n')
            email_subject = lines[0].replace('Subject: ', '') if lines else subject
            email_body = '\n'.join(lines[2:]) if len(lines) > 2 else body  # Skip subject and empty line
            
            return {
                "subject": email_subject,
                "body": email_body
            }
            
        except Exception as e:
            logger.error(f"Template formatting failed: {e}")
            return {
                "subject": subject,
                "body": body
            }
    
    async def draft_email(self, recipient: str, context: str = None, use_llm: bool = True) -> EmailDraft:
        """
        Draft an email using LLM or templates
        Args:
            recipient: Email address or contact name (e.g., "krishnandu" or "john@example.com")
            context: Context or topic for the email
            use_llm: Whether to use LLM for content generation
        """
        try:
            # Resolve recipient name to email address
            resolved_email, display_name = contact_manager.resolve_email_address(recipient)
            
            # Validate resolved email
            if not self._validate_email_address(resolved_email):
                raise EmailError(f"Invalid email address: {resolved_email} (from '{recipient}')")
            
            logger.info(f"Resolved '{recipient}' to {display_name} ({resolved_email})")
            
            # Generate email content using display name for personalization
            if use_llm and context:
                content = await self._generate_email_content_with_llm(display_name, context)
            else:
                content = self._generate_email_content_with_template(display_name, context or "")
            
            # Create email draft with resolved email
            draft = EmailDraft(
                recipient=resolved_email,
                subject=content["subject"],
                body=content["body"],
                sender=self.smtp_config.get("default_sender", "assistant@example.com"),
                created_at=datetime.utcnow(),
                context=context,
                template_used="llm" if use_llm else self._determine_email_template(context or "")
            )
            
            logger.info(f"Email draft created for {display_name} ({resolved_email})")
            return draft
            
        except Exception as e:
            logger.error(f"Email drafting failed: {e}")
            raise EmailError(f"Failed to draft email: {e}")
    
    async def send_email(self, draft: EmailDraft) -> EmailSendResult:
        """
        Send email using SMTP
        Args:
            draft: EmailDraft object to send
        """
        try:
            # Validate SMTP configuration
            if not self.smtp_config.get("smtp_server"):
                raise EmailError("SMTP server not configured")
            
            if not self.smtp_config.get("username") or not self.smtp_config.get("password"):
                raise EmailError("SMTP credentials not configured")
            
            # Create email message
            msg = MIMEMultipart()
            msg['From'] = formataddr(("AVA Assistant", draft.sender))
            msg['To'] = draft.recipient
            msg['Subject'] = draft.subject
            
            # Add body
            msg.attach(MIMEText(draft.body, 'plain'))
            
            # Connect to SMTP server and send
            with smtplib.SMTP(self.smtp_config["smtp_server"], self.smtp_config["smtp_port"]) as server:
                if self.smtp_config.get("use_tls", True):
                    server.starttls()
                
                server.login(self.smtp_config["username"], self.smtp_config["password"])
                
                text = msg.as_string()
                server.sendmail(draft.sender, draft.recipient, text)
                
                logger.info(f"Email sent successfully to {draft.recipient}")
                
                return EmailSendResult(
                    success=True,
                    message=f"Email sent successfully to {draft.recipient}",
                    message_id=msg.get('Message-ID')
                )
                
        except smtplib.SMTPAuthenticationError as e:
            logger.error(f"SMTP authentication failed: {e}")
            return EmailSendResult(
                success=False,
                message="Email authentication failed. Please check your credentials.",
                error_code="SMTP_AUTH_ERROR"
            )
        except smtplib.SMTPRecipientsRefused as e:
            logger.error(f"Recipient refused: {e}")
            return EmailSendResult(
                success=False,
                message=f"Recipient {draft.recipient} was refused by the server.",
                error_code="RECIPIENT_REFUSED"
            )
        except smtplib.SMTPException as e:
            logger.error(f"SMTP error: {e}")
            return EmailSendResult(
                success=False,
                message=f"SMTP error: {e}",
                error_code="SMTP_ERROR"
            )
        except Exception as e:
            logger.error(f"Email sending failed: {e}")
            return EmailSendResult(
                success=False,
                message=f"Failed to send email: {e}",
                error_code="SEND_ERROR"
            )
    
    def validate_smtp_config(self) -> bool:
        """Validate SMTP configuration"""
        required_fields = ["smtp_server", "smtp_port", "username", "password", "default_sender"]
        
        for field in required_fields:
            if not self.smtp_config.get(field):
                logger.warning(f"SMTP configuration missing: {field}")
                return False
        
        return True
    
    def get_status(self) -> Dict[str, Any]:
        """Get email module status"""
        return {
            "smtp_configured": self.validate_smtp_config(),
            "smtp_server": self.smtp_config.get("smtp_server", "not_configured"),
            "smtp_port": self.smtp_config.get("smtp_port", "not_configured"),
            "default_sender": self.smtp_config.get("default_sender", "not_configured"),
            "templates_loaded": len(self._templates),
            "available_templates": list(self._templates.keys())
        }

# Global email module instance
email_module = EmailModule()