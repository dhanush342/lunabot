#!/usr/bin/env python3
"""LunarBot Script 8: Configuration Manager"""
import json
import os

class ConfigManager:
    def __init__(self, config_file='lunarbot_config.json'):
        self.config_file = config_file
        self.config = {}
        self.load_config()
    
    def load_config(self):
        \"\"\"Load configuration from file\"\"\"
        try:
            with open(self.config_file, 'r') as f:
                self.config = json.load(f)
        except FileNotFoundError:
            # Default configuration
            self.config = {
                'max_speed': 1.0,
                'battery_capacity': 100,
                'timeout': 30,
                'port': 5000,
                'host': '0.0.0.0'
            }
            self.save_config()
    
    def save_config(self):
        \"\"\"Save configuration to file\"\"\"
        with open(self.config_file, 'w') as f:
            json.dump(self.config, f, indent=2)
    
    def get(self, key, default=None):
        \"\"\"Get configuration value\"\"\"
        return self.config.get(key, default)
    
    def set(self, key, value):
        \"\"\"Set configuration value\"\"\"
        self.config[key] = value
        self.save_config()

if __name__ == '__main__':
    print('Configuration Manager initialized')
