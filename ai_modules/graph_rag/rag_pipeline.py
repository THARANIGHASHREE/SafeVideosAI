import os
import traceback
from neo4j import GraphDatabase, basic_auth
from dotenv import load_dotenv

load_dotenv()

# === Neo4j Config ===
NEO4J_URI = os.getenv("NEO4J_URI")
NEO4J_USER = os.getenv("NEO4J_USER")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD")

# === Neo4j Driver ===
driver = None
try:
    driver = GraphDatabase.driver(
        NEO4J_URI,
        auth=basic_auth(NEO4J_USER, NEO4J_PASSWORD)
    )
    with driver.session() as s:
        s.run("RETURN 1")
    print("✅ Neo4j Connected Successfully")
except Exception as e:
    print("❌ Neo4j Connection Failed:", e)
    traceback.print_exc()
    driver = None


# ---------------------------
#  LOCAL AI SUMMARY (no OpenAI)
# ---------------------------
def local_summarize(title, desc):
    text = (title + " " + desc).lower()

    keywords = []
    for w in ["machine", "learning", "ai", "python", "data", "course", "tutorial", "basic", "advanced"]:
        if w in text:
            keywords.append(w)

    summary = (
        f"This video, titled '{title}', gives an introduction and explanation related "
        "to its topic. It covers key ideas in a simple and understandable way."
    )

    if not keywords:
        keywords = ["general", "video"]

    return summary, keywords


# ---------------------------
#  SAVE VIDEOS  (with summary)
# ---------------------------
def create_video_graph(videos):
    if not driver:
        print("⚠ Neo4j Not Connected — skipping save")
        return

    with driver.session() as session:
        for v in videos:
            try:
                vid = v["videoId"]
                title = v["title"]
                url = v["url"]
                views = v["viewCount"]
                desc = v.get("description", "")
                channel = v.get("channelTitle", "")
                thumbnail = v["thumbnail"]

                summary, keywords = local_summarize(title, desc)

                session.run(
                    """
                    MERGE (c:Channel {name: $channel})
                    MERGE (v:Video {id: $id})
                    SET v.title = $title,
                        v.url = $url,
                        v.views = $views,
                        v.description = $desc,
                        v.thumbnail = $thumbnail,
                        v.channel = $channel,
                        v.summary = $summary,
                        v.keywords = $keywords,
                        v.created_at = coalesce(v.created_at, datetime())
                    MERGE (c)-[:PUBLISHED]->(v)
                    """,
                    {
                        "id": vid,
                        "title": title,
                        "url": url,
                        "views": views,
                        "desc": desc,
                        "thumbnail": thumbnail,
                        "channel": channel,
                        "summary": summary,
                        "keywords": keywords
                    }
                )

                print(f"✓ Saved video {vid} with summary")
            except Exception as e:
                print("⚠ Error saving video:", e)
                traceback.print_exc()

    print("✅ All videos saved into Neo4j!")


# ---------------------------
#  QUERY VIDEOS (for frontend)
# ---------------------------
def query_similar_videos(query):
    if not driver:
        print("⚠ Neo4j Not Connected — cannot query")
        return []

    # Split query into separate keywords
    words = query.lower().split()

    # Build OR conditions: title CONTAINS word1 OR word2 OR word3...
    conditions = " OR ".join([f"toLower(v.title) CONTAINS '{w}'" for w in words])

    cypher = f"""
    MATCH (v:Video)
    WHERE {conditions}
    RETURN v.title AS title,
           v.url AS url,
           v.channel AS channel,
           v.views AS views,
           v.thumbnail AS thumbnail,
           v.summary AS summary,
           v.keywords AS keywords
    ORDER BY v.views DESC
    LIMIT 10
    """

    results = []
    with driver.session() as session:
        data = session.run(cypher)
        for r in data:
            results.append({
                "title": r["title"],
                "url": r["url"],
                "channel": r["channel"],
                "views": r["views"],
                "thumbnail": r["thumbnail"],
                "summary": r["summary"],
                "keywords": r["keywords"],
            })

    print(f"🔍 Neo4j returned {len(results)} videos for query '{query}'")
    return results
