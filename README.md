# Mental Health Companion Agents

A minimal journaling and coaching assistant for emotional well-being utilizing multiple AI agents.

## Agents:
1. **Reflection Agent**: Summarizes the emotions expressed in the daily journal.
2. **Cognitive Reframe Agent**: Offers a gentle, constructive, and positive perspective on the journal entry.
3. **Wellness Tracker Agent**: Analyzes past daily logs over a period of time to summarize mental health trends.

## Setup & Run

1. **Install requirements:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set an OpenAI API Key:**
   ```powershell
   $env:OPENAI_API_KEY="your-api-key-here"
   ```
   (Or configure it in your bash environment using `export OPENAI_API_KEY="your-api-key-here"`)

3. **Start the Backend (FastAPI):**
   ```bash
   cd backend
   uvicorn main:app --reload --port 8000
   ```

4. **Start the Frontend (Streamlit) in another terminal:**
   ```bash
   cd frontend
   streamlit run app.py
   ```

5. Open your browser to the URL shown by Streamlit (usually http://localhost:8501).