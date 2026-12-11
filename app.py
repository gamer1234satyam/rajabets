from flask import Flask, request, jsonify
import requests
import json
import re
from urllib.parse import unquote

app = Flask(__name__)

@app.after_request
def add_developer_credit(response):
    if response.content_type and "application/json" in response.content_type:
        try:
            data = response.get_json()
            if isinstance(data, dict):
                data["developer"] = "@cyberrax"
                response.set_data(json.dumps(data))
        except Exception:
            pass
    return response


FILE_URL = "https://drive.google.com/uc?export=download&id=11gkOa2PO9bZdF9cnUg34_Re4p4_QA3_M"

# Global cache
DATA = []

# ------------------ LOAD DATA ------------------
def load_data():
    global DATA
    if DATA:
        return DATA  # already loaded

    print("Loading data from Google Drive...")

    try:
        response = requests.get(FILE_URL, timeout=15)
        lines = response.text.strip().split("\n")

        for line in lines:
            try:
                obj = json.loads(line)
                source = obj.get("_source", {})
                DATA.append(source)
            except:
                continue

        print(f"Loaded {len(DATA)} records")

    except Exception as e:
        print("Error loading data:", e)

    return DATA


# ------------------ PHONE NORMALIZER ------------------
def normalize_phone(p):
    if not p:
        return ""

    # decode %2B etc
    p = unquote(str(p))

    # remove everything except digits
    digits = re.sub(r'\D', '', p)

    return digits


# ------------------ SEARCH API ------------------
@app.route('/search', methods=['GET'])
def search():
    email = request.args.get('email')
    phone = request.args.get('phone')
    username = request.args.get('username')

    data = load_data()
    results = []

    search_phone = normalize_phone(phone)

    for user in data:
        user_email = str(user.get("email", "")).lower().strip()
        user_username = str(user.get("username", "")).lower().strip()
        user_phone = normalize_phone(user.get("phone"))

        # EMAIL MATCH
        if email and email.lower().strip() == user_email:
            results.append(user)

        # PHONE MATCH (SUPER FLEXIBLE 🔥)
        elif phone and (
            search_phone == user_phone or
            user_phone.endswith(search_phone) or
            search_phone.endswith(user_phone)
        ):
            results.append(user)

        # USERNAME MATCH
        elif username and username.lower().strip() == user_username:
            results.append(user)

    return jsonify({
        "count": len(results),
        "results": results
    })


# ------------------ HOME ------------------
@app.route('/')
def home():
    return "API is running 🚀 Use /search"


# ------------------ RUN ------------------
if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5000)