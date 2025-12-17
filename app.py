from flask import Flask, request, jsonify
from flask_cors import CORS
from textblob import TextBlob
from dotenv import load_dotenv
import os
import requests

# =========================
# LOAD ENV
# =========================
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

app = Flask(__name__)
CORS(app)

# =========================
# TEMP USERS (NO DB)
# =========================
users = []

@app.route("/")
def home():
    return "Backend is running successfully (Gemini only)"

# =========================
# SIGNUP
# =========================
@app.route("/signup", methods=["POST"])
def signup():
    data = request.json
    name = data.get("full_name")
    email = data.get("email")
    password = data.get("password")

    if not name or not email or not password:
        return jsonify({"status": "error", "message": "All fields required"}), 400

    users.append({"name": name, "email": email, "password": password})
    return jsonify({"status": "success", "message": "Signup successful"})

# =========================
# LOGIN
# =========================
@app.route("/login", methods=["POST"])
def login():
    data = request.json
    for u in users:
        if u["email"] == data.get("email") and u["password"] == data.get("password"):
            return jsonify({"status": "success", "user": u})
    return jsonify({"status": "error", "message": "Invalid credentials"}), 401

# =========================
# NLP LOGIC
# =========================
def analyze_news(text):
    text = text.lower()
    score = 0
    reasons = []

    if "rahul gandhi" in text and "prime minister" in text:
        score += 3
        reasons.append("Factually incorrect political claim")

    if "breaking" in text:
        score += 1
        reasons.append("Sensational phrase")

    if len(text.split()) < 20:
        score += 1
        reasons.append("Text too short")

    if score >= 4:
        label = "Likely Fake News"
    elif score >= 2:
        label = "Suspicious"
    else:
        label = "Likely Real News"

    return label, score, reasons

# =========================
# GEMINI ANALYSIS
# =========================
def gemini_analysis(text):
    if not GEMINI_API_KEY:
        return {
            "source": "Gemini",
            "confidence": "N/A",
            "analysis": "Gemini API key not configured"
        }

    try:
        response = requests.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent?key={GEMINI_API_KEY}",
            json={
                "contents": [{
                    "parts": [{
                        "text": f"Verify if this news is fake or real with reason:\n{text}"
                    }]
                }]
            },
            timeout=20
        )

        data = response.json()

        if "candidates" not in data:
            return {
                "source": "Gemini",
                "confidence": "Error",
                "analysis": data.get("error", {}).get("message", "Invalid Gemini response")
            }

        output = data["candidates"][0]["content"]["parts"][0]["text"]

        return {
            "source": "Gemini",
            "confidence": "Medium",
            "analysis": output
        }

    except Exception as e:
        return {
            "source": "Gemini",
            "confidence": "Error",
            "analysis": str(e)
        }

# =========================
# DETECT ROUTE
# =========================
@app.route("/detect/news", methods=["POST"])
def detect_news():
    data = request.json
    text = data.get("text", "")

    label, score, reasons = analyze_news(text)
    ai_result = gemini_analysis(text)

    return jsonify({
        "status": "success",
        "result": {
            "label": label,
            "score": score,
            "reasons": reasons
        },
        "ai_result": ai_result
    })

# =========================
# RUN
# =========================
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
