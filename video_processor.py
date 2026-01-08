import ffmpeg
import os
import cv2
import mediapipe as mp

class VideoProcessor:
    def __init__(self):
        self.mp_face_detection = mp.solutions.face_detection
        self.face_detection = self.mp_face_detection.FaceDetection(model_selection=1, min_detection_confidence=0.5)

    def get_face_center(self, frame):
        results = self.face_detection.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        if results.detections:
            # Get the first face detected
            bbox = results.detections[0].location_data.relative_bounding_box
            center_x = bbox.xmin + (bbox.width / 2)
            return center_x
        return 0.5  # Default to center

    def process_clip(self, input_path: str, output_path: str, start_time: str, duration: str):
        """
        Cuts a segment and reframes it to 9:16 vertical.
        """
        # 1. Cut and Reframe using FFmpeg
        # We use a simplified 'crop' filter for now. 
        # A pro version would analyze the face position over time.
        
        # Determine input width/height to calculate crop
        probe = ffmpeg.probe(input_path)
        video_stream = next((stream for stream in probe['streams'] if stream['codec_type'] == 'video'), None)
        width = int(video_stream['width'])
        height = int(video_stream['height'])
        
        # Target aspect ratio 9:16
        target_w = height * 9 // 16
        
        # Simple center crop for now (can be improved with face tracking results)
        crop_x = (width - target_w) // 2
        
        (
            ffmpeg
            .input(input_path, ss=start_time, t=duration)
            .filter('crop', target_w, height, crop_x, 0)
            .filter('scale', 1080, 1920)
            .output(output_path)
            .overwrite_output()
            .run()
        )
        return output_path
