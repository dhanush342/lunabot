#!/usr/bin/env python3
"""LunarBot Script 5: Data Logging Helper"""
import json
from datetime import datetime

class DataLogger:
    def __init__(self, filename='lunarbot_log.json'):
        self.filename = filename
        self.logs = []
    
    def log_event(self, event_type, data):
        """Log an event with timestamp"""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'type': event_type,
            'data': data
        }
        self.logs.append(log_entry)
    
    def save_logs(self):
        """Save logs to file"""
        with open(self.filename, 'w') as f:
            json.dump(self.logs, f, indent=2)
    
    def clear_logs(self):
        """Clear all logs"""
        self.logs = []
    
    def get_events_by_type(self, event_type):
        """Get all events of specific type"""
        return [log for log in self.logs if log['type'] == event_type]

if __name__ == '__main__':
    print('Data Logging Helper initialized')
