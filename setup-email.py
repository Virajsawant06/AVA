#!/usr/bin/env python3
"""
Email setup helper for AVA Voice Assistant
Helps configure email settings in .env file
"""

import os
from pathlib import Path

def setup_email_config():
    """Interactive email configuration setup"""
    
    print("📧 AVA Email Configuration Setup")
    print("=" * 40)
    
    # Check if .env exists
    env_file = Path(".env")
    if not env_file.exists():
        print("Creating .env file from template...")
        template_file = Path(".env.template")
        if template_file.exists():
            import shutil
            shutil.copy(template_file, env_file)
        else:
            print("❌ .env.template not found")
            return False
    
    print("\n🔧 Email Provider Setup")
    print("Choose your email provider:")
    print("1. Gmail (recommended)")
    print("2. Outlook/Hotmail")
    print("3. Yahoo Mail")
    print("4. Custom SMTP")
    
    choice = input("\nEnter choice (1-4): ").strip()
    
    # Predefined configurations
    smtp_configs = {
        "1": {
            "server": "smtp.gmail.com",
            "port": "587",
            "name": "Gmail"
        },
        "2": {
            "server": "smtp-mail.outlook.com", 
            "port": "587",
            "name": "Outlook"
        },
        "3": {
            "server": "smtp.mail.yahoo.com",
            "port": "587", 
            "name": "Yahoo"
        }
    }
    
    if choice in smtp_configs:
        config = smtp_configs[choice]
        smtp_server = config["server"]
        smtp_port = config["port"]
        provider_name = config["name"]
        print(f"\n✅ Using {provider_name} configuration")
    elif choice == "4":
        smtp_server = input("SMTP Server: ").strip()
        smtp_port = input("SMTP Port (usually 587): ").strip() or "587"
        provider_name = "Custom"
    else:
        print("❌ Invalid choice")
        return False
    
    # Get user credentials
    print(f"\n🔑 {provider_name} Account Details")
    email_username = input("Email address: ").strip()
    
    if choice == "1":  # Gmail
        print("\n🔒 Gmail App Password Setup:")
        print("1. Go to https://myaccount.google.com/security")
        print("2. Enable 2-Factor Authentication")
        print("3. Generate an App Password for 'Mail'")
        print("4. Use the App Password below (not your regular password)")
    
    email_password = input("Password/App Password: ").strip()
    default_sender = input(f"Default sender name (or press Enter for {email_username}): ").strip() or email_username
    
    # Update .env file
    try:
        with open(env_file, 'r') as f:
            content = f.read()
        
        # Update or add email configuration
        lines = content.split('\n')
        updated_lines = []
        
        email_vars = {
            "SMTP_SERVER": smtp_server,
            "SMTP_PORT": smtp_port,
            "EMAIL_USERNAME": email_username,
            "EMAIL_PASSWORD": email_password,
            "DEFAULT_SENDER": default_sender
        }
        
        # Update existing lines
        for line in lines:
            updated = False
            for var, value in email_vars.items():
                if line.startswith(f"{var}="):
                    updated_lines.append(f"{var}={value}")
                    updated = True
                    break
            if not updated:
                updated_lines.append(line)
        
        # Add missing variables
        existing_vars = [line.split('=')[0] for line in lines if '=' in line]
        for var, value in email_vars.items():
            if var not in existing_vars:
                updated_lines.append(f"{var}={value}")
        
        # Write back to file
        with open(env_file, 'w') as f:
            f.write('\n'.join(updated_lines))
        
        print(f"\n✅ Email configuration saved to .env")
        print(f"📧 SMTP Server: {smtp_server}:{smtp_port}")
        print(f"👤 Email: {email_username}")
        print(f"📤 Default Sender: {default_sender}")
        
        return True
        
    except Exception as e:
        print(f"❌ Failed to update .env file: {e}")
        return False

def test_email_config():
    """Test the email configuration"""
    print("\n🧪 Testing Email Configuration...")
    
    try:
        # Import and test
        import sys
        from pathlib import Path
        sys.path.insert(0, str(Path(__file__).parent / "python"))
        
        from email_module import EmailModule
        
        email_module = EmailModule()
        is_valid = email_module.validate_smtp_config()
        
        if is_valid:
            print("✅ Email configuration is valid!")
            
            # Show status
            status = email_module.get_status()
            print(f"📊 Configuration Status:")
            print(f"   Server: {status['smtp_server']}:{status['smtp_port']}")
            print(f"   Sender: {status['default_sender']}")
            print(f"   Templates: {status['templates_loaded']}")
            
            return True
        else:
            print("❌ Email configuration is invalid")
            return False
            
    except Exception as e:
        print(f"❌ Configuration test failed: {e}")
        return False

def main():
    """Main setup function"""
    
    if setup_email_config():
        if test_email_config():
            print("\n🎉 Email setup complete!")
            print("\nNext steps:")
            print("1. Test email functionality: python test-email-module.py")
            print("2. Start AVA: npm start")
            print("3. Try voice commands like: 'draft email to friend@example.com about meeting'")
        else:
            print("\n⚠️ Setup completed but configuration test failed")
            print("Please check your email settings and try again")
    else:
        print("\n❌ Email setup failed")
        print("Please check your inputs and try again")

if __name__ == "__main__":
    main()