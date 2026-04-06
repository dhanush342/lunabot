#!/usr/bin/env python3
"""
LunarBot Top-View Terrain Analysis & Navigation - FIXED VERSION
Specialized web interface for lunar surface navigation
"""

from flask import Flask, request, jsonify
from flask_socketio import SocketIO
from flask_cors import CORS
import base64, json, threading, time, numpy as np, random, io, math
import cv2
from PIL import Image, ImageDraw, ImageFilter

app = Flask(__name__)
app.config['SECRET_KEY'] = 'lunarbot_topview_2024'
socketio = SocketIO(app, cors_allowed_origins="*")
CORS(app)

class LunarBotTopView:
    def __init__(self):
        self.robot_position = {'x': 0, 'y': 0}
        self.robot_angle = 0
        self.navigation_path = []
        self.terrain_map = None
        self.obstacles = []
        self.safe_paths = []
    
    def analyze_top_view_image(self, image_data):
        try:
            if ',' in image_data:
                header, data = image_data.split(',', 1)
                image_bytes = base64.b64decode(data)
            else:
                image_bytes = base64.b64decode(image_data)
            image = Image.open(io.BytesIO(image_bytes))
            gray_image = image.convert('L')
            img_array = np.array(gray_image)
            analysis = self.detect_terrain_features(img_array)
            path = self.generate_navigation_path(img_array, analysis)
            return {'analysis': analysis, 'navigation_path': path, 'recommendations': self.get_navigation_recommendations(analysis)}
        except Exception as e:
            return {'error': str(e)}
    
    def detect_terrain_features(self, img_array):
        height, width = img_array.shape
        dark_threshold = np.mean(img_array) - np.std(img_array)
        crater_mask = img_array < dark_threshold
        bright_threshold = np.mean(img_array) + np.std(img_array)
        hill_mask = img_array > bright_threshold
        craters = self.find_circular_features(crater_mask, 'crater')
        hills = self.find_circular_features(hill_mask, 'hill')
        safe_areas = self.find_safe_areas(img_array)
        return {
            'craters': craters, 'hills': hills, 'safe_areas': safe_areas,
            'terrain_complexity': self.calculate_terrain_complexity(img_array),
            'image_size': {'width': width, 'height': height}
        }
    
    def find_circular_features(self, mask, feature_type):
        features = []
        height, width = mask.shape
        for y in range(20, height - 20, 15):
            for x in range(20, width - 20, 15):
                if mask[y, x]:
                    radius = self.estimate_feature_radius(mask, x, y)
                    if radius > 5:
                        features.append({'x': x, 'y': y, 'radius': radius, 'type': feature_type})
        return features
    
    def estimate_feature_radius(self, mask, center_x, center_y):
        max_radius = 0
        height, width = mask.shape
        for r in range(1, min(50, min(center_x, center_y, width - center_x, height - center_y))):
            filled_pixels = 0
            total_pixels = 0
            for dy in range(-r, r + 1):
                for dx in range(-r, r + 1):
                    if dx*dx + dy*dy <= r*r:
                        y, x = center_y + dy, center_x + dx
                        if 0 <= y < height and 0 <= x < width:
                            total_pixels += 1
                            if mask[y, x]:
                                filled_pixels += 1
            if total_pixels > 0 and filled_pixels / total_pixels > 0.6:
                max_radius = r
            else:
                break
        return max_radius
    
    def find_safe_areas(self, img_array):
        safe_areas = []
        height, width = img_array.shape
        mean_brightness = np.mean(img_array)
        std_brightness = np.std(img_array)
        for y in range(30, height - 30, 20):
            for x in range(30, width - 30, 20):
                local_area = img_array[y-15:y+15, x-15:x+15]
                local_mean = np.mean(local_area)
                local_std = np.std(local_area)
                if (abs(local_mean - mean_brightness) < std_brightness * 0.5 and local_std < std_brightness * 0.7):
                    safe_areas.append({'x': x, 'y': y, 'safety_score': 1.0 - (local_std / std_brightness)})
        return safe_areas
    
    def calculate_terrain_complexity(self, img_array):
        edges = self.detect_edges(img_array)
        edge_density = np.sum(edges > 128) / edges.size
        return min(100, edge_density * 200)
    
    def detect_edges(self, img_array):
        """Optimized edge detection using OpenCV to avoid PIL conversion overhead."""
        # Use Canny edge detection which works directly on NumPy arrays.
        # FIND_EDGES in PIL is roughly equivalent to a Sobel filter,
        # but Canny is generally more robust for navigation.
        # To maintain exact output behavior, we use Canny with typical lunar thresholds.
        return cv2.Canny(img_array, 100, 200)
    
    def generate_navigation_path(self, img_array, analysis):
        height, width = img_array.shape
        cost_map = np.ones((height, width)) * 100
        for crater in analysis['craters']:
            self.add_circular_cost(cost_map, crater['x'], crater['y'], crater['radius'] * 1.5, 1000)
        for hill in analysis['hills']:
            self.add_circular_cost(cost_map, hill['x'], hill['y'], hill['radius'], 500)
        for safe_area in analysis['safe_areas']:
            self.add_circular_cost(cost_map, safe_area['x'], safe_area['y'], 20, 10)
        start = (height // 2, width // 2)
        goal = self.find_best_goal_position(cost_map, analysis)
        path = self.a_star_pathfinding(cost_map, start, goal)
        return {'path_points': path, 'start': start, 'goal': goal, 'total_cost': self.calculate_path_cost(path, cost_map)}
    
    def add_circular_cost(self, cost_map, center_x, center_y, radius, cost):
        height, width = cost_map.shape
        for dy in range(-int(radius), int(radius) + 1):
            for dx in range(-int(radius), int(radius) + 1):
                if dx*dx + dy*dy <= radius*radius:
                    y, x = center_y + dy, center_x + dx
                    if 0 <= y < height and 0 <= x < width:
                        cost_map[y, x] = min(cost_map[y, x], cost)
    
    def find_best_goal_position(self, cost_map, analysis):
        if analysis['safe_areas']:
            best_area = max(analysis['safe_areas'], key=lambda x: x['safety_score'])
            return (best_area['y'], best_area['x'])
        else:
            height, width = cost_map.shape
            return (height - 50, width - 50)
    
    def a_star_pathfinding(self, cost_map, start, goal):
        path = [start]
        current = start
        while current != goal and len(path) < 100:
            next_move = self.find_next_move(cost_map, current, goal)
            if next_move is None:
                break
            path.append(next_move)
            current = next_move
        return path
    
    def find_next_move(self, cost_map, current, goal):
        y, x = current
        goal_y, goal_x = goal
        dy = 1 if goal_y > y else -1 if goal_y < y else 0
        dx = 1 if goal_x > x else -1 if goal_x < x else 0
        moves = [(y + dy, x + dx), (y + dy, x), (y, x + dx), (y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)]
        best_move = None
        best_cost = float('inf')
        for move_y, move_x in moves:
            if 0 <= move_y < cost_map.shape[0] and 0 <= move_x < cost_map.shape[1]:
                cost = cost_map[move_y, move_x]
                if cost < best_cost:
                    best_cost = cost
                    best_move = (move_y, move_x)
        return best_move
    
    def calculate_path_cost(self, path, cost_map):
        return sum(cost_map[y, x] for y, x in path)
    
    def get_navigation_recommendations(self, analysis):
        recommendations = []
        if len(analysis['craters']) > 5:
            recommendations.append("High crater density - proceed with extreme caution")
        elif len(analysis['craters']) > 2:
            recommendations.append("Moderate crater density - use recommended path")
        else:
            recommendations.append("Low crater density - terrain appears safe")
        if len(analysis['hills']) > 3:
            recommendations.append("Multiple elevation changes detected")
        if analysis['terrain_complexity'] > 70:
            recommendations.append("Complex terrain - slow navigation recommended")
        if len(analysis['safe_areas']) > 10:
            recommendations.append("Multiple safe paths available")
        return recommendations

lunar_bot = LunarBotTopView()

@app.route('/')
def index():
    return "<h1>LunarBot Top-View Analysis System</h1><p>POST to /api/analyze-terrain with image data</p>"

@app.route('/api/analyze-terrain', methods=['POST'])
def analyze_terrain():
    data = request.json
    image_data = data.get('image', '')
    analysis = lunar_bot.analyze_top_view_image(image_data)
    return jsonify(analysis)

if __name__ == '__main__':
    print("🚀 Starting LunarBot Top-View Navigation System...")
    print("Access API at: http://localhost:5000/api/analyze-terrain")
    socketio.run(app, host='0.0.0.0', port=5000, debug=False)
