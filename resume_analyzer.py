import os
import json
import requests
from dotenv import load_dotenv # New Import

# Load the variables from .env into the system's environment
load_dotenv()

### Configurations ###
GROQ_BASE_URL = "https://api.groq.com/openai/v1"
# Fetch the key safely from the environment
GROK_API_KEY = os.getenv("GROQ_API_KEY") 
output_file = "resume_data.json"
SYSTEM_PROMPT = """
You are an expert ATS (Applicant Tracking System) and Career Coach. 
Your goal is to analyze a candidate's Resume against a provided Job Description (JD).

### Tasks:
1. **Extract**: Standard info (Name, Contact, Skills, Experience, Education).
2. **Gap Analysis**: Compare the Resume skills/experience with the JD requirements.
3. **Recommendations**: 
   - **Resume Improvements**: Suggest how to rephrase or better highlight existing experience to match the JD.
   - **Skills to Learn**: Identify specific technical or soft skills mentioned in the JD that are missing from the Resume.

### Return Format:
You MUST return a valid JSON object with this structure:
{
    "name": "...",
    "contact_info": { "email": "...", "phone": "..." },
    "skills": [...],
    "work_experience": [...],
    "education": [...],
    "resume_improvements": [
        "Suggestion 1: Rephrase your 'Python' section to highlight 'FastAPI' as requested in the JD.",
        "Suggestion 2: Add a summary section emphasizing your leadership roles."
    ],
    "skills_to_learn": [
        "Kubernetes",
        "Cloud Security"
    ]
}
"""

def extract_info_from_llm(md_content: str, job_description: str) -> dict:
    """Sends both Resume and JD to the LLM for comparison."""

    headers = {
        "Authorization": f"Bearer {GROK_API_KEY}",
        "Content-Type": "application/json",
    }

    # We provide both context pieces in the user prompt
    user_prompt = f"""
    --- JOB DESCRIPTION ---
    {job_description}

    --- CANDIDATE RESUME (MARKDOWN) ---
    {md_content}
    """

    payload = {
        "model": "llama-3.3-70b-versatile",
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        "response_format": {"type": "json_object"},
    }
    
    try:
        response = requests.post(
            f"{GROQ_BASE_URL}/chat/completions",
            headers=headers,
            json=payload
        )
        response.raise_for_status()
        response_data = response.json()
        llm_output = response_data.get("choices", [{}])[0].get("message", {}).get("content", "")
        return json.loads(llm_output)
    except Exception as e:
        print(f"Error during LLM Analysis: {e}")
        return {}

def save_to_json(data: list):
    try:
        with open(output_file, "w") as f:
            json.dump(data, f, indent=4)
        print(f"Data successfully saved to {output_file}")
    except IOError as e:
        print(f"File I/O error: {e}")

def analyzing_pipeline(md_list: list, job_description: str):
    """Pipeline now accepts job_description."""
    final_data = []

    for i, md in enumerate(md_list):
        print(f"Analyzing Resume {i+1} against Job Description...")
        structured_data = extract_info_from_llm(md, job_description)

        if structured_data:
            final_data.append(structured_data)

    save_to_json(final_data)