"""
Module xử lý video: extract frames, detect emotion, tính toán chỉ số
"""

import cv2
import numpy as np
from pathlib import Path
from typing import Dict, List, Tuple
import tempfile
from tqdm import tqdm
import json
from datetime import datetime

class VideoProcessor:
    """
    Xử lý video quảng cáo: frame extraction, emotion detection per frame
    """
    
    def __init__(self, detector, max_duration_seconds: int = 300):
        """
        Args:
            detector: EmotionDetector instance
            max_duration_seconds: thời gian tối đa cho phép (default 5 phút)
        """
        self.detector = detector
        self.max_duration_seconds = max_duration_seconds
    
    def validate_video(self, video_path: str) -> Tuple[bool, str]:
        """
        Kiểm tra video có hợp lệ không
        
        Args:
            video_path: đường dẫn video
        
        Returns:
            Tuple (valid: bool, message: str)
        """
        try:
            cap = cv2.VideoCapture(video_path)
            
            if not cap.isOpened():
                return False, "Không thể mở file video"
            
            # Kiểm tra độ dài video
            frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            fps = cap.get(cv2.CAP_PROP_FPS)
            
            if fps <= 0:
                cap.release()
                return False, "FPS không hợp lệ"
            
            duration = frame_count / fps
            
            if duration > self.max_duration_seconds:
                cap.release()
                return False, f"Video quá dài ({duration:.1f}s). Tối đa {self.max_duration_seconds}s"
            
            cap.release()
            return True, f"✓ Video hợp lệ - Thời lượng: {duration:.1f}s, FPS: {fps:.1f}"
            
        except Exception as e:
            return False, f"Lỗi kiểm tra video: {str(e)}"
    
    def extract_frames(self, 
                      video_path: str, 
                      frame_interval: float = 0.5) -> Tuple[List[np.ndarray], float]:
        """
        Extract frames từ video theo khoảng thời gian
        
        Args:
            video_path: đường dẫn video
            frame_interval: khoảng cách giữa frames (giây). Default 0.5s
        
        Returns:
            Tuple (frames, fps)
        """
        cap = cv2.VideoCapture(video_path)
        fps = cap.get(cv2.CAP_PROP_FPS)
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        frames = []
        frame_skip = int(fps * frame_interval)  # Số frame cần skip
        current_frame = 0
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            if current_frame % max(frame_skip, 1) == 0:
                frames.append(frame)
            
            current_frame += 1
        
        cap.release()
        return frames, fps
    
    def analyze_video(self, 
                     video_path: str, 
                     frame_interval: float = 0.5,
                     progress_callback=None) -> Dict:
        """
        Phân tích toàn bộ video: detect emotion cho từng frame, tính chỉ số
        
        Args:
            video_path: đường dẫn video
            frame_interval: khoảng cách frame (giây)
            progress_callback: hàm callback để update progress
        
        Returns:
            Dict chứa kết quả phân tích
        """
        # Validate video
        valid, msg = self.validate_video(video_path)
        if not valid:
            raise ValueError(msg)
        
        # Extract frames
        frames, fps = self.extract_frames(video_path, frame_interval)
        
        if not frames:
            raise ValueError("Không thể extract frames từ video")
        
        # Process từng frame
        emotions_timeline = []
        all_emotion_scores = {emotion: [] for emotion in self.detector.EMOTIONS}
        
        total_frames = len(frames)
        
        for frame_idx, frame in enumerate(tqdm(frames, desc="Analyzing frames...")):
            # Update progress
            if progress_callback:
                progress_callback(frame_idx / total_frames)
            
            # Detect emotion
            result = self.detector.process_image(frame)
            
            # Lấy dominant emotion
            if result['faces']:
                emotion = result['dominant_emotion']
                emotion_scores = result['emotion_scores']
            else:
                # Không detect được mặt
                emotion = 'No_Face'
                emotion_scores = {e: 0.0 for e in self.detector.EMOTIONS}
            
            # Tính timestamp
            timestamp = frame_idx * frame_interval
            
            emotions_timeline.append({
                'frame_id': frame_idx,
                'timestamp': timestamp,
                'emotion': emotion,
                'emotion_scores': emotion_scores,
                'faces_detected': len(result['faces'])
            })
            
            # Accumulate scores
            if emotion != 'No_Face':
                for emotion_name, score in emotion_scores.items():
                    all_emotion_scores[emotion_name].append(score)
        
        # Tính metrics
        metrics = self._calculate_metrics(emotions_timeline, all_emotion_scores)
        
        result = {
            'video_path': video_path,
            'analysis_timestamp': datetime.now().isoformat(),
            'fps': fps,
            'frame_interval': frame_interval,
            'total_frames_analyzed': total_frames,
            'duration_seconds': total_frames * frame_interval,
            'emotions_timeline': emotions_timeline,
            'metrics': metrics,
            'emotion_scores_stats': all_emotion_scores
        }
        
        return result
    
    def _calculate_metrics(self, 
                          emotions_timeline: List[Dict],
                          all_emotion_scores: Dict) -> Dict:
        """
        Tính toán các chỉ số quan trọng từ kết quả
        
        Args:
            emotions_timeline: danh sách emotion per frame
            all_emotion_scores: dict scores per emotion
        
        Returns:
            Dict metrics
        """
        # Dominant emotion
        emotion_counts = {}
        for item in emotions_timeline:
            if item['emotion'] != 'No_Face':
                emotion = item['emotion']
                emotion_counts[emotion] = emotion_counts.get(emotion, 0) + 1
        
        dominant_emotion = max(emotion_counts.items(), key=lambda x: x[1])[0] if emotion_counts else 'Unknown'
        
        # Positive/Negative scores
        positive_scores = []
        negative_scores = []
        
        for item in emotions_timeline:
            scores = item['emotion_scores']
            positive_scores.append(scores.get('Happy', 0) + scores.get('Surprise', 0))
            negative_scores.append(scores.get('Angry', 0) + scores.get('Sad', 0) + 
                                  scores.get('Disgust', 0) + scores.get('Fear', 0))
        
        avg_positive = np.mean(positive_scores) if positive_scores else 0
        avg_negative = np.mean(negative_scores) if negative_scores else 0
        
        positive_score = (avg_positive / (avg_positive + avg_negative + 0.001)) * 100 if (avg_positive + avg_negative) > 0 else 0
        negative_score = (avg_negative / (avg_positive + avg_negative + 0.001)) * 100 if (avg_positive + avg_negative) > 0 else 0
        
        # Emotional peaks (frames có emotion score cao)
        peaks = self._find_emotional_peaks(emotions_timeline)
        
        # Average emotions
        avg_emotions = {}
        for emotion in self.detector.EMOTIONS:
            if all_emotion_scores[emotion]:
                avg_emotions[emotion] = np.mean(all_emotion_scores[emotion])
            else:
                avg_emotions[emotion] = 0.0
        
        return {
            'dominant_emotion': dominant_emotion,
            'positive_score': round(positive_score, 2),  # %
            'negative_score': round(negative_score, 2),  # %
            'emotional_resonance': round(max(avg_positive, avg_negative) * 100, 2),  # Rating 0-100
            'average_emotion_scores': avg_emotions,
            'emotional_peak_moments': peaks,
            'frames_with_faces': sum(1 for item in emotions_timeline if item['faces_detected'] > 0),
            'frames_without_faces': sum(1 for item in emotions_timeline if item['faces_detected'] == 0)
        }
    
    def _find_emotional_peaks(self, 
                             emotions_timeline: List[Dict],
                             threshold_percentile: int = 75) -> List[Dict]:
        """
        Tìm các moments có cảm xúc mạnh nhất
        
        Args:
            emotions_timeline: danh sách emotion per frame
            threshold_percentile: percentile để xác định peaks
        
        Returns:
            Danh sách peak moments
        """
        # Tính emotional intensity cho mỗi frame
        intensities = []
        for item in emotions_timeline:
            if item['emotion'] != 'No_Face':
                scores = list(item['emotion_scores'].values())
                intensity = max(scores)  # Max confidence score
                intensities.append(intensity)
            else:
                intensities.append(0)
        
        if not intensities:
            return []
        
        # Tìm threshold
        threshold = np.percentile(intensities, threshold_percentile)
        
        # Tìm peaks
        peaks = []
        for idx, item in enumerate(emotions_timeline):
            if item['emotion'] != 'No_Face':
                intensity = max(item['emotion_scores'].values())
                if intensity >= threshold:
                    peaks.append({
                        'timestamp': item['timestamp'],
                        'emotion': item['emotion'],
                        'intensity': round(intensity, 3),
                        'frame_id': item['frame_id']
                    })
        
        # Limit số peaks (max 5)
        peaks = sorted(peaks, key=lambda x: x['intensity'], reverse=True)[:5]
        
        return peaks


