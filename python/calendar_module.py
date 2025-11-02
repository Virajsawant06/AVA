"""
Calendar Module for AVA Voice Assistant
Calendar event creation and management with natural language date/time parsing
Optimized for 8GB systems with memory-efficient processing
"""
import logging
import asyncio
import time
import subprocess
import platform
from typing import Dict, Any, Optional, List, Tuple
from dataclasses import dataclass
from datetime import datetime, timedelta, date, time
import re
import json
import os

from config import get_config

# Configure logging
logger = logging.getLogger(__name__)

# Load configuration
config = get_config()

@dataclass
class Event:
    """Calendar event structure"""
    title: str
    start_time: datetime
    end_time: datetime
    description: Optional[str] = None
    location: Optional[str] = None
    created_at: Optional[datetime] = None
    event_id: Optional[str] = None

@dataclass
class EventCreateResult:
    """Event creation result"""
    success: bool
    message: str
    event: Optional[Event] = None
    error_code: Optional[str] = None

class CalendarError(Exception):
    """Exception for calendar operations"""
    pass

class CalendarModule:
    """
    Calendar event creation and management module
    Features:
    - Natural language date/time parsing
    - System calendar integration
    - Event conflict detection
    - Cross-platform calendar support
    """
    
    def __init__(self):
        self.calendar_config = config.get("calendar", {})
        self._system_type = platform.system().lower()
        self._default_duration_minutes = self.calendar_config.get("default_duration_minutes", 60)
        
        # Date/time parsing patterns
        self._date_patterns = {
            "today": lambda: datetime.now().date(),
            "tomorrow": lambda: (datetime.now() + timedelta(days=1)).date(),
            "yesterday": lambda: (datetime.now() - timedelta(days=1)).date(),
            "next week": lambda: (datetime.now() + timedelta(weeks=1)).date(),
            "next monday": lambda: self._get_next_weekday(0),
            "next tuesday": lambda: self._get_next_weekday(1),
            "next wednesday": lambda: self._get_next_weekday(2),
            "next thursday": lambda: self._get_next_weekday(3),
            "next friday": lambda: self._get_next_weekday(4),
            "next saturday": lambda: self._get_next_weekday(5),
            "next sunday": lambda: self._get_next_weekday(6)
        }
        
        # Time parsing patterns
        self._time_patterns = [
            r"(\d{1,2}):(\d{2})\s*(am|pm)?",  # 2:30 PM, 14:30
            r"(\d{1,2})\s*(am|pm)",          # 2 PM
            r"(\d{1,2})\s*o'clock",          # 2 o'clock
            r"noon",                         # noon
            r"midnight"                      # midnight
        ]
        
        # Date parsing patterns (MM/DD/YYYY, DD/MM/YYYY, etc.)
        self._date_regex_patterns = [
            r"(\d{1,2})/(\d{1,2})/(\d{4})",     # MM/DD/YYYY or DD/MM/YYYY
            r"(\d{1,2})-(\d{1,2})-(\d{4})",     # MM-DD-YYYY or DD-MM-YYYY
            r"(\d{4})-(\d{1,2})-(\d{1,2})",     # YYYY-MM-DD
            r"(\d{1,2})\s+(january|february|march|april|may|june|july|august|september|october|november|december)\s+(\d{4})",  # DD Month YYYY
            r"(january|february|march|april|may|june|july|august|september|october|november|december)\s+(\d{1,2}),?\s+(\d{4})"   # Month DD, YYYY
        ]
        
        # Month name to number mapping
        self._month_names = {
            "january": 1, "february": 2, "march": 3, "april": 4,
            "may": 5, "june": 6, "july": 7, "august": 8,
            "september": 9, "october": 10, "november": 11, "december": 12
        }
    
    def _get_next_weekday(self, weekday: int) -> date:
        """Get the date of the next occurrence of a specific weekday (0=Monday, 6=Sunday)"""
        today = datetime.now().date()
        days_ahead = weekday - today.weekday()
        if days_ahead <= 0:  # Target day already happened this week
            days_ahead += 7
        return today + timedelta(days=days_ahead)
    
    def parse_datetime(self, date_str: str, time_str: str) -> datetime:
        """
        Parse natural language date and time strings into datetime object
        Args:
            date_str: Date string (e.g., "tomorrow", "2024-01-15", "next friday")
            time_str: Time string (e.g., "2 PM", "14:30", "2:30 PM")
        """
        try:
            # Parse date
            parsed_date = self._parse_date(date_str.lower().strip())
            
            # Parse time
            parsed_time = self._parse_time(time_str.lower().strip())
            
            # Combine date and time
            return datetime.combine(parsed_date, parsed_time)
            
        except Exception as e:
            logger.error(f"Failed to parse datetime '{date_str}' '{time_str}': {e}")
            raise CalendarError(f"Could not parse date/time: {e}")
    
    def _parse_date(self, date_str: str) -> date:
        """Parse date string into date object"""
        # Check named patterns first
        for pattern, func in self._date_patterns.items():
            if pattern in date_str:
                return func()
        
        # Check regex patterns
        for pattern in self._date_regex_patterns:
            match = re.search(pattern, date_str, re.IGNORECASE)
            if match:
                groups = match.groups()
                
                if pattern.startswith(r"(\d{4})"):  # YYYY-MM-DD format
                    year, month, day = int(groups[0]), int(groups[1]), int(groups[2])
                elif any(month_name in pattern for month_name in self._month_names.keys()):
                    # Handle month name patterns
                    if groups[0].isdigit():  # DD Month YYYY
                        day, month_name, year = int(groups[0]), groups[1].lower(), int(groups[2])
                    else:  # Month DD, YYYY
                        month_name, day, year = groups[0].lower(), int(groups[1]), int(groups[2])
                    month = self._month_names[month_name]
                else:  # MM/DD/YYYY or DD/MM/YYYY
                    # Assume MM/DD/YYYY format (US standard)
                    month, day, year = int(groups[0]), int(groups[1]), int(groups[2])
                
                try:
                    return date(year, month, day)
                except ValueError as e:
                    # Try DD/MM/YYYY if MM/DD/YYYY failed
                    if not any(month_name in pattern for month_name in self._month_names.keys()):
                        try:
                            day, month, year = int(groups[0]), int(groups[1]), int(groups[2])
                            return date(year, month, day)
                        except ValueError:
                            pass
                    raise CalendarError(f"Invalid date: {e}")
        
        # If no pattern matches, try to parse as today
        if not date_str or date_str in ["today", "now"]:
            return datetime.now().date()
        
        raise CalendarError(f"Could not parse date: {date_str}")
    
    def _parse_time(self, time_str: str) -> time:
        """Parse time string into time object"""
        # Handle special cases
        if "noon" in time_str:
            return time(12, 0)
        if "midnight" in time_str:
            return time(0, 0)
        
        # Try regex patterns
        for pattern in self._time_patterns:
            match = re.search(pattern, time_str)
            if match:
                groups = match.groups()
                
                if pattern == r"(\d{1,2}):(\d{2})\s*(am|pm)?":
                    hour, minute = int(groups[0]), int(groups[1])
                    am_pm = groups[2] if groups[2] else None
                    
                    if am_pm:
                        if am_pm.lower() == "pm" and hour != 12:
                            hour += 12
                        elif am_pm.lower() == "am" and hour == 12:
                            hour = 0
                    
                    return time(hour, minute)
                
                elif pattern == r"(\d{1,2})\s*(am|pm)":
                    hour = int(groups[0])
                    am_pm = groups[1].lower()
                    
                    if am_pm == "pm" and hour != 12:
                        hour += 12
                    elif am_pm == "am" and hour == 12:
                        hour = 0
                    
                    return time(hour, 0)
                
                elif pattern == r"(\d{1,2})\s*o'clock":
                    hour = int(groups[0])
                    # Assume PM if hour is between 1-11, AM if 12
                    if 1 <= hour <= 11:
                        hour += 12  # Assume afternoon
                    return time(hour, 0)
        
        # Default fallback - try to parse as hour only
        try:
            hour = int(time_str)
            if 1 <= hour <= 12:
                # Assume PM for business hours
                if hour != 12:
                    hour += 12
            return time(hour, 0)
        except ValueError:
            pass
        
        raise CalendarError(f"Could not parse time: {time_str}")
    
    async def create_event(self, title: str, date_str: str, time_str: str, 
                          duration_minutes: Optional[int] = None,
                          description: Optional[str] = None,
                          location: Optional[str] = None) -> EventCreateResult:
        """
        Create a calendar event
        Args:
            title: Event title
            date_str: Date string (natural language)
            time_str: Time string (natural language)
            duration_minutes: Event duration in minutes
            description: Event description
            location: Event location
        """
        try:
            # Parse date and time
            start_time = self.parse_datetime(date_str, time_str)
            
            # Calculate end time
            duration = duration_minutes or self._default_duration_minutes
            end_time = start_time + timedelta(minutes=duration)
            
            # Create event object
            event = Event(
                title=title,
                start_time=start_time,
                end_time=end_time,
                description=description,
                location=location,
                created_at=datetime.utcnow()
            )
            
            # Check for conflicts
            conflicts = await self._check_conflicts(event)
            if conflicts:
                logger.warning(f"Event conflicts detected: {len(conflicts)} overlapping events")
            
            # Create event in system calendar
            success = await self._create_system_event(event)
            
            if success:
                logger.info(f"Calendar event created: {title} on {start_time}")
                return EventCreateResult(
                    success=True,
                    message=f"Event '{title}' scheduled for {start_time.strftime('%B %d, %Y at %I:%M %p')}",
                    event=event
                )
            else:
                return EventCreateResult(
                    success=False,
                    message="Failed to create event in system calendar",
                    error_code="SYSTEM_CALENDAR_ERROR"
                )
                
        except CalendarError as e:
            logger.error(f"Calendar event creation failed: {e}")
            return EventCreateResult(
                success=False,
                message=str(e),
                error_code="CALENDAR_ERROR"
            )
        except Exception as e:
            logger.error(f"Unexpected error creating event: {e}")
            return EventCreateResult(
                success=False,
                message=f"Unexpected error: {e}",
                error_code="UNEXPECTED_ERROR"
            )
    
    async def _check_conflicts(self, event: Event) -> List[Event]:
        """Check for conflicting events (placeholder implementation)"""
        # This would integrate with system calendar to check for conflicts
        # For now, return empty list (no conflicts)
        return []
    
    async def _create_system_event(self, event: Event) -> bool:
        """Create event in system calendar application"""
        try:
            if self._system_type == "windows":
                return await self._create_windows_event(event)
            elif self._system_type == "darwin":  # macOS
                return await self._create_macos_event(event)
            elif self._system_type == "linux":
                return await self._create_linux_event(event)
            else:
                logger.warning(f"Unsupported system type: {self._system_type}")
                return False
                
        except Exception as e:
            logger.error(f"System calendar integration failed: {e}")
            return False
    
    async def _create_windows_event(self, event: Event) -> bool:
        """Create event in Windows Calendar using PowerShell"""
        try:
            # PowerShell script to create calendar event
            ps_script = f"""
$start = [DateTime]::Parse("{event.start_time.isoformat()}")
$end = [DateTime]::Parse("{event.end_time.isoformat()}")

$outlook = New-Object -ComObject Outlook.Application
$appointment = $outlook.CreateItem(1)  # olAppointmentItem
$appointment.Subject = "{event.title}"
$appointment.Start = $start
$appointment.End = $end
$appointment.Body = "{event.description or ''}"
$appointment.Location = "{event.location or ''}"
$appointment.Save()
"""
            
            # Execute PowerShell script
            process = await asyncio.create_subprocess_exec(
                "powershell", "-Command", ps_script,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await process.communicate()
            
            if process.returncode == 0:
                logger.info("Windows calendar event created successfully")
                return True
            else:
                logger.error(f"PowerShell error: {stderr.decode()}")
                return False
                
        except Exception as e:
            logger.error(f"Windows calendar integration failed: {e}")
            return False
    
    async def _create_macos_event(self, event: Event) -> bool:
        """Create event in macOS Calendar using AppleScript"""
        try:
            # AppleScript to create calendar event
            applescript = f'''
tell application "Calendar"
    tell calendar "Calendar"
        make new event with properties {{
            summary:"{event.title}",
            start date:date "{event.start_time.strftime('%m/%d/%Y %I:%M:%S %p')}",
            end date:date "{event.end_time.strftime('%m/%d/%Y %I:%M:%S %p')}",
            description:"{event.description or ''}",
            location:"{event.location or ''}"
        }}
    end tell
end tell
'''
            
            # Execute AppleScript
            process = await asyncio.create_subprocess_exec(
                "osascript", "-e", applescript,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await process.communicate()
            
            if process.returncode == 0:
                logger.info("macOS calendar event created successfully")
                return True
            else:
                logger.error(f"AppleScript error: {stderr.decode()}")
                return False
                
        except Exception as e:
            logger.error(f"macOS calendar integration failed: {e}")
            return False
    
    async def _create_linux_event(self, event: Event) -> bool:
        """Create event in Linux calendar (Evolution, KDE, etc.)"""
        try:
            # Try to create .ics file and import it
            ics_content = self._generate_ics_content(event)
            
            # Write to temporary file
            import tempfile
            with tempfile.NamedTemporaryFile(mode='w', suffix='.ics', delete=False) as f:
                f.write(ics_content)
                ics_file = f.name
            
            # Try to open with default calendar application
            process = await asyncio.create_subprocess_exec(
                "xdg-open", ics_file,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await process.communicate()
            
            # Clean up temporary file
            os.unlink(ics_file)
            
            if process.returncode == 0:
                logger.info("Linux calendar event created successfully")
                return True
            else:
                logger.error(f"xdg-open error: {stderr.decode()}")
                return False
                
        except Exception as e:
            logger.error(f"Linux calendar integration failed: {e}")
            return False
    
    def _generate_ics_content(self, event: Event) -> str:
        """Generate ICS (iCalendar) content for the event"""
        ics_content = f"""BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//AVA Voice Assistant//Calendar Module//EN
BEGIN:VEVENT
UID:{event.event_id or f"ava-{int(time.time())}"}@ava-assistant
DTSTART:{event.start_time.strftime('%Y%m%dT%H%M%S')}
DTEND:{event.end_time.strftime('%Y%m%dT%H%M%S')}
SUMMARY:{event.title}
DESCRIPTION:{event.description or ''}
LOCATION:{event.location or ''}
CREATED:{datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')}
END:VEVENT
END:VCALENDAR"""
        return ics_content
    
    async def get_events(self, start_date: Optional[date] = None, 
                        end_date: Optional[date] = None) -> List[Event]:
        """
        Get calendar events for a date range
        Args:
            start_date: Start date for event search
            end_date: End date for event search
        """
        # Placeholder implementation - would integrate with system calendar
        # For now, return empty list
        logger.info(f"Getting events from {start_date} to {end_date}")
        return []
    
    def get_status(self) -> Dict[str, Any]:
        """Get calendar module status"""
        return {
            "system_type": self._system_type,
            "default_duration_minutes": self._default_duration_minutes,
            "calendar_integration": self._system_type in ["windows", "darwin", "linux"],
            "supported_date_formats": [
                "today, tomorrow, next week",
                "MM/DD/YYYY, DD/MM/YYYY, YYYY-MM-DD",
                "Month DD, YYYY",
                "next [weekday]"
            ],
            "supported_time_formats": [
                "HH:MM AM/PM",
                "H AM/PM",
                "HH:MM (24-hour)",
                "noon, midnight"
            ]
        }

# Global calendar module instance
calendar_module = CalendarModule()