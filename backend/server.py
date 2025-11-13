import os
import traceback
import requests
from flask import Flask, request, jsonify
from flask_cors import CORS
from deep_translator import GoogleTranslator
from dotenv import load_dotenv
import sys

# Allow root imports
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(ROOT_DIR)

from ai_modules.graph_rag import rag_pipeline

load_dotenv()

app = Flask(__name__)
CORS(app)

DEV_MODE = os.getenv("DEV_MODE", "true").lower() == "true"
YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY")


@app.route("/search_videos", methods=["POST"])
def search_videos():
    try:
        data = request.get_json() or {}
        query = data.get("query", "").strip()

        print("🔍 Query received:", query)

        if not query:
            return jsonify({"videos": [], "note": "empty query"}), 200

        # Auto translate (Tamil/Hindi → English)
        try:
            query = GoogleTranslator(source="auto", target="en").translate(query)
        except:
            pass

        # =============================
        # 🔎 YOUTUBE SEARCH
        # =============================
        yt_url = (
            "https://www.googleapis.com/youtube/v3/search"
            f"?part=snippet&type=video&maxResults=10&q={query}&key={YOUTUBE_API_KEY}"
        )

        yt_resp = requests.get(yt_url).json()
        items = yt_resp.get("items", [])

        videos = []
        for item in items:
            vid = item["id"]["videoId"]
            sn = item["snippet"]

            # ✔ FIX: Stable thumbnail handling
            thumbs = sn.get("thumbnails", {})
            thumbnail = (
                thumbs.get("high", {}).get("url") or
                thumbs.get("medium", {}).get("url") or
                thumbs.get("default", {}).get("url") or
                "https://i.imgur.com/4M7IWwP.png"  # fallback
            )

            videos.append({
                "videoId": vid,
                "title": sn["title"],
                "description": sn.get("description", ""),
                "channelTitle": sn.get("channelTitle", ""),
                "thumbnail": thumbnail,
                "url": f"https://www.youtube.com/watch?v={vid}"
            })

        # =============================
        # 📊 ADD VIDEO STATISTICS
        # =============================
        if not videos:
            return jsonify({"videos": []}), 200

        ids = ",".join(v["videoId"] for v in videos)

        stats_url = (
            "https://www.googleapis.com/youtube/v3/videos"
            f"?part=statistics&id={ids}&key={YOUTUBE_API_KEY}"
        )

        stats_resp = requests.get(stats_url).json()
        stats_items = stats_resp.get("items", [])

        stats_map = {s["id"]: s.get("statistics", {}) for s in stats_items}

        for v in videos:
            v["viewCount"] = int(stats_map.get(v["videoId"], {}).get("viewCount", 0))

        # Sort by views
        videos.sort(key=lambda x: x["viewCount"], reverse=True)

        # =====================================
        # 🧠 Save to Neo4j with summary & keywords
        # =====================================
        rag_pipeline.create_video_graph(videos)

        # =====================================
        # 🔎 Fetch back enriched data
        # =====================================
        enriched = rag_pipeline.query_similar_videos(query)

        print(f"🔍 Neo4j returned {len(enriched)} videos for query '{query}'")

        return jsonify({"status": "ok", "videos": enriched}), 200

    except Exception as e:
        print("🔥 ERROR in /search_videos:", e)
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


@app.route("/")
def home():
    return jsonify({"message": "SafeVideosAI backend running!"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=DEV_MODE)
