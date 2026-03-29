"""
Ad Emotion Analyzer - Main Gradio Interface
Công cụ phân tích cảm xúc khuôn mặt khi xem quảng cáo
"""

import gradio as gr
import numpy as np
import cv2
from pathlib import Path
import os
import shutil
from typing import Optional, Tuple, List
import tempfile

# Import custom modules
from app.models.emotion_model import EmotionDetector
from app.core.video_processor import VideoProcessor, VideoComparator
from app.core.report_generator import ReportGenerator
from app.utils.visualization import VisualizationCreator, DatabaseManager, AnalysisFilter

# ============================================================
# GLOBAL VARIABLES & INITIALIZATION
# ============================================================

ALLOWED_VIDEO_FORMATS = ('.mp4', '.avi', '.mov', '.flv', '.mkv')
MAX_VIDEO_DURATION = 300  # 5 phút

# Initialize models and processors
print("🚀 Initializing Ad Emotion Analyzer...")

try:
    emotion_detector = EmotionDetector(device='cpu')  # Change to 'cuda' for GPU
    print("✓ Emotion Detector initialized")
except Exception as e:
    print(f"⚠ Error initializing detector: {e}")
    emotion_detector = None

video_processor = VideoProcessor(emotion_detector, max_duration_seconds=MAX_VIDEO_DURATION)
video_comparator = VideoComparator(video_processor)
report_generator = ReportGenerator()
db_manager = DatabaseManager()

print("✓ All components initialized")


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def validate_video_file(file_path: Optional[str]) -> Tuple[bool, str]:
    """Kiểm tra file video hợp lệ"""
    if not file_path:
        return False, "❌ Vui lòng upload file video"
    
    file_ext = Path(file_path).suffix.lower()
    if file_ext not in ALLOWED_VIDEO_FORMATS:
        return False, f"❌ Format không hỗ trợ. Cho phép: {', '.join(ALLOWED_VIDEO_FORMATS)}"
    
    return video_processor.validate_video(file_path)


def format_analysis_result(result: dict) -> str:
    """Format kết quả analysis thành text đẹp"""
    metrics = result.get('metrics', {})
    
    text = f"""
    ╔══════════════════════════════════════════════════════════╗
    ║          EMOTION ANALYSIS RESULTS                         ║
    ╚══════════════════════════════════════════════════════════╝
    
    📊 BASIC INFO
    ├─ Duration: {result.get('duration_seconds', 0):.2f}s
    ├─ Frames Analyzed: {result.get('total_frames_analyzed', 0)}
    ├─ Frames with Faces: {metrics.get('frames_with_faces', 0)}
    └─ Frames without Faces: {metrics.get('frames_without_faces', 0)}
    
    💭 DOMINANT EMOTION
    └─ {metrics.get('dominant_emotion', 'N/A')}
    
    📈 EMOTIONAL RESONANCE SCORES
    ├─ Positive Score: {metrics.get('positive_score', 0):.1f}%
    ├─ Negative Score: {metrics.get('negative_score', 0):.1f}%
    └─ Overall Resonance: {metrics.get('emotional_resonance', 0):.1f}/100
    
    😊 AVERAGE EMOTION DISTRIBUTION
    """
    
    avg_emotions = metrics.get('average_emotion_scores', {})
    for emotion, score in avg_emotions.items():
        bar_length = int(score * 30)
        bar = '█' * bar_length + '░' * (30 - bar_length)
        text += f"    ├─ {emotion:10s}: {bar} {score:.1%}\n"
    
    text += f"\n    🎯 EMOTIONAL PEAKS ({len(metrics.get('emotional_peak_moments', []))} peaks found)\n"
    for i, peak in enumerate(metrics.get('emotional_peak_moments', []), 1):
        text += f"    ├─ Peak {i}: {peak['emotion']} at {peak['timestamp']:.2f}s (intensity: {peak['intensity']:.3f})\n"
    
    text += "\n"
    return text


# ============================================================
# TAB 1: SINGLE IMAGE ANALYSIS
# ============================================================

