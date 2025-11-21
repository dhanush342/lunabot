# 🌙 LunarBot: Autonomous Lunar Navigation System

Advanced autonomous navigation system for lunar habitat exploration with integrated perception, navigation, SLAM, and web-based control interface.

## 📁 Project Structure

```
Lunabot-main/
├── backend/                          # Backend services & modules
│   ├── *.py                         # Python services (35+ files)
│   │   ├── Web backends             # Flask servers & simulators
│   │   ├── ML/DL modules            # YOLO detection, DeepLabV3 segmentation
│   │   ├── Navigation nodes         # SLAM, Nav2, pathfinding
│   │   └── Utility scripts          # Terrain analysis, battery, logging, etc.
│   ├── Dockerfile                   # Container specification
│   ├── docker-compose.yml           # Multi-container orchestration
│   ├── package.xml                  # ROS2 package metadata
│   ├── CMakeLists.txt              # Build configuration
│   ├── requirements.txt             # Python dependencies
│   └── simulator_requirements.txt   # Simulator dependencies
│
├── frontend/                         # React frontend
│   ├── AdvancedDashboard.jsx       # Robot control dashboard
│   ├── Dashboard.jsx                # Status display
│   ├── AdvancedDashboard.css       # Modern styling
│   └── templates/
│       └── navigation_simulator.html # Canvas-based simulator
│
├── config/                          # Configuration
│   └── nav2_params.yaml            # Navigation2 parameters
│
├── README.md                         # This file
└── *.png                           # Architecture diagrams
```

## 🚀 Quick Start

### Docker Deployment (Recommended)
```bash
cd backend
docker-compose up --build
# Access at http://localhost:3000
```

### Native Python
```bash
pip install -r backend/requirements.txt
python backend/web_backend.py
```

## 📦 Backend Services (35+ files)

### Simulators
- `lunarbot_navigation_simulator.py` - Pygame visual simulator
- `web_navigation_simulator.py` - Web-based simulator
- `navigation_demo.py` - Console demo with autonomous navigation

### Perception (ML/DL)
- `object_detection.py` - YOLO v8 rock/crater detection
- `semantic_segmentation.py` - DeepLabV3 terrain classification
- `object_detection_demo.py` - Standalone detection

### Navigation & SLAM
- `slam_navigation.py` - ROS2 SLAM with Nav2 integration
- `lunarbot_topview_fixed.py` - Top-view terrain analysis (983 lines)
- `lunarbot_topview.py` - Flask-based terrain visualization

### Web Backends
- `advanced_lunarbot_backend.py` - Full Flask server (847 lines)
- `web_backend.py` - ROS2 integrated web interface
- `web_backend_simple.py` - Simplified Flask backend

### Utilities (8 scripts)
- `script_1.py` - Terrain analysis (crater density, elevation)
- `script_2.py` - Path planning (waypoint optimization)
- `script_3.py` - Obstacle detection (LiDAR clustering)
- `script_4.py` - Battery management (charge, drain, runtime)
- `script_5.py` - Data logging (JSON events, timestamps)
- `script_6.py` - Performance monitoring (metric stats)
- `script_7.py` - Socket communication (JSON commands)
- `script_8.py` - Configuration manager (load/save config)

### Launch Files
- `full_system.launch.py` - Complete system launcher
- `simulation.launch.py` - Simulation-only mode

### Configuration
- `package.xml` - ROS2 package with all dependencies
- `CMakeLists.txt` - CMake build configuration
- `Dockerfile` - Docker containerization
- `docker-compose.yml` - Multi-container setup
- `requirements.txt` - Python pip dependencies
- `simulator_requirements.txt` - Simulator-specific packages

## 🎮 Frontend (React)

- **AdvancedDashboard.jsx** - Interactive robot control with direction buttons, status panel
- **Dashboard.jsx** - Simple status display (battery, position, heading)
- **AdvancedDashboard.css** - Glassmorphic responsive design
- **navigation_simulator.html** - Real-time Canvas simulation with Socket.IO

## ⚙️ Configuration

**nav2_params.yaml** contains:
- AMCL localization parameters
- Costmap configuration (local & global)
- Path planner (A* with cost optimization)
- Trajectory controller (DWB local planner)
- Navigation timeouts and tolerances

## 🛠️ Technology Stack

### Core
- ROS2 Humble, Python 3.10, Docker, C++17

### ML/DL
- PyTorch, YOLOv8, DeepLabV3, OpenCV, Pillow

### Web
- Flask, Socket.IO, React, HTML5 Canvas

### Navigation
- Nav2, SLAM Toolbox, robot_localization, Gazebo

## 📊 Features

✅ **Autonomous Navigation** - SLAM, pathfinding, obstacle avoidance  
✅ **Perception** - Object detection, semantic segmentation  
✅ **Web Control** - Real-time telemetry, interactive interface  
✅ **High-Fidelity Simulation** - Realistic lunar terrain physics  
✅ **Performance** - 10-50 Hz processing rates  

## 🔧 Installation

### Prerequisites
- Ubuntu 22.04 LTS or Windows WSL2
- ROS2 Humble
- Python 3.10+
- Docker & Docker Compose (optional)

### Steps
```bash
# Install ROS2 dependencies
sudo apt install ros-humble-navigation2 ros-humble-nav2-bringup ros-humble-slam-toolbox

# Install Python dependencies
pip install -r backend/requirements.txt

# Build ROS2 workspace (if using native ROS2)
colcon build
```

## 🧪 Testing

```bash
# Test web API
curl -X POST http://localhost:5000/api/robot/move \
  -H "Content-Type: application/json" \
  -d '{"linear_x": 0.1, "angular_z": 0.0}'

# Run simulator
python backend/web_navigation_simulator.py
```

## 📊 Performance

- Object Detection: 10 Hz
- Segmentation: 5 Hz
- Navigation: 20 Hz
- Control: 50 Hz
- Web Updates: 30 Hz

## 💾 Requirements

- CPU: 8+ cores recommended
- GPU: 4GB+ VRAM for ML models
- RAM: 8GB minimum, 16GB recommended
- Storage: 50GB free space

## 🔗 Resources

- [ROS2 Humble](https://docs.ros.org/en/humble/)
- [Nav2](https://nav2.org/)
- [YOLOv8](https://docs.ultralytics.com/)
- [Flask](https://flask.palletsprojects.com/)

---

**LunarBot** - Advancing autonomous lunar exploration 🚀🌙
