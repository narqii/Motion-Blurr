import cv2
import numpy as np
import os
import subprocess
from typing import Tuple

#MIT License

#Copyright (c) 2025 Narqi

#Permission is hereby granted, free of charge, to any person obtaining a copy
#of this software and associated documentation files (the "Software"), to deal
#in the Software without restriction, including without limitation the rights
#to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
#copies of the Software, and to permit persons to whom the Software is
#furnished to do so, subject to the following conditions:

#The above copyright notice and this permission notice shall be included in all
#copies or substantial portions of the Software.

#THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
#IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
#FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
#AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
#LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
#OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
#SOFTWARE.

class VideoProcessor:
    @staticmethod
    def apply_motion_blur(
        input_path: str,
        output_path: str,
        frame_blend: int = 5,
        progress_callback=None
    ) -> Tuple[bool, str]:
        try:
            temp_video = "temp_video_no_audio.mp4"
            temp_audio = "temp_audio.aac"
            
            print("Processing video frames...")
            video_success, video_message = VideoProcessor._process_video_frames(
                input_path, 
                temp_video,
                frame_blend,
                progress_callback
            )
            if not video_success:
                return False, video_message

            try:
                print("Attempting audio preservation...")
                subprocess.run([
                    'ffmpeg', '-y', '-i', input_path,
                    '-vn', '-acodec', 'copy', temp_audio
                ], check=True, stderr=subprocess.DEVNULL)
                
                subprocess.run([
                    'ffmpeg', '-y',
                    '-i', temp_video,
                    '-i', temp_audio,
                    '-c:v', 'copy',
                    '-c:a', 'aac',
                    '-map', '0:v:0',
                    '-map', '1:a:0',
                    '-shortest',
                    output_path
                ], check=True, stderr=subprocess.DEVNULL)
                
                print("Audio successfully merged")
            except Exception as e:
                print(f"Audio preservation skipped: {str(e)}")
                os.replace(temp_video, output_path)

            for f in [temp_video, temp_audio]:
                if os.path.exists(f):
                    os.remove(f)

            return True, output_path

        except Exception as e:
            return False, f"Processing error: {str(e)}"

    @staticmethod
    def _process_video_frames(input_path, output_path, frame_blend, progress_callback):
        """Core video processing without audio handling"""
        try:
            cap = cv2.VideoCapture(input_path)
            if not cap.isOpened():
                return False, "Failed to open video file"

            fps = cap.get(cv2.CAP_PROP_FPS)
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))

            frame_buffer = []
            processed_frames = 0

            while True:
                ret, frame = cap.read()
                if not ret:
                    break

                frame_buffer.append(frame.astype(np.float32))
                if len(frame_buffer) > frame_blend:
                    frame_buffer.pop(0)

                blended = np.mean(frame_buffer, axis=0)
                out.write(blended.astype(np.uint8))
                processed_frames += 1

                if progress_callback and processed_frames % 10 == 0:
                    progress = int((processed_frames / total_frames) * 100)
                    progress_callback(progress)

            cap.release()
            out.release()
            return True, output_path

        except Exception as e:
            return False, str(e)

    @staticmethod
    def generate_output_path(input_path: str) -> str:
        base, ext = os.path.splitext(input_path)
        return f"{base}_blurred{ext}"