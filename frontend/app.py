import streamlit as st
import requests
import pandas as pd

BACKEND_URL = "http://localhost:8000"

st.set_page_config(page_title="Mental Health Companion", layout="wide")
st.title("🌱 Mental Health Companion Agents")
st.write("A minimalistic journaling & coaching assistant for your emotional wellbeing.")

tabs = st.tabs(["🖊️ Daily Journal", "📈 Wellness Trends", "📓 Log History"])

with tabs[0]:
    st.header("Daily Mood & Journal")
    
    mood_options = ["Excellent", "Good", "Okay", "Stressed", "Sad", "Angry"]
    mood = st.selectbox("How are you feeling today?", mood_options)
    
    text = st.text_area("Your Open Journal", height=200, placeholder="Write what's on your mind...")
    
    if st.button("Submit Journal"):
        if not text.strip():
            st.error("Please write something before submitting!")
        else:
            with st.spinner("Analyzing with Companion Agents..."):
                try:
                    response = requests.post(
                        f"{BACKEND_URL}/api/journal", 
                        json={"mood": mood, "text": text}
                    )
                    if response.status_code == 200:
                        data = response.json()
                        st.success("Log saved successfully!")
                        
                        st.subheader("🤖 Reflection Agent says:")
                        st.info(data.get("reflection", "No reflection generated."))
                        
                        st.subheader("💡 Cognitive Reframe Agent offers:")
                        st.success(data.get("reframing", "No reframing generated."))
                    else:
                        st.error(f"Error saving journal: {response.text}")
                except Exception as e:
                    st.error(f"Connection error to backend: {e}")

with tabs[1]:
    st.header("Mental Health Trends")
    st.write("Visualizing your recent mood scores over time.")
    
    try:
        logs_resp = requests.get(f"{BACKEND_URL}/api/logs")
        if logs_resp.status_code == 200:
            logs = logs_resp.json()
            if logs:
                df = pd.DataFrame(logs)
                df['date'] = pd.to_datetime(df['date'])
                
                # Simple numeric mapping for visualization
                mood_scores = {"Excellent": 5, "Good": 4, "Okay": 3, "Stressed": 2, "Sad": 1, "Angry": 1}
                df['mood_score'] = df['mood'].map(mood_scores)
                
                df_sorted = df.sort_values('date')
                st.line_chart(df_sorted.set_index('date')['mood_score'])
            else:
                st.info("No logs found for visualization. Add some journal entries first!")
    except Exception as e:
        st.error(f"Could not load graph data: {e}")
        
    st.divider()
    st.subheader("Ask the Wellness Tracker Agent")
    if st.button("Generate Trend Summary"):
        with st.spinner("Wellness Tracker Agent is analyzing your past logs..."):
            try:
                response = requests.get(f"{BACKEND_URL}/api/trends")
                if response.status_code == 200:
                    data = response.json()
                    st.write(data.get("trend_summary", ""))
                else:
                    st.error("Error fetching trends from backend.")
            except Exception as e:
                st.error(f"Connection error: {e}")

with tabs[2]:
    st.header("Journal History")
    st.write("Review your past entries and AI insights.")
    try:
        logs_resp = requests.get(f"{BACKEND_URL}/api/logs")
        if logs_resp.status_code == 200:
            logs = logs_resp.json()
            if logs:
                for log in logs:
                    with st.expander(f"{log['date']} | Mood: {log['mood']}"):
                        st.write("**Your Entry:**")
                        st.write(log['journal_text'])
                        st.divider()
                        st.write("**Reflection:**")
                        st.write(log['reflection'])
                        st.write("**Reframing:**")
                        st.write(log['reframing'])
            else:
                st.info("Your journal history is currently empty.")
    except Exception as e:
        st.error(f"Could not load history: {e}")