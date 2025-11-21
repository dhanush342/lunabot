#!/usr/bin/env python3
"""LunarBot Script 4: Battery Management Helper"""

class BatteryManager:
    def __init__(self, capacity=100):
        self.capacity = capacity
        self.current_level = capacity
        self.drain_rate = 0.1  # percent per second
    
    def drain(self, amount):
        """Drain battery by amount"""
        self.current_level = max(0, self.current_level - amount)
    
    def charge(self, amount):
        """Charge battery by amount"""
        self.current_level = min(self.capacity, self.current_level + amount)
    
    def get_level(self):
        """Get current battery level"""
        return self.current_level
    
    def is_critical(self):
        """Check if battery is critical"""
        return self.current_level < 10
    
    def estimate_runtime(self, speed=1.0):
        """Estimate runtime at given speed"""
        return self.current_level / (self.drain_rate * speed)

if __name__ == '__main__':
    print('Battery Management Helper initialized')
