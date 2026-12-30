# 🍯 Honey-Token Document Tracker

**Cyber Security Mini Project**
> Deception-based security — embeds invisible tracking tokens into documents to detect unauthorized access in real-time.

**Team Members:**
- Sakthi Balaji K — 412623149020
- Divakar DR — 412623149003
- Rakhul Prakkash G — 412623149015

---

## 📁 Project Structure

```
honey_token_tracker/
├── app.py                  ← Main Flask server (core logic)
├── embed_in_docx.py        ← Embed token into Word documents
├── embed_in_pdf.py         ← Embed token into PDF documents
├── test_tracker.py         ← Test script (simulate attacker)
├── requirements.txt        ← Python dependencies
├── templates/
│   ├── dashboard.html      ← Web dashboard UI
│   └── embed_guide.html    ← Token embedding instructions
└── logs/                   ← Auto-created: stores access logs
    ├── access_log.json
    └── tokens.json
```

---

## ⚙️ Setup & Installation

### 1. Install Python (3.8+)
Download from https://www.python.org/downloads/

### 2. Clone / Download the project
```bash
cd honey_token_tracker
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

---

## 🚀 How to Run

### Step 1 — Start the Flask Server
```bash
python app.py
```
You will see:
```
============================================================
  🍯 Honey-Token Document Tracker
  Server starting at http://127.0.0.1:5000
============================================================
```

### Step 2 — Open the Dashboard
Open your browser and go to:
```
http://127.0.0.1:5000
```

### Step 3 — Generate a Honey Token
1. In the dashboard, enter a document name (e.g., `secret_report.pdf`)
2. Click **Generate Token**
3. Copy the **Pixel URL** shown

### Step 4 — Embed the Token in a Document

**Option A: Create a honey Word document**
```bash
python embed_in_docx.py --create-sample --token-url "http://127.0.0.1:5000/track/<TOKEN_ID>/pixel.png"
```

**Option B: Embed into an existing Word document**
```bash
python embed_in_docx.py --file myreport.docx --token-url "http://127.0.0.1:5000/track/<TOKEN_ID>/pixel.png"
```

**Option C: Create a honey PDF**
```bash
python embed_in_pdf.py --token-url "http://127.0.0.1:5000/track/<TOKEN_ID>/pixel.png" --output secret.pdf
```

### Step 5 — Test (Simulate an Attacker)
In a second terminal:
```bash
python test_tracker.py
```
This will:
1. Generate a token
2. Simulate an attacker opening the document
3. Show the captured IP, device info, and timestamp
4. Display the alert in the dashboard

---

## 🌐 Making it Public (for real testing across networks)

To test from another device, expose your server using **ngrok**:

```bash
# Install ngrok from https://ngrok.com/download
ngrok http 5000
```

You'll get a public URL like `https://abc123.ngrok.io`. Use **that** URL instead of `127.0.0.1:5000` when generating tokens.

---

## 🔍 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Dashboard |
| POST | `/generate` | Generate a honey token |
| GET | `/track/<token_id>` | Tracking endpoint (triggers alert) |
| GET | `/track/<token_id>/pixel.png` | Returns 1×1 invisible PNG |
| GET | `/api/logs` | JSON list of all access events |
| GET | `/api/tokens` | JSON list of all tokens |
| POST | `/clear-logs` | Clear all logs |

---

## 🧪 Quick Demo (no document needed)

1. Start the server: `python app.py`
2. Open: `http://127.0.0.1:5000`
3. Generate a token for `test_document.pdf`
4. Open the Pixel URL in a new browser tab — this simulates a document open
5. Watch the alert appear in the dashboard!

---

## 📌 Technologies Used

| Technology | Purpose |
|------------|---------|
| Python 3 | Core programming language |
| Flask | Web server to receive tracking events |
| python-docx | Embed tokens in Word documents |
| fpdf2 | Create/embed tokens in PDFs |
| HTML/CSS/JS | Dashboard UI |
| JSON | Log storage |
| UUID | Unique token generation |

---

## 🔐 How it Works

```
Admin creates document  →  Embeds tracking URL  →  Distributes document
                                                           ↓
                                                   Attacker steals & opens it
                                                           ↓
                                              Document loads tracking pixel
                                                           ↓
                                         Flask server receives HTTP request
                                                           ↓
                                    Logs IP address, device info, timestamp
                                                           ↓
                                           Alert shown in dashboard ⚠️
```

---

*Honey-Token Document Tracker · Cyber Security Mini Project · 2024*
"# Honey-token-document-tracker" 
