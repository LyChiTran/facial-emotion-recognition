"""
Utility functions cho ứng dụng
"""

import json
import sqlite3
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots


class DatabaseManager:
    """
    Quản lý database SQLite cho lưu trữ lịch sử phân tích
    Privacy-first: chỉ lưu metadata và emotion scores, không lưu ảnh gốc
    """
    
    def __init__(self, db_path: str = "data/analysis_history.db"):
        """
        Khởi tạo database manager
        
        Args:
            db_path: đường dẫn database file
        """
        self.db_path = db_path
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_database()
    
    def _init_database(self):
        """Tạo các tables nếu chưa tồn tại"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Table cho lịch sử analyses
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS analyses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                analysis_id TEXT UNIQUE NOT NULL,
                analysis_type TEXT NOT NULL,  -- 'image', 'video', 'comparison'
                timestamp TEXT NOT NULL,
                video_duration REAL,
                total_frames INTEGER,
                dominant_emotion TEXT,
                positive_score REAL,
                negative_score REAL,
                emotional_resonance REAL,
                metadata TEXT  -- JSON string cho extra data
            )
        """)
        
        # Table cho emotional peaks
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS emotional_peaks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                analysis_id TEXT NOT NULL,
                timestamp REAL NOT NULL,
                emotion TEXT NOT NULL,
                intensity REAL NOT NULL,
                FOREIGN KEY (analysis_id) REFERENCES analyses(analysis_id)
            )
        """)
        
        # Table cho A/B comparisons
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS comparisons (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                comparison_id TEXT UNIQUE NOT NULL,
                timestamp TEXT NOT NULL,
                video_a_analysis_id TEXT NOT NULL,
                video_b_analysis_id TEXT NOT NULL,
                resonance_diff REAL,
                positive_diff REAL,
                negative_diff REAL,
                winner TEXT,
                insights TEXT,  -- JSON string
                FOREIGN KEY (video_a_analysis_id) REFERENCES analyses(analysis_id),
                FOREIGN KEY (video_b_analysis_id) REFERENCES analyses(analysis_id)
            )
        """)
        
        conn.commit()
        conn.close()
    
    def save_analysis(self, analysis_result: Dict, analysis_type: str) -> str:
        """
        Lưu kết quả phân tích vào database
        
        Args:
            analysis_result: kết quả từ video_processor hoặc model
            analysis_type: 'image', 'video', 'comparison'
        
        Returns:
            analysis_id
        """
        import uuid
        analysis_id = str(uuid.uuid4())
        
        metrics = analysis_result.get('metrics', {})
        metadata = {
            'frame_interval': analysis_result.get('frame_interval'),
            'fps': analysis_result.get('fps')
        }
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO analyses 
            (analysis_id, analysis_type, timestamp, video_duration, total_frames,
             dominant_emotion, positive_score, negative_score, emotional_resonance, metadata)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            analysis_id,
            analysis_type,
            datetime.now().isoformat(),
            analysis_result.get('duration_seconds'),
            analysis_result.get('total_frames_analyzed'),
            metrics.get('dominant_emotion'),
            metrics.get('positive_score'),
            metrics.get('negative_score'),
            metrics.get('emotional_resonance'),
            json.dumps(metadata)
        ))
        
        # Lưu emotional peaks
        for peak in metrics.get('emotional_peak_moments', []):
            cursor.execute("""
                INSERT INTO emotional_peaks (analysis_id, timestamp, emotion, intensity)
                VALUES (?, ?, ?, ?)
            """, (
                analysis_id,
                peak['timestamp'],
                peak['emotion'],
                peak['intensity']
            ))
        
        conn.commit()
        conn.close()
        
        return analysis_id
    
    def save_comparison(self, comparison_result: Dict) -> str:
        """
        Lưu kết quả A/B comparison
        """
        import uuid
        comparison_id = str(uuid.uuid4())
        
        comp_metrics = comparison_result['comparison_metrics']
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO comparisons 
            (comparison_id, timestamp, video_a_analysis_id, video_b_analysis_id,
             resonance_diff, positive_diff, negative_diff, winner, insights)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            comparison_id,
            datetime.now().isoformat(),
            None,  # analysis_ids sẽ được update sau
            None,
            comp_metrics['emotional_resonance_diff'],
            comp_metrics['positive_score_diff'],
            comp_metrics['negative_score_diff'],
            comp_metrics['better_version'],
            json.dumps(comparison_result['insights'])
        ))
        
        conn.commit()
        conn.close()
        
        return comparison_id
    
    def get_history(self, limit: int = 20) -> List[Dict]:
        """Lấy lịch sử phân tích"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id, analysis_id, analysis_type, timestamp, dominant_emotion,
                   positive_score, negative_score, emotional_resonance, video_duration
            FROM analyses
            ORDER BY timestamp DESC
            LIMIT ?
        """, (limit,))
        
        rows = cursor.fetchall()
        conn.close()
        
        results = []
        for row in rows:
            results.append({
                'db_id': row[0],
                'analysis_id': row[1],
                'type': row[2],
                'timestamp': row[3],
                'dominant_emotion': row[4],
                'positive_score': row[5],
                'negative_score': row[6],
                'resonance': row[7],
                'duration': row[8]
            })
        
        return results


