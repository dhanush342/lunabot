#!/usr/bin/env python3
"""
LunarBot Top-View Terrain Analysis & Navigation
Specialized web interface for lunar surface navigation
"""

from flask import Flask, request, jsonify, render_template_string
from flask_socketio import SocketIO, emit
from flask_cors import CORS
import base64
import json
import threading
import time
import numpy as np
import random
import io
from PIL import Image, ImageDraw, ImageFilter
import math

app = Flask(__name__)
app.config['SECRET_KEY'] = 'lunarbot_topview_2024'
# Restrict CORS to trusted origins for security
trusted_origins = ['http://localhost:3000', 'http://localhost:5000']
socketio = SocketIO(app, cors_allowed_origins=trusted_origins)
CORS(app, origins=trusted_origins)

class LunarBotTopView:
    def __init__(self):
        self.robot_position = {'x': 0, 'y': 0}
        self.robot_angle = 0
        self.navigation_path = []
        self.terrain_map = None
        self.obstacles = []
        self.safe_paths = []
        
    def analyze_top_view_image(self, image_data):
        """Analyze top-view lunar terrain image"""
        try:
            # Decode base64 image
            if ',' in image_data:
                image_bytes = base64.b64decode(image_data.split(',')[1])
            else:
                image_bytes = base64.b64decode(image_data)
            image = Image.open(io.BytesIO(image_bytes))
            
            # Convert to grayscale for analysis
            gray_image = image.convert('L')
            img_array = np.array(gray_image)
            
            # Analyze terrain features
            analysis = self.detect_terrain_features(img_array)
            
            # Generate navigation path
            path = self.generate_navigation_path(img_array, analysis)
            
            return {
                'analysis': analysis,
                'navigation_path': path,
                'recommendations': self.get_navigation_recommendations(analysis)
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def detect_terrain_features(self, img_array):
        """Detect craters, hills, and safe areas in top-view image"""
        height, width = img_array.shape
        
        # Detect dark areas (craters/potholes)
        dark_threshold = np.mean(img_array) - np.std(img_array)
        crater_mask = img_array < dark_threshold
        
        # Detect bright areas (hills/elevations)
        bright_threshold = np.mean(img_array) + np.std(img_array)
        hill_mask = img_array > bright_threshold
        
        # Find crater centers
        craters = self.find_circular_features(crater_mask, 'crater')
        
        # Find hill centers
        hills = self.find_circular_features(hill_mask, 'hill')
        
        # Find safe areas (medium brightness, low variance)
        safe_areas = self.find_safe_areas(img_array)
        
        return {
            'craters': craters,
            'hills': hills,
            'safe_areas': safe_areas,
            'terrain_complexity': self.calculate_terrain_complexity(img_array),
            'image_size': {'width': width, 'height': height}
        }
    
    def find_circular_features(self, mask, feature_type):
        """Find circular features in binary mask"""
        features = []
        height, width = mask.shape
        
        # Simple circular feature detection
        for y in range(20, height - 20, 15):
            for x in range(20, width - 20, 15):
                if mask[y, x]:
                    # Check if this is a circular feature
                    radius = self.estimate_feature_radius(mask, x, y)
                    if radius > 5:  # Minimum feature size
                        features.append({
                            'x': x,
                            'y': y,
                            'radius': radius,
                            'type': feature_type
                        })
        
        return features
    
    def estimate_feature_radius(self, mask, center_x, center_y):
        """Estimate radius of circular feature"""
        max_radius = 0
        height, width = mask.shape
        
        for r in range(1, min(50, min(center_x, center_y, width - center_x, height - center_y))):
            # Check if circle at this radius is mostly filled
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
        """Find safe areas for navigation"""
        height, width = img_array.shape
        safe_areas = []
        
        # Look for areas with medium brightness and low variance
        mean_brightness = np.mean(img_array)
        std_brightness = np.std(img_array)
        
        for y in range(30, height - 30, 20):
            for x in range(30, width - 30, 20):
                # Check local area
                local_area = img_array[y-15:y+15, x-15:x+15]
                local_mean = np.mean(local_area)
                local_std = np.std(local_area)
                
                # Safe if brightness is close to mean and low variance
                if (abs(local_mean - mean_brightness) < std_brightness * 0.5 and 
                    local_std < std_brightness * 0.7):
                    safe_areas.append({
                        'x': x,
                        'y': y,
                        'safety_score': 1.0 - (local_std / std_brightness)
                    })
        
        return safe_areas
    
    def calculate_terrain_complexity(self, img_array):
        """Calculate terrain complexity score"""
        # Use edge detection to measure complexity
        edges = self.detect_edges(img_array)
        edge_density = np.sum(edges > 128) / edges.size
        return min(100, edge_density * 200)
    
    def detect_edges(self, img_array):
        """Simple edge detection"""
        # Convert to PIL Image for edge detection
        img = Image.fromarray(img_array)
        edges = img.filter(ImageFilter.FIND_EDGES)
        return np.array(edges)
    
    def generate_navigation_path(self, img_array, analysis):
        """Generate optimal navigation path avoiding obstacles"""
        height, width = img_array.shape
        
        # Create cost map
        cost_map = np.ones((height, width)) * 100
        
        # Add high cost to craters
        for crater in analysis['craters']:
            self.add_circular_cost(cost_map, crater['x'], crater['y'], crater['radius'] * 1.5, 1000)
        
        # Add medium cost to hills
        for hill in analysis['hills']:
            self.add_circular_cost(cost_map, hill['x'], hill['y'], hill['radius'], 500)
        
        # Add low cost to safe areas
        for safe_area in analysis['safe_areas']:
            self.add_circular_cost(cost_map, safe_area['x'], safe_area['y'], 20, 10)
        
        # Generate path using simple A* algorithm
        start = (height // 2, width // 2)  # Center of image
        goal = self.find_best_goal_position(cost_map, analysis)
        
        path = self.a_star_pathfinding(cost_map, start, goal)
        
        return {
            'path_points': path,
            'start': start,
            'goal': goal,
            'total_cost': self.calculate_path_cost(path, cost_map)
        }
    
    def add_circular_cost(self, cost_map, center_x, center_y, radius, cost):
        """Add circular cost area to cost map"""
        height, width = cost_map.shape
        for dy in range(-int(radius), int(radius) + 1):
            for dx in range(-int(radius), int(radius) + 1):
                if dx*dx + dy*dy <= radius*radius:
                    y, x = center_y + dy, center_x + dx
                    if 0 <= y < height and 0 <= x < width:
                        cost_map[y, x] = min(cost_map[y, x], cost)
    
    def find_best_goal_position(self, cost_map, analysis):
        """Find best goal position based on safe areas"""
        if analysis['safe_areas']:
            # Choose safest area
            best_area = max(analysis['safe_areas'], key=lambda x: x['safety_score'])
            return (best_area['y'], best_area['x'])
        else:
            # Default to edge of image
            height, width = cost_map.shape
            return (height - 50, width - 50)
    
    def a_star_pathfinding(self, cost_map, start, goal):
        """Simple A* pathfinding algorithm"""
        height, width = cost_map.shape
        
        # Simple pathfinding - move towards goal avoiding high cost areas
        path = [start]
        current = start
        
        while current != goal:
            # Find next best move
            next_move = self.find_next_move(cost_map, current, goal)
            if next_move is None:
                break
            path.append(next_move)
            current = next_move
            
            # Prevent infinite loops
            if len(path) > 100:
                break
        
        return path
    
    def find_next_move(self, cost_map, current, goal):
        """Find next move towards goal"""
        y, x = current
        goal_y, goal_x = goal
        
        # Calculate direction to goal
        dy = 1 if goal_y > y else -1 if goal_y < y else 0
        dx = 1 if goal_x > x else -1 if goal_x < x else 0
        
        # Try moves in order of preference
        moves = [
            (y + dy, x + dx),  # Direct towards goal
            (y + dy, x),       # Move vertically
            (y, x + dx),       # Move horizontally
            (y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)  # All directions
        ]
        
        # Find best move (lowest cost)
        best_move = None
        best_cost = float('inf')
        
        for move_y, move_x in moves:
            if (0 <= move_y < cost_map.shape[0] and 
                0 <= move_x < cost_map.shape[1]):
                cost = cost_map[move_y, move_x]
                if cost < best_cost:
                    best_cost = cost
                    best_move = (move_y, move_x)
        
        return best_move
    
    def calculate_path_cost(self, path, cost_map):
        """Calculate total cost of path"""
        total_cost = 0
        for y, x in path:
            total_cost += cost_map[y, x]
        return total_cost
    
    def get_navigation_recommendations(self, analysis):
        """Get navigation recommendations based on analysis"""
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

# Global bot instance
lunar_bot = LunarBotTopView()

@app.route('/')
def index():
    return """
    <!DOCTYPE html>
    <html><head><title>LunarBot Top-View Navigation</title>
    <style>body{font-family:Arial;background:#1a1a1a;color:white;padding:20px;}
    .container{max-width:1200px;margin:0 auto;}h1{color:#64b5f6;text-align:center;}
    .dashboard{display:grid;grid-template-columns:300px 1fr;gap:20px;}
    .panel{background:#2a2a2a;padding:20px;border-radius:10px;}
    .control-btn{padding:10px;margin:5px;background:#4caf50;color:white;border:none;border-radius:5px;cursor:pointer;}
    .control-btn:hover{background:#45a049;}button.emergency{background:#f44336;}
    .upload-area{border:2px dashed #64b5f6;padding:20px;text-align:center;border-radius:10px;cursor:pointer;margin:10px 0;}
    input[type="file"]{display:none;}img{max-width:100%;border-radius:10px;margin:10px 0;}
    .analysis-results{background:#333;padding:10px;border-radius:5px;margin:10px 0;}</style>
    </head><body>
    <div class="container">
        <h1>🌙 LunarBot Top-View Navigation</h1>
        <div class="dashboard">
            <div class="panel">
                <h3>🎮 Control</h3>
                <button class="control-btn" onclick="moveRobot('forward')">↑ Forward</button>
                <button class="control-btn" onclick="moveRobot('backward')">↓ Backward</button>
                <button class="control-btn" onclick="moveRobot('left')">← Left</button>
                <button class="control-btn" onclick="moveRobot('right')">→ Right</button>
                <button class="control-btn emergency" onclick="emergencyStop()">🚨 Stop</button>
                <div class="upload-area" onclick="document.getElementById('image-upload').click()">📷 Upload Image</div>
                <input type="file" id="image-upload" accept="image/*" onchange="handleImageUpload(event)">
                <div id="results"></div>
            </div>
            <div class="panel"><div id="image-container"></div></div>
        </div>
    </div>
    <script>
    function moveRobot(d){fetch('/api/robot/move',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({linear_x:d=='forward'?0.5:d=='backward'?-0.5:0,angular_z:d=='left'?0.5:d=='right'?-0.5:0})});}
    function emergencyStop(){fetch('/api/robot/stop',{method:'POST'});}
    function handleImageUpload(e){const f=e.target.files[0];if(f){const r=new FileReader();
    r.onload=x=>analyzeImage(x.target.result);r.readAsDataURL(f);}}
    function analyzeImage(data){fetch('/api/analyze-terrain',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({image:data})}).then(r=>r.json()).then(d=>{
    const c=document.getElementById('image-container');c.innerHTML='<img src="'+data+'">';
    const res=document.getElementById('results');res.innerHTML='<div class="analysis-results">'+
    '<strong>Analysis:</strong><br/>Craters: '+d.analysis.craters.length+'<br/>Hills: '+d.analysis.hills.length+
    '<br/>Safe Areas: '+d.analysis.safe_areas.length+'<br/>Complexity: '+(d.analysis.terrain_complexity||0).toFixed(1)+'%</div>';});}
    </script></body></html>
    """

@app.route('/api/robot/move', methods=['POST'])
def move_robot():
    data = request.json
    linear_x = data.get('linear_x', 0.0)
    angular_z = data.get('angular_z', 0.0)
    
    # Update robot position simulation
    lunar_bot.robot_angle += angular_z * 10
    lunar_bot.robot_position['x'] += linear_x * 10 * np.cos(np.radians(lunar_bot.robot_angle))
    lunar_bot.robot_position['y'] += linear_x * 10 * np.sin(np.radians(lunar_bot.robot_angle))
    
    return jsonify({'status': 'success'})

@app.route('/api/robot/stop', methods=['POST'])
def stop_robot():
    return jsonify({'status': 'success'})

@app.route('/api/analyze-terrain', methods=['POST'])
def analyze_terrain():
    data = request.json
    image_data = data.get('image', '')
    
    analysis = lunar_bot.analyze_top_view_image(image_data)
    return jsonify(analysis)

if __name__ == '__main__':
    print("🌙 Starting LunarBot Top-View Navigation System...")
    print("Access dashboard at: http://localhost:5000")
    socketio.run(app, host='0.0.0.0', port=5000, debug=False)
