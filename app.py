import json, os
import requests
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)
FILE = "movies.json"
BOT_TOKEN = os.environ.get("BOT_TOKEN", "")

def load():
    if os.path.exists(FILE):
        return json.load(open(FILE))
    return []

def save(data):
    json.dump(data, open(FILE, "w"))

@app.post("/webhook")
def webhook():
    u = request.get_json(silent=True) or {}
    post = u.get("channel_post") or {}
    v = post.get("video") or post.get("document")
    if v:
        data = load()
        data.append({
            "id": len(data) + 1,
            "name": post.get("caption", "নতুন মুভি"),
            "price": 5,
            "file_id": v["file_id"],
            "chat_id": post["chat"]["id"],
            "message_id": post["message_id"],
        })
        save(data)
    return "ok"

@app.get("/movies")
def movies():
    return jsonify([
        {"id": m["id"], "name": m["name"], "price": m["price"]}
        for m in load()
    ])

@app.post("/send")
def send():
    b = request.get_json(silent=True) or {}
    user_id = b.get("user_id")
    movie_id = b.get("movie_id")
    m = next((x for x in load() if x["id"] == movie_id), None)
    if not m or not user_id:
        return jsonify({"ok": False}), 400
    r = requests.post(
        f"https://api.telegram.org/bot{BOT_TOKEN}/copyMessage",
        json={
            "chat_id": user_id,
            "from_chat_id": m["chat_id"],
            "message_id": m["message_id"],
        },
        timeout=20,
    )
    return jsonify({"ok": r.ok}), (200 if r.ok else 502)

@app.get("/")
def home():
    return "running"
