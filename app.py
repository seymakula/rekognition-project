from flask import Flask, request, render_template_string, jsonify
import boto3
import base64
import json

app = Flask(__name__)

s3 = boto3.client('s3', region_name='eu-central-1')
rekognition = boto3.client('rekognition', region_name='eu-central-1')
BUCKET = 'rekognition-images-seymakula'

HTML = """
<!DOCTYPE html>
<html lang="tr">
<head>
    <meta charset="UTF-8">
    <title>LENS — AI Vision</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: -apple-system, BlinkMacSystemFont, 'Inter', sans-serif; background: #0a0a0f; color: #f0f0f8; min-height: 100vh; }
        header { background: rgba(10,10,15,0.9); border-bottom: 1px solid rgba(255,255,255,0.08); padding: 0 40px; height: 64px; display: flex; align-items: center; justify-content: space-between; }
        .logo { font-size: 20px; font-weight: 700; } .logo span { color: #6c63ff; }
        .container { max-width: 900px; margin: 40px auto; padding: 0 20px; }
        .hero { text-align: center; margin-bottom: 40px; }
        .hero h2 { font-size: 36px; font-weight: 700; margin-bottom: 10px; }
        .hero p { color: #9898b0; font-size: 16px; }
        .upload-area { background: #111118; border: 2px dashed rgba(108,99,255,0.4); border-radius: 16px; padding: 60px 40px; text-align: center; cursor: pointer; transition: all 0.3s; margin-bottom: 20px; }
        .upload-area:hover { border-color: #6c63ff; background: rgba(108,99,255,0.05); }
        .upload-icon { font-size: 48px; margin-bottom: 16px; }
        .upload-text { font-size: 18px; font-weight: 600; margin-bottom: 8px; }
        .upload-sub { color: #9898b0; font-size: 14px; }
        .tabs { display: flex; gap: 8px; margin-bottom: 20px; }
        .tab { background: #1a1a24; border: 1px solid rgba(255,255,255,0.08); color: #9898b0; padding: 10px 20px; border-radius: 8px; cursor: pointer; font-size: 14px; transition: all 0.2s; }
        .tab:hover, .tab.active { background: #6c63ff; border-color: #6c63ff; color: white; }
        .analyze-btn { width: 100%; background: #6c63ff; color: white; border: none; padding: 14px; border-radius: 10px; font-size: 16px; font-weight: 600; cursor: pointer; transition: opacity 0.2s; }
        .analyze-btn:hover { opacity: 0.9; }
        .analyze-btn:disabled { opacity: 0.5; cursor: not-allowed; }
        .preview { margin: 20px 0; text-align: center; }
        .preview img { max-width: 100%; max-height: 300px; border-radius: 12px; border: 1px solid rgba(255,255,255,0.1); }
        .results { margin-top: 30px; }
        .result-card { background: #111118; border: 1px solid rgba(255,255,255,0.08); border-radius: 12px; padding: 20px; margin-bottom: 16px; }
        .result-title { font-size: 16px; font-weight: 600; margin-bottom: 16px; color: #a78bfa; }
        .tag { display: inline-block; background: rgba(108,99,255,0.15); border: 1px solid rgba(108,99,255,0.3); color: #a78bfa; padding: 6px 12px; border-radius: 20px; font-size: 13px; margin: 4px; }
        .confidence { font-size: 11px; color: #5a5a72; margin-left: 4px; }
        .face-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px; }
        .face-item { background: #1a1a24; border-radius: 8px; padding: 12px; }
        .face-label { font-size: 12px; color: #9898b0; margin-bottom: 4px; }
        .face-value { font-size: 15px; font-weight: 600; }
        .loading { text-align: center; padding: 40px; color: #9898b0; }
        .spinner { width: 40px; height: 40px; border: 3px solid rgba(108,99,255,0.2); border-top-color: #6c63ff; border-radius: 50%; animation: spin 1s linear infinite; margin: 0 auto 16px; }
        @keyframes spin { to { transform: rotate(360deg); } }
        .text-result { background: #1a1a24; border-radius: 8px; padding: 16px; font-size: 15px; line-height: 1.6; }
        input[type=file] { display: none; }
    </style>
</head>
<body>
    <header>
        <div class="logo">LEN<span>S</span></div>
        <div style="color: #9898b0; font-size: 14px;">AWS Rekognition ile AI Görsel Analiz</div>
    </header>

    <div class="container">
        <div class="hero">
            <h2>Görseli Analiz Et</h2>
            <p>Fotoğraf yükle, yapay zeka ile nesneleri, yüzleri ve metinleri tanı</p>
        </div>

        <div class="tabs">
            <button class="tab active" onclick="setMode('labels', this)">Nesne Tanıma</button>
            <button class="tab" onclick="setMode('faces', this)">Yüz Analizi</button>
            <button class="tab" onclick="setMode('text', this)">Metin Tanıma</button>
        </div>

        <label for="fileInput">
            <div class="upload-area" id="uploadArea">
                <div class="upload-icon">📷</div>
                <div class="upload-text">Fotoğraf yüklemek için tıkla</div>
                <div class="upload-sub">PNG, JPG, JPEG desteklenir</div>
            </div>
        </label>
        <input type="file" id="fileInput" accept="image/*" onchange="handleFile(this)">

        <div class="preview" id="preview" style="display:none">
            <img id="previewImg" src="" alt="Preview">
        </div>

        <button class="analyze-btn" id="analyzeBtn" onclick="analyze()" disabled>Analiz Et</button>

        <div class="results" id="results"></div>
    </div>

    <script>
        let currentMode = 'labels';
        let currentFile = null;

        function setMode(mode, el) {
            currentMode = mode;
            document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
            el.classList.add('active');
        }

        function handleFile(input) {
            currentFile = input.files[0];
            if (!currentFile) return;
            const reader = new FileReader();
            reader.onload = e => {
                document.getElementById('previewImg').src = e.target.result;
                document.getElementById('preview').style.display = 'block';
                document.getElementById('analyzeBtn').disabled = false;
                document.getElementById('uploadArea').querySelector('.upload-text').textContent = currentFile.name;
            };
            reader.readAsDataURL(currentFile);
        }

        async function analyze() {
            if (!currentFile) return;
            document.getElementById('results').innerHTML = '<div class="loading"><div class="spinner"></div><div>Analiz ediliyor...</div></div>';
            document.getElementById('analyzeBtn').disabled = true;

            const formData = new FormData();
            formData.append('image', currentFile);
            formData.append('mode', currentMode);

            try {
                const res = await fetch('/analyze', { method: 'POST', body: formData });
                const data = await res.json();
                renderResults(data);
            } catch(e) {
                document.getElementById('results').innerHTML = '<div class="result-card" style="color:#ff6b6b">Hata: ' + e.message + '</div>';
            }
            document.getElementById('analyzeBtn').disabled = false;
        }

        function renderResults(data) {
            let html = '';
            if (data.mode === 'labels') {
                html = '<div class="result-card"><div class="result-title">Tespit Edilen Nesneler</div>';
                data.labels.forEach(l => {
                    html += '<span class="tag">' + l.Name + '<span class="confidence">%' + Math.round(l.Confidence) + '</span></span>';
                });
                html += '</div>';
            } else if (data.mode === 'faces') {
                if (data.faces.length === 0) {
                    html = '<div class="result-card"><div class="result-title">Yüz bulunamadı</div></div>';
                } else {
                    data.faces.forEach((f, i) => {
                        html += '<div class="result-card"><div class="result-title">Yüz ' + (i+1) + '</div><div class="face-grid">';
                        html += '<div class="face-item"><div class="face-label">Yaş Aralığı</div><div class="face-value">' + f.AgeRange.Low + '-' + f.AgeRange.High + '</div></div>';
                        html += '<div class="face-item"><div class="face-label">Duygu</div><div class="face-value">' + f.Emotions[0].Type + '</div></div>';
                        html += '<div class="face-item"><div class="face-label">Gözlük</div><div class="face-value">' + (f.Eyeglasses.Value ? 'Var' : 'Yok') + '</div></div>';
                        html += '<div class="face-item"><div class="face-label">Gülümseme</div><div class="face-value">' + (f.Smile.Value ? 'Evet' : 'Hayır') + '</div></div>';
                        html += '</div></div>';
                    });
                }
            } else if (data.mode === 'text') {
                html = '<div class="result-card"><div class="result-title">Tespit Edilen Metin</div>';
                if (data.texts.length === 0) {
                    html += '<div style="color:#9898b0">Metin bulunamadı</div>';
                } else {
                    const lines = data.texts.filter(t => t.Type === 'LINE').map(t => t.DetectedText);
                    html += '<div class="text-result">' + lines.join('<br>') + '</div>';
                }
                html += '</div>';
            }
            document.getElementById('results').innerHTML = html;
        }
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML)

@app.route('/analyze', methods=['POST'])
def analyze():
    file = request.files['image']
    mode = request.form.get('mode', 'labels')
    
    filename = file.filename
    s3.upload_fileobj(file, BUCKET, filename)
    
    if mode == 'labels':
        response = rekognition.detect_labels(
            Image={'S3Object': {'Bucket': BUCKET, 'Name': filename}},
            MaxLabels=15,
            MinConfidence=70
        )
        return jsonify({'mode': 'labels', 'labels': response['Labels']})
    
    elif mode == 'faces':
        response = rekognition.detect_faces(
            Image={'S3Object': {'Bucket': BUCKET, 'Name': filename}},
            Attributes=['ALL']
        )
        return jsonify({'mode': 'faces', 'faces': response['FaceDetails']})
    
    elif mode == 'text':
        response = rekognition.detect_text(
            Image={'S3Object': {'Bucket': BUCKET, 'Name': filename}}
        )
        return jsonify({'mode': 'text', 'texts': response['TextDetections']})

if __name__ == '__main__':
    app.run(debug=True, port=5003)
