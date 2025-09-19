NYZE Podcast Backend

This is the backend service for NYZE, a podcast generation app that turns a text prompt into an AI-narrated podcast episode.

The backend:
	•	Accepts a text prompt, desired duration, and voice
	•	Uses OpenAI’s GPT-4o model to generate a script
	•	Uses OpenAI TTS (Text-to-Speech) to convert the script into audio
	•	Optionally merges intro/outro music with the generated podcast
	•	Saves the podcast audio locally

⸻

✨ Features
	•	Generate podcast scripts from any text prompt
	•	Choose from multiple AI voice options (e.g., shimmer, alloy, nova, echo)
	•	Control podcast duration (4 to 20 minutes)
	•	Add optional intro and outro music
	•	Auto-save final podcasts as .mp3 files
	•	Mobile- and web-friendly APIs

⸻

🚀 How to Run

1. Clone the Repository

git clone https://github.com/yourname/nyze-backend.git
cd nyze-backend

2. Create Virtual Environment

python -m venv venv
source venv/bin/activate  # (On Windows: venv\Scripts\activate)

3. Install Requirements

pip install -r requirements.txt

4. Set Up Environment Variables

Create a .env file in the root:
OPENAI_API_KEY=your-openai-api-key

(You need access to OpenAI’s Chat and Speech APIs.)


5. Run the FastAPI Server

uvicorn main:app --reload

The server will be running at: 
http://localhost:8000


⸻

🔥 API Endpoints

POST /api/podcast

Request Body:
{
  "prompt": "Explain black holes in simple terms",
  "duration": 5,
  "voice": "shimmer",
  "intro_path": "assets/intro.mp3",  // (optional)
  "outro_path": "assets/outro.mp3"   // (optional)
}

Response:
{
  "message": "Podcast generation started",
  "file_id": "abc123-uuid"
}

Audio File Output:
	•	If no intro/outro: saved as audio/{file_id}.mp3
	•	If intro/outro used: saved as audio/{file_id}_final.mp3

⸻

🧰 Tech Stack
	•	FastAPI — Web server
	•	Python — Core language
	•	OpenAI API — GPT-4o for text and TTS-1 for speech
	•	FFmpeg — For merging intro/outro audio
	•	dotenv — Environment variable management

⸻

📂 Folder Structure
audio/       # Generated podcast audio files
assets/      # Optional intro and outro music
main.py      # FastAPI backend
requirements.txt
.env         # API keys and secrets


⸻

⚡ TODO (Future Enhancements)
	•	Upload podcasts to S3 for public access
	•	Add user authentication and podcast history
	•	Generate dynamic RSS feed for podcast platforms
	•	Add retry and job queuing system for scaling
	•	Host on AWS Lambda / Render.com

⸻

📜 License

MIT License.
