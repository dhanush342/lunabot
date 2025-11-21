#!/usr/bin/env python3
"""
LunarBot Simulation Launch - Starts simulation environment
ROS2 launch file for simulation testing
"""

from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import DeclareLaunchArgument, ExecuteProcess
from launch.substitutions import LaunchConfiguration

def generate_launch_description():
    # Arguments
    use_sim_time = LaunchConfiguration('use_sim_time', default='true')
    simulator = LaunchConfiguration('simulator', default='pygame')
    
    # Simulator node
    simulator_cmd = ExecuteProcess(
        cmd=['python', 'lunarbot_navigation_simulator.py'],
        output='screen'
    )
    
    # Demo navigation
    demo_navigation = Node(
        package='lunarbot',
        executable='navigation_demo.py',
        name='navigation_demo',
        parameters=[{'use_sim_time': use_sim_time}]
    )
    
    # Top-view simulator
    topview_simulator = Node(
        package='lunarbot',
        executable='lunarbot_topview.py',
        name='topview_simulator',
        parameters=[{'port': 5001}]
    )
    
    return LaunchDescription([
        DeclareLaunchArgument('use_sim_time', default_value='true'),
        DeclareLaunchArgument('simulator', default_value='pygame'),
        simulator_cmd,
        demo_navigation,
        topview_simulator,
    ])
