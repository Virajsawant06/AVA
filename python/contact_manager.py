"""
Contact Manager for AVA Voice Assistant
Manages contact profiles and email address resolution
"""

import json
import logging
from typing import Dict, List, Optional, Tuple
from pathlib import Path
import re

logger = logging.getLogger(__name__)

class ContactManager:
    """
    Manages contact profiles for voice-friendly email addressing
    Allows users to say names instead of full email addresses
    """
    
    def __init__(self, contacts_file: str = "config/contacts.json"):
        self.contacts_file = Path(contacts_file)
        self.contacts = {}
        self.groups = {}
        self.name_to_key = {}  # For fast name lookup
        self.load_contacts()
    
    def load_contacts(self):
        """Load contacts from JSON file"""
        try:
            if self.contacts_file.exists():
                with open(self.contacts_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.contacts = data.get('contacts', {})
                    self.groups = data.get('groups', {})
                    self._build_name_index()
                    logger.info(f"Loaded {len(self.contacts)} contacts and {len(self.groups)} groups")
            else:
                logger.warning(f"Contacts file not found: {self.contacts_file}")
                self.contacts = {}
                self.groups = {}
        except Exception as e:
            logger.error(f"Failed to load contacts: {e}")
            self.contacts = {}
            self.groups = {}
    
    def _build_name_index(self):
        """Build index for fast name-to-contact lookup"""
        self.name_to_key = {}
        
        for key, contact in self.contacts.items():
            # Add the key itself (e.g., "krishnandu")
            self.name_to_key[key.lower()] = key
            
            # Add the display name (e.g., "Krishnandu")
            name = contact.get('name', '').lower()
            if name:
                self.name_to_key[name] = key
            
            # Add aliases
            aliases = contact.get('aliases', [])
            for alias in aliases:
                self.name_to_key[alias.lower()] = key
    
    def find_contact_by_name(self, name: str) -> Optional[Dict]:
        """
        Find contact by name (case-insensitive)
        Supports partial matching and fuzzy search
        """
        name_lower = name.lower().strip()
        
        # Direct match
        if name_lower in self.name_to_key:
            key = self.name_to_key[name_lower]
            return {
                'key': key,
                **self.contacts[key]
            }
        
        # Partial match - find contacts that contain the name
        matches = []
        for indexed_name, key in self.name_to_key.items():
            if name_lower in indexed_name or indexed_name in name_lower:
                matches.append((key, indexed_name))
        
        if matches:
            # Return the best match (shortest name that contains the search term)
            best_match = min(matches, key=lambda x: len(x[1]))
            key = best_match[0]
            return {
                'key': key,
                **self.contacts[key]
            }
        
        return None
    
    def resolve_email_address(self, recipient: str) -> Tuple[str, str]:
        """
        Resolve recipient to email address and display name
        Returns: (email_address, display_name)
        """
        # If it's already an email address, return as-is
        if '@' in recipient and '.' in recipient:
            return recipient, recipient
        
        # Try to find contact by name
        contact = self.find_contact_by_name(recipient)
        if contact:
            return contact['email'], contact['name']
        
        # If not found, return original (might be a name without contact info)
        return recipient, recipient
    
    def get_group_emails(self, group_name: str) -> List[Tuple[str, str]]:
        """
        Get all email addresses for a group
        Returns: List of (email_address, display_name) tuples
        """
        group_name_lower = group_name.lower()
        
        if group_name_lower not in self.groups:
            return []
        
        emails = []
        contact_keys = self.groups[group_name_lower]
        
        for key in contact_keys:
            if key in self.contacts:
                contact = self.contacts[key]
                emails.append((contact['email'], contact['name']))
        
        return emails
    
    def add_contact(self, name: str, email: str, aliases: List[str] = None, relationship: str = "contact"):
        """Add a new contact"""
        key = name.lower().replace(' ', '')
        
        self.contacts[key] = {
            'name': name,
            'email': email,
            'aliases': aliases or [],
            'relationship': relationship
        }
        
        self._build_name_index()
        self.save_contacts()
        logger.info(f"Added contact: {name} ({email})")
    
    def save_contacts(self):
        """Save contacts to JSON file"""
        try:
            # Ensure directory exists
            self.contacts_file.parent.mkdir(parents=True, exist_ok=True)
            
            data = {
                'contacts': self.contacts,
                'groups': self.groups
            }
            
            with open(self.contacts_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
                
            logger.info(f"Saved {len(self.contacts)} contacts to {self.contacts_file}")
        except Exception as e:
            logger.error(f"Failed to save contacts: {e}")
    
    def list_contacts(self) -> List[Dict]:
        """List all contacts"""
        contacts_list = []
        for key, contact in self.contacts.items():
            contacts_list.append({
                'key': key,
                **contact
            })
        return contacts_list
    
    def search_contacts(self, query: str) -> List[Dict]:
        """Search contacts by name, email, or alias"""
        query_lower = query.lower()
        results = []
        
        for key, contact in self.contacts.items():
            # Search in name
            if query_lower in contact.get('name', '').lower():
                results.append({'key': key, **contact})
                continue
            
            # Search in email
            if query_lower in contact.get('email', '').lower():
                results.append({'key': key, **contact})
                continue
            
            # Search in aliases
            aliases = contact.get('aliases', [])
            if any(query_lower in alias.lower() for alias in aliases):
                results.append({'key': key, **contact})
                continue
        
        return results
    
    def get_contact_suggestions(self, partial_name: str) -> List[str]:
        """Get contact name suggestions for autocomplete"""
        partial_lower = partial_name.lower()
        suggestions = []
        
        for name in self.name_to_key.keys():
            if name.startswith(partial_lower):
                key = self.name_to_key[name]
                contact = self.contacts[key]
                suggestions.append(contact['name'])
        
        # Remove duplicates and sort
        return sorted(list(set(suggestions)))

# Global instance
contact_manager = ContactManager()