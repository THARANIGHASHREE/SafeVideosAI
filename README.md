🎥 SafeVideosAI
Multilingual AI-Enhanced Video Search with Summaries & Keyword Extraction

SafeVideosAI is a simple, intelligent video search tool that helps users discover safe, educational, and meaningful videos across languages.
It retrieves videos dynamically from YouTube based on the user’s query, generates a summary, extracts keywords, and stores everything inside a Neo4j knowledge graph for structured exploration.

🌟 Why This Project?

Users often search for topics in Tamil, Hindi, or English, but get mixed-quality results.
SafeVideosAI improves this by:

Understanding multilingual queries

Fetching real-time YouTube videos

Adding AI-generated summaries

Extracting key concepts

Storing all video information in a graph database

This helps learners quickly understand what each video offers before watching it.

✔️ Key Features
🔤 1. Multilingual Query Support

You can search in:

Tamil

Hindi

English

The system auto-translates the query to improve search accuracy.

🔎 2. Live YouTube Fetching

The backend fetches the top 10 videos dynamically using the YouTube Data API.

🧠 3. AI Summary Generation

Each video gets a 1-2 sentence summary created using a safe, offline fallback summarizer.

🏷 4. AI Keyword Extraction

Important concepts from each video are extracted and stored for better understanding.

🧩 5. Neo4j Graph Storage

Every search is stored as:

(Channel) → PUBLISHED → (Video) → RELATED_TO → (Keyword)

🖥 6. Clean Frontend UI

Shows:

Thumbnail

Title

Summary

Keywords

Channel name

Views

Direct link to YouTube

🏗️ Project Architecture
User Search Query (Any Language)
             ↓
      Translation Layer
             ↓
       YouTube Fetch API
             ↓
  Summary + Keyword Generator
             ↓
        Neo4j Graph DB
             ↓
        HTML/CSS/JS UI

🧰 Tech Stack
Frontend

HTML

CSS

JavaScript

Backend

Python

Flask

Requests

Neo4j Driver

Deep Translator

Dotenv

APIs

YouTube Data API v3

🗂 Project Structure
SafeVideosAI/
│
├── backend/
│   ├── server.py
│   └── ai_modules/
│         └── graph_rag/
│              └── rag_pipeline.py
│
└── frontend/
     └── index.html

⚙️ Setup Instructions
1. Clone the repository
git clone https://github.com/THARANIGHASHREE/SafeVideosAI.git

2. Install dependencies

Inside backend folder:

pip install flask neo4j python-dotenv deep-translator requests

3. Create .env

Inside backend folder:

YOUTUBE_API_KEY=YOUR_KEY
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=your_password
DEV_MODE=true

4. Run backend
python server.py

5. Open the frontend

Open

frontend/index.html


in your browser.

🔍 How It Works (Simple Explanation)

User enters a topic

Query is auto-translated to English

Videos are fetched dynamically from YouTube

Each video is:

Summarized

Keyword extracted

Saved to Neo4j

Frontend displays enriched results

📘 Example Searches

“Machine Learning in Tamil”

“Data Science basics Hindi”

“Python loops English”

🚀 Future Enhancements

Add voice-based search (Whisper)

Add graph visualisation (D3.js / Bloom)

Add safety scoring

Auto-generate thumbnails (DALL·E)

Build a “safe learning playlist” feature

🙋‍♀️ Author

Tharanighashree A
M.Sc Data Science
