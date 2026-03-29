"""
Ví dụ về API programmatic usage
Cách sử dụng Ad Emotion Analyzer ngoài Gradio interface
"""

import numpy as np
import cv2
from pathlib import Path

# Import main components
from app.models.emotion_model import EmotionDetector
from app.core.video_processor import VideoProcessor, VideoComparator
from app.core.report_generator import ReportGenerator
from app.utils.visualization import VisualizationCreator, DatabaseManager

# ══════════════════════════════════════════════════════════════
# EXAMPLE 1: Single Image Analysis
# ══════════════════════════════════════════════════════════════

def example_image_analysis():
    """Phân tích ảnh đơn lẻ"""
    print("\n" + "="*60)
    print("EXAMPLE 1: Single Image Analysis")
    print("="*60)
    
    # Khởi tạo detector
    detector = EmotionDetector(device='cpu')
    
    # Load ảnh (hoặc capture từ webcam)
    image_path = "test_data/sample.jpg"
    if Path(image_path).exists():
        image = cv2.imread(image_path)
    else:
        # Tạo dummy image nếu không có file
        image = np.ones((480, 640, 3), dtype=np.uint8) * 255
    
    # Process image
    result = detector.process_image(image)
    
    # In kết quả
    print(f"\n✓ Total faces detected: {result['total_faces']}")
    print(f"✓ Dominant emotion: {result['dominant_emotion']}")
    print(f"\n📊 Emotion Scores:")
    for emotion, score in result['emotion_scores'].items():
        print(f"  - {emotion:10s}: {score:.4f}")
    
    # Draw faces
    annotated = detector.draw_faces(image, result)
    cv2.imwrite("outputs/annotated_image.jpg", annotated)
    print("\n✓ Output saved: outputs/annotated_image.jpg")
    
    # Create visualization
    chart = VisualizationCreator.create_emotion_bar_chart(result['emotion_scores'])
    chart.write_html("outputs/emotion_chart.html")
    print("✓ Chart saved: outputs/emotion_chart.html")
    
    return result


# ══════════════════════════════════════════════════════════════
# EXAMPLE 2: Video Analysis
# ══════════════════════════════════════════════════════════════

def example_video_analysis():
    """Phân tích video quảng cáo"""
    print("\n" + "="*60)
    print("EXAMPLE 2: Video Analysis")
    print("="*60)
    
    # Khởi tạo components
    detector = EmotionDetector(device='cpu')
    processor = VideoProcessor(detector)
    db_manager = DatabaseManager()
    
    video_path = "test_data/sample_video.mp4"
    
    # Validate video
    valid, msg = processor.validate_video(video_path)
    print(f"\n✓ Validation: {msg}")
    
    if not valid:
        print("❌ Video không hợp lệ")
        return None
    
    # Analyze video
    print("\n⏳ Analyzing video...")
    result = processor.analyze_video(video_path, frame_interval=0.5)
    
    # In metrics
    metrics = result['metrics']
    print(f"\n📊 Analysis Results:")
    print(f"├─ Duration: {result['duration_seconds']:.2f}s")
    print(f"├─ Total frames: {result['total_frames_analyzed']}")
    print(f"├─ Dominant emotion: {metrics['dominant_emotion']}")
    print(f"├─ Positive score: {metrics['positive_score']:.1f}%")
    print(f"├─ Negative score: {metrics['negative_score']:.1f}%")
    print(f"├─ Emotional resonance: {metrics['emotional_resonance']:.1f}/100")
    print(f"└─ Emotional peaks: {len(metrics['emotional_peak_moments'])}")
    
    # Save to database
    analysis_id = db_manager.save_analysis(result, analysis_type='video')
    print(f"\n✓ Saved to database with ID: {analysis_id}")
    
    # Create timeline visualization
    timeline = VisualizationCreator.create_timeline_chart(result['emotions_timeline'])
    timeline.write_html("outputs/timeline.html")
    print("✓ Timeline chart saved: outputs/timeline.html")
    
    # Export reports
    report_gen = ReportGenerator()
    csv_path = report_gen.generate_csv_report(result)
    print(f"✓ CSV report saved: {csv_path}")
    
    return result


# ══════════════════════════════════════════════════════════════
# EXAMPLE 3: A/B Testing / Video Comparison
# ══════════════════════════════════════════════════════════════

def example_ab_comparison():
    """So sánh hai videos"""
    print("\n" + "="*60)
    print("EXAMPLE 3: A/B Testing")
    print("="*60)
    
    # Khởi tạo components
    detector = EmotionDetector(device='cpu')
    processor = VideoProcessor(detector)
    comparator = VideoComparator(processor)
    
    video_a = "test_data/video_a.mp4"
    video_b = "test_data/video_b.mp4"
    
    # Compare
    print("\n⏳ Comparing videos...")
    comparison = comparator.compare_videos(video_a, video_b)
    
    # In results
    comp_metrics = comparison['comparison_metrics']
    print(f"\n📊 Comparison Results:")
    print(f"├─ Positive Score Diff: {comp_metrics['positive_score_diff']:+.1f}%")
    print(f"├─ Negative Score Diff: {comp_metrics['negative_score_diff']:+.1f}%")
    print(f"├─ Resonance Diff: {comp_metrics['emotional_resonance_diff']:+.1f}")
    print(f"├─ Winner: Version {comp_metrics['better_version']}")
    print(f"└─ Improvement: {comp_metrics['improvement_percentage']:.1f}%")
    
    # Print insights
    print(f"\n💡 Insights:")
    for i, insight in enumerate(comparison['insights'], 1):
        print(f"  {i}. {insight}")
    
    # Create comparison chart
    comp_chart = VisualizationCreator.create_comparison_chart(
        comparison['version_a'],
        comparison['version_b']
    )
    comp_chart.write_html("outputs/comparison.html")
    print("\n✓ Comparison chart saved: outputs/comparison.html")
    
    # Export comparison report
    report_gen = ReportGenerator()
    csv_path = report_gen.generate_comparison_csv(comparison)
    print(f"✓ Comparison CSV saved: {csv_path}")
    
    return comparison


