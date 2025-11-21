#!/usr/bin/env python3
"""
LunarBot Navigation Demo - Console-based autonomous mission execution
Demonstrates bot traversal through terrain with real-time position/status updates
"""

import time, math, random, numpy as np, sys
from dataclasses import dataclass
from enum import Enum

class BotState(Enum):
    IDLE = "IDLE"
    NAVIGATING = "NAVIGATING"
    ANALYZING = "ANALYZING"
    COMPLETE = "COMPLETE"
    ERROR = "ERROR"

@dataclass
class Position:
    x: float
    y: float
    
    def distance_to(self, other):
        return math.sqrt((self.x - other.x)**2 + (self.y - other.y)**2)
    
    def __str__(self):
        return f"({self.x:.1f}, {self.y:.1f})"

@dataclass
class Waypoint:
    pos: Position
    description: str

class LunarBotDemo:
    def __init__(self):
        self.position = Position(0, 0)
        self.target = Position(100, 100)
        self.velocity = 2.0
        self.heading = 0
        self.battery = 100.0
        self.state = BotState.IDLE
        self.mission_progress = 0
        self.waypoints = []
        self.observations = []
    
    def print_bot_figure(self):
        states = {
            BotState.IDLE: "🤖",
            BotState.NAVIGATING: "🚀",
            BotState.ANALYZING: "🔍",
            BotState.COMPLETE: "✅",
            BotState.ERROR: "⚠️"
        }
        print(f"   {states[self.state]}")
    
    def display_status(self):
        print(f"\n{'='*60}")
        print(f"LunarBot Navigation Demo - Mission Control Panel")
        print(f"{'='*60}")
        self.print_bot_figure()
        print(f"Position:        {self.position}")
        print(f"Target:          {self.target}")
        print(f"Distance to Target: {self.position.distance_to(self.target):.2f} units")
        print(f"Heading:         {math.degrees(self.heading):.1f}°")
        print(f"Battery Level:   {self.battery:.1f}%")
        print(f"State:           {self.state.value}")
        print(f"Mission Progress: {self.mission_progress:.1f}%")
        print(f"Waypoints Reached: {len([w for w in self.waypoints if w])}")
        print(f"Observations:    {len(self.observations)}")
        print(f"{'='*60}\n")
    
    def generate_terrain(self):
        print("🌍 Generating lunar terrain...")
        self.waypoints = [
            Waypoint(Position(25, 25), "Base Camp Alpha"),
            Waypoint(Position(50, 30), "Crater Ridge"),
            Waypoint(Position(75, 60), "Valley Pass"),
            Waypoint(Position(90, 90), "Summit Peak")
        ]
        print(f"✓ Generated {len(self.waypoints)} waypoints")
        for wp in self.waypoints:
            print(f"  - {wp.description} at {wp.pos}")
    
    def start_mission(self):
        self.state = BotState.NAVIGATING
        self.display_status()
        print("🎯 Mission started: Navigate to target and gather observations")
    
    def navigate_step(self):
        if self.position.distance_to(self.target) < 2:
            self.state = BotState.COMPLETE
            return True
        
        distance = self.position.distance_to(self.target)
        target_heading = math.atan2(self.target.y - self.position.y, self.target.x - self.position.x)
        heading_diff = target_heading - self.heading
        
        if heading_diff > math.pi:
            heading_diff -= 2 * math.pi
        elif heading_diff < -math.pi:
            heading_diff += 2 * math.pi
        
        rotation_speed = 0.1
        self.heading += np.sign(heading_diff) * min(rotation_speed, abs(heading_diff))
        
        if abs(heading_diff) < 0.2:
            self.position.x += math.cos(self.heading) * self.velocity
            self.position.y += math.sin(self.heading) * self.velocity
        
        battery_drain = 0.15 + random.uniform(0, 0.05)
        self.battery = max(0, self.battery - battery_drain)
        
        self.mission_progress = min(100, (1 - distance / 141.4) * 100)
        
        for wp in self.waypoints:
            if wp and self.position.distance_to(wp.pos) < 3:
                self.observations.append(f"Reached {wp.description}")
                wp = None
        
        if random.random() < 0.1:
            observation = random.choice([
                "Rock formation detected",
                "Dust storm warning",
                "Interesting mineral deposit",
                "Equipment status nominal",
                "Solar radiation spike"
            ])
            self.observations.append(observation)
        
        return False
    
    def run_autonomous_mission(self, steps=30):
        self.generate_terrain()
        self.start_mission()
        
        for step in range(steps):
            self.display_status()
            
            if self.battery <= 5:
                print("⚠️ CRITICAL: Battery critically low!")
                self.state = BotState.ERROR
                break
            
            if self.navigate_step():
                break
            
            if len(self.observations) > 0:
                print("📡 Recent Observations:")
                for obs in self.observations[-3:]:
                    print(f"   • {obs}")
            
            time.sleep(0.5)
        
        self.display_status()
        
        if self.state == BotState.COMPLETE:
            print("🎉 MISSION COMPLETE! Target reached successfully!")
            print(f"Final Statistics:")
            print(f"  • Total Distance: {141.4:.1f} units")
            print(f"  • Battery Remaining: {self.battery:.1f}%")
            print(f"  • Observations Logged: {len(self.observations)}")
            print(f"  • Waypoints Explored: {len([w for w in self.waypoints if w])}")
        elif self.state == BotState.ERROR:
            print("❌ MISSION FAILED: Critical system error")

def main():
    print("""
    ╔════════════════════════════════════════════════════╗
    ║        LunarBot Navigation Autonomous Demo         ║
    ║     Simulating rover movement on lunar surface     ║
    ╚════════════════════════════════════════════════════╝
    """)
    
    demo = LunarBotDemo()
    demo.run_autonomous_mission(steps=40)
    
    print("\n📊 Final Observation Log:")
    for i, obs in enumerate(demo.observations, 1):
        print(f"  {i:2d}. {obs}")

if __name__ == "__main__":
    main()
