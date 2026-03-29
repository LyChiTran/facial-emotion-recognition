"""
Module tạo báo cáo PDF và CSV
"""

import csv
import os
from pathlib import Path
from typing import Dict, List
from datetime import datetime
from io import BytesIO
import base64

HTML = None
CSS = None

try:
    from weasyprint import HTML, CSS
except Exception as e:
    # WeasyPrint เวค in Windows without system dependencies
    print(f"⚠ WeasyPrint not available: {e}")
    HTML = None
    CSS = None

import pandas as pd


class ReportGenerator:
    """
    Generate reports (PDF, CSV) từ kết quả phân tích
    """
    
    def __init__(self, output_dir: str = "outputs"):
        """
        Args:
            output_dir: thư mục lưu output
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def generate_csv_report(self, analysis_result: Dict, filename: str = None) -> str:
        """
        Generate CSV report từ video analysis
        
        Args:
            analysis_result: kết quả từ video_processor.analyze_video()
            filename: tên file (optional)
        
        Returns:
            Đường dẫn file CSV
        """
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"emotion_analysis_{timestamp}.csv"
        
        filepath = self.output_dir / filename
        
        # Chi tiết từng frame
        rows = []
        for item in analysis_result['emotions_timeline']:
            row = {
                'Frame ID': item['frame_id'],
                'Timestamp (s)': item['timestamp'],
                'Emotion': item['emotion'],
                'Faces Detected': item['faces_detected']
            }
            
            # Thêm confidence scores cho tất cả emotions
            for emotion, score in item['emotion_scores'].items():
                row[f'{emotion} Score'] = f"{score:.4f}"
            
            rows.append(row)
        
        # Write to CSV
        if rows:
            df = pd.DataFrame(rows)
            df.to_csv(filepath, index=False, encoding='utf-8')
            print(f"✓ CSV report saved: {filepath}")
        
        return str(filepath)
    
    def generate_summary_csv(self, metrics: Dict, filename: str = None) -> str:
        """
        Generate summary CSV với các metrics chính
        
        Args:
            metrics: dict metrics từ analysis
            filename: tên file
        
        Returns:
            Đường dẫn file
        """
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"emotion_summary_{timestamp}.csv"
        
        filepath = self.output_dir / filename
        
        # Tạo summary data
        summary_data = {
            'Metric': [],
            'Value': []
        }
        
        summary_data['Metric'].extend([
            'Dominant Emotion',
            'Positive Score (%)',
            'Negative Score (%)',
            'Emotional Resonance (0-100)',
            'Frames with Faces',
            'Frames without Faces'
        ])
        
        summary_data['Value'].extend([
            metrics.get('dominant_emotion', 'N/A'),
            f"{metrics.get('positive_score', 0):.2f}",
            f"{metrics.get('negative_score', 0):.2f}",
            f"{metrics.get('emotional_resonance', 0):.2f}",
            metrics.get('frames_with_faces', 0),
            metrics.get('frames_without_faces', 0)
        ])
        
        df = pd.DataFrame(summary_data)
        df.to_csv(filepath, index=False, encoding='utf-8')
        
        print(f"✓ Summary CSV saved: {filepath}")
        return str(filepath)
    
    def generate_emotion_scores_csv(self, analysis_result: Dict, filename: str = None) -> str:
        """
        Generate CSV với average emotion scores
        """
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"emotion_scores_{timestamp}.csv"
        
        filepath = self.output_dir / filename
        
        avg_scores = analysis_result['metrics'].get('average_emotion_scores', {})
        
        data = {
            'Emotion': list(avg_scores.keys()),
            'Average Score': [f"{v:.4f}" for v in avg_scores.values()]
        }
        
        df = pd.DataFrame(data)
        df.to_csv(filepath, index=False, encoding='utf-8')
        
        print(f"✓ Emotion scores CSV saved: {filepath}")
        return str(filepath)
    
    def generate_peaks_csv(self, analysis_result: Dict, filename: str = None) -> str:
        """
        Generate CSV cho emotional peaks
        """
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"emotional_peaks_{timestamp}.csv"
        
        filepath = self.output_dir / filename
        
        peaks = analysis_result['metrics'].get('emotional_peak_moments', [])
        
        if peaks:
            data = {
                'Timestamp (s)': [p['timestamp'] for p in peaks],
                'Emotion': [p['emotion'] for p in peaks],
                'Intensity': [f"{p['intensity']:.4f}" for p in peaks],
                'Frame ID': [p['frame_id'] for p in peaks]
            }
            
            df = pd.DataFrame(data)
            df.to_csv(filepath, index=False, encoding='utf-8')
            print(f"✓ Emotional peaks CSV saved: {filepath}")
        
        return str(filepath)
    
    def generate_comparison_csv(self, comparison_result: Dict, filename: str = None) -> str:
        """
        Generate CSV cho A/B comparison
        """
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"comparison_{timestamp}.csv"
        
        filepath = self.output_dir / filename
        
        metrics_a = comparison_result['version_a']['metrics']
        metrics_b = comparison_result['version_b']['metrics']
        comp_metrics = comparison_result['comparison_metrics']
        
        data = {
            'Metric': [
                'Dominant Emotion',
                'Positive Score (%)',
                'Negative Score (%)',
                'Emotional Resonance (0-100)',
                'Frames with Faces'
            ],
            'Version A': [
                metrics_a.get('dominant_emotion', 'N/A'),
                f"{metrics_a.get('positive_score', 0):.2f}",
                f"{metrics_a.get('negative_score', 0):.2f}",
                f"{metrics_a.get('emotional_resonance', 0):.2f}",
                metrics_a.get('frames_with_faces', 0)
            ],
            'Version B': [
                metrics_b.get('dominant_emotion', 'N/A'),
                f"{metrics_b.get('positive_score', 0):.2f}",
                f"{metrics_b.get('negative_score', 0):.2f}",
                f"{metrics_b.get('emotional_resonance', 0):.2f}",
                metrics_b.get('frames_with_faces', 0)
            ],
            'Difference': [
                '',
                f"{comp_metrics['positive_score_diff']:+.2f}",
                f"{comp_metrics['negative_score_diff']:+.2f}",
                f"{comp_metrics['emotional_resonance_diff']:+.2f}",
                ''
            ]
        }
        
        df = pd.DataFrame(data)
        df.to_csv(filepath, index=False, encoding='utf-8')
        
        print(f"✓ Comparison CSV saved: {filepath}")
        return str(filepath)
    
    def generate_pdf_report(self, analysis_result: Dict, filename: str = None) -> str:
        """
        Generate PDF report - SIMPLIFIED VERSION (WeasyPrint có thể không available)
        Nếu WeasyPrint không có, return path CSV thay vì PDF
        
        Args:
            analysis_result: kết quả phân tích
            filename: tên file
        
        Returns:
            Đường dẫn file
        """
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"emotion_report_{timestamp}"
        
        # Tạo HTML content
        html_content = self._generate_html_report(analysis_result)
        
        # Thử tạo PDF nếu WeasyPrint available
        if HTML is not None:
            try:
                pdf_path = self.output_dir / f"{filename}.pdf"
                HTML(string=html_content).write_pdf(str(pdf_path))
                print(f"✓ PDF report saved: {pdf_path}")
                return str(pdf_path)
            except Exception as e:
                print(f"⚠ PDF generation failed: {e}. Saving CSV instead...")
        else:
            print("⚠ WeasyPrint not installed. Generating CSV report instead...")
        
        # Fallback to CSV if PDF fails
        return self.generate_summary_csv(analysis_result['metrics'], f"{filename}.csv")
    
    def _generate_html_report(self, analysis_result: Dict) -> str:
        """
        Generate HTML content cho report
        """
        metrics = analysis_result['metrics']
        
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <title>Ad Emotion Analyzer Report</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 40px; color: #333; }}
                h1 {{ color: #1a73e8; border-bottom: 3px solid #1a73e8; padding-bottom: 10px; }}
                h2 {{ color: #34a853; margin-top: 30px; }}
                .metric {{ display: inline-block; margin: 15px; padding: 15px; border: 1px solid #ddd; border-radius: 5px; }}
                .metric-value {{ font-size: 24px; font-weight: bold; color: #1a73e8; }}
                .metric-label {{ color: #666; font-size: 14px; }}
                table {{ width: 100%; border-collapse: collapse; margin-top: 15px; }}
                th, td {{ padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }}
                th {{ background-color: #f2f2f2; }}
                .positive {{ color: #34a853; }}
                .negative {{ color: #ea4335; }}
                footer {{ margin-top: 50px; color: #999; font-size: 12px; text-align: center; }}
            </style>
        </head>
        <body>
            <h1>📊 Ad Emotion Analyzer Report</h1>
            
            <div class="analysis-header">
                <p><strong>Analysis Time:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                <p><strong>Video Duration:</strong> {analysis_result.get('duration_seconds', 0):.2f}s</p>
                <p><strong>Frames Analyzed:</strong> {analysis_result.get('total_frames_analyzed', 0)}</p>
            </div>
            
            <h2>Key Metrics</h2>
            <div class="metric">
                <div class="metric-label">Dominant Emotion</div>
                <div class="metric-value">{metrics.get('dominant_emotion', 'N/A')}</div>
            </div>
            
            <div class="metric">
                <div class="metric-label">Positive Score</div>
                <div class="metric-value positive">{metrics.get('positive_score', 0):.1f}%</div>
            </div>
            
            <div class="metric">
                <div class="metric-label">Negative Score</div>
                <div class="metric-value negative">{metrics.get('negative_score', 0):.1f}%</div>
            </div>
            
            <div class="metric">
                <div class="metric-label">Emotional Resonance</div>
                <div class="metric-value">{metrics.get('emotional_resonance', 0):.1f}/100</div>
            </div>
            
            <h2>Average Emotion Scores</h2>
            <table>
                <tr>
                    <th>Emotion</th>
                    <th>Score</th>
                </tr>
        """
        
        avg_emotions = metrics.get('average_emotion_scores', {})
        for emotion, score in avg_emotions.items():
            html += f"<tr><td>{emotion}</td><td>{score:.4f}</td></tr>"
        
        html += """
            </table>
            
            <h2>Emotional Peaks</h2>
            <table>
                <tr>
                    <th>Timestamp (s)</th>
                    <th>Emotion</th>
                    <th>Intensity</th>
                </tr>
        """
        
        peaks = metrics.get('emotional_peak_moments', [])
        for peak in peaks:
            html += f"<tr><td>{peak['timestamp']:.2f}</td><td>{peak['emotion']}</td><td>{peak['intensity']:.4f}</td></tr>"
        
        html += """
            </table>
            
            <footer>
                <p>Generated by Ad Emotion Analyzer - Privacy First: No original images stored</p>
            </footer>
        </body>
        </html>
        """
        
        return html
    
    def generate_full_report_zip(self, analysis_result: Dict) -> str:
        """
        Generate comprehensive report package (.zip) chứa:
        - Summary CSV
        - Detailed CSV
        - Emotion Scores CSV
        - Emotional Peaks CSV
        - HTML Report
        
        Args:
            analysis_result: kết quả phân tích
        
        Returns:
            Đường dẫn file zip
        """
        import zipfile
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        zip_filename = f"emotion_report_full_{timestamp}.zip"
        zip_path = self.output_dir / zip_filename
        
        # Generate các file reports
        csv_summary = self.generate_summary_csv(analysis_result['metrics'])
        csv_detailed = self.generate_csv_report(analysis_result)
        csv_scores = self.generate_emotion_scores_csv(analysis_result)
        csv_peaks = self.generate_peaks_csv(analysis_result)
        
        # Create zip
        with zipfile.ZipFile(str(zip_path), 'w', zipfile.ZIP_DEFLATED) as zipf:
            zipf.write(csv_summary, arcname=Path(csv_summary).name)
            zipf.write(csv_detailed, arcname=Path(csv_detailed).name)
            zipf.write(csv_scores, arcname=Path(csv_scores).name)
            zipf.write(csv_peaks, arcname=Path(csv_peaks).name)
        
        print(f"✓ Full report package saved: {zip_path}")
        return str(zip_path)
