#!/usr/bin/env python3
"""
Full LunarBot System Launch - Starts all components
ROS2 launch file for complete system integration
"""

from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import DeclareLaunchArgument, ExecuteProcess
from launch.substitutions import LaunchConfiguration

def generate_launch_description():
    # Arguments
    use_sim_time = LaunchConfiguration('use_sim_time', default='false')
    
    # Nodes to launch
    nodes = [
        # Navigation
        Node(
            package='nav2_bringup',
            executable='bringup_launch.py',
            name='nav2',
            parameters=[{'use_sim_time': use_sim_time}]
        ),
        
        # Object Detection
        Node(
            package='lunarbot',
            executable='perception/object_detection.py',
            name='object_detection'
        ),
        
        # Semantic Segmentation
        Node(
            package='lunarbot',
            executable='perception/semantic_segmentation.py',
            name='semantic_segmentation'
        ),
        
        # Web Backend
        Node(
            package='lunarbot',
            executable='api/ros_backend.py',
            name='web_backend'
        ),
    ]
    
    return LaunchDescription([
        DeclareLaunchArgument('use_sim_time', default_value='false'),
    ] + nodes)
