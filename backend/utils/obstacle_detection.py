#!/usr/bin/env python3
"""LunarBot Script 3: Obstacle Detection Helper"""
import numpy as np

def detect_obstacles(lidar_data, threshold=0.5):
    """Detect obstacles from LiDAR data"""
    obstacles = []
    for i, distance in enumerate(lidar_data):
        if distance < threshold and not np.isinf(distance):
            angle = i * (2 * np.pi / len(lidar_data))
            obstacles.append({'angle': angle, 'distance': distance, 'id': i})
    return obstacles

def cluster_obstacles(obstacles, angular_tolerance=0.1):
    """Cluster nearby obstacles"""
    if not obstacles:
        return []
    clusters = [[obstacles[0]]]
    for obs in obstacles[1:]:
        if abs(obs['angle'] - clusters[-1][-1]['angle']) < angular_tolerance:
            clusters[-1].append(obs)
        else:
            clusters.append([obs])
    return clusters

if __name__ == '__main__':
    print('Obstacle Detection Helper initialized')
