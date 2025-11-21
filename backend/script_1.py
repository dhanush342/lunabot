#!/usr/bin/env python3
"""LunarBot Script 1: Terrain Analysis Helper"""
import numpy as np

def analyze_crater_density(terrain_map):
    """Analyze crater density in terrain map"""
    return np.sum(terrain_map < np.mean(terrain_map)) / terrain_map.size

def analyze_elevation_profile(terrain_map):
    """Analyze elevation profile"""
    return {'min': np.min(terrain_map), 'max': np.max(terrain_map), 'mean': np.mean(terrain_map)}

if __name__ == '__main__':
    print('Terrain Analysis Helper initialized')
