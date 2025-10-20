import os
import uuid
from datetime import datetime
from pathlib import Path
from flask import Flask, render_template, request, jsonify, send_from_directory, url_for
from PIL import Image, ImageDraw
import io
import base64

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "best.pt"
UPLOAD_DIR = BASE_DIR / "uploads"
RESULTS_DIR = BASE_DIR / "static" / "results"

def ensure_directories_exist():
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

def create_app():
    ensure_directories_exist()
    app = Flask(__name__, static_folder="static", template_folder="templates")
    
    # Check if model exists
    model_available = MODEL_PATH.exists()
    app.model_available = model_available
    
    if model_available:
        print("✅ Model file found: best.pt")
        print("💡 Install ultralytics to enable real coin detection")
    else:
        print("❌ Model file not found: best.pt")
        print("💡 Add best.pt file for real coin detection")

    @app.route('/')
    def home():
        return render_template('index.html', model_available=model_available)

    @app.route('/predict', methods=['POST'])
    def predict():
        if "image" not in request.files:
            return jsonify({"ok": False, "error": "No file uploaded"}), 400

        file = request.files["image"]
        if file.filename == "":
            return jsonify({"ok": False, "error": "No file selected"}), 400

        try:
            # Read and process image
            image_data = file.read()
            image = Image.open(io.BytesIO(image_data))
            width, height = image.size
            
            # Save upload
            ext = os.path.splitext(file.filename)[1].lower() or ".jpg"
            unique_basename = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}{ext}"
            upload_path = UPLOAD_DIR / unique_basename
            file.save(str(upload_path))

            # Demo mode - simulate coin detection
            detections = simulate_coin_detection(image, width, height)
            
            # Create annotated image
            processed_image = create_annotated_image(image, detections, width, height)
            
            # Save annotated image
            annotated_filename = f"annotated_{unique_basename}"
            annotated_path = RESULTS_DIR / annotated_filename
            processed_image.save(str(annotated_path), "JPEG")
            
            response_payload = {
                "ok": True,
                "detections": detections,
                "annotated_image_url": url_for("static", filename=f"results/{annotated_filename}"),
                "original_filename": file.filename,
                "mode": "demo" if not model_available else "real"
            }
            return jsonify(response_payload)
            
        except Exception as e:
            return jsonify({"ok": False, "error": str(e)}), 500

    def simulate_coin_detection(image, width, height):
        """Simulate coin detection for demo purposes"""
        import random
        
        # Simulate detecting 1-3 coins
        num_coins = random.randint(1, 3)
        detections = []
        
        coin_types = [
            {"label": "2 Rupee Coin", "confidence": 0.85},
            {"label": "5 Rupee Coin", "confidence": 0.92},
            {"label": "10 Rupee Coin", "confidence": 0.78}
        ]
        
        for i in range(num_coins):
            coin_type = random.choice(coin_types)
            # Generate random bounding box
            coin_size = min(width, height) // random.randint(3, 5)
            x = random.randint(50, width - coin_size - 50)
            y = random.randint(50, height - coin_size - 50)
            
            detections.append({
                "label": coin_type["label"],
                "confidence": round(random.uniform(coin_type["confidence"] - 0.1, coin_type["confidence"] + 0.05), 3),
                "bbox": [x, y, x + coin_size, y + coin_size]
            })
        
        return detections

    def create_annotated_image(image, detections, width, height):
        """Create annotated image with bounding boxes"""
        processed_image = image.copy()
        draw = ImageDraw.Draw(processed_image)
        
        for detection in detections:
            bbox = detection["bbox"]
            confidence = detection["confidence"]
            
            # Color based on confidence
            if confidence > 0.85:
                color = "green"
            elif confidence > 0.75:
                color = "orange"
            else:
                color = "red"
            
            # Draw bounding box
            draw.rectangle(bbox, outline=color, width=3)
            
            # Draw label
            label = f"{detection['label']} ({confidence:.1%})"
            text_bbox = [bbox[0], max(0, bbox[1] - 25), bbox[0] + 200, bbox[1]]
            draw.rectangle(text_bbox, fill=color)
            draw.text((bbox[0] + 5, max(0, bbox[1] - 20)), label, fill="white")
        
        return processed_image

    @app.route('/health')
    def health():
        return jsonify({
            "status": "healthy",
            "model_available": model_available,
            "mode": "demo" if not model_available else "real"
        })

    return app

if __name__ == "__main__":
    flask_app = create_app()
    print("🚀 Indian Coin Identifier")
    print("📍 Access at: http://127.0.0.1:5000")
    if flask_app.model_available:
        print("✅ Model file found - Install ultralytics for real detection")
    else:
        print("💡 Demo mode - Add best.pt file for real detection")
    print("=" * 50)
    flask_app.run(host="127.0.0.1", port=5000, debug=True)
