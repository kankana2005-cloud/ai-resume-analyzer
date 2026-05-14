from google import genai
import os
from dotenv import load_dotenv

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# Test with a simple resume and job description
resume_text = "I know Python, JavaScript, and React. I have 3 years of experience."
job_description = "Looking for Python developer with React skills and AWS experience."

prompt = f"""
Analyze this resume against job description. Return ONLY valid JSON:

Resume: {resume_text}
Job: {job_description}

Return: {{"match_percentage": 50, "matching_skills": ["skill1"], "missing_skills": ["skill2"], "strengths": ["strength1"], "improvements": ["improvement1"], "overall_feedback": "feedback"}}
"""

response = client.models.generate_content(
    model="gemini-2.0-flash-exp",
    contents=prompt
)

print("RAW RESPONSE:")
print(response.text)
print("\n" + "="*50)