from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import sqlite3
import datetime
import os
from openai import OpenAI

app = FastAPI()

DB_FILE = "mental_health.db"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS journal_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT,
            mood TEXT,
            journal_text TEXT,
            reflection TEXT,
            reframing TEXT
        )
    ''')
    conn.commit()
    conn.close()

init_db()

api_key = os.getenv("OPENAI_API_KEY", "dummy_key")
client = OpenAI(api_key=api_key)

class JournalEntry(BaseModel):
    mood: str
    text: str

@app.post("/api/journal")
def add_journal(entry: JournalEntry):
    # Agent 1: Reflection
    try:
        reflection_resp = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a Reflection Agent. Summarize the core emotions and feelings expressed by the user in a short paragraph."},
                {"role": "user", "content": entry.text}
            ]
        )
        reflection = reflection_resp.choices[0].message.content
    except Exception as e:
        reflection = f"Reflection Agent unavailable: {str(e)}"

    # Agent 2: Cognitive Reframe
    try:
        reframe_resp = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a Cognitive Reframe Agent. Offer a gentle, constructive, and positive perspective on the user's journal entry."},
                {"role": "user", "content": entry.text}
            ]
        )
        reframing = reframe_resp.choices[0].message.content
    except Exception as e:
        reframing = f"Cognitive Reframe Agent unavailable: {str(e)}"

    # Save to SQLite DB
    date_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''
        INSERT INTO journal_logs (date, mood, journal_text, reflection, reframing)
        VALUES (?, ?, ?, ?, ?)
    ''', (date_str, entry.mood, entry.text, reflection, reframing))
    conn.commit()
    conn.close()

    return {
        "status": "success",
        "reflection": reflection,
        "reframing": reframing
    }

@app.get("/api/logs")
def get_logs():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT date, mood, journal_text, reflection, reframing FROM journal_logs ORDER BY date DESC")
    rows = c.fetchall()
    conn.close()
    
    logs = []
    for r in rows:
        logs.append({
            "date": r[0],
            "mood": r[1],
            "journal_text": r[2],
            "reflection": r[3],
            "reframing": r[4]
        })
    return logs

@app.get("/api/trends")
def get_trends():
    # Agent 3: Wellness Tracker Agent
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT date, mood, journal_text FROM journal_logs ORDER BY date DESC LIMIT 10")
    rows = c.fetchall()
    conn.close()

    if not rows:
        return {"trend_summary": "No logs available yet to analyze trends."}

    history_text = "\n".join([f"Date: {r[0]}, Mood: {r[1]}, Journal: {r[2]}" for r in rows[::-1]])

    try:
        trend_resp = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a Wellness Tracker Agent. Analyze the user's past journal entries and provide a short summary of their mental health trends over time."},
                {"role": "user", "content": f"Here are the recent logs:\n{history_text}"}
            ]
        )
        trend_summary = trend_resp.choices[0].message.content
    except Exception as e:
        trend_summary = f"Wellness Tracker Agent unavailable: {str(e)}"

    return {"trend_summary": trend_summary}