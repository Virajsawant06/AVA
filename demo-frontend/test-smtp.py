#!/usr/bin/env python3
"""
Test SMTP email sending directly
"""

import sys
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

# Add parent directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

def test_smtp_direct():
    """Test SMTP sending directly"""
    
    # SMTP Configuration (from .env)
    smtp_server = "smtp.gmail.com"
    smtp_port = 587
    email_username = "xypherheartz@gmail.com"
    email_password = "ejyw erad eupc zepw"
    
    # Test email
    recipient = "krishnandugurey64@gmail.com"
    subject = "AVA Demo Test Email"
    body = f"""Hello!

This is a test email from the AVA Voice Assistant demo.

Sent at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

If you receive this, the email integration is working correctly!

Best regards,
AVA Assistant"""

    try:
        print("🔧 Testing SMTP configuration...")
        print(f"📧 Server: {smtp_server}:{smtp_port}")
        print(f"👤 Username: {email_username}")
        print(f"📮 Recipient: {recipient}")
        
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
        
        print("🔐 Authenticating...")
        server.login(email_username, email_password)
        
        print("📧 Sending email...")
        text = msg.as_string()
        server.sendmail(email_username, recipient, text)
        server.quit()
        
        print("✅ Email sent successfully!")
        print(f"📬 Check {recipient} for the test email")
        
        return True
        
    except Exception as e:
        print(f"❌ SMTP test failed: {e}")
        return False

def test_with_email_module():
    """Test using the actual email module"""
    try:
        from python.email_module import EmailModule, EmailDraft
        
        print("🔧 Testing with EmailModule...")
        
        email_module = EmailModule()
        
        # Create draft
        draft = EmailDraft(
            recipient="krishnandugurey64@gmail.com",
            subject="AVA Demo Test via EmailModule",
            body=f"""Hello!

This is a test email sent via the AVA EmailModule.

Sent at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

The email module integration is working!

Best regards,
AVA Assistant""",
            sender="xypherheartz@gmail.com",
            created_at=datetime.now()
        )
        
        print("📤 Sending via EmailModule...")
        result = email_module._send_via_smtp(draft)
        
        if result.success:
            print("✅ EmailModule test successful!")
            print(f"📬 Message ID: {result.message_id}")
            return True
        else:
            print(f"❌ EmailModule test failed: {result.message}")
            return False
            
    except ImportError as e:
        print(f"⚠️ EmailModule not available: {e}")
        return False
    except Exception as e:
        print(f"❌ EmailModule test error: {e}")
        return False

if __name__ == "__main__":
    print("🧪 AVA Email Integration Test")
    print("=" * 40)
    
    print("\n1️⃣ Testing direct SMTP...")
    smtp_success = test_smtp_direct()
    
    print("\n2️⃣ Testing EmailModule...")
    module_success = test_with_email_module()
    
    print("\n📊 Test Results:")
    print(f"   Direct SMTP: {'✅ PASS' if smtp_success else '❌ FAIL'}")
    print(f"   EmailModule: {'✅ PASS' if module_success else '❌ FAIL'}")
    
    if smtp_success or module_success:
        print("\n🎉 Email integration is working!")
        print("💡 The demo backend should now send real emails")
    else:
        print("\n⚠️ Email integration needs configuration")
        print("💡 Check SMTP settings in .env file")