def analyze_single_image(image) -> Tuple:
    """Phân tích cảm xúc từ ảnh tĩnh"""
    if image is None:
        return None, "❌ Vui lòng upload ảnh", None
    
    try:
        # Check if detector is initialized
        if emotion_detector is None:
            return None, "❌ Emotion detector chưa được khởi tạo. Vui lòng kiểm tra installation", None
        
        # Convert Gradio PIL Image to OpenCV format
        if isinstance(image, np.ndarray):
            img_cv = image
        else:
            img_cv = np.array(image)
        
        # BGR conversion if needed
        if len(img_cv.shape) == 3 and img_cv.shape[2] == 3:
            img_cv = cv2.cvtColor(img_cv, cv2.COLOR_RGB2BGR)
        
        # Detect emotion
        result = emotion_detector.process_image(img_cv)
        
        # Draw faces with emotion labels
        annotated_img = emotion_detector.draw_faces(img_cv, result)
        annotated_img = cv2.cvtColor(annotated_img, cv2.COLOR_BGR2RGB)
        
        # Create emotion bar chart
        if result['emotion_scores']:
            chart = VisualizationCreator.create_emotion_bar_chart(result['emotion_scores'])
        else:
            chart = None
        
        # Format text result
        text_result = f"""
        ✅ ANALYSIS COMPLETE
        
        Total Faces Detected: {result['total_faces']}
        Dominant Emotion: {result['dominant_emotion']}
        
        📊 Emotion Confidence Scores:
        """
        
        for emotion, score in result['emotion_scores'].items():
            bar_length = int(score * 20)
            bar = '█' * bar_length + '░' * (20 - bar_length)
            text_result += f"\n        {emotion:10s}: {bar} {score:.1%}"
        
        return annotated_img, text_result, chart
        
    except Exception as e:
        return None, f"❌ Lỗi phân tích: {str(e)}", None


# ============================================================
# TAB 2: VIDEO ADVERTISEMENT ANALYSIS
# ============================================================

def analyze_video_upload(video_file, frame_interval: float) -> Tuple:
    """Analyze video quảng cáo"""
    if not video_file:
        return "❌ Vui lòng upload file video", None, None, None
    
    # Check if detector is initialized
    if emotion_detector is None:
        return "❌ Emotion detector chưa được khởi tạo. Vui lòng kiểm tra installation", None, None, None
    
    try:
        # Validate
        valid, msg = validate_video_file(video_file)
        if not valid:
            return f"❌ {msg}", None, None, None
        
        # Analyze
        result = video_processor.analyze_video(video_file, frame_interval=frame_interval)
        
        # Save to database
        analysis_id = db_manager.save_analysis(result, analysis_type='video')
        
        # Create visualizations
        timeline_chart = VisualizationCreator.create_timeline_chart(result['emotions_timeline'])
        
        # Format results text
        text_result = format_analysis_result(result)
        text_result += f"\n📌 Analysis ID: {analysis_id}\n"
        
        # Generate CSV report
        csv_report = report_generator.generate_summary_csv(result['metrics'])
        
        return text_result, timeline_chart, csv_report, result
        
    except Exception as e:
        return f"❌ Lỗi phân tích video: {str(e)}", None, None, None


def export_detailed_report(analysis_result) -> Optional[str]:
    """Export detailed report (multiple CSVs + optional PDF)"""
    if analysis_result is None:
        return None
    
    try:
        # Generate full report package
        zip_path = report_generator.generate_full_report_zip(analysis_result)
        return zip_path
    except Exception as e:
        print(f"❌ Error generating report: {e}")
        return None


# ============================================================
# TAB 3: A/B TESTING
# ============================================================

