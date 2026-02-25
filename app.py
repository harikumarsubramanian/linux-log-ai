import os
import pandas as pd
import streamlit as st
from datetime import datetime, time
from log_parser import parse_log_file
from login_analyzer import extract_login_sessions
from rag_engine import create_vector_store, query_logs

st.set_page_config(page_title="Linux Log AI Assistant")

st.title("🖥️ Linux Log Analyzer AI Assistant")

# --- Step 1: File Upload ---
uploaded_files = st.file_uploader(
    "Upload one or more log files (txt, log, auth.log, messages, etc.)",
    type=["log", "txt"],
    accept_multiple_files=True
)

all_logs = []

if uploaded_files:
    for uploaded_file in uploaded_files:
        file_path = f"temp_{uploaded_file.name}"
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())

        logs = parse_log_file(file_path)

        for log in logs:
            log["source_file"] = uploaded_file.name
        all_logs.extend(logs)

        os.remove(file_path)

# --- Step 2: Time Range Filter ---
st.sidebar.header("⏱️ Time Range Filter")

start_date = st.sidebar.date_input("Start Date")
end_date = st.sidebar.date_input("End Date")

start_time = st.sidebar.time_input("Start Time", value=time(0, 0, 0))
end_time = st.sidebar.time_input("End Time", value=time(23, 59, 59))

# Apply filter properly
if all_logs:
    filtered_logs = []

    for log in all_logs:
        try:
            # Logs format example: Feb 22 10:05:19
            log_dt = datetime.strptime(
                f"{log['timestamp']} {start_date.year}",
                "%b %d %H:%M:%S %Y"
            )

            # Construct full start and end datetime
            start_dt = datetime.combine(start_date, start_time)
            end_dt = datetime.combine(end_date, end_time)

            if start_dt <= log_dt <= end_dt:
                filtered_logs.append(log)

        except Exception:
            # Skip unparsable logs (DO NOT append blindly)
            continue

    all_logs = filtered_logs

# --- Step 3: Display Logs ---
st.header("📄 Log Analysis")

error_count = 0
warning_count = 0
info_count = 0

for log in all_logs:
    line = f"{log.get('source_file','unknown')} | {log['timestamp']} | {log['level']} | {log['message']}"

    if log["level"] == "ERROR":
        error_count += 1
        st.markdown(f"<p style='color:red'>{line}</p>", unsafe_allow_html=True)

    elif log["level"] == "WARNING":
        warning_count += 1
        st.markdown(f"<p style='color:orange'>{line}</p>", unsafe_allow_html=True)

    else:
        info_count += 1
        st.markdown(
            f"<p style='color:white;background-color:black'>{line}</p>",
            unsafe_allow_html=True
        )

# --- Step 4: Summary ---
st.header("📊 Summary")
st.write(f"🔴 Errors: {error_count}")
st.write(f"🟡 Warnings: {warning_count}")
st.write(f"⚪ Info: {info_count}")
st.write(f"📌 Showing {len(all_logs)} filtered log entries")

# --- Step 5: Login Sessions ---
st.header("🔐 Login Sessions")

sessions = extract_login_sessions(all_logs)

if sessions:
    for session in sessions:
        st.write(session)
else:
    st.write("No login sessions found in selected time range.")

# --- Step 6: RAG AI Query ---
st.header("🧠 Ask AI About Logs")

if st.button("Build RAG Index"):
    create_vector_store(all_logs)
    st.success("✅ Vector database created using filtered logs!")

question = st.text_input("Ask a question about logs")

if question:
    answer = query_logs(question)
    st.write(answer)
