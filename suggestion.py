import streamlit as st
import google.generativeai as genai
from dotenv import load_dotenv
load_dotenv()  
import os

st.set_page_config(page_title="Smart Skill Normalizer", page_icon="🔎")
st.title("Smart Skill Normalizer (LLM + Suggestions)")

api_key = st.text_input("Enter Google API Key", type="password", placeholder="sk-...", key="api_key")
user_input = st.text_input("Enter skill/query", placeholder="e.g. py, comm, mon")

if "suggestions" not in st.session_state:
    st.session_state.suggestions = []
if "final_choice" not in st.session_state:
    st.session_state.final_choice = ""

if api_key:
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-2.5-flash")

    if st.button("Process"):
        if user_input.strip():
            prompt = f"""You are an intelligent assistant.

Tasks:
- Correct spelling mistakes
- Expand abbreviations
- If input is clear → return single corrected result
- If ambiguous → return 2-4 possible meanings
- If input is a long sentence/paragraph → return a short 1-2 line summary
- While summarizing, also correct spelling and expand abbreviations

Return ONLY in this format:

Status: <Clear or Ambiguous or Summary>
Result: <if clear → single corrected result OR if ambiguous → comma-separated options OR if summary → short 1-2 line summary>

Examples:

Input: py  
Status: Clear  
Result: Python  

Input: mon  
Status: Ambiguous  
Result: Monday, MongoDB, Monitor  

Input: typscri  
Status: Clear  
Result: TypeScript  

Input: govt id  
Status: Clear  
Result: Government ID  

Input: I want to hire candidates who know Python and have good communication skills but they wrote py and comm in resume  
Status: Summary  
Result: Hiring candidates with Python and communication skills; resume abbreviations need correction  

Input: M.Tech Data Science student skilled in ML, DL, NLP and GenAI using tf, pt, hf working on low resource lang  
Status: Summary  
Result: M.Tech Data Science student skilled in Machine Learning, Deep Learning, NLP, and Generative AI using TensorFlow, PyTorch, and HuggingFace for low-resource languages  

Input: {user_input}  
Output:"""

            response = model.generate_content(prompt).text.strip()

            if "Ambiguous" in response:
                st.session_state.suggestions = response.split("Result:")[-1].strip().split(",")
                st.session_state.suggestions = [s.strip() for s in st.session_state.suggestions]
                st.session_state.final_choice = ""
            else:
                result = response.split("Result:")[-1].strip()
                st.success(f"Final Result: {result}")
                st.session_state.suggestions = []
        else:
            st.warning("Please enter input")
    if st.session_state.suggestions:
        st.subheader("Did you mean:")
        choice = st.selectbox("Select correct option", st.session_state.suggestions)

        if st.button("Confirm Selection"):
            st.session_state.final_choice = choice

    if st.session_state.final_choice:
        st.success(f"Final Selected: {st.session_state.final_choice}")

