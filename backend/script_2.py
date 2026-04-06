#!/usr/bin/env python3
"""LunarBot Script 2: Path Planning Helper"""
import math
import numpy as np

def calculate_path_distance(points):
    """Calculate total distance of path using NumPy vectorization"""
    if len(points) < 2:
        return 0
    pts = np.array(points)
    # Calculate point-to-point differences and their Euclidean norms
    return float(np.sum(np.linalg.norm(np.diff(pts, axis=0), axis=1)))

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
