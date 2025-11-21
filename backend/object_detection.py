#!/usr/bin/env python3
"""
LunarBot Object Detection Module - YOLO v8 ROS2 Integration
Real-time object detection for lunar surface analysis
"""

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import String
from cv_bridge import CvBridge
import cv2
import numpy as np
from ultralytics import YOLO
import json
from datetime import datetime

class ObjectDetectionNode(Node):
    def __init__(self):
        super().__init__('object_detection_node')
        
        self.get_logger().info('Initializing Object Detection Node')
        
        # Load YOLO v8 model
        self.model = YOLO('yolov8n.pt')
        self.bridge = CvBridge()
        
        # Publisher and subscriber
        self.detection_publisher = self.create_publisher(String, 'detections', 10)
        self.image_subscriber = self.create_subscription(Image, 'camera/image_raw', self.image_callback, 10)
        
        self.get_logger().info('Object Detection Node initialized')
    
    def image_callback(self, msg):
        try:
            # Convert ROS2 image message to OpenCV format
            cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
            
            # Run YOLO detection
            results = self.model(cv_image, verbose=False)
            
            # Process detections
            detections = self.process_detections(results[0])
            
            # Publish results
            self.publish_detections(detections, cv_image.shape)
            
            # Visualize detections
            self.visualize_detections(cv_image, results[0])
            
        except Exception as e:
            self.get_logger().error(f'Detection error: {str(e)}')
    
    def process_detections(self, result):
        detections = []
        
        if result.boxes is not None:
            for box in result.boxes:
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                conf = box.conf[0].cpu().numpy()
                cls = int(box.cls[0].cpu().numpy())
                
                detection = {
                    'class': self.model.names[cls],
                    'confidence': float(conf),
                    'bbox': {
                        'x1': float(x1),
                        'y1': float(y1),
                        'x2': float(x2),
                        'y2': float(y2),
                        'width': float(x2 - x1),
                        'height': float(y2 - y1)
                    },
                    'center_x': float((x1 + x2) / 2),
                    'center_y': float((y1 + y2) / 2)
                }
                
                detections.append(detection)
        
        return detections
    
    def publish_detections(self, detections, image_shape):
        detection_msg = String()
        detection_data = {
            'timestamp': datetime.now().isoformat(),
            'image_shape': {'height': image_shape[0], 'width': image_shape[1]},
            'detection_count': len(detections),
            'detections': detections
        }
        detection_msg.data = json.dumps(detection_data)
        self.detection_publisher.publish(detection_msg)
        
        self.get_logger().info(f'Published {len(detections)} detections')
    
    def visualize_detections(self, image, result):
        # Draw bounding boxes
        if result.boxes is not None:
            for box in result.boxes:
                x1, y1, x2, y2 = map(int, box.xyxy[0].cpu().numpy())
                conf = float(box.conf[0].cpu().numpy())
                cls = int(box.cls[0].cpu().numpy())
                label = f'{self.model.names[cls]} {conf:.2f}'
                
                cv2.rectangle(image, (x1, y1), (x2, y2), (0, 255, 0), 2)
                cv2.putText(image, label, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
        
        # Display statistics
        cv2.putText(image, f'Detections: {len(result.boxes) if result.boxes is not None else 0}', 
                   (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        
        cv2.imshow('YOLO Object Detection', image)
        cv2.waitKey(1)

def main(args=None):
    rclpy.init(args=args)
    node = ObjectDetectionNode()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
