"""
Honey-Token Document Tracker
==============================
A deception-based cybersecurity tool that embeds invisible tracking
tokens into documents to detect unauthorized access in real-time.
"""

from flask import Flask, request, jsonify, render_template, redirect, url_for, Response, session
import uuid
import datetime
import json
import os
import logging
from pathlib import Path
import smtplib
import pytz
import requests
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))

# ─────────────────────────────────────────────
# App Setup
# ─────────────────────────────────────────────
app = Flask(__name__)
app.secret_key = "mysecretkey123"

LOG_FILE = "logs/access_log.json"
TOKENS_FILE = "logs/tokens.json"

ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "1234"

# 📧 EMAIL CONFIG
EMAIL_ADDRESS = "divakardrdiva04@gmail.com"
EMAIL_PASSWORD = "sypjcyulhkhcpelu"
RECEIVER_EMAIL = "divakardrdiva05@gmail.com"

Path("logs").mkdir(exist_ok=True)

logging.basicConfig(
    filename="logs/server.log",
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)

# ─────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────
def load_logs():
    if not os.path.exists(LOG_FILE):
        return []

    with open(LOG_FILE, "r") as f:
        try:
            return json.load(f)
        except:
            return []

def save_log(entry):
    logs = load_logs()
    logs.append(entry)

    with open(LOG_FILE, "w") as f:
        json.dump(logs, f, indent=2)

def load_tokens():
    if not os.path.exists(TOKENS_FILE):
        return {}

    with open(TOKENS_FILE, "r") as f:
        try:
            return json.load(f)
        except:
            return {}

def save_tokens():
    with open(TOKENS_FILE, "w") as f:
        json.dump(TOKENS, f, indent=2)

TOKENS = load_tokens()

def get_client_info():
    ip = request.headers.get("X-Forwarded-For", request.remote_addr)

    if "," in ip:
        ip = ip.split(",")[0].strip()

    user_agent = request.headers.get("User-Agent", "Unknown")
    return ip, user_agent

def get_base_url():
    forwarded_host = request.headers.get("X-Forwarded-Host")

    if forwarded_host:
        return f"https://{forwarded_host}"

    return request.host_url.rstrip("/")

def get_location(ip):
    try:
        url = f"http://ip-api.com/json/{ip}"
        r = requests.get(url, timeout=5)
        data = r.json()

        if data["status"] == "success":
            return {
                "country": data.get("country", "Unknown"),
                "region": data.get("regionName", ""),
                "city": data.get("city", ""),
                "isp": data.get("isp", "")
            }
    except:
        pass

    return {
        "country": "Unknown",
        "region": "",
        "city": "",
        "isp": ""
    }

def send_email_alert(doc_name, ip, user_agent, timestamp, location):
    try:
        subject = "🚨 Honey Token ALERT!"

        body = f"""
⚠️ Unauthorized Access Detected!

Document : {doc_name}

IP Address : {ip}

Location : {location['city']}, {location['region']}, {location['country']}

ISP : {location['isp']}

Device : {user_agent}

Time : {timestamp}

⚠️ Someone opened your tracked file.
"""

        msg = MIMEMultipart()
        msg["From"] = EMAIL_ADDRESS
        msg["To"] = RECEIVER_EMAIL
        msg["Subject"] = subject

        msg.attach(MIMEText(body, "plain"))

        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        server.send_message(msg)
        server.quit()

        print("📧 Email sent!")

    except Exception as e:
        print("❌ Email error:", e)

# ─────────────────────────────────────────────
# Routes
# ─────────────────────────────────────────────

# LOGIN PAGE
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session["admin"] = True
            return redirect("/dashboard")
        else:
            return render_template("login.html", error="Invalid Login")

    return render_template("login.html")

# DASHBOARD
@app.route("/dashboard")
def dashboard():
    if "admin" not in session:
        return redirect("/")

    logs = load_logs()
    logs = sorted(logs, key=lambda x: x.get("timestamp", ""), reverse=True)

    return render_template("dashboard.html", logs=logs, tokens=TOKENS)

# LOGOUT
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

# GENERATE TOKEN
@app.route("/generate", methods=["POST"])
def generate_token():
    data = request.get_json(force=True)
    doc_name = data.get("doc_name", "Unnamed Document")

    token_id = str(uuid.uuid4())
    created_at = datetime.datetime.now(IST).isoformat()

    TOKENS[token_id] = {
        "doc_name": doc_name,
        "created_at": created_at
    }

    save_tokens()

    base_url = get_base_url()

    tracking_url = f"{base_url}/track/{token_id}"
    pixel_url = f"{tracking_url}/pixel.png"

    logging.info(f"Token generated: {token_id} for '{doc_name}'")

    return jsonify({
        "token_id": token_id,
        "doc_name": doc_name,
        "tracking_url": tracking_url,
        "pixel_url": pixel_url,
        "created_at": created_at
    })

# TRACK ACCESS
@app.route("/track/<token_id>")
@app.route("/track/<token_id>/pixel.png")
def track(token_id):

    ip, user_agent = get_client_info()
    ist_zone = pytz.timezone("Asia/Kolkata")
    timestamp = datetime.datetime.now(ist_zone).isoformat()

    doc_name = TOKENS.get(token_id, {}).get("doc_name", "Unknown Document")
    location = get_location(ip)

    event = {
        "event_id": str(uuid.uuid4()),
        "token_id": token_id,
        "doc_name": doc_name,
        "ip_address": ip,
        "user_agent": user_agent,
        "timestamp": timestamp,
        "referer": request.headers.get("Referer", "N/A"),
        "alert": "⚠️ UNAUTHORIZED ACCESS DETECTED",
        "country": location["country"],
        "region": location["region"],
        "city": location["city"],
        "isp": location["isp"]
    }

    save_log(event)

    send_email_alert(doc_name, ip, user_agent, timestamp, location)

    logging.warning(f"TRACKED: {token_id} | {ip} | {doc_name}")

    print("\n" + "=" * 50)
    print("⚠️ HONEY TOKEN TRIGGERED!")
    print(f"Document : {doc_name}")
    print(f"IP       : {ip}")
    print(f"Location : {location['city']}, {location['country']}")
    print(f"ISP      : {location['isp']}")
    print(f"Time     : {timestamp}")
    print("=" * 50 + "\n")

    pixel = (
        b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01'
        b'\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15\xc4\x89'
        b'\x00\x00\x00\nIDATx\x9cc\x00\x01\x00\x00\x05\x00\x01'
        b'\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82'
    )

    return Response(pixel, mimetype="image/png")

# APIs
@app.route("/api/logs")
def api_logs():
    return jsonify(load_logs())

@app.route("/api/tokens")
def api_tokens():
    return jsonify(TOKENS)

# CLEAR LOGS
@app.route("/clear-logs", methods=["POST"])
def clear_logs():
    with open(LOG_FILE, "w") as f:
        json.dump([], f)

    return redirect(url_for("dashboard"))

# EMBED GUIDE
@app.route("/embed-guide/<token_id>")
def embed_guide(token_id):
    if token_id not in TOKENS:
        return jsonify({"error": "Token not found"}), 404

    base_url = get_base_url()
    tracking_url = f"{base_url}/track/{token_id}/pixel.png"

    return render_template(
        "embed_guide.html",
        token_id=token_id,
        tracking_url=tracking_url,
        doc_name=TOKENS[token_id]["doc_name"]
    )

# RUN
if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("🍯 Honey-Token Tracker running...")
    print("http://127.0.0.1:5000")
    print("=" * 60 + "\n")

    app.run(debug=True, host="0.0.0.0", port=5000)