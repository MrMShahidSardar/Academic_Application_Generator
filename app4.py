import streamlit as st
from docx import Document
import requests  # Replaced OpenAI with requests
import json

# Set up the app
st.title("Academic Application Generator")
st.subheader("Create Motivation Letters & Convert to Cover Letters")

# Initialize session state
if "generated_letter" not in st.session_state:
    st.session_state.generated_letter = ""
if "cover_letter" not in st.session_state:
    st.session_state.cover_letter = ""

# Sidebar configuration - Changed to DeepSeek
with st.sidebar:
    st.header("Configuration")
    deepseek_api_key = st.text_input("Enter DeepSeek API key:", type="password")
    st.markdown("[Get DeepSeek API key](https://platform.deepseek.com/api-keys)")  # Updated link

def main():
    # Input sections (unchanged)
    with st.expander("Step 1: Program/Job Details", expanded=True):
        job_ad = st.text_area("Paste advertisement:", height=200)
    
    with st.expander("Step 2: Committee/HR Profiles"):
        recruiter_profiles = st.text_area("Paste decision-makers' profiles:", height=150)
    
    with st.expander("Step 3: Upload CV"):
        cv_file = st.file_uploader("Upload CV (Word/Text):", type=["docx", "txt"])
        cv_text = ""
        if cv_file:
            if cv_file.name.endswith('.docx'):
                doc = Document(cv_file)
                cv_text = "\n".join([para.text for para in doc.paragraphs])
            else:
                cv_text = cv_file.getvalue().decode()
    
    with st.expander("Step 4: Interests & Goals"):
        interests = st.text_area("Your specific interests and goals:", height=150)

    # Generation buttons
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Generate Motivation Letter"):
            generate_letter(job_ad, recruiter_profiles, cv_text, interests, "motivation")
    
    with col2:
        if st.button("Generate Cover Letter"):
            generate_letter(job_ad, recruiter_profiles, cv_text, interests, "cover")

    # Display results
    if st.session_state.generated_letter:
        show_letter("Motivation Letter", st.session_state.generated_letter, "motivation_letter.txt")
        
        if st.button("Convert to Cover Letter"):
            convert_letter_type()

    if st.session_state.cover_letter:
        show_letter("Cover Letter", st.session_state.cover_letter, "cover_letter.txt")

# DeepSeek API call function
def call_deepseek_api(messages, max_tokens, temperature=0.7):
    headers = {
        "Authorization": f"Bearer {deepseek_api_key}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": "deepseek-chat",
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens
    }
    
    try:
        response = requests.post(
            "https://api.deepseek.com/v1/chat/completions",
            headers=headers,
            json=payload
        )
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]
    except Exception as e:
        st.error(f"API Error: {str(e)}")
        return None

def generate_letter(job_ad, profiles, cv, interests, letter_type):
    if not deepseek_api_key:
        st.error("DeepSeek API key required")
        return
    if not job_ad or not cv:
        st.error("Missing required fields")
        return

    prompt = create_prompt(job_ad, profiles, cv, interests, letter_type)
    max_tokens = 1200 if letter_type == "motivation" else 800
    
    messages = [
        {"role": "system", "content": get_system_message(letter_type)},
        {"role": "user", "content": prompt}
    ]
    
    result = call_deepseek_api(messages, max_tokens)
    
    if result:
        if letter_type == "motivation":
            st.session_state.generated_letter = result
        else:
            st.session_state.cover_letter = result

def convert_letter_type():
    if not st.session_state.generated_letter:
        st.error("Generate motivation letter first")
        return

    messages = [
        {"role": "system", "content": "Professional document converter"},
        {"role": "user", "content": f"Convert this academic motivation letter into a professional cover letter:\n\n{st.session_state.generated_letter}"}
    ]
    
    result = call_deepseek_api(messages, max_tokens=700, temperature=0.6)
    
    if result:
        st.session_state.cover_letter = result

# Unchanged functions below
def create_prompt(job_ad, profiles, cv, interests, letter_type):
    base_prompt = f"""
    Act as a { 'graduate admissions committee member' if letter_type == 'motivation' else 'professional career advisor' } 
    to create a {'motivation' if letter_type == 'motivation' else 'cover'} letter using:

    1. Advertisement: {job_ad}
    2. Decision-makers' Profiles: {profiles}
    3. Applicant CV: {cv}
    4. Applicant Interests: {interests}

    Requirements:
    - Match key skills with {'program' if letter_type == 'motivation' else 'job'} requirements
    - Align goals with {'research objectives' if letter_type == 'motivation' else 'position goals'}
    - Demonstrate strong interest and fit
    - {"Academic tone with research focus" if letter_type == 'motivation' else "Professional business format"}
    - Length: {"500-700 words" if letter_type == 'motivation' else "300-500 words"}
    """
    return base_prompt

def get_system_message(letter_type):
    return (
        "Expert academic writer" if letter_type == "motivation" 
        else "Professional career consultant"
    )

def show_letter(title, content, filename):
    st.subheader(title)
    st.write(content)
    st.download_button(
        label=f"Download {title}",
        data=content,
        file_name=filename,
        mime="text/plain"
    )

if __name__ == "__main__":
    main()