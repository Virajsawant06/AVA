#!/usr/bin/env python3
"""
Test script for calendar module functionality
"""
import asyncio
import sys
import os
from datetime import datetime

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from calendar_module import calendar_module

async def test_calendar_module():
    """Test calendar module functionality"""
    print("Testing AVA Calendar Module")
    print("=" * 40)
    
    # Test 1: Date/time parsing
    print("\n1. Testing date/time parsing:")
    test_cases = [
        ("tomorrow", "2 PM"),
        ("today", "14:30"),
        ("next friday", "10:00 AM"),
        ("2024-12-25", "9:00 AM"),
        ("12/31/2024", "11:59 PM")
    ]
    
    for date_str, time_str in test_cases:
        try:
            parsed_dt = calendar_module.parse_datetime(date_str, time_str)
            print(f"  ✓ '{date_str}' + '{time_str}' → {parsed_dt.strftime('%B %d, %Y at %I:%M %p')}")
        except Exception as e:
            print(f"  ✗ '{date_str}' + '{time_str}' → Error: {e}")
    
    # Test 2: Event creation
    print("\n2. Testing event creation:")
    try:
        result = await calendar_module.create_event(
            title="Test Meeting",
            date_str="tomorrow",
            time_str="2 PM",
            duration_minutes=60,
            description="This is a test meeting",
            location="Conference Room A"
        )
        
        if result.success:
            print(f"  ✓ Event created: {result.message}")
            if result.event:
                print(f"    Title: {result.event.title}")
                print(f"    Start: {result.event.start_time}")
                print(f"    End: {result.event.end_time}")
        else:
            print(f"  ✗ Event creation failed: {result.message}")
            
    except Exception as e:
        print(f"  ✗ Event creation error: {e}")
    
    # Test 3: Module status
    print("\n3. Testing module status:")
    try:
        status = calendar_module.get_status()
        print(f"  ✓ System type: {status['system_type']}")
        print(f"  ✓ Default duration: {status['default_duration_minutes']} minutes")
        print(f"  ✓ Calendar integration: {status['calendar_integration']}")
        print(f"  ✓ Supported date formats: {len(status['supported_date_formats'])}")
        print(f"  ✓ Supported time formats: {len(status['supported_time_formats'])}")
    except Exception as e:
        print(f"  ✗ Status check error: {e}")
    
    print("\n" + "=" * 40)
    print("Calendar module test completed!")

if __name__ == "__main__":
    asyncio.run(test_calendar_module())