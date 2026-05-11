# 🔍 LENS — AI Vision Analysis

**BLM3522 Cloud Computing Course | Project 6**  
**Şeyma Kula**

---

## 📌 About the Project

LENS is a web application that analyzes images using AWS Rekognition. Users can upload a photo and detect objects, analyze faces, or extract text using AI — all powered by AWS cloud services.

**Data flow:**
```
User uploads image
        ↓
Flask Backend
        ↓
AWS S3 (image storage)
        ↓
AWS Rekognition (AI analysis)
        ↓
Results displayed on web UI
```

---

## 🏗️ System Architecture

| Component | Technology | Description |
|---|---|---|
| Frontend | HTML, CSS, JavaScript | Dark theme, responsive UI |
| Backend | Python Flask | REST API |
| Storage | AWS S3 | Image upload and storage |
| AI Analysis | AWS Rekognition | Object, face, text detection |

---

## 🎯 Features

| Feature | Description |
|---|---|
| Object Detection | Detect objects with confidence scores |
| Face Analysis | Age range, emotion, glasses, smile detection |
| Text Recognition | Extract text from images (OCR) |
| Real-time Preview | Preview image before analysis |
| Dark Theme UI | Modern, responsive interface |

---

## 📁 File Structure

```
rekognition-project/
│
├── app.py          # Flask backend + AWS Rekognition integration
├── README.md
└── .gitignore
```

---

## ⚙️ Setup and Usage

### 1. Requirements

- Python 3.8+
- AWS account with Rekognition and S3 access
- AWS CLI configured

### 2. Create virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
pip install flask boto3 Pillow
```

### 3. Create S3 bucket

```bash
aws s3 mb s3://rekognition-images-seymakula --region eu-central-1
```

### 4. Run the application

```bash
python3 app.py
# Open in browser: http://127.0.0.1:5003
```

---

## ☁️ AWS Configuration

| Setting | Value |
|---|---|
| AWS Region | eu-central-1 (Frankfurt) |
| S3 Bucket | rekognition-images-seymakula |
| Rekognition API | detect_labels, detect_faces, detect_text |

---

## 📊 Sample Analysis Results

**Object Detection:**
```json
[
  {"Name": "House", "Confidence": 99.8},
  {"Name": "Night", "Confidence": 98.5},
  {"Name": "Starry Sky", "Confidence": 95.2}
]
```

**Face Analysis:**
```json
{
  "AgeRange": {"Low": 25, "High": 35},
  "Emotions": [{"Type": "HAPPY"}],
  "Eyeglasses": {"Value": false},
  "Smile": {"Value": true}
}
```

---

## 🔒 Security Note

AWS credentials are stored locally via AWS CLI configuration. Never hardcode credentials in source code.

---

## 📚 References

- [AWS Rekognition Documentation](https://docs.aws.amazon.com/rekognition/)
- [AWS S3 Documentation](https://docs.aws.amazon.com/s3/)
- [Flask Documentation](https://flask.palletsprojects.com/)
- [Boto3 Documentation](https://boto3.amazonaws.com/v1/documentation/api/latest/index.html)