class VisualizationCreator:
    """
    Tạo các biểu đồ đẹp using Plotly
    """
    
    @staticmethod
    def create_emotion_bar_chart(emotion_scores: Dict) -> go.Figure:
        """
        Tạo biểu đồ cột cho emotion scores
        
        Args:
            emotion_scores: dict {emotion: score}
        
        Returns:
            Plotly figure
        """
        emotions = list(emotion_scores.keys())
        scores = list(emotion_scores.values())
        
        # Màu sắc cho từng emotion
        colors = {
            'Angry': '#FF4444',
            'Disgust': '#8B4513',
            'Fear': '#9370DB',
            'Happy': '#FFD700',
            'Sad': '#4169E1',
            'Surprise': '#FF69B4',
            'Neutral': '#A9A9A9'
        }
        
        bar_colors = [colors.get(e, '#808080') for e in emotions]
        
        fig = go.Figure(data=[
            go.Bar(
                x=emotions, 
                y=scores,
                marker_color=bar_colors,
                text=[f'{s:.1%}' for s in scores],
                textposition='outside'
            )
        ])
        
        fig.update_layout(
            title="Phân bố cảm xúc",
            xaxis_title="Cảm xúc",
            yaxis_title="Confidence Score",
            height=400,
            template='plotly_white',
            showlegend=False
        )
        
        return fig
    
    @staticmethod
    def create_timeline_chart(emotions_timeline: List[Dict]) -> go.Figure:
        """
        Tạo timeline chart cho toàn bộ video
        
        Args:
            emotions_timeline: list emotion data per frame
        
        Returns:
            Plotly figure
        """
        # Tập hợp scores cho từng emotion theo thời gian
        timestamps = []
        emotion_data = {emotion: [] for emotion in ['Angry', 'Disgust', 'Fear', 'Happy', 'Sad', 'Surprise', 'Neutral']}
        
        for item in emotions_timeline:
            if item['emotion'] != 'No_Face':
                timestamps.append(item['timestamp'])
                for emotion, score in item['emotion_scores'].items():
                    emotion_data[emotion].append(score)
        
        fig = make_subplots(specs=[[{"secondary_y": False}]])
        
        colors = {
            'Happy': '#FFD700',
            'Surprise': '#FF69B4',
            'Angry': '#FF4444',
            'Sad': '#4169E1',
            'Disgust': '#8B4513',
            'Fear': '#9370DB',
            'Neutral': '#A9A9A9'
        }
        
        # Add traces cho tất cả emotions
        for emotion in emotion_data:
            if emotion_data[emotion]:
                fig.add_trace(
                    go.Scatter(
                        x=timestamps,
                        y=emotion_data[emotion],
                        name=emotion,
                        mode='lines',
                        line=dict(width=2, color=colors.get(emotion, '#808080')),
                        stackgroup=None
                    )
                )
        
        fig.update_layout(
            title="Timeline: Phân tích cảm xúc theo thời gian",
            xaxis_title="Thời gian (giây)",
            yaxis_title="Confidence Score",
            height=400,
            template='plotly_white',
            hovermode='x unified'
        )
        
        return fig
    
    @staticmethod
    def create_comparison_chart(result_a: Dict, result_b: Dict) -> go.Figure:
        """
        Tạo chart so sánh hai videos side-by-side
        """
        metrics_a = result_a['metrics']
        metrics_b = result_b['metrics']
        
        categories = ['Positive Score', 'Negative Score', 'Emotional Resonance']
        values_a = [
            metrics_a['positive_score'],
            metrics_a['negative_score'],
            metrics_a['emotional_resonance']
        ]
        values_b = [
            metrics_b['positive_score'],
            metrics_b['negative_score'],
            metrics_b['emotional_resonance']
        ]
        
        fig = go.Figure(data=[
            go.Bar(name='Version A', x=categories, y=values_a),
            go.Bar(name='Version B', x=categories, y=values_b)
        ])
        
        fig.update_layout(
            title="So sánh A/B: Chỉ số chính",
            barmode='group',
            height=400,
            template='plotly_white'
        )
        
        return fig
    
    @staticmethod
    def create_gauge_chart(value: float, title: str) -> go.Figure:
        """
        Tạo gauge chart cho một metric
        """
        fig = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=value,
            title={'text': title},
            delta={'reference': 50},
            gauge={
                'axis': {'range': [0, 100]},
                'bar': {'color': "darkblue"},
                'steps': [
                    {'range': [0, 25], 'color': "lightgray"},
                    {'range': [25, 50], 'color': "gray"},
                    {'range': [50, 75], 'color': "lightgreen"},
                    {'range': [75, 100], 'color': "green"}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 90
                }
            }
        ))
        
        fig.update_layout(height=400)
        return fig


class AnalysisFilter:
    """
    Lọc và thống kê dữ liệu phân tích
    """
    
    @staticmethod
    def get_statistics(analyses: List[Dict]) -> Dict:
        """
        Tính toán thống kê từ danh sách analyses
        """
        if not analyses:
            return {}
        
        scores = [a['resonance'] for a in analyses if a.get('resonance')]
        positive_scores = [a['positive_score'] for a in analyses if a.get('positive_score')]
        
        return {
            'total_analyses': len(analyses),
            'avg_resonance': round(np.mean(scores), 2) if scores else 0,
            'max_resonance': round(np.max(scores), 2) if scores else 0,
            'min_resonance': round(np.min(scores), 2) if scores else 0,
            'avg_positive_score': round(np.mean(positive_scores), 2) if positive_scores else 0,
            'most_common_emotion': AnalysisFilter._get_most_common(analyses)
        }
    
    @staticmethod
    def _get_most_common(analyses: List[Dict]) -> str:
        """Tìm cảm xúc phổ biến nhất"""
        emotions = {}
        for a in analyses:
            if a.get('dominant_emotion'):
                emotion = a['dominant_emotion']
                emotions[emotion] = emotions.get(emotion, 0) + 1
        
        if not emotions:
            return 'Unknown'
        
        return max(emotions.items(), key=lambda x: x[1])[0]