# ══════════════════════════════════════════════════════════════
# EXAMPLE 4: Batch Processing
# ══════════════════════════════════════════════════════════════

def example_batch_processing():
    """Xử lý batch nhiều ảnh"""
    print("\n" + "="*60)
    print("EXAMPLE 4: Batch Processing")
    print("="*60)
    
    from app.models.emotion_model import BatchEmotionProcessor
    
    detector = EmotionDetector(device='cpu')
    batch_processor = BatchEmotionProcessor(detector, batch_size=8)
    
    # Load multiple images
    image_paths = list(Path("test_data").glob("*.jpg"))
    
    images = [cv2.imread(str(path)) for path in image_paths]
    
    print(f"\n⏳ Processing {len(images)} images...")
    results = batch_processor.process_batch(images)
    
    print(f"\n✓ Batch processing completed")
    print(f"├─ Total images: {len(results)}")
    print(f"├─ Images with faces: {sum(1 for r in results if r['total_faces'] > 0)}")
    
    # Save results
    for idx, result in enumerate(results):
        print(f"└─ Image {idx}: {result['dominant_emotion']}")
    
    return results


# ══════════════════════════════════════════════════════════════
# EXAMPLE 5: Custom Analysis Pipeline
# ══════════════════════════════════════════════════════════════

def example_custom_pipeline():
    """Custom pipeline cho use cases đặc biệt"""
    print("\n" + "="*60)
    print("EXAMPLE 5: Custom Analysis Pipeline")
    print("="*60)
    
    detector = EmotionDetector(device='cpu')
    
    # 1. Load video
    video_path = "test_data/video.mp4"
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    
    print(f"\n✓ Video FPS: {fps}")
    
    # 2. Process first 30 frames manually
    frame_count = 0
    emotion_timeline = []
    
    print("\n⏳ Processing frames...")
    while frame_count < 30:
        ret, frame = cap.read()
        if not ret:
            break
        
        # Detect emotion
        result = detector.process_image(frame)
        
        emotion_timeline.append({
            'frame': frame_count,
            'emotion': result['dominant_emotion'],
            'faces': result['total_faces']
        })
        
        frame_count += 1
        
        if frame_count % 10 == 0:
            print(f"  - Processed {frame_count} frames")
    
    cap.release()
    
    # 3. Analyze results
    print(f"\n✓ Frame Analysis Complete ({frame_count} frames)")
    
    # Dominant emotion across all frames
    emotions = [e['emotion'] for e in emotion_timeline]
    dominant = max(set(emotions), key=emotions.count)
    print(f"├─ Dominant emotion: {dominant}")
    print(f"├─ Frames with faces: {sum(1 for e in emotion_timeline if e['faces'] > 0)}")
    print(f"└─ Frames without faces: {sum(1 for e in emotion_timeline if e['faces'] == 0)}")
    
    return emotion_timeline


# ══════════════════════════════════════════════════════════════
# EXAMPLE 6: Integration with External Systems
# ══════════════════════════════════════════════════════════════

def example_api_integration():
    """Integrasi dengan external systems"""
    print("\n" + "="*60)
    print("EXAMPLE 6: API Integration")
    print("="*60)
    
    import json
    
    detector = EmotionDetector(device='cpu')
    
    # Simulate API request
    print("\n📨 Simulating API request...")
    
    # 1. Receive request
    request_data = {
        "video_url": "s3://bucket/video.mp4",
        "analysis_type": "emotion_analysis",
        "callback_url": "https://myapp.com/callback"
    }
    
    print(f"  Request: {json.dumps(request_data, indent=2)}")
    
    # 2. Process (simplified)
    print("\n⏳ Processing...")
    
    # 3. Send response
    response_data = {
        "status": "success",
        "analysis_id": "abc-123-def",
        "metrics": {
            "dominant_emotion": "Happy",
            "resonance": 72.5,
            "positive_score": 75.0,
            "negative_score": 10.0
        }
    }
    
    print(f"\n✓ Response: {json.dumps(response_data, indent=2)}")
    
    return response_data


# ══════════════════════════════════════════════════════════════
# MAIN
# ══════════════════════════════════════════════════════════════

def run_all_examples():
    """Run tất cả examples"""
    print("\n" + "█"*60)
    print("█ AD EMOTION ANALYZER - API Examples")
    print("█"*60)
    
    examples = [
        ("Image Analysis", example_image_analysis),
        # Uncomment để chạy video examples nếu có test video
        # ("Video Analysis", example_video_analysis),
        # ("A/B Comparison", example_ab_comparison),
        ("Batch Processing", example_batch_processing),
        ("Custom Pipeline", example_custom_pipeline),
        ("API Integration", example_api_integration),
    ]
    
    for name, func in examples:
        try:
            func()
        except Exception as e:
            print(f"\n❌ Error in {name}: {e}")
    
    print("\n" + "█"*60)
    print("█ All examples completed!")
    print("█"*60 + "\n")


if __name__ == '__main__':
    run_all_examples()
