#!/usr/bin/env python3
"""LunarBot Script 2: Path Planning Helper"""
import math

def calculate_path_distance(points):
    """Calculate total distance of path"""
    if len(points) < 2:
        return 0
    total = 0
    for i in range(len(points) - 1):
        dx = points[i+1][0] - points[i][0]
        dy = points[i+1][1] - points[i][1]
        total += math.sqrt(dx**2 + dy**2)
    return total

def optimize_waypoints(waypoints, max_distance=10):
    """Remove redundant waypoints"""
    if len(waypoints) <= 2:
        return waypoints
    optimized = [waypoints[0]]
    for wp in waypoints[1:]:
        dist = math.sqrt((wp[0]-optimized[-1][0])**2 + (wp[1]-optimized[-1][1])**2)
        if dist > max_distance:
            optimized.append(wp)
    return optimized

if __name__ == '__main__':
    print('Path Planning Helper initialized')
