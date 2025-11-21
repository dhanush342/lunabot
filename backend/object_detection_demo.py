#!/usr/bin/env python3
"""
LunarBot Object Detection Demo - Standalone YOLO v8 simulator
No ROS2 dependencies - works with local image files or webcam
"""

import cv2
import numpy as np
from ultralytics import YOLO
import os
from pathlib import Path
import json
from datetime import datetime

class ObjectDetectionDemo:
    def __init__(self, model_name='yolov8n.pt'):
        print(f"Loading YOLO model: {model_name}")
        self.model = YOLO(model_name)
        self.detections_history = []
        self.frame_count = 0
    
    def detect_from_image(self, image_path):
        if not os.path.exists(image_path):
            print(f"Error: Image file not found: {image_path}")
            return None
        
        print(f"Processing image: {image_path}")
        image = cv2.imread(image_path)
        results = self.model(image, verbose=False)
        detections = self.process_results(results[0], image)
        
        self.visualize_detections(image, results[0])
        
        return detections
    
    def detect_from_webcam(self, duration=30):
        cap = cv2.VideoCapture(0)
        print(f"Starting webcam detection for {duration} seconds...")
        
        start_time = datetime.now()
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            self.frame_count += 1
            results = self.model(frame, verbose=False)
            detections = self.process_results(results[0], frame)
            
            self.visualize_detections(frame, results[0])
            
            cv2.imshow('Object Detection - Webcam', frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
            
            elapsed = (datetime.now() - start_time).total_seconds()
            if elapsed >= duration:
                break
        
        cap.release()
        cv2.destroyAllWindows()
    
    def detect_from_video(self, video_path):
        if not os.path.exists(video_path):
            print(f"Error: Video file not found: {video_path}")
            return None
        
        print(f"Processing video: {video_path}")
        cap = cv2.VideoCapture(video_path)
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            self.frame_count += 1
            results = self.model(frame, verbose=False)
            detections = self.process_results(results[0], frame)
            
            self.visualize_detections(frame, results[0])
            
            cv2.imshow('Object Detection - Video', frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        cap.release()
        cv2.destroyAllWindows()
    
    def process_results(self, result, image):
        detections = []
        
        if result.boxes is not None:
            for box in result.boxes:
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                conf = float(box.conf[0].cpu().numpy())
                cls = int(box.cls[0].cpu().numpy())
                
                detection = {
                    'class_id': cls,
                    'class_name': self.model.names[cls],
                    'confidence': conf,
                    'bbox': {
                        'x1': int(x1), 'y1': int(y1),
                        'x2': int(x2), 'y2': int(y2),
                        'width': int(x2 - x1),
                        'height': int(y2 - y1),
                        'center_x': int((x1 + x2) / 2),
                        'center_y': int((y1 + y2) / 2)
                    }
                }
                detections.append(detection)
        
        self.detections_history.append({
            'frame': self.frame_count,
            'timestamp': datetime.now().isoformat(),
            'detection_count': len(detections),
            'detections': detections
        })
        
        return detections
    
    def visualize_detections(self, image, result):
        if result.boxes is not None:
            for box in result.boxes:
                x1, y1, x2, y2 = map(int, box.xyxy[0].cpu().numpy())
                conf = float(box.conf[0].cpu().numpy())
                cls = int(box.cls[0].cpu().numpy())
                
                label = f"{self.model.names[cls]} {conf:.2f}"
                color = (0, 255, 0)
                
                cv2.rectangle(image, (x1, y1), (x2, y2), color, 2)
                cv2.putText(image, label, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
        
        # Display frame info
        cv2.putText(image, f'Frame: {self.frame_count}', (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        cv2.putText(image, f'Objects: {len(result.boxes) if result.boxes is not None else 0}', 
                   (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    
    def save_results(self, output_path='detections_results.json'):
        with open(output_path, 'w') as f:
            json.dump(self.detections_history, f, indent=2)
        print(f"Results saved to {output_path}")
    
    def print_summary(self):
        print("\n" + "="*60)
        print("Detection Summary")
        print("="*60)
        print(f"Total Frames Processed: {self.frame_count}")
        print(f"Total Detection Events: {len(self.detections_history)}")
        
        total_objects = sum(d['detection_count'] for d in self.detections_history)
        print(f"Total Objects Detected: {total_objects}")
        
        if self.detections_history:
            class_counts = {}
            for frame_data in self.detections_history:
                for detection in frame_data['detections']:
                    class_name = detection['class_name']
                    class_counts[class_name] = class_counts.get(class_name, 0) + 1
            
            print("\nDetection Breakdown by Class:")
            for class_name, count in sorted(class_counts.items(), key=lambda x: x[1], reverse=True):
                print(f"  {class_name}: {count}")
        print("="*60 + "\n")

def main():
    print("""
    ╔═══════════════════════════════════════════════════╗
    ║   LunarBot Object Detection Demo (Standalone)     ║
    ║   Real-time YOLO v8 detection without ROS2        ║
    ╚═══════════════════════════════════════════════════╝
    """)
    
    detector = ObjectDetectionDemo()
    
    # Demo options
    print("\nDetection Modes:")
    print("1. Webcam (real-time)")
    print("2. Image file")
    print("3. Video file")
    
    choice = input("Select mode (1-3): ").strip()
    
    if choice == '1':
        print("\nStarting webcam detection (press 'q' to quit)...")
        detector.detect_from_webcam(duration=30)
    elif choice == '2':
        image_path = input("Enter image file path: ").strip()
        detector.detect_from_image(image_path)
    elif choice == '3':
        video_path = input("Enter video file path: ").strip()
        detector.detect_from_video(video_path)
    else:
        print("Invalid selection")
        return
    
    detector.print_summary()
    detector.save_results()

if __name__ == "__main__":
    main()
