from flask import Flask, request, jsonify
from flask_cors import CORS
import PyPDF2
import google.generativeai as genai
import os
import re
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app)

# Configure Gemini API
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel('gemini-pro')

def extract_text_from_pdf(pdf_file):
    """Extract text from uploaded PDF"""
    text = ""
    try:
        pdf_reader = PyPDF2.PdfReader(pdf_file)
        for page in pdf_reader.pages:
            text += page.extract_text()
        return text
    except Exception as e:
        return f"Error extracting text: {str(e)}"

def analyze_resume_with_gemini(resume_text, job_description):
    """Use Gemini AI to analyze resume against job description"""
    
    prompt = f"""
    You are an expert resume analyzer. Analyze this resume against the job description.
    
    JOB DESCRIPTION:
    {job_description}
    
    RESUME TEXT:
    {resume_text}
    
    Please provide a detailed analysis in the following JSON format:
    {{
        "match_percentage": (number from 0-100),
        "matching_skills": ["skill1", "skill2", ...],
        "missing_skills": ["skill1", "skill2", ...],
        "strengths": ["strength1", "strength2", ...],
        "improvements": ["improvement1", "improvement2", ...],
        "overall_feedback": "detailed feedback text"
    }}
    
    Only return valid JSON, no other text.
    """
    
    try:
        response = model.generate_content(prompt)
        # Extract JSON from response
        response_text = response.text
        # Clean up the response (remove markdown code blocks if present)
        response_text = re.sub(r'```json\s*', '', response_text)
        response_text = re.sub(r'```\s*', '', response_text)
        
        import json
        result = json.loads(response_text)
        return result
    except Exception as e:
        return {
            "match_percentage": 0,
            "matching_skills": [],
            "missing_skills": [],
            "strengths": [],
            "improvements": [],
            "overall_feedback": f"Analysis error: {str(e)}"
        }

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({"status": "healthy"})

@app.route('/analyze', methods=['POST'])
def analyze_resume():
    try:
        # Get files and data from request
        resume_file = request.files.get('resume')
        job_description = request.form.get('job_description', '')
        
        if not resume_file:
            return jsonify({"error": "No resume file provided"}), 400
        
        if not job_description:
            return jsonify({"error": "No job description provided"}), 400
        
        # Extract text from PDF
        resume_text = extract_text_from_pdf(resume_file)
        
        if "Error" in resume_text:
            return jsonify({"error": resume_text}), 400
        
        # Analyze with Gemini
        analysis = analyze_resume_with_gemini(resume_text, job_description)
        
        return jsonify(analysis)
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)