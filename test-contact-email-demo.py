#!/usr/bin/env python3
"""
Complete Contact-Based Email Demo for AVA
Tests the full workflow: Voice Command → Contact Resolution → Email Drafting → Email Sending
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

from contact_manager import contact_manager
from email_module import EmailModule
from llm_module import llm_module

async def demo_contact_email_workflow():
    """Demonstrate the complete contact-based email workflow"""
    
    print("🎯 AVA Contact-Based Email Demo")
    print("=" * 50)
    print("This demo shows how AVA processes voice commands")
    print("and sends real emails using contact names!")
    print("=" * 50)
    
    # Initialize modules
    email_module = EmailModule()
    
    # Demo scenarios
    demo_scenarios = [
        {
            "voice_command": "draft email to krishnandu about team meeting",
            "description": "Team meeting coordination"
        },
        {
            "voice_command": "compose email to bhavya about project update", 
            "description": "Project status communication"
        },
        {
            "voice_command": "send email to viraj about demo preparation",
            "description": "Demo coordination"
        }
    ]
    
    for i, scenario in enumerate(demo_scenarios, 1):
        print(f"\n🎬 Demo Scenario {i}: {scenario['description']}")
        print("=" * 60)
        
        voice_command = scenario["voice_command"]
        print(f"🎤 Voice Command: '{voice_command}'")
        
        # Step 1: Parse voice command
        print(f"\n📝 Step 1: Parsing voice command...")
        try:
            intent = await llm_module.parse_intent(voice_command, use_llm=False)
            
            if intent.type.value == "email_draft":
                recipient_name = intent.parameters.get("recipient", "unknown")
                context = intent.parameters.get("context", "no context")
                
                print(f"✅ Intent parsed successfully:")
                print(f"   Type: {intent.type.value}")
                print(f"   Recipient: '{recipient_name}'")
                print(f"   Context: '{context}'")
                
                # Step 2: Resolve contact
                print(f"\n🔍 Step 2: Resolving contact...")
                email, display_name = contact_manager.resolve_email_address(recipient_name)
                
                if email != recipient_name:  # Found contact
                    print(f"✅ Contact resolved:")
                    print(f"   Name: {display_name}")
                    print(f"   Email: {email}")
                    
                    # Step 3: Draft email
                    print(f"\n📧 Step 3: Drafting email...")
                    try:
                        draft = await email_module.draft_email(recipient_name, context, use_llm=False)
                        
                        print(f"✅ Email drafted:")
                        print(f"   To: {draft.recipient}")
                        print(f"   Subject: {draft.subject}")
                        print(f"   Template: {draft.template_used}")
                        
                        print(f"\n📄 Email Content:")
                        print("-" * 40)
                        print(draft.body)
                        print("-" * 40)
                        
                        # Step 4: Ask to send email
                        print(f"\n📤 Step 4: Email sending...")
                        send_choice = input(f"🚨 Send this email to {display_name}? (y/N): ").lower().strip()
                        
                        if send_choice == 'y':
                            print("📤 Sending email...")
                            
                            result = await email_module.send_email(draft)
                            
                            if result.success:
                                print(f"✅ Email sent successfully!")
                                print(f"📧 Delivered to: {display_name} ({draft.recipient})")
                                print(f"📨 From: {draft.sender}")
                                if result.message_id:
                                    print(f"🆔 Message ID: {result.message_id}")
                            else:
                                print(f"❌ Email sending failed: {result.message}")
                                if result.error_code:
                                    print(f"🔍 Error code: {result.error_code}")
                        else:
                            print("⏭️ Email sending skipped")
                        
                    except Exception as e:
                        print(f"❌ Email drafting failed: {e}")
                
                else:
                    print(f"❌ Contact '{recipient_name}' not found")
                    
            else:
                print(f"❌ Not an email command (parsed as: {intent.type.value})")
                
        except Exception as e:
            print(f"❌ Voice command parsing failed: {e}")
        
        # Separator between scenarios
        if i < len(demo_scenarios):
            input(f"\n⏸️  Press Enter to continue to next demo scenario...")
    
    print(f"\n" + "=" * 50)
    print("🎉 Contact-Based Email Demo Complete!")
    
    # Summary
    print(f"\n📊 Demo Summary:")
    print(f"✅ Voice command parsing with contact names")
    print(f"✅ Automatic contact resolution")
    print(f"✅ Smart email template selection")
    print(f"✅ Real email sending capability")
    
    print(f"\n🎯 What This Demonstrates:")
    print(f"• Natural voice commands: 'email krishnandu about meeting'")
    print(f"• No need to say full email addresses")
    print(f"• Automatic contact lookup and resolution")
    print(f"• Professional email templates")
    print(f"• Real Gmail integration")
    
    print(f"\n🚀 Ready for Full AVA Integration!")
    print(f"This contact system is now ready to be used")
    print(f"with AVA's voice recognition and web dashboard.")

async def quick_contact_test():
    """Quick test of contact resolution without full demo"""
    
    print("⚡ Quick Contact Resolution Test")
    print("=" * 40)
    
    test_commands = [
        "draft email to krishnandu about meeting",
        "send email to bhavya about project", 
        "email viraj about demo"
    ]
    
    for command in test_commands:
        print(f"\n🎤 '{command}'")
        
        try:
            intent = await llm_module.parse_intent(command, use_llm=False)
            if intent.type.value == "email_draft":
                recipient = intent.parameters.get("recipient", "")
                context = intent.parameters.get("context", "")
                
                email, name = contact_manager.resolve_email_address(recipient)
                print(f"   '{recipient}' → {name} ({email})")
            else:
                print(f"   Not email intent: {intent.type.value}")
        except Exception as e:
            print(f"   ❌ Error: {e}")

if __name__ == "__main__":
    print("🎯 AVA Contact Email System")
    print("Choose demo mode:")
    print("1. Full Demo (with real email sending)")
    print("2. Quick Test (parsing only)")
    
    choice = input("\nEnter choice (1 or 2): ").strip()
    
    if choice == "1":
        asyncio.run(demo_contact_email_workflow())
    elif choice == "2":
        asyncio.run(quick_contact_test())
    else:
        print("Invalid choice. Running quick test...")
        asyncio.run(quick_contact_test())