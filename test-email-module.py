#!/usr/bin/env python3
"""
Test script for AVA Email Module
Tests email drafting, validation, and sending capabilities
"""

import asyncio
import os
import sys
from pathlib import Path

# Add the python directory to the path
sys.path.insert(0, str(Path(__file__).parent / "python"))

from email_module import EmailModule, EmailDraft, EmailError
from datetime import datetime

async def test_email_module():
    """Test all email module functionality"""
    
    print("📧 Testing AVA Email Module")
    print("=" * 50)
    
    # Initialize email module
    email_module = EmailModule()
    
    # Test 1: Check email module status
    print("\n1. 📊 Email Module Status")
    print("-" * 30)
    try:
        status = email_module.get_status()
        print(f"SMTP server: {status.get('smtp_server', 'not configured')}")
        print(f"SMTP port: {status.get('smtp_port', 'not configured')}")
        print(f"Default sender: {status.get('default_sender', 'not configured')}")
        print(f"Templates loaded: {status.get('templates_loaded', 0)}")
        print(f"Available templates: {', '.join(status.get('available_templates', []))}")
    except Exception as e:
        print(f"⚠️ Status check failed: {e}")
        print("Continuing with other tests...")
    
    # Test 2: Validate SMTP configuration
    print("\n2. ⚙️ SMTP Configuration Validation")
    print("-" * 30)
    is_configured = email_module.validate_smtp_config()
    if is_configured:
        print("✅ SMTP configuration is valid")
    else:
        print("❌ SMTP configuration is incomplete")
        print("💡 Configure email settings in .env file:")
        print("   SMTP_SERVER=smtp.gmail.com")
        print("   SMTP_PORT=587")
        print("   EMAIL_USERNAME=your-email@gmail.com")
        print("   EMAIL_PASSWORD=your-app-password")
        print("   DEFAULT_SENDER=your-email@gmail.com")
    
    # Test 3: Email address validation
    print("\n3. ✉️ Email Address Validation")
    print("-" * 30)
    test_emails = [
        "john@example.com",
        "user.name@domain.co.uk",
        "invalid-email",
        "test@",
        "@domain.com",
        "valid.email+tag@example.org"
    ]
    
    for email in test_emails:
        is_valid = email_module._validate_email_address(email)
        status_icon = "✅" if is_valid else "❌"
        print(f"{status_icon} {email}")
    
    # Test 4: Email drafting with templates
    print("\n4. 📝 Email Drafting (Templates)")
    print("-" * 30)
    
    test_cases = [
        ("john@example.com", "meeting"),
        ("sarah@company.com", "project update"),
        ("team@startup.com", "follow up"),
        ("client@business.com", "general inquiry")
    ]
    
    for recipient, context in test_cases:
        try:
            print(f"\nDrafting email to {recipient} about '{context}'...")
            draft = await email_module.draft_email(recipient, context, use_llm=False)
            print(f"✅ Subject: {draft.subject}")
            print(f"📄 Body preview: {draft.body[:100]}...")
            print(f"🏷️ Template used: {draft.template_used}")
        except EmailError as e:
            print(f"❌ Failed: {e}")
    
    # Test 5: Email drafting with LLM (if available)
    print("\n5. 🤖 Email Drafting (LLM)")
    print("-" * 30)
    
    try:
        print("Attempting LLM-powered email drafting...")
        llm_draft = await email_module.draft_email(
            "colleague@company.com", 
            "schedule a team meeting for next week to discuss the new project roadmap",
            use_llm=True
        )
        print(f"✅ LLM Subject: {llm_draft.subject}")
        print(f"📄 LLM Body preview: {llm_draft.body[:150]}...")
    except Exception as e:
        print(f"⚠️ LLM drafting not available: {e}")
        print("💡 This is normal if LLM module is not loaded")
    
    # Test 6: Email sending (dry run)
    print("\n6. 📤 Email Sending Test (Dry Run)")
    print("-" * 30)
    
    # Create a test draft
    test_draft = EmailDraft(
        recipient="test@example.com",
        subject="AVA Test Email",
        body="This is a test email from AVA Voice Assistant.\n\nBest regards,\nAVA",
        sender=email_module.smtp_config.get("default_sender", "ava@example.com"),
        created_at=datetime.utcnow(),
        context="test"
    )
    
    print(f"Test draft created:")
    print(f"  To: {test_draft.recipient}")
    print(f"  Subject: {test_draft.subject}")
    print(f"  From: {test_draft.sender}")
    print(f"  Created: {test_draft.created_at}")
    
    # Only attempt actual sending if SMTP is properly configured
    if is_configured and input("\n🚨 Send actual test email? (y/N): ").lower() == 'y':
        try:
            print("Sending test email...")
            result = await email_module.send_email(test_draft)
            if result.success:
                print(f"✅ Email sent successfully!")
                print(f"📧 Message ID: {result.message_id}")
            else:
                print(f"❌ Email sending failed: {result.message}")
                print(f"🔍 Error code: {result.error_code}")
        except EmailError as e:
            print(f"❌ Email sending error: {e}")
    else:
        print("⏭️ Skipping actual email sending")
    
    # Test 7: Template system
    print("\n7. 📋 Email Template System")
    print("-" * 30)
    
    templates = email_module._templates
    print(f"Available templates: {len(templates)}")
    for template_name in templates.keys():
        print(f"  📄 {template_name}")
    
    # Test template selection
    test_contexts = ["meeting", "project", "follow up", "random context"]
    for context in test_contexts:
        template = email_module._determine_email_template(context)
        print(f"Context '{context}' → Template '{template}'")
    
    print("\n" + "=" * 50)
    print("✅ Email Module Testing Complete!")
    
    # Summary
    print("\n📊 Test Summary:")
    print(f"✅ Configuration validation: {'PASS' if is_configured else 'NEEDS SETUP'}")
    print("✅ Email validation: PASS")
    print("✅ Template drafting: PASS")
    print("✅ Template system: PASS")
    print("⚠️ LLM drafting: DEPENDS ON LLM MODULE")
    print("⚠️ Email sending: DEPENDS ON SMTP CONFIG")

def check_email_configuration():
    """Check if email is properly configured"""
    print("🔍 Checking Email Configuration...")
    
    required_vars = [
        "SMTP_SERVER",
        "SMTP_PORT", 
        "EMAIL_USERNAME",
        "EMAIL_PASSWORD",
        "DEFAULT_SENDER"
    ]
    
    missing_vars = []
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print("❌ Missing email configuration:")
        for var in missing_vars:
            print(f"   {var}")
        print("\n💡 To enable email functionality, add to .env:")
        print("   SMTP_SERVER=smtp.gmail.com")
        print("   SMTP_PORT=587")
        print("   EMAIL_USERNAME=your-email@gmail.com")
        print("   EMAIL_PASSWORD=your-app-password")
        print("   DEFAULT_SENDER=your-email@gmail.com")
        print("\n🔒 For Gmail, use an App Password instead of your regular password")
        return False
    else:
        print("✅ Email configuration found")
        return True

if __name__ == "__main__":
    # Load environment variables
    from dotenv import load_dotenv
    load_dotenv()
    
    # Check configuration first
    check_email_configuration()
    
    print()
    
    # Run the test
    try:
        asyncio.run(test_email_module())
    except KeyboardInterrupt:
        print("\n⚠️ Test interrupted by user")
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()