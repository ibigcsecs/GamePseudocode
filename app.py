import streamlit as st
from streamlit_sortables import sort_items
import pandas as pd
import random
import csv
import os
import time
from datetime import datetime

# -------------------------------------------------
# CONFIG
# -------------------------------------------------
st.set_page_config(page_title="IBDP CS Drag & Drop", layout="centered")
CSV_FILE = "student_scores.csv"
TEACHER_PASSWORD = "ibdp123"
MAX_ATTEMPTS = 2
TIME_LIMIT = 120  # seconds

# -------------------------------------------------
# ALGORITHMS BANK
# -------------------------------------------------
ALGORITHMS = {
    "WHILE Loop": {
        "correct": [
            "sum ← 0",
            "count ← 1",
            "WHILE count ≤ 5",
            "INPUT number",
            "sum ← sum + number",
            "count ← count + 1",
            "END WHILE",
            "average ← sum / 5",
            "OUTPUT sum, average"
        ]
    },
    "FOR Loop": {
        "correct": [
            "sum ← 0",
            "FOR i ← 1 TO 5",
            "INPUT number",
            "sum ← sum + number",
            "END FOR",
            "average ← sum / 5",
            "OUTPUT sum, average"
        ]
    }
}

# -------------------------------------------------
# AI FEEDBACK (RULE-BASED)
# -------------------------------------------------
def generate_feedback(score, total):
    if score == total:
        return "🌟 Excellent! Perfect algorithm structure and logic."
    if score >= total * 0.7:
        return "✅ Good work. Minor sequencing errors. Recheck loop boundaries."
    if score >= total * 0.4:
        return "⚠️ Partial understanding. Focus on initialization and updates."
    return "❌ Review loop logic and repetition control carefully."

# -------------------------------------------------
# SESSION STATE INIT
# -------------------------------------------------
for key, value in {
    "logged_in": False,
    "attempts": 0,
    "submitted": False,
    "start_time": None,
    "steps": [],
    "score": 0,
    "algorithm": None
}.items():
    if key not in st.session_state:
        st.session_state[key] = value

# -------------------------------------------------
# LOGIN
# -------------------------------------------------
st.title("🧠 IBDP Computer Science – Algorithm Builder")

with st.form("login_form"):
    student_name = st.text_input("Student Name")
    student_email = st.text_input("Email ID")
    login_btn = st.form_submit_button("Start Activity")

if login_btn:
    if student_name and student_email:
        st.session_state.logged_in = True
        st.session_state.start_time = time.time()
        st.session_state.algorithm = random.choice(list(ALGORITHMS.keys()))
        steps = ALGORITHMS[st.session_state.algorithm]["correct"].copy()
        random.shuffle(steps)
        st.session_state.steps = steps
    else:
        st.warning("Please enter name and email")

if not st.session_state.logged_in:
    st.stop()

st.success(f"Welcome {student_name}")
st.info(f"Algorithm Assigned: {st.session_state.algorithm}")

# -------------------------------------------------
# TIMER
# -------------------------------------------------
elapsed = int(time.time() - st.session_state.start_time)
remaining = max(TIME_LIMIT - elapsed, 0)
st.warning(f"⏱️ Time Remaining: {remaining} seconds")

if remaining == 0:
    st.error("⏰ Time up! Please submit.")

# -------------------------------------------------
# ATTEMPTS CHECK
# -------------------------------------------------
st.info(f"Attempt {st.session_state.attempts + 1} of {MAX_ATTEMPTS}")

if st.session_state.attempts >= MAX_ATTEMPTS:
    st.error("Maximum attempts reached.")
    st.stop()

# -------------------------------------------------
# DRAG & DROP GAME
# -------------------------------------------------
st.subheader("🔀 Arrange the algorithm steps correctly")

sorted_steps = sort_items(
    st.session_state.steps,
    direction="vertical",
    key="drag_game"
)

st.session_state.steps = sorted_steps

# -------------------------------------------------
# SUBMIT
# -------------------------------------------------
if st.button("✅ Submit Answer") or remaining == 0:

    correct = ALGORITHMS[st.session_state.algorithm]["correct"]
    score = sum(1 for i in range(len(correct)) if sorted_steps[i] == correct[i])

    st.session_state.score = score
    st.session_state.attempts += 1

    st.success(f"🎯 Score: {score} / {len(correct)}")
    st.info(f"🤖 Feedback: {generate_feedback(score, len(correct))}")

    # SAVE TO CSV
    file_exists = os.path.isfile(CSV_FILE)
    with open(CSV_FILE, "a", newline="") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow([
                "Timestamp", "Student Name", "Email",
                "Algorithm", "Score", "Total", "Attempt"
            ])
        writer.writerow([
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            student_name,
            student_email,
            st.session_state.algorithm,
            score,
            len(correct),
            st.session_state.attempts
        ])

# -------------------------------------------------
# TEACHER DASHBOARD
# -------------------------------------------------
st.divider()
st.subheader("👨‍🏫 Teacher Dashboard")

teacher_pass = st.text_input("Teacher Password", type="password")

if teacher_pass == TEACHER_PASSWORD and os.path.isfile(CSV_FILE):

    df = pd.read_csv(CSV_FILE)

    st.success("Access granted")

    st.subheader("📊 Student-wise Analytics")
    summary = (
        df.groupby(["Student Name", "Email"])
        .agg(
            Attempts=("Attempt", "max"),
            Best_Score=("Score", "max"),
            Average_Score=("Score", "mean")
        )
        .reset_index()
    )

    st.dataframe(summary, use_container_width=True)

    st.subheader("📥 Download Scores")
    st.download_button(
        "Download CSV",
        df.to_csv(index=False),
        "student_scores.csv",
        "text/csv"
    )
