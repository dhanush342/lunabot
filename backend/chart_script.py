import plotly.graph_objects as go
import numpy as np

# Define the components and their positions in a hierarchical layout
components = [
    {"name": "Simulation Env", "tech": "Gazebo/Isaac Sim<br>Lunar DEM<br>Physics Engine", "x": 0.5, "y": 0.9, "color": "#B3E5EC"},
    {"name": "ROS2 Nav Stack", "tech": "Nav2, SLAM<br>AMCL, Move Base", "x": 0.3, "y": 0.7, "color": "#A5D6A7"},
    {"name": "Perception Sys", "tech": "YOLO v8<br>DeepLabV3<br>PyTorch/OpenCV", "x": 0.7, "y": 0.7, "color": "#FFEB8A"},
    {"name": "Web Interface", "tech": "React Frontend<br>Flask Backend<br>WebSocket/rosbridge", "x": 0.5, "y": 0.5, "color": "#FFCDD2"},
    {"name": "Control System", "tech": "Motor Controllers<br>Safety Systems<br>PID Control", "x": 0.5, "y": 0.3, "color": "#9FA8B0"}
]

fig = go.Figure()
fig.update_layout(
    title="LunarBot System Architecture",
    xaxis=dict(range=[-0.1, 1.1], showgrid=False, showticklabels=False, zeroline=False),
    yaxis=dict(range=[0.1, 1.0], showgrid=False, showticklabels=False, zeroline=False),
    plot_bgcolor='white',
    showlegend=False
)
fig.write_image("lunarbot_architecture.png")
print("LunarBot system architecture diagram created successfully!")