def analyze_ab_comparison(video_a, video_b, frame_interval: float) -> Tuple:
    """Compare hai videos"""
    if not video_a or not video_b:
        return "❌ Vui lòng upload cả hai video", None, None, None
    
    # Check if detector is initialized
    if emotion_detector is None:
        return "❌ Emotion detector chưa được khởi tạo. Vui lòng kiểm tra installation", None, None, None
    
    try:
        # Validate both videos
        valid_a, msg_a = validate_video_file(video_a)
        valid_b, msg_b = validate_video_file(video_b)
        
        if not valid_a:
            return f"❌ Video A: {msg_a}", None, None, None
        if not valid_b:
            return f"❌ Video B: {msg_b}", None, None, None
        
        # Compare
        comparison_result = video_comparator.compare_videos(video_a, video_b, frame_interval)
        
        # Create comparison chart
        comp_chart = VisualizationCreator.create_comparison_chart(
            comparison_result['version_a'],
            comparison_result['version_b']
        )
        
        # Format comparison text
        metrics_a = comparison_result['version_a']['metrics']
        metrics_b = comparison_result['version_b']['metrics']
        comp_metrics = comparison_result['comparison_metrics']
        insights = comparison_result['insights']
        
        text_result = f"""
        ╔════════════════════════════════════════════════════════╗
        ║          A/B COMPARISON RESULTS                        ║
        ╚════════════════════════════════════════════════════════╝
        
        📊 METRIC COMPARISON
        
        Metric                      Version A    Version B    Difference
        ─────────────────────────────────────────────────────────────
        Positive Score              {metrics_a['positive_score']:6.1f}%    {metrics_b['positive_score']:6.1f}%    {comp_metrics['positive_score_diff']:+6.1f}%
        Negative Score              {metrics_a['negative_score']:6.1f}%    {metrics_b['negative_score']:6.1f}%    {comp_metrics['negative_score_diff']:+6.1f}%
        Emotional Resonance         {metrics_a['emotional_resonance']:6.1f}     {metrics_b['emotional_resonance']:6.1f}     {comp_metrics['emotional_resonance_diff']:+6.1f}
        Frames with Faces           {metrics_a['frames_with_faces']:6d}     {metrics_b['frames_with_faces']:6d}
        
        🏆 WINNER: Version {comp_metrics['better_version']} ({comp_metrics['improvement_percentage']:.1f} points better)
        
        💡 INSIGHTS
        """
        
        for i, insight in enumerate(insights, 1):
            text_result += f"\n        {i}. {insight}"
        
        # Generate comparison CSV
        csv_report = report_generator.generate_comparison_csv(comparison_result)
        
        # Save comparison to database
        db_manager.save_comparison(comparison_result)
        
        return text_result, comp_chart, csv_report, comparison_result
        
    except Exception as e:
        return f"❌ Lỗi so sánh: {str(e)}", None, None, None


# ============================================================
# TAB 4: HISTORY & DASHBOARD
# ============================================================

def get_analysis_history() -> Tuple[str, str]:
    """Lấy lịch sử analyses từ database"""
    try:
        histories = db_manager.get_history(limit=20)
        
        if not histories:
            return "📭 Không có lịch sử phân tích", ""
        
        # Format history
        history_text = "📋 ANALYSIS HISTORY (Latest 20):\n\n"
        
        for h in histories:
            history_text += f"""
    ├─ ID: {h['analysis_id'][:8]}...
    ├─ Type: {h['type']}
    ├─ Time: {h['timestamp']}
    ├─ Emotion: {h['dominant_emotion']}
    ├─ Resonance: {h['resonance']:.1f}/100
    └─ Duration: {h['duration'] or 'N/A':.1f}s
    
    """
        
        # Calculate statistics
        stats = AnalysisFilter.get_statistics(histories)
        
        stats_text = f"""
        📊 STATISTICS
        
        Total Analyses: {stats.get('total_analyses', 0)}
        Avg Resonance: {stats.get('avg_resonance', 0):.1f}/100
        Max Resonance: {stats.get('max_resonance', 0):.1f}/100
        Min Resonance: {stats.get('min_resonance', 0):.1f}/100
        Most Common Emotion: {stats.get('most_common_emotion', 'N/A')}
        """
        
        return history_text, stats_text
        
    except Exception as e:
        return f"❌ Lỗi tải lịch sử: {e}", ""


# ============================================================
# ABOUT PAGE
# ============================================================

