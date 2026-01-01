#!/usr/bin/env python3
# Instagram Reset API - Fixed + Stylish + Extra Features
import os
import time
import random
import requests
from datetime import datetime
from flask import Flask, request, jsonify
import threading

app = Flask(__name__)

# ============================================
#  🔥 GLOBALS + NEW FEATURES
# ============================================
START_TIME = time.time()   # ⏳ Uptime Tracking
TOTAL_REQUESTS = 0         # 🔄 Total Requests Counter
REQUEST_LOCK = threading.Lock()

def get_uptime():
    sec = int(time.time() - START_TIME)
    hrs = sec // 3600
    mins = (sec % 3600) // 60
    return f"{hrs}h {mins}m"

# ============================================
#  🔥 COOKIE ROTATION (FIXED)
# ============================================
COOKIES_POOL = [
    {
        'ig_did': '9D3982F7-6569-4E0F-950D-3BC57B9709E9',
        'datr': 'pqeAZV7q6BoYV3mpcA4N3L-7',
        'mid': 'ZYCn1gAEAAGDrF4et8arw4P5uNy3',
        'ig_nrcb': '1',
        'ps_n': '0',
        'ps_l': '0',
        'csrftoken': 'fV2UG7qYBFWdQdJxtOAuGCWbjuSNfNdL',
        'sessionid': '25768486353%3AwMc7P2nNBzMj6O%3A28%3AAYdEkEp',
        'ds_user_id': '25768486353'
    }
]

def get_random_cookies():
    return random.choice(COOKIES_POOL)

# ============================================
#  🔥 INSTAGRAM HEADERS (FIXED)
# ============================================
def get_instagram_headers(csrf):
    ua = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
        "Mozilla/5.0 (Linux; Android 10)",
        "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0)"
    ]
    
    return {
        "user-agent": random.choice(ua),
        "x-csrftoken": csrf,
        "x-ig-app-id": "936619743392459",
        "x-requested-with": "XMLHttpRequest",
        "content-type": "application/x-www-form-urlencoded"
    }

# ============================================
#  🔥 SEND RESET REQUEST
# ============================================
def send_instagram_reset(identifier):
    for attempt in range(2):
        try:
            cookies = get_random_cookies()
            csrf = cookies.get("csrftoken")

            data = {"email_or_username": identifier, "flow": "fxcal"}

            res = requests.post(
                "https://www.instagram.com/api/v1/web/accounts/account_recovery_send_ajax/",
                headers=get_instagram_headers(csrf),
                cookies=cookies,
                data=data,
                timeout=10
            )

            return res
        
        except Exception:
            time.sleep(1)

    return None

# ============================================
#  🔥 PROCESS REQUEST (FIXED + MORE FEATURES)
# ============================================
def process_request(identifier):

    global TOTAL_REQUESTS
    with REQUEST_LOCK:
        TOTAL_REQUESTS += 1

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    is_email = "@" in identifier

    if len(identifier) < 3:
        return {
            "developer": "🔥 @HYPERXLEAKER",
            "status": "error",
            "message": "Identifier too short",
            "time": now
        }

    res = send_instagram_reset(identifier)

    base = {
        "developer": "🔥 @HYPERXLEAKER",
        "identifier": identifier,
        "time": now,
        "uptime": get_uptime(),
        "total_requests": TOTAL_REQUESTS,
        "server": "Vercel-Python",
        "reset_sent": False
    }

    if res is None:
        base["status"] = "failed"
        base["message"] = "No response from Instagram ⚠️"
        return base

    base["http_status"] = res.status_code

    # SUCCESS
    if res.status_code == 200:
        try:
            js = res.json()
            base["instagram_response"] = js

            if js.get("status") == "ok":
                base["status"] = "success"
                base["reset_sent"] = True
                base["target"] = js.get("obfuscated_email", "hidden")
                base["message"] = "Reset email sent successfully 🚀"
            else:
                base["status"] = "failed"
                base["message"] = js.get("message", "Failed ❌")
        except:
            base["status"] = "unknown"
            base["message"] = "Instagram returned invalid JSON ⚠️"

    elif res.status_code == 429:
        base["status"] = "ratelimited"
        base["message"] = "Rate limit — slow down 😴"

    elif res.status_code == 403:
        base["status"] = "blocked"
        base["message"] = "Session expired / Blocked 🚫"

    else:
        base["status"] = "failed"
        base["message"] = f"Error: {res.status_code}"

    return base

# ============================================
#  🔥 ENDPOINTS
# ============================================
@app.route("/")
def home():
    return jsonify({
        "api": "Instagram Reset API",
        "developer": "🔥 @HYPERXLEAKER",
        "version": "3.0-PRO",
        "status": "ACTIVE ✅",
        "uptime": get_uptime(),
        "total_requests": TOTAL_REQUESTS,
        "endpoints": {
            "/reset": "Reset via email/username",
            "/send": "Alternate reset route",
            "/api": "Legacy mode"
        }
    })

@app.route("/reset")
def reset_route():
    email = request.args.get("email")
    user = request.args.get("username")

    identifier = email or user
    if not identifier:
        return jsonify({
            "developer": "🔥 @HYPERXLEAKER",
            "message": "Missing parameter (email/username)"
        }), 400

    return jsonify(process_request(identifier))

@app.route("/send")
def send_route():
    identifier = request.args.get("reset")
    if not identifier:
        return jsonify({"message": "Missing reset parameter"}), 400

    return jsonify(process_request(identifier))

@app.route("/api")
def api_route():
    identifier = request.args.get("username")
    if not identifier:
        return jsonify({
            "error": "Missing username",
            "developer": "🔥 @HYPERXLEAKER"
        }), 400

    return jsonify(process_request(identifier))

# ============================================
#  🔥 ERROR HANDLERS
# ============================================
@app.errorhandler(404)
def not_found(e):
    return jsonify({
        "developer": "🔥 @HYPERXLEAKER",
        "status": "404",
        "message": "Route not found ❌"
    }), 404


@app.errorhandler(500)
def server_error(e):
    return jsonify({
        "developer": "🔥 @HYPERXLEAKER",
        "status": "500",
        "message": "Internal Server Error ⚠️"
    }), 500


# ============================================
#  🔥 LOCAL RUN (Vercel ignores this)
# ============================================
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
