const form = document.getElementById('upload-form');
const imageInput = document.getElementById('image');
const resultPanel = document.getElementById('result');
const annotatedImg = document.getElementById('annotated-img');
const detectionsDiv = document.getElementById('detections');

form.addEventListener('submit', async (e) => {
  e.preventDefault();
  const file = imageInput.files[0];
  if (!file) return;

  const submitBtn = form.querySelector('button[type="submit"]');
  submitBtn.disabled = true;
  submitBtn.textContent = 'Detecting...';

  try {
    const body = new FormData();
    body.append('image', file);

    const res = await fetch('/predict', {
      method: 'POST',
      body,
    });
    const data = await res.json();

    if (!data.ok) {
      alert('Detection failed: ' + data.error);
      return;
    }

    // Show annotated image if available
    if (data.annotated_image_url) {
      annotatedImg.src = data.annotated_image_url + '?t=' + Date.now();
    }

    // Render detections in a better format
    if (data.detections && data.detections.length > 0) {
      let detectionsHTML = '<h3>Detected Coins:</h3>';
      data.detections.forEach((detection, index) => {
        const confidencePercent = detection.confidence ? (detection.confidence * 100).toFixed(1) + '%' : 'N/A';
        detectionsHTML += `
          <div class="detection-item">
            <strong>${index + 1}. ${detection.label}</strong><br>
            Confidence: ${confidencePercent}<br>
            Position: [${detection.bbox.join(', ')}]
          </div>
        `;
      });
      detectionsDiv.innerHTML = detectionsHTML;
    } else {
      detectionsDiv.innerHTML = '<div class="detection-item">No coins detected in the image.</div>';
    }

    resultPanel.classList.remove('hidden');
  } catch (err) {
    console.error(err);
    alert('Connection error. Please make sure the server is running.');
  } finally {
    submitBtn.disabled = false;
    submitBtn.textContent = 'Detect Coins';
  }
});