def get_about_content() -> str:
    """Return about page content"""
    return """
    # 🚀 Ad Emotion Analyzer
    
    ## Về ứng dụng
    
    **Ad Emotion Analyzer** là công cụ AI chuyên nghiệp giúp marketer và content creator:
    
    - 📊 **Phân tích cảm xúc thực tế** của khán giả khi xem quảng cáo
    - 📈 **Đo lường Emotional Resonance** - sức hút cảm xúc của creative
    - 🎯 **A/B Testing** - so sánh hiệu quả giữa các phiên bản quảng cáo
    - 💡 **Actionable Insights** - gợi ý cải thiện creative
    
    ## Lợi ích kinh doanh
    
    ### 1️⃣ Tăng ROI Quảng cáo
    - Xác định creative nào tạo engagement cao nhất
    - Tối ưu thời điểm cao điểm cảm xúc
    - Loại bỏ creative không hiệu quả sớm
    
    ### 2️⃣ Giảm Chi phí Sản xuất
    - Test giá rẻ trước khi sản xuất quy mô lớn
    - Biết chính xác cảm xúc nào hiệu quả nhất
    - Không phải sản xuất nhiều phiên bản
    
    ### 3️⃣ Tối ưu Creative
    - Cải thiện dựa trên dữ liệu cảm xúc thực tế
    - Xác định những khoảnh khắc "magic moments"
    - Hiểu rõ hơn về audience behavior
    
    ### 4️⃣ Lợi thế Cạnh tranh
    - Competitor không có data này
    - Đưa ra creative tốt hơn, nhanh hơn
    - Tăng market share media advertising
    
    ## Công nghệ
    
    - **Face Detection**: MediaPipe (mạnh mẽ, nhanh)
    - **Emotion Classification**: YOLOv8 Classification
    - **Video Processing**: OpenCV + MoviePy
    - **Frontend**: Gradio (user-friendly)
    - **Reports**: Pandas + Plotly
    - **Privacy**: Không lưu ảnh gốc, chỉ lưu metadata
    
    ## Các cảm xúc được phát hiện
    
    1. **😠 Angry** - Tức giận
    2. **🤢 Disgust** - Ghê tởm/Kỳ cục
    3. **😨 Fear** - Sợ/Lo lắng
    4. **😊 Happy** - Hạnh phúc/Vui vẻ
    5. **😢 Sad** - Buồn
    6. **😮 Surprise** - Ngạc nhiên
    7. **😐 Neutral** - Trung lập
    
    ## Quy trình A/B Testing
    
    ```
    Video A ──→ Emotion Analysis ──→ Results
         ↓              ↓              ↓
    Video B ──→ Comparison ◀────── Insights
    ```
    
    ## Privacy First
    
    ✅ Không lưu trữ ảnh gốc của người dùng
    ✅ Chỉ lưu metadata và emotion scores
    ✅ Phân tích ẩn danh
    ✅ Tuân thủ GDPR
    
    ---
    
    **Phiên bản**: 1.0.0
    **Cập nhật**: 2024
    **Liên hệ**: support@aademotionanalyzer.com
    """


# ============================================================
# GRADIO INTERFACE
# ============================================================