class VideoComparator:
    """
    So sánh hai videos (A/B Testing)
    """
    
    def __init__(self, video_processor: VideoProcessor):
        """
        Args:
            video_processor: VideoProcessor instance
        """
        self.processor = video_processor
    
    def compare_videos(self, 
                      video_a_path: str, 
                      video_b_path: str,
                      frame_interval: float = 0.5) -> Dict:
        """
        Phân tích và so sánh hai videos
        
        Args:
            video_a_path: đường dẫn video A
            video_b_path: đường dẫn video B
            frame_interval: frame interval (giây)
        
        Returns:
            Dict so sánh chi tiết
        """
        # Analyze cả hai videos
        result_a = self.processor.analyze_video(video_a_path, frame_interval)
        result_b = self.processor.analyze_video(video_b_path, frame_interval)
        
        # Tính toán comparison
        comparison = {
            'version_a': result_a,
            'version_b': result_b,
            'comparison_metrics': self._calculate_comparison_metrics(result_a, result_b),
            'insights': self._generate_insights(result_a, result_b)
        }
        
        return comparison
    
    def _calculate_comparison_metrics(self, result_a: Dict, result_b: Dict) -> Dict:
        """
        Tính toán các chỉ số so sánh
        """
        metrics_a = result_a['metrics']
        metrics_b = result_b['metrics']
        
        # Positive score diff
        positive_diff = metrics_b['positive_score'] - metrics_a['positive_score']
        
        # Negative score diff
        negative_diff = metrics_b['negative_score'] - metrics_a['negative_score']
        
        # Emotional resonance diff
        resonance_diff = metrics_b['emotional_resonance'] - metrics_a['emotional_resonance']
        
        return {
            'positive_score_diff': round(positive_diff, 2),  # Positive: B better
            'negative_score_diff': round(negative_diff, 2),
            'emotional_resonance_diff': round(resonance_diff, 2),
            'dominant_emotion_a': metrics_a['dominant_emotion'],
            'dominant_emotion_b': metrics_b['dominant_emotion'],
            'better_version': 'B' if resonance_diff > 0 else 'A',
            'improvement_percentage': round(abs(resonance_diff), 2)
        }
    
    def _generate_insights(self, result_a: Dict, result_b: Dict) -> List[str]:
        """
        Tạo ra insights text so sánh
        """
        insights = []
        comp = self._calculate_comparison_metrics(result_a, result_b)
        
        # Insight 1: Positive score
        if comp['positive_score_diff'] > 5:
            insights.append(f"📈 Version B tạo cảm xúc tích cực cao hơn {comp['positive_score_diff']:.1f}%")
        elif comp['positive_score_diff'] < -5:
            insights.append(f"📈 Version A tạo cảm xúc tích cực cao hơn {abs(comp['positive_score_diff']):.1f}%")
        
        # Insight 2: Negative score
        if comp['negative_score_diff'] > 5:
            insights.append(f"⚠️ Version B gây cảm xúc tiêu cực hơn {comp['negative_score_diff']:.1f}%")
        elif comp['negative_score_diff'] < -5:
            insights.append(f"✅ Version B giảm cảm xúc tiêu cực so với A ({abs(comp['negative_score_diff']):.1f}%)")
        
        # Insight 3: Overall winner
        if comp['emotional_resonance_diff'] > 0:
            insights.append(f"🎯 Version B có resonance cao hơn {comp['improvement_percentage']:.1f} điểm")
        else:
            insights.append(f"🎯 Version A có resonance cao hơn {comp['improvement_percentage']:.1f} điểm")
        
        # Insight 4: Dominant emotions
        if comp['dominant_emotion_a'] != comp['dominant_emotion_b']:
            insights.append(f"💭 Version A: {comp['dominant_emotion_a']}, Version B: {comp['dominant_emotion_b']}")
        
        if not insights:
            insights.append("📊 Hai phiên bản có performance tương tự")
        
        return insights
