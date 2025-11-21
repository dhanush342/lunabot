#!/usr/bin/env python3
"""
LunarBot Semantic Segmentation Module - DeepLabV3 ROS2 Integration
Pixel-level terrain classification for autonomous navigation
"""

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import String
from cv_bridge import CvBridge
import cv2
import numpy as np
from PIL import Image as PILImage
import torch
import torchvision.transforms as transforms
from torchvision.models.segmentation import deeplabv3_resnet50
import json
from datetime import datetime

class SemanticSegmentationNode(Node):
    def __init__(self):
        super().__init__('semantic_segmentation_node')
        
        self.get_logger().info('Initializing Semantic Segmentation Node')
        
        # Load pre-trained DeepLabV3 model
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.model = deeplabv3_resnet50(pretrained=True)
        self.model.to(self.device)
        self.model.eval()
        
        # Preprocessing pipeline
        self.preprocess = transforms.Compose([
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406],
                                std=[0.229, 0.224, 0.225]),
        ])
        
        self.bridge = CvBridge()
        
        # Publisher and subscriber
        self.segmentation_publisher = self.create_publisher(String, 'segmentation_results', 10)
        self.image_subscriber = self.create_subscription(Image, 'camera/image_raw', self.image_callback, 10)
        
        # PASCAL VOC label categories
        self.labels = ['background', 'aeroplane', 'bicycle', 'bird', 'boat', 'bottle', 
                      'bus', 'car', 'cat', 'chair', 'cow', 'diningtable', 'dog', 'horse',
                      'motorbike', 'person', 'pottedplant', 'sheep', 'sofa', 'train', 'tvmonitor']
        
        self.get_logger().info(f'Semantic Segmentation Node initialized on {self.device}')
    
    def image_callback(self, msg):
        try:
            # Convert ROS2 image message to OpenCV format
            cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
            
            # Run segmentation
            segmentation_map = self.perform_segmentation(cv_image)
            
            # Analyze terrain
            analysis = self.analyze_terrain(segmentation_map, cv_image.shape)
            
            # Publish results
            self.publish_results(analysis)
            
        except Exception as e:
            self.get_logger().error(f'Segmentation error: {str(e)}')
    
    def perform_segmentation(self, cv_image):
        # Convert BGR to RGB and resize for model
        pil_image = PILImage.fromarray(cv2.cvtColor(cv_image, cv2.COLOR_BGR2RGB))
        
        # Preprocess
        input_tensor = self.preprocess(pil_image)
        input_batch = input_tensor.unsqueeze(0).to(self.device)
        
        # Inference
        with torch.no_grad():
            output = self.model(input_batch)['out']
        
        # Get segmentation map
        segmentation_map = output.argmax(1).squeeze(0).cpu().numpy()
        
        return segmentation_map
    
    def analyze_terrain(self, segmentation_map, image_shape):
        height, width = segmentation_map.shape
        
        # Calculate class distribution
        unique, counts = np.unique(segmentation_map, return_counts=True)
        class_distribution = {
            'class_id': int(cls),
            'class_name': self.labels[cls] if cls < len(self.labels) else 'unknown',
            'pixel_count': int(count),
            'percentage': float(count / (height * width) * 100)
        }
        
        # Identify dominant terrain type
        dominant_class = unique[np.argmax(counts)]
        
        # Compute terrain features
        terrain_features = {
            'dominant_class': int(dominant_class),
            'dominant_class_name': self.labels[dominant_class] if dominant_class < len(self.labels) else 'unknown',
            'texture_uniformity': self.compute_texture_uniformity(segmentation_map),
            'roughness': self.compute_roughness(segmentation_map),
            'navigability_score': self.compute_navigability(segmentation_map)
        }
        
        return {
            'timestamp': datetime.now().isoformat(),
            'segmentation_shape': {'height': height, 'width': width},
            'class_distribution': class_distribution,
            'terrain_features': terrain_features
        }
    
    def compute_texture_uniformity(self, segmentation_map):
        # Measure how uniform the terrain is (0-1, where 1 is perfectly uniform)
        edges = np.abs(np.diff(segmentation_map, axis=0))
        uniformity = 1.0 - min(np.mean(edges) / 20, 1.0)
        return float(uniformity)
    
    def compute_roughness(self, segmentation_map):
        # Measure terrain roughness based on class transitions
        roughness = np.sum(np.abs(np.diff(segmentation_map, axis=0))) + \
                   np.sum(np.abs(np.diff(segmentation_map, axis=1)))
        roughness = float(roughness / segmentation_map.size)
        return roughness
    
    def compute_navigability(self, segmentation_map):
        # Classes considered navigable (simplified; actual classes depend on application)
        navigable_classes = [0, 1, 5, 7, 8]  # Example: background, aeroplane (terrain), road, car (flat), cat (small)
        navigable_pixels = sum(1 for x in segmentation_map.flatten() if x in navigable_classes)
        return float(navigable_pixels / segmentation_map.size)
    
    def publish_results(self, analysis):
        result_msg = String()
        result_msg.data = json.dumps(analysis)
        self.segmentation_publisher.publish(result_msg)
        
        self.get_logger().info(f'Published segmentation: {analysis["terrain_features"]["dominant_class_name"]}')

def main(args=None):
    rclpy.init(args=args)
    node = SemanticSegmentationNode()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
