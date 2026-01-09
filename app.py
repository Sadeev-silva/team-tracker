import streamlit as st
import pandas as pd
from github import Github
from datetime import datetime
import io

# 1. Setup GitHub Connection
# We will store the token in Streamlit Secrets later
GITHUB_TOKEN = st.secrets["GITHUB_TOKEN"]
REPO_NAME = "your-username/your-repo-name" # Change this to your repo
FILE_PATH = "progress.csv"

g = Github(GITHUB_TOKEN)
repo = g.get_repo(REPO_NAME)

def update_github_csv(new_data):
    file = repo.get_contents(FILE_PATH)
    existing_data = pd.read_csv(io.StringIO(file.decoded_content.decode()))
    updated_df = pd.concat([existing_data, pd.DataFrame([new_data])], ignore_index=True)
    
    # Push back to GitHub
    repo.update_file(file.path, "Update team progress", updated_df.to_csv(index=False), file.sha)

# 2. App Interface
st.set_page_config(page_title="Team Progress Tracker", layout="wide")
st.title("🚀 Course Development Team Overview")

# Sidebar: Submission Form
with st.sidebar:
    st.header("Submit Your Update")
    with st.form("progress_form", clear_on_submit=True):
        name = st.selectbox("Your Name", ["Member 1", "Member 2", "Member 3", "Add all 15 names here..."])
        task = st.text_area("What are you working on?")
        status = st.select_slider("Status", options=["Just Starting", "In Progress", "Review", "Done"])
        submit = st.form_submit_button("Submit Update")
        
        if submit and task:
            new_entry = {
                "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "Name": name,
                "Task": task,
                "Status": status
            }
            update_github_csv(new_entry)
            st.success("Progress shared with the team!")

# 3. Team Dashboard
st.subheader("Current Team Activity")

# Load data from GitHub to display
try:
    file = repo.get_contents(FILE_PATH)
    df = pd.read_csv(io.StringIO(file.decoded_content.decode()))
    
    # Show only the latest update for each person
    latest_updates = df.sort_values("Timestamp").groupby("Name").tail(1)
    
    # Display as cards or a table
    for index, row in latest_updates.iterrows():
        with st.expander(f"{row['Name']} — {row['Status']}"):
            st.write(f"**Task:** {row['Task']}")
            st.caption(f"Last updated: {row['Timestamp']}")
            
except Exception as e:
    st.info("No updates found yet. Start by submitting your progress in the sidebar!")