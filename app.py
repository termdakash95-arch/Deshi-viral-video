import json, os
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)
FILE = "movies.json"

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
            "price": 3,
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

@app.get("/")
def home():
    return "running"