def create_interface():
    """Create Gradio interface"""
    
    with gr.Blocks(title="Ad Emotion Analyzer", theme=gr.themes.Soft()) as demo:
        
        # ═══════════════════════════════════════════════════
        # HEADER
        # ═══════════════════════════════════════════════════
        gr.HTML("""
        <div style="text-align: center; padding: 20px;">
            <h1 style="color: #1a73e8;">📊 Ad Emotion Analyzer</h1>
            <p style="color: #666; font-size: 16px;">
                Công cụ phân tích cảm xúc khuôn mặt khi xem quảng cáo - 
                Tối ưu creative, tăng ROI, giảm chi phí sản xuất
            </p>
        </div>
        """)
        
        with gr.Tabs():
            
            # ────────────────────────────────────────────────
            # TAB 1: SINGLE IMAGE ANALYSIS
            # ────────────────────────────────────────────────
            with gr.Tab("📸 Single Image Analysis"):
                gr.Markdown("### Upload ảnh để phân tích cảm xúc khuôn mặt")
                
                with gr.Row():
                    with gr.Column():
                        image_input = gr.Image(label="Upload Image", type="pil")
                        analyze_image_btn = gr.Button("🔍 Analyze Image", variant="primary")
                    
                    with gr.Column():
                        image_output = gr.Image(label="Annotated Result")
                
                result_text = gr.Textbox(label="📊 Analysis Results", lines=10, interactive=False)
                result_chart = gr.Plot(label="Emotion Distribution")
                
                analyze_image_btn.click(
                    fn=analyze_single_image,
                    inputs=[image_input],
                    outputs=[image_output, result_text, result_chart]
                )
            
            # ────────────────────────────────────────────────
            # TAB 2: VIDEO ANALYSIS
            # ────────────────────────────────────────────────
            with gr.Tab("🎬 Video Advertisement Analysis"):
                gr.Markdown("### Upload video quảng cáo để phân tích cảm xúc")
                gr.Markdown(f"⏱️ **Thời lượng tối đa**: {MAX_VIDEO_DURATION}s (5 phút)")
                
                with gr.Row():
                    video_input = gr.File(label="Upload Video (.mp4, .avi, .mov, etc.)", type="filepath")
                    frame_interval = gr.Slider(
                        minimum=0.1,
                        maximum=2,
                        value=0.5,
                        step=0.1,
                        label="Frame Interval (seconds)"
                    )
                
                analyze_video_btn = gr.Button("🎯 Analyze Video", variant="primary", size="lg")
                
                result_video_text = gr.Textbox(
                    label="📊 Analysis Results",
                    lines=15,
                    interactive=False
                )
                
                timeline_chart = gr.Plot(label="Emotion Timeline")
                
                with gr.Row():
                    csv_download = gr.File(label="📥 Download CSV Report")
                    pdf_export_btn = gr.Button("📄 Export Full Report (.zip)")
                
                pdf_download = gr.File(label="📦 Download Full Report Package", visible=False)
                
                # Store analysis result for export
                analysis_result_store = gr.State(value=None)
                
                analyze_video_btn.click(
                    fn=analyze_video_upload,
                    inputs=[video_input, frame_interval],
                    outputs=[result_video_text, timeline_chart, csv_download, analysis_result_store]
                )
                
                pdf_export_btn.click(
                    fn=export_detailed_report,
                    inputs=[analysis_result_store],
                    outputs=[pdf_download]
                )
            
            # ────────────────────────────────────────────────
            # TAB 3: A/B TESTING
            # ────────────────────────────────────────────────
            with gr.Tab("⚖️ A/B Testing"):
                gr.Markdown("### Upload hai phiên bản video để so sánh")
                
                with gr.Row():
                    with gr.Column():
                        video_a_input = gr.File(label="Video A", type="filepath")
                    
                    with gr.Column():
                        video_b_input = gr.File(label="Video B", type="filepath")
                
                frame_interval_ab = gr.Slider(
                    minimum=0.1,
                    maximum=2,
                    value=0.5,
                    step=0.1,
                    label="Frame Interval (seconds)"
                )
                
                compare_btn = gr.Button("⚔️ Compare Videos", variant="primary", size="lg")
                
                comparison_text = gr.Textbox(
                    label="📊 Comparison Results",
                    lines=15,
                    interactive=False
                )
                
                comparison_chart = gr.Plot(label="Side-by-side Comparison")
                
                with gr.Row():
                    comparison_csv = gr.File(label="📥 Download Comparison CSV")
                    export_comparison_btn = gr.Button("📄 Export Detailed Report")
                
                comparison_result_store = gr.State(value=None)
                comparison_download = gr.File(label="📦 Full Comparison Report", visible=False)
                
                compare_btn.click(
                    fn=analyze_ab_comparison,
                    inputs=[video_a_input, video_b_input, frame_interval_ab],
                    outputs=[comparison_text, comparison_chart, comparison_csv, comparison_result_store]
                )
                
                export_comparison_btn.click(
                    fn=export_detailed_report,
                    inputs=[comparison_result_store],
                    outputs=[comparison_download]
                )
            
            # ────────────────────────────────────────────────
            # TAB 4: HISTORY & DASHBOARD
            # ────────────────────────────────────────────────
            with gr.Tab("📈 History & Dashboard"):
                gr.Markdown("### Lịch sử phân tích và thống kê")
                
                history_refresh_btn = gr.Button("🔄 Refresh History", variant="secondary")
                
                with gr.Row():
                    with gr.Column():
                        history_text = gr.Textbox(
                            label="📋 Analysis History",
                            lines=20,
                            interactive=False
                        )
                    
                    with gr.Column():
                        stats_text = gr.Textbox(
                            label="📊 Statistics",
                            lines=10,
                            interactive=False
                        )
                
                history_refresh_btn.click(
                    fn=get_analysis_history,
                    outputs=[history_text, stats_text]
                )
            
            # ────────────────────────────────────────────────
            # TAB 5: ABOUT
            # ────────────────────────────────────────────────
            with gr.Tab("ℹ️ About"):
                gr.Markdown(get_about_content())
        
        # ═══════════════════════════════════════════════════
        # FOOTER
        # ═══════════════════════════════════════════════════
        gr.HTML("""
        <div style="text-align: center; color: #999; font-size: 12px; margin-top: 30px; padding: 20px;">
            <p>🔒 Privacy First: Không lưu trữ ảnh gốc • Chỉ lưu metadata và emotion scores</p>
            <p>💡 Ad Emotion Analyzer v1.0 • Powered by YOLOv8 + MediaPipe + Gradio</p>
        </div>
        """)
    
    return demo


if __name__ == "__main__":
    print("\n" + "="*60)
    print("🚀 AD EMOTION ANALYZER - Starting Server")
    print("="*60)
    print("📍 Open browser at: http://localhost:7860")
    print("⚙️  Device: CPU (change to 'cuda' in code for GPU support)")
    print("="*60 + "\n")
    
    demo = create_interface()
    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False,
        show_error=True
    )
