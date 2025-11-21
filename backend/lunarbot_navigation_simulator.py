#!/usr/bin/env python3
"""
LunarBot Navigation Simulator with Visual Bot Figure
Interactive simulation with safe path navigation
"""

import pygame, math, random, numpy as np, json, time
from typing import List, Tuple
from dataclasses import dataclass

@dataclass
class Point:
    x: float
    y: float

@dataclass
class Obstacle:
    x: float
    y: float
    radius: float
    obstacle_type: str

@dataclass
class SafePath:
    start_x: float
    start_y: float
    end_x: float
    end_y: float
    width: float
    safety_score: float

class LunarBot:
    def __init__(self, x: float = 0, y: float = 0, theta: float = 0):
        self.position = Point(x, y)
        self.theta = theta
        self.speed = 0.0
        self.angular_speed = 0.0
        self.battery_level = 100.0
        self.status = "idle"
        self.target_position = None
        self.path_to_target = []
        self.size = 15
        self.color = (0, 150, 255)
        self.direction_color = (255, 255, 0)
        self.max_speed = 2.0
        self.max_angular_speed = 1.5
        self.acceleration = 0.1
        self.angular_acceleration = 0.2
    
    def update(self, dt: float):
        self.position.x += self.speed * math.cos(self.theta) * dt
        self.position.y += self.speed * math.sin(self.theta) * dt
        self.theta += self.angular_speed * dt
        self.theta = self.theta % (2 * math.pi)
        if abs(self.speed) > 0.01 or abs(self.angular_speed) > 0.01:
            self.battery_level -= 0.1 * dt
            self.battery_level = max(0, self.battery_level)
        
        if self.target_position:
            distance = math.sqrt(
                (self.position.x - self.target_position.x) ** 2 + 
                (self.position.y - self.target_position.y) ** 2
            )
            if distance < 5:
                self.target_position = None
                self.path_to_target = []
                self.status = "idle"
    
    def move_forward(self, dt: float):
        self.speed = min(self.speed + self.acceleration * dt, self.max_speed)
        self.status = "moving"
    
    def move_backward(self, dt: float):
        self.speed = max(self.speed - self.acceleration * dt, -self.max_speed)
        self.status = "moving"
    
    def turn_left(self, dt: float):
        self.angular_speed = min(self.angular_speed + self.angular_acceleration * dt, self.max_angular_speed)
        self.status = "moving"
    
    def turn_right(self, dt: float):
        self.angular_speed = max(self.angular_speed - self.angular_acceleration * dt, -self.max_angular_speed)
        self.status = "moving"
    
    def stop(self):
        self.speed = 0.0
        self.angular_speed = 0.0
        self.status = "stopped"
    
    def navigate_to(self, target_x: float, target_y: float, safe_paths: List[SafePath]):
        self.target_position = Point(target_x, target_y)
        self.path_to_target = self.find_safe_path(safe_paths)
        self.status = "navigating"
    
    def find_safe_path(self, safe_paths: List[SafePath]) -> List[Point]:
        if not safe_paths:
            return [self.target_position] if self.target_position else []
        best_path = None
        min_distance = float('inf')
        for path in safe_paths:
            dist_to_start = math.sqrt(
                (self.position.x - path.start_x) ** 2 + 
                (self.position.y - path.start_y) ** 2
            )
            if dist_to_start < min_distance and path.safety_score > 0.7:
                min_distance = dist_to_start
                best_path = path
        if best_path:
            return [
                Point(best_path.start_x, best_path.start_y),
                Point(best_path.end_x, best_path.end_y),
                self.target_position
            ]
        return [self.target_position] if self.target_position else []
    
    def draw(self, screen: pygame.Surface, camera_offset: Tuple[float, float]):
        screen_x = self.position.x - camera_offset[0]
        screen_y = self.position.y - camera_offset[1]
        pygame.draw.circle(screen, self.color, (int(screen_x), int(screen_y)), self.size)
        direction_x = screen_x + self.size * math.cos(self.theta)
        direction_y = screen_y + self.size * math.sin(self.theta)
        pygame.draw.line(screen, self.direction_color, (int(screen_x), int(screen_y)), (int(direction_x), int(direction_y)), 3)

class TerrainGenerator:
    def __init__(self, width: int, height: int):
        self.width = width
        self.height = height
        self.obstacles = []
        self.safe_paths = []
        self.generate_terrain()
    
    def generate_terrain(self):
        for _ in range(20):
            self.obstacles.append(Obstacle(
                x=random.uniform(50, self.width - 50),
                y=random.uniform(50, self.height - 50),
                radius=random.uniform(10, 30),
                obstacle_type=random.choice(['rock', 'crater', 'boulder'])
            ))
        for _ in range(8):
            start_x = random.uniform(50, self.width - 50)
            start_y = random.uniform(50, self.height - 50)
            angle = random.uniform(0, 2 * math.pi)
            length = random.uniform(100, 200)
            end_x = start_x + length * math.cos(angle)
            end_y = start_y + length * math.sin(angle)
            end_x = max(50, min(self.width - 50, end_x))
            end_y = max(50, min(self.height - 50, end_y))
            self.safe_paths.append(SafePath(
                start_x=start_x, start_y=start_y, end_x=end_x, end_y=end_y,
                width=random.uniform(20, 40), safety_score=random.uniform(0.6, 1.0)
            ))

def main():
    pygame.init()
    clock = pygame.time.Clock()
    screen = pygame.display.set_mode((1200, 800))
    pygame.display.set_caption("LunarBot Navigation Simulator")
    
    terrain = TerrainGenerator(1200 * 2, 800 * 2)
    bot = LunarBot(600, 400)
    camera_x, camera_y = 0, 0
    running = True
    
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
        
        keys = pygame.key.get_pressed()
        dt = 0.016
        if keys[pygame.K_w]: bot.move_forward(dt)
        elif keys[pygame.K_s]: bot.move_backward(dt)
        if keys[pygame.K_a]: bot.turn_left(dt)
        elif keys[pygame.K_d]: bot.turn_right(dt)
        if keys[pygame.K_SPACE]: bot.stop()
        
        bot.update(dt)
        camera_x = bot.position.x - 600
        camera_y = bot.position.y - 400
        
        screen.fill((50, 50, 50))
        bot.draw(screen, (camera_x, camera_y))
        pygame.display.flip()
        clock.tick(60)
    
    pygame.quit()

if __name__ == "__main__":
    main()
