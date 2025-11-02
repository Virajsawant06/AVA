#!/usr/bin/env python3
"""
Test script for AVA Contact Management System
Tests contact resolution and voice-friendly email addressing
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

async def test_contact_system():
    """Test the complete contact management system"""
    
    print("👥 Testing AVA Contact Management System")
    print("=" * 50)
    
    # Test 1: Contact Loading
    print("\n1. 📋 Contact Loading")
    print("-" * 30)
    contacts = contact_manager.list_contacts()
    print(f"Loaded {len(contacts)} contacts:")
    for contact in contacts:
        print(f"  👤 {contact['name']} ({contact['key']}) - {contact['email']}")
        if contact.get('aliases'):
            print(f"     Aliases: {', '.join(contact['aliases'])}")
    
    # Test 2: Name Resolution
    print("\n2. 🔍 Name Resolution Tests")
    print("-" * 30)
    
    test_names = [
        "krishnandu",
        "Krishnandu", 
        "krishna",
        "bhavya",
        "Bhavya Sharma",
        "viraj",
        "Viraj Sawant",
        "unknown_person"
    ]
    
    for name in test_names:
        email, display_name = contact_manager.resolve_email_address(name)
        if email != name:  # Found a contact
            print(f"✅ '{name}' → {display_name} ({email})")
        else:
            print(f"❌ '{name}' → Not found")
    
    # Test 3: Voice Command Intent Parsing
    print("\n3. 🎤 Voice Command Intent Parsing")
    print("-" * 30)
    
    voice_commands = [
        "draft email to krishnandu about meeting",
        "compose email to bhavya about project update", 
        "write email to viraj about follow up",
        "send email to Krishnandu Gurey about demo",
        "email bhavya about the presentation"
    ]
    
    for command in voice_commands:
        print(f"\n🎤 '{command}'")
        try:
            intent = await llm_module.parse_intent(command, use_llm=False)
            if intent.type.value == "email_draft":
                recipient = intent.parameters.get("recipient", "unknown")
                context = intent.parameters.get("context", "no context")
                
                # Resolve the recipient
                email, display_name = contact_manager.resolve_email_address(recipient)
                
                print(f"   Intent: {intent.type.value}")
                print(f"   Raw recipient: '{recipient}'")
                print(f"   Resolved: {display_name} ({email})")
                print(f"   Context: {context}")
            else:
                print(f"   Intent: {intent.type.value} (not email)")
        except Exception as e:
            print(f"   ❌ Error: {e}")
    
    # Test 4: Email Drafting with Contact Names
    print("\n4. 📧 Email Drafting with Contact Names")
    print("-" * 30)
    
    email_module = EmailModule()
    
    test_cases = [
        ("krishnandu", "team meeting next week"),
        ("bhavya", "project status update"),
        ("viraj", "demo preparation")
    ]
    
    for recipient_name, context in test_cases:
        print(f"\n📝 Drafting email to '{recipient_name}' about '{context}'...")
        try:
            draft = await email_module.draft_email(recipient_name, context, use_llm=False)
            print(f"✅ Email drafted:")
            print(f"   To: {draft.recipient}")
            print(f"   Subject: {draft.subject}")
            print(f"   Template: {draft.template_used}")
            print(f"   Body preview: {draft.body[:100]}...")
        except Exception as e:
            print(f"❌ Failed: {e}")
    
    # Test 5: Contact Search
    print("\n5. 🔎 Contact Search")
    print("-" * 30)
    
    search_queries = ["krishna", "bhav", "gmail", "colleague"]
    
    for query in search_queries:
        results = contact_manager.search_contacts(query)
        print(f"Search '{query}': {len(results)} results")
        for result in results:
            print(f"  👤 {result['name']} - {result['email']}")
    
    # Test 6: Contact Suggestions
    print("\n6. 💡 Contact Suggestions (Autocomplete)")
    print("-" * 30)
    
    partial_names = ["kr", "bh", "vi"]
    
    for partial in partial_names:
        suggestions = contact_manager.get_contact_suggestions(partial)
        print(f"'{partial}' → {suggestions}")
    
    print("\n" + "=" * 50)
    print("✅ Contact Management System Test Complete!")
    
    print("\n🎯 Voice Commands You Can Now Use:")
    print("  • 'Draft email to krishnandu about meeting'")
    print("  • 'Send email to bhavya about project'") 
    print("  • 'Compose email to viraj about demo'")
    print("  • 'Email krishna about follow up'")
    
    print("\n💡 Benefits:")
    print("  ✅ No need to say full email addresses")
    print("  ✅ Natural name recognition")
    print("  ✅ Alias support (krishna = krishnandu)")
    print("  ✅ Fuzzy matching for voice recognition errors")

if __name__ == "__main__":
    asyncio.run(test_contact_system())