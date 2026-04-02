# 🛡️ Quantum-Safe Elderly Fraud Shield

An AI-powered scam call detection system designed to protect elderly people from deepfake voice scams, robocalls, and phone fraud.

---

## 📁 Project Structure

```
quantum_fraud_shield/
├── main.py                          # FastAPI app & /analyze_call endpoint
├── requirements.txt                 # Python dependencies
├── services/
│   ├── __init__.py
│   ├── voice_processor.py           # MFCC, pitch, speech rate extraction
│   ├── fraud_detector.py            # RandomForest ML model
│   ├── behavior_analyzer.py         # Repeat call & caller trust analysis
│   ├── risk_scorer.py               # Combined scoring & decision logic
│   └── security_layer.py            # AES-256 encryption + SHA-3 hashing
├── database/
│   ├── __init__.py
│   ├── logger.py                    # SQLite log storage
│   └── fraud_shield_logs.db         # Auto-created on first run
└── utils/
    ├── __init__.py
    └── generate_test_audio.py       # Helper: creates a test WAV file
```

---

## ⚙️ How It Works — Pipeline

```
Audio File + caller_id + call_type
        │
        ▼
[1] Voice Processor     → Extract MFCC, pitch, ZCR, RMS
        │
        ▼
[2] Fraud Detector      → RandomForest → voice_score (0.0–1.0)
        │
        ▼
[3] Behavior Analyzer   → Repeated calls, unknown caller → behavior_score (0.0–1.0)
        │
        ▼
[4] Risk Scorer         → final_risk = (voice * 0.6) + (behavior * 0.4)
        │
        ▼
[5] Decision Engine     → LOW → ALLOW | MEDIUM → WARN | HIGH → BLOCK
        │
        ▼
[6] Security Layer      → AES-256 encrypt log + SHA-3 hash
        │
        ▼
[7] Logger              → Save to SQLite database
        │
        ▼
[8] JSON Response       → { risk_score, risk_level, decision }
```

---

## 🚀 Setup & Installation

### Step 1: Clone or create the project folder

```bash
cd quantum_fraud_shield
```

### Step 2: Create a virtual environment (recommended)

```bash
python -m venv venv

# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

> **Note:** `librosa` may require `ffmpeg` for MP3 support.
> Install it with: `brew install ffmpeg` (Mac) or `sudo apt install ffmpeg` (Linux)

### Step 4: Generate a test audio file

```bash
python utils/generate_test_audio.py
```

This creates `test_audio.wav` in your project root.

### Step 5: Start the server

```bash
uvicorn main:app --reload --port 8000
```

You should see:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
[FraudDetector] Training model on simulated data...
[FraudDetector] Model training complete.
```

---

## 🧪 Testing the API

### Option A: Using `curl`

```bash
curl -X POST http://127.0.0.1:8000/analyze_call \
  -F "audio_file=@test_audio.wav" \
  -F "caller_id=+19995550123" \
  -F "call_type=voice"
```

**Expected response:**
```json
{
  "risk_score": 0.4823,
  "risk_level": "MEDIUM",
  "decision": "WARN"
}
```

---

### Option B: Using Postman

1. Open Postman → **New Request**
2. Set method to `POST`
3. URL: `http://127.0.0.1:8000/analyze_call`
4. Go to **Body** tab → Select **form-data**
5. Add these fields:

| Key         | Type  | Value                    |
|-------------|-------|--------------------------|
| audio_file  | File  | *(select test_audio.wav)*|
| caller_id   | Text  | `+19995550123`           |
| call_type   | Text  | `voice`                  |

6. Click **Send**

---

### Option C: Using Python `requests`

```python
import requests

url = "http://127.0.0.1:8000/analyze_call"

with open("test_audio.wav", "rb") as f:
    files = {"audio_file": ("test_audio.wav", f, "audio/wav")}
    data  = {"caller_id": "+19995550123", "call_type": "voice"}
    response = requests.post(url, files=files, data=data)

print(response.json())
```

---

## 📊 API Reference

### `POST /analyze_call`

**Form Parameters:**

| Field       | Type   | Required | Description              |
|-------------|--------|----------|--------------------------|
| audio_file  | File   | ✅ Yes   | WAV or MP3 audio file    |
| caller_id   | String | ✅ Yes   | Phone number or caller ID|
| call_type   | String | ✅ Yes   | `voice` or `video`       |

**Response:**

```json
{
  "risk_score": 0.6231,
  "risk_level": "MEDIUM",
  "decision": "WARN"
}
```

| Field      | Type   | Values                        |
|------------|--------|-------------------------------|
| risk_score | float  | 0.0 (safe) → 1.0 (scam)      |
| risk_level | string | `LOW` / `MEDIUM` / `HIGH`     |
| decision   | string | `ALLOW` / `WARN` / `BLOCK`    |

---

## 🔐 Security Details

- **AES-256 CBC** encryption protects stored call logs
- **SHA-3 (Keccak-256)** hashing provides tamper detection
- All logs saved in encrypted form to SQLite
- AES key can be set via `AES_SECRET_KEY` environment variable

---

## 📖 Interactive API Docs

FastAPI provides built-in documentation. Open in your browser:

- **Swagger UI**: http://127.0.0.1:8000/docs
- **ReDoc**: http://127.0.0.1:8000/redoc

---

## 🔧 Customization Tips

| What to change              | Where to change it                        |
|-----------------------------|-------------------------------------------|
| Risk thresholds             | `services/risk_scorer.py` → `classify_risk()` |
| Scoring weights (0.6 / 0.4) | `services/risk_scorer.py` → `calculate_risk_score()` |
| Trusted caller whitelist    | `services/behavior_analyzer.py` → `self.known_callers` |
| ML model type               | `services/fraud_detector.py` → swap `RandomForestClassifier` |
| AES encryption key          | Set env var `AES_SECRET_KEY`              |

---

## 📦 Dependencies

| Package         | Purpose                              |
|-----------------|--------------------------------------|
| fastapi         | Web framework & REST API             |
| uvicorn         | ASGI server                          |
| librosa         | Audio feature extraction             |
| scikit-learn    | RandomForest ML model                |
| numpy           | Numerical computation                |
| pycryptodome    | AES-256 encryption                   |
| python-multipart| File upload support in FastAPI       |
