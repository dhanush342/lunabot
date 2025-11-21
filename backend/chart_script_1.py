diagram_code = """
flowchart TD
    A[("Input Sources<br/>Camera, LiDAR<br/>IMU, GPS<br/>30Hz")] 
    B["YOLO Object<br/>Detection<br/>10Hz"]
    C["DeepLabV3<br/>Segmentation<br/>10Hz"]
    D["Point Cloud<br/>Processing<br/>10Hz"]
    E["Feature<br/>Extraction<br/>20Hz"]
    F{"Loop Closure<br/>Detection?<br/>20Hz"}
    G["Map Building &<br/>Localization<br/>20Hz"]
    H["Global Planner<br/>(A*)<br/>10Hz"]
    I["Local Planner<br/>(DWA)<br/>10Hz"]
    J["Obstacle<br/>Avoidance &<br/>Cost Map<br/>10Hz"]
    K[("Control Output<br/>Velocity, Steering<br/>Motor Commands<br/>50Hz")]
    
    A --> B; A --> C; A --> D
    B --> E; C --> E; D --> E
    E --> F; F -->|Yes| G; F -->|No| H; G --> H
    H --> I; I --> J; J --> K
    G -.->|Map Update| H
    K -.->|Odometry| G
    J -.->|Obstacles| I
"""

import subprocess
import tempfile
import os

def create_mermaid_diagram(diagram_code, png_filename, svg_filename):
    with tempfile.NamedTemporaryFile(delete=False, suffix=".mmd", mode="w") as f:
        f.write(diagram_code)
        mmd_path = f.name
    try:
        subprocess.run(["mmdc", "-i", mmd_path, "-o", png_filename], check=True)
        subprocess.run(["mmdc", "-i", mmd_path, "-o", svg_filename], check=True)
    finally:
        os.remove(mmd_path)
    return png_filename, svg_filename

png_path, svg_path = create_mermaid_diagram(diagram_code, "navigation_pipeline.png", "navigation_pipeline.svg")
print(f"Navigation pipeline flowchart saved as {png_path} and {svg_path}")
