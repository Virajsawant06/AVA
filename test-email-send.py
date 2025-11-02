#!/usr/bin/env python3
"""
Simple email sending test for AVA
Tests actual email sending to virajsawant129@gmail.com
"""

import asyncio
import os
import sys
from pathlib import Path

# Load environment variables FIRST
from dotenv import load_dotenv
load_dotenv()

# Add the python directory to the path
sys.path.insert(0, str(Path(__file__).parent / "python"))

from email_module import EmailModule, EmailDraft
from datetime import datetime

async def test_email_sending():
    """Test actual email sending"""
    
    print("📧 AVA Email Sending Test")
    print("=" * 40)
    
    # Initialize email module
    email_module = EmailModule()
    
    # Check configuration
    print("🔍 Checking Configuration...")
    is_configured = email_module.validate_smtp_config()
    
    if not is_configured:
        print("❌ Email not properly configured")
        print("Current config:")
        status = email_module.get_status()
        for key, value in status.items():
            print(f"  {key}: {value}")
        return
    
    print("✅ Email configuration is valid")
    
    # Create test email to virajsawant129@gmail.com
    print("\n📝 Creating test email...")
    
    try:
        # Draft email using templates
        draft = await email_module.draft_email(
            recipient="virajsawant129@gmail.com",
            context="AVA voice assistant demonstration",
            use_llm=False  # Use templates for speed
        )
        
        print(f"✅ Email drafted:")
        print(f"   To: {draft.recipient}")
        print(f"   Subject: {draft.subject}")
        print(f"   From: {draft.sender}")
        print(f"   Template: {draft.template_used}")
        print(f"\n📄 Email Content:")
        print("-" * 30)
        print(draft.body)
        print("-" * 30)
        
        # Ask for confirmation
        send_email = input("\n🚨 Send this test email? (y/N): ").lower().strip()
        
        if send_email == 'y':
            print("\n📤 Sending email...")
            
            result = await email_module.send_email(draft)
            
            if result.success:
                print("✅ Email sent successfully!")
                print(f"📧 Message ID: {result.message_id}")
                print(f"📬 Sent to: virajsawant129@gmail.com")
                print(f"📨 From: {draft.sender}")
            else:
                print(f"❌ Email sending failed: {result.message}")
                if result.error_code:
                    print(f"🔍 Error code: {result.error_code}")
        else:
            print("⏭️ Email sending cancelled")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_email_sending())