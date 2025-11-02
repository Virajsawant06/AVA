#!/usr/bin/env python3
"""
Debug environment variables
"""

import os
from dotenv import load_dotenv

print("🔍 Environment Variables Debug")
print("=" * 40)

# Load .env file
print("Loading .env file...")
load_dotenv()

# Check email-related environment variables
email_vars = [
    "SMTP_SERVER",
    "SMTP_PORT", 
    "EMAIL_USERNAME",
    "EMAIL_PASSWORD",
    "DEFAULT_SENDER"
]

print("\n📧 Email Configuration:")
for var in email_vars:
    value = os.getenv(var)
    if value:
        # Hide password for security
        if "PASSWORD" in var:
            display_value = "*" * len(value)
        else:
            display_value = value
        print(f"✅ {var}: {display_value}")
    else:
        print(f"❌ {var}: Not set")

# Test config loading
print("\n🐍 Python Config Test:")
try:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).parent / "python"))
    
    from config import get_config
    config = get_config()
    
    email_config = config["email"]
    print("Email config from Python:")
    for key, value in email_config.items():
        if "password" in key.lower():
            display_value = "*" * len(str(value)) if value else "Not set"
        else:
            display_value = value if value else "Not set"
        print(f"  {key}: {display_value}")
        
except Exception as e:
    print(f"❌ Config loading failed: {e}")
    import traceback
    traceback.print_exc()