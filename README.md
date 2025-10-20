# Indian Coin Identifier with YOLO

A complete web application for detecting Indian currency coins using YOLO object detection.

## Features
- Real YOLO-based coin detection
- Web interface for image upload
- Bounding box visualization
- Confidence scoring
- GitHub Pages deployment ready

## Project Structure
[~coin-identifier/
├── app.py # Flask backend
├── best.pt # YOLO model (add this file)
├── templates/
│ └── index.html # Local frontend
├── static/
│ ├── style.css
│ ├── app.js
│ ├── uploads/ # Uploaded images
│ └── results/ # Processed results
├── docs/ # GitHub Pages frontend
│ ├── index.html
│ └── static/
└── requirements.txt~

## Setup
1. Add your `best.pt` YOLO model file to the project root
2. Install dependencies: `pip install -r requirements.txt`
3. Run locally: `python app.py`
4. Access: http://127.0.0.1:5000

## Deployment
- **Backend**: Deploy `app.py` to Render/Heroku
- **Frontend**: Deploy `docs/` folder to GitHub Pages
