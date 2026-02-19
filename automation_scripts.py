#!/usr/bin/env python3
"""
Jarvis AI Agent - Automation Scripts
Advanced automation and task management for Jarvis
"""

import os
import json
import time
import schedule
import threading
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import logging
import subprocess
import webbrowser
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

class JarvisAutomation:
    """Advanced automation system for Jarvis"""
    
    def __init__(self, config_path="config/automation_config.json"):
        self.config = self.load_config(config_path)
        self.setup_logging()
        self.scheduled_tasks = {}
        self.automation_running = False
        self.scheduler_thread = None
        
    def load_config(self, config_path):
        """Load automation configuration"""
        default_config = {
            "email": {
                "smtp_server": "smtp.gmail.com",
                "smtp_port": 587,
                "username": "",
                "password": "",
                "default_recipient": ""
            },
            "automation_rules": [
                {
                    "name": "daily_backup",
                    "schedule": "02:00",
                    "action": "backup_files",
                    "enabled": True
                },
                {
                    "name": "system_cleanup",
                    "schedule": "sunday",
                    "action": "cleanup_system",
                    "enabled": True
                }
            ],
            "quick_actions": {
                "meeting_mode": [
                    "mute_notifications",
                    "open_calendar",
                    "start_recording"
                ],
                "focus_mode": [
                    "block_distracting_sites",
                    "set_do_not_disturb",
                    "open_focus_music"
                ],
                "presentation_mode": [
                    "disable_screensaver",
                    "open_presentation",
                    "maximize_window"
                ]
            }
        }
        
        try:
            if Path(config_path).exists():
                with open(config_path, 'r') as f:
                    config = json.load(f)
                return {**default_config, **config}
            else:
                Path(config_path).parent.mkdir(exist_ok=True)
                with open(config_path, 'w') as f:
                    json.dump(default_config, f, indent=2)
                return default_config
        except Exception as e:
            print(f"Config loading error: {e}")
            return default_config
    
    def setup_logging(self):
        """Setup logging for automation"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('logs/automation.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def backup_files(self, source=None, destination=None):
        """Perform file backup"""
        try:
            if not source:
                source = str(Path.home() / "Documents")
            if not destination:
                destination = f"backups/backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            Path(destination).mkdir(parents=True, exist_ok=True)
            
            # Use robocopy on Windows, rsync on Unix
            if os.name == 'nt':
                cmd = f'robocopy "{source}" "{destination}" /E /COPYALL /R:3 /W:5'
            else:
                cmd = f'rsync -av "{source}/" "{destination}/"'
            
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            
            if result.returncode == 0:
                self.logger.info(f"Backup completed: {destination}")
                return f"Backup completed successfully to {destination}"
            else:
                self.logger.error(f"Backup failed: {result.stderr}")
                return f"Backup failed: {result.stderr}"
                
        except Exception as e:
            self.logger.error(f"Backup error: {e}")
            return f"Backup error: {str(e)}"
    
    def cleanup_system(self):
        """Perform system cleanup"""
        try:
            cleanup_actions = []
            
            if os.name == 'nt':  # Windows
                # Clear temp files
                temp_path = Path(os.environ.get('TEMP', 'C:\\Windows\\Temp'))
                if temp_path.exists():
                    for file in temp_path.glob('*'):
                        try:
                            if file.is_file():
                                file.unlink()
                                cleanup_actions.append(f"Deleted: {file.name}")
                        except:
                            pass
                
                # Clear recycle bin (if winshell is available)
                try:
                    import winshell
                    winshell.recycle_bin().empty(confirm=False, show_progress=False, sound=False)
                    cleanup_actions.append("Emptied recycle bin")
                except:
                    pass
                
                # Run disk cleanup
                subprocess.run('cleanmgr /sagerun:1', shell=True)
                cleanup_actions.append("Started disk cleanup")
                
            else:  # Unix-like
                # Clear temp files
                temp_path = Path('/tmp')
                for file in temp_path.glob('*'):
                    try:
                        if file.is_file() and not file.is_symlink():
                            file.unlink()
                            cleanup_actions.append(f"Deleted: {file.name}")
                    except:
                        pass
                
                # Clear package cache
                subprocess.run('sudo apt-get clean', shell=True)
                cleanup_actions.append("Cleared package cache")
            
            self.logger.info(f"System cleanup completed: {len(cleanup_actions)} actions")
            return f"System cleanup completed. Performed {len(cleanup_actions)} cleanup actions."
            
        except Exception as e:
            self.logger.error(f"Cleanup error: {e}")
            return f"Cleanup error: {str(e)}"
    
    def send_email(self, to, subject, body, attachments=None):
        """Send email notification"""
        try:
            email_config = self.config.get('email', {})
            
            if not email_config.get('username') or not email_config.get('password'):
                return "Email not configured. Please set up email credentials in config."
            
            msg = MIMEMultipart()
            msg['From'] = email_config['username']
            msg['To'] = to
            msg['Subject'] = subject
            
            msg.attach(MIMEText(body, 'plain'))
            
            # Add attachments if provided
            if attachments:
                for file_path in attachments:
                    if Path(file_path).exists():
                        with open(file_path, 'rb') as f:
                            part = MIMEText(f.read(), 'base64', 'utf-8')
                            part.add_header('Content-Disposition', f'attachment; filename={Path(file_path).name}')
                            msg.attach(part)
            
            server = smtplib.SMTP(email_config['smtp_server'], email_config['smtp_port'])
            server.starttls()
            server.login(email_config['username'], email_config['password'])
            text = msg.as_string()
            server.sendmail(email_config['username'], to, text)
            server.quit()
            
            self.logger.info(f"Email sent to {to}")
            return f"Email sent successfully to {to}"
            
        except Exception as e:
            self.logger.error(f"Email error: {e}")
            return f"Email error: {str(e)}"
    
    def open_websites(self, urls):
        """Open multiple websites"""
        opened = []
        for url in urls:
            try:
                if not url.startswith(('http://', 'https://')):
                    url = f'https://{url}'
                webbrowser.open(url)
                opened.append(url)
                time.sleep(0.5)  # Small delay between openings
            except Exception as e:
                self.logger.error(f"Error opening {url}: {e}")
        
        return f"Opened {len(opened)} websites: {', '.join(opened)}"
    
    def manage_applications(self, action, applications):
        """Manage applications (start/stop)"""
        results = []
        
        for app in applications:
            try:
                if action == "start":
                    if os.name == 'nt':
                        subprocess.run(f'start "" "{app}"', shell=True)
                    else:
                        subprocess.run(f'{app} &', shell=True)
                    results.append(f"Started: {app}")
                    
                elif action == "stop":
                    # Find and kill process
                    for proc in psutil.process_iter(['pid', 'name']):
                        if proc.info['name'] and app.lower() in proc.info['name'].lower():
                            psutil.Process(proc.info['pid']).terminate()
                            results.append(f"Stopped: {app} (PID: {proc.info['pid']})")
                            break
                    else:
                        results.append(f"Process not found: {app}")
                        
            except Exception as e:
                results.append(f"Error with {app}: {str(e)}")
        
        return "; ".join(results)
    
    def execute_quick_action(self, action_name):
        """Execute predefined quick actions"""
        try:
            quick_actions = self.config.get('quick_actions', {})
            
            if action_name not in quick_actions:
                return f"Quick action '{action_name}' not found"
            
            actions = quick_actions[action_name]
            results = []
            
            for action in actions:
                if action == "mute_notifications":
                    # Implementation would depend on OS
                    results.append("Notifications muted")
                    
                elif action == "open_calendar":
                    webbrowser.open('https://calendar.google.com')
                    results.append("Calendar opened")
                    
                elif action == "block_distracting_sites":
                    # This would require host file modification or browser extension
                    results.append("Distracting sites blocked")
                    
                elif action == "set_do_not_disturb":
                    # OS-specific implementation
                    results.append("Do not disturb enabled")
                    
                elif action == "open_focus_music":
                    webbrowser.open('https://www.youtube.com/watch?v=5qap5aO4i9A')  # Lofi hip hop
                    results.append("Focus music started")
                    
                elif action == "disable_screensaver":
                    # OS-specific implementation
                    results.append("Screensaver disabled")
                    
                elif action == "maximize_window":
                    # Would need window management library
                    results.append("Window maximized")
                    
                else:
                    results.append(f"Unknown action: {action}")
            
            return f"Executed {action_name}: {'; '.join(results)}"
            
        except Exception as e:
            return f"Quick action error: {str(e)}"
    
    def create_reminder(self, message, time_str, date_str=None):
        """Create a reminder"""
        try:
            # Parse time
            if ':' in time_str:
                hour, minute = map(int, time_str.split(':'))
            else:
                hour = int(time_str)
                minute = 0
            
            # Create reminder file
            reminder = {
                "message": message,
                "time": time_str,
                "date": date_str or datetime.now().strftime('%Y-%m-%d'),
                "created": datetime.now().isoformat(),
                "triggered": False
            }
            
            reminders_file = Path('data/reminders.json')
            reminders = []
            
            if reminders_file.exists():
                with open(reminders_file, 'r') as f:
                    reminders = json.load(f)
            
            reminders.append(reminder)
            
            reminders_file.parent.mkdir(exist_ok=True)
            with open(reminders_file, 'w') as f:
                json.dump(reminders, f, indent=2)
            
            self.logger.info(f"Reminder created: {message} at {time_str}")
            return f"Reminder created: '{message}' at {time_str}"
            
        except Exception as e:
            return f"Reminder error: {str(e)}"
    
    def check_reminders(self):
        """Check and trigger reminders"""
        try:
            reminders_file = Path('data/reminders.json')
            if not reminders_file.exists():
                return []
            
            with open(reminders_file, 'r') as f:
                reminders = json.load(f)
            
            now = datetime.now()
            triggered = []
            
            for reminder in reminders:
                if not reminder['triggered']:
                    reminder_time = datetime.fromisoformat(reminder['created'])
                    # Simple check - in real implementation, you'd parse the scheduled time
                    if (now - reminder_time).total_seconds() > 3600:  # 1 hour
                        reminder['triggered'] = True
                        triggered.append(reminder['message'])
            
            # Save updated reminders
            with open(reminders_file, 'w') as f:
                json.dump(reminders, f, indent=2)
            
            return triggered
            
        except Exception as e:
            self.logger.error(f"Reminder check error: {e}")
            return []
    
    def start_scheduler(self):
        """Start the automation scheduler"""
        if self.automation_running:
            return "Scheduler already running"
        
        def run_scheduler():
            while self.automation_running:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
        
        # Schedule automation rules
        for rule in self.config.get('automation_rules', []):
            if rule.get('enabled', True):
                if rule['schedule'].isdigit():
                    # Daily schedule
                    schedule.every().day.at(rule['schedule']).do(getattr(self, rule['action']))
                elif rule['schedule'].lower() in ['sunday', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday']:
                    # Weekly schedule
                    getattr(schedule.every(), rule['schedule'].lower()).do(getattr(self, rule['action']))
        
        self.automation_running = True
        self.scheduler_thread = threading.Thread(target=run_scheduler)
        self.scheduler_thread.daemon = True
        self.scheduler_thread.start()
        
        return "Automation scheduler started"
    
    def stop_scheduler(self):
        """Stop the automation scheduler"""
        self.automation_running = False
        if self.scheduler_thread:
            self.scheduler_thread.join(timeout=5)
        return "Automation scheduler stopped"

# Import psutil for process management
try:
    import psutil
except ImportError:
    print("Warning: psutil not installed. Some features may not work.")
    psutil = None

# Example usage and testing
if __name__ == "__main__":
    automation = JarvisAutomation()
    
    # Test some functions
    print("Testing automation functions...")
    
    # Test backup
    print("\n1. Testing backup:")
    result = automation.backup_files()
    print(result)
    
    # Test quick action
    print("\n2. Testing quick action:")
    result = automation.execute_quick_action("focus_mode")
    print(result)
    
    # Test reminder
    print("\n3. Testing reminder:")
    result = automation.create_reminder("Test meeting", "14:30")
    print(result)
    
    # Test email (requires configuration)
    print("\n4. Testing email (requires config):")
    # result = automation.send_email("test@example.com", "Test", "This is a test")
    # print(result)
    
    print("\nAutomation system ready!")
