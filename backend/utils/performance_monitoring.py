#!/usr/bin/env python3
"""LunarBot Script 6: Performance Monitoring Helper"""

class PerformanceMonitor:
    def __init__(self):
        self.metrics = {}
    
    def record_metric(self, name, value):
        """Record a metric value"""
        if name not in self.metrics:
            self.metrics[name] = []
        self.metrics[name].append(value)
    
    def get_average(self, name):
        """Get average value of metric"""
        if name in self.metrics and len(self.metrics[name]) > 0:
            return sum(self.metrics[name]) / len(self.metrics[name])
        return 0
    
    def get_max(self, name):
        """Get maximum value of metric"""
        if name in self.metrics and len(self.metrics[name]) > 0:
            return max(self.metrics[name])
        return 0
    
    def get_min(self, name):
        """Get minimum value of metric"""
        if name in self.metrics and len(self.metrics[name]) > 0:
            return min(self.metrics[name])
        return 0
    
    def reset(self):
        """Reset all metrics"""
        self.metrics = {}

if __name__ == '__main__':
    print('Performance Monitoring Helper initialized')